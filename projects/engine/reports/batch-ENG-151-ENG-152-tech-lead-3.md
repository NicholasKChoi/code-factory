# Tech-lead gate: batch ENG-151-ENG-152

Decision: **OPENED** (no blockers, no untested hotspots)

## Opened PRs (bottom to top)

1. https://github.com/NicholasKChoi/code-factory/pull/211 - base `main` - new - head 30fef3ef21bb7e6a67750e956ce19b9515f4a9cc (ENG-151, draft)

   ## Merge risk
   **medium** - adds a public CLI and an always-on permission rule in `allow.sh` (backward-compatible, for a read-only script); a revert undoes it, and no caller exists yet.

   ## Review focus
   No hotspots: nothing calls the parser yet, so a defect cannot misroute a task until the driver lands. Each cross-field rule has a failing fixture in `tests/acceptance/test_verdict.py` (`test_broken_rules_name_the_rule`), and the allow rule is pinned by `test_plain_allow_adds_the_verdict_rule`.

2. https://github.com/NicholasKChoi/code-factory/pull/212 - base `eng-151-verdict-py` - new - head ceac6525e19ba1cfeba447c20d5078fe6b03e7a8 (ENG-152, draft)

   ## Merge risk
   **high** - new concurrency: parallel agent sessions in a thread pool and a lock-renewal thread. A revert removes the script, but a pass someone runs by hand before then commits state changes that a revert does not undo.

   ## Review focus
   - [`scripts/run-pass.py:702-784`](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R702-R784) - if a graph or ticket write ran on a worker thread, or a rerun reused the first report path, two sessions that return together would lose a row transition, or a rerun would route on the stale report. Check that worker threads only run `session()` and that `start()` takes a fresh `next.sh report` path for a rerun. Pinned by [`tests/acceptance/test_run_pass.py`: `test_barrier_no_lost_write`, `test_rerun_missing_and_unparsed`](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R811-R851).
   - [`scripts/run-pass.py:1041-1090`](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R1041-R1090) - an off-by-one in the cap or threshold check would let a task loop past `reworkCap`. A wrong `passed tips:` list would make the next review run in delta from a tip that never passed, so it skips code. Check the `count + 1 > reworkCap` and `nontext + 1 >= respecThreshold` boundaries, and that the bouncing gate's own tip is dropped. Pinned by [`tests/acceptance/test_run_pass.py`: `test_cap_and_threshold`, `test_bouncing_gate_drops_its_own_tip`, `test_multi_bounce`](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R670-R741).
   - [`scripts/run-pass.py:575-638`](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-aff3d7233bfe32e409a6b326423d24136ebc2bc5baf6de6c7315f0b6e98821c6R575-R638) - if the prescan missed a condition, the driver would run a pass that skips routing an owner's board answer or a moved base. Check that each condition raises before any write and that a failed read hands off. Pinned by [`tests/acceptance/test_run_pass.py`: `PrescanTest` (`assert_refused` checks exit 10, no session, and an unchanged state dir)](https://github.com/NicholasKChoi/code-factory/pull/212/files#diff-13d8bec31d13007a927fb086337f8ef5ec886c4f55bd46e93c2b3476e6be3a06R291-R386).

`pr.sh create` set both titles from the tickets. Both PRs are open drafts at the pushed heads (checked with `gh pr list`).

## What I reviewed

- Scratch `tech-lead-ENG-151-ENG-152`. Bottom base `6cc78f0` (merge-base with `origin/main`; `main` is now at `169e3fd`, and `git merge-tree` against it is clean). Commit range `6cc78f0..ceac652`, 9 commits.
- ENG-151 (`6cc78f0...eng-151-verdict-py`): `scripts/verdict.py` +439, `scripts/allow.sh` +2/-1, `commands/upgrade.md` +4/-4, `commands/init.md` +1/-1, `CHANGELOG.md` +1, tests +310. Reviewable LoC: +447/-6.
- ENG-152 (`eng-151-verdict-py...eng-152-run-pass-fast-path`): `scripts/run-pass.py` +1356, `CHANGELOG.md` +1, tests +1044. Reviewable LoC: +1357/-0.
- Stack check: each member's diff holds only its own task, and `eng-151-verdict-py` is an ancestor of `eng-152-run-pass-fast-path`.
- Invariants checked:
  - Merging stays gated: the only `gh` call is a read-only `pr view`, and the only push is `push.sh <factory> HEAD` for the state branch.
  - No owner answer is lost: the prescan refuses when a board item is answered.
  - Rules agree across agents: init, upgrade, and `allow.sh` list `verdict.py` consistently.
  - State upgrades: no REPO.md field or state format changes.
  - Plugin paths: none were added to commands or agents.
- Irreversibility: none. Both are new files, and nothing calls them yet.

## Non-blocking notes

- ENG-151 `commands/upgrade.md:65` says a missing `verdict.py` rule denies "every gate agent's verdict check". No agent runs that check until ENG-150 lands, so the sentence describes future behavior. It is harmless.
- The `verdict.py` allow rule lets the script read any path without a prompt. A grammar error echoes one line of that file (`stray line: ...`) on stderr. This is read-only and narrower than the Read tool, so it is not a concern.
- ENG-152 `scripts/run-pass.py:1162` `take_lock`: run by hand from inside a Claude session, the lock owner falls back to `CLAUDE_CODE_SESSION_ID`. The acquire then succeeds as a re-acquire, and `release_lock` drops the session's own manager lock at exit. This applies only to a hand run from within a managing session; nothing calls the driver yet.
- ENG-152: until ENG-150 adds the verdict block to the agents, every report the driver reads is unparsed, so each launch reruns once and then hands off, at double session cost. This matters only if someone runs the driver before ENG-150 and ENG-154.
- `release_lock` joins the renew thread before release, and no test pins that race deterministically. `lock.sh renew` only extends locks the owner still holds, so a late renew cannot re-create a released lock.
- The commit subjects of `980135c` and `de9dd78` contain ticket ids. The squash title comes from `pr.sh`, which strips them, and the merge message should too (the review already noted this).
- Carried from review, for ENG-154: the usage-limit text can match on a successful session, and sessions are left running on SIGTERM.
- The PR bodies end at the `cf-stack` footer, which is defined to run to the end of the body. No attribution line was added after it.

## Scratch

Removed after this report (see the return summary for the result).
