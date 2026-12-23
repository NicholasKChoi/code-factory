# ENG-279: Port pr.sh to pr.py behind a total state-machine model

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`create` is the only script step that opens a PR, always as a draft, and the port keeps it so); Rules agree across agents (prompt call lines and prose in agents/, commands/, references/ change together); Plugin paths stay portable (prompt edits keep `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: `gh pr create` prints the new PR's URL as `https://<host>/<owner>/<repo>/pull/<n>` somewhere in its output, and `create` takes the last such match; `gh pr view <pr> --json body --jq .body` ends its output with one newline that `footer` drops; `gh api -X PATCH ... -F body=@<file>` reads the file's bytes as the body and `-f key=value` sends a raw string; none of these is exercised against real `gh`, since the tests replace `gh` with a recording fake
- **LOC estimate**: 230 (`scripts/pr.py`: five subcommands, the title and standalone-stack checks, the footer splice; the model JSON, tests, and the prompt and doc edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-270, ENG-273, ENG-278
- **On merge**: none
- **Source**: `design/M7.md` Contracts "Ported script", "Script names in other scripts' output", Behavior rules "port of `<name>`"; criteria M7.1, M7.2, M7.6; `plans/M7.md` row P

## Context

M7 ports every `scripts/*.sh` to Python, each pinned by a total state-machine model run on the old `.sh` and the new `.py`. `scripts/pr.sh` is the tech-lead gate's only way to open a draft PR (`create`) and rewrite a PR body, title, footer, or base (`body`, `title`, `footer`, `base`), so the port must keep every output line, exit code, and gh call, and only the file name and the interpreter in callers change. ENG-264 (checker), ENG-266, and ENG-268 are integrated. ENG-270, ENG-273, and ENG-278 are not, so this ticket starts from their end state as their Scopes give it. At `origin/main` today, `scripts/pr.sh` still runs `bash "$here/next.sh"` and prints `unsaved (next.sh exit <c>)`. Once ENG-270 lands, `next.sh` is deleted, and `pr.sh` runs `python3 "<dir>/next.py"` and prints `unsaved (next.py exit <c>)`. ENG-278 turns the `stale-body.sh` header into the `stale-body.py` docstring and edits the `stale-body` paragraph of `references/manage/prs.md`. ENG-273 renames the `graph.sh` mentions in the `scripts/rebases.py` docstring and leaves its `pr.sh base` mention alone. This ticket edits those same sections, so it waits for all three (respec 1).

## Scope

Follows the milestone design's port recipe in order. Pointers are to where to look; the design owns the model format and the ported-script contract, and its names are used exactly. Quirks of `pr.sh` stay: a defect the model exposes is recorded as the `.sh` behaves, the port keeps it, and the implementer reports it for a BACKLOG.md `[follow-up]` item (the implementer does not edit BACKLOG.md).

1. **Model, on the live `.sh` first.** New `tests/acceptance/models/pr.json` and `tests/acceptance/test_pr_model.py` (`from modelcheck import ModelCase`, a class with `MODEL = "pr"`), written and passing on the live `scripts/pr.sh` before `pr.py` exists. `script` is `pr`, `origin.path` is `scripts/pr.sh`, `kind` is `stateful`, `exits` is the header's codes `0`, `1`, `2`, `3`, `4`, and `origin.commit` is the PR's base tip (the tip of the base branch when the work starts, advanced when the branch is rebased; review checks it). The states (the project's graph and ticket files, the fake `gh`'s behavior, the PR's current body and base, whether `next` can name a file) and the inputs are the implementer's, within these rules:
   - Every (state, input) pair is a transition or an `impossible` entry with a real `why` (design, Totality).
   - Coverage as a rule: every subcommand (`title`, `create`, `body`, `footer`, `base`) and a usage error have a transition, and each exit in `exits` is produced by a transition that runs on the live `.sh`. The cases below each get a transition whose `from` builder constructs the case and whose `to` predicate reads what the fake `gh` was sent and what is left under the project's `reports/`:
     - `title`: each ticket Type's badge; the highest badge wins and graph order breaks a tie; a ticket with no valid Type, a missing heading, and an id with no graph row exit 1 with a `failed:` line and no `gh` call.
     - `create`: success prints `created #<n> <url>`; a failing `gh pr create` exits 1; a standalone id with a base equal to another row's `branch` cell exits 2 with no `gh` call, while the base branch and a milestone id with any base are allowed; a graph that cannot be read exits 1 with no `gh` call.
     - `body`: with and without ids (the title field is sent only with ids); a failed PATCH with `next` naming a file exits 3 and leaves the saved body with its `<!-- stale-body head: <sha> -->` first line; a failed PATCH with `next` unable to name a file exits 4 and leaves nothing saved.
     - `footer`: the marker present, absent, and the old body empty; a failed read sends no PATCH; a failed PATCH is reported; a footer file lacking the marker is a usage error with no `gh` call.
     - `base`: a PR already on the target base sends no PATCH; a different base sends one; a failed read sends no PATCH; a branch name `git check-ref-format --branch` rejects, or starting with `-`, is a usage error.
     - usage errors (argument count, a non-numeric pr, a bad sha, a missing project dir or body file) exit 2 with no `gh` call.
   - Patterns hold on the future `.py` too. A stderr or stdout pattern that names the script uses `{script}`, and no pattern pins `bash`, an interpreter word, or the `.sh` extension. One line names another script: the `unsaved (next.py exit <c>)` line. Its pattern names `next.py`. Both impls print it that way, since the live `.sh` and the archived `.sh` at `origin.commit` already hold ENG-270's change. A `pr.sh` from before that change prints `next.sh` and fails the row (respec 1).
   - The fake `gh` carries over from the existing `test_pr.py` `PrCase.gh` (it records every argv), and a transition that leaves `next` unable to name a file does it through the project's state (for example an unreadable `reports/` directory, as `test_merge_message.py` `PrepareFailureTest.chmod_reports` does for its counter call, with its `os.access` control check), not by replacing a script, so the same state works under the archived `.sh` and the `.py`.
2. **`scripts/pr.py`** (new; `#!/usr/bin/env python3`, stdlib only, run as `python3 <path>`, never relying on the exec bit). The module docstring is the old header with each `<name>.sh` changed to `<name>.py`, including `next.sh` (the usage block, the `body` paragraph, and the exit-code paragraph). The two embedded Python heredocs (`pr_title`, `stacked_standalone`) become functions over `mdtable.rows` with the same `TableError` handling and the same `failed: ...` text; `mdtable` is imported from the script's own directory, as the other scripts do (`sys.path` to `os.path.dirname(os.path.abspath(__file__))`). The shell around them (argument checks, the `footer` splice and its prefix check, the `gh` calls, exit mapping) becomes Python with every exit code, stdout line, and stderr line of the header kept. Each `gh` value is one argv element (no shell). The call to `next` (`<project-dir> report pr-<pr> stale-body`) goes through `plugin.script_cmd("next", ...)`, never through an import or a literal file name. The `unsaved` line names `next.py`. The design's owner rule ("Script names in other scripts' output") says a callee's name in a message becomes the `.py` name once that callee is ported. ENG-270 ports `next` and deletes `next.sh` before this ticket starts, and it already changes the line in `pr.sh` to `next.py` (respec 1). Usage and error text names `pr.py`. The unchanged caller-visible contract:

   | subcommand | stdout lines | exits |
   |------------|--------------|-------|
   | `title` | `<badge> <text>`, or `failed: <why>` | 0; 1 |
   | `create` | `created #<n> <url>`; `failed: ...` | 0; 1; 2 (refused stacked base, stderr) |
   | `body` | `body #<pr> rewritten`; `body #<pr> failed: <why>; saved <path>`; `body #<pr> failed: <why>; unsaved (next.py exit <c>)`; `failed: ...` | 0; 3; 4; 1 |
   | `footer` | `footer #<pr> rewritten`; `failed: <why>` | 0; 1 |
   | `base` | `base #<pr> unchanged`; `base #<pr> set to <base>`; `failed: <why>` | 0; 1 |
   | any | stderr `pr.py: <why>` plus the usage block | 2 |

   Callers: tech-lead reads `created`, `body` (reports `rewritten`, `saved`, or `unsaved <exit>`), and `title`; the rebase agent and `scripts/rebases.py` treat a `failed:` line or a non-zero exit of `base` and `footer` as a recorded issue and go on. No caller changes what it does on an exit.
3. **Switch callers.** The edits below are rules with examples; the implementer greps the base for `pr.sh` in each path set and edits every hit outside the frozen migration scripts and `scripts/allow.*`'s rule table (already emits both forms).
   - Prompt call lines and prose in `agents/`, `commands/`, `references/`, and `pipelines/`: the interpreter and file of each `pr.sh` call, keeping each call's existing quoting and the Plugin script calls shape, and every sentence naming `pr.sh`. Examples: `agents/tech-lead.md` (the `create` and `body` calls, the "`pr.sh` computes it; its header" sentence, the Report lines), `agents/rebase.md` (Bookkeeping `base` and `footer` calls, the Report-back sentence), `commands/init.md` and `commands/manage.md` (the `--with-prs` script lists), `references/manage/prs.md` (the stale-body paragraph, the denied-call sentence). Mentions of `next.sh` in those files belong to the `next` port and are not edited here.
   - The `commands/upgrade.md` allow-rule check list entry for `pr.sh`.
   - Other scripts' docstrings, comments, and messages that name `pr.sh`. Examples (respec 1): the `rebases.py` module docstring's `pr.sh base ...` (in its end state after ENG-273); the "files tech-lead's pr.sh writes" sentence, which sits in the docstring of `stale-body.py`, the new file ENG-278 adds. `allow.py`'s header names the bare `pr` and needs no edit. Search the scripts, the bot and hook sources, and the templates; an `issue:`/log line in `rebases.py` that names the script, if any, names the `.py` file and each parser of such a line accepts both spellings (the search found no such line or parser at the spec; the implementer re-greps).
   - `scripts/rebases.py` already calls `pr` through `script_cmd`, so its call needs no edit.
   - No shell script calls `pr.sh` at the base (only `allow.*` names it), so no shell call line changes.
   - Tests: `tests/acceptance/test_pr.py` runs `scripts/pr.py` (its path constant) with assertions kept, and its `next` text assertions, if any, take the `.py` spelling; `test_python_allow_rules_migration.py` names `pr.sh` only in rule strings that are input to the frozen migration, so it is left alone (respec 1). Every other test that names `pr.sh` in an expected allow rule gets the python rule form `Bash(python3 <scripts>/pr.py *)` (examples: `test_allow.py`'s with-flags script loop, `test_checkout.py`'s `test_allow_with_prs_and_merge_adds_gh_rules_once`); a test of the changed behavior gets the new expected value and any other test keeps its value. The implementer lists every test file edited.
4. **Tests added** in `test_pr.py`, beside the existing classes and in the same table style:
   - The new `pr.py` run from a copy of itself, `plugin.py`, and `mdtable.py` in a temp scripts dir that holds a stub `next.py`. The stub records its argv and either prints a path or fails.
   - A check that `scripts/pr.sh` does not exist. A live copy would make the checker run it in place of the archived one.
   - (respec 1) A check on the `origin.commit` of the new `pr.json`. It is an ancestor of `HEAD` in `modelcheck`'s `HISTORY_REPO` (`git merge-base --is-ancestor`). Its tree holds `scripts/pr.sh` and no `scripts/next.sh`, so a commit from before ENG-270 fails the check. It follows the checker's history rule (`require_history`): when the commit is not in the local history, it skips with a reason, and under `CI=true` it fails. CI checks out with `fetch-depth: 0`.
   - `PrCase` keeps subclassing `test_merge_message.py`'s `MergeMessageCase` and importing `GRAPH_HEADER` and `REPO`. ENG-277 edits that file's script path, its `next` stub, its header test, and its allow test, but not the names this file imports, so ENG-277 and this ticket can run in either order. This ticket does not edit `test_merge_message.py`.
5. **Delete `scripts/pr.sh`** and set `origin.commit` in the model to the PR base.

**Out of scope:** the frozen migration scripts; the `allow` rule table and `--prune`; changing any behavior of `pr` (a defect the model exposes goes in the report as a follow-up); editing `drive-loop`'s call list (nothing it calls is `pr`); the `next.sh` mentions in prompts and other scripts (the `next` port); `scripts/plugin.py` and the checker.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `tests/acceptance/models/pr.json` loads under `load_model` (total over its states and inputs, every state reachable, every exit in `exits` used), and every row of `test_pr_model.py` passes on the `sh` impl (the archived `pr.sh` at `origin.commit`, since the live file is deleted) and on the `py` impl; `exits` is `0`, `1`, `2`, `3`, `4` and a transition produces each
- [ ] A test reads `test_pr_model.py`'s inputs and asserts each of `title`, `create`, `body`, `footer`, `base` and a usage error is the first argument of at least one input's argv; and the cases listed under Scope item 1 each have a transition whose `to` predicate reads the fake `gh` log or `reports/`, so a `pr.py` that sends a PATCH on an unchanged base, sends the footer after a failed read, or saves a body on exit 4 fails a model test (the implementer records each such mutation and the failing row)
- [ ] (respec 1) No pattern in `pr.json` pins `bash`, an interpreter word, or the `.sh` extension. The `unsaved` line's pattern names `next.py`, and that transition's `sh` and `py` rows both pass, so a `pr.sh` or `pr.py` that prints `next.sh` there fails a model row.
- [ ] `pr.py` prints `body #<pr> failed: <why>; unsaved (next.py exit <c>)` and exits 4 when its call to `next` exits non-zero, and also when it exits 0 but prints no path (`<c>` is the real exit), using a stub `next.py` in a copy of the scripts dir; and the stub's recorded argv is `<project-dir> report pr-<pr> stale-body`, so the call goes through the sibling `next` with those arguments; with a stub that prints a path, the saved file's first line is `<!-- stale-body head: <sha> -->` followed by the body file, the output names the saved path, and the exit is 3
- [ ] Every `gh` call recorded across every model row and every `test_pr.py` case is one of `pr create`, `pr view`, or `api`; every `create` call carries `--draft`; and no call is `pr ready` or `pr merge`. A test over the fake `gh` log fails when `create` omits `--draft` or any other gh subcommand appears
- [ ] Every pre-existing `test_pr.py` case passes against `scripts/pr.py` with its assertions kept, including: the title carries special characters as one argument, a standalone id on another row's branch is refused with exit 2 and no `gh` call, a failed read sends no PATCH for `footer` and `base`, non-ASCII text above the marker is kept byte for byte, and usage errors make no `gh` call
- [ ] `scripts/pr.sh` does not exist (a test fails if it does), `scripts/pr.py` runs under `python3` without its exec bit, and `pr.py`'s usage and error text name `pr.py` (a test over its stderr: `pr.py:` and `usage: pr.py`)
- [ ] `test_allow_coverage.py` passes: every prompt call of `pr` is allowed by a rule the allow script emits for `pr.py`, so a prompt still calling `pr.sh` fails it
- [ ] No file under `agents/`, `commands/`, `references/`, `pipelines/`, `docs/`, `README.md`, `templates/`, or `scripts/` (comments, docstrings, messages) names `pr.sh`; the frozen migration scripts are excluded
- [ ] `pr.py`'s module docstring is the old header with each `<name>.sh` changed to `<name>.py` and nothing else changed (review compares it to `git show <origin.commit>:scripts/pr.sh`)
- [ ] (respec 1) A `test_pr.py` test fails when `pr.json`'s `origin.commit` is not an ancestor of `HEAD`, when its tree lacks `scripts/pr.sh`, or when its tree still holds `scripts/next.sh` (a commit from before the `next` port). The test skips with a reason when the commit is missing locally and fails under `CI=true`. The test cannot pin the exact base tip, so the design leaves that part to review: a reviewer compares the commit with the PR's base.
- [ ] The tests that exercised `rebases.py`'s retarget through `pr` (`test_rebases.py`) and the stale-body and tech-lead-facing tests keep their assertions and pass; `test_load_budget.py`, `test_allow_coverage.py`, `commands.lint`, and the full acceptance suite pass
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the ticket said the base already held ENG-270's end state (`pr.sh` calling `next.py`), but ENG-270 is not integrated. That left the spelling of the `unsaved` line, and the dual-spelling pattern, without a fixed base. Only a reviewer checked `origin.commit`, and the order with ENG-273, ENG-277, and ENG-278 was not stated.
- Changed: Context and Scope 2 now describe ENG-270's end state. The `unsaved` pattern names `next.py` alone. A new test checks that `origin.commit` is an ancestor of `HEAD`, holds `pr.sh`, and holds no `next.sh`. Depends on adds ENG-273 and ENG-278, which edit the `rebases.py` docstring, the `stale-body` header, and `prs.md`. ENG-277 runs in parallel, as Scope 4 explains. The `allow.py` header example is gone, and `test_python_allow_rules_migration.py` is left alone.
- No branch work exists.

## Rework 1 - 2026-12-22 (review)
Source: reports/ENG-279-review-6.md; passed tips: none; bounced tip: 0cb70d558af139cbb4962dd4b74d2ce953306238

### Required fixes
- [ ] tests/acceptance/test_pr_model.py:403 - Add a `ModelFileTest` in the shape of `test_checkout_model.py:554`. It builds a `PrModel` on a fresh `Scratch` and calls `world()`, collects the argv of every model input, and asserts `{"title", "create", "body", "footer", "base"} <= {a[0] for a in argv.values() if a}` and `[] in argv.values()`. Record the break: delete the `footer` and `footer-without-marker` inputs, their transitions, and their `impossible` entries from `models/pr.json`, and the subset assertion fails, because the set drops from {title, create, body, footer, base, frob} to {title, create, body, base, frob}.
- [ ] tests/acceptance/test_pr.py:195 - In `test_the_stale_body_path_is_next_py_called_with_the_report_arguments`, assert the file at `path` reads `f"<!-- stale-body head: {SHA} -->\n## Summary\nhello\n"`. The stub never creates `path`, so the file is absent before the run. Record the break at `scripts/pr.py:238`: drop the head-line prefix, and the file reads `## Summary\nhello\n` instead.
