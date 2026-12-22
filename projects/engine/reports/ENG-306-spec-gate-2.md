# ENG-306 spec-gate report 2

Read at `origin/main` after `git fetch`. Ran `code-repo.sh`, then `ticket-lint.py --graph ... --spec ... origin/main`. Lint found 0 errors and only `sibling-overlap` warnings. No scratch checkout was needed.

## Checks

1. **Grounded scope.** Passes.
   - `scripts/retro-gather.sh` exists. It is 1009 lines, and the heredoc starts at line 164.
   - `scripts/plugin.py`, `mdtable.py`, and `drive-cost.py` exist. The `.sh` already calls `plugin.script_cmd("pr-comments", ...)` at line 445.
   - `tests/acceptance/test_retro_gather.py` matches the ticket's description. The `RetroCase.setUp` copy loop is at line 112. The `bash <plugin>/retro-gather.sh` calls and the two `Popen` calls are at lines 183, 540, and 600. The usage `assertIn("retro-gather.sh", ...)` checks are at lines 530 and 1125. `AllowRuleTest` is at line 1129.
   - `ModelCase` exists in `tests/acceptance/modelcheck.py` and `test_model.py`. The `models/` directory exists.
2. **Testable criteria.** Pass.
   - Scope pins no counts and no quoted current names. The only named tests, `InterruptTest`, `ReapTest`, `RecordTest`, `DueTest`, `TriggerTest`, and `HandoffTest`, are existing classes that the criteria require to pass.
   - The search criterion on call lines and mentions (criterion 61) is over prompt and doc text, so it is allowed.
   - Searching `tests/` for `retro-gather` found only `modelcheck.py:29` (the name list, unchanged) and `test_retro_gather.py`, which Scope covers.
3. **Open questions.** None.
4. **Invariants.** Named, and the criteria do not contradict them.
5. **Contracts.** The ticket matches design `M7.md` "Ported script" and `script_cmd`: the `.py` name, the logical path from `abspath(__file__)`, and the `python3` call shape.
6. **Dependencies and size.** Dependencies are stated. The LOC estimate of 50 counts only new logic, and the moved heredoc is verbatim.
7. **Diagrams.** No trigger fires.
8. **Decisions.** Consistent.
9. **On merge.** `none`, which is correct.
10. **Risk.** `standard`. `scripts/retro-gather.sh` is not a `criticalPaths` entry in REPO.md (the entries are `lock.sh`, `migrate-state.sh`, `bot/sync.py`, and `checkout.sh` symbols).
11. **Docs.** Grep of `origin/main` (excluding `migrations/`) found these names or call lines for `retro-gather.sh`:
    - `agents/retro.md`: lines 17, 33, 198.
    - `commands/manage.md`: lines 330, 583, 728.
    - `commands/upgrade.md`: line 77.
    - `pipelines/discovery.md`: line 86.
    - `pipelines/milestone.md`: line 179.
    - `pipelines/retro.md`: lines 24, 50, 53.
    - `references/manage/drive.md`: lines 85, 92, 148.
    - `templates/MILESTONES.md`: line 15.
    - `templates/QUESTIONS.md`: line 33.
    - Scope lists every file, and its "every other mention" rule covers every line. `scripts/allow.py:62` is the `allow` table, which Scope leaves alone.
12. **Input validation.** No new trust-boundary input.
13. **Correct as written.**
    - The quoted `die` prefix and `USAGE` match the `.sh` (lines 171–187).
    - `sys.argv[2:]` is the arguments at line 988.
    - The stdin claim holds. The `subprocess` calls at lines 198, 616, 800, and 978 use `DEVNULL`.
    - `board.py` is reached through `scripts/../bot/board.py`, and `drive-cost.py` through `ctx["scripts"]`. Both follow the dirname-of-`__file__` rule.
    - It is a Feature ticket, so the Type is right.
14. **No throwaway work.** No open ticket removes or replaces this code.
15. **Unverified assumptions.** Listed. The port passes real tools the same argv, and the signal assumption is stated.
16. Not applicable (`standard` risk).
17. No exception clauses are added.

## Notes

- **Unmerged dependency.** ENG-271 (`pr-comments.py`, and the `pr-comments.py` mention in the header) and ENG-268 are listed under Depends on. At base `scripts/pr-comments.sh` still exists, the header still says `pr-comments.sh`, and no ENG-271 branch exists to read. The ticket's claims about the post-ENG-271 state could not be verified, and the ticket must not start until ENG-271 is integrated.
- **Test edit that depends on ENG-271.** `test_a_pr_comments_py_alone_runs...` at line 450 does `os.remove(pr-comments.sh)`. After ENG-271 that file is gone, so the call would fail. ENG-271 should already have handled it. The implementer should confirm, since ENG-306's copy loop lists only `pr-comments.py`.
- **Sibling-overlap warnings.** All lines that overlap with sibling M7 port tickets are different one-line edits (`commands/manage.md`, `upgrade.md`, `drive.md`, `pipelines/*.md`, and `allow.py`, which this ticket does not edit). `commands/manage.md` is a hubFile. The rebase agent can resolve these conflicts, so parallel runs are acceptable.
- **Test-count hint.** `test_retro_gather.py` contains 7 `retro-gather` strings. The ticket's rule of changing every subprocess call and name covers them.

## Verdict
verdict: READY
