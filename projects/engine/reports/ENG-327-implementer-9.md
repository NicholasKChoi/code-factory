# ENG-327 implementer report (Rework 1)

- Ticket: ENG-327
- Branch: `eng-327-inline-hubfiles-list` (two commits on 0199545)
- Tip: `02f5d4116404a484c346383338cf8d336e22674b`
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-327-inline-hubfiles-list`
- Checkout sync: `checkout.py task` reused the checkout; the tip was `c878257c4689c0da9791507668193f1b3612b4d1` before and after, so the own-commit check does not apply.
- `origin/main` has moved to 7dc2b0f since the branch was cut. This is not a rebase rework, so it was not merged.

## Rework items done

Both boxes are ticked in the ticket.

1. `read_critical_paths` rejects a `path:` line inside an entry, just before the other-key branch; the row is in the rejected-forms table.
2. The docstring is replaced with the given text, word for word, indented to fit the function.

## Files

- `scripts/ticket-lint.py`: the `path:` rejection and the docstring.
- `tests/acceptance/test_ticket_deps.py`: one row in `test_a_rejected_hub_list_exits_1_and_leaves_the_ticket`.

## Tests

Each run through `run-command.py`, as `python3 -m unittest discover -s tests/acceptance -p <file>`.

| File | Result |
|---|---|
| `test_ticket_deps.py` (edited) | 18 passed |
| `test_ticket_lint_spec.py` | 29 passed |
| `test_ticket_lint_args.py` | 11 passed |
| `test_ticket_lint_invariants.py` | 9 passed |
| `test_ticket_lint_siblings.py` | 12 passed |
| `test_hub_files_migration.py` | 6 passed |
| `commands.unit` (`bot/tests`) | 163 run, OK, 67 skipped (`discord.py` not installed, REPO.md Tooling gaps) |

Invariant encoded: a path in an entry is read or rejected, never dropped; on rejection stdout is empty and the ticket bytes are unchanged.

This repo's state `REPO.md` still reads (four `criticalPaths` entries, two `hubFiles`), and `templates/REPO.md` reads as two empty lists.

Pre-existing tests edited: none. The edited table was added by this ticket.

## Bug: regression at base

Base `0199545fbfaafb5e42c7723943d23086d7ca5817`, scratch `regress-ENG-327`, with `test_ticket_deps.py` copied in:
`python3 -m unittest discover -s tests/acceptance -p test_ticket_deps.py -k test_a_rejected_hub_list`.
The new row's subtest fails at line 197, `(0, '') != (1, '')`: the base accepts the list. Its stdout is empty there because earlier rows of the table, also accepted at the base, had already added the dependency to the shared ticket file.
The other criteria's base failures are in ENG-327-implementer-7.md and their tests are unchanged.

## Doc claims

`read_critical_paths` docstring, text given by the review:
- "Skips blank and comment lines, and an entry's other keys (`why:`) with their continuation lines." The blank/comment `continue`, the `other_key` branch, and the `[\w-]+:` branch of `read_critical_paths`.
- "Raises ValueError, naming the file, field, and text, for a second key line of the field or any other value or line in it." `reject` and its callers in `read_critical_paths`.

## Pinned outputs

None.

## Mutation checks

`at 02f5d4116404a484c346383338cf8d336e22674b 7b3b89f0894e9e3e`

Run in the `mutate-ENG-327` scratch of the branch, one break at a time, each reset with `git checkout` and checked with `git diff --exit-code`. No provisioning command was needed (stdlib only; `commands.codegen` unset). `tree-record.py` on the task checkout before and after: empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times; they match.

The new row moved every later line of `test_ticket_deps.py` down by one, so the breaks for those items were run again and are below. Items above line 187 there, and all of `test_ticket_lint_spec.py`, are unchanged; their rows are in ENG-327-implementer-7.md and were not re-run.

Lint is `scripts/ticket-lint.py`, deps is `scripts/ticket-deps.py`.

| Item | Claim | Break (and rejected alternative) | Failing line |
|---|---|---|---|
| tests/acceptance/test_ticket_deps.py:153 | | lint:322 `path:` branch removed, so the line is an ignored key (the reviewed behavior) | tests/acceptance/test_ticket_deps.py:197 |
| claim tests/acceptance/test_ticket_deps.py:153 | a rejected list exits 1 | lint:322 `path:` branch removed | tests/acceptance/test_ticket_deps.py:197 |
| claim tests/acceptance/test_ticket_deps.py:153 | leaves the ticket | deps:96 the ticket is written on the error path | tests/acceptance/test_ticket_deps.py:200 |
| tests/acceptance/test_ticket_deps.py:192 | | lint:322 `path:` branch removed | tests/acceptance/test_ticket_deps.py:197 |
| tests/acceptance/test_ticket_deps.py:197 | | lint:294 key-line form not checked | tests/acceptance/test_ticket_deps.py:197 |
| tests/acceptance/test_ticket_deps.py:198 | | lint:278 message omits the text found | tests/acceptance/test_ticket_deps.py:198 |
| tests/acceptance/test_ticket_deps.py:200 | | deps:96 the ticket is written on the error path | tests/acceptance/test_ticket_deps.py:200 |
| tests/acceptance/test_ticket_deps.py:202 | | lint:700 generic lint message | tests/acceptance/test_ticket_deps.py:212 |
| claim tests/acceptance/test_ticket_deps.py:202 | each script rejects only the field it reads | lint:698 the lint also reads `hubFiles` | tests/acceptance/test_ticket_deps.py:212 |
| tests/acceptance/test_ticket_deps.py:210 | | lint:278 message omits field and text | tests/acceptance/test_ticket_deps.py:210 |
| tests/acceptance/test_ticket_deps.py:211 | | lint:278 message names both fields | tests/acceptance/test_ticket_deps.py:211 |
| tests/acceptance/test_ticket_deps.py:212 | | lint:700 generic lint message | tests/acceptance/test_ticket_deps.py:212 |
| tests/acceptance/test_ticket_deps.py:213 | | lint:700 lint message also names `hubFiles` | tests/acceptance/test_ticket_deps.py:213 |

The new table row (`test_ticket_deps.py:187`, `path: src/a.py` under an entry): with lint:322 removed it is the only subtest that fails, at line 197, `(0, 'ENG-9 depends on ENG-1: src/a.py (from ENG-1 ticket)\n') != (1, '')`. It also fails at 198 with the text omitted from the message, and at 200 with the ticket written on the error path.

## Build and lint

- `commands.codegen` and `commands.build`: unset.
- `commands.lint` at the tip: passed; `shellcheck not found; skipped`.
- The full acceptance suite was not run. No edited spec was left unrun.

## Invariant check

Merging stays gated: upheld. No step opens, un-drafts or merges a PR.

## Unverified assumptions added

None.

## Defects fixed in touched code

Only the one the review named.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 02f5d4116404a484c346383338cf8d336e22674b
