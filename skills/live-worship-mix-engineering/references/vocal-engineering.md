# Worship vocal engineering

Start with the person trying to sing along. Can they find the melody, understand the next line and feel the singer lean into the chorus? Preserve the singer’s tone and phrasing. If the answer is already yes, leave room for expression.

## How to use this guide

This guide is the sole default engineering approach for Mix Lab vocals. The engineer sets the musical goal and decides what to retain. Follow [vocal decision authority](../../../workflows/mix-lab.md#vocal-decision-authority) when other skills suggest different processing.

These are our engineering notes from a selective review of Worship Sound Guy’s *Sunday Vocal Formula*. The course teaches listening priorities, signal flow and processing roles. The tables below are Mix Lab’s applications. The IDs identify our checks. Each section names the teaching that informed it. No member content or local files are required to use the guide.

1. Identify the lead, the section and the listening path. Use the dry mic, processed channel and actual destination where available. Limit conclusions to what you can hear there.
2. For a fresh vocal chain follow the ordered build below. For troubleshooting, find the first point where a specific word or note changes for the worse and prioritize up to three issues.
3. Record the rule ID, evidence, expected benefit and reason to undo the move in the private pass record. Keep the same windows, input level and measurement point when comparing versions.
4. Give the blind listener one plain question, such as “Which version makes the word after the big note easier to follow?” Keep the diagnosis and numbers out of the trial. After reveal, check a contrasting passage and keep the baseline if the evidence is uncertain.

## Ordered vocal build

Start from the dry recording. Keep existing chains unchanged for comparison. Listen to a quiet line, a strong note and the next entrance. Reserve another passage for a final check.

The course’s *Vocal Processing Chains Diagram* shows two examples. The simpler one uses filtering and corrective EQ, a compressor and a plate effect. The expanded one places spill control and de-essing before fast peak control and slower leveling, with selective dynamic EQ and optional pitch treatment afterward. The following walkthrough is our application of those examples and the signal flow lessons. Its numbers give the evaluation order. V01–V40 are lookup IDs.

| Step | Listen and check | Decision before continuing |
|---|---|---|
| 1. Source and gain · V01–V05 | Identify the lead and output path. Check dry diction, mic distance, input level and the strongest peak. | Resolve capture and routing faults first. Record any headroom or source limitation processing cannot repair. |
| 2. Filtering and corrective EQ · V07–V12, V14 | Listen across registers for rumble, broad buildup or a persistent tonal imbalance. | Keep only corrections that preserve warmth and diction. Reserve intermittent problems for step 7. |
| 3. Spill · V06 | Compare pauses with soft beginnings and endings. | If attenuation helps, verify that the room does not surge back or clip the next entrance. |
| 4. Sibilance · V13 | Separate sharp consonants from bright vowels and cymbal spill. | Test de-essing only on a confirmed issue. Check the following vowel for damage. |
| 5. Peak control · V16–V19 | Check the loudest syllables, initial consonants and recovery into the next word. | Try one compressor if needed. Add a dedicated fast stage only for a distinct peak problem. |
| 6. Phrase leveling · V20 | Compare quiet words with sustained singing after peak control. | If one compressor already works, skip the second. If whole lines still drift, test slower leveling and preserve the chorus lift. |
| 7. Remaining issues · V15, V34 | Revisit occasional resonances and recheck sibilance after compression. | Adjust the earlier stage if it caused the issue. Test dynamic EQ only where needed. Leave pitch processing off unless requested. |
| 8. Space and blend · V21–V33, V35–V39 | When the assignment includes those paths, check the effect return, group, band and listening position. | For a solo channel, mark these deferred. Keep ambience and other channels out of the insert comparison. |
| 9. Whole result · V40 | Listen through the selected passages, then compare the completed chain blind against the saved benchmarks at matched loudness. | Check the reserved passage. Record remaining uncertainty and keep deployment separate. |

For each step record **keep, bypass, revisit or deferred**, with the reason, relevant measurement and audible result. A clean stage can pass unchanged. A missing measurement stays unknown. Compare proposed changes against the last accepted version, then feed that accepted result into the next step. If an earlier adjustment changes what a later detector receives, repeat the affected checks. A tie leaves that stage unchanged and the walkthrough continues.

## What the numbers mean

| Course source | Guidance we captured | How Mix Lab uses it |
|---|---|---|
| Perfect Gain Structure | Roughly −18 dBFS in a digital working-level example. The meter averaging and peak ceiling were unclear. | Check the actual input meter during representative loud singing. Report peaks and average level separately. Leave headroom at each stage. Never normalize a recording to this example to set a preamp. |
| The Sunday Vocal Mixing Checklist, p. 3 | A rehearsal example uses 5–7 dB of gain reduction. | Inspect how much the compressor attenuates strong syllables and how it recovers. Avoid chasing a fixed amount or assigning that amount to each stage. |
| The Vocal EQ Cheat Sheet, pp. 3–7 and the EQ lessons | Frequency neighborhoods in V07–V14 help locate a symptom. The 3–5 kHz region follows the heading and lesson, given inconsistent text on p. 5. | Confirm the actual sound before choosing frequency, bandwidth or depth. The notes establish no universal de-esser reduction, compressor ratio or ideal spectrum. |

**Measurement practice developed for Mix Lab.** Use unnormalized prints for engineering checks and matched copies for preference. Record the time, units, meter type and signal point. If direct gain-reduction data is missing, label it unknown. A threshold setting cannot supply that reading.

- For a disappearing word, measure the level difference in dB between the held vowel and the following syllable on each path. With the same windows, compare how that difference changes from dry to processed. A larger drop after processing suggests checking recovery. This measures phrase balance, not individual compressor action.
- For sibilance, compare the same S and following vowel. Check energy around the audible consonant band alongside the full signal. A cymbal or another singer can also raise that band. Listen for a lisp or a dulled vowel before keeping any reduction.
- For spill, compare the same gap and the softest adjacent sung sound separately. Note the RMS change in each. Reject a quieter gap if a word is clipped or the room surges back in.

## Start with the microphone

Course basis includes Foundations of a Great Vocal, Three Pillars, Perfect Gain Structure and Vocal Signal Flow.

| ID | What draws attention | First check and limit |
|---|---|---|
| V01 | Listeners lose the next lyric | Follow one line from a listener’s position. Check the lead’s role before changing tone. |
| V02 | The voice changes character between words | Compare distance and angle at the mic. Address movement before designing a fixed curve. |
| V03 | Loud notes break up at the input | Trace capsule, transmitter and preamp levels. Downstream attenuation cannot recover clipped audio. |
| V04 | Clean input becomes distorted later | Trace channel, group, effects and master meters. Find the first overloaded stage. |
| V05 | Several processors seem to solve the same thing | Bypass one at matched output. Keep it only if its contribution is audible and useful. |
| V06 | Accompaniment swells in pauses | Check spill at the mic, then try gentle attenuation with one detector. Protect the breath and next entrance. |

## Tell tone apart from articulation

Course basis includes the EQ lessons, Vocal Signal Flow and the EQ guide. Treat a frequency as a place to investigate.

| ID | What draws attention | First check and limit |
|---|---|---|
| V07 | Mechanical noise below about 80 Hz | Raise the high-pass cutoff cautiously. Stop before the lowest sung note loses weight. |
| V08 | Close notes boom around 80–120 Hz | Check proximity first. Try a shallow cut only if the buildup persists. |
| V09 | A boxy quality around 200–400 Hz | Confirm it on the isolated mic. Reduce only enough to clarify the words without thinning the voice. |
| V10 | A nasal vowel around 500–800 Hz | Check several pitches. A pitch-specific flare calls for V15. Protect the singer’s identity. |
| V11 | Diction lacks focus around 1–2.5 kHz | Check balance first, then try a small presence adjustment. Reject a pinched result. |
| V12 | Held vowels repeatedly bite around 3–5 kHz | Locate the offending band on the vowel. Avoid taking projection out of quieter lines. |
| V13 | S or T jumps out around 6–8 kHz | Confirm the consonant itself. Try selective de-essing and listen through the next vowel. |
| V14 | The top sounds closed around 10–20 kHz | Try a subtle shelf only on a clean source. Undo if breath or cymbals take over. |
| V15 | Only one register or intensity rings | Test dynamic EQ against a static cut. Check an unaffected note for lost character. |

## Separate peaks from phrasing

Course basis includes Vocal Compression Made Simple, Advanced Vocal Compression and the processing diagram.

| ID | What draws attention | First check and limit |
|---|---|---|
| V16 | Occasional syllables leap forward | Check gain stability, then vary threshold on a strong line. Protect the lift into the chorus. |
| V17 | The beginnings of words soften | Compare dry consonants. Try slower attack if processing blunts them and check peak headroom. |
| V18 | The next word ducks after a strong vowel | Check release into that syllable. Shorten recovery only if the reduction lingers. Listen for pumping. |
| V19 | Short peaks upset otherwise smooth leveling | Try light fast peak control before the existing leveler. Avoid holding down the entire note. |
| V20 | Entire lines drift in level | Check mic distance and compare slower leveling across phrases. For one isolated line, consider a ride. Protect verse-to-chorus contrast. |

## Space and ensemble

Course basis includes Vocal Reverb Foundations, Advanced Vocal Effects, Advanced Vocal Polish, Blending Multiple Vocalists and the processing diagram. Check returns separately from the direct vocal.

| ID | What draws attention | First check and limit |
|---|---|---|
| V21 | A clear voice feels detached | Try a restrained shared space. Check whether the room already provides it. |
| V22 | A tail covers the next line | Mute the suspected return. Shorten decay only if it clears the entrance. |
| V23 | The first consonant blurs despite a good tail | Test more pre-delay. Back off if a separate echo appears. |
| V24 | Only the reverb hisses | Check the feed and consider de-essing it before the effect. Protect the dry voice and shared sources. |
| V25 | Several effects cloud the background | Remove one layer at a time. Preserve the one that supports depth without masking words. |
| V26 | A thin line needs size without a long wash | Try a quiet short delay. Listen for doubling or cancellation in mono. |
| V27 | A rhythmic gap needs movement | Fit a repeat to the tempo, then check the next lyric. Remove it if the repeat sounds like a competing word. |
| V28 | Harmony competes with the lead | Check who owns the melody. Ease the competing part at that entrance and revisit the handoff. |
| V29 | Unison voices obscure the center | On a stereo stream, test modest separation at matched level. Check mono and both sides. |
| V30 | A singer fades but the effect stays forward | Trace the send. Try post-fader tracking on a copy after checking monitor routing. |
| V31 | Several natural S sounds stack into one spike | Listen to the group dry. Test group de-essing only if the buildup is collective. |
| V32 | The vocal loses substance between peaks | Try a low parallel blend. Check alignment and whether spill or breaths increase. |
| V33 | A balanced lead still lacks body | Test subtle saturation at equal loudness. Stop if vowels turn gritty. |
| V34 | Pitch correction is requested | Verify key changes first. Preserve slides, vibrato and intentional note choices. |

## Return to the service

Course basis includes Blending Band & Vocals, Vocal Troubleshooting & Communication, the checklist and Mix Plan Worksheet.

| ID | What draws attention | First check and limit |
|---|---|---|
| V35 | The vocal disappears only when the band grows | Identify the competing part. Test its balance before boosting the whole lead. |
| V36 | The lead floats above the song | Try a slight fader reduction in context. Keep the quietest words accessible. |
| V37 | Rehearsal balance changes with an audience | Check the occupied room and stream separately. A recording cannot establish coverage at every seat. |
| V38 | A familiar voice suddenly sounds wrong | Trace source, patch, routing and recent changes before rebuilding the chain. |
| V39 | The singer reports a problem | Ask which word and which listening path. Verify their monitor separately from the house. |
| V40 | A change might help future services | Record what worked, where it failed and what remains uncertain. Obtain an engineer’s decision before changing a template or live setting. |

## Extending the skill after another course

Write the principle in your own words. Identify the source lesson, what was actually reviewed, the audible trigger, the proposed check and the condition for reversing it. For any number, include units, measurement point, scope and known uncertainty. Distinguish course examples from our tests and confirmed local preferences. Leave gaps explicit. Keep original materials, session evidence and personal preferences private.
