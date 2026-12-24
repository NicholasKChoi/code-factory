# ENG-322 spec-gate (round 2)

ticket-lint: exit 0, no errors or warnings. Read at origin/main; ENG-281/283/284/309 are not integrated, and none of them touches `scripts/next.py` or the test files below.

Checked and fine: Scope names `decide`, `notes`, `answered`, `movers`, `RULES` and they exist as described. `drive-loop.sh` reruns a `forced: yes` pick that changed nothing at most once and then stops (two skips), so the new forcing is bounded. Risk `standard` matches: no criticalPaths or strong-model trigger is evident. Open questions: none. Item 14 (throwaway work): the one overlap is ENG-309, which rewrites the drive loop comment this ticket edits, and the ticket already sequences after it.

## Notes

- The lean pass row's `why:` already names `answered Q<n>` through `movers`. Adding the ids through `notes()` as well would print them twice on that pick (`pass for answered Q1 (answered Q1)`). The criteria only require the ids to appear, so this is harmless, but the implementer may want `notes()` to skip ids the `why:` already names.
- The drive-loop model in `tests/acceptance/models/drive-loop.json` (state `idle`: "answered board, no lock held, no log; the claude stub's one pass changes nothing") and the `ANSWERED` boards in `test_drive_loop.py` / `test_drive_loop_model.py` will now end `stopped: two passes in a row changed nothing` instead of draining. The ticket's existing-tests rule covers them, but the model JSON is a third file beyond the two it names.

## Spec gaps

- Scope, Docs made untrue - the `scripts/next.py` docstring is listed only for the `forced: yes|no` definition and the `why:` description, but two other statements become false: line 23 says `merge` is `forced: no` (a merge pick with an answered item is now `forced: yes`), and the lean paragraph (about lines 60-64) says the lean pass-for pick prints `pick: run`, `forced: no` with the `why:` listing `answered Q<n>` (now `forced: yes` when an answered item holds). An implementer fixing only the two named spots leaves them stale - add both statements (the `merge` `forced: no` sentence, and the lean `pass for` `forced: no` sentence) to the docstring item in Scope. [mechanical]
- Acceptance criteria / Existing tests - the search for tests pinning `forced: no` or the old `why:` with an answered item in setup finds sites the ticket does not name: `tests/acceptance/test_next_chat.py` row "answered handoff" (asserts `("milestone M5", "no")`, so it now gets `yes`); `tests/acceptance/test_next_property.py` `oracle()` (its `forced` is `tagged or respecced` and ignores answered items, so the property test against `next.py` fails as soon as a drawn model has an answered item; `moves` already counts one); `tests/acceptance/test_next.py` rows "answered board item" (about line 338) and "lean with an answered item" (about line 765) in the lean-drain tables, which should also assert the ids on `why:` and `forced: yes`; and the drive-loop answered-board cases named above including `tests/acceptance/models/drive-loop.json` `idle`. Add the `test_next_chat.py` row, the `test_next_property.py` oracle, and the `drive-loop.json` model to Scope's list, with the rule that the oracle's forced term includes "an answered board item exists". [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
