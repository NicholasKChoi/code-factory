# ENG-273 review 8

- Branch `eng-273-port-graph`, tip `d094b091d4b466db840feffcf57a69bb25d5a538`. Base `origin/main` at `c4a1099df1b306d8d2d0c2dd2762187f0e46f759` (the merge base; it is also the model's `origin.commit`).
- Scope of this round: review 4 (tip `d1fdd6a`) did the full review and returned NEEDS_SPEC on the run-pass callee text. Re-spec 1 says every commit through `d1fdd6a` still stands. So this round reviewed the one new commit, `d094b09` (`git diff d1fdd6a..HEAD`: `scripts/run-pass.py` and `tests/acceptance/test_run_pass.py` only). It also re-checked the `(respec 1)` criterion, re-ran lint, and re-ran the mutation-item check over the full range `origin/main..HEAD`. No other file changed since `d1fdd6a`, so review 4's findings on the rest of the branch still stand.
- Scratch: `review-eng-273-port-graph`.

## Blocking findings

None.

## Acceptance criteria

1-8, 10-14: **pass**, as recorded in review 4 at `d1fdd6a`. The delta touches no file those criteria cover except run-pass. Criterion 8's run-pass exception is now closed by criterion 9.
9 (respec 1): **pass**.
- `scripts/run-pass.py:170` `PORTED = ("graph",)`. `scripts/run-pass.py:246` builds `what` from the name alone: `graph.py` if the name is in `PORTED`, else `<name>.sh`. That `what` is used in both places: the `sh(..., what=what)` failure (line 253) and the `FileNotFoundError` exit-127 text (line 250). It never reads `cmd`, so it is not derived from the resolved file.
- `test_run_pass.py:993` `test_a_failed_callee_names_the_py_only_once_ported`: the `graph` row expects `graph.py exit 3` and the `code-repo` row keeps `code-repo.sh exit 4`, as the ticket's existing-test rule allows (the rename is permitted).
- The implementer's record shows `PORTED = ()` failing the graph row. It also shows the rejected alternative failing the code-repo row: `what=os.path.basename(cmd[1])`, written as a working implementation.
- `test_run_pass.py:1007` adds coverage for the exit-127 branch. Its break back to the base text `f"{name}.sh exit 127…"` failed at line 1013.

Old criterion 9 (shell callers, now 10 in the list order): pass per review 4.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. The delta adds no `gh` call and no merge path.
- Rules agree across agents, Plugin paths stay portable, State upgrades are never skipped, No owner answer is lost: the delta touches none of their paths. Each holds as review 4 recorded.
- Design contract "Script names in other scripts' output" (design/M7.md:65): now met for graph. A search of `scripts/`, `bot/`, and `hooks/` for a reader of `graph.sh exit`, `read failed:`, or `.sh exit` lines found none (`drive-end.py:73` and `rebases.py:450` parse other scripts' lines and already accept both forms). So no parser needs updating.

## Mutation record

- `mutation-items.sh check <task checkout> origin/main ENG-273-implementer-3.md ENG-273-implementer-7.md`: no finding lines. Its only output was `skipped tests/acceptance/models/graph.json: unrecognized test file kind`, which review 4 already noted. No acceptance-test report exists, so I used no `--skip-hash` and no `--skip-item`.
- The plain listing has 10 items at hash `6fd873aa09845b6b`. That hash matches report 7's header, so the record is current.
- Claim rows, by reading:
  - `:993` claims "names the py once ported" and "only once ported: an unported callee keeps .sh". Both claims fail at `:1005` under their own breaks: the graph subtest and the code-repo subtest respectively.
  - `:1007` claims "is named graph.py". It fails at `:1013`. The extra "stops the pass" claim fails at `:1012`.
- Each failing line is the item's own assertion, not a setup error.
- The breaks were run at `d094b09`, so nothing changed after the record.

## Pre-existing tests edited

- `test_run_pass.py:993` (renamed from `test_a_failed_py_callee_is_named_by_its_sh_name`) is allowed by Scope item 3 (respec 1), "Existing test rule": the graph row changes to `graph.py exit 3`, the code-repo row stays, and the rename is allowed.
- Test-file diff over the whole branch: since `d1fdd6a`, only this file changed. Review 4 checked every other test edit against the Bar, and they are unchanged.

## Linter

`commands.lint` in the scratch: exit 0. That covers `bash -n`, `py_compile`, `shellcheck -S warning`, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and `migration-check.sh`.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## Bot reconciliation

None (no bot).

## Conventions

- `PORTED` sits with the module's other constant tuples (`RETIRED`, `KNOWN`, `scripts/run-pass.py:164-166`) and uses the same tuple style.
- Its two-line comment states a rejected alternative a reader would otherwise reintroduce (deriving the name from the resolved file), so it meets the comment bar. Doc claim checked: it is true, since `what` depends only on `name`.
- The new test follows its sibling `test_a_failed_callee_names_the_py_only_once_ported` (`fake_plugin`, `run_driver("--dry-run")`, `field("reason")`).
- No three-block duplication was added.

## Correctness

- `what` is computed before `script_cmd`, so both branches use it. The `check=False` 127 path's stderr text (`no script named <name>`) is unchanged.
- Graph's checked call sites (`run-pass.py:300`, `:315`, `:1258`) all go through `script()`, so each failure names `graph.py`.
- Unchecked callers that build their own text (`checkout.sh exit`, `batch-risk.sh exit`, `checkout.sh clean exit`) name unported callees and are correctly unchanged.

## Non-blocking notes

- Review 4's notes still stand:
  - the `graph_sh` helper name in `reconcile.py:341`;
  - no existing test covers babysit-start on an unreadable graph;
  - the dead `graph.sh` branch at `test_task_clones_migration.py:733`;
  - `graph.json` is not in the mutation listing;
  - the base quirks are kept by design;
  - the unquoted `${CLAUDE_PLUGIN_ROOT}` in `agents/tech-lead.md:197-198`.

## Coverage

- **Files reviewed:**
  - the delta: `scripts/run-pass.py` (`Driver.script`, `sh`, prescan `read`, and the main sequence around lines 1245-1262) and `tests/acceptance/test_run_pass.py` (`FakePluginCase`, `fake_plugin`, `run_driver`, `field`, both changed tests);
  - design/M7.md "Script names in other scripts' output";
  - the ticket's Re-spec 1;
  - review 4 and implementer reports 3 and 7.
- **Not run:** the acceptance and model tests, which review does not run. Coverage was judged by reading and from the implementer's record (`test_run_pass` 125 OK; full suite 103/103 modules at `d094b09`).
- **UI inspection:** not run, because `commands.preview` is empty and there is no browser UI.
- **REPO.md Review checklist:**
  - Every diff: no REPO.md field or format change, no prompt change in the delta.
  - Scripts: no usage header, git command, or destructive step changed in the delta.
  - Engine prompts, Bot, Hook: not touched.

## Verdict
verdict: APPROVE
tip: d094b091d4b466db840feffcf57a69bb25d5a538
