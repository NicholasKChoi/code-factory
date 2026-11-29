# ENG-194 spec-gate (round 2)

Checked at origin/main. Lint with --graph and --spec: exit 0, one warning (review-only on criterion 7).

## Notes

- Criterion 7 review-only warning is acceptable: both targets (`agents/ticket.md`, `commands/manage.md`) are prompt text no test can run. The script half is covered by criteria 1-6.
- Files checked: `scripts/ticket-lint.py` (`lint`, `scope_paths`, `DONE`, `read_graph`, header rule list), `agents/ticket.md` Explore (sentence at line 22), and `commands/manage.md` (the Rework lint at ~815 and the post-re-spec lint at ~875 both omit `--graph`; the call at ~701 and the ticket and spec-gate calls already pass it). No other statement of the sibling Depends-on rule exists in agents, commands, pipelines, references, docs or README. Risk `standard` is right: the script is not a criticalPaths entry.
- In directory mode both tickets of an overlapping pair are linted, so the pair may be warned twice (once from each side). Say whether the output is deduplicated; either is fine, but a test should not pin a count.
- A linted ticket with no graph row of its own (a fresh draft) or with a done row is unspecified. State the behavior; the sibling rules already say a rowless sibling is ignored.
- Reachability should tolerate Depends-on cycles (a visited set) and a Depends-on id with no ticket file (archived).

## Spec gaps

- Scope, Tests line - names `tests/acceptance/test_ticket_lint_invariants.py` as an example of an existing test that runs lint with `--graph` over several tickets, but that file never passes `--graph`; the only existing `--graph` use is `test_depends_needs_a_row_or_ticket_file` in `tests/acceptance/test_ticket_lint_spec.py`, which lints a single ticket - an implementer would hunt for a nonexistent dependency - replace the example with the rule only ("every existing lint test keeps its assertions") or name the right file [mechanical]
- Acceptance criterion 3 - "a test fails if the row status is ignored" is circular and not an observable outcome - an implementer cannot tell what case is required - rewrite as: a sibling that shares a file with the linted ticket and whose graph row is each of integrated, superseded and discarded produces no warning, and the same sibling with an open status produces one [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
