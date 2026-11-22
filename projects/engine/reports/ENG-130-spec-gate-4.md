# ENG-130 spec-gate (report 4)

Verdict: READY

ticket-lint: no errors or warnings (run against origin/main after fetch).

The gap from report 2 is closed. Re-spec 1 names the ref (`git rev-parse origin/<baseBranch>` after a fetch in the code repo), links only lines confirmed with `git show <sha>:<path>`, and keeps every other citation plain. It adds the per-item cap and a plain-fallback trace case.

## Checks

- Grounded scope: `agents/research.md` has `## Board item`, the "Cite every external fact" paragraph (line 39) and the `Sources` bullet (line 58). Its tools include Bash, so fetch and `git show` are available. `scripts/code-repo.sh` takes a path argument and prints the code repo. `templates/QUESTIONS.md` has "Answerable as is" with the ~1900 character cut. All match the ticket.
- Testable criteria: no search criterion over code, and no stale counts. The only test-style criterion is a reviewer trace, which is fine at `standard` risk. Only `tests/acceptance/test_next.py` mentions research, and it does not depend on the wording.
- Docs: grepping agents, commands, references, docs, README and templates for `path:line` and permalink finds only `agents/research.md` lines 39 and 58, both in Scope.
- Rule exceptions (item 17): the plain `path:line` fallback sits in the same file as the rule it qualifies, and the new rule states the report-citation scope. The `QUESTIONS.md` "no file names" rule is reconciled as an optional pointer. The debugger also reads that rule but is declared out of scope. Acceptable.
- Risk `standard`, Unverified assumptions `none` (git behavior is local and verified by the criterion trace), On merge `none`, and open questions `none`: consistent.

## Notes

- When the rule names `scripts/code-repo.sh`, write it as `${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh` (invariant: Plugin paths stay portable).
- The Depth table forbids experiments in "the main checkout". The fetch is not an experiment, but one clause saying the fetch is the only write the agent makes there would avoid a reader conflict.
