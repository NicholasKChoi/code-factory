# ENG-135 review 7

- Branch `eng-135-loop-start-discovery-drained`, tip `bd353df`, base `origin/main` `ecfbf53` (full review, not delta).
- Verdict: **REQUEST CHANGES** (one text-only finding)

## Blocking findings

1. `docs/guide.md:448-450` - contract (text) - The new Lean sentence lists what has to be absent for a lean drive to drain: "no low-risk work, no answered board item, no open PR, and no untagged backlog item while the board has a free slot". It reads as the full list, but the code has more conditions. A tagged `(standalone bug)`, `(standalone chore)`, or `(docs)` item makes `next.sh lean` print `pick: run` (`scripts/next.sh:221-223`, which runs before the `drained` line at :254). Outside a drive loop, a due scanner makes it print `discover` (:217). So with only a tagged item left, the guide says the drive drains but the code runs a pass.
   Direction: replace the sentence from "A lean drive ends as drained" through "(manage.md, Lean)." with exactly:
   "A lean drive ends as drained, starting no session, when nothing a lean pass can do remains: no low-risk work, no `(standalone bug)`, `(standalone chore)`, or `(docs)` item in BACKLOG.md, no due discovery scanner (outside a drive loop), no answered board item, no open PR, and no untagged backlog item while the board has a free slot (manage.md, Lean)."
   The replacement keeps these facts: the drive ends as drained; it starts no session; no low-risk work; no answered board item; no open PR; no untagged backlog item while the board has a free slot; the pointer to manage.md, Lean. It adds the tagged-item and due-scanner conditions.

## Spec gaps

None.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Env `1` gives `run` in plain and lean; unset, `0`, and other values give `discover` | pass | `test_drive_pass_env_skips_only_under_1`: 6 rows (unset, `0`, `true`, `1`). Code: `next.sh:71` `!= 1`. Mutation N1 (`-z`) is the rejected alternative. |
| 2 | Env `1` skips the `due` call | pass | `test_drive_pass_env_runs_no_due_check`: the gh stub records `issue list`; the unset row is the control (1 call). N2b caught. |
| 3 | Lean `drained` conditions, free `0` and missing QUESTIONS.md are not a slot | pass | 8-row table. `movers()` and `slots` at `next.sh:195-208`. N3 to N13 caught. |
| 4 | One untagged rule for `drained` and `wait` | pass | 4-row table covers both forms. `next.sh:189-194`. The old regex is gone (:257-262 use `movers()`). N14 to N16 caught. |
| 5 | Discover prompt first, `drive once [lean]` after, `discovery: ok ...` line before `pass 1:`; not due logs a line and makes no call | pass | `test_due_scanners_run_in_one_discover_session_before_pass_1` (plain and lean), `test_not_due_runs_no_discover_session` |
| 6 | (respec 1) Env and lock owner of the discover call; manager lock free on the ok, noplugin, and busy paths | pass | Window test (env, owner, `assert_lock_free`), noplugin test, `hold` row. D7, D8, D37, D38 caught. |
| 7 | (respec 1) Flock held exactly across the discover session; free afterwards | pass | `dlock_free` is `(False, True)` and the after-loop check is present (masked, see notes). D9 and D10 caught. |
| 8 | Discover session counts toward no pass budget or outcome, and its cost is in the totals | pass | `test_discover_session_is_not_a_pass` (3 rows); totals `0.75` in the first test. D17 to D19 caught. |
| 9 | (respec 1) No `cap:` line for discovery; peak and extras `issue:` lines; pass 1's `changed=` follows the fingerprint | pass | `test_discover_session_cap_and_extras`. D20 to D24 caught. |
| 10 | (respec 1) `check discovery` exits 2; `PromptCallTest` holds; Files lists no discovery checkpoint | pass | `discovery` moved to `REJECTED`; `pass-context.sh` case edited; manage.md Files bullet removed. P1 and P2 caught. |
| 11 | Busy lock skips; directory gives the unusable line and is kept; key is from the factory dir | pass | Table rows `hold` and `dir`. D12 to D15 caught. |
| 12 | Session holds no fd on the lock file | pass | Stub `dlock_fds` via `/proc/self/fd`; `8>&-` on the `run_claude` call (`drive-loop.sh:382`). D11 caught. |
| 13 | `due` exit other than 0 or 1 gives the issue line, no discover call, and the passes run | pass | `no-repo-md` row. D16 caught. |
| 14 | (respec 1) noplugin stop (line, exit 1, rerun marker, log ending, stdout, no re-exec); error session gets `error=`, no wait, then pass 1 | pass | `test_noplugin_discover_session_stops_the_loop`, `test_error_discover_session_goes_on_to_pass_1_without_a_wait`. D25 to D29 and D31 caught. |
| 15 | Live yield at start: line, exit 0, no claude call | pass | `test_live_yield_request_at_start_runs_nothing`. D32 caught. |
| 16 | Bot-style start runs discovery once; second start makes no discover call; pre-pass env | pass | `test_bot_start_runs_discovery_once` (D33 caught), `test_second_start_...` (D34 and D36 caught) |
| 17 | `--lean` drained: `not run` line, exit 0, no session; an answered item runs pass 1 | pass | The renamed `LeanLoopTest` case checks that no counter file exists. The answered case fails at the base lean logic (N12, D35). |
| 18 | (respec 1) Other existing tests keep their assertions; edited tests listed | pass | The diff shows only helper-signature changes, the `LeanLoopTest` rename (allowed by Scope 7), and `UNITS`/`REJECTED` (allowed by Scope 7). The implementer's report lists each one. |
| 19 | (respec 1) Prose in manage.md, discovery.md, and the guide; every statement agrees | **fail** | Blocking finding 1 (guide Lean sentence). The other statements agree; see Rules agree below. |
| 20 | CHANGELOG entry | pass | `CHANGELOG.md` Unreleased. I re-read it against the whole diff and every clause holds. |
| 21 | No INVARIANTS regressions | pass | Below |

## Invariants touched

- **Merging stays gated**: holds. No new `gh pr` call. The only `gh` the diff adds is the test stub. The loop's new calls are `discovery.sh due` and a `manage discover` session.
- **Rules agree across agents**: holds except for finding 1. I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for `drained`, `pick: wait`, `discovery.sh due`, `$D due`, `check discovery`, `scanner group`, `next pass retr`, and `loop start`.
  - These agree: manage.md lines 855-859, 894, 903, 909-912, the 1013 `discover` row, 1143-1150, and 1160, plus Files cap units; `pipelines/discovery.md:29-31, 56-58`; guide table rows 141-142, the flow edge, :268-269, and :422-426.
  - The hourly/`CRON` statements are left for ENG-136, as the ticket says.
- **Plugin paths stay portable**: holds. The prose adds no path.
- **No owner answer is lost** (adjacent): holds. `drained` now requires no answered item. A noplugin discover session touches `$rerun`.
- **State upgrades**: not touched. The lock file is in the per-user state dir; there is no REPO.md field or state format change.

## Linter

`commands.lint` through run.sh in the scratch: exit 0, with shellcheck present (`/usr/bin/shellcheck`). No findings.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## Correctness notes (checked, no defect)

- `{ exec 8>> "$dlock"; } 2>/dev/null` inside `if !` under `set -euo pipefail`: I reproduced in bash that a failed open on a directory returns and does not kill the shell. `flock -E 75` separates busy from other failures. `exec 8>&-` runs at the function end on every path after a successful open.
- `8>&-` on the `run_claude` call: the function runs in the current shell, so `rc` still propagates and the `"$claude"` child gets no fd 8. The renewer was forked before fd 8 opens.
- Key: `printf '%s' "$factory" | sha1sum | cut -c1-16`, where `factory` is the grandparent of the realpath'd project. This is the same derivation as `key` (:99).
- `[[ $passes == yes ]] && for ...`: when `passes=no`, errexit is not triggered (the failure is in a non-final `&&` element). When `passes=yes`, errexit inside the loop behaves as at the base.
- Yield at start sets `yielded=1`, which skips the restart. noplugin sets `status=1`, which skips the restart. The pass-cap line is gated on `passes`. The `$rerun` marker survives because pass 1's `rm -f` never runs.
- `run_claude` clears the discover session's marker before pass 1 (`:180`).
- `next.sh`: the lean `movers()` check comes after every other lean pick, so the deferral notes still append through `out()`.

## Bot reconciliation

There is no bot.

## Non-blocking notes

- Masked assertions, as the implementer reported. Each can go false under a real break (D11, D21, D27), but an earlier assertion in the same test fails first. Each is a criterion the ticket names, so I did not ask for deletion.
  - The after-loop discovery-lock-free check in `test_discover_session_env_lock_owner_and_flock_window`.
  - `changed_values` in the cap table.
  - `len(out) == 1` in the noplugin test.
- D30, which survived, is not a defect: the function re-opens fd 8, so the renewer never holds a locked description.
- Out of scope, confirmed by reading:
  - `run_claude` (ENG-133 code, `drive-loop.sh:183-187`) passes the loop flock fd 9 to every session, now including the discover session.
  - A process a session leaves behind keeps the project's loop flock after the loop exits, so the next start, or the queued-answer `exec`, fails with "loop already running".
  - Fix: `9>&-` on the `"$claude"` call. This belongs in a follow-up or ENG-133's lane.
- The LESSONS per-user-state rule is met. The lock is under `$state`. In the `hold` row, the test process (ambient TMPDIR) holds the lock and the loop runs with the fixture's TMPDIR, both at the XDG path.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Coverage

- **Files reviewed (whole diff)**:
  - `scripts/drive-loop.sh`, `scripts/next.sh`, `scripts/pass-context.sh`
  - `commands/manage.md`, `pipelines/discovery.md`, `docs/guide.md`, `CHANGELOG.md`
  - `tests/acceptance/test_drive_loop.py`, `test_next.py`, `test_pass_context.py`
  - `tests/acceptance/fixture.py` (env and PATH) for context
- **REPO.md Review checklist**:
  - Every diff: no REPO.md field or state format change, so no migration is needed; CHANGELOG present.
  - Engine prompts: every new step is traced to drive-loop.sh or next.sh, and it works headless.
  - Scripts: usage headers match the code; there are no destructive steps; the lock is under the per-user state dir and not TMPDIR.
  - Bot and Hook sections: not touched.
- **Acceptance tests**: not run, per role. I judged them by reading the tests and the implementer's mutation record (`reports/ENG-135-implementer-6.md`).
- **LSP**: not available.
