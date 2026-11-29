# ENG-190 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-190-babysit-green-skipped-required-check.md`

Summary: Bug, component commands, risk high (merge-gate ordering; adjacent to Merging stays gated), about 30 lines of prose, Depends on ENG-181 (same Mode `babysit`, Auto-merge condition, and `commands/init.md` text; ENG-181 is still in rework). Prose-only fix, so the criteria are input scenarios, with the implementer's report to quote base and changed prose.

- Cause: a babysitter GREEN after a `ci-wait.sh` exit 1 for a skipped required check is logged and treated as a merge caller in Head pin, Rebases `--in-flight`, and open-PR pass step 2. Auto-merge's checks condition lists no babysitter GREEN as evidence. The babysitter tick reads `gh pr checks` without the required names, so it sees no failed check. The open-PR pass is safe because `checks-evidence.sh` ignores a logged GREEN when `requiredChecks` is non-empty.
- Fix: the decision stays in `checks-evidence.sh` and `ci-wait.sh`, which already have tests for both branches. With a non-empty list, the walk re-judges a babysitter GREEN through the open-PR pass's `checks-evidence.sh` call and declines on non-zero. With an empty list nothing changes. Every statement of the babysit GREEN merge path is folded to the same rule.
- Init: `commands/init.md` offers the workflow path (`.github/workflows/<file>`) when a workflow has no `name:`.
- Docs line: manage.md Mode `babysit` and Auto-merge, init.md, and the `docs/guide.md` babysitter row.
- Diagram: one flowchart (babysit GREEN re-judged through `checks-evidence.sh`).
- Open questions: none.
- Overlap: ENG-181 text only (hence the dependency). The prose is written against ENG-181's end state.
- The `tests/acceptance/test_ci_wait.py` path is new in ENG-181, so the ticket refers to it as the test ENG-181 adds. Lint passes.
- Self-check items 1 to 15 and 17: not run, because risk is high and spec-gate runs them.
- The ticket-lint `--spec` check passed at origin/main.
- No scratch checkout was made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-190-babysit-green-skipped-required-check.md
risk: high
questions: 0
