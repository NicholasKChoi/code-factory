# ENG-176 ticket report 3 (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-176-discovery-record-scanned-sha.md`

## Summary

"Record the base SHA a discovery scanner was launched at, not the one read at record time": a Bug in `scripts`, standard risk, about 45 LOC, no dependencies. I folded in both spec gaps from spec-gate report 2 and both of its Notes:

- Gap 1 (window end): I took option (b). Step 1 of `pipelines/discovery.md` now only captures the SHA with `discovery.sh base`, and the scanners are not given it. Step 1 must say why a scanner reading past that SHA is safe: the stamp is then an earlier bound, and the next `docs` run rescans the overlap. Context explains the same rule. `agents/discovery.md` is now marked unchanged, and the ticket says why: its window, the new-debt log, and the lint-drift scratch keep reading the moving ref. The conditional "only if" line is gone, and Out of scope is reworded to match.
- Gap 2 (`[mechanical]`): `record --sha <rev>` stamps the full commit SHA that `<rev>` resolves to, never the argument text. A new criterion covers an abbreviated SHA and a ref name.
- Note on criterion 1: it now says only that the regression test "fails at the base".
- Note on the fetch: Scope says `base` reads the local ref and does not fetch. Criterion 6 now requires a test that a commit pushed to origin but not fetched is not printed.

Criteria cover:
- the regression
- `record` without `--sha` behaving as before
- a `--sha` that resolves to no commit
- full-SHA normalization
- `--sha` stored alongside the watermarks
- `base` matching `record` without fetching
- the doc wording
- invariants

Diagrams: none (single component, outside the core loop).

Open questions: none.

Overlap: none found with open tickets.

Docs line: `pipelines/discovery.md`, `docs/guide.md`. Both docs are present at the base.

Lint: 0 errors, 1 warning. The warning is on criterion 7, which is review-only. It stands because it checks doc wording in `pipelines/` and `docs/`, which no test can run.

Searches: only `pipelines/discovery.md` (call block) states the record-time stamp, and it is in Scope. Nothing in `agents/`, `commands/`, `references/`, `docs/`, or `README.md` states it. `docs/guide.md` `DISC` lists the subcommands. In `tests/acceptance/test_discovery.py`, only `test_docs_waits_for_the_base_to_advance` pins the stamped SHA, and it keeps its assertions.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-176-discovery-record-scanned-sha.md
risk: standard
questions: 0
