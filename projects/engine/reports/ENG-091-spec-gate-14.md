Verdict: READY

Read at origin/main (after fetch): scripts/checks-evidence.sh, scripts/next.sh, scripts/allow.sh, commands/manage.md (Stale PR body, Auto-merge, Head pin, Failed merge, Decline line, permission paragraph), agents/tech-lead.md steps 3-6 and PR body template, commands/init.md and upgrade.md Permissions, tests/acceptance/test_manage_next_calls.py, templates/ticket.md, engine TASK-GRAPH.md header, LESSONS.md, INVARIANTS.md, spec-gate-12. The ticket branch was not read.

## Gaps

None. The three gaps of spec-gate-12 are closed:

1. No-id property: now stated over the body file and over stdout except the `subject:` line, the `body-file:` path and the `#<pr>:` failure prefix. The Summary skip rule is widened to `Q<digits>`, `M<digits>`, ticket ids, `#<digits>`, the issue line and factory paths or file names, so the property and the rule agree.
2. Untested hotspots: the prose check now asserts, by anchored phrases in Auto-merge, `--subject` and `--body-file` on the merge line, `clean` after the merge call and on each branch, the non-zero-prepare branch (neither call, `merge-failed`), and `merge-message.sh` in the permission paragraph, with one prose mutation named per assertion. The ready and merge calls stay in prose, so Merging stays gated holds.
3. CRLF: listed under Unverified assumptions, required of the script, and has its own criterion.

## Checks that passed

- Grounded scope: manage.md Stale PR body says "(step 4)" while tech-lead.md puts the failed-rewrite save in step 3, so the correction is real. Tech-lead step 4 passes no title or body; step 5 uses `-F body=@<file>`. The Auto-merge merge line, the ready-state sentence, the `merge-failed` preamble and bullet, and the "or whose merge fails" caller wording (Batch gate step 5, babysit GREEN) exist. TASK-GRAPH columns `milestone`, `pr` and `ticket` exist. The ticket template has `Type` and `Source` as single bullet lines. `next.sh report pr-<pr> merge-body` is a valid counter call, and its file name does not match the `pr-*-stale-body-*.md` globs used by drive-loop.sh and manage.md.
- Testable criteria: every criterion is a script behavior or an anchored prose phrase. No count, line number or closed list is pinned. Expected values trace to the ticket's own rules and owner answers (Q108, no ids, no suffix).
- Existing tests: test_manage_next_calls.py anchors only the tech-lead stale-body sentences and Batch gate unsaved lines. None of those is a sentence the ticket changes. The allow tests (test_checkout, test_checks_evidence, test_upgrade_plan) assert individual rules and the header's Always allowed words, not a count. The Existing tests Scope bullet states a rule, not a list.
- Open questions: none. Decisions: PROJECT.md Decisions says nothing on commit messages. Invariants: the three named are the right ones, and the script is read-only.
- Contracts and lessons: the stdout forms, exit codes, per-exit caller behavior and allow rule are all stated, as the LESSONS script-contract entry requires.
- Correct as written: `gh pr create` without a terminal accepts `--body ""` (gh tests that the flag was set). `gh pr merge` has `--subject` and `--body-file` for squash and merge. `gh api -f title=... -F body=@file` is valid. All four are listed as unverified assumptions.
- Size about 190 LOC, under the cap. No open ticket in TASK-GRAPH overlaps (ENG-088 and ENG-089 touch other prompts). Risk `high` is right. On merge `none` is valid. No migration. Input is CLI arguments of at most 5 fields and a flat parse, so no schema library.
- Docs: no README, docs, references or pipelines file states the PR title or the merge line. The grep bullet covers manage.md Commits and common.md.

## Notes

- TASK-GRAPH row ENG-091 shows risk `standard`; the ticket says `high`. The manager should update the row.
- The existing permission paragraph says "`--with-merge` adds the `checks-evidence.sh` rule too", but allow.sh has the checks-evidence rule in the base list. When the implementer names `merge-message.sh` there, the sentence should say plain `allow.sh` grants both, as the ticket states for the new rule.
- The prose check asserts that `--subject` and `--body-file` are named on the merge line. It does not distinguish `rebase` (no flags) from `squash` and `merge`. The criterion's phrase "exactly when printed" should be one of the anchored phrases, so dropping the condition fails.
- Out-of-scope findings: none.
