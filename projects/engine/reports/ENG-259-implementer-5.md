# ENG-259 implementer report 5

- Ticket ENG-259, branch `eng-259-ticket-lint-skip-fenced-headings`, tip `e82b5c5080cefc741f463ab5d94376b25d92cbcd` (base 6e0c43c5), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-259-ticket-lint-skip-fenced-headings`.

## Files touched
- `scripts/ticket-lint.py`: imports `verdict`; new `headings` (non-fenced `## ` lines via `verdict.fence_map`) and `section_body`; `lint`'s `h2`, `section`, and `scope_paths` use them.
- `tests/acceptance/test_ticket_lint_args.py`: new `FencedHeadingCase` (added to the nearest existing ticket-lint file) plus a `load_lint` helper; existing cases untouched.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p 'test_ticket*.py'`: 69 pass. `commands.unit`: 160 run, 63 skipped (discord.py absent), OK. Lint command: passes (load_budget, allow_coverage, migration-check OK).
- Invariants encoded: fenced `## ` lines (backtick or tilde) never count as history, core, or Scope/Context headings, and never end a section; real headings after a closed fence still count; `scope_paths` and `section` skip fenced starts and end bounds.
- No pre-existing test edited. No acceptance spec file added (the new cases are in an existing acceptance unit file; ran with the single-file module command above, no setup).

## Doc claims
None added or changed (no docs or comments; the helper docstrings are `headings`: "(0-based index, line) of each `## ` line outside a code fence", `section_body`: "(0-based index of the heading, [lines to the next heading]) of `## name`, or (None, [])", both true by `scripts/ticket-lint.py:headings` and `section_body`).

## Bug regression
Base 6e0c43c5, scratch `regress-ENG-259`, command `python3 -m unittest test_ticket_lint_args.FencedHeadingCase` in `tests/acceptance`. Failed at base: `test_fenced_rework_heading_is_not_a_history_section` ("rework section numbered 9, expected 3" in the `after` rows, other rows also error), `test_fenced_core_headings_do_not_duplicate_sections`, and `test_scope_paths_and_section_skip_fenced_headings` (`['fake/only.py'] != ['a/one.py', 'a/two.py', 'a/three.py']`). Scratch removed.

## Mutation checks
`mutation-items.sh` line: `at e82b5c5080cefc741f463ab5d94376b25d92cbcd 0920b1ce90cf148d`

| item | break (scripts/ticket-lint.py) | failing assertion |
|------|-------|-----|
| tests/acceptance/test_ticket_lint_args.py:96 | `headings`: drop `not fenced[i]` (base behavior) | test_ticket_lint_args.py:106 |
| claim tests/acceptance/test_ticket_lint_args.py:96 a backtick-fenced heading is skipped | `headings`: backtick fences not recognized (fence_map over lines with "```" removed) | test_ticket_lint_args.py:106 |
| claim tests/acceptance/test_ticket_lint_args.py:96 a tilde-fenced heading is skipped | `headings`: tilde fences not recognized | test_ticket_lint_args.py:106 |
| claim tests/acceptance/test_ticket_lint_args.py:96 hidden in Context, Scope, and after real Reworks | `headings` no fence skip; rows context/scope/after each fail | test_ticket_lint_args.py:106 |
| tests/acceptance/test_ticket_lint_args.py:104 | `lint`: `h2` built from raw lines | test_ticket_lint_args.py:106 |
| tests/acceptance/test_ticket_lint_args.py:106 | `headings` no fence skip | test_ticket_lint_args.py:106 |
| tests/acceptance/test_ticket_lint_args.py:108 | `headings`: once any fence opens, everything after stays fenced | test_ticket_lint_args.py:111 |
| claim tests/acceptance/test_ticket_lint_args.py:108 wrong numbering is reported | same break | test_ticket_lint_args.py:111 |
| tests/acceptance/test_ticket_lint_args.py:111 | same break | test_ticket_lint_args.py:111 |
| tests/acceptance/test_ticket_lint_args.py:113 | `headings`: stays fenced after the first fence | test_ticket_lint_args.py:115 |
| claim tests/acceptance/test_ticket_lint_args.py:113 a real section after a closed fence is reported | same break | test_ticket_lint_args.py:115 |
| tests/acceptance/test_ticket_lint_args.py:115 | same break | test_ticket_lint_args.py:115 |
| tests/acceptance/test_ticket_lint_args.py:117 | `headings` no fence skip | test_ticket_lint_args.py:120 |
| claim tests/acceptance/test_ticket_lint_args.py:117 fenced Context and Open questions headings do not duplicate sections | `lint`: `h2` from raw lines | test_ticket_lint_args.py:120 |
| tests/acceptance/test_ticket_lint_args.py:120 | same break | test_ticket_lint_args.py:120 |
| tests/acceptance/test_ticket_lint_args.py:122 | `section_body`: start found over raw headings | test_ticket_lint_args.py:129 |
| claim tests/acceptance/test_ticket_lint_args.py:122 scope_paths skips fenced start and fenced end bound | `section_body` end over raw headings (and start over raw) | test_ticket_lint_args.py:129 |
| claim tests/acceptance/test_ticket_lint_args.py:122 section skips fenced start and fenced end bound | `section`: `start + 2` to `start + 1`; `body[:-1]` | test_ticket_lint_args.py:131; test_ticket_lint_args.py:132 |
| tests/acceptance/test_ticket_lint_args.py:124 | tilde fences not recognized (row `~~~`) | test_ticket_lint_args.py:129 |
| tests/acceptance/test_ticket_lint_args.py:129 | `section_body` end over raw headings | test_ticket_lint_args.py:129 |
| tests/acceptance/test_ticket_lint_args.py:131 | `section`: `return start + 1, body` | test_ticket_lint_args.py:131 |
| tests/acceptance/test_ticket_lint_args.py:132 | `section`: `return start + 2, body[:-1]` | test_ticket_lint_args.py:132 |

Breaks ran in scratch `mutate-ENG-259` (provisioning: `checkout.sh scratch`, no dependencies needed; test file copied in, stdlib only). `tree-record.sh` on the task checkout before and after: status empty, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times (committed state; matches). Scratch removed.

## Codegen, build, lint
codegen and build unset; lint passes with zero issues.

## Invariant check
Merging stays gated: untouched (read-only lint script). Fence rule is `verdict.fence_map`'s, imported.

## Unverified assumptions added
None.

## Defects fixed
The reported bug: `lint`, `section`, and `scope_paths` scanned fenced `## ` lines (tests above).

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: e82b5c5080cefc741f463ab5d94376b25d92cbcd
