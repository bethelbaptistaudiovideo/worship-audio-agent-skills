"""Portable render tests, plus an explicit opt-in check with licensed WaveShell."""

import json
import os
import subprocess
from contextlib import nullcontext
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from mixlab import ROOT
from mixlab import render as r


@pytest.fixture
def recipe():
    config = json.loads((ROOT / "mixlab/mono-example.json").read_text())
    r.validate(config)
    return config


@pytest.fixture
def source(tmp_path):
    # Deterministic, alternating quiet and loud passages, including high frequencies.
    rng = np.random.default_rng(112)
    t = np.arange(6 * r.RATE) / r.RATE
    notes = 0.42 * np.sin(2 * np.pi * 850 * t) + 0.1 * np.sin(2 * np.pi * 60 * t)
    signal = (notes + 0.03 * rng.standard_normal(t.size)) * np.where(
        t % 1 < 0.45, 0.0001, 1
    )
    signal[(t % 1 > 0.6) & (t % 1 < 0.72)] *= 0.25
    signal += 0.22 * np.sin(2 * np.pi * 8000 * t) * ((t % 1 > 0.6) & (t % 1 < 0.72))
    path = tmp_path / "take.wav"
    sf.write(path, signal, r.RATE, subtype="FLOAT")
    return path


@pytest.mark.parametrize(
    "value", ["../file", "reference-DRY", "NUL", "test.wav", "BASELINE"]
)
def test_filename_conflicts(recipe, value):
    recipe["variants"][value] = {}
    with pytest.raises(ValueError, match="label"):
        r.validate(recipe)


@pytest.mark.parametrize(
    "field, value",
    [
        ("chain", []),
        ("variants", {"test": {"Typo": {}}}),
        ("seconds", float("nan")),
        ("seconds", 61),
        ("preroll", 2),
        ("start", -1),
        ("seconds", True),
        ("chain", [{"name": "Other Mono", "settings": {}}]),
        ("variants", {"both": {"RVox Mono": {"Gain": float("inf")}}}),
        ("variants", {"both": {"F6-RTA Mono": {"Band 1 SC Source": "External"}}}),
    ],
)
def test_reject_invalid_recipe(recipe, field, value):
    recipe[field] = value
    with pytest.raises(ValueError):
        r.validate(recipe)


def test_duplicate_controls_are_not_overwritten():
    with pytest.raises(ValueError, match="Duplicate"):
        json.loads('{"Gain": -6, "Gain": 0}', object_pairs_hook=r.unique_keys)


def test_bounds_and_format(source, recipe, tmp_path):
    data, pre = r.read_source(source, recipe)
    assert len(data) == 6 * r.RATE and pre == r.RATE
    with pytest.raises(ValueError, match="exceeds"):
        r.read_source(source, {**recipe, "seconds": 5.1})
    for channels, rate in [(1, 44100), (2, 48000)]:
        path = tmp_path / "invalid.wav"
        sf.write(path, np.zeros((rate, channels)), rate)
        with pytest.raises(ValueError, match="mono WAV"):
            r.read_source(path, recipe)


class Controller:
    def get(self, key):
        return 0.5

    def display(self, key, value):
        if key == "Ratio":
            return f"{5 - 4 * value:.2f}"
        if key == "Freq":
            return f"{value * 2:.3f} kHz"
        return "On" if value == 1 else "Off"


def test_display_mapping():
    controller = Controller()
    assert r.normalize(controller, "Bypass", "On") == 1
    assert r.normalize(controller, "Freq", 1250) == pytest.approx(0.625)
    assert r.normalize(controller, "Ratio", 4) == pytest.approx(0.25)
    with pytest.raises(ValueError, match="Cannot reproduce"):
        r.normalize(controller, "Freq", 4000)


def test_repeat_bypass_and_latency(tmp_path, source, recipe):
    """Inject a predictable delay. Exercise the job, not a substitute listening path."""
    recipe["variants"].update(
        {
            "repeat": {},
            "bypassed": {s["name"]: {"Bypass": "On"} for s in recipe["chain"]},
        }
    )
    r.validate(recipe)

    def process(host, name, settings, audio):
        gain = (
            1
            if settings["Bypass"] == "On"
            else 10 ** (settings.get("Compression", 0) / 20)
        )
        delay = 64
        padded = np.pad(audio * gain, (delay, 0))
        return r.compensate(padded, delay, len(audio)), {"latency": delay}

    r.run_job(source, recipe, tmp_path, Path("test"), nullcontext, process)
    report = json.loads((tmp_path / "report.json").read_text())
    variants = report["variants"]
    assert variants["baseline"]["latency_samples"] == 128
    hashes = {k: v["sha256_f32le"] for k, v in variants.items()}
    assert hashes["baseline"] == hashes["repeat"] != hashes["more-control"]
    assert hashes["bypassed"] == report["dry"]["sha256_f32le"]
    np.testing.assert_array_equal(
        sf.read(tmp_path / "bypassed.wav")[0], sf.read(source)[0][r.RATE :]
    )


@pytest.mark.parametrize("peak", [0.0, 1.0, np.nan, np.inf])
def test_bad_output(tmp_path, peak):
    with pytest.raises(ValueError):
        r.save_audio(tmp_path / "clip.wav", np.full(100, peak, dtype="float32"))


def test_no_partial_batch(tmp_path, source, monkeypatch):
    monkeypatch.setattr(r, "installed_shell", lambda: Path("test.vst3"))

    def crash(cmd, **kwargs):
        folder = Path(json.loads(kwargs["input"])["folder"])
        (folder / "partial.wav").touch()
        return subprocess.CompletedProcess(cmd, 1, stderr="failed")

    monkeypatch.setattr(subprocess, "run", crash)
    recipe = ROOT / "mixlab/mono-example.json"
    run = tmp_path / "result"
    with pytest.raises(RuntimeError, match="failed"):
        r.render(run, source, recipe)
    assert not run.exists() and not list(tmp_path.glob(".waves-*"))
    run.mkdir()
    with pytest.raises(ValueError, match="new render directory"):
        r.render(run, source, recipe)


@pytest.mark.skipif(
    os.environ.get("MIXLAB_TEST_WAVES") != "1", reason="requires local Waves licenses"
)
def test_installed_waves(tmp_path, source, recipe):
    """Exercise all six plugins, checking each individual bypass against the same signal."""
    recipe["chain"] = [
        {"name": "PSE Mono", "settings": {"Threshold": -40, "Range": -6}},
        *recipe["chain"][:1],
        {
            "name": "Sibilance-Live Mono",
            "settings": {"Detection": 40, "Threshold": -40, "Mode": 80, "Range": -6},
        },
        {
            "name": "Q1 Mono",
            "settings": {"Band 1 On/Off": "In", "Band 1 Gain": -3, "Band 1 Frq": 850},
        },
        {"name": "RCompressor Mono", "settings": {"Threshold": -24, "Ratio": 3}},
        *recipe["chain"][1:],
    ]
    names = [s["name"] for s in recipe["chain"]]
    assert set(names) == r.PLUGINS
    bypass = {name: {"Bypass": "On"} for name in names}
    recipe["variants"].update({"repeat": {}, "bypassed": bypass})
    for i, name in enumerate(names):
        recipe["variants"][f"omit-{i}"] = {name: bypass[name]}
    config = tmp_path / "settings.json"
    config.write_text(json.dumps(recipe))
    run = tmp_path / "run"
    r.render(run, source, config)
    report = json.loads((run / "report.json").read_text())
    assert report["frames"] == 5 * r.RATE
    variants = report["variants"]
    assert variants["baseline"]["sha256_f32le"] == variants["repeat"]["sha256_f32le"]
    dry = sf.read(run / "reference-dry.wav")[0]
    np.testing.assert_allclose(sf.read(run / "bypassed.wav")[0], dry, atol=1e-6, rtol=0)
    assert variants["baseline"]["latency_samples"] >= 64
    assert (
        variants["more-control"]["steps"][-1]["settings"]["Compression"] == "-12.0 dB"
    )
    base = sf.read(run / "baseline.wav")[0]
    for label in ["more-control", *(f"omit-{i}" for i in range(len(names)))]:
        assert np.max(abs(sf.read(run / f"{label}.wav")[0] - base)) > 1e-6, label
