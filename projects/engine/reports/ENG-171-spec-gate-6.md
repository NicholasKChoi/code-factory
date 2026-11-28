# ENG-171 spec gate (report 6)

Verdict: READY

ticket-lint (`--graph`, `--spec`, origin/main): no errors, one warning (line 107, the review-only "every statement agrees" criterion). That criterion is on prompt and doc text no test can run, so it may stay review-checked.

## Checked

- Gate-4's one gap (Mode `merge` log, close, commit, `checkout.sh clean`, question rule) is closed by re-spec 2. Scope now makes `merge` a fourth member of the `run`/`drive`/`babysit` set outside a drive pass, and lists each manage.md statement to change: lock names in Load state, Manager lock closing paragraph, Run log, Final summary, Commits, Question board, Checkouts. I grepped origin/main for the mode-set phrasings. The manage.md sites are lines 89, 169, 395, 425, 479, 588 and 768, and every one is in Scope. The other hits are CHANGELOG history. Line 599 (closing board check) and line 252 (context cap) refer to the Final summary order and need no edit.
- The re-spec 2 items are specified and tested:
  - A detail ending in ` head <hex>` is dropped, and an `issue:` line prints with exit 0.
  - A non-zero or denied `decline` call logs one `issue:` line and no decline line.
  - The retro open-PR pass skips PRs that Mode `merge` already considered.
- Grounding: `scripts/next.sh` (`movers`, step 5, `ELIGIBLE`, the three-line header) and `scripts/merge.sh decline` (regexes, class list, usage) match the ticket's description of today's code. `scripts/declines.py` is absent and the ticket says it is new. Mode `run` steps 0.2 to 0.5 read as the ticket quotes them, including the `UNKNOWN`/`lastBaseSha` rule and the `behind:` dedupe. The TASK-GRAPH has the `pr`, `status` and `milestone` columns the new rule reads.
- Existing tests: no test sets `maxMergeRisk`, and the template value is `""`, so the rule is off in them. The ticket names the existing tests it keeps unchanged.
- Risk `high` is right: a merge action and a force-push path. Item 16 hotspots:
  - The force-push guard is tested by the named `rebase.sh` `ForkTest` cases.
  - Fire rule, repeat rule, convergence, `then:` and ordering are script tests.
  - `maxMergeRisk` reader outcomes are script tests.
  - Each Auto-merge is pinned by `--match-head-commit` in `merge.sh`.
- No open ticket removes code this ticket extends.

## Notes (non-blocking)

- ENG-167 (`spec_ready`, depends on ENG-166) changes the rebase and babysit restart behavior that Mode `merge` step 1 calls through 0.5. That is a merge-conflict risk in `commands/manage.md`, not throwaway work. Whichever lands second should rebase over the other's Mode `run` 0.5 prose.
- The Mode `merge` ordering (reconcile, rebase, Auto-merge, `then:`), the log-and-close scenarios, and the "skip PRs merge considered" dedupe live in prompt text, and criteria 105 and 106 are review-checked. A failed dedupe only repeats one pinned, idempotent Auto-merge consideration, and the rebase guard is tested. Gate 4 accepted the ordering as prose. If tech-lead wants more, the one cheap move into code is a small script that prints the set of `why:` PRs not yet considered.
