---
name: band-sound-aimpoint
description: Write language-first sound briefs for worship vocals, instruments, buses and full mixes. Use for musical targets, optional reference tracks, critical listening questions, calibration, taste feedback, and comparing candidates for congregational clarity and expression.
---

# Band Sound Aimpoint

## Purpose

Describe the desired sound in plain language first. Use blind listening to assess the result, measurement to investigate it and local taste history to guide the next test. Bring in a recording only when it serves a specific purpose.

This skill owns taste calls: asking for them, interpreting them, resolving conflicts with references, and converting repeated reactions into deployment-local calibration rules. Other audio skills may consume an aimpoint or preference rule from this skill, but they should not maintain their own taste-call memory.

## Operating Rules

For vocals follow [vocal decision authority](../../workflows/mix-lab.md#vocal-decision-authority). Capture the engineer’s brief and confirmed preferences. Keep artist examples and style references scoped to the requested trait. Defer processing choices to the WSG vocal guide unless the engineer directs otherwise.

1. Treat references as aimpoints, not templates to clone exactly.
2. Separate the musical goal from the measurement: name the feel first, then use metrics to check whether a candidate moved toward or away from it.
3. Loudness-match before judging tonal balance.
4. Compare similar sections when possible: intro to intro, full chorus to full chorus, sparse verse to sparse verse.
5. Preserve congregational priorities: lyric intelligibility, stable lead vocal, supportive band energy, and low fatigue matter more than record-polish alone.
6. Use copyrighted reference audio only for private analysis. Do not copy it into skill folders or generated deliverables.
7. Treat user taste calls as stronger calibration than public reference matching when they conflict.
8. Start with a written brief. For each pass record the listening focus, what was heard, confidence, tradeoff and next move. Allow ties, inconclusive checks and pending listening. Never require a numerical taste grade.
9. Convert repeated user reactions into durable rules in a deployment-local taste-call log kept outside public skill repositories.
10. Classify the style family before recommending a target: natural congregational, acoustic/folk, modern arena, ambient/spontaneous, track-heavy pop, gospel-influenced, or hybrid.
11. Keep objective profile fields separate from value judgments; a bright/wide/compressed reference may be correct for one style and wrong for another.

## Workflow

1. Identify the aimpoint. Use the user's own words and any confirmed preferences for this source and deployment. Translate an artist name into audible qualities. Write a short, reusable, blind-safe brief and a single listening question. Choose one mode.
   - **Language-first** is the default. A target WAV is optional. Compare the same performance under different treatments. A baseline is the starting point for measuring change.
   - **Hybrid** uses a written goal with an authorized excerpt for a named trait such as consonant separation. State which aspects to ignore, such as an effects tail or singer identity.
   - **Reference-driven** fits an explicit request to match an approved comparable recording. Match source role, section, register and loudness. A full mix is unsuitable as a single-channel tonal target.
   - Target section(s): full chorus, down verse, bridge, outro, or whole track.
   - Desired application: livestream mix, vocal bus, band bus, drum bus, mains, or rehearsal/studio render.
   - If using audio, record its path, authorization, exact section, limitations and role privately. The listener receives only the goal, prompt and approved clips.

2. Build a qualitative profile:
   - Energy: restrained, driving, intimate, celebratory, wide, dry, roomy, polished, raw.
   - Vocal relationship: lead-forward, blended, gang-vocal, congregational.
   - Band relationship: acoustic-led, piano-led, drum-led, guitar-led, dense/full, open/sparse.
   - Low-end stance: warm/supportive, tight/controlled, modern/sub-heavy, light.
   - Top-end stance: smooth, airy, bright, aggressive, dark.
   - Style family and arrangement density.

3. When reference audio is part of the task, analyze it for its declared role. Skip this step for language-first trials.
   - Use `scripts/analyze_reference_audio.py` for loudness, peak/RMS, crest factor, section-level energy, and broad frequency bands.
   - Add `--essentia` when Essentia Python bindings are available and tonal/rhythm/spectral descriptors would help compare the aimpoint.
   - Save the profile in a private deployment or run folder.

4. Compare the candidate render:
   - Use the same kind of section from a trustworthy REAPER render, stem, or other source.
   - Loudness-match the baseline, candidates and any optional audio anchor before judging tone.
   - After blind listening, use broad bands and dynamics to investigate specific audible events.
   - For bass-guitar stem aimpoints against a chosen reference, use `mix-render-diagnostics/scripts/reference_score.py --source bass` when the user wants no-human automated test points beyond section matching.
   - For kick-drum aimpoints where the reference is a full drum-kit stem, first use `scripts/extract_kick_aimpoint_from_drum_stem.py` to create a private kick-hit profile and optional extracted WAV, then use `mix-render-diagnostics/scripts/reference_score.py --source kick` for iteration scoring.
   - Follow the listening outcomes below. Keep the gain-matched listening result separate from source-level measurements.

5. Turn analysis into moves:
   - Recommend small, reversible changes first.
   - Tie each suggestion to the aimpoint: "more lead-forward," "less low-mid cloud," "more acoustic transient," "less cymbal edge."
   - When host/session automation is needed, use `reaper-session-automation`; when rendered-audio comparison is needed, use `mix-render-diagnostics`.

6. Capture taste feedback:
   - Ask for small A/B taste calls when two candidates trade clarity, warmth, vocal pocket, BGV blend, ambience, or band energy.
   - Read any deployment-local taste-call log before interpreting a taste call when one exists.
   - Convert the user's reaction into a reusable rule, not just a one-off note.
   - Export the resulting aimpoint or preference rule in concrete mix language that `live-worship-mix-engineering`, `mix-render-diagnostics`, or `waves-live-plugin-chains` can consume.
   - Let `live-worship-mix-engineering` handle detailed diagnosis and practical next-move selection after the taste preference has been translated into an aimpoint.

## Taste Call Ownership

Use this skill whenever the user is choosing between subjective tradeoffs, including:

- Clarity versus warmth.
- Vocal-forward versus blended.
- Dry/intimate versus ambient/spacious.
- Natural drums versus sample-forward impact.
- Smooth top versus bright excitement.
- Congregational/natural versus polished/modern.
- Mono-first stability versus stereo width.

Record taste calls as:

- Exact user language.
- Candidate or reference context.
- Inferred durable preference.
- Confidence level: one-off reaction, repeated pattern, or confirmed rule.
- Deployment scope: this song, this service, this church, or general preference.

Do not let render metrics overrule a confirmed taste rule unless the render has an objective failure such as clipping, artifacts, lost intelligibility, mono collapse, or unsafe delivery headroom.

## Listening outcomes

For vocals consider warmth, intelligibility, dynamic consistency, expression, sibilance and fatigue, singer identity and congregational fit separately. Select only the dimensions this passage can test. Use a separate question for each important tradeoff. Evaluate placement and singability with the band.

Use `mix-critical-listening` to hear the audio before opening measurements. A timestamped finding can survive an uncertain preference. A missed or unidentified repeat leaves the comparison inconclusive. A correct repeat supports a tie or a provisional preference for human review. One hit can be chance. Check another phrase and the mix before recommending a change.

Record each pass in the private log. For example, “Quiet endings, verse at 0:08. Both takes keep the final word audible. Repeat uncertain. Low confidence. Keep the current setting and check the next entrance.” When audio is unavailable, record listening pending. Never infer a preference from measurements alone.

Only a user's response can establish a taste call. Preserve their words and scope. Reuse confirmed preferences on later trials and mark inferred goals as provisional.

## Calibration Sources

Use public internet or training sources for general mix principles, plugin roles, worship-mix workflows, reference vocabulary, arrangement expectations, and before/after decision patterns.

Use the user's direct taste calls for the church's acceptable vocal level, BGV blend, vocal processing amount, ambience depth, drum/band energy, mono deployment priorities, and which artist reference, training source, or local hybrid should dominate a decision.

## Reference Files

- Read `references/reference-selection-and-comparison.md` when choosing, vetting, or comparing reference tracks.
- Read `references/worship-style-families.md` when the user names an artist/style or needs a broader target than a single reference track.
- Read `references/congregational-arrangement-aimpoints.md` when the target depends on singability, team size, multitracks/stems, key/tempo, or arrangement density.
- Read `references/aimpoint-profile-schema.md` when creating or updating a reusable reference profile.
- Read `references/worship-mix-hierarchy-examples.md` when turning a style target into practical vocal/band/BGV/low-end priorities.
- Consult `references/aimpoint-vocabulary.md` for descriptive language. Record personal phrasing in the private taste log.
- Read `references/training-intake.md` when deciding whether outside material is useful for aimpoint calibration or whether the question requires a user taste call.
- Keep private reference profiles, purchased-stem notes, and deployment-specific taste logs outside public repos; include only sanitized schemas or public summaries here.
- Keep copyrighted reference audio and purchased stem analysis out of public repos unless the analysis is intentionally licensed for sharing.

## Helper Script

Run a reference analysis:

```powershell
& "<python>" scripts/analyze_reference_audio.py "<audio-file>" --pretty
```

Run an optional Essentia pass:

```powershell
& "<python>" scripts/analyze_reference_audio.py "<audio-file>" --essentia --pretty
```

Run a drum-focused pass:

```powershell
& "<python>" scripts/analyze_drum_reference.py "<drum-stem-or-render.wav>" --pretty
```

Extract a private kick-hit aimpoint from a full drum-kit stem:

```powershell
& "<python>" scripts/extract_kick_aimpoint_from_drum_stem.py "<drum-kit-reference.wav>" --json-output "<scratch>\\kick-aimpoint.json" --extract-wav "<scratch>\\kick-hit-reference.wav" --pretty
```

Keep the generated JSON/WAV in a private scratch folder. Do not commit copyrighted reference audio or extracted hit montages.

The script accepts formats readable by the installed audio stack, including WAV and many M4A/AAC files when backend support is present.

If Python cannot decode an M4A/AAC reference, use REAPER as a private decoder: create a temporary item from the source, apply/glue it to WAV, copy the WAV to a scratch analysis folder, and delete the temporary REAPER track/item. Do not store copyrighted reference audio inside the skill folder.

Essentia note: native Windows Python often cannot install Essentia bindings. Use the normal librosa/LUFS analysis on Windows, or run the same script in WSL/Linux when Essentia descriptors are needed. A typical WSL call looks like:

```powershell
wsl.exe -d Ubuntu -- /path/to/venv/bin/python "/mnt/c/path/to/skills/band-sound-aimpoint/scripts/analyze_reference_audio.py" "/mnt/c/path/to/audio.wav" --essentia --pretty
```

## Related Skills

- Use `reaper-session-automation` for REAPER staging, snippet renders, and session-state reports.
- Use `mix-render-diagnostics` for rendered-audio diagnostics and candidate ranking after trustworthy files exist.
- Use `live-worship-mix-engineering` for section diagnosis, plugin-chain judgment, and next-move selection after the aimpoint or taste rule is known.
- Use `waves-live-plugin-chains` when the aimpoint needs to become Waves plugin-chain choices.
- Use `superrack-session-files` only after an approved candidate needs to move into a Waves SuperRack session file.
