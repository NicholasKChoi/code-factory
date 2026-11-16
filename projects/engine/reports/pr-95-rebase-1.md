# PR 95 rebase

Rebased eng-047-checkout-is-ancestor-fail-closed onto origin/main (ddfd7ec), 3 own commits, force-pushed with lease.

- New head: 6ad2b477afdb706b8c10c113624a17d696824931 (was 4f419ec)
- PR base: main (unchanged). Footer: not applicable (single PR).
- Conflict: scripts/checkout.sh guard_replay only (third commit). Resolved by keeping main's `note` text for an unmoved origin and using is_ancestor for the status check: `is_ancestor "$ck" "$prev" "$local_sha" || die 4 "$stop ($prev)$note; not replayed"`. The inline rc handling from main was dropped, since is_ancestor already exits 1 on other git statuses.
- tests/acceptance/test_checkout.py and CHANGELOG.md applied cleanly.
- Checks: bash -n and shellcheck -S warning clean on checkout.sh; test_checkout.py 157 tests OK.
- Note: the final `die 4` in guard_replay (a local-only commit below prev) carries no `$note`, as on main.
