# ENG-051 spec gate 5

Verdict: NEEDS_SPEC

Read at origin/main after `git fetch origin`: scripts/lock.sh, scripts/state-version.sh, scripts/code-repo.sh, scripts/allow.sh, scripts/drive-loop.sh, commands/manage.md (Load state, Manager lock), commands/upgrade.md (header, step 1), TASK-GRAPH, and migrations/. Type Chore with Milestone none is not flagged, as instructed.

## Gaps

1. **Scope 8 / Scope 1 Fallback / criterion 3 - the plan's `stop` line carries no kind, and nothing after it is printed, so manage.md cannot decide "required left" vs "optional only".**
   - Scope 8 prints `stop <file>` with no `required|optional`, and prints nothing after it. The Fallback and criterion 3 branch on that: a `required` migration left ends the pass `blocked: state upgrade required`, and with only `optional` left the pass goes on. A stop at an optional migration can have a required migration behind it, and the stop migration itself can be either kind.
   - manage.md may not restate the header rule, so it cannot derive the kind itself, and an implementer would guess (always block, never block, or re-read headers in manage.md).
   - Proposed fix: say what manage.md uses to learn what is left. Either (a) the `stop` line is `stop <file> required|optional`, where kind is `required` when the stop migration or any later pending one is `required` (add a test row), or (b) after the run or stop, manage.md re-runs `state-version.sh` and takes the remaining kinds from it. Do the same for the runtime-stop path (exit 3 or other nonzero), which has no plan line at all. Option (b) covers both paths with one rule.

2. **Scope 8 - the plan's output when nothing is pending, and whether the `current <n> target <m>` line is printed, is not stated.**
   - "Prints the pending migrations ... Nothing pending prints nothing and exits 0" leaves the `current/target` line undecided. The commit message must name the version reached (criterion 1), and the test asserts on the output lines.
   - Proposed fix: state that the script prints only the migration lines and the `stop` line (no `current/target` line), and that the version reached comes from `state-version.sh` or `REPO.md` after the run. Alternatively state that it passes the first line through.

3. **Scope 8 - error exit codes are unspecified beyond "not 0 or 4".**
   - `state-version.sh` exits 1 for "behind", so the script must treat that as normal and exit 0. It exits 2 for a missing REPO.md, and the script should not collide with 4. State that the script exits 2 for usage and missing REPO.md, so the test and manage.md's "any other nonzero" rule line up. State also that a failing `lock.sh status` is an error exit, not a clear guard.
   - Proposed fix: one sentence naming the exit codes (0 plan, 2 usage or missing REPO.md, 4 guard).

## Checks that pass

- **Grounded scope**: `lock.sh status` with no argument prints one JSON line per live lock and skips lapsed leases. Each lock has `project` (realpath), `repo` (from `code-repo.sh` on the PROJECT_DIR at acquire), `mode`, and `phase`, as the ticket claims. A re-acquire only updates the mode, `release` under `CODE_FACTORY_DRIVE_PASS=1` prints `RELEASED (kept by the drive loop)`, and `state-version.sh` uses the five-line `required: yes` rule and is called relative to its own directory. Load state, Manager lock, "No active milestone: take no lock", and upgrade.md's header sentence and step 1 refusal all exist as quoted.
- **Testable criteria**: the four new criteria are rules and behaviors, not pinned values. The test names a stop rule, a five-line rule, and guard trip and guard-ignore cases. `test_lock.py` and `fixture.py` exist as exemplars. No search criterion over code. Criterion 12 (docs greps) is for doc wording, which is allowed.
- **Open questions**: none.
- **Contracts and names**: migration 007 does not collide with any other ticket (only ENG-051 mentions it). Migrations on main end at 006, and the template is at 6.
- **Dependencies, size, diagrams**: no Depends-on. About 200 LOC with the script near 60 lines. Diagram is present and routes through the plan.
- **On merge**: `none` is well formed. Risk `high` is right (a Scope item names `scripts/lock.sh`-adjacent behavior and a state rewrite).
- **Input validation**: the script's inputs are two paths and `lock.sh status` JSON, well under the threshold. A python heredoc for the JSON, as in sibling scripts, is fine.
- **No throwaway work**: no other open ticket touches these. ENG-056 touches the auto-merge text in manage.md, not Load state.
- **Unverified assumptions**: `none` holds. The `lock.sh` and `state-version.sh` behavior was read in the code.

## Notes

- `scripts/allow.sh` lists the plugin scripts a `claude -p` pass may run (`lock.sh`, `graph.sh`, `checkout.sh`, and others). `state-version.sh` is not listed there today either, and migrations run as `bash <file>`, so how an unattended pass is permitted to run them is an existing matter. If `upgrade-plan.sh` needs an allow rule, add it in the same change (allow.sh header and test), or say that it follows `state-version.sh`.
- Criterion 8's lock-status check is only reviewable by reading manage.md, since there is no manager-prompt harness. Scope 7 says so.
