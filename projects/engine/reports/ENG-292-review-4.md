# ENG-292 review 4

Branch `eng-292-port-agent-cap-guard`, tip `41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8`, base `origin/main`
(f04bd5d8268c5ed5bad76cb76831b33077750831). Full review (first review of this ticket). Scratch
`review-eng-292-port-agent-cap-guard`.

## Blocking findings

None.

## Acceptance criteria

1. Model loads, passes on the live `.sh` before the port, and on both impls after; `origin.commit` is the
   base tip - **pass**. `origin.commit` = f04bd5d8..., which is `origin/main`. The model is total over 7
   states x 38 inputs (176 transitions, `*` used for state-independent inputs); `ModelCase` (modelcheck.py
   header) runs `sh` from the archive once the live `.sh` is gone. The pre-deletion run is from the
   implementer's record (176 tests, only the `.sh`-is-gone check failing). I did not run the model
   (review runs no acceptance tests).
2. Eight agents, with and without the prefix: usage denial, context denial plus `.cap` marker, look-alikes
   allowed - **pass**. Model: 16 agent inputs x usage-over (deny-usage, `to: =`), context-over ->
   context-marked (deny-ctx), both-over stays `=` with the usage denial; `outside-plural`, `outside-capitalized`,
   `outside-other-prefix` allowed from `*`. Also `DecisionTest`/`UsageTest` (pre-existing).
3. Byte parity against the archived `.sh` for one usage and one context denial - **pass**.
   `ParityTest.test_deny_bytes_equal_the_archived_sh` (test_agent_cap_guard.py:161) runs `bash <archive>/scripts/agent-cap-guard.sh`
   at the base, where `pass-context.py` and `usage-cap.py` exist (checked with `git cat-file -e`), and
   guards against an empty output (:167).
4. Fail open on bad stdin, non-string `subagent_type`, a failing `usage-cap.py`, a failing `pass-context` - **pass**.
   Model RAW inputs (all allowed, exit 0), `CalleeTest.test_a_failing_callee_allows_the_launch` (:190) rows.
5. Usage before context; empty stream env skips usage and still runs context - **pass**. `OrderTest`
   (:153, marker unchanged), `CalleeTest.test_empty_stream_env_skips_usage_and_still_runs_context` (:205)
   records the callees run; model `stream-empty` on both-over -> both-marked with the context denial.
6. With `pass-context` only as `.py`, the context check still denies - **pass**. :186, whose copied
   scripts dir holds no `pass-context.sh`; the literal-`.sh` mutation is recorded as failing at :188.
7. `test_drive_loop.py` passes with the `.py` form; `.sh`-only guard keeps `bash <.sh>` - **pass by reading**,
   run **unverified**. `session_hooks` (test_drive_loop.py:1062) already resolves per file through
   `guard_command`, so it needed no edit. The one edit, `test_guard_hooks_are_built_per_session`,
   swaps `agent-phase` (still `.sh`-only at the tip) in place of the cap guard. It keeps the same
   assertions, and the ticket allows editing a test that names the script. The implementer did not
   re-run the full module after that fix (report: the fixed test passes, the rest passed earlier).
8. `commands/manage.md`, `scripts/drive-loop.sh`, `scripts/usage-cap.py`, `scripts/agent-foreground-guard.py`
   name no `agent-cap-guard.sh` - **pass** (grep at the tip: the only `.sh` mentions left are the model's
   `origin.path` and the archive path in ParityTest; drive-loop.sh:29 and :157 name the base name only).
9. Full acceptance suite, `test_allow_coverage.py`, `test_load_budget.py`, `py_compile`, `bash -n`/`shellcheck` -
   **partly unverified**. I ran `commands.lint`, which covers `py_compile`, `bash -n`, shellcheck
   (installed), allow_coverage, load_budget, and migration-check: all pass. The full suite is
   **unverified**: the implementer reports that `scripts/test-parallel.py` hit its tool limit, and
   acceptance-test runs the full suite.
10. No INVARIANTS.md regressions - **pass** (below).

## Invariants touched

- Rules agree across agents: holds. The only prompt edit is the extension in manage.md:253. No other
  statement in agents/commands/pipelines/references names the script; references/manage/drive.md:113-115
  describes the denial without naming it and still agrees.
- Plugin paths stay portable: holds. No path added in commands or agents.
- Merging stays gated: holds. The guard runs only `usage-cap` and `pass-context` and prints a deny line. It makes no gh call.

## Contract checks

- Port recipe (design M7 "Ported script"): same base name, `#!/usr/bin/env python3`, stdlib only, callees
  through `plugin.script_cmd`, never by import. The docstring is the old header with only
  `agent-cap-guard.sh` -> `.py` changed (the `pass-context.py` mention was already in the base).
  The 100644 mode matches the other ports (agent-foreground-guard.py, batch-risk.py, graph.py), and the
  design says no port relies on the exec bit.
- Behavior traced line by line against the deleted `.sh`:
  - Name test: `removeprefix`, then set membership, matches the `case`.
  - Usage branch: entered only when the stream env is non-empty; denies only on exit 1 with an `over ` line.
  - Field split: `fields(out, 5)` equals `read -r _ window pct _ cap_pct`. usage-cap.py:108 and
    pass-context.py:94 print one line each, so `read` reading only the first line makes no difference.
  - Context branch: denies only on a non-zero exit with an `over ` line, as the `.sh` did.
  - Deny JSON: built by the same `json.dumps` call; ParityTest checks the bytes.
  - Callee stderr is discarded. The callee stdin is DEVNULL; in the `.sh` it was an already-drained
    stdin, and neither callee reads stdin.
- Pre-existing tests edited: `test_agent_cap_guard.py` (the `SCRIPT` path and interpreter, which the
  ticket allows, plus an `argv` override in `guard()`, which is setup only) and `test_drive_loop.py`
  (above). No assertion changed without a rule allowing it.
- Scope: no change to usage-cap.py logic, pass-context, the loop's guard resolution, the allow table, or
  the migrations. No open questions.
- Mutation record: `mutation-items.sh check` printed only
  `skipped tests/acceptance/models/agent-cap-guard.json: unrecognized test file kind` (exit 0). That
  line is not an item finding, and the record's hash is current. I read the claim rows against each
  test name:
  - :153: usage wins, and no marker is written.
  - :161: usage bytes and context bytes.
  - :186: only a `.py` pass-context.
  - :190: a usage-cap error and a pass-context error.
  - :205: empty env skips usage, and context still runs.
  - model test :125.

  Each row cites an assertion that checks its claim. The failing lines at :155 and :188 sit inside
  `assert_denied`, which is the item's own call.

## Linter

`commands.lint` run in the scratch: exit 0. bash -n and py_compile were clean, shellcheck -S warning
reported nothing, `test_allow_coverage` ran 20 tests OK, `test_load_budget` ran 8 tests OK, and
migration-check reported no errors.

## Bot reconciliation

REPO.md has no `reviewBot` block; section skipped.

## Conventions

`main()`, the fail-open `try/except Exception` around it, and the deny JSON shape match
scripts/agent-foreground-guard.py:26-42. The `sys.path.insert` plus `import plugin  # noqa: E402`
matches scripts/next.py:105-106 and scripts/gate.py:93-97. The model test's `*_sh_is_gone` check
matches tests/acceptance/test_required_checks_model.py:103. The new test classes follow the
`GuardCase` table-row and `subTest` style already in the file. No LESSONS.md entry is violated: the
guard is not a destructive-step check, and the tests rest on no git-version behavior.

## Non-blocking notes

- scripts/agent-cap-guard.py:83 (`run("usage-cap", stream)`): when `script_cmd` raises
  `FileNotFoundError` (no `usage-cap.py` or `.sh`), the outer catch allows the launch and the context check
  never runs. The `.sh` got exit 2 from a missing file, skipped usage, and still ran the context check.
  Production cannot reach this, because usage-cap.py ships with the plugin. Both forms allow when the
  context is under the cap, and the header ("a usage-cap.py ... error allows the launch") holds either way.
- scripts/agent-cap-guard.py:78: a `subagent_type` with a trailing newline (`"implementer\n"`) or an
  embedded NUL is denied by the `.sh`, because `$(...)` strips trailing newlines and bash drops NULs.
  The `.py` allows it. Claude Code does not produce such a name for a real agent launch, so I did not
  treat this as a reachable divergence; the model does not pin it.
- scripts/agent-cap-guard.py:78 `isinstance(name, str)` and the model input `subagent-type-number`:
  no single break fails them. The outer catch masks the AttributeError, as the implementer's record
  admits. The row still fails for a port that drops both the type check and the outer catch, which is
  realistic: the `.sh` had no outer catch. Leaving both is defensible.
- scripts/agent-cap-guard.py:38: `import plugin` sits outside the fail-open catch, so a missing or broken
  plugin.py exits 1 with a traceback rather than 0 as the header says. Production cannot reach this
  (plugin.py ships with the plugin), and Claude Code treats a non-2 exit as non-blocking.
- tests/acceptance/test_drive_loop.py:2287: the swapped guard is now `agent-phase`, the last `.sh`-only
  guard. Its port will need another `.sh`-only fixture guard for this test.

## Coverage

Files reviewed (all 10 in the diff):
- commands/manage.md
- scripts/agent-cap-guard.py
- scripts/agent-cap-guard.sh (deleted)
- scripts/agent-foreground-guard.py
- scripts/drive-loop.sh
- scripts/usage-cap.py
- tests/acceptance/models/agent-cap-guard.json (its transition table summarized by script and read in part)
- tests/acceptance/test_agent_cap_guard.py
- tests/acceptance/test_agent_cap_guard_model.py
- tests/acceptance/test_drive_loop.py

For context I also read scripts/plugin.py, the output lines of scripts/pass-context.py and
scripts/usage-cap.py, fixture `old_scripts`, the modelcheck.py header, and design M7 "Ported script".

Review checklist: Every diff (no REPO.md field, state format, or prompt-rule change other than the
extension) and Scripts (the usage header matches the code; the guard runs no git command and no
destructive step; under the hook it relies on `sys.executable`, not PATH) both apply and pass. Engine
prompts applies to the manage.md one-word edit and passes.

No UI, so no inspection. I ran no acceptance tests. LSP was not available.

## Verdict
verdict: APPROVE
tip: 41aa0588fef3be66a8bc33f5fd16ef03c8d4f5b8
