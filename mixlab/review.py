"""Lock timestamped listening notes before revealing source identities."""

import hashlib
import json
from itertools import combinations
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    second: float = Field(ge=0, allow_inf_nan=False, strict=True)
    heard: Text


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid")
    run_id: str
    listener: Literal["gpt-6.3-astra", "human"]
    observations: dict[str, Observation]
    matching_pair: tuple[str, str] | None = None
    uncertain: bool = Field(default=False, strict=True)
    preferred: str | None
    confidence: Literal["low", "medium", "high"]
    reason: Text
    next_test: Text


def review(run: Path):
    blind = run / "blind"
    manifest = json.loads((blind / "manifest.json").read_text(encoding="utf-8"))
    notes = Review.model_validate_json((run / "notes.json").read_text(encoding="utf-8-sig"))
    labels = set(manifest["labels"])
    if notes.run_id != manifest["run_id"] or set(notes.observations) != labels:
        raise ValueError("Review must cover every label in this run")
    if any(o.second >= manifest["duration"] for o in notes.observations.values()):
        raise ValueError("Use timestamps within the listening excerpt")
    if notes.preferred is not None and notes.preferred not in labels:
        raise ValueError("Preferred must be a blind label or null")
    if notes.uncertain and notes.preferred is not None:
        raise ValueError("Set preferred to null when uncertain")
    pair = set(notes.matching_pair or [])
    if notes.matching_pair is not None and (len(pair) != 2 or not pair <= labels):
        raise ValueError("Choose two distinct labels for the repeat, or null if unsure")
    key = json.loads((run / "private" / "key.json").read_text(encoding="utf-8"))
    if key["run_id"] != notes.run_id or key["question"] != manifest["question"]:
        raise ValueError("Wrong answer key or altered question")
    # Older runs stored only a question. Both sides must agree for new runs.
    if key.get("aimpoint") != manifest.get("aimpoint"):
        raise ValueError("The listening aimpoint changed. Start a new run")
    mapping = key["labels"]
    if labels != set(mapping) or manifest["reference"] != any(
        s["role"] == "reference" for s in key["sources"]
    ):
        raise ValueError("The blind labels or reference changed. Start a new run")
    # Legacy packs always contained exactly one hidden repeat.
    hidden = key.get("hidden_repeat", True)
    count = len(key["sources"]) - int(manifest["reference"])
    if (
        not isinstance(hidden, bool)
        or manifest.get("hidden_repeat", True) is not hidden
        or set(mapping.values()) != set(range(count))
        or len(mapping) != count + int(hidden)
    ):
        raise ValueError("The repeat design changed. Start a new run")
    if pair and not hidden:
        raise ValueError("This trial has no hidden repeat")
    files = {**mapping, **({"Reference": -1} if manifest["reference"] else {})}
    for label, index in files.items():
        digest = hashlib.sha256((blind / f"{label}.wav").read_bytes()).hexdigest()
        if digest != key["sources"][index]["sha256"]:
            raise ValueError(f"Listening copy {label} changed. Start a new run")
    repeat = None
    consistency = "not_requested"
    if hidden:
        repeat = next([a, b] for a, b in combinations(mapping, 2) if mapping[a] == mapping[b])
        consistency = "inconclusive" if not pair else "pass" if pair == set(repeat) else "miss"
    outcome = "inconclusive"
    if not notes.uncertain and consistency in ("pass", "not_requested"):
        outcome = "provisional_preference" if notes.preferred else "tie"
    result = {
        "question": key["question"],
        "aimpoint": key.get("aimpoint"),
        "outcome": outcome,
        "review": notes.model_dump(mode="json"),
        "repeat": repeat,
        "repeat_check": consistency,
        "decision": "human_review"
        if outcome == "provisional_preference"
        else "retest_or_tie",
        "sources": {
            label: {
                "path": key["sources"][index]["path"],
                "role": key["sources"][index]["role"],
                "report": "private/" + key["sources"][index]["report"],
                "source_second": key["start_seconds"] + notes.observations[label].second,
            }
            for label, index in mapping.items()
        },
    }
    # Existing runs can predate the bus analysis integration. Reveal only what
    # was actually measured and keep stem identities out of the blind pass.
    for label, index in mapping.items():
        source = key["sources"][index]
        if source.get("bus_analysis"):
            entry = result["sources"][label]
            entry["bus_analysis"] = "private/" + source["bus_analysis"]
            entry["bus_estimates"] = source["comparison"]["contribution_analysis"]
    with (run / "review.json").open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, allow_nan=False)
    return result
