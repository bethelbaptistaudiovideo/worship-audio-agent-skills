"""Prepare one section of gain-matched evidence without exposing the answer key."""

import hashlib
import json
import math
import os
import secrets
import sys
from pathlib import Path

from . import ROOT

os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".mixlab" / "mpl"))
os.environ.setdefault("NUMBA_CACHE_DIR", str(ROOT / ".mixlab" / "numba"))
os.environ.setdefault("MPLBACKEND", "Agg")
sys.path.insert(0, str(ROOT / "skills" / "mix-render-diagnostics" / "scripts"))

import artifact_gate  # noqa: E402
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402
from sounding_board.analysis.analyzer import MixAnalyzer  # noqa: E402
from sounding_board.analysis.dsp import (
    compute_audio_metrics,
    compute_loudness_metrics,
    compute_true_peak_dbfs,
)  # noqa: E402
from sounding_board.models.analysis import AudioFileAnalysis, MixAnalysis  # noqa: E402
from sounding_board.models.reference import ReferenceAggregate, ReferenceLibrary, ReferenceProfile  # noqa: E402
from sounding_board.reference.comparator import ReferenceComparator  # noqa: E402
from sounding_board.reporting.html_report import HtmlReportGenerator  # noqa: E402
from sounding_board.topology import load_mix_topology  # noqa: E402


def save(path, content):
    path.write_text(json.dumps(content, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read_clip(path):
    info = sf.info(path)
    if info.format not in {"WAV", "WAVEX", "RF64"} or info.channels not in (1, 2):
        raise ValueError(f"{path.name} needs to be a mono or stereo WAV")
    if not 8000 <= info.samplerate <= 192000:
        raise ValueError(f"Unsupported sample rate for {path.name}")
    if not 1 <= info.duration <= 60:
        raise ValueError(f"Use a 1–60 second excerpt for {path.name}")
    samples, sr = sf.read(path, dtype="float32", always_2d=True)
    if len(samples) != info.frames or not np.isfinite(samples).all():
        raise ValueError(f"Truncated or nonfinite audio in {path.name}")
    if np.max(np.abs(samples)) >= 1 or np.max(np.abs(samples.mean(axis=1))) < 1e-5:
        raise ValueError(f"Clipping, silence or mono cancellation in {path.name}")
    metrics = compute_audio_metrics(samples.T, sr)
    if (
        metrics.lufs is None
        or not math.isfinite(metrics.lufs)
        or metrics.true_peak_dbfs is None
        or metrics.true_peak_dbfs >= 0
    ):
        raise ValueError(f"Unmeasurable loudness or insufficient headroom in {path.name}")
    windows = artifact_gate.window_metrics(samples, sr, 1)
    if len(samples) % sr:
        tail = artifact_gate.window_metrics(samples[-sr:], sr, 1)[0]
        tail.update(start_s=info.duration - 1, end_s=info.duration)
        windows.append(tail)
    gate = dict(
        peak_dbfs=metrics.peak_dbfs, windows=windows, sample_rate=sr, channels=info.channels
    )
    return samples, metrics, gate


def write_clip(path, samples, metrics, target):
    gain = target - metrics.lufs
    sr = metrics.sample_rate
    sf.write(path, samples * (10 ** (gain / 20)), sr, subtype="PCM_16")
    printed, _ = sf.read(path, dtype="float32", always_2d=True)
    measured = compute_loudness_metrics(printed.T, sr).integrated_lufs
    peak = compute_true_peak_dbfs(printed.T)
    if measured is None or abs(measured - target) > 0.1 or peak > -1.0:
        raise ValueError("Listening copy failed loudness or true-peak verification")
    return dict(
        gain_db=gain,
        matched_lufs=measured,
        matched_dbtp=peak,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def stem_sets(stems, paths, clips, candidate_count, topology):
    """Measure aligned prints at source gain. Keep stems outside the blind pack."""
    if topology and not stems:
        raise ValueError("Supply --stems with --topology")
    layout = load_mix_topology(topology) if topology else None
    analyses = {}
    for raw_index, raw_folder in stems or []:
        index = int(raw_index)
        if index not in range(candidate_count + 1) or index in analyses:
            raise ValueError(
                "Use each mix index once, with 0 for baseline and 1 onward for candidates"
            )
        folder = Path(raw_folder).resolve(strict=True)
        files = sorted(
            p.resolve() for p in folder.glob("*") if p.suffix.lower() in {".wav", ".wave"}
        )
        if not files or len(files) != len(set(files)) or set(files).intersection(paths):
            raise ValueError("Use a separate folder containing only distinct stem WAVs")
        samples, metrics, _ = clips[index]
        measured = []
        for path in files:
            info = sf.info(path)
            if (
                info.samplerate != metrics.sample_rate
                or info.frames != len(samples)
                or info.channels not in (1, 2)
            ):
                raise ValueError(f"{path.name} must be a mono or stereo print of the same section")
            data, sr = sf.read(path, dtype="float32", always_2d=True)
            if len(data) != info.frames or not np.isfinite(data).all() or np.max(np.abs(data)) >= 1:
                raise ValueError(f"Check truncated, invalid or clipped stem {path.name}")
            measured.append(
                AudioFileAnalysis(
                    path=path, name=path.stem, metrics=compute_audio_metrics(data.T, sr)
                )
            )
        mix = AudioFileAnalysis(path=paths[index], name=f"source-{index}", metrics=metrics)
        analyses[index] = MixAnalyzer.group_stems(mix, measured, layout)
        if not any(bus.bus != "master" for bus in analyses[index].buses):
            raise ValueError(f"No stems matched for mix {index}. Check --topology")
    return analyses


def listening_brief(question, reference, mode, brief, focus):
    """Resolve the listening contract before reading files or creating a run."""
    if mode is None:
        mode = "language-first"
        if reference is not None:
            mode = "hybrid" if brief is not None else "reference-driven"
    if mode not in {"language-first", "hybrid", "reference-driven"}:
        raise ValueError("Unknown listening mode")
    if mode == "language-first" and reference is not None:
        raise ValueError("Omit --reference for language-first listening or use hybrid mode")
    if mode != "language-first" and reference is None:
        raise ValueError(f"{mode} listening requires --reference")
    if brief is not None and not brief.strip():
        raise ValueError("The listening brief cannot be blank")
    if focus is not None and not focus.strip():
        raise ValueError("The listening focus cannot be blank")
    result = {"mode": mode, "brief": (brief or question).strip()}
    if focus is not None:
        result["focus"] = focus.strip()
    return result


def prepare(
    run: Path,
    baseline: Path,
    candidates: list[Path],
    question: str,
    reference: Path | None = None,
    start: float = 0,
    stems: list[tuple[str, str]] | None = None,
    topology: Path | None = None,
    *,
    brief: str | None = None,
    focus: str | None = None,
    mode: str | None = None,
    hidden_repeat: bool = False,
):
    if run.exists():
        raise ValueError(f"Choose a fresh run directory. {run} already exists")
    if (
        not 1 <= len(candidates) <= 6
        or not question.strip()
        or not math.isfinite(start)
        or start < 0
    ):
        raise ValueError("Supply a listening question, nonnegative start and 1–6 candidates")
    aimpoint = listening_brief(question, reference, mode, brief, focus)
    paths = [p.resolve() for p in [baseline, *candidates]]
    if reference:
        paths.append(reference.resolve())
    clips = []
    for i, path in enumerate(paths):
        samples, metrics, gate = read_clip(path)
        is_ref = reference is not None and i == len(paths) - 1
        if i and not is_ref:
            if samples.shape != clips[0][0].shape or metrics.sample_rate != clips[0][1].sample_rate:
                raise ValueError("Use identical section lengths, sample rates and channel counts")
            if any(np.array_equal(samples, prior[0]) for prior in clips):
                raise ValueError("Duplicate input audio. Check render source, FX enable and bypass")
        status, reasons = artifact_gate.compare(gate, clips[0][2] if i and not is_ref else None)
        if status != "PASS":
            raise ValueError(f"{path.name} needs inspection before listening. " + " ".join(reasons))
        clips.append((samples, metrics, gate))

    grouped = stem_sets(stems, paths, clips, len(candidates), topology)
    # Apply the same loudness target to every excerpt, lowering it for peak headroom.
    target = min(-18.0, *(m.lufs - m.true_peak_dbfs - 1.1 for _, m, _ in clips))
    rng = secrets.SystemRandom()
    order = list(range(len(candidates) + 1))
    if hidden_repeat:
        order.append(rng.choice(order))
    rng.shuffle(order)
    mapping = {chr(65 + i): n for i, n in enumerate(order)}
    # In hybrid mode the anchor illustrates a trait, not a whole-file metric target.
    match_audio = aimpoint["mode"] == "reference-driven"
    target_id = len(paths) - 1 if match_audio else 0
    ref = ReferenceProfile(
        name="Reference" if match_audio else "Baseline",
        source_path=paths[target_id],
        metrics=clips[target_id][1],
    )
    library = ReferenceLibrary(
        name=ref.name,
        profiles=[ref],
        aggregate=ReferenceAggregate(source_count=1, metrics=ref.metrics),
    )
    run.mkdir(parents=True, exist_ok=False)
    blind = run / "blind"
    private = run / "private"
    blind.mkdir()
    private.mkdir()
    sources = []
    for i, (samples, metrics, gate) in enumerate(clips):
        role = "baseline" if i == 0 else "reference" if i > len(candidates) else "candidate"
        analysis = grouped.get(i) or MixAnalysis(
            mix=AudioFileAnalysis(path=paths[i], name=f"{role}-{i}", metrics=metrics)
        )
        comparison = ReferenceComparator().compare(analysis, library)
        report = private / f"source-{i}.html"
        # Keep baseline deltas and bus estimates private. A similarity score
        # against the starting point cannot evaluate a written goal.
        HtmlReportGenerator().generate(
            analysis, comparison if match_audio else None, library if match_audio else None, report
        )
        if i in grouped:
            save(private / f"source-{i}.analysis.json", analysis.model_dump(mode="json"))
        labels = [k for k, n in mapping.items() if n == i] or ["Reference"]
        matched = write_clip(blind / f"{labels[0]}.wav", samples, metrics, target)
        if len(labels) == 2:
            (blind / f"{labels[1]}.wav").write_bytes((blind / f"{labels[0]}.wav").read_bytes())
        sources.append(
            dict(
                role=role,
                path=str(paths[i]),
                metrics=metrics.model_dump(mode="json"),
                comparison=comparison.model_dump(
                    mode="json", exclude=None if match_audio else {"score"}
                ),
                bus_analysis=f"source-{i}.analysis.json" if i in grouped else None,
                report=report.name,
                gate="PASS",
                **matched,
            )
        )
    if len({s["sha256"] for s in sources[: len(candidates) + 1]}) != len(candidates) + 1:
        raise ValueError(
            "Inputs collapse to identical audio after gain matching. No audition issued"
        )
    run_id = secrets.token_hex(12)
    save(
        private / "key.json",
        dict(
            run_id=run_id,
            labels=mapping,
            hidden_repeat=hidden_repeat,
            sources=sources,
            start_seconds=start,
            target_lufs=target,
            question=question,
            aimpoint=aimpoint,
        ),
    )
    notes = dict(
        run_id=run_id,
        listener="",
        observations={k: {"second": None, "heard": ""} for k in mapping},
        uncertain=False,
        preferred=None,
        confidence="",
        reason="",
        next_test="",
    )
    if hidden_repeat:
        notes["matching_pair"] = None
    save(run / "notes.json", notes)
    # Publish the blind manifest last. A failed preparation cannot be auditioned.
    manifest = dict(
        run_id=run_id,
        question=question,
        labels=list(mapping),
        hidden_repeat=hidden_repeat,
        duration=clips[0][1].duration_seconds,
        reference=bool(reference),
        aimpoint=aimpoint,
    )
    save(blind / "manifest.json", manifest)
    return manifest
