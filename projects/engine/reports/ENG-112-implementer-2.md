# ENG-112 implementer report (2)

- Ticket ENG-112, branch eng-112-serve-state-dir, tip facd3619df0d38d56395d9ea587e354cd54c6fde (base 5b824ac), checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-112-serve-state-dir
- Status: needs_review

## Files
- scripts/serve.sh: state defaults to `${XDG_STATE_HOME:-$HOME/.local/state}/code-factory/serve`; mkdir failure prints `serve.sh: cannot create state dir <dir>` and exits 1; header sentence fixed.
- tests/acceptance/test_serve.py: new, 5 tests (cross-TMPDIR status/stop, default under XDG, unset/empty XDG -> HOME rows, CODE_FACTORY_SERVE_DIR override, uncreatable dir).
- CHANGELOG.md: one Unreleased entry.

## Tests
- `python3 -m unittest discover -s tests/acceptance -p test_serve.py`: 5 pass. Full acceptance suite: 523 pass. bot unit suite started in the same chain; not separately confirmed (not relevant to the change).
- Invariants encoded: pid/log files live in the per-user dir independent of TMPDIR; other-TMPDIR session sees and stops the server, port free after; override wins; failure to create dir starts nothing and writes nothing under TMPDIR.
- Every server is stopped in addCleanup.

## Bug regression at base
Mutation M1 below restores the base `state=` line (the base differs from the fix only in the state line and message). Run with the same file: cross-TMPDIR test FAILED (status saw `stopped`), plus the other 4. No separate scratch checkout was created; the base equivalence is by that line.

## Mutation checks (scripts/serve.sh, each undone by restoring a saved copy)
- M1 state line back to `${TMPDIR:-/tmp}/code-factory-serve`: all 5 tests/rows fail (cross-TMPDIR, default dir, uncreatable, both HOME rows).
- M2/M5 default drops XDG (uses HOME only): default_dir and uncreatable tests fail.
- M3 override ignored: serve_dir_override fails.
- M4 mkdir message removed: uncreatable test fails on the message assertion.
- M6 `XDG_STATE_HOME-` (no colon): the xdg='' row fails; the xdg=None row is exercised by M1 and by the HOME fallback.
- Not separately broken: the "port free after stop" assertion and the "TMPDIR empty" assertions were not individually mutated.

## Lint
bash -n, shellcheck -S warning, py_compile pass. No codegen/build configured. `git grep TMPDIR scripts/`: only serve.sh and `push.sh:26` (a mktemp -d scratch dir, not cross-process state).

## Doc claims
- serve.sh header: "the per-user dir, so sessions with different TMPDIRs see the same servers" (serve.sh `state=` line; test_other_tmpdir_sees_and_stops_server).
- CHANGELOG entry: states the new dir, override, exit 1 on mkdir failure (serve.sh mkdir line), and that old-dir servers are not found (ticket Out of scope).

## Unverified assumptions
None added; ticket's own list stands (the two-TMPDIR fake is used).

## Out-of-scope findings
- A leaked `python3 -m http.server 56017` (PID 9255, cwd a deleted /tmp/cf-acceptance-* dir, started 11:42:32) is still running. It is most likely from a mutated run (M1 restored the base stop path, which cannot find the new pid dir). I tried to kill it; the permission classifier denied the kill, since I had not recorded the PID myself. The owner should run `kill 9255` after confirming it is that process.

Invariants: merging gate untouched; no PR step added.
