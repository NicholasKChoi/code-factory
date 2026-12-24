# batch ENG-320-ENG-320 tech-lead 3

## Decision

No blockers and no untested hotspots, so I pushed the branch and opened the draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/409
  - Base: `main`. Status: `new`.
  - Head pushed: `28daecab52743335fda0d9578e2b6831c93b46a9`.

### Merge risk (verbatim from the body)

**high** - widens which PRs get an automatic force push (lease-guarded) to un-drafted PRs, an external side effect a revert does not undo

### Review focus (verbatim from the body)

- [`scripts/rebase.py:403-428`](https://github.com/NicholasKChoi/code-factory/pull/409/files#diff-ad8c8eb57013e33f701434cb83b232d6a4eef61983bcaef8aadaabfdee89e199R403-R428) - if the guard passes a row it should refuse, the factory force-pushes a PR a human un-drafted and is reviewing - check that only status `awaiting_merge` with a bare PR number whose `declines.latest` class is `merge-failed` passes, and that any exception reading the logs is a refusal - pinned by [`tests/acceptance/test_rebase.py`: test_behind_caller_sends_each_refusal_to_needs_you_and_pushes_nothing](https://github.com/NicholasKChoi/code-factory/pull/409/files#diff-a561ee3410c7f90fd86636978f37873c754c074e37076bba815840c62cd4959cR768-R820)
- [`scripts/reconcile.py:410-415`](https://github.com/NicholasKChoi/code-factory/pull/409/files#diff-9e0c71f582c0deb88147b0ef5503f9318e3610d860d0f7284b37c3065b41ecd3R410-R415) - a decline read that counts another PR's line or ignores a `resolved:` line selects a human's PR for a rebase, which `rebase.py` then refuses to the owner on every pass - check that the set holds only open DIRTY or BEHIND tracked PRs whose own latest decline is `merge-failed`, computed before any graph write - pinned by [`tests/acceptance/test_reconcile.py`: test_an_awaiting_merge_row_is_selected_only_while_its_latest_decline_is_merge_failed](https://github.com/NicholasKChoi/code-factory/pull/409/files#diff-984ffa589d5c0d610a58f70ffca194365235d757738c151a28f2bc23f9b18a35R425-R443)

## What I reviewed

- Commit range: `37c86046...28daecab` (two commits, on `origin/main` 37c86046).
- Files: all 8 in the diff.
  - Code and prose: `scripts/rebase.py`, `scripts/reconcile.py`, `agents/rebase.md`, `references/manage/merge.md`.
  - Tests: `tests/acceptance/test_rebase.py`, `test_reconcile.py`, `test_rebase_model.py`, `models/rebase.json`.
- Context I read: `scripts/merge.py`, which has every `merge-failed` emit site; `scripts/declines.py` `latest`.
- LoC: +47/-19 in scripts and prose, +172/-11 in tests.
- Stack check: one member, based on `main`, and the diff holds only its own task. Before the push, `gh pr view` found no existing PR.
- The ticket names GitHub issue #398, and no other ticket does, so the body carries `Fixes #398`.

## Implementer's flagged decision: no human needed

The question was whether it is a problem that `merge-failed` is also logged before `gh pr ready`. In `scripts/merge.py` `Run.main`, those cases are prepare failure, PR base read failure, no baseBranch, and base mismatch. It does not need a human:

- Every `merge-failed` emit runs after Auto-merge qualified the PR to merge. The factory had already chosen to merge it, and a lease-guarded rebase onto the base is a weaker action than that merge.
- A failed `gh pr ready` leaves the PR in draft, so reconcile never moves it to `awaiting_merge`.
- A base mismatch is refused by `rebase.py` `check_prs`.
- A human commit pushed in the meantime moves `origin/<branch>`, which the `--expect` tip and lease refuse.
- The ticket's Scope rule ("exactly when `declines.latest` is `merge-failed`") is implemented exactly. No Open question is answered: PROJECT.md has none, and the ticket says none.

No invariant is violated. Merging stays gated: no ready, merge, or create call is added. Rules agree across agents: both script headers, `agents/rebase.md`, and `merge.md` state the same rule.

## Non-blocking notes

- One edge case: a human re-drafts a PR after a `merge-failed` decline to stop it merging, and no later decline replaces that one. The row stays `awaiting_merge` and can still be rebased (lease-guarded; nothing is merged). The ticket's Out of scope leaves Auto-merge's retry of the PR unchanged, so I did not raise it.
- Cosmetic leftovers, which I did not fix because I make no commits:
  - Stray dropped spaces at `tests/acceptance/test_rebase.py:802` (`"no row":(`) and `tests/acceptance/models/rebase.json:138`.
  - Long unwrapped lines at `agents/rebase.md:35` and `tests/acceptance/test_rebase_model.py:16`.
- `agents/rebase.md:32-34` asks the agent to judge the latest decline but does not say how to read it. In practice reconcile only selects rows that already have the right state (review note).
- `reconcile.py:412-415`: the `except OSError` can only fire in a race, because `read_logs` exits 2 earlier in `run`. It is harmless.

## Verdict
verdict: OPENED
pr: ENG-320 409 28daecab52743335fda0d9578e2b6831c93b46a9 new
