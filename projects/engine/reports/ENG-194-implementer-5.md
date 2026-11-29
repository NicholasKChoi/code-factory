# ENG-194 implementer report 5

- Ticket ENG-194, branch eng-194-lint-sibling-overlap-warning, tip a62bdfaf6af7047e80ddde71d003487c0ebac28e
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-194-lint-sibling-overlap-warning
- Base: origin/main 87de979 (checkout.sh created it new, so no own-commit check applies).

## Files touched
- scripts/ticket-lint.py: `sibling-overlap` warning (`depends_on`, `reaches`, `sibling_overlap`), a pair dedupe set on `Report`, header docs. It runs only with `--graph`.
- commands/manage.md: the Rework lint call and the post-re-spec lint call now pass `--graph "$PROJECT_DIR/TASK-GRAPH.md"`.
- agents/ticket.md: the Explore Depends-on sentence says the same file counts as the same section, a re-spec adding an overlap sets Depends on, and the lint warns `sibling-overlap`.
- tests/acceptance/test_ticket_lint_siblings.py: new, 6 tests.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_ticket_lint*.py'`: 35 tests, OK. This includes the pre-existing lint tests, with no assertion edited.
- `python3 -m unittest discover -s bot/tests`: 113 tests, OK (36 skipped, discord.py absent locally).
- The new file ran alone with `python3 -m unittest test_ticket_lint_siblings` from `tests/acceptance`: 6 tests, OK. It is an acceptance spec, and no `acceptanceSetup` is set.
- Invariants encoded:
  - Open siblings that share a file produce one warning naming both ids and the file, with exit 0.
  - A direct or indirect Depends-on in either direction silences it. Each case has a control that warns once the dependency is removed.
  - Integrated, superseded, and discarded siblings, and a sibling with no graph row, are ignored. An open status warns.
  - Different files, and a path named only after `**Out of scope:**` (on either ticket), do not warn.
  - Without `--graph` the rule prints nothing.
  - A single ticket path warns against an open sibling.

## Doc claims
- agents/ticket.md: "editing or appending to the same file as an open sibling counts as the same section however small the edit, and a re-spec that adds such an overlap sets `Depends on` too" is a rule the lint enforces.
- agents/ticket.md: "`ticket-lint.py --graph` warns `sibling-overlap` for two open tickets that name one file with no dependency between them". `sibling_overlap` in scripts/ticket-lint.py does this, and the tests exercise it.
- scripts/ticket-lint.py header: the `sibling-overlap` entry matches `sibling_overlap`. "Each pair is reported once per run" matches the `rep.overlaps` dedupe, which is keyed on the pair and the file.

## Pinned outputs
None.

## Bug regression
- The test is `test_open_siblings_sharing_a_file_warn_once_naming_both_ids_and_the_file`.
- I ran it in the `regress-194` scratch at base 87de979, after copying the test file in. The command was `python3 -m unittest test_ticket_lint_siblings.SiblingOverlapTest.test_open_siblings_sharing_a_file_warn_once_naming_both_ids_and_the_file`.
- It failed at test_ticket_lint_siblings.py:47: `AssertionError: 0 != 1 : []`. The scratch is removed.

## Mutation checks
These ran in the `mutate-eng-194` scratch, committed from the task checkout's state. No dependency install was needed because the stdlib suffices. `tree-record.sh` on the task checkout before and after gave the same output (status listing plus hash a6822570bd88...), so they match. The scratch is removed. Test file lines are in tests/acceptance/test_ticket_lint_siblings.py.

| Item (test file line) | Break (scripts/ticket-lint.py, `sibling_overlap` or `reaches` unless noted) | Failed assertion |
|---|---|---|
| 46 exit 0 | the warning emitted with `warn=False` | :46 |
| 47 exactly one warning | the pair dedupe condition replaced with `if True` | :47 |
| 49 both ids and the file named | the file dropped from the message | :49 |
| 67 and the 4 table rows | dropped `reaches(sib, mine)`, then dropped `reaches(mine, sib)`. The two direct rows (a direct Depends-on in each direction) fail under either break. | :67 |
| 67 indirect rows | `reaches` follows only the first hop | :67, rows "indirect, linted depends" and "indirect, sibling depends" |
| 71 control | the rule never warns | :71 |
| 78 done statuses (3 rows) | the `DONE` check replaced with `False` | :78, rows integrated, superseded, discarded |
| 80 open status warns | the rule never warns | :80 |
| 82 no graph row | a missing row treated as open | :82 |
| 87 different files | files compared by directory | :87 |
| 89 sibling's out-of-scope path | `scope_paths` stops splitting on Out of scope | :89 |
| 92 linted ticket's out-of-scope path | the linted ticket's paths taken by a regex that ignores Out of scope | :92 |
| 97 without graph | the rule runs with an empty graph, treating every sibling as open | :97 |
| 102 single-path baseline | files compared by directory | :102 |
| 105 single-path exit 0 | the warning emitted with `warn=False` | :105 |
| 106 single-path one warning | siblings with a higher id skipped | :106 |
| 107 single-path file named | the file dropped from the message | :107 |

Stated choices:
- Indirect Depends-on: the rejected alternative is direct-only, run as the `reaches` break above.
- Either direction: the rejected alternatives are each one-sided `reaches`.

## Codegen, build, lint
- No `codegen` or `build` command is set.
- `commands.lint`'s `py_compile` portion passed. shellcheck was not touched, since no shell script changed.

## Invariant check
- Rules agree across agents: the Depends-on rule is stated only in agents/ticket.md, and the manage.md lint calls pass `--graph`.
- Merging stays gated: no PR operations were added.
- Plugin paths stay portable: manage.md uses `${CLAUDE_PLUGIN_ROOT}`.

## Unverified assumptions added
None.

## Out-of-scope findings
- The `--graph` skip of done tickets applies only in directory mode. A done ticket linted by a single path still runs `sibling_overlap`. This is harmless.
- I ran `scripts/ticket-lint.py --graph /dev/null .claude` as a quick check. It crashed with a Traceback, with no error handling for a missing `.claude` path. This predates my change and I did not investigate it.

## Verdict
verdict: needs_review
tip: a62bdfaf6af7047e80ddde71d003487c0ebac28e
