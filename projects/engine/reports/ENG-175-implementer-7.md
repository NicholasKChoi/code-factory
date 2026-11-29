# ENG-175 implementer report 7 (Rework 1)

- Ticket ENG-175, branch eng-175-board-decided-so-far, tip 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf (was 2bf8241), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-175-board-decided-so-far.
- checkout.sh task reused the checkout; no origin/<branch> ref existed, so the own-commit check was skipped.

## Files touched
- templates/QUESTIONS.md: the Decided so far rule now reads "Nothing relevant: no lines. `blocks` names no id: no call and no lines. A non-zero exit from the script does not stop the draft." (the exact replacement text).
- tests/acceptance/test_decided.py: unchanged. Every row got a break that fails it (below), so none was rewritten or deleted.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_decided.py`: 9 tests, OK. The change was one template line, so I did not rerun the full suite, lint, or build.
- Doc claim: templates/QUESTIONS.md Decided so far. The skip-on-no-id and skip-on-nothing-relevant cases are now separate sentences, matching agents/research.md Board item (the same wording the ticket's fix gave).

## Mutation checks
These ran in the `mutate-eng-175` scratch against the final test file, with the break applied to scripts/decided.sh and reset after each (`git checkout --`, then `git diff --exit-code`). `mutation-items.sh` printed 23 items.

`tree-record.sh` on the task checkout before and after: the status listing is empty both times and the hash is `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (diff confirmed they match). The scratch needed no provisioning because the tests are stdlib unittest. It was removed.

| Item (test_decided.py) | Break (scripts/decided.sh) | Failing line |
|---|---|---|
| 83 assertion, `lines()` returncode 0 | design file missing makes the script `sys.exit(1)` | 83 (reached from 126 and 113 via 87) |
| 91 test def / 94 assertion | drop the project emit | 94 |
| 103 test def / 104 assertion | `ARCHIVE.md` not read | 104 |
| 105 assertion | `entries` returns `[:2]`; ENG-4 and ENG-1 still equal, so 104 passes | 105 |
| 107 test def / 108 assertion | an id with no row resolves to `none`, so milestone id M1 is lost | 108 |
| 110 test def / 112 row ENG-2 (milestone `none`) | `none` not skipped (design/none.md exists in setUp) | 113 |
| 112 row ENG-3 (missing design file) | missing design file exits 1 | 113 via 83 |
| 112 rows ENG-99 and backlog (unknown id) | a miss returns the last data row's milestone (ARCHIVE's M1); only these two rows fail | 113 (two subtests) |
| 115 test def / 117 assertion | no dedupe (`if True`) | 117 |
| 121 test def / 127 assertion | compare the raw stripped comma parts, not the first token | 127 |
| 129 assertion | substring match of ids in the raw value; 127 still passes | 129 |
| 133 test def / 135 row `()` and row `(p,)` | drop the `$# -ge 2` check (exit 1 and 0, not 2) | 136, two subtests |
| 135 row `(p, "")` | empty-argument check only on arg 1 | 136, one subtest |
| 135 row `("", "ENG-1")` | empty-argument check only on args 2+ | 136, one subtest |
| 138 test def / 142 assertion | missing PROJECT.md exits 3 | 142 |
| 143 assertion | stderr message omits the path | 143 |
| 145 test def / 148 assertion | always print (`if True`) | 148 |

Rejected alternatives written as working implementations: raw glossed value (127), substring match (129), a missing row falling through to another row's milestone (113).

## Codegen, build, lint
Not rerun; the only change after the previously reviewed tip is the one template line, and commands.codegen and commands.build are empty.

## Invariant check
Rules agree across agents: templates/QUESTIONS.md now matches agents/research.md on the no-id skip. No other invariant is touched.

## Unverified assumptions added
none

## Out-of-scope findings
none

## Verdict
verdict: needs_review
tip: 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf
