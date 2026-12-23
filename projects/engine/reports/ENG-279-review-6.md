# ENG-279 review 6

Branch `eng-279-port-pr`, tip `0cb70d558af139cbb4962dd4b74d2ce953306238`, base `origin/main`
`5351180519d178bd78d64707de780835537982d9`. First review, full diff (`git diff origin/main...HEAD`, 15 files).

## Blocking findings

1. `tests/acceptance/test_pr_model.py:403` - test - criterion 2's first clause has no test. Nothing reads
   `PrModel`'s inputs and asserts that `title`, `create`, `body`, `footer`, and `base` are each the first
   argument of some input's argv, or that a usage-error input exists. `ModelOriginTest` only checks that
   `pr.sh` is gone and `pr.py` exists. If a later edit drops every `footer` input from the model, no test
   fails. The sibling `tests/acceptance/test_checkout_model.py:554`
   (`ModelFileTest.test_inputs_cover_every_subcommand_and_a_usage_error`) has the shape. Direction: add a
   `ModelFileTest` to `test_pr_model.py` in that shape. It builds a `PrModel` on a fresh `Scratch` and runs
   `world()` (the `input_*` methods read `self.s.project`, `self.body_file`, and similar attributes). It
   collects `getattr(case, "input_" + name.replace("-", "_"))()[0]` for every `load_model(...).inputs` id,
   then asserts `{"title", "create", "body", "footer", "base"} <= {a[0] for a in argv.values() if a}` and
   `[] in argv.values()` (the `no-arguments` input). The break it fails on is in
   `tests/acceptance/models/pr.json`: delete the `footer` and `footer-without-marker` inputs, the
   `footer-*` transitions, and the `impossible` entries with `"input": "footer"`. The subcommand set
   then drops from {title, create, body, footer, base, frob} to {title, create, body, base, frob}, and the
   subset assertion fails. Record the break in the mutation table.
2. `tests/acceptance/test_pr.py:195` - test - criterion 4's stub-path clause is only partly asserted. The
   criterion says: "with a stub that prints a path, the saved file's first line is
   `<!-- stale-body head: <sha> -->` followed by the body file, the output names the saved path, and the
   exit is 3". `test_the_stale_body_path_is_next_py_called_with_the_report_arguments` asserts the exit, the
   output line, and the stub's argv, but never reads the file at `path`. The only checks of the saved
   bytes (`test_failed_patch_saves_the_body_with_its_head` at :168, and the model's `is_saved`) use the
   real `next.py`, not the stub. Direction: after the existing assertions, add
   `with open(path) as f: self.assertEqual(f.read(), f"<!-- stale-body head: {SHA} -->\n## Summary\nhello\n")`.
   Precondition: the stub only prints `path` and never creates it, so the file is absent before the run
   and holds the head line plus the body after. The break it fails on is `scripts/pr.py:238`: write
   `f.read()` without the `<!-- stale-body head: %s -->\n` prefix. The file then reads
   `## Summary\nhello\n` instead of the head line plus the body. Record it in the mutation table.

## Acceptance criteria

1. pass - `models/pr.json` has 17 states, 28 inputs, and exits `[0,1,2,3,4]`. Totality and reachability
   hold: each result state is a transition target, and the `impossible` entries cover the six gh-writing
   inputs from each result state, while the `*` transitions cover the rest. Each exit is produced: 0
   (created/rewritten), 1 (failed), 2 (usage/refused), 3 (`saved`), 4 (`no-next`). The `sh` impl is the
   archived `pr.sh` at origin.commit, since the live file is deleted. The implementer reports 129 rows
   passing on both impls; I ran no acceptance tests.
2. fail - the transitions are there, and their `to` predicates read the gh log and `reports/`. The three
   named mutations are recorded with their failing rows: PATCH on an unchanged base fails
   `base_main_from_on_target`, footer after a failed read fails `footer_from_gh_down`, and a save on exit 4
   fails `body_with_ids_from_no_next`. The test over the inputs' first arguments is missing (finding 1).
3. pass - I read every stdout/stderr pattern in `pr.json`. None contains `bash`, `python`, or `.sh`. The
   script name is always `{script}`, and the unsaved rows (`body-*-from-no-next`) match `next\.py exit`.
   The implementer's `next.sh`-in-unsaved-line break fails `test_py_body_with_ids_from_no_next`.
4. fail - the exit 4 cases (stub exit 5, and stub exit 0 with empty output) are asserted with
   `unsaved (next.py exit <c>)` at test_pr.py:204-212. The stub argv is asserted at :202. The saved file's
   first line under the stub is not asserted (finding 2).
5. pass - `check_gh_calls`, a cleanup on every `PrCase` (test_pr.py:29-33), and the `_assert_state_after`
   override on every model row (test_pr_model.py:127-129) apply `gh_call_problem`.
   `GhCallRuleTest` covers create without `--draft`, `pr ready`, `pr merge`, and another subcommand. The
   mutations are recorded.
6. pass - every pre-existing `test_pr.py` case runs `scripts/pr.py`, and none of their assertions changed.
   The diff of test_pr.py touches only `setUp`'s path and `counter_copy`'s file list.
7. pass - `test_the_sh_is_gone` (:427), `test_usage_errors_name_pr_py` (:430, asserting the `pr.py:` and
   `usage: pr.py` lines), and `pr.py` at git mode 100644, run through `sys.executable`.
8. pass - `test_allow_coverage.py` passes in my lint run. `allow.py`'s `WITH_PRS` lists `pr`, and the
   prompt calls are `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/pr.py ...`.
9. pass - `grep -rn 'pr\.sh'` over agents, commands, references, pipelines, docs, README.md, templates,
   scripts, bot, and hooks finds nothing. The only hits in tests are the intended ones (the absence
   checks, `origin.path`, and the frozen-migration input in `test_python_allow_rules_migration.py`).
10. pass - I extracted the header of `git show 5351180:scripts/pr.sh`, dropped the `# ` prefixes, mapped
    `.sh` to `.py`, and diffed it against `pr.py`'s `__doc__`: identical.
11. pass - `PortTest.test_the_model_origin_has_the_sh_and_no_next_sh` (:438) covers the ancestor check, the
    `pr.sh` check, and the `next.sh` check, with `require_history` for the skip and the `CI=true` fail. It
    uses `PLUGIN_ROOT`, which is `ModelCase.HISTORY_REPO` (modelcheck.py:323). origin.commit
    `5351180519d178bd78d64707de780835537982d9` equals `origin/main`, the PR base.
12. pass (lint run by me; suite by the implementer's record) - I ran `commands.lint` in full: `bash -n`,
    `py_compile`, shellcheck, `test_allow_coverage` (20 OK), `test_load_budget` (8 OK), and
    `migration-check` (exit 0), and all passed. The implementer reports `test_rebases`, `test_stale_body`,
    and the full suite (`test-parallel.py`, 129/129 modules) passing. Their assertions are untouched by
    the diff.
13. pass - see Invariants.

## Invariants touched

- Merging stays gated: holds. `pr.py` makes only `gh pr create --draft` (pr.py:157), `gh pr view`, and
  `gh api -X PATCH` calls. It has no `ready` or `merge` call, and every test asserts that.
- Rules agree across agents: holds. Every `pr.sh` statement in agents/, commands/, and references/
  changed to `pr.py` together. tech-lead.md, rebase.md, manage.md, init.md, upgrade.md, and prs.md agree
  on exits 1/2/3/4 and the line forms.
- Plugin paths stay portable: holds. The call lines keep `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched (no REPO.md field or state format change).

## Contract and correctness (pr.py against the archived pr.sh)

I traced each subcommand against the .sh and found no behavior difference on inputs production can
reach:
- The argument checks run in the same order: arg count, pr, sha/marker, file, then the project dir.
- `first_line` takes the first non-empty line in both.
- In `base`, view output is merged with stderr; in `footer`, the stderr of the read is kept separate.
- PATCH errors come from stderr only.
- `host` and `slug` split the same way (`%%/*` and `#*/` against `split("/",1)`).
- The URL is the last `https://…/pull/N` match.
- A signal exit of `next` maps to `128+n`.
- The footer prefix check compares against the raw read, including jq's newline.
- `next` is called through `plugin.script_cmd("next", ...)` (pr.py:226).

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

- `scripts/pr.py:97-102` changes output for a missing or unreadable `TASK-GRAPH.md`. `pr.sh` printed a
  Python traceback there (multi-line for `title`); `pr.py` prints `failed: <OS error>`. Exit 1 is kept,
  and the new form matches the header's one-line `failed: <why>`. The implementer disclosed it. It only
  matters against the "a port never fixes behavior" rule, and no caller parses the traceback.
- The implementer's kept quirks, for BACKLOG `[follow-up]` items: `body` reports `saved` with exit 3 when
  writing the saved file fails, and `footer`'s prefix check cannot fail.
- `tests/acceptance/models/pr.json` state `refused` means "one gh call that gh failed". The actual
  refusal (`create-stacked-standalone`) is a `=` transition and never reaches it, so a name such as
  `gh-failed` would state its intent.
- The sibling `test_checkout_model.py` also has `test_no_pattern_names_an_interpreter_or_the_script_extension`.
  Criterion 3 holds by reading `pr.json`, but no test keeps it from regressing.
- `pr.py:248-273` uses `cond or usage(...)` expression statements. Sibling ports
  (`stale-body.py`, `ci-wait.py`) use `if not ...: usage(...)`. This is style only.

## Coverage

Reviewed: every file in the diff (`scripts/pr.py`, deleted `scripts/pr.sh`, `models/pr.json`,
`test_pr_model.py`, `test_pr.py`, `test_allow.py`, `test_checkout.py`, the two agents, `commands/init.md`,
`commands/manage.md`, `commands/upgrade.md`, `references/manage/prs.md`, and the docstrings of
`rebases.py` and `stale-body.py`).

`mutation-items.sh check` (over `origin/main`, with the implementer-5 report) printed no missing items and
skipped `pr.json` as an unrecognized kind. I checked the model rows by reading the implementer's second
table. I read the claim rows for `GhCallRuleTest`, `PortTest`, and `ModelOriginTest`, and each failing
line is the item's own assertion.

I ran no acceptance tests. The UI inspection does not apply: `commands.preview` is empty and there is no
UI. The REPO.md checklist "Every diff" and "Scripts" sections were applied. The git command in `pr.py`
is only `check-ref-format`, which has no repo context, and the script has no destructive step. "Engine
prompts" was applied: the edits change only file names, so there are no new steps.

## Required fixes

- [ ] tests/acceptance/test_pr_model.py:403 - Add a `ModelFileTest` in the shape of `test_checkout_model.py:554`. It builds a `PrModel` on a fresh `Scratch` and calls `world()`, collects the argv of every model input, and asserts `{"title", "create", "body", "footer", "base"} <= {a[0] for a in argv.values() if a}` and `[] in argv.values()`. Record the break: delete the `footer` and `footer-without-marker` inputs, their transitions, and their `impossible` entries from `models/pr.json`, and the subset assertion fails, because the set drops from {title, create, body, footer, base, frob} to {title, create, body, base, frob}.
- [ ] tests/acceptance/test_pr.py:195 - In `test_the_stale_body_path_is_next_py_called_with_the_report_arguments`, assert the file at `path` reads `f"<!-- stale-body head: {SHA} -->\n## Summary\nhello\n"`. The stub never creates `path`, so the file is absent before the run. Record the break at `scripts/pr.py:238`: drop the head-line prefix, and the file reads `## Summary\nhello\n` instead.

## Verdict
verdict: REQUEST_CHANGES
tip: 0cb70d558af139cbb4962dd4b74d2ce953306238
text-only: no
