# ENG-277: Port merge-message.sh to merge-message.py

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M7
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths include scripts/**; the script only reads a PR and writes a message file, and calls no `gh pr create`, `ready`, or `merge`); Rules agree across agents (Paths include commands/**; the manage.md and upgrade.md statements of the script name change together); Plugin paths stay portable (the prompt call line keeps `${CLAUDE_PLUGIN_ROOT}`)
- **Unverified assumptions**: `git archive <commit> scripts` extracted outside the live plugin root runs the `.sh` at `origin.commit` (a base after ENG-270) with its siblings `next.py` and `mdtable.py` found through the script's own directory (`dirname "${BASH_SOURCE[0]}"`), not the live root; `gh pr view --json title,body` prints one JSON object on stdout, and the fake `gh` the tests put on `PATH` stands in for it
- **LOC estimate**: 200 (`scripts/merge-message.py`: the argument checks, `clean`, the `gh pr view` call, the existing embedded Python body builder as the module body, and the `next` call through `script_cmd`; the model JSON, tests, and prompt edits excluded)
- **Depends on**: ENG-264, ENG-266, ENG-268, ENG-270
- **On merge**: none
- **Source**: `design/M7.md` Behavior rules "port of `<name>`", Contracts "Script names in other scripts' output", criteria M7.1, M7.2, M7.6; `plans/M7.md` row N

## Context

M7 turns every `scripts/*.sh` into a stdlib-only `.py` pinned by a state-machine model. `merge-message.sh` prepares the commit message of an Auto-merge `gh pr merge` call and removes it afterwards: it reads one PR and the project's graph and ticket files, writes a body file at the path `next report pr-<n> merge-body` prints, and has one shell caller (`merge.sh`) plus two prompt calls. About 200 of its lines are already a Python heredoc that becomes the module body. The base is after ENG-270 (a Depends-on task): the `.sh` already runs the counter call as `python3 "<dir>/next.py"`, its header and both counter-call failure texts already name `next.py`, and `test_merge_message.py`'s `full_device_body` already writes a `next.py` stub. This port carries those forms over and renames nothing that names `next`.

## Scope

The design's port recipe and Behavior rules own the format and order; names are used exactly. A port never fixes behavior: where the model exposes a quirk of the `.sh`, the port keeps it and the quirk goes to the report as a follow-up for BACKLOG.md.

1. New files `tests/acceptance/models/merge-message.json` and `tests/acceptance/test_merge_message_model.py` (a `ModelCase` subclass). Written first and passing on the live `.sh`. `origin.path` is `scripts/merge-message.sh`; `origin.commit` is this PR's base tip. `kind` is `one-shot`. Split the argument space into inputs and the world into states as the script's header suggests (a `prepare` for each method, `clean`, usage errors). Every exit code the header documents (0, 1, 2) and every distinct step name the script's `fail` calls pass (in the shell part and in the embedded Python body), plus `clean`'s removal failure, appears in a transition. Examples of step names at the base: `PR read`, `title check`, `project profile read`, `task graph read`, `graph row lookup`, `ticket read`, `merge risk read`, `body build`, `counter call`, `write`; the rule is every name the base `.sh` passes. Usage text in a pattern is written with `{script}`.
2. `scripts/merge-message.py` (new file, `#!/usr/bin/env python3`, stdlib only). The module docstring is the old header with `merge-message.sh` changed to `merge-message.py`. Arguments, stdout and stderr lines, exit codes, and the files read and written are unchanged. Where `merge-message.sh` is today:
   - `prepare` and `clean` argument checks, the usage text, and exit 2 (the usage text of the new `merge-message.py` names `merge-message.py`);
   - `prepare` with `rebase` exits 0 with no `gh` call, file, or output;
   - the `gh pr view <pr> --repo <repo> --json title,body` call (its stderr is not captured, as today), then the embedded body builder as the module body, importing `mdtable` from the script's own directory. An unexpected failure inside it still ends as the one `#<pr>: body build failed: ...` line with exit 1;
   - the body file path comes from a subprocess of the `next` script built with `plugin.script_cmd` (`report`, `pr-<pr>`, `merge-body` as today), never a hard-coded path to a `next` file. The call's stderr is not captured and its exit code and printed path are judged as today. The two counter-call failure texts are ported as the base `.sh` prints them (`next.py exited <code>`, `next.py printed no path`), and the model's patterns for them name `next.py` only;
   - `clean` removes only `reports/pr-<pr>-merge-body-<k>.md` files whose name matches exactly, and reports a file it could not remove.
3. Switch every caller (search `commands/`, `references/`, `agents/`, `pipelines/`, `docs/`, template comments, `scripts/`, `tests/`, `README.md`, and `CLAUDE.md` for `merge-message`; migrations stay frozen):
   - `commands/manage.md`: the Auto-merge statement that names `merge-message.sh prepare`, and the reconcile `integrated` row's `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" clean ...` call, which becomes `python3 ".../merge-message.py"`;
   - `commands/upgrade.md`: the one statement that names `merge-message.sh`, the `merge-message.sh` entry of the "What each missing rule costs" list, which names `merge-message.py` (the new file, item 2). The Permissions check's other mentions (the `maxMergeRisk` lookup skip and the "only `checks-evidence` or `merge-message` rules prints plain `allow.py`" sentence) name the script without an extension and stay as they are;
   - `scripts/merge.sh`, its two call lines (`clean` in `clean()`, `prepare`), its docstring lines that name `merge-message.sh`, and the fallback texts `merge-message.sh clean failed` and `merge-message.sh prepare exited <code>`, which name `merge-message.py` (the new file, item 2). A search for a parser of those texts found none (`test_merge.py` pins the `declined #12 merge-failed: #12: PR read failed` form, which does not change); the implementer repeats the search and makes any reader found accept both names;
   - `tests/acceptance/test_merge_message.py`: the script path, the file copy in `full_device_body` (it copies the `.py` and gains `plugin.py`, which `script_cmd` needs; the `next.py` stub ENG-270 wrote stays), the header test (reads the `.py`'s docstring, with the same asserted substrings), and `MergeMessageAllowTest` (the rule is the `python3` form from `scripts/allow.py`). Any other test, in any file, that names `merge-message.sh` gets the new name; a test that does not name it keeps its assertions.
4. Delete `scripts/merge-message.sh`.

`commands/manage.md` is under `test_load_budget.py` byte caps; the edit adds a few bytes, so run that test and `test_allow_coverage.py`.

**Out of scope:** `migrations/*.sh` and `migrations/*.md`; `scripts/allow.*` (the allow table already emits both forms); `merge.sh`'s own port; any change to the message's content, the Source and Pipeline rules, or the `gh` calls; porting `next`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The model `merge-message.json` loads, and its test passes for both the `sh` and `py` impls: with `scripts/merge-message.sh` deleted, the `sh` impl runs the original from history at `origin.commit`. `origin.commit` is this PR's base tip
- [ ] (respec 1) Every exit code in the header, every distinct step name the base `.sh` passes to its `fail` calls, and `clean`'s removal failure is covered by a model transition, so the checker's exit coverage fails when one is dropped
- [ ] `prepare` for `squash` and `merge` prints `subject:` and `body-file:` and writes a body file with the Summary, `Source`, `Merge risk`, `Pipeline`, and trailer lines as the header states, with no `\r` in the file; `rebase` makes no `gh` call and writes nothing; `clean` removes only the matching merge-body files of that PR. Every existing `test_merge_message.py` case runs against `merge-message.py` with its assertions unchanged, except where an assertion names the `.sh`
- [ ] A usage error (wrong argument count, a non-numeric PR, an unknown subcommand or method, a missing project dir, a trailer with a line break) exits 2 with a stderr message that names `merge-message.py`, makes no `gh` call, and writes no file
- [ ] The body file path is the one the `next` script prints: with a `next` stub in a copied scripts directory (copy holds `plugin.py` and `mdtable.py`) that prints a chosen path, the body lands at that path; a failing stub produces one stdout line `#<pr>: counter call failed: ...` naming `next.py` and its exit code, exit 1, and no body file; a stub that prints nothing produces the `counter call failed` line naming `next.py` too, and the model's patterns for both lines accept `next.py` only (respec 1)
- [ ] A body file that opens but cannot be written (the existing `/dev/full` case) ends as one `#<pr>: write failed: ...` line, exit 1, with the file removed
- [ ] `merge.sh` run through its existing tests prepares and cleans through `merge-message.py`: its `clean` and `prepare` calls reach the `.py`, and the fallback text for a `prepare` that fails with no output names `merge-message.py` and the exit code
- [ ] `commands/manage.md` and `commands/upgrade.md` contain no remaining `merge-message.sh`, and `manage.md`'s Auto-merge and reconcile statements call `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.py"` (review reads the prompts)
- [ ] `scripts/merge-message.sh` is gone: a test that asks `plugin.script_cmd("merge-message")` gets the `.py`, and `allow.py --print` lists the `python3` rule for `merge-message.py` and no `bash` rule for it
- [ ] `test_modelcheck.py`'s missing-model check passes for `merge-message` now that its `.sh` is gone, `test_allow_coverage.py` and `test_load_budget.py` pass, and `commands.lint` is clean
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-22

- Underspecified: the ticket read `merge-message.sh` before ENG-270, so it re-did ENG-270's `next.py` rename with a both-names hedge; it listed `upgrade.md` sentences that do not name `merge-message.sh` and an `allow.sh` mention that does not exist; it listed the `fail` steps by hand and missed `graph row lookup`.
- Changed: the base is stated as after ENG-270, and the counter-call texts are ported as-is with `next.py`-only patterns. The `upgrade.md` edit is the one cost-list entry. Step coverage is a rule over the base's `fail` calls. `merge-message.py` is marked new where Scope first names it.
- No branch work exists.
