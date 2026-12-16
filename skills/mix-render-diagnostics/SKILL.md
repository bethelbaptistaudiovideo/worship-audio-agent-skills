---
name: mix-render-diagnostics
description: Analyze rendered audio, stems, references, and delivery exports to diagnose mix issues and guide repeatable next tests. Use when comparing existing WAV/FLAC/MP3/AAC render files, source/candidate/reference audio, section-level worship mix renders, stems, vocal/band/drum/bus/livestream files, artifact gates, loudness/spectrum/dynamics/mono/codec checks, vocal masking, transient punch, reverb tail buildup, candidate reports, or delivery-risk analysis.
---

# Mix Render Diagnostics

## Purpose

Use this skill to turn rendered audio evidence into repeatable diagnostic decisions: what changed, what failed, what still needs listening, and what next reversible test should be run.

This skill starts after audio files exist. It does not operate DAWs, modify plugin chains, manage REAPER render settings, or edit SuperRack sessions. If the source is still inside a host, first use the relevant host skill to create trustworthy WAVs or stems; for REAPER work use `reaper-session-automation`.

This skill does not own emotional target language or live-chain design. Translate subjective reports into measurable or inspectable hypotheses such as clipping, loudness drift, flattened crest factor, transient loss, high-band excess, low-mid buildup, mono loss, side-energy imbalance, phase damage, codec artifacts, excessive reverb tail, or lost intelligibility.

## Operating Rules

For vocals follow [vocal decision authority](../../workflows/mix-lab.md#vocal-decision-authority). Report integrity, measurements and uncertainty against the chosen WSG check. Refer musical decisions back to the engineering guide and the engineer.

For vocal measurements, use the [vocal engineering guide](../live-worship-mix-engineering/references/vocal-engineering.md#what-the-numbers-mean) to choose windows for consonants, vowels, quiet words and spill. Keep contextual examples out of automated pass criteria.

For Mix Lab use the [private pass record](../../workflows/mix-lab.md#private-pass-record). Compare before and after at the same signal point and timestamps on unnormalized audio. Record meter type, units and window. Keep listening compensation separate.

For compression, prefer direct gain-reduction metering for the relevant stage on both strong and quiet phrases. A threshold, output peak or whole-chain loudness difference cannot establish gain reduction. If the meter is unavailable, mark it unknown. An isolated, aligned stage comparison with known makeup gain can estimate level change. Label the estimate and check the next syllable by ear.

1. Treat input renders, references, and stems as read-only evidence.
2. Match gain before judging tone. Record input loudness, output loudness, peak headroom, and compensation used.
3. Treat metrics as gates and proxies, not aesthetic scores. Report what changed, what failed, and the next reversible test to run.
4. Compare like sections whenever possible: verse to verse, chorus to chorus, dense to dense, sparse to sparse.
5. Keep bulky render output outside the skill repo, preferably on a large local audio/render volume. Do not commit rendered audio, private sessions, or exported commercial plugin presets.
6. Reject obvious failures before taste calls: clipping, static/crackle/hash, severe loudness drift, harshness, low-mid buildup, pumping, phase damage, mono collapse, or lost intelligibility.
7. Do not learn mix-decision rules from any batch the user describes as static-y, crackly, corrupted, or horrible. Isolate the artifact source first.
8. Use user taste calls and aimpoint profiles only after the render passes basic artifact, headroom, and non-silence checks.
9. Log gates, changes relative to baseline, listening outcome, confidence and next test per candidate. Mark listening pending if the audio has not been heard.

## Workflow

1. Define the evidence:
   - Source audio: dry source, raw stem, or prior/current mix render.
   - Candidate audio: one or more processed renders to compare.
   - Start with the written goal. Include an approved reference excerpt only for hybrid or reference-driven trials.
   - Scope: vocal, band bus, drums, livestream, full mix, or another named target.
   - Sections: named timestamps for verse, chorus, bridge, loud section, sparse section, or problem phrase.

2. Prepare comparisons:
   - Prefer a section manifest when the same sections will be reused across candidates.
   - Rendered candidates should already be trustworthy WAVs or stems. If a file is missing, silent, the wrong duration, or host-render provenance is uncertain, send the task back to the host automation skill before analysis.
   - Always include a known-good baseline when screening a candidate batch.
   - For delivery-risk checks, run a codec roundtrip only after the WAV passes basic render/artifact/headroom checks.

3. Analyze:
   - Use `scripts/analyze_wav.py` for quick dependency-free WAV peak/RMS/crest checks.
   - Use `scripts/artifact_gate.py` to compare candidate snippets against known-good baseline snippets before A/B comparison.
   - Use `scripts/reference_score.py --source bass` when comparing bass guitar candidates against a bass reference stem without human interaction; it covers loudness-matched spectrum, low-end ratios, note consistency, attack/body envelope, translation, mud, sub/headroom, compression/pumping, and an automated score. `scripts/bass_reference_score.py` remains as a compatibility wrapper.
   - Use `scripts/reference_score.py --source kick` when comparing kick drum candidates against a kick reference excerpt or a private kick-hit WAV extracted by `band-sound-aimpoint/scripts/extract_kick_aimpoint_from_drum_stem.py`.
   - For section-aware diagnostics, vocal masking, transient/punch, reverb/tail, stereo/mono, codec, or candidate report work, read `references/diagnostic-modules.md` and run `scripts/render_diagnostic_report.py`.
   - Compare source, candidate and any optional audio anchor with the metrics in `references/analysis-metrics.md`.
   - For deeper reference/candidate descriptors, use `band-sound-aimpoint/scripts/analyze_reference_audio.py --essentia` when Essentia is available; otherwise rely on the existing librosa/LUFS fields.

4. Decide:
   - In the Mix Lab checkout, use [mix-critical-listening](../mix-critical-listening/SKILL.md) for a blind pass on authorized excerpts before revealing the candidate settings or scores. Keep measured results and listening observations separate.
   - Exclude technical failures. Keep confidence in the measurements distinct from confidence in a preference.
   - Use a written goal by default. Report each audible dimension separately. A tie or inconclusive result can justify keeping the baseline. Use a reference score only as an optional diagnostic for an explicit audio match.
   - Explain metric movement in audible terms: louder/softer, brighter/darker, more/less low-mid cloud, more/less transient punch, wider/narrower, more/less tail buildup.
   - When a render fails, prescribe one concrete next test: reduce or bypass the suspected processor, render the same time range, and compare the same metrics again.
   - When a candidate passes objective checks but the choice is subjective, ask for a focused A/B taste call.

5. Prepare handoff:
   - Keep the report tied to file paths, section names, and exact timestamps.
   - State what is evidence, what is inference, and what still needs listening.
   - Hand DAW/session changes to the relevant host skill and SuperRack file edits to `superrack-session-files`.

## Run Log Shape

For each comparison, keep a compact run log:

```yaml
target: Vocal Bus
source_audio: C:\path\dry-vocal.wav
baseline_audio: C:\path\baseline.wav
reference_audio: C:\path\approved-vocal.wav
sample_rate: 48000
sections:
  - chorus_1: 90.0-120.0
candidates:
  - id: vocalbus-001
    render: C:\path\renders\vocalbus-001.wav
    analysis:
      lufs_i: -18.4
      true_peak_dbfs: -3.1
      crest_db: 12.2
      gates:
        clipping: pass
        artifact_gate: pass
      notes: "Presence range closer to reference; 300 Hz remains elevated."
      focus: lyric clarity
      outcome: inconclusive
      repeat_check: inconclusive
      confidence: medium
      observation: "At 0:08 the consonant is audible in both clips. The repeat was uncertain."
      movement: closer
      next_test: "Try 1.5 dB less 300 Hz in the processor chain and rerender chorus_1."
    decision: keep_baseline
```

## References

- Read `references/analysis-metrics.md` when choosing objective checks and comparing render candidates.
- Read `references/diagnostic-modules.md` when diagnosing section-specific failures, vocal masking, transient loss, tail buildup, stereo/mono translation, codec delivery, or candidate report shape.
- Read `references/section-manifest.md` when a song, service, or candidate set needs repeatable named sections.
- Read `references/codec-delivery.md` when checking livestream, video, podcast, social, or mastered-export codec risk.

## Helper Scripts

Run a quick WAV metric pass:

```powershell
& "<python>" scripts/analyze_wav.py "<render.wav>" --pretty
```

Score a bass candidate against a bass reference stem:

```powershell
& "<python>" scripts/reference_score.py --source bass --candidate "C:\path\candidate-bass.wav" --reference "C:\path\reference-bass.wav" --pretty
```

Score a kick candidate against a kick reference or extracted kick-hit WAV:

```powershell
& "<python>" scripts/reference_score.py --source kick --candidate "C:\path\candidate-kick.wav" --reference "C:\path\kick-hit-reference.wav" --pretty
```

Compatibility wrapper:

```powershell
& "<python>" scripts/bass_reference_score.py --candidate "C:\path\candidate-bass.wav" --reference "C:\path\reference-bass.wav" --pretty
```

Run a static/artifact gate against a known-good snippet:

```powershell
& "<python>" scripts/artifact_gate.py "<candidate-snippet.wav>" --baseline "<known-good-snippet.wav>" --pretty
```

Generate a section-aware diagnostic report:

```powershell
& "<python>" scripts/render_diagnostic_report.py --candidate "C:\path\candidate.wav" --baseline "C:\path\baseline.wav" --reference "C:\path\reference.wav" --section "verse:45:75" --section "chorus:90:120" --md-output "C:\path\report.md" --json-output "C:\path\report.json"
```

Generate the same report from a section manifest:

```powershell
& "<python>" scripts/render_diagnostic_report.py --candidate "C:\path\candidate.wav" --baseline "C:\path\baseline.wav" --section-manifest "C:\path\sections.yaml" --md-output "C:\path\report.md"
```

Run a codec roundtrip and optional delivery-risk report:

```powershell
& "<python>" scripts/codec_roundtrip.py "C:\path\candidate.wav" --codec aac --bitrate 192k --section-manifest "C:\path\sections.yaml" --report-md "C:\path\codec-report.md" --pretty
```

## Related Skills

- Use `reaper-session-automation` when the work involves REAPER projects, tracks, FX, render settings, snippets, `.rpp` files, or REAPER-to-SuperRack exports.
- Use `live-worship-mix-engineering` to translate diagnostics into brand-neutral live worship mix moves.
- Use `band-sound-aimpoint` when subjective taste, artist reference targets, or worship style aimpoints drive the decision.
- Use `waves-live-plugin-chains` when the question is which Waves plugin or chain to try.
- Use `superrack-session-files` when the task becomes SuperRack `.sprk` inspection, patching, or validation.
