import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from mixlab import BRIDGE
from mixlab.__main__ import main, rpc
from mixlab.demo import demo
from mixlab.prepare import prepare, save
from mixlab.review import review
from mixlab.session import session as inspect_reaper


@pytest.fixture(scope="module")
def trial(tmp_path_factory):
    folder = tmp_path_factory.mktemp("music") / "demo"
    demo(folder)
    return folder / "trial"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_blind_pack(trial):
    manifest = read(trial / "blind/manifest.json")
    key = read(trial / "private/key.json")
    assert set(manifest) == {
        "run_id", "question", "labels", "duration", "reference", "aimpoint", "hidden_repeat"
    }
    assert (
        manifest["aimpoint"]
        == key["aimpoint"]
        == {"mode": "language-first", "brief": manifest["question"]}
    )
    assert not manifest["reference"]
    assert not (trial / "blind/Reference.wav").exists()
    assert manifest["labels"] == list("AB")
    assert manifest["hidden_repeat"] is key["hidden_repeat"] is False
    assert "matching_pair" not in read(trial / "notes.json")
    assert set(key["labels"].values()) == {0, 1}
    assert len({p.read_bytes() for p in (trial / "blind").glob("*.wav")}) == 2
    for source in key["sources"]:
        assert source["gate"] == "PASS"
        assert source["matched_lufs"] == pytest.approx(key["target_lufs"], abs=0.1)
        assert source["matched_dbtp"] <= -1
        assert (trial / "private" / source["report"]).is_file()
        assert source["comparison"]["reference_name"] == "Baseline"
        assert "score" not in source["comparison"]
        assert "Scorecard" not in (trial / "private" / source["report"]).read_text(encoding="utf8")


def test_reference_and_aligned_stereo(tmp_path, trial):
    before, sr = sf.read(trial.parent / "tone-0.wav")
    paths = [tmp_path / f"stereo-{i}.wav" for i in range(2)]
    for i, p in enumerate(paths):
        sf.write(p, np.column_stack([before, before * (1.0 - 0.3 * i)]), sr, subtype="FLOAT")
    originals = [p.read_bytes() for p in paths]
    run = tmp_path / "test"
    manifest = prepare(run, paths[0], [paths[1]], "Check balance", trial.parent / "tone-1.wav", 45)
    assert manifest["reference"]
    assert manifest["aimpoint"]["mode"] == "reference-driven"
    assert (run / "blind/Reference.wav").is_file()
    assert [p.read_bytes() for p in paths] == originals
    key = read(run / "private/key.json")
    assert key["sources"][0]["comparison"]["reference_name"] == "Reference"
    assert "score" in key["sources"][0]["comparison"]
    assert key["start_seconds"] == 45
    with pytest.raises(ValueError, match="fresh run"):
        prepare(run, paths[0], [paths[1]], "Retry")


@pytest.mark.parametrize(
    "fault", ["silence", "clip", "mono", "nan", "duration", "hash", "duplicate"]
)
def test_bad_inputs_stop_before_listening(tmp_path, trial, fault):
    base = trial.parent / "tone-0.wav"
    y, sr = sf.read(base)
    bad = {
        "silence": np.zeros_like(y),
        "clip": y * 10,
        "mono": np.column_stack([y, -y]),
        "nan": y * np.nan,
        "duration": y[:-8],
        "hash": np.random.default_rng(42).normal(0, 0.03, len(y)),
        "duplicate": y,
    }[fault]
    problem = tmp_path / "candidate.wav"
    sf.write(problem, bad, sr, subtype="FLOAT")
    with pytest.raises(ValueError):
        prepare(tmp_path / "run", base, [problem], "Check")
    assert not (tmp_path / "run/blind/manifest.json").exists()


def fill(run):
    notes = read(run / "notes.json")
    notes.update(
        listener="human",
        confidence="low",
        preferred="A",
        reason="Test judgment",
        next_test="Try a different section",
    )
    for label in notes["observations"]:
        notes["observations"][label] = {"second": 0.5, "heard": "Soft tone"}
    return notes


@pytest.fixture(scope="module")
def repeated(tmp_path_factory, trial):
    run = tmp_path_factory.mktemp("repeat") / "run"
    result = prepare(run, trial.parent / "tone-0.wav", [trial.parent / "tone-1.wav"],
                     "Which rises?", hidden_repeat=True)
    assert result["labels"] == list("ABC") and result["hidden_repeat"]
    assert "matching_pair" in read(run / "notes.json")
    return run


@pytest.mark.parametrize("legacy", [False, True])
@pytest.mark.parametrize("mode", ["pass", "miss", "inconclusive"])
def test_review_once(tmp_path, repeated, mode, legacy):
    run = Path(shutil.copytree(repeated, tmp_path / "run"))
    notes = fill(run)
    if legacy:
        del notes["uncertain"]
        for file in ("private/key.json", "blind/manifest.json"):
            data = read(run / file)
            del data["hidden_repeat"]
            save(run / file, data)
    mapping = read(run / "private/key.json")["labels"]
    if mode != "inconclusive":
        notes["matching_pair"] = next(
            [a, b]
            for a in mapping
            for b in mapping
            if a != b and (mapping[a] == mapping[b]) == (mode == "pass")
        )
    save(run / "notes.json", notes)
    result = review(run)
    assert result["repeat_check"] == mode
    assert result["outcome"] == ("provisional_preference" if mode == "pass" else "inconclusive")
    assert (result["decision"] == "human_review") == (mode == "pass")
    with pytest.raises(FileExistsError):
        review(run)


@pytest.mark.parametrize("uncertain", [False, True])
def test_direct_review(tmp_path, trial, uncertain):
    run = Path(shutil.copytree(trial, tmp_path / "run"))
    notes = fill(run)
    notes["matching_pair"] = ["A", "B"]
    save(run / "notes.json", notes)
    with pytest.raises(ValueError, match="no hidden repeat"):
        review(run)
    del notes["matching_pair"]
    if uncertain:
        notes.update(uncertain=True, preferred=None)
    save(run / "notes.json", notes)
    result = review(run)
    assert result["repeat"] is None and result["repeat_check"] == "not_requested"
    assert result["outcome"] == ("inconclusive" if uncertain else "provisional_preference")
    assert result["decision"] == ("retest_or_tie" if uncertain else "human_review")


@pytest.mark.parametrize("hidden", [False, True])
def test_brief_reaches_listener_and_review(tmp_path, trial, monkeypatch, hidden):
    brief = tmp_path / "private-name.txt"
    brief.write_text(
        "Warm vowels. Clear endings. Keep the singer’s phrasing.\n", encoding="utf-8-sig"
    )
    run = tmp_path / "run"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "mixlab",
            "prepare",
            str(run),
            "--brief-file",
            str(brief),
            "--focus",
            "Diction",
            "--question",
            "Which ending carries?",
            "--baseline",
            str(trial.parent / "tone-0.wav"),
            "--candidate",
            str(trial.parent / "tone-1.wav"),
            *(["--hidden-repeat"] if hidden else []),
        ],
    )
    main()
    manifest = read(run / "blind/manifest.json")
    expected = {
        "mode": "language-first",
        "focus": "Diction",
        "brief": brief.read_text(encoding="utf-8-sig").strip(),
    }
    assert manifest["aimpoint"] == expected
    assert brief.name not in json.dumps(manifest)
    notes = fill(run)
    notes["preferred"] = None
    mapping = read(run / "private/key.json")["labels"]
    assert manifest["hidden_repeat"] is hidden
    if hidden:
        notes["matching_pair"] = next(
            [a, b] for a in mapping for b in mapping if a != b and mapping[a] == mapping[b]
        )
    save(run / "notes.json", notes)
    result = review(run)
    assert result["aimpoint"] == expected
    assert result["outcome"] == "tie"


@pytest.mark.skipif(not shutil.which("node"), reason="Node is optional for Python-only installs")
def test_native_audition_shares_only_blind_prompt_and_clips(trial):
    script = """
      import {audition} from './mixlab/listen.mjs';
      const log = [];
      await audition({cwd: process.cwd(), write: x => log.push(x),
        emitAudio: async x => log.push(x.startsWith('data:audio/wav;base64,UklG'))}, process.argv[1]);
      console.log(JSON.stringify(log));
    """
    output = subprocess.check_output(
        ["node", "--input-type=module", "-e", script, str(trial)], cwd=Path(__file__).parents[1]
    )
    manifest = read(trial / "blind/manifest.json")
    assert json.loads(output) == [
        {
            "trial": manifest["run_id"],
            "question": manifest["question"],
            "aimpoint": manifest["aimpoint"],
            "hidden_repeat": False,
        },
        "A",
        True,
        "B",
        True,
    ]


def test_hybrid_reference_is_audible_only(tmp_path, trial):
    run = tmp_path / "trial"
    base = trial.parent / "tone-0.wav"
    manifest = prepare(
        run,
        base,
        [trial.parent / "tone-1.wav"],
        "How does the note end?",
        reference=base,
        brief="Listen for taper only.",
    )
    assert manifest["aimpoint"]["mode"] == "hybrid"
    assert (run / "blind/Reference.wav").is_file()
    for source in read(run / "private/key.json")["sources"]:
        assert source["comparison"]["reference_name"] == "Baseline"
        assert "score" not in source["comparison"]


@pytest.mark.parametrize(
    "options",
    [
        {"mode": "hybrid"},
        {"mode": "reference-driven"},
        {"brief": " "},
        {"focus": " "},
        {"mode": "unknown"},
        {"mode": "language-first", "reference": Path("unwanted.wav")},
    ],
)
def test_invalid_brief_stops_before_reading_audio(tmp_path, options):
    with pytest.raises(ValueError):
        prepare(tmp_path / "run", Path("missing.wav"), [Path("other.wav")], "Listen", **options)
    assert not (tmp_path / "run").exists()


def test_three_plus_one(tmp_path, trial):
    path = trial.parent / "tone-0.wav"
    x, sr = sf.read(path)
    other = tmp_path / "third.wav"
    sf.write(other, x[::-1], sr)
    run = tmp_path / "three"
    manifest = prepare(
        run, path, [trial.parent / "tone-1.wav", other], "Which rises?", hidden_repeat=True
    )
    assert manifest["labels"] == list("ABCD")
    assert len({p.read_bytes() for p in (run / "blind").glob("*.wav")}) == 3
    save(run / "notes.json", fill(run))
    manifest["hidden_repeat"] = False
    save(run / "blind/manifest.json", manifest)
    with pytest.raises(ValueError, match="repeat design"):
        review(run)


def test_changed_brief_and_legacy_run(tmp_path, trial):
    run = Path(shutil.copytree(trial, tmp_path / "run"))
    save(run / "notes.json", fill(run))
    manifest = read(run / "blind/manifest.json")
    manifest["aimpoint"]["brief"] = "Changed goal"
    save(run / "blind/manifest.json", manifest)
    with pytest.raises(ValueError, match="aimpoint changed"):
        review(run)
    assert not (run / "review.json").exists()
    for path in (run / "blind/manifest.json", run / "private/key.json"):
        data = read(path)
        del data["aimpoint"]
        save(path, data)
    assert review(run)["aimpoint"] is None


def test_integrity_and_incomplete_notes(tmp_path, trial):
    run = Path(shutil.copytree(trial, tmp_path / "run"))
    with pytest.raises(ValueError):
        review(run)
    notes = fill(run)
    notes["observations"]["A"]["second"] = 3
    save(run / "notes.json", notes)
    with pytest.raises(ValueError, match="timestamps"):
        review(run)
    save(run / "notes.json", fill(run))
    (run / "blind/A.wav").write_bytes(b"another recording")
    with pytest.raises(ValueError, match="changed"):
        review(run)
    assert not (run / "review.json").exists()


def test_missing_bridge_never_loads_a_stale_copy(tmp_path, monkeypatch):
    (tmp_path / "superrack_mcp_server.py").write_text(
        "raise AssertionError('loaded a stray MCP server')\n", encoding="utf-8"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr("mixlab.BRIDGE", tmp_path / "missing" / "superrack_mcp_server.py")
    with pytest.raises(SystemExit, match="git submodule update --init"):
        runpy.run_module("mixlab.superrack")


def test_mcp_on_saved_copy(tmp_path):
    fixture = runpy.run_path(str(BRIDGE.parents[1] / "tests/test_superrack_mcp_server.py"))
    session = tmp_path / "test #1.sprk"
    fixture["create_minimal_superrack_db"](session, include_f6=True)
    original = session.read_bytes()
    assert rpc()["name"] == "superrack-bridge"
    report = rpc("inspect_superrack_session", {"path": str(session)})
    assert report["integrity_check"] == "ok" and report["foreign_key_check_count"] == 0
    assert report["counts"]["plug"] == 1
    assert session.read_bytes() == original


def test_track_label_is_not_the_last_take(tmp_path):
    file = tmp_path / "practice.rpp"
    file.write_text(
        '<REAPER_PROJECT 0.1\n  MARKER 1 12.5 "Chorus" 0 0\n'
        '  <TRACK\n    NAME "Lead"\n    <ITEM\n      NAME "Take 3"\n'
        '      <SOURCE WAVE\n        FILE "missing.wav"\n      >\n    >\n  >\n>\n',
        encoding="utf-8",
    )
    info = inspect_reaper(file)
    assert info["markers"] == [{"start_seconds": 12.5, "name": "Chorus"}]
    assert info["tracks"] == [
        {"number": 1, "name": "Lead", "media": 1, "missing": [str(tmp_path / "missing.wav")]}
    ]


def test_session_shows_one_based_routing_and_fx(tmp_path):
    path = tmp_path / "fx.rpp"
    path.write_text(
        '<REAPER_PROJECT\n <TRACK\n NAME "Vocal"\n >\n'
        ' <TRACK\n NAME "Vocal Reverb"\n AUXRECV 0 0\n >\n>\n',
        encoding="utf-8",
    )
    info = inspect_reaper(path)
    bus = info["buses"][0]
    assert (bus["number"], bus["role"], bus["members"]) == (2, "fx", [1])
    assert info["routing_notes"][0]["number"] == 2


def test_bus_evidence_appears_only_after_review(tmp_path):
    sr = 48_000
    t = np.arange(sr * 2) / sr
    voice = 0.15 * np.sin(2 * np.pi * 440 * t)
    bright = 0.06 * np.sin(2 * np.pi * 8000 * t)
    baseline = tmp_path / "baseline.wav"
    candidate = tmp_path / "candidate.wav"
    reference = tmp_path / "ref.wav"
    sf.write(baseline, voice + 1.05 * bright, sr)
    sf.write(candidate, voice + bright, sr)
    sf.write(reference, voice + 0.1 * bright, sr)
    folder = tmp_path / "stems"
    folder.mkdir()
    sf.write(folder / "Singer.wav", voice, sr)
    sf.write(folder / "Kit.wav", bright, sr)
    topology = tmp_path / "groups.yaml"
    topology.write_text("vocals: [Singer]\ndrums: [Kit]\n", encoding="utf-8")
    run = tmp_path / "trial"
    manifest = prepare(
        run,
        baseline,
        [candidate],
        "Listen to the top end",
        reference,
        stems=[("1", str(folder))],
        topology=topology,
    )
    assert set(p.name for p in (run / "blind").iterdir()) == {
        "A.wav",
        "B.wav",
        "Reference.wav",
        "manifest.json",
    }
    assert "drums" not in json.dumps(manifest)
    assert "Kit" not in (run / "notes.json").read_text(encoding="utf-8")
    save(run / "notes.json", fill(run))
    result = review(run)
    for source in result["sources"].values():
        if source["role"] == "baseline":
            assert "bus_analysis" not in source
            continue
        assert (run / source["bus_analysis"]).is_file()
        issue = next(i for i in source["bus_estimates"] if i["issue"] == "high_frequency_harshness")
        assert issue["contributors"][0]["bus"] == "drums"


def test_reject_unaligned_stems(tmp_path, trial):
    stems = tmp_path / "stems"
    stems.mkdir()
    sf.write(stems / "Kick.wav", np.ones(512) * 0.2, 44100)
    with pytest.raises(ValueError, match="same section"):
        prepare(
            tmp_path / "trial",
            trial.parent / "tone-0.wav",
            [trial.parent / "tone-1.wav"],
            "Check the attack",
            stems=[("0", str(stems))],
        )
    assert not (tmp_path / "trial").exists()
