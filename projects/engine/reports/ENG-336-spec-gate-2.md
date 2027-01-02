# ENG-336 spec-gate report 2

I read the ticket against `origin/main` for `bot/sync.py`, `bot/discord_transport.py`, `bot/board.py` and `bot/fake.py`. ENG-331 and ENG-332 are not integrated, so I read their tickets and design/M8.md C5, C6 and C9 for the contracts.

Lint: `ticket-lint.py --graph --spec` printed nothing, so it has no errors or warnings.

## Checks

- **Grounded scope.** The base has `Sync.post`, `handle`, `settle`, `start`, `watch` and `clock`. It has `buttons` capped at 25 options, `render` with a header that is never cut, and the `rpartition(":")` in `on_interaction`. It has `fake.py` `tap` upper-casing its text, and the `tap Q1 b` driver test at `test_sync.py:481`. The new items (`auto_accept`, `unanswered`, `autoaccept`) are marked new.
- **Contracts.** `record_answer(path, qid, text, source, thread=None, now=None) -> set|unchanged|gone` matches the ENG-331 ticket. The `auto` format matches design C6, and the `autoAccept` keys match ENG-335. The behavior rules match design C9.
- **Testable criteria.** Each criterion names an observable outcome. The mutation and race points (overwrite guard, start order, lock race, Override) each have a criterion. None of them pins a count, and none is a search criterion over code.
- **Existing tests.** The ticket states a rule for them: no existing test sets `autoAccept`, and a board with no REPO.md opts in nothing. I found no test that depends on the change.
- **Hotspots (high risk).** Each one has a failing-test criterion:
  - the overwrite guard against an owner answer landing between the read and the write;
  - the `start` order, with missed owner replies handled first;
  - a tap and the deadline in the same tick;
  - Override;
  - the `settle` change for source `auto`.
- **Docs.** `docs/guide.md`, the `bot/sync.py` docstring and the `fake.py` docstring are in Scope. I found no other stale doc in `docs/`, `references/`, `commands/` or `agents/`.
- **Risk, On merge, open questions.** Risk `high` is right, because the change touches the owner-answer path in `bot/**`. `On merge: none` is valid. Open questions: none.
- **Rule exceptions.** The ticket adds none.

## Notes

- `Depends on` lists ENG-334, but Scope uses nothing from it. It is harmless, and it only orders the merge.
- The deadline is "minute precision" without saying whether it truncates or rounds. A test at a clock time on a whole minute avoids the question. The implementer should truncate and test with a whole-minute clock.
- The once-per-process warning is module state, so tests that check it depend on order. The implementer should reset it per test.

## Out-of-scope findings

- `bot/discord_transport.py` `buttons`: an item with 25 options plus the Override button would exceed Discord's 25 components per view. The ticket says this is out of scope, and no board item has that many options.

## Verdict
verdict: READY
