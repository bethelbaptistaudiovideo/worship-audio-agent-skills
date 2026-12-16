"""Validate a mono Waves recipe and publish a verified offline render batch."""

import hashlib
import json
import math
import os
import re
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path
from time import perf_counter

import numpy as np
import soundfile as sf

RATE = 48_000
SHELL_NAME = "WaveShell1-VST3 16.7_x64.vst3"
PLUGINS = {
    "PSE Mono",
    "F6-RTA Mono",
    "Sibilance-Live Mono",
    "RVox Mono",
    "Q1 Mono",
    "RCompressor Mono",
}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate recipe key {key!r}")
        result[key] = value
    return result


def number(value):
    return type(value) is int or (isinstance(value, float) and math.isfinite(value))


def check_settings(settings):
    if not isinstance(settings, dict):
        raise ValueError("Settings must map control names to displayed values")
    for key, value in settings.items():
        if not key or not (number(value) or isinstance(value, str) and value.strip()):
            raise ValueError(f"Expected a number or display string for {key!r}")
        if key.endswith("SC Source") and value not in ("Int", "Internal"):
            raise ValueError("External sidechains are unsupported")


def validate(recipe):
    if not isinstance(recipe, dict) or set(recipe) != {
        "start",
        "seconds",
        "preroll",
        "chain",
        "variants",
    }:
        raise ValueError("Recipe requires start, seconds, preroll, chain and variants")
    start, seconds, pre = (recipe[k] for k in ("start", "seconds", "preroll"))
    if not all(map(number, (start, seconds, pre))) or not (
        0 <= pre <= min(start, 5) and 1 <= seconds <= 60
    ):
        raise ValueError("Use 1–60 seconds and 0–5 seconds of available pre-roll")
    chain = recipe["chain"]
    if not isinstance(chain, list) or not chain:
        raise ValueError("Expected a nonempty chain")
    names = set()
    for slot in chain:
        if not isinstance(slot, dict) or set(slot) != {"name", "settings"}:
            raise ValueError("Every slot requires name and settings")
        name = slot["name"]
        if not isinstance(name, str) or name not in PLUGINS or name in names:
            raise ValueError(f"Unsupported or duplicate plugin {name!r}")
        names.add(name)
        check_settings(slot["settings"])
    variants = recipe["variants"]
    if not isinstance(variants, dict) or not variants:
        raise ValueError("Provide at least one named variant")
    labels = {"reference-dry"}
    for label, overrides in variants.items():
        if (
            not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", label)
            or label.lower() in labels
            or re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)\d", label, re.I)
        ):
            raise ValueError(f"Invalid or conflicting output label {label!r}")
        labels.add(label.lower())
        if not isinstance(overrides, dict) or not overrides.keys() <= names:
            raise ValueError(f"Use only chain plugin names in variant {label!r}")
        for settings in overrides.values():
            check_settings(settings)


def numeric(text):
    if text.startswith("-Inf"):
        return -math.inf
    match = re.fullmatch(r"([-+]?\d*\.?\d+)\s*(.*)", text)
    if not match:
        raise ValueError(f"Expected a numeric control, got {text!r}")
    value, unit = match.groups()
    return float(value) * (1000 if unit.lower() == "khz" else 1)


def normalize(plugin, key, target):
    """Resolve the requested readout, including logarithmic or descending controls."""

    def read(value):
        text = plugin.display(key, value)
        return text if isinstance(target, str) else numeric(text)

    for value in (plugin.get(key), 0.0, 1.0, 0.5):
        if read(value) == target:
            return value
    if isinstance(target, (int, float)):
        lo, hi = 0.0, 1.0
        ascending = read(lo) < read(hi)
        for _ in range(28):
            mid = (hi + lo) / 2
            current = read(mid)
            if current == target:
                return mid
            if (current < target) == ascending:
                lo = mid
            else:
                hi = mid
    raise ValueError(f"Cannot reproduce displayed value {target!r}")


def compensate(padded, latency, frames):
    if latency < 0 or len(padded) != frames + latency:
        raise ValueError("Unexpected compensated length")
    return padded[latency:].copy()


def read_source(path, recipe):
    pre = round(recipe["preroll"] * RATE)
    frames = round(recipe["seconds"] * RATE)
    with sf.SoundFile(path) as audio:
        if (
            audio.format not in {"WAV", "WAVEX", "RF64"}
            or audio.channels != 1
            or audio.samplerate != RATE
        ):
            raise ValueError("Use a 48 kHz mono WAV")
        if recipe["start"] > audio.frames / RATE:
            raise ValueError("Start is past the end of the source")
        offset = round(recipe["start"] * RATE) - pre
        if offset + frames + pre > audio.frames:
            raise ValueError("Requested excerpt exceeds the source")
        audio.seek(offset)
        samples = audio.read(pre + frames, dtype="float32")
    if len(samples) != pre + frames or not np.isfinite(samples).all():
        raise ValueError("Truncated or nonfinite source audio")
    return samples, pre


def save_audio(path, audio):
    peak = float(np.abs(audio).max())
    if not 1e-6 <= peak < 1:
        raise ValueError(f"Silent, clipped or invalid audio in {path.name}")
    sf.write(path, audio, RATE, subtype="FLOAT")
    saved, rate = sf.read(path, dtype="float32")
    if rate != RATE or not np.array_equal(audio, saved):
        raise RuntimeError(f"Verification failed for {path.name}")
    return {
        "sha256_f32le": hashlib.sha256(
            saved.astype("<f4", copy=False).tobytes()
        ).hexdigest(),
        "sample_peak_dbfs": 20 * math.log10(peak),
    }


def run_job(source, recipe, folder, shell, factory, process):
    """Runs in the child. Recreate the entire chain per variant for a clean DSP state."""
    start = perf_counter()
    samples, pre = read_source(source, recipe)
    dry = samples[pre:]
    report = dict(
        source=str(source),
        shell=str(shell),
        recipe=recipe,
        sample_rate=RATE,
        frames=len(dry),
        dry=save_audio(folder / "reference-dry.wav", dry),
        variants={},
    )
    with factory(shell) as host:
        report["startup_s"] = perf_counter() - start
        for label, overrides in recipe["variants"].items():
            audio = samples.copy()
            steps = []
            begin = perf_counter()
            for slot in recipe["chain"]:
                name = slot["name"]
                settings = {
                    "Bypass": "Off",
                    **slot["settings"],
                    **overrides.get(name, {}),
                }
                audio, info = process(host, name, settings, audio)
                if audio.shape != samples.shape or not np.isfinite(audio).all():
                    raise RuntimeError(f"{name} produced invalid output")
                steps.append(info)
            out = audio[pre:]
            report["variants"][label] = dict(
                render_s=perf_counter() - begin,
                steps=steps,
                latency_samples=sum(s["latency"] for s in steps),
                **save_audio(folder / f"{label}.wav", out),
            )
    report["total_s"] = perf_counter() - start
    (folder / "report.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def installed_shell():
    if sysconfig.get_platform() != "win-amd64":
        raise RuntimeError("The headless Waves renderer requires Windows x64 Python")
    shell = Path(os.environ["CommonProgramFiles"]) / "VST3" / SHELL_NAME
    if not shell.is_file():
        raise RuntimeError(
            f"Install and license the supported Waves components. Missing {shell}"
        )
    return shell


def render(run, source, recipe):
    """Keep native plugin faults out of the CLI. Publish only a finished batch."""
    if run.exists():
        raise ValueError("Choose a new render directory")
    config = json.loads(
        recipe.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys
    )
    validate(config)
    source = source.resolve(strict=True)
    shell = installed_shell()
    run.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=run.parent, prefix=".waves-") as tmp:
        folder = Path(tmp) / "output"
        folder.mkdir()
        job = dict(
            source=str(source),
            recipe=config,
            folder=str(folder.resolve()),
            shell=str(shell),
        )
        result = subprocess.run(
            [sys.executable, "-m", "mixlab._waves"],
            input=json.dumps(job),
            capture_output=True,
            text=True,
            errors="replace",
            timeout=180,
        )
        if result.returncode:
            raise RuntimeError(
                f"Waves worker exited {result.returncode}. {result.stderr.strip()}"
            )
        report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
        if run.exists():
            raise ValueError("Render directory already exists")
        folder.rename(run)
    return {
        "report": str(run / "report.json"),
        "variants": list(report["variants"]),
        "total_s": report["total_s"],
    }
