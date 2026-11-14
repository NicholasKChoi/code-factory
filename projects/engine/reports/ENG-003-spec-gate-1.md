# ENG-003 spec-gate report 1

Verdict: NEEDS_SPEC

Read at `origin/main` (d0b15a2). ENG-001 is not integrated and `tests/` does not exist yet, which the ticket states.

## Gaps

1. Acceptance criteria (clone contents) and Scope: the criterion "no local branch other than its own" contradicts the bare-name `<base>` criterion. A bare-name base is fetched into `refs/heads/<name>` in the new clone, so a stacked checkout has two local branches. The design says "its own branch and the task branches fetched into it". An implementer would either drop the base fetch or fail the test. Fix: "no local branch other than its own and the task branches fetched into it (the bare-name `<base>`); for a create with no bare-name base, only its own". Apply the same wording to the Clone method paragraph in Scope.

2. Acceptance criteria (create race): `mv -T` onto an existing empty directory succeeds, because rename(2) replaces an empty directory. The Unverified assumptions only claim it fails for a non-empty one. The criterion "when the target path appears between the tmp build and the final move ... existing path untouched, exit 1" is therefore unmet for an empty directory. The implementer would guess a guard. Fix: the criterion covers both an empty and a non-empty directory (and a file) appearing at the target. State the required outcome: tmp dir discarded, existing path untouched, exit 1. Leave the mechanism to the implementer (a no-replace rename, or a check immediately before the move) and amend the assumption.

3. Acceptance criteria (dirty tree): "Untracked-only dirt counts as dirty only if the implementation's move would overwrite it; the test pins whichever the implementation chooses and the report names it." This leaves the behavior to the implementer, and acceptance-test cannot write a test against an undefined rule. It also interacts with the reuse criterion, where an untracked marker file must survive a repeat call, and with "HEAD on another branch: checkout on a clean tree, else exit 4". Fix: state the rule. For example, a tree is dirty when `git status --porcelain --untracked-files=no` is non-empty. Separately, a move (fast-forward, reset, or checkout) that would overwrite an untracked file exits 4 with nothing touched. Other untracked files neither block a move nor print `warn:` on reuse. The test then asserts both.

4. Acceptance criteria ("makes no `gh` call"): the fixture's `stub_gh(stdout, code)` only sets an exit code. A script that calls `gh` and ignores the failure passes the criterion. Fix: the test installs a stub `gh` that records each invocation to a file and asserts the file is empty or absent after each case, instead of relying on a failing exit.

## Notes (non-blocking)

- Unverified assumptions: "tests run on a filesystem where hardlinks and `/proc` are available" mentions `/proc`, which only `convert` uses, not this ticket. Drop it. Add two assumptions: `git fetch --prune origin` exits non-zero when the origin path is gone (the offline test fakes it), and `git fetch` into a branch that is the current HEAD is refused (the basis for the `fetch` exit 2 and for a `task` bare-name base equal to the checkout's own branch). Say what `task` does in that second case.
- `remove` accepts any valid task branch name, so `remove debug` would `rm -rf` the directory holding every `debug/<id>` checkout. Consider rejecting a path that is not itself a checkout (`.git` absent and the dir has checkout children), or document the behavior.
- Risk `high`, Invariants, On merge `none`, Depends on, diagrams, docs (allow.sh header only; `commands/init.md` and `docs/guide.md` do not enumerate rules), and open questions (none) check out. The claim that `bot/tests` has no dependent test is correct (grep found none). Contracts match design/M1.md. No overlap with ENG-004 and ENG-005, which extend this script. Size is about 250 lines, under the cap.
