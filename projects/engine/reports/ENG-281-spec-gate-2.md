# ENG-281 spec-gate report 2

Ticket: `tickets/ENG-281-port-push.md`, read against `origin/main` after `git fetch`. No scratch checkout was made. Depends on ENG-264, ENG-266 and ENG-268, all integrated in the graph.

`ticket-lint.py --graph --spec` exits 0 with no errors. Its warnings:
- `sibling-overlap` against ENG-267, ENG-269, ENG-270 and ENG-282. The files named are hub-style prompt and doc files, or a one-line comment in `checkout.sh`. ENG-269 and ENG-270 have no edge to this ticket. Conflicts there are mechanical, and the rebase agent resolves them.
- `critical-path` on `scripts/checkout.sh`. The only edit is one comment line, and `read_rows`, `judge_checkout` and `clear_scratch_path` are untouched, so Risk stays `standard`.

## Checks

1. **Grounded scope.** Every named file exists at the base: `scripts/push.sh`, `rebase.sh:441-442`, `checkout.sh:294`, `test_push.py:73`, `test_allow_coverage.py:160`, the prompt sites, and `run-pass.py:1167` (`self.script("push", ...)`). A search for `push.sh` under `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, `templates/`, `bot/`, `hooks/`, `CLAUDE.md`, `scripts/`, and `tests/` finds exactly the sites in Scope, plus `scripts/allow.*` handled by another ticket and frozen `migrations/`. CONTEXT.md, INVARIANTS.md, LESSONS.md and PROJECT.md do not name it.
2. **Testable criteria.** Met, except for one case (Spec gaps).
   - The behaviors quoted match the `.sh` header and code: the status codes, the `[1-9][0-9]*` full match, the HTTPS-form patterns, and the retry messages.
   - `push` is already in `modelcheck.py`'s ported-script list.
   - Tests that depend on the change: `test_push.py` (line 73 runs the `.sh`), `test_allow_coverage.py:160`, and `test_rebase.py`, which goes through the `rebase.sh` call line. `test_plugin_callers.py` runs a `run-pass.py`/`push` row against stub `.py` and `.sh` pairs and needs no edit. `test_python_allow_rules_migration.py:179-180` names the `push` rule rows as data and is unaffected. The Scope rule for added tests covers any further site.
3. **Open questions.** None.
4. **Invariants.** Named, with a reason for each, and no criterion contradicts one.
5. **Contracts.** Uses the M7 "Ported script" contract and `script_cmd`. `plugin.py` prefers the `.py` when it exists, which matches the criterion.
6. **Size.** About 80 LOC, standard.
7. **Diagrams.** Correctly omitted.
8. **Decisions.** Consistent with the M7 design.
9. **On merge.** `none` is valid.
10. **Risk.** `standard` holds. The port keeps behavior, and no `criticalPaths` symbol changes.
11. **Docs.** All stale sites are in Scope.
12. **Input validation.** N/A: one environment variable and a URL, both hand-checked.
13. **Correct as written.** Quoted messages and patterns match `push.sh` at the base. The `rebase.sh` fallback text and the `push_error` first-line behavior are as the ticket states. The Type is Feature and fits.
14. **Throwaway work.** ENG-284 (`rebase.py`) depends on this ticket, so the `rebase.sh` edit is not thrown away by an unordered ticket.
15. **Unverified assumptions.** The happy path and the failure paths for `timeout`, `git push` and `gh auth git-credential` are listed.
16. Not applicable at `standard`.
17. No exception clauses are added against a rule stated elsewhere.

## Notes

- The model's usage-row rule (`usage: {script} <checkout dir>` only) is right: bash prefixes `${1:?}` messages with a path and line number.
- Criterion 62's "new-name text the Scope names" is covered by the Scope rule for renamed assertions.

## Spec gaps

- Acceptance criteria, `run-pass.py` state-push criterion - the criterion says a test running `run-pass.py`'s state push "with `push.py` present and `push.sh` absent passes, and fails if it still names the `.sh`", but that case already holds at the base: the existing `test_plugin_callers.py` row `("run-pass.py", "push", ...)` runs with a stub `.py` alone and passes today, so no setup can make it fail on this change, and an implementer would not know what new test is wanted - fix: restate it as a test that runs the real `push.py` through `run-pass.py`'s state push (`pushState` true) against the scratch origin, with no `push.sh` in the plugin dir, and asserts the state branch tip lands on origin; alternatively drop the criterion and let the existing row plus `script_cmd("push")` returning the `.py` form carry it [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
