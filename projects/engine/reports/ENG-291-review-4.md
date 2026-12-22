# ENG-291 review 4

- Ticket: ENG-291 Port pass-context to Python (Feature, standard risk, milestone M7)
- Branch: `eng-291-port-pass-context`, base `origin/main` (c4a1099df1b306d8d2d0c2dd2762187f0e46f759)
- Tip reviewed: `b623b680fdb73981e3641f8f310e2ea4364d218c` (811fe1d model and model test, then b623b68 the port)
- Mode: full review. This is the first review of the ticket, so it is not a delta review. No acceptance-test report exists for this ticket.
- Scratch: `review-eng-291-port-pass-context`, created with `checkout.sh scratch`

## Blocking findings

None.

## Acceptance criteria

1. Model loads, passes on the live `.sh` before the port, then on both impls; `origin.commit` is the base tip: **pass**. `origin.commit` c4a1099 equals `git merge-base origin/main HEAD` and the `origin/main` tip. Commit 811fe1d holds `scripts/pass-context.sh` and no `.py`, and adds only the model and its test. The implementer records 30 OK on the live `.sh` and 61 OK after the port. I ran no acceptance tests (review rules). The model has 13 states and 18 inputs, and every `*` transition covers all states.
2. `off` for unset or empty stream, unset or empty cap, cap `0`, and cap `00`, even with a missing stream: **pass**. The model has `off-*` transitions from `*`, which include the `missing` and `unreadable` states, so reading the stream would give exit 1. `pass-context.py:86` runs the off check before `context()`.
3. ok one below the cap with the marker unchanged; over at the cap and above it, exit 3, with the marker written: **pass**. Covered by the model transitions `check-under` (119999, `to: =` with the old marker), `check-at-cap` (120000 → `at-cap-marked`), and `check-above`. The `<=` mutation is in the record and fails `test_pass_context.py:137` and the model's at-cap transitions.
4. Only the last top-level assistant event counts: **pass**. `last-wins` (200000, 50000, then a 300000 sub-agent event) expects `ok 50000`, so a max or a sum gives a different answer. `skipped-lines`, `no-usage`, `no-event`, and `bool-usage` cover the rest. The code at `pass-context.py:55-72` is the heredoc unchanged.
5. A directory at the marker path gives over on stdout, exit 3, and stderr naming the marker; a missing stream gives exit 1, empty stdout, and stderr naming the stream: **pass**. Covered by `check-marker-dir`, `check-missing`, and `check-unreadable`, with `{script}`-expanded stderr patterns.
6. Usage errors (including `-1`, `abc`, `1.5`, a trailing newline, and non-ASCII digits) happen before the stream is read, and also when the stream env is empty: **pass**. `re.fullmatch("[0-9]+", cap)` (`pass-context.py:84`) rejects the trailing newline and non-ASCII digits. The model's `usage-cap-*` inputs (with `cap-text-stream-empty`) and the two new rows at `test_pass_context.py:94` cover these. The record has the `$`-anchored `re.search` and `isdigit()` alternatives as working implementations, and both fail.
7. The `.py` and the archived `.sh` agree on exit code and stdout: **pass**. Every model transition runs under both impls (`modelcheck.py:371-375`), as the implementer's run records.
8. With the `.sh` deleted, the guard still denies when over and allows when under: **pass**. `agent-cap-guard.sh:69` is `python3 "$here/pass-context.py" check gate 2>/dev/null`, and its exit handling is unchanged. The implementer records `test_agent_cap_guard.py` as 11 OK, and reverting the call line gives 17 errors.
9. The drive-loop cap test passes with the stub calling the `.py`, and edited tests are listed: **pass**. The stub calls `sys.executable` on `pass-context.py` (`test_drive_loop.py:85`). The implementer lists every edited test, and the edits change only names and the interpreter (see the note on the env-dependent failures).
10. `manage.md` and `upgrade.md` name no `pass-context.sh`, and every call runs the `.py` through `python3`: **pass**. Checked with grep: all six call lines match the form the ticket gives. `PromptCallTest` asserts it found at least one call (`assertGreater`). `test_allow_coverage.py` passes (I ran it as part of lint).
11. No comment or docstring under `scripts/` or `tests/acceptance/` outside `migrations/` names `pass-context.sh`: **pass**. Grep finds it only in the model's `origin.path` and in the `ModelOriginTest` path assertion. Neither is a comment.
12. Full suite, allow coverage, load budget, py_compile, `bash -n`, and shellcheck pass: **pass on the record, with an exception**. I ran the lint command myself: `bash -n`, `py_compile`, shellcheck 0 on both edited shell files, allow coverage 20 OK, load budget 8 OK, `migration-check.sh` clean. For `test-parallel.sh`, the implementer records 101 of 103 modules passing. The two failures:
   - `test_drive_loop`: the session exported `CODE_FACTORY_DRIVE_CLAUDE_ARGS`. With it unset, all 82 tests pass.
   - `test_take_request`: a `PermissionError not raised` that the implementer did not run at the base.

   Neither module touches a changed file, and I did not rerun them.
13. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- **Rules agree across agents: holds.** `manage.md` (six call lines and the header mention), the `upgrade.md` allow list, the guard, and the `allow.py:62` table (`pass-context`, with both forms emitted) all name the same `.py`. A grep of `agents/`, `commands/`, `pipelines/`, and `references/` finds no other mention.
- **Plugin paths stay portable: holds.** Every changed call keeps `${CLAUDE_PLUGIN_ROOT}`.
- **Merging stays gated: holds.** The script reads one file and writes one marker. It makes no `gh` call.
- **State upgrades are never skipped: not touched.** No template, migration, or REPO.md field changed.

## Spec checklist and contracts

- **Ported script contract (design M7):**
  - Path: same base name.
  - Header: the docstring is the `.sh` header verbatim except for the name. I checked this with a mechanical diff.
  - Name in messages: the usage and stderr lines name `pass-context.py`.
  - Shebang: `#!/usr/bin/env python3`.
  - Calling convention: prompts use `python3 "${CLAUDE_PLUGIN_ROOT}/..."`, and the shell caller uses `python3 "$here/..."`.
  - Port ordering: the model commit comes first and passes on the live `.sh`. The `.sh` is deleted in the same PR.
- `modelcheck.py:28` already lists `pass-context` among the scripts expected to have a model.
- No Out of scope item is implemented. `agent-cap-guard.sh` is edited only at the call line and its two header mentions. `allow` and the migrations are untouched. No open question was answered with an invented constant.
- Names: `UNITS`, `USAGE`, `context()`, and `main()` state intent.

## Test record (mutation-items and reading)

- `mutation-items.sh check <task checkout> origin/main ENG-291-implementer-3.md` printed only skip lines for sandbox placeholder dotfiles and the JSON model ("unrecognized test file kind"). It exited 0, with no missing item rows and a current hash.
- Claim row: `test_the_live_pass_context_sh_is_gone` claims the live `.sh` is gone, and its failing assertion at `:128` checks exactly that.
- The two rows added to `test_invalid_cap_exits_2_whatever_the_stream_variable_holds` each have a rejected-alternative break that fails at `:98`, the `(returncode, stdout)` assertion.
- Pre-existing test edits: `SCRIPT`, the prompt-call filter, the `AllowRuleTest` rule, the drive-loop stub's interpreter and path, and a docstring. Step 3 of the ticket allows each of these. The two added rows change no existing assertion, and criterion 6 requires them.

## Conventions

- `pass-context.py`'s shape follows the sibling ports: `def main(argv)` returns the exit code, and `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))` (`scripts/usage-cap.py:93`, `:114`; `scripts/allow.py:175`, `:195`).
- `test_pass_context_model.py` follows `test_allow_model.py`, including the same `ModelOriginTest` (`test_allow_model.py`, last class). It generates builders and predicates from one table instead of 13 hand-written pairs, which satisfies the table rule.
- The guard's new call matches its existing `python3 "$here/usage-cap.py"` call (`agent-cap-guard.sh:62`).

## Correctness

I compared the `.py` with the `.sh` line by line:
- the argument check comes before env reads;
- a cap is valid only as all ASCII digits (`fullmatch` equals bash `^[0-9]+$`, rejecting a trailing newline and Unicode digits);
- `not cap.strip("0")` equals `^0+$` on a non-empty digit string;
- `int(cap)` runs before the stream is opened, as in the heredoc;
- booleans count as 0;
- `flush=True` on the over line, so stdout comes before the marker error on stderr;
- the marker write failure still returns 3.

I found no inversion, swallowed write error, or leaked handle: the `with` blocks close both files.

## Review checklist (REPO.md)

- **Every diff:** no REPO.md field or state format changed. Plugin paths: ok. Rules are consistent across prompts (above).
- **Engine prompts:** the only change is the call form. `python3` is allowed by the `allow.py` rule that `test_allow_coverage.py` checks, and the step works in a headless pass.
- **Scripts:**
  - The usage header matches the parsing and the exit codes. The guard branches only on exit 0 and on an `over` prefix.
  - The script runs no git command.
  - The guard runs from a hook through `python3` on PATH, the same as its existing `usage-cap.py` call.
  - There is no destructive step: the marker overwrite is part of the contract.
- **Bot, Hook:** not touched.

## Review bot

REPO.md has no `reviewBot` block, so I skipped this step.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- `test_drive_loop.py` reads `CODE_FACTORY_DRIVE_CLAUDE_ARGS` from the caller's environment, so it fails when run inside a drive session that exports it. This test-isolation gap was there before this ticket and is outside its scope; it could go to BACKLOG.md.
- A cap of more than 4300 digits raises a `ValueError` traceback (exit 1) in both the `.sh` heredoc and the `.py`, from Python's int-string limit. The port keeps this on purpose, as the ticket requires, and the model does not cover it. A follow-up item, if wanted.
- The `test_take_request` failure was not checked at the base. It touches nothing in this diff.

## Coverage

- **Files reviewed in full:**
  - `scripts/pass-context.py` (and the base `scripts/pass-context.sh`)
  - `scripts/agent-cap-guard.sh` (the diff and its other `python3` call)
  - `scripts/drive-loop.sh` (the diff)
  - `commands/manage.md` and `commands/upgrade.md` (the diffs)
  - `tests/acceptance/models/pass-context.json`
  - `tests/acceptance/test_pass_context_model.py`
  - the diffs to `tests/acceptance/test_pass_context.py` and `test_drive_loop.py`
- **Read for context:**
  - `fixture.py` `Scratch.run`, `modelcheck.py:360-380`, and `test_allow_model.py`
  - design M7: the Ported script contract and the Behavior rules
- **Not done:** I ran no acceptance tests, per the review rules. Model and suite results come from the implementer's record. The LSP tool is not available, so I found callers by grep across the repo.

## Verdict
verdict: APPROVE
tip: b623b680fdb73981e3641f8f310e2ea4364d218c
