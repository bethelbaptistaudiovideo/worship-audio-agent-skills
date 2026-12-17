# Mix Lab

Use the musical goal and engineering rules to plan each pass. Sounding.Board measures renders, Astra listens blind, and the engineer decides what to keep. This applies to headless channel work and full mixes. SuperRack verification stays separate.

## Vocal decision authority

For vocal work, use the [Sunday Vocal Formula guide](../skills/live-worship-mix-engineering/references/vocal-engineering.md) as the sole default engineering approach. It captures our application of Worship Sound Guy (WSG) teaching. This policy covers fresh chains, troubleshooting and vocal decisions within a mix. Other instruments retain their own methods.

| Role | Responsibility |
|---|---|
| Engineer | Sets the goal, can explicitly choose a different approach and decides what to keep. Honor confirmed preferences within their scope. Live changes still require separate authorization. |
| WSG vocal guide | Determines which issue to investigate, the processing role and the order of checks. Record the applicable rule and passage in the private log. |
| Waves and host skills | Implement the selected role, verify settings, compatibility and routing, and preserve reversibility. Retain all technical safety checks. |
| Sounding.Board and diagnostics | Check integrity and measure changes. Flag missing evidence. No metric or similarity score selects a preferred sound. |
| Astra | Listen blind to the authorized clips against the written brief. Report audible differences and uncertainty. Keep the engineering rationale out of the listening pass. |

When instructions conflict, use this division of roles. Skip generic plugin surveys, prescribed numbers of variants and alternative teaching frameworks unless the engineer requests them. Saved presets and reference audio can supply comparisons. They do not dictate a new vocal chain. If the guide lacks a relevant principle, state the gap and preserve the baseline. Label any proposed extension separately for the engineer to consider.

For example, a sharp line might suggest a de-esser in a generic troubleshooting chart. Check whether the sound persists on the vowel (V12 or V15) or occurs only on the consonant (V13) before choosing the processor. After reveal, reconsider the diagnosis if the change met a meter target but hurt the lyric.

## Rule-based iteration

1. **Listen in context.** Write the brief first. Listen across the requested channel or mix, including quiet and strong sections. Name the quality to preserve. For a full mix, identify what most affects the song before isolating a track. Keep a solo assignment scoped to that channel.
2. **Choose applicable rules.** For vocals start with the [shared vocal engineering guide](../skills/live-worship-mix-engineering/references/vocal-engineering.md). Record the applicable rule IDs and why they fit. Consult optional local notes for additional context. Distinguish documented limits, contextual examples and ear-only criteria. Leave unsupported targets unknown. A reference recording is optional and should answer a specific question.
3. **Choose the process.** For a new vocal chain follow the [ordered vocal build](../skills/live-worship-mix-engineering/references/vocal-engineering.md#ordered-vocal-build) from the dry mic, logging one row per stage. Apply steps 4–6 to proposed changes and review the complete chain at the end. For troubleshooting, rank up to three audible issues by musical importance. Zero is valid. For each, name the passage, plausible cause, alternative explanation and evidence that would distinguish them. Measure the original path before any listening normalization. Use the same time windows and signal points after each change. Record missing measurements explicitly.
4. **Test a change.** Start with the highest priority. Make a reversible adjustment with a predicted benefit and a specific reason to undo it. For a coherent mix pass, related moves can travel together. Attribute results to the whole pass until a separate test isolates the cause. Render, check integrity and remeasure. Preserve the original and the last accepted version.
5. **Listen blind.** Use the written brief and one audible question below. Keep the rule, settings, meter readings, expected result and key private. Compare against the current baseline at matched loudness, then check a contrasting passage. An existing blind trial goes straight to listening without opening the technical log.
6. **Decide and reassess.** After reveal, compare listening notes with the measurements and the undo condition. A number alone cannot establish a musical improvement. Preserve the baseline on a tie, missed repeat or uncertainty. If a symptom persists, revisit the diagnosis before changing another setting. Reassess the whole requested scope after each pass. Stop when the brief is met, further benefit is unreliable or the next diagnosis needs evidence you lack. Record remaining uncertainties and any human decision separately.

### Private pass record

Keep this record in the private run directory, separate from the blind manifest and listener notes. Use one row per issue and append the conclusion after reveal.

| Priority and passage | Rule and source | What I hear and possible causes | Measurement point, units and baseline | Test and undo condition | Remeasurement | Blind outcome and contrast | Decision and next step |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

For example, if the word after a loud note disappears, compare the dry and processed syllables with the held vowel. Check compressor recovery if the problem appears after processing. If the dip already exists at the mic, investigate delivery or distance. Ask the listener only whether the following word is easier to follow.

## Ask Codex for a trial

> Compare my aligned verse renders blind with Astra. Which makes the lyric easier to follow without losing the congregation between phrases? Give me the time of the clearest difference and one change to try.

Name the approved renders or the prepared run in the request. Codex should handle the steps below. The local preparation and review commands make no network requests. Native listening passes the selected audio to the active model in Codex. It uses no separate API key. Keep private recordings and licensed references local unless authorized for this use. Files in a run include source paths and measurements. Store them under the ignored `.mixlab/` directory or a private render drive.

## Choose the listening goal

Start with the user's words. Describe the role of the source, the quality to preserve and one audible tradeoff. For a natural worship lead, try the [short example brief](lead-vocal-brief.txt). Adapt it to the singer and confirmed local preferences. Keep names, settings, expected winners and personal history out of the listener text. The brief, focus and question go to the listener.

| Mode | When to use it | What the listener hears |
| --- | --- | --- |
| `language-first` | Default without a reference. Judge the change against the written goal. | Two randomized, matched clips by default |
| `hybrid` | A brief plus an authorized excerpt for one trait. State what to borrow and what to ignore. | The anchor first, then the same blind procedure |
| `reference-driven` | Explicitly match a comparable recording. Check source role, register and section. | The reference first, then the blind procedure |

Use `--brief` for inline text or `--brief-file` for reusable UTF-8 text. Mix Lab stores a snapshot. When neither is supplied the required `--question` doubles as a short brief. Adding `--reference` selects hybrid with a brief or reference-driven with a question alone. Override with `--mode` if needed. Both audio modes require a reference. Language-first rejects one. Always supply an aligned baseline and at least one candidate.

Write one `--focus` and a specific question per trial. For a vocal, assess warmth, quiet-word clarity, expression, level consistency, sibilance, singer identity and congregational fit independently as appropriate. Use a solo passage for diction and the band for placement. Keep the same brief across sections and check a contrasting section before recommending a setting.

## Prepare one phrase

For a saved REAPER project, run `& .\external\Sounding.Board\.venv\Scripts\python.exe -m mixlab session 'path\to\mix.rpp'`. Sounding.Board reads mixer labels, media paths, named markers, folders and receives without opening the DAW. The output lists inferred buses and member track numbers starting at 1. Check routing notes against the actual sends and folder layout. Use a marker as a starting point and verify the exact phrase before rendering.

For an isolated 48 kHz mono WAV and supported plugins, use [headless Waves rendering](headless-waves.md) to print a baseline and variants. Use the [REAPER workflow](reaper-to-superrack-iteration.md) for session routing, stereo, automation, other plugins and full-mix confirmation. Keep the source file offset distinct from the project time passed to `prepare --start`.

Compare one baseline and one candidate by default. Ask a direct question about the same audible event in A and B. Separate detecting a difference from preferring it. Use original measurements for absolute level changes because playback matching can remove them. Verify identical time bounds, playback alignment, track FX and routing. Use a fresh directory for each section and pair. The listening tool accepts mono or stereo WAV excerpts of 1–60 seconds. The compared renders must have the same frame count, channel count and sample rate. A separate reference can be a comparable phrase from another recording.

```powershell
$py = '.\external\Sounding.Board\.venv\Scripts\python.exe'
$run = '.mixlab/verse-01'
& $py -m mixlab prepare $run --start 306 --baseline 'renders/current.wav' `
    --candidate 'renders/gentle.wav' `
    --brief-file workflows/lead-vocal-brief.txt --focus 'Diction' `
    --question 'Which version keeps the consonants clear without sounding lispy?'
```

For a deliberate multiway comparison, supply up to six `--candidate` arguments. Add `--hidden-repeat` to include one randomized duplicate for a consistency check. A baseline, two candidates and this flag give three versions plus one repeat. An optional reference stays separate. Existing runs without a `hidden_repeat` field retain their original repeat check.

`--start` records the source timeline offset in seconds. It does not trim the files. Language-first and hybrid retain Sounding.Board deltas relative to the baseline for diagnosis after listening. Only reference-driven produces a similarity scorecard against the target WAV. Technical similarity cannot establish a musical preference.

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

The listener fills in `notes.json` before opening `private/`. Preserve the run ID. Set `listener` to `gpt-6.3-astra` or `human`. For each label give a clip-relative `second` and a concrete description in `heard`. Set `preferred` to a label or null for a tie. If you cannot judge reliably, use `preferred: null` and `uncertain: true`. Only fill in `matching_pair` when the template includes it. Give two labels or null if unsure. Record confidence, the reason and one reversible next test.

```powershell
& $py -m mixlab review $run
```

Review validates the notes, trial design and WAV hashes and writes `review.json` once. It reveals the source times, any duplicate and links to Sounding.Board HTML reports. Read `private/key.json` only after the trial. Compare the predicted benefit with the measurements, compensation and observed tradeoffs on another passage.

Default reviews report `repeat_check: not_requested`. A choice gives `provisional_preference`, a confident lack of preference gives `tie`, and uncertainty gives `inconclusive`. An optional missed or unknown repeat also makes the outcome inconclusive. One correct repeat can happen by chance. Keep the baseline on uncertainty or a tie. Ask for human review if subtle differences matter. If audio is unavailable, leave listening pending.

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
