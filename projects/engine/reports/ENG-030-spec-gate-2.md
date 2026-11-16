# ENG-030 spec-gate 2

Verdict: NEEDS_SPEC

Read at origin/main: commands/manage.md (Manager lock, Backlog intake, Run log, `next`, `run`, `drive`, `retro`, `discover`), pipelines/discovery.md, pipelines/milestone.md, docs/guide.md, README.md, reports/run-*.md. Gaps 1 to 3 of gate 1 are closed. The new "once per pass" rule leaves the gaps below.

## Gaps

1. Scope "Where the rule applies" / Acceptance 1, 3 - a `next` pick of `discover` is told both "intake after the lock, before the mode's steps" and "run discovery.md step 4's shared step", with "exactly once" and "no second count line".
   - Intake before the scanners runs before the scanners' new items exist, so those items wait for the next pass. That defeats discovery.md step 4's purpose (items reach Discord the same pass).
   - Intake at step 4 is not "before the mode's own steps".
   - An implementer would guess either ordering.
   - Fix: say that a `discover` pick (via `next` or by name) does its intake at step 4 only, after the scanners filed, and that this one intake also covers the backlog's older untagged items. The "before the picked mode's steps" rule then applies to `milestone`, `debug`, `retro` picks and states `discover` as the exception.

2. Scope / Acceptance 1 - `run` ordering is inconsistent. A named `run` does intake at step 0 after reconcile (step 0.1 to 0.4). A `run` reached through `next` is said to do intake "before the mode's own steps", which is before reconcile. The same mode would triage at two different points, and before reconcile an item whose ticket just merged or has a row could be re-asked.
   - Fix: say a `run` (picked or named) does intake at step 0 after reconcile, and that only the non-`run`, non-`discover` picks do intake straight after the lock.

3. Scope "Where the rule applies" - picks with no lock or no work are unstated. `next` takes no lock when there is no active milestone, and a drive pass can pick a terminal `retro` or `project` stage. The rule says intake follows the lock "whatever mode step 2 picks (including `retro`)". Does a drive's terminal `retro` pick, or the no-lock "no active milestone" stop, run intake and write the log lines? An implementer would guess.
   - Fix: state that intake needs the lock, so a no-lock stop does none; and say whether a terminal drive pick does intake before it ends (recommended: yes when it holds the drive lock, one count line, so the stuck backlog still reaches the board).

4. Acceptance 7 vs Scope - criterion 7 limits `commands/manage.md` hunks to Backlog intake, Run log, `next`, `run` step 0 and `drive`'s pass definition. Acceptance 2 requires the text to say what a named `discover`, `milestone <id>`, `debug` and `retro` do. Those mode sections are outside the allowed hunks. Scope does not say where that statement lives.
   - Fix: say it goes in Backlog intake (the one place the rule is stated), or add the four mode sections to the allowed hunks as one-line pointers.

## Notes

- pipelines/milestone.md also says at the stage 1b line "Ask the triage questions in stage 0's round when they have not been asked" and at the discover-stage line "asked at the next triage". Neither is false once intake runs every pass, but the implementer will meet them in the Scope grep and should reword the first to say intake files them.
- docs/guide.md and README.md contain no statement the change makes untrue (guide line 198 and the diagram are still correct); the "wording fixes" in the LOC line may come out as none.
- Evidence checks out: reports/run-20261115-1841.md has the triage lines, and the logged picks `milestone M1 (waiting on Q4)` exist. A drive can also change pick mid-pass (`milestone M1 -> run`); the once-per-pass wording covers it, but name that the count line is written once even then.
- Risk standard, On merge none, Unverified assumptions none, no Depends-on, diagram present: all fine. No tests read the triage prose.
