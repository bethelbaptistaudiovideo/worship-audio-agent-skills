# Mix Lab

Use the skills in this checkout for project work. Workstation-wide copies may differ.
For Mix Lab diagnosis, iteration and comparisons, read `skills/mix-critical-listening/SKILL.md` and
`workflows/mix-lab.md`. Use the pinned Sounding.Board environment for offline
analysis and the REAPER skill's configured interpreter for REAPER operations.
Start with the musical goal and applicable engineering rules. For vocal work
use the shared [vocal engineering guide](skills/live-worship-mix-engineering/references/vocal-engineering.md)
as the sole default engineering approach for planning and post-reveal review.
Follow [vocal decision authority](workflows/mix-lab.md#vocal-decision-authority)
when skills disagree. The engineer has the final say. Local notes are optional.
Follow the rule-based iteration in `workflows/mix-lab.md`.
For a fresh vocal chain, follow the guide’s ordered vocal build from the dry mic.
Use the top-three approach for troubleshooting. Measure the baseline, make reversible
changes, remeasure and listen blind before deciding what to retain.
Default to a written brief, a blind A/B pair and one targeted audible question.
Check measurements before and after processing and discuss them after reveal.
Use `--hidden-repeat` only for an intentional consistency check.
Reference audio is optional. Keep listener judgments,
technical measurements and confirmed human preferences separate. A tie
or an inconclusive result is valid. Never require a numerical taste grade.
For supported dry mono WAVs, use the pinned environment and
[`mixlab render`](workflows/headless-waves.md) to test Waves settings offline.
Keep full-session routing, host presets and final in-mix checks in REAPER.

Use `mixlab/superrack.py` for the project adapter. Keep the bridge implementation
and controller documentation in the pinned `external/waves-superrack-mcp` repository.
Use `skills/superrack-session-files` for session validation and file formats.

Keep recordings, settings, session copies, listening keys, reports and taste calls
in private run directories. A listening recommendation never authorizes a live change.
Keep one-off analysis scripts and demo assets under the ignored `.mixlab/` directory.
