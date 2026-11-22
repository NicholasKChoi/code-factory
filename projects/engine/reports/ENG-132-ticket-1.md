# ENG-132 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-132-tech-lead-sonnet-simplify-high-only.md

## Summary

ENG-132 "Run tech-lead on sonnet for standard batches and simplify only on high members". Type Feature, component commands, milestone M3, risk high, about 90 business-logic lines, no dependencies. It covers M3.5 (design C6). It adds a design C6 row to Risk and model choice (tech-lead keyed by batch risk) and rewords the Lean bullet as design question 10 proposes. Batch gate step 2 skips every non-`high` member and runs no simplify and no proof check when no member is `high`. Step 4 takes the tech-lead model from the batch risk. Docs fixed: `docs/guide.md` "Spend where the risk is" and the BATCH row, `README.md` line 49, and the `scripts/simplify-proof.sh` header `skip` meaning. Lint: `ticket-lint.py --spec` exits 0 with no warnings.

## Departure from outline E (owner or manager should know)

Outline E and the design's Criteria map planned M3.5 as prose only, with no script test. On a `high` ticket that would fail spec-gate item 16 (Untested hotspots). A `high` batch launched on `sonnet`, or a `high` member skipped by simplify, would be a decision no test covers. So the ticket follows CLAUDE.md's rule that a fixed decision table goes into a script:

- **New script** `scripts/batch-risk.sh`. It takes member/risk pairs and prints `risk:`, `tech-lead:`, `simplify: run|none`, and one `member: <branch> trim|skip` line per member. It exits 2 on bad usage.
- **Test** `tests/acceptance/test_batch_risk.py`.
- **Allow rule** in the base group, plus the matching entries in `commands/init.md` and `commands/upgrade.md`.
- **Failure handling**: when the call fails or is denied, the Batch gate treats every member as `high`, so a failure never weakens a gate.

`simplify-proof.sh`'s contract stays unchanged, as the design says. The new script name is not in the design; `On merge` adds it to CONTEXT.md Key surfaces.

## Diagrams

One flowchart of Batch gate steps 2 to 4, grouped into read, act and record. It shows the script's output driving the simplify launch, the proof-check trim/skip values, and the tech-lead model, plus the fallback when the call fails.

## Open questions

none (design question 10 is adopted in Scope).

## Overlap

- **ENG-123** (in progress) edits the Batch gate step 4 Rebases pointers in the same paragraph as the model sentence. It also adds a `--with-prs` rule beside the `allow.sh`, `init.md` and `upgrade.md` lines this ticket edits. No conflict in what either states; whichever merges second rebases.
- **M3 outline A** also adds base-group rules to `scripts/allow.sh` and `commands/upgrade.md`. Same handling.
- Nothing this ticket writes is removed by another ticket.

## Lint

Risk is `standard` or higher, so spec-gate runs; the 1-15, 17 self-check is skipped. `ticket-lint.py` exits 0. I checked the search criterion against origin/main `9920532`: `commands/manage.md` "Skip `low` risk tasks." matches today, and the end state removes it. Every quoted base sentence matches origin/main.
