# ENG-289 ticket report 8 (re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md`

Applied the mechanical fix from implementer report 7. Scope item 3 now lets `test_allow.py` (`AllowMergeTest.test_merge_keeps_existing_entries_adds_both_forms_and_a_rerun_is_byte_identical`) and `test_allow_coverage.py` (`test_allowed_or_uncalled_exempt_entry_is_stale`) switch their sample `lock.sh` rules to `lock.py`. The cause is that `allow.py` emits the `.sh` rule only while `scripts/<name>.sh` exists. Both are dropped from the left-alone list in Scope item 3 and from criterion 86, which is now tagged `(respec 1, respec 2)`. Appended `## Re-spec 2`. The rest is unchanged, and the branch work stands.

Lint: `scripts/code-repo.sh` no longer exists, so I ran `ticket-lint.py --graph` without `--spec`. It printed no errors, only sibling-overlap warnings and the existing path and criterion-form warnings. The sibling-overlap warnings are for many open tickets that edit the same prompts and test files. They run in parallel on separate branches and merge in order, so I left them.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-289-port-lock.md
risk: high
questions: 0
