# ENG-285 review 4

- Ticket: ENG-285 (Port babysit-start.sh to babysit-start.py), Type Feature, Risk standard
- Branch: eng-285-port-babysit-start, tip e22e77cca13be6390a0ca12998e00f32ea7a0453, base origin/main f04bd5d8268c5ed5bad76cb76831b33077750831
- Mode: full review (first review of this ticket)

## Blocking findings

None.

## Acceptance criteria

1. pass: `load_model` accepts the model. `origin.commit` f04bd5d is the PR base tip (`git log -1 origin/main`). The `sh` and `py` runs pass per implementer-3's record (202 transition tests on the live `.sh`, then on `sh`@origin.commit and `py` after the delete). I ran no acceptance tests, as the rules require.
2. pass: every Scope item 1 branch has transitions: each caller's start line from `ok`; the `off` rows (`update-push` and `direct` skip, `fixed` starts); `in-flight-direct`; the four `heads-*` states; each exit-1 read state; the 17 usage inputs as `*` rows. `modelcheck.stream_problem` (modelcheck.py:241-247) requires the exact line count, so extra stdout or a non-empty stderr fails a row.
3. pass: `usage-before-read` (missing project dir with no entry) expects exit 2. `broken--in-flight-direct`, `off-broken--walk-direct`, `off-broken--walk-update-push`, and `off-broken--in-flight-direct` expect the skip line with no graph and no checkpoint. The m1 break (graph read before the skip rules) failed those rows.
4. pass: `heads-higher-stale` (only #13 stale) and `heads-two-stale` (stale plus absent, two lines) expect exit 3 with no start line. The m2 break failed them.
5. pass: each `is_*` predicate (test_babysit_start_model.py:132-133) compares the bytes of REPO.md, TASK-GRAPH.md, and checkpoint.json to the built world. Every transition has `to: "="`.
6. pass: `ResolverTest` (test_babysit_start_graph.py:25-44) runs from a scratch plugin dir holding only `babysit-start.py`, `plugin.py`, and `graph.py`, and gets `start #12 eng-2-mid <S2>`. With no graph it exits 1 with `babysit-start.py: graph.py list: no script named graph`. scripts/babysit-start.py:143-146 goes through `plugin.script_cmd`.
7. pass: `NAME = "babysit-start.py"` is used in every message (babysit-start.py:209-211). rebases.py:631/633 name `babysit-start.py exit %d`. test_rebases.py:153-165 asserts both lines and that no `babysit` action is taken.
8. pass: `start()` runs `scripts/babysit-start.py` with its assertions unchanged (diff is the path line only). `scripts/babysit-start.sh` is deleted. rebases.py:623 calls `run_script("babysit-start", ...)` through the resolver. The existing test_rebases.py and test_plugin_callers.py:169 cases cover `start #<pr>` -> `babysit <pr>`.
9. pass: a grep of the branch tree (migrations excluded) finds no `babysit-start.sh`. The module docstring is the old header with only the name changed: I diffed it line by line against `git show origin/main:scripts/babysit-start.sh`. It already said `graph.py`.
10. pass: I ran `commands.lint` in the review scratch and it exited 0 (bash -n, py_compile, shellcheck, allow-coverage 20 OK, load-budget 8 OK, migration-check). The full suite rests on implementer-3's record (`scripts/test-parallel.py` 119/119 modules). I did not run it.
11. pass: see Invariants.

## Invariants touched

- Rules agree across agents: holds. The only prompt edit is the commands/upgrade.md:74 name. No other agent, command, pipeline, or reference names the script. `allow.py:62` already emits the `babysit-start` `.py` rule.
- Merging stays gated: holds. The script only reads state, and the diff adds no gh calls.
- Plugin paths stay portable: holds. The upgrade.md line names the file only, not a path.
- State upgrades are never skipped: holds. The diff changes no REPO.md field, state format, or layout, so no migration is needed.
- No owner answer is lost: not touched (`bot/` unchanged).

## Pre-existing tests edited

- test_babysit_start.py:54: path only. Ticket Scope 3 allows it.
- test_babysit_start_graph.py:22: the expected `babysit-start.sh:` becomes `babysit-start.py:`. This is a test of the changed message text, which Scope 3 gives a new expected value.

## Mutation record

`mutation-items.sh check` over origin/main with implementer-3 printed only `skipped tests/acceptance/models/babysit-start.json: unrecognized test file kind` and exited 0, so every item has a row and the hash is current. Claim rows checked by reading:
- test_babysit_start_graph.py:26: m16 (a hard-coded `bash graph.sh`) fails :34.
- test_babysit_start_graph.py:36: m22b fails :43 and m22 fails :44.
- test_babysit_start_model.py:209: two rows (:210 and :211).
- test_rebases.py:153: claims issue, needs-you, naming the py, and no babysit. Each has its own failing line (:163, :164, :165).

Each failing line is the assertion that checks the claim.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section did not run.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Probes (sh at origin/main vs the py at the tip)

I wrote a probe at /tmp/review-ENG-285/probe.py that ran both impls on 20 inputs. Prefixes were normalized before comparing. These matched:
- REPO.md forms: CRLF, a quoted value with a comment, a tab separator, trailing whitespace, an indented line before a real one, two `babysit:` lines, non-UTF-8 bytes in the value.
- Checkpoint forms: empty `headSha`, a null entry, null `openPRs`.
- Arguments: an `=` inside a branch, an empty PR cell, `--in-flight --in-flight 3`, an empty entry, `--=<sha>`, `@{-1}=<sha>`.
- Project paths: a symlinked project dir, a trailing slash.

One input differed: a REPO.md with mode 000 (below).

## Non-blocking notes

- scripts/babysit-start.py:123-127: unreadable REPO.md (permission denied). The `.sh` exited 2, because `sed` failing inside `babysit=$(...)` triggers `set -e`, and it printed sed's own message. The `.py` exits 1 with `babysit-start.py: cannot read ...`. The `.py` agrees with the header (exit 1 is a read failure, and exit 2 means a usage error), and no production code writes a mode-000 REPO.md, so this is a note. The design's rule is "a port never fixes behavior; the bug goes to BACKLOG.md". The manager may want a `[follow-up]` BACKLOG line recording that the `.sh` quirk was dropped, or a model state pinning it.
- tests/acceptance/test_babysit_start_model.py:17-27: the TASK-GRAPH table is written by hand with a hard-coded 14-column header. Scope 1 asked to reuse `Scratch.add_row`. The sibling test_graph_model.py:13-17 does the same, and byte-fixed states need fixed text, so this is not a convention finding. It does mean a graph schema change has to touch this file too.
- tests/acceptance/test_babysit_start_model.py:93-135: `add_methods(locals())` writes into the class-body namespace. This works in CPython 3.12 and stays valid after PEP 667, but the sibling test_pass_context_model.py:97-98 uses `setattr` on the class after definition, which is the plainer form.
- Kept quirk (the implementer's out-of-scope note): `git check-ref-format --branch` runs in the caller's cwd, so `@{-N}` entries depend on that repo's history. The probe confirmed both impls behave the same.

## Coverage

- Files reviewed: scripts/babysit-start.py, scripts/babysit-start.sh (deleted, read at base), scripts/rebases.py (docstring and `babysit_step`), commands/upgrade.md, tests/acceptance/models/babysit-start.json, tests/acceptance/test_babysit_start_model.py, test_babysit_start.py, test_babysit_start_graph.py, test_rebases.py.
- Also read for context: modelcheck.py (stream matching, `_fresh_scratch`), fixture.py (`add_row`, state build), and the sibling ports merge-message.py, required-checks.py, batch-risk.py.
- REPO.md Review checklist: Every diff and Scripts applied. Engine prompts applied to the upgrade.md line. Bot and Hook are not touched.
- Not reviewed by running: the acceptance suite, including the model tests. Those rest on the implementer's record.
- LSP: not available. I used grep for callers instead, and the only caller is rebases.py:623 via the resolver.

## Verdict
verdict: APPROVE
tip: e22e77cca13be6390a0ca12998e00f32ea7a0453
