"""Isolated Windows x64 worker for the supported WaveShell VST3 components.

The structures, interface IDs and zero-based vtable slots follow Steinberg's
pluginterfaces 4f547e8 (see VST3-LICENSE.txt). The first three slots are
FUnknown.queryInterface, addRef and release. No GUI or DAW is instantiated.
"""

import ctypes as c
import json
import sys
import uuid
from contextlib import ExitStack, closing
from ctypes import byref as ref
from ctypes import c_double as Double
from ctypes import c_int32 as Int32
from ctypes import c_ubyte as Byte
from ctypes import c_uint32 as UInt32
from ctypes import c_uint64 as UInt64
from ctypes import c_void_p as Ptr
from ctypes import c_wchar as WChar
from functools import lru_cache
from pathlib import Path
from time import perf_counter as now

import numpy as np

from .render import compensate, normalize, run_job


def iid(value):
    return uuid.UUID(value).bytes_le


unknown = iid("00000000-0000-0000-C000-000000000046")
ihost = iid("58E595CC-DB2D-4969-8B6A-AF8C36A664E5")
icomponent = iid("E831FF31-F2D5-4301-928E-BBEE25697802")
iaudio = iid("42043F99-B7DA-453C-A569-E79D9AAEC33D")
iedit = iid("DCD7BBE3-7742-448D-A874-AACC979C759E")
ihandler = iid("93A0BEA3-0BD0-45DB-8E89-0B0CC1E46AC6")
nointerface = Int32(0x80004002).value


def put(dst, val):
    c.cast(dst, c.POINTER(Ptr))[0] = val


@lru_cache(None)
def proc(addr, rt, *args):
    return c.WINFUNCTYPE(rt, Ptr, *args)(addr)


def call(obj, slot, types=(), *args, rt=Int32):
    vt = c.cast(obj, c.POINTER(c.POINTER(Ptr))).contents
    return proc(vt[slot], rt, *types)(obj, *args)


def check(rc, what):
    if rc:
        raise RuntimeError(f"{what} returned {rc:#x}")


def query(obj, id):
    out = Ptr()
    rc = call(obj, 0, (Ptr, Ptr), id, ref(out))
    check(rc, "queryInterface")
    return out.value


class Interface:
    """Keep all Python callbacks alive while native code holds the interface."""

    def __init__(self, id, methods):
        self.refs = 1
        self.id = id
        self.callbacks = [
            c.WINFUNCTYPE(rt, Ptr, *args)(fn)
            for rt, args, fn in [
                (Int32, (Ptr, Ptr), self.query),
                (UInt32, (), self.retain),
                (UInt32, (), self.release),
                *methods,
            ]
        ]
        self.vtable = (Ptr * len(self.callbacks))(
            *(c.cast(fn, Ptr) for fn in self.callbacks)
        )
        self.obj = c.pointer(c.cast(self.vtable, Ptr))
        self.ptr = c.cast(self.obj, Ptr).value

    def query(self, this, key, out):
        if c.string_at(key, 16) in (unknown, self.id):
            self.retain(this)
            put(out, this)
            return 0
        put(out, None)
        return nointerface

    def retain(self, this):
        self.refs += 1
        return self.refs

    def release(self, this):
        self.refs -= 1
        return self.refs


def getname(this, dst):
    name = c.create_unicode_buffer("Mix Lab Offline")
    c.memmove(dst, name, c.sizeof(name))
    return 0


def create(this, cid, iid, out):
    put(out, None)
    return nointerface


def ok(*args):
    return 0


class Info(c.Structure):
    _fields_ = [
        ("cid", Byte * 16),
        ("cardinality", Int32),
        ("category", c.c_char * 32),
        ("name", c.c_char * 64),
    ]


class Param(c.Structure):
    _fields_ = [
        ("id", UInt32),
        ("title", WChar * 128),
        ("short", WChar * 128),
        ("unit", WChar * 128),
        ("steps", Int32),
        ("default", Double),
        ("unitID", Int32),
        ("flags", Int32),
    ]


class Shell:
    """Bind the installed VST3 factory once for the batch."""

    def __init__(self, path):
        self.path = path

    def __enter__(self):
        self.cleanup = ExitStack()
        try:
            self._load()
        except BaseException:
            self.cleanup.close()
            raise
        return self

    def _load(self):
        # Keep the host callbacks alive until every component has been released.
        self.host = Interface(
            ihost, [(Int32, (Ptr,), getname), (Int32, (Ptr, Ptr, Ptr), create)]
        )
        self.handler = Interface(
            ihandler,
            [
                (Int32, (UInt32,), ok),
                (Int32, (UInt32, Double), ok),
                (Int32, (UInt32,), ok),
                (Int32, (Int32,), ok),
            ],
        )
        com = c.windll.ole32.CoInitializeEx(None, 2)
        if com not in (0, 1):
            raise RuntimeError("COM initialization failed")
        self.cleanup.callback(c.windll.ole32.CoUninitialize)
        self.lib = c.WinDLL(str(self.path))
        if hasattr(self.lib, "InitDll") and not self.lib.InitDll():
            raise RuntimeError("InitDll failed")
        if hasattr(self.lib, "ExitDll"):
            self.cleanup.callback(self.lib.ExitDll)
        self.lib.GetPluginFactory.restype = Ptr
        self.f = self.lib.GetPluginFactory()
        if not self.f:
            raise RuntimeError("No VST3 factory")
        self.cleanup.callback(call, self.f, 2)
        self.entries = {}
        count = call(self.f, 4)
        for i in range(count):
            info = Info()
            check(call(self.f, 5, (Int32, Ptr), i, ref(info)), "getClassInfo")
            if info.category == b"Audio Module Class":
                self.entries[info.name.decode("utf8")] = bytes(info.cid)

    def make(self, cid):
        out = Ptr()
        check(
            call(self.f, 6, (Ptr, Ptr, Ptr), cid, icomponent, ref(out)),
            "createInstance",
        )
        return out.value

    def __exit__(self, *args):
        self.cleanup.close()


class Plugin:
    """WaveShell exposes a combined IComponent and IEditController."""

    def __init__(self, f, name):
        self.name = name
        if name not in f.entries:
            raise ValueError(f"{name} unavailable in {f.path.name}")
        self.cleanup = ExitStack()
        try:
            self.cid = f.entries[name]
            self.obj = f.make(self.cid)
            self.cleanup.callback(call, self.obj, 2)
            check(call(self.obj, 3, (Ptr,), f.host.ptr), "initialize")
            self.cleanup.callback(call, self.obj, 4)
            self.ap = query(self.obj, iaudio)
            self.cleanup.callback(call, self.ap, 2)
            self.ct = query(self.obj, iedit)
            self.cleanup.callback(call, self.ct, 2)
            check(call(self.ct, 16, (Ptr,), f.handler.ptr), "setComponentHandler")
            self.cleanup.callback(call, self.ct, 16, (Ptr,), None)
            self.params = {}
            for n in range(call(self.ct, 8)):
                p = Param()
                check(call(self.ct, 9, (Int32, Ptr), n, ref(p)), "getParameterInfo")
                if p.flags & 1:
                    self.params[p.id] = p
        except BaseException:
            self.cleanup.close()
            raise

    def close(self):
        self.cleanup.close()

    def get(self, id):
        return call(self.ct, 14, (UInt32,), id, rt=Double)

    def display(self, id, value):
        buf = (WChar * 128)()
        check(
            call(self.ct, 10, (UInt32, Double, Ptr), id, value, buf),
            "getParamStringByValue",
        )
        return buf.value.strip()


iq = iid("01263A18-ED07-4F6F-98C9-D3564686F9BA")
ichanges = iid("A4779663-0BB6-4A56-B443-84A8466FEB9D")


class ParamPoint(Interface):
    def __init__(self, id, val):
        self.val = val
        super().__init__(
            iq,
            [
                (UInt32, (), lambda _: id),
                (Int32, (), lambda _: 1),
                (Int32, (Int32, Ptr, Ptr), self.point),
                (Int32, (Int32, Double, Ptr), lambda *_: 1),
            ],
        )

    def point(self, _, idx, offset, value):
        if idx != 0:
            return 1
        Int32.from_address(offset).value = 0
        Double.from_address(value).value = self.val
        return 0


class ParamList(Interface):
    def __init__(self, points):
        self.queues = [ParamPoint(k, v) for k, v in points.items()]
        super().__init__(
            ichanges,
            [
                (Int32, (), lambda _: len(self.queues)),
                (Ptr, (Int32,), self.queue),
                (Ptr, (Ptr, Ptr), lambda *_: None),
            ],
        )

    def queue(self, _, i):
        return self.queues[i].ptr if 0 <= i < len(self.queues) else None


class Setup(c.Structure):
    _fields_ = [("mode", Int32), ("size", Int32), ("maxblock", Int32), ("rate", Double)]


class BusInfo(c.Structure):
    _fields_ = [
        ("mediaType", Int32),
        ("dir", Int32),
        ("channels", Int32),
        ("name", WChar * 128),
        ("kind", Int32),
        ("flags", UInt32),
    ]


class Bus(c.Structure):
    _fields_ = [("channels", Int32), ("silence", UInt64), ("buffers", Ptr)]


class Data(c.Structure):
    _fields_ = [
        ("mode", Int32),
        ("size", Int32),
        ("n", Int32),
        ("nin", Int32),
        ("nout", Int32),
        ("ins", Ptr),
        ("outs", Ptr),
        ("params", Ptr),
        ("outparams", Ptr),
        ("events", Ptr),
        ("outevents", Ptr),
        ("ctx", Ptr),
    ]


def buses(p, direction):
    count = call(p.obj, 7, (Int32, Int32), 0, direction)
    if not 1 <= count <= 8:
        raise RuntimeError("unexpected bus count")
    arr = (Bus * count)()
    refs = []
    for idx in range(count):
        info = BusInfo()
        check(
            call(p.obj, 8, (Int32, Int32, Int32, Ptr), 0, direction, idx, ref(info)),
            "busInfo",
        )
        if idx == 0 and info.channels != 1:
            raise ValueError("Mono required")
        if info.channels < 1 or info.channels > 32:
            raise ValueError(info.channels)
        rc = call(p.obj, 10, (Int32, Int32, Int32, Byte), 0, direction, idx, idx == 0)
        check(rc, "activateBus")
        pointers = (Ptr * info.channels)()
        refs.append(pointers)
        arr[idx] = Bus(info.channels, (1 << info.channels) - 1, c.addressof(pointers))
    return arr, refs


def process(f, name, settings, samples, sr=48000, bs=1024):
    """Set the controller and deliver the same automation at sample zero.

    Only bus zero carries audio. Process kOffline (2), kSample32 (0) with
    separate input and output buffers and flush the latency with silence.
    """
    start = now()
    with closing(Plugin(f, name)) as p:
        check(call(p.ap, 5, (Int32,), 0), "canProcessSampleSize")
        ib, ip = buses(p, 0)
        ob, op = buses(p, 1)
        setup = Setup(2, 0, bs, sr)
        check(call(p.ap, 7, (Ptr,), ref(setup)), "setupProcessing")
        ids = {v.title: k for k, v in p.params.items()}
        unknown_keys = settings.keys() - ids.keys()
        if unknown_keys:
            raise ValueError(f"{name} has no writable parameter {sorted(unknown_keys)}")
        points = {}
        for key, target in settings.items():
            param_id = ids[key]
            try:
                points[param_id] = normalize(p, param_id, target)
            except ValueError as error:
                raise ValueError(f"{name} / {key}: {error}") from error
        expected = {p.params[k].title: p.display(k, v) for k, v in points.items()}
        for k, v in points.items():
            check(call(p.ct, 15, (UInt32, Double), k, v), "setParamNormalized")
        changes = ParamList(points)
        with ExitStack() as active:
            check(call(p.obj, 11, (Byte,), 1), "setActive")
            active.callback(call, p.obj, 11, (Byte,), 0)
            latency = call(p.ap, 6, rt=UInt32)
            if latency > sr:
                raise ValueError("latency out of range")
            frames = len(samples) + latency
            x = np.ascontiguousarray(np.pad(samples, (0, latency)), np.float32)
            y = np.zeros(frames, dtype="float32")
            data = Data(
                2,
                0,
                bs,
                len(ib),
                len(ob),
                c.addressof(ib),
                c.addressof(ob),
                changes.ptr,
            )
            t = now()
            check(call(p.ap, 8, (Byte,), 1), "setProcessing")
            active.callback(call, p.ap, 8, (Byte,), 0)
            for idx in range(0, frames, bs):
                data.n = min(bs, frames - idx)
                ip[0][0] = x.ctypes.data + idx * 4
                op[0][0] = y.ctypes.data + idx * 4
                ib[0].silence = 0
                ob[0].silence = 0
                check(call(p.ap, 9, (Ptr,), ref(data)), "process")
                data.params = None  # Automation only on the first block.
        dsp = now() - t
        readback = {p.params[k].title: p.display(k, p.get(k)) for k in points}
        if expected != readback:
            raise RuntimeError(f"{name} expected {expected}, got {readback}")
        result = compensate(y, latency, len(samples))

        stat = {
            "name": name,
            "cid": p.cid.hex(),
            "settings": readback,
            "latency": latency,
            "dsp_s": dsp,
        }
    stat["total_s"] = now() - start
    return result, stat


if __name__ == "__main__":
    try:
        job = json.load(sys.stdin)
        run_job(
            Path(job["source"]),
            job["recipe"],
            Path(job["folder"]),
            Path(job["shell"]),
            Shell,
            process,
        )
    except (ValueError, OSError, RuntimeError) as error:
        sys.exit(str(error))
