"""A short synthetic trial to verify native listening without private recordings."""

import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

from .prepare import prepare


def demo(folder):
    folder.mkdir(parents=True, exist_ok=False)
    sr = 44100
    t = np.arange(sr * 3) / sr
    for i, notes in enumerate(((392, 440, 494, 554), (554, 494, 440, 392))):
        samples = np.zeros_like(t)
        for n, hz in enumerate(notes):
            local = t - (0.15 + n * 0.68)
            active = (local >= 0) & (local < 0.6)
            phase = 2 * np.pi * hz * local[active]
            envelope = np.sin(np.pi * local[active] / 0.6) ** 2
            samples[active] = (
                (0.18 + 0.12 * i)
                * envelope
                * (np.sin(phase) + 0.24 * np.sin(phase * 2) + 0.06 * np.sin(phase * 3))
            )
        sf.write(folder / f"tone-{i}.wav", samples, sr, subtype="PCM_24")
    return prepare(
        folder / "trial",
        folder / "tone-0.wav",
        [folder / "tone-1.wav"],
        "Describe the pitch direction of each phrase. Which two sound alike?",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(demo(parser.parse_args().folder))
