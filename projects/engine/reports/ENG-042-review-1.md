# ENG-042 review 1

Verdict: REQUEST CHANGES. Branch eng-042-changelog-merge-duplicate-bullets, tip 9e5f0044e264eba4019df16dcf0dc15ad480c875, base origin/main.

## Blocking findings

1. CHANGELOG.md:60-67 (the merged intake bullet) - contract (text) - the bullet says "other picks and a drive's terminal picks right after the lock". commands/manage.md Intake (lines 169-173) places a named `milestone <id>` at stage `0 criteria`, and a drive's terminal pick "before the drive ends", not right after the lock. Only `milestone`, `debug`, `retro` picked by `next` run "right after the lock". The ticket requires each merged statement be verified against manage.md before it is kept; this clause is false for terminal picks. The new lead-in "every pass that holds the manager lock" also overclaims: manage.md says a named `debug` or `retro`, and a named `milestone` that does not start a milestone, hold the lock and do no intake.
   Direction: replace the whole bullet (lines 60-67) with the text below. It keeps every fact the two old bullets carried: which passes run it (`run`, `discover`, `next`-picked, named `milestone <id>` that starts one, terminal picks), the placements, "once", "over every untagged item", the "no longer leaves them" effect, the run-log qualifier, the `<n>/<t>/<f>/<a>/<l>` line, and the per-item `triage:` line. Lines stay under 100 columns.

   ```
   - Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass that holds the
     manager lock, and in a named `milestone <id>` that starts a milestone. It runs at `run` after
     reconcile, at `discover` step 4, right after the lock for other picks, and before the drive ends
     for a drive's terminal picks. It covers every untagged item, so a `milestone`, `debug`, or
     `discover` drive pass no longer leaves them. Each such pass that keeps a run log logs a
     `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>` line, plus one `triage:`
     line per item tagged or filed.
   ```

   Check before applying: "other picks" is `milestone`/`debug`/`retro` picked by `next` (manage.md lines 169-171).

## Acceptance criteria

- One intake bullet and one `.gitattributes` `merge=union` bullet in Unreleased: pass (diff shows both pairs collapsed; the kept `.gitattributes` bullet is the "Unreleased section" one, same meaning as the removed one).
- Merged bullets keep every fact and none that manage.md contradicts: FAIL for the intake bullet (finding 1). The `.gitattributes` bullet keeps all facts.
- Every other bullet and section byte-for-byte unchanged: pass (`git diff origin/main...HEAD` is 2 insertions, 7 deletions in CHANGELOG.md, only the two pairs).
- Acceptance suite passes with no test edited: unverified by me (review runs no acceptance). Implementer records 267 OK. No acceptance test greps the intake or `.gitattributes` bullet text, and the diff edits no test file.
- INVARIANTS: ticket lists none; none touched (CHANGELOG.md prose only).

## Chore check

No behavior change; no pre-existing assertion changed. Pass.

## Linter / bot

Lint not run (only CHANGELOG.md changed; lint covers scripts and py files). REPO.md has no `reviewBot` block, so the bot section is skipped. No UI.

## Non-blocking notes

- The merged bullet's second line is about 130 columns and the parenthetical now follows "starts a milestone", so it reads as attaching to the milestone only. The replacement text above fixes both.
- Out of scope, no action: other Unreleased bullets have long lines too (for example the `scripts/drive-loop.sh` bullet).

## Coverage

Reviewed CHANGELOG.md diff against commands/manage.md Intake (lines 134-190) and the implementer report. Scratch checkout removed.
