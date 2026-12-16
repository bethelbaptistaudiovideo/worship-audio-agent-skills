# Render Waves comparisons without opening a DAW

Use `mixlab render` to compare settings on the same isolated 48 kHz mono WAV. This command hosts the installed Waves plugins directly. It never opens a plugin editor, connects to an audio device or edits a REAPER or SuperRack session. A separate worker loads WaveShell once per batch and creates fresh effects for each variant.

Use [REAPER](reaper-to-superrack-iteration.md) for stereo, buses, automation, external sidechains, native preset recall and validation in the band mix. A headless render does not reproduce the project's routing, input trims, faders or other inserts.

## Requirements

- Windows x64 and the [Mix Lab setup](mix-lab.md) with the pinned Sounding.Board Python environment. The renderer uses NumPy, SoundFile and the Python standard library.
- Waves installed and licensed locally, with `WaveShell1-VST3 16.7_x64.vst3` under the system Common Files VST3 folder. Normal Waves services must be available to the worker. There is no substitute DSP if the shell or a component cannot load.
- A supported mono component from the table below. The exact names come from the VST3 factory. These controls illustrate the JSON format. Choose values for the source and gain structure.

| Component | Example settings |
| --- | --- |
| `PSE Mono` | `{"Threshold": -45, "Range": -4, "Release": "Medium"}` |
| `F6-RTA Mono` | `{"HPF On/Off": "On", "HPF Freq": 75}` |
| `Sibilance-Live Mono` | `{"Detection": 40, "Threshold": -28, "Range": -3, "Mode": 75}` |
| `RVox Mono` | `{"Gate": "-Inf dB", "Compression": -8, "Gain": -8}` |
| `Q1 Mono` | `{"Band 1 On/Off": "In", "Band 1 Frq": 850, "Band 1 Gain": -3}` |
| `RCompressor Mono` | `{"Threshold": -24, "Ratio": 3}` |

## First comparison

Run from the checkout root. Put an approved dry WAV at `.mixlab/take.wav` or supply its actual path. The [example recipe](../mixlab/mono-example.json) needs at least six seconds of audio. It changes only the RVox Compression control. Use a fresh output directory for each run.

```powershell
$py = '.\external\Sounding.Board\.venv\Scripts\python.exe'
& $py -m mixlab render .mixlab/render-01 --source .mixlab/take.wav --recipe mixlab/mono-example.json
if ($LASTEXITCODE -ne 0) { throw 'Check the renderer error before preparing a trial.' }
& $py -m mixlab prepare .mixlab/listen-01 --start 1 --baseline .mixlab/render-01/baseline.wav --candidate .mixlab/render-01/more-control.wav --brief-file workflows/lead-vocal-brief.txt --focus 'Natural dynamics' --question 'Which take keeps the quiet words clear without bringing up the breaths?'
```

The example assumes the file starts at project time zero. Set `prepare --start` to the actual project time of the excerpt. Follow the [blind listening procedure](mix-lab.md#listen-before-revealing) after preparation. Keep the rendered audio, reports and personal recipes in an ignored private folder. All WAVs are unnormalized until listening preparation.

## Edit a private recipe

- `start` is the first output sample's location in seconds from the start of the source file. `seconds` is the printed duration, from 1 to 60 seconds. `preroll` uses up to five preceding seconds to settle the effects. It cannot exceed `start`. Use zero at the start of a file.
- `chain` lists unique component names and their initial settings in signal order. Bypass defaults to `"Off"`. Other unspecified controls keep their fresh instance defaults. Use a number in the displayed unit, with frequencies in Hz. For switches, use the exact display string. The mapper can select the current, minimum, midpoint and maximum switch values. Numeric controls must be monotonic and the requested display value must be reachable.
- `variants` maps output labels to per-plugin settings that override the chain. An empty object uses the unchanged chain. To skip an effect in one variant, override that component with `{"Bypass": "On"}`. Use short, distinct labels made of letters, digits, hyphens or underscores. The dry label is reserved.
- The worker sets the controller, passes automation on the first block, compensates each plugin's reported latency and checks the controller readout. It writes 32-bit float WAVs, including `reference-dry.wav`. The private `report.json` records paths, recipe, component IDs, formatted settings, timing, sample peaks and SHA-256 hashes of the float samples. The worker verifies each saved file against memory.
- Invalid input, unreachable settings, near-silent or clipped final files, a native fault or the 180-second timeout stop publication. Check licensing and source bounds or split a large batch. Use the artifact gates and matched listening in `prepare` before drawing musical conclusions.

## Verification

Run `& $py -m pytest -q tests/test_render.py` for the portable tests. To exercise all six licensed plugins with a generated mono signal, run the following in a fresh PowerShell session.

```powershell
$env:MIXLAB_TEST_WAVES = '1'
& $py -m pytest -q tests/test_render.py -k installed_waves
```

The native test checks each plugin's contribution, a repeated chain, bypass alignment and a changed parameter. Repeat it when extending the supported set. It establishes processing behavior on the tested machine. Confirm musical choices separately and recheck the host-specific settings before any live handoff.

The Windows binding follows Steinberg's [VST3 interfaces](https://github.com/steinbergmedia/vst3_pluginterfaces/tree/4f547e8e102b47de4a8b8aaf343c73b700786372) under the [included MIT notice](../mixlab/VST3-LICENSE.txt). Neither Waves binaries nor licenses are distributed here.
