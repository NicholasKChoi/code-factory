# ENG-086 implementer 9 (Re-spec 1 + Re-spec 2 on top of 3b22d63)

- Branch: eng-086-stale-body-path-by-script
- Tip: a0d25b2b5712f7ce0e46eb53d4a220bc06fc92dd (on 3b22d63, base origin/main 1d2460b)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-086-stale-body-path-by-script
- Own-commit check: skipped (the checkout had no `origin/<branch>` ref); `checkout.sh task` printed "reused ... 3b22d63", tip unchanged.
- Status: **needs_review**

## Files touched (whole branch)
- agents/tech-lead.md: counter-call path, failed-call rule (3b22d63); now "The saved file's first line is", and the report covers the not-saved case with the `next.sh` exit.
- commands/manage.md: Batch gate step 4 splits saved and unsaved failed rewrites; Stale PR body states the shared `<k>` counter, narrows "the file is the record" to a saved rewrite, adds the **Unsaved rewrite** paragraph (line form, gate blocking, closing line, closures, the `gh pr view <n> --json state` read), the sweep skip, and extends the open and once-per-file rules to `unsaved`.
- tests/acceptance/test_manage_next_calls.py: 4 new `REQUIRED` rows in `## Batch gate`, 2 new `TECH_LEAD_REQUIRED` rows, `assertNotIn("Its first line is", ...)` in the branch's own tech-lead test.
- CHANGELOG.md: Unreleased entry rewritten to cover the whole branch, unsaved record included.

## Tests
- test_manage_next_calls.py: 5 tests pass (the two moved-text tests loop over every row, new ones included).
- commands.acceptance (full): 379 tests, OK.
- commands.unit: 83 tests, OK (21 skipped, discord.py absent).
- commands.lint (extracted from REPO.md by script, shellcheck present at /usr/bin/shellcheck): exit 0.
- build, codegen: unset.
- Invariants encoded: tech-lead and manage.md describe one stale-body record per case (file, or `unsaved` line); the unsaved line blocks Auto-merge until closed; the sweep cannot close it; each check point reads PR state for it.

Spec-gate 8 note applied: the sweep row (`the sweep skips \`unsaved\` lines`) and the state-read row (`read \`gh pr view <n> --json state\` for each PR with an open \`unsaved\` line`) use distinct text; each moved-text subtest reports exactly its own row.

## Pre-existing tests edited
None. Only rows were added to `REQUIRED`; the pre-existing tests keep their assertions. The `assertNotIn` was added to `test_tech_lead_takes_the_stale_body_path_from_the_counter`, which this branch introduced.

## Bug regression
Scratch checkout `regress-ENG-086` at base 1d2460b (origin/main), the branch's test file copied in, `python3 -m unittest test_manage_next_calls` from tests/acceptance: FAILED (failures=21). Among them `test_manage_holds_every_required_call_and_rule_in_its_section`: `['an unsaved failed rewrite logs an open n...'] != []` (all four new manage rows missing), and `test_tech_lead_takes_the_stale_body_path_from_the_counter`: `['stale-body path comes from the report co...'] != []` (all four tech-lead rows missing). Scratch removed.

## Mutation checks (each applied by a scratch script that restored the original content; `git diff --stat` unchanged afterwards)
| Break | Test / assertion that failed |
|---|---|
| manage.md "body rewrite unsaved (next.sh" -> "body rewrite lost (next.sh" | presence test: `['an unsaved failed rewrite logs an open needs-you line'] != []`; moved-text subtest for that row |
| manage.md "unsaved (<rewritten \| superseded" -> "unsaved (<retried \| superseded" | presence test: `["the unsaved line's closing line form"] != []` |
| manage.md "the sweep skips `unsaved` lines" -> "keeps" | presence test: `['the deleted-file sweep does not close an unsaved line'] != []` |
| manage.md "--json state` for each PR with an open" -> "--json headRefOid` ..." | presence test: `['each check point reads the PR state for an open unsaved line'] != []` |
| tech-lead.md "The saved file's first line is" -> "Its first line is" | tech-lead test: `['the stale-body head line belongs to the saved file'] != []` |
| tech-lead.md insert "Its first line is X. " before "The saved file's..." (row text kept) | tech-lead test: `'Its first line is' unexpectedly found` (the NotIn assertion alone) |
| tech-lead.md "that it was not saved and the `next.sh` exit" -> "the exit" | tech-lead test: `['the report covers a failed rewrite with no saved file'] != []` |
| Moved-text tests | Each row's subtest on the clean tree asserts exactly its own `why` is missing after the move; under each break above, the moved-text subtest for the broken row fails on its `assertIn` presence check. |

Rows from 3b22d63 (counter call, failed-call rule, "next free number") were mutation-checked in implementer-3 and are unchanged.

## Doc claims
- tech-lead.md: "The saved file's first line is `<!-- stale-body head: <SHA> -->`" — the save rule just above writes that file.
- tech-lead.md: "with the saved file or, when no file was saved, that it was not saved and the `next.sh` exit" — matches the failed-call rule in the same step.
- manage.md: "`<k>` is the report counter shared with the PR's other reports, so it need not start at 1 or be consecutive" — scripts/next.sh `report` counts every `<id>-*-<n>.md` of one id.
- manage.md: "Tech-lead saves one when a body rewrite fails on a non-fast-forward stop (step 4) and its `next.sh report` call prints a path" — tech-lead.md step 3.
- manage.md: "For a saved rewrite the file, not a run-log line, is the record ... A failed rewrite tech-lead reports as not saved has no file; its record is the unsaved line" — the Unsaved rewrite paragraph.
- manage.md: "An `unsaved` line (below) never has a file, so the sweep skips `unsaved` lines and never closes one as `deleted by owner`."; "The Final summary runs only this sweep: it reads no PR, ..." — Final summary step 2 runs only the sweep (manage.md Final summary).
- manage.md Unsaved rewrite paragraph: line form, "While open (open rule, below) it goes under Needs you and blocks Auto-merge, decline class `gate`" — Auto-merge condition "no human-stop or `needs-you:` line is open on it" and Decline line class `gate`.
- manage.md open and once-per-file rules now name the `unsaved` kind.
- CHANGELOG entry: restates the above.

## Pinned outputs
None.

## Invariant check
- Rules agree across agents: tech-lead.md (save path, failed-call rule, report's not-saved case) and manage.md (step 4, Stale PR body, Unsaved rewrite) describe one file form and one record for an unsaved rewrite. Grep of `stale-body` across agents/, commands/, references/, docs/, README.md, pipelines/, scripts/ found no other statement of `<k>` or of a failed rewrite always leaving a file. Readers of `resolved: PR #<n> <file> (merged|closed)` (Decline repeat rule, Final summary) accept `unsaved` in the `<file>` slot.
- Merging stays gated: the open unsaved line blocks Auto-merge via the existing open `needs-you:` condition; no new merge, ready, or create call.
- Plugin paths stay portable: no new paths.

## Unverified assumptions added
None.

## Out-of-scope findings
None.
