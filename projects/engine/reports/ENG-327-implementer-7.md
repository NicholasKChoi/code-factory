# ENG-327 implementer report

- Ticket: ENG-327
- Branch: `eng-327-inline-hubfiles-list` (one commit on `origin/main` 0199545)
- Tip: `c878257c4689c0da9791507668193f1b3612b4d1`
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-327-inline-hubfiles-list`
- Checkout sync: the script reused an existing checkout. It had no `origin/eng-327-inline-hubfiles-list` ref, so the own-commit check does not apply.

## Files

- `scripts/ticket-lint.py`: `read_critical_paths` reads the accepted forms and raises `ValueError` for the rest; `main` checks `criticalPaths` before linting with `--spec`; header updated.
- `scripts/ticket-deps.py`: a rejected `hubFiles` takes the exit 1 path; header updated.
- `tests/acceptance/test_ticket_deps.py`: new cases for one-line, block, accepted and rejected forms; `deps_process` split out of `run_deps`.
- `tests/acceptance/test_ticket_lint_spec.py`: new `criticalPaths` cases; `lint` also records stderr.

## Choices the reviewer should check

- In the block form a comment now starts only at a `#` that follows whitespace, the key-line rule. Before, any `#` cut the line, so `- src/a.py#1` read as `src/a.py`, a partial read.
- Block entries need matching quotes, and a bare one cannot start with `[` or `{` or end with `:`.
- Under an entry, `word:` lines indented past the dash are ignored keys, and lines indented past such a key are its continuation. Any other non-`- ` line is rejected.
- A `symbols:` list that holds a bracket is rejected.
- A REPO.md found in the state dir that is not UTF-8 now makes the `--spec` lint exit 2 with one line (before: a traceback).
- An indented `hubFiles:` or `hubFiles :` is still not seen as the field, as before.

## Tests

| Command (each through `run-command.py`) | Result |
|---|---|
| `python3 -m unittest discover -s tests/acceptance -p test_ticket_deps.py` | 18 passed |
| `python3 -m unittest discover -s tests/acceptance -p test_ticket_lint_spec.py` | 29 passed |
| `python3 -m unittest discover -s bot/tests` | 163 run, OK, 67 skipped (`discord.py` not installed, REPO.md Tooling gaps) |

Before the last two small edits I also ran `test_ticket_lint_args`, `test_ticket_lint_invariants`, `test_ticket_lint_siblings` and `test_hub_files_migration` with the two edited modules: 85 passed.

Invariants encoded: a rejected list stops the script with nothing on stdout and the ticket bytes unchanged; each script rejects only the field it reads.

I also read this repo's own state `REPO.md` with the new parser: all four `criticalPaths` entries (with `checkout.sh` symbols) and both `hubFiles` entries read, and `templates/REPO.md` reads as two empty lists.

No pre-existing test had an assertion, row or case changed. `run_deps` and `lint` (helpers) were edited as listed under Files.

## Bug: regression at base

Base `0199545fbfaafb5e42c7723943d23086d7ca5817`, scratch `regress-ENG-327` with the two new test files copied in:
`run-command.py <scratch> "cd tests/acceptance && python3 -m unittest test_ticket_deps test_ticket_lint_spec"`: 47 run, 51 failures (subtests counted). Per criterion:

1. One-line `hubFiles`: line 112, `'ENG-1, ENG-2, ENG-3, ENG-4' != 'ENG-4'`.
2. One-line `criticalPaths`: `test_ticket_lint_spec.py:62`, `0 != 1`.
3. Block list past comments: line 120, `'ENG-1' != 'none'`, both subtests.
4. Rejected `hubFiles`: line 196, `(0, ...) != (1, '')`.
5. Rejected `criticalPaths`: line 75, `(0, '')` or `(1, ...)` `!= (2, '')`.
6. Each script's own field: `test_ticket_deps.py:209`, `'hubFiles' not found in ''`.

## Doc claims

`scripts/ticket-lint.py` header:
- "Exit 2 is usage, or, with --spec, a REPO.md `criticalPaths` that read_critical_paths rejects (one stderr line, no lint output)." `main`, the `if spec:` block; the older sentence about unreadable inputs stays.
- "With --spec, REPO.md (--repo-md, else the one in the state dir above the ticket's projects/<slug>/tickets/) gives criticalPaths; without one, critical-path is skipped." `find_state_file`, `spec_checks`, `lint`.

`read_critical_paths` docstring:
- "Reads `[]`, an empty quoted string, a one-line list of paths, and the block form (`- path:` entries with optional one-line `symbols:`, or bare strings). Raises ValueError, naming the file, field, and text, for a second key line of the field or any other value or line in it." `read_critical_paths` and its `reject`.

`scripts/ticket-lint.py` comments:
- "A bare item of a one-line list may hold a `[..]` glob class, but not start with a bracket or brace." `LIST_ITEM`.
- "indents of the current entry and of its ignored key" `dash`, `other_key`.
- "Before any ticket is linted, so a rejected list leaves stdout empty." `main`.

`scripts/ticket-deps.py` header:
- "Paths listed in REPO.md `hubFiles` (empty when absent; forms as ticket-lint.py read_critical_paths) are skipped on both sides" `main`.
- "exit 1 with a message for an unreadable graph or ticket, or a `hubFiles` in a rejected form (the ticket file is left unchanged)." `main`, the `except (OSError, ValueError)` branch, which returns before `add_dependency`.

## Pinned outputs

None.

## Mutation checks

`at c878257c4689c0da9791507668193f1b3612b4d1 f20c215b3355517c`

Run in the `mutate-ENG-327` scratch of the branch, one break at a time, each reset with `git checkout` and checked with `git diff --exit-code`. No dependency install is needed (stdlib only; `commands.codegen` unset). `tree-record.py` on the task checkout before and after: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match.

Lint is `scripts/ticket-lint.py`, deps is `scripts/ticket-deps.py`. Where an item is a call that goes through `run_deps`, a failure inside that helper is at line 73 (its exit-code check).

| Item | Claim | Break (and rejected alternative) | Failing line |
|---|---|---|---|
| tests/acceptance/test_ticket_deps.py:104 | | lint:326 a one-line list returns the block entries (base behavior) | tests/acceptance/test_ticket_deps.py:112 |
| claim tests/acceptance/test_ticket_deps.py:104 | a one-line list is read | lint:326 returns the block entries | tests/acceptance/test_ticket_deps.py:112 |
| claim tests/acceptance/test_ticket_deps.py:104 | skips listed files from Scope | deps:102,108 hubs not removed from either Scope side | tests/acceptance/test_ticket_deps.py:112 |
| claim tests/acceptance/test_ticket_deps.py:104 | skips listed files from the PR | deps:102,115 hubs not removed from the ticket or the PR files | tests/acceptance/test_ticket_deps.py:112 |
| claim tests/acceptance/test_ticket_deps.py:104 | only the listed files | deps:102 any hub list empties the Scope | tests/acceptance/test_ticket_deps.py:112 |
| tests/acceptance/test_ticket_deps.py:112 | | lint:326 returns the block entries | tests/acceptance/test_ticket_deps.py:112 |
| tests/acceptance/test_ticket_deps.py:114 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:120 |
| claim tests/acceptance/test_ticket_deps.py:114 | a block list is read | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:120 |
| claim tests/acceptance/test_ticket_deps.py:114 | past comments | lint:291 `[]` anywhere on the key line returns empty (comment decides the form, as at base) | tests/acceptance/test_ticket_deps.py:120 |
| tests/acceptance/test_ticket_deps.py:118 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:120 |
| tests/acceptance/test_ticket_deps.py:120 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:120 |
| tests/acceptance/test_ticket_deps.py:122 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:145 |
| claim tests/acceptance/test_ticket_deps.py:122 | accepted forms are not rejected | lint:292 `''` no longer accepted | tests/acceptance/test_ticket_deps.py:73 |
| claim tests/acceptance/test_ticket_deps.py:122 | skip the listed files | deps:102,108 hubs not removed from Scope | tests/acceptance/test_ticket_deps.py:145 |
| tests/acceptance/test_ticket_deps.py:143 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:145 |
| tests/acceptance/test_ticket_deps.py:145 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:145 |
| tests/acceptance/test_ticket_deps.py:147 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:151 |
| claim tests/acceptance/test_ticket_deps.py:147 | a field ends at the front matter's closing line | lint:284 whole file scanned instead of the front matter | tests/acceptance/test_ticket_deps.py:73 |
| tests/acceptance/test_ticket_deps.py:151 | | lint:327 block form returns `[]` | tests/acceptance/test_ticket_deps.py:151 |
| tests/acceptance/test_ticket_deps.py:153 | | lint:292 key-line form not checked | tests/acceptance/test_ticket_deps.py:196 |
| claim tests/acceptance/test_ticket_deps.py:153 | a rejected list exits 1 | lint:292 key-line form not checked | tests/acceptance/test_ticket_deps.py:196 |
| claim tests/acceptance/test_ticket_deps.py:153 | leaves the ticket | deps:95 the ticket is written on the error path | tests/acceptance/test_ticket_deps.py:199 |
| tests/acceptance/test_ticket_deps.py:191 | | lint:292 key-line form not checked | tests/acceptance/test_ticket_deps.py:196 |
| tests/acceptance/test_ticket_deps.py:196 | | lint:292 key-line form not checked | tests/acceptance/test_ticket_deps.py:196 |
| tests/acceptance/test_ticket_deps.py:197 | | lint:277 message omits the text found | tests/acceptance/test_ticket_deps.py:197 |
| tests/acceptance/test_ticket_deps.py:199 | | deps:95 the ticket is written on the error path | tests/acceptance/test_ticket_deps.py:199 |
| tests/acceptance/test_ticket_deps.py:201 | | lint:697 generic lint message | tests/acceptance/test_ticket_deps.py:211 |
| claim tests/acceptance/test_ticket_deps.py:201 | each script rejects only the field it reads | lint:695 the lint also reads `hubFiles` | tests/acceptance/test_ticket_deps.py:211 |
| tests/acceptance/test_ticket_deps.py:209 | | lint:277 message omits field and text | tests/acceptance/test_ticket_deps.py:209 |
| tests/acceptance/test_ticket_deps.py:210 | | lint:277 message names both fields | tests/acceptance/test_ticket_deps.py:210 |
| tests/acceptance/test_ticket_deps.py:211 | | lint:697 generic lint message | tests/acceptance/test_ticket_deps.py:211 |
| tests/acceptance/test_ticket_deps.py:212 | | lint:697 lint message also names `hubFiles` | tests/acceptance/test_ticket_deps.py:212 |
| tests/acceptance/test_ticket_lint_spec.py:59 | | lint:326 returns the block entries (base behavior) | tests/acceptance/test_ticket_lint_spec.py:62 |
| claim tests/acceptance/test_ticket_lint_spec.py:59 | one-line critical paths are read | lint:326 returns the block entries | tests/acceptance/test_ticket_lint_spec.py:62 |
| claim tests/acceptance/test_ticket_lint_spec.py:59 | require high | lint:416 the error fires whatever the Risk | tests/acceptance/test_ticket_lint_spec.py:64 |
| tests/acceptance/test_ticket_lint_spec.py:62 | | lint:326 returns the block entries | tests/acceptance/test_ticket_lint_spec.py:62 |
| tests/acceptance/test_ticket_lint_spec.py:63 | | lint:425 message reworded | tests/acceptance/test_ticket_lint_spec.py:63 |
| tests/acceptance/test_ticket_lint_spec.py:64 | | lint:416 the error fires whatever the Risk | tests/acceptance/test_ticket_lint_spec.py:64 |
| tests/acceptance/test_ticket_lint_spec.py:66 | | lint:695 no upfront check | tests/acceptance/test_ticket_lint_spec.py:75 |
| claim tests/acceptance/test_ticket_lint_spec.py:66 | rejected list exits 2 | lint:695 no upfront check | tests/acceptance/test_ticket_lint_spec.py:75 |
| claim tests/acceptance/test_ticket_lint_spec.py:66 | before any lint output | lint:695,418 the list is checked only when a ticket's critical-path rule reaches it | tests/acceptance/test_ticket_lint_spec.py:75 |
| tests/acceptance/test_ticket_lint_spec.py:74 | | lint:695 no upfront check | tests/acceptance/test_ticket_lint_spec.py:75 |
| tests/acceptance/test_ticket_lint_spec.py:75 | | lint:695 no upfront check | tests/acceptance/test_ticket_lint_spec.py:75 |
| tests/acceptance/test_ticket_lint_spec.py:76 | | lint:277 message omits the text found | tests/acceptance/test_ticket_lint_spec.py:76 |
| tests/acceptance/test_ticket_lint_spec.py:77 | | lint:697 an extra stderr line | tests/acceptance/test_ticket_lint_spec.py:77 |
| tests/acceptance/test_ticket_lint_spec.py:79 | | lint:691 the list is checked without `--spec` too | tests/acceptance/test_ticket_lint_spec.py:81 |
| claim tests/acceptance/test_ticket_lint_spec.py:79 | not read without `--spec` | lint:691 the list is checked without `--spec` too | tests/acceptance/test_ticket_lint_spec.py:81 |
| tests/acceptance/test_ticket_lint_spec.py:81 | | lint:691 the list is checked without `--spec` too | tests/acceptance/test_ticket_lint_spec.py:81 |
| tests/acceptance/test_ticket_lint_spec.py:83 | | lint:694 only file arguments are checked | tests/acceptance/test_ticket_lint_spec.py:88 |
| claim tests/acceptance/test_ticket_lint_spec.py:83 | a directory argument checks critical paths | lint:694 only file arguments are checked | tests/acceptance/test_ticket_lint_spec.py:88 |
| claim tests/acceptance/test_ticket_lint_spec.py:83 | before linting | lint:695,418 the list is checked only when a ticket's critical-path rule reaches it | tests/acceptance/test_ticket_lint_spec.py:88 |
| tests/acceptance/test_ticket_lint_spec.py:88 | | lint:694 only file arguments are checked | tests/acceptance/test_ticket_lint_spec.py:88 |

### Each table row (59 subtests)

Every row failed its own subtest under the break named. Line 196 is the exit-code and stdout check, 197 the message check, 73 the exit-code check in `run_deps`, 145 and 75 the row's value check.

Rejected `hubFiles` rows (`test_ticket_deps.py:191`):
- lint:292 key-line form not checked, line 196: `hubFiles: src/a.py`; `hubFiles:[src/a.py]# c`; `[src/a.py`; `[x.py, , src/a.py]`; `[src/a.py,]`; `[""]`; `["a b"]`; `[a b]`; `[[src/a.py]]`; `{path: a}`; `[{a}]`; `[src/a.py]]`; `[src/a.py] x.py`. Line 197: the multi-line `[src/a.py,` / `x.py]`.
- lint:300 lines under a value skipped, line 196: `[]` then `- src/a.py`; `""` then indented `src/a.py`; `[x.py]` then flush-left `src/a.py`.
- lint:305 unreadable `- ` line skipped, line 196: `- {path: a}`; `-`; `- path:`; `- why: x`; `- [src/a.py]`; `- "src/a.py`.
- lint:305 column-0 entry accepted, line 196: `- src/a.py` at column 0.
- lint:309 text before the first entry skipped, line 196: indented `src/a.py`.
- lint:313 dedented line skipped, line 196: flush-left `src/a.py` after an entry; `src/a.py` at the dash column; `why:` at the dash column.
- lint:322 stray line skipped, line 196: indented `src/a.py` after an entry.
- lint:317 bad `symbols:` skipped: `symbols: tick` (line 196); multi-line `symbols: [tick,` (line 197).
- lint:289 second key line allowed, line 196: the repeated key.

Accepted rows (`test_ticket_deps.py:143`):
- lint:292 `''` rejected, line 73: `''`. lint:292 `""` rejected, line 73: `""`; `""` with comments below.
- lint:267 a list needs an item, line 73: `[ ]`. lint:298 column-0 comment not skipped, line 73: `[]` with comments below; `[src/a.py]` with comments below.
- lint:292 bare key rejected, line 73: `hubFiles:` alone. lint:287 absent key rejected, line 73: `other: x`.
- lint:266 no glob class, line 73: `[src/[ab].py, src/a.py]`. lint:264 no comma in quotes, line 73: `['src/a.py', "x,y"]`.
- lint:307 quotes kept, line 145: `- "src/a.py"`. lint:268 `path:` needs a space, line 145: `- path:src/a.py`.
- lint:311 continuation rejected, line 73: `why: |` block. lint:303 continuation wins over `- `, line 145: deeper `- src/a.py` after `why: long`.
- lint:313 `symbols:` only at the key indent, line 73: the deeper `symbols:` row. lint:280 any `#` starts a comment, line 145: `- src/a.py#1`.

Block comment rows (`test_ticket_deps.py:118`):
- lint:291 key comment kept in the value, line 73: `# [] when none` on the key line.
- lint:298 column-0 comment not skipped, line 73: column-0 comment above the entries.

Rejected `criticalPaths` rows (`test_ticket_lint_spec.py:74`):
- lint:695 no upfront check, line 75: all nine (scalar, mapping, multi-line list, each at `standard`, `high`, `urgent`).

## Build and lint

- `commands.codegen` and `commands.build`: unset.
- `commands.lint` at the tip: passed; `shellcheck not found; skipped`.
- No acceptance spec was left unrun. The full acceptance suite was not run.

## Invariant check

Merging stays gated: upheld. No step opens, un-drafts or merges a PR.

## Unverified assumptions added

None.

## Defects fixed in touched code

None beyond the ticket's.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: c878257c4689c0da9791507668193f1b3612b4d1
