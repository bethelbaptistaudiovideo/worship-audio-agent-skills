# Mix Lab

Use a short, repeatable listening trial to decide what to change in REAPER. Sounding.Board measures the renders, Astra listens to the clips, and the engineer decides which change to keep. SuperRack inspection checks the resulting session separately.

## Ask Codex for a trial

> Compare my aligned verse renders blind with Astra. Which makes the lyric easier to follow without losing the congregation between phrases? Give me the time of the clearest difference and one change to try.

Name the approved renders or the prepared run in the request. Codex should handle the steps below. The local preparation and review commands make no network requests. Native listening passes the selected audio to the active model in Codex. It uses no separate API key. Keep private recordings and licensed references local unless authorized for this use. Files in a run include source paths and measurements. Store them under the ignored `.mixlab/` directory or a private render drive.

## Prepare one phrase

For a saved REAPER project, run `& .\external\Sounding.Board\.venv\Scripts\python.exe -m mixlab session 'path\to\mix.rpp'`. Sounding.Board reads mixer labels, media paths, named markers, folders and receives without opening the DAW. The output lists inferred buses and member track numbers starting at 1. Check routing notes against the actual sends and folder layout. Use a marker as a starting point and verify the exact phrase before rendering.

For an isolated 48 kHz mono WAV and supported plugins, use [headless Waves rendering](headless-waves.md) to print a baseline and variants. Use the [REAPER workflow](reaper-to-superrack-iteration.md) for session routing, stereo, automation, other plugins and full-mix confirmation. Keep the source file offset distinct from the project time passed to `prepare --start`.

Compare one known-good baseline and one to six alternatives. Verify identical time bounds, playback alignment, track FX and routing. Use a fresh directory for every section. The listening tool accepts mono or stereo WAV excerpts of 1–60 seconds. The compared renders must have the same frame count, channel count and sample rate. A separate reference can be a comparable phrase from another recording.

```powershell
$py = '.\external\Sounding.Board\.venv\Scripts\python.exe'
$run = '.mixlab/verse-01'
& $py -m mixlab prepare $run --start 306 --baseline 'renders/current.wav' `
    --candidate 'renders/gentle.wav' --candidate 'renders/stronger.wav' `
    --question 'Which version keeps the consonants clear without sounding lispy?'
```

`--start` records the source timeline offset in seconds. It does not trim the files. Add `--reference 'renders/target.wav'` for an audible anchor and a Sounding.Board comparison. Otherwise the baseline is the measurement reference. Use the same passage and change one control per test when diagnosing cause.

The workflow checks signal integrity, mono cancellation, duplicate inputs and the existing static detector. Suspect sections stop the trial. Check the render and the suspect window, since the detector can flag a musical change. Listening copies use a common target of at most −18 LUFS with at least 1 dB of estimated true-peak headroom. The tool verifies the printed WAVs within 0.1 LU of the target. Originals remain untouched. Source reports describe original levels. The listening copies use compensated levels.

### Locate an issue with aligned stems

When a mix has matching stems, add `--stems 0 'renders/current-stems'` for the baseline and `--stems 1 'renders/gentle-stems'` for the first candidate. Repeat with the candidate number in command order. Each folder should contain only that mix's mono or stereo WAV stems, printed over the same time range and at their actual levels. Keep the master and reference outside these folders. Include either a bus print or its children to avoid counting audio twice. The optional `--topology 'external/Sounding.Board/examples/worship_topology.yaml'` overrides the default bus rules. Put FX rules first to distinguish Vocal Delay from a vocal stem.

The stems stay local. Only the blind mix copies and any authorized audible reference go to the listener. After review, inspect each source's `bus_analysis` JSON, including unmatched and ambiguous assignments. When the master triggers an issue relative to its reference, `bus_estimates` identifies which supplied groups to check first. For harshness, Sounding.Board weights each stem's 7–10 kHz fraction by its mean-square level before adding the results per bus. Shares are estimates among the matched stems. Confirm a suspected cause with a level-matched full-mix rerender. If the goal is to diagnose the baseline itself, include an independent reference.

## Listen before revealing

Use GPT-6.3 Astra in a Codex session with audio support. In the Node REPL, run the following with the prepared directory. Only read `blind/manifest.json` and the blank `notes.json` before listening. The helper emits the labeled reference first when provided, followed by the randomized clips. Pass an array of labels as the third argument to replay selected clips or limit what is shared.

```js
const { pathToFileURL } = await import("node:url")
const { audition } = await import(pathToFileURL(nodeRepl.cwd + "/mixlab/listen.mjs").href)
await audition(nodeRepl, ".mixlab/verse-01")
```

The listener fills in `notes.json` before opening `private/`. Preserve the run ID. Set `listener` to `gpt-6.3-astra` or `human`. For each label give a clip-relative `second` and a concrete description in `heard`. Use a two-label array for `matching_pair` or null if unsure. Set `preferred` to a label or null for a tie, `confidence` to low, medium or high, then give the reason and one reversible next test.

```powershell
& $py -m mixlab review $run
```

Review validates the notes and WAV hashes and writes `review.json` once. It reveals the duplicate, source times and links to Sounding.Board HTML reports. The local `private/key.json` includes original measurements, comparison deltas, compensation, printed loudness and peak estimates. Read it only after the trial. A miss, tie or uncertainty calls for a new trial or human listening. One correct repeat can happen by chance. Keep the engineer's final taste call distinct from the reference score and the model's judgment.

## Iterate and check a session copy

Use the revealed time to audition the full mix and check stems with `mix-render-diagnostics`. Change one parameter in REAPER, print the same passage, and try a new blind order. Verify the choice on a second passage. For example, check the verse after improving a crowded chorus. Keep any approved settings with the private run log.

After the engineer selects the chain, follow the [transfer checklist](reaper-to-superrack-iteration.md#handoff-checklist). For a saved SuperRack copy, the CLI calls the same MCP adapter as Codex.

```powershell
& $py -m mixlab inspect 'D:\Sessions\review-copy.sprk' --rack 'Vocal'
```

Check integrity, warnings, plugin order, active bypass, sidechains, latency and snapshot recall against the intended chain. Inspection does not import presets, recall snapshots or modify live state. The adapter uses newline-delimited stdio and supports explicit offline session paths, including Windows paths containing a hash sign.

The project adapter loads the server from [the pinned bridge repository](../external/waves-superrack-mcp/docs/superrack-mcp.md). If that checkout is missing, run `git submodule update --init external/waves-superrack-mcp` from the project root and repeat `mixlab doctor`. Keep local copies of older server scripts outside the active skills.

## Set up another Windows checkout

Run from the repository root with Git access to both submodules, Python 3.12 and uv installed.

```powershell
git submodule update --init
uv sync --locked --project external/Sounding.Board
& .\mixlab\setup.ps1
$py = '.\external\Sounding.Board\.venv\Scripts\python.exe'
& $py -m mixlab doctor
codex mcp get superrack --json
& $py -m pytest -q tests external/Sounding.Board/tests
```

Setup links local skills via a Windows junction and adds a project-scoped SuperRack entry for trusted Codex sessions. It leaves global settings alone. Reopen the project in a fresh session to pick up newly registered tools. The CLI works independently. The Python environment is for offline analysis. Retain the configured REAPER Python for host operations.

For a synthetic sound check, run `& $py -m mixlab.demo .mixlab/sound-check`, then audition and review `.mixlab/sound-check/trial`. Use a new path to repeat the test.

The parent repository records the exact Git revisions under `external/`. To refresh, review upstream changes, update the two submodules from their organization default branches, sync with the updated lockfile, stage the new Git links, and repeat the checks. Keep local development branches in their separate checkouts.
