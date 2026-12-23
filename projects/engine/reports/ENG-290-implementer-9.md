# ENG-290 implementer report 9 (rework 1)

- Ticket ENG-290, branch `eng-290-port-agent-phase`, tip `a82a912570b7e362982f81d4948319cec420db18`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-290-port-agent-phase`. Base `origin/main` 979b61a172808224a5abb6b0e327ca726c43bd92.
- `checkout.sh task` reused the checkout at 5461df4. The checkout has no `origin/eng-290-port-agent-phase` ref, so the own-commit check was skipped (common.md Skips). The tip did not move.
- Two commits on top of 5461df4: `b730816` (the fix plus the review's row) and `a82a912` (one more row that pins the "after the cut" order the new criterion states).

## Required fixes (Rework 1)
- [x] scripts/agent-phase.py:46 - added `text = text.replace("\0", "")` right after the 120-character cut (`phase_text`, line 35). Added the `test_phases` row `("nul dropped", payload(subagent_type="review", description="a\u0000b"), PREFIX + ": review - ab")` exactly as given. Ticked in the ticket.

## Files touched in this pass
- `scripts/agent-phase.py`: NUL characters are dropped after the cut.
- `tests/acceptance/test_agent_phase.py`: two `test_phases` rows, `nul dropped` (the review's text) and `nul dropped after the cut` (`"\u0000" * 10 + "x" * 300` -> `PREFIX + ": docs - " + "x" * 103`).

## Tests run
- `test_agent_phase*.py` (unit plus model): 125 tests, OK.
- Full acceptance suite `python3 scripts/test-parallel.py`: 134/134 modules passed at a82a912.
- `commands.unit` (`bot/tests`): 163 tests, OK (66 skipped, discord.py missing per Tooling gaps).
- Invariants encoded: a NUL in the agent or description never stops the phase from being recorded; NULs are removed after the 120-character cut, so they count toward the cut as the `.sh`'s Python step counted them before bash dropped them.
- Pre-existing tests edited: `tests/acceptance/test_agent_phase.py:PhaseTest.test_phases`, two rows added and no existing row changed. The Rework 1 checklist and its new criterion (NUL rows) allow this.

## Doc claims
None added or changed in this pass.

## Pinned outputs
- `test_phases` row `nul dropped after the cut`: input `subagent_type="docs"`, `description="\0"*10 + "x"*300`; output `PREFIX + ": docs - " + "x"*103`. That is `("docs - " + "\0"*10 + "x"*300)[:120]` with the NULs then removed, the `.sh`'s order. It is not an engine pin; the value follows from the criterion.

## Mutation checks
Table built from `at a82a912570b7e362982f81d4948319cec420db18 21aa8c2f156c1fac`. `mutation-items.sh` skips `models/agent-phase.json` ("unrecognized test file kind"), and it lists no `test_phases` rows, so the rows this pass adds are checked in the extra rows at the end of the table. The model breaks from report 7 still stand, since the model files did not change.

The breaks ran in scratch `mutate-ENG-290` (`checkout.sh scratch ... mutate-ENG-290 eng-290-port-agent-phase eng-290-port-agent-phase`, at a82a912). The task tree was clean, so nothing was copied in. The tests use only the stdlib, so the scratch needed no provisioning. A runner script under `/tmp/implementer-ENG-290/` applied each break to `scripts/agent-phase.py`, ran the named test with `python3 -m unittest`, then ran `git checkout -- scripts/agent-phase.py` and `git diff --exit-code`. `tree-record.py` on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before the scratch and after its removal. The two match.

| item | break | alternative | failing line |
|------|-------|-------------|--------------|
| tests/acceptance/test_agent_phase.py:35 | agent-phase.py:48 `stdout=subprocess.DEVNULL` removed (the lock's output reaches stdout; subtest "another owner's lock") | | tests/acceptance/test_agent_phase.py:35 |
| tests/acceptance/test_agent_phase.py:83 | agent-phase.py:55 `except Exception` narrowed to `(ValueError, KeyError, TypeError)` (FileNotFoundError from the missing lock escapes) | | tests/acceptance/test_agent_phase.py:35 |
| claim tests/acceptance/test_agent_phase.py:83 exits quietly with no lock script | same | | tests/acceptance/test_agent_phase.py:35 |
| tests/acceptance/test_agent_phase.py:90 | agent-phase.py:47 `"%s: %s"` -> `"%s %s"` | | tests/acceptance/test_agent_phase.py:118 |
| claim tests/acceptance/test_agent_phase.py:90 called only with a project | agent-phase.py:43 `if not prefix:` (project check dropped; subtest "no project") | | tests/acceptance/test_agent_phase.py:118 |
| claim tests/acceptance/test_agent_phase.py:90 called only with a prefix | agent-phase.py:43 `if not project:` (subtest "no prefix") | | tests/acceptance/test_agent_phase.py:118 |
| tests/acceptance/test_agent_phase.py:110 | agent-phase.py:43 `if not project.strip() or not prefix:` (subtest "project of only whitespace"); `prefix.strip()` (subtest "prefix of only whitespace"); owner dropped from the call's env (subtest "both set") | `.strip()` before the emptiness test | tests/acceptance/test_agent_phase.py:118 |
| tests/acceptance/test_agent_phase.py:118 | as the rows above | | tests/acceptance/test_agent_phase.py:118 |
| tests/acceptance/test_agent_phase.py:120 | agent-phase.py:47 lock call run with `env=` lacking `CODE_FACTORY_LOCK_OWNER` | | tests/acceptance/test_agent_phase.py:122 |
| claim tests/acceptance/test_agent_phase.py:120 the owner reaches the lock | same | | tests/acceptance/test_agent_phase.py:122 |
| tests/acceptance/test_agent_phase.py:122 | same | | tests/acceptance/test_agent_phase.py:122 |
| test_phases row "nul dropped" (:60) | agent-phase.py:35 `text.replace("\0", "")` removed (the phase stays `before`) | | tests/acceptance/test_agent_phase.py:62 |
| test_phases row "nul dropped after the cut" (:61) | agent-phase.py:34-35 NULs removed before the cut (gives 113 x's) | removal before the cut | tests/acceptance/test_agent_phase.py:62 |
| test_phases row "agent and description" (regression check) | agent-phase.py:29 `removeprefix` dropped | | tests/acceptance/test_agent_phase.py:62 |

Each `test_phases` failure is the subTest named for the row, at the row loop's `assertEqual(self.phase(), want)` (line 62). The no-NUL-removal break fails both NUL rows. The before-the-cut break fails only "nul dropped after the cut".

## Codegen, build, lint
No codegen or build commands are set. `commands.lint` passed: `bash -n`, `py_compile`, `shellcheck -S warning` (installed at /usr/bin/shellcheck), `test_allow_coverage.py`, `test_load_budget.py`, and `migration-check.py`. `git diff --stat origin/main` lists only the ticket's files, and no tool made changes of its own.

## Invariant check
Merging stays gated: the script still only records a lock phase. Plugin paths, rules across agents, state upgrades, and owner answers are unaffected: no prompt, template, or bot file changed.

## Deviation from the `.sh` (the criterion settles it)
For a NUL payload the base `.sh` was not silent. Bash prints `warning: command substitution: ignored null byte in input` to the hook's stderr (reproduced: `bash -c 'x=$(printf "a\0b")'` prints that warning, then the value `ab`). The new criterion requires empty stderr, so the `.py` prints nothing. It records the same phase.

## Unverified assumptions added
None.

## Defects fixed
- `scripts/agent-phase.py` `phase_text`: before this fix, a NUL in the agent or description made `subprocess.run` raise "embedded null byte", so no phase was recorded. Covered by the `nul dropped` and `nul dropped after the cut` rows.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: a82a912570b7e362982f81d4948319cec420db18
