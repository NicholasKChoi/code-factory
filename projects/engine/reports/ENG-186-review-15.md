# ENG-186 review 15

- Branch `eng-186-enforce-context-cap-with-agent-hook`, tip `d2ed43d84ee9395d7dd43a16f1e0c547eea35331`, base `origin/main` (`5a52799`). Full review: review 9 ended NEEDS_SPEC, Re-spec 3 followed, and the branch was rebased, so there is no approved tip to diff from.
- Scratch: `worktrees/review-eng-186-enforce-context-cap-with-agent-hook` (removed after this report).

## Blocking findings

1. `commands/manage.md:261` - contract (text) - The new hook paragraph names the script as `${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh`. `tests/acceptance/test_allow_coverage.py` collects every `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` mention in `commands/`, and a mention with no interpreter must name a script that has an `allow.sh` rule or an `EXEMPT` entry. `agent-cap-guard.sh` has neither: `scripts/allow.sh` has no rule for it, and `EXEMPT` (`test_allow_coverage.py:27-30`) lists only `init-state.sh` and `allow.sh`. I ran the file's own `collect_calls` over the prompt dirs (I ran no test file). It returns `Call(name='agent-cap-guard.sh', interp=None, ...)`, which `problems()` reports as "mentioned with no rule and no exemption". So `AllowCoverageTest.test_every_prompt_call_is_allowed_or_exempt` (`:235`) fails at this tip. That breaks criterion 8 ("`commands.acceptance` pass[es]"), and CI's acceptance shard would go red. The implementer ran only the two test files it touched. Review 9 missed this too. - Direction: name the script without the plugin path, the way manage.md already names `drive-loop.sh` and `ci-wait.sh`. Nobody calls the hook through Bash, so it needs no allow rule. Adding an `EXEMPT` entry would edit a pre-existing test, which Scope does not allow. Replace `A loop session also has a launch hook, \`${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh\`, that denies` with `A loop session also has a launch hook, \`agent-cap-guard.sh\`, that denies`. Fact kept: the hook's script name. The plugin path is the defect.

2. `scripts/agent-cap-guard.sh:3-4` - contract (text) - The header says "drive-loop.sh registers it for every pass session, so the Context cap checkpoints do not rest on the manager remembering them." The code does not make that true. The hook denies only the eight deny-set agents (`:40-43`). The `ticket-stage`, `batch-gate`, and `babysit` checkpoints, and any `gate` group of non-deny-set agents, still rest on the manager alone. The header's own "Deliberately not enforced" lines (`:15-18`) say so. A sentence the diff adds that the code contradicts is blocking. - Direction: replace the two lines `# a new unit of work once the drive-loop pass's context is over its cap. drive-loop.sh registers it` / `# for every pass session, so the Context cap checkpoints do not rest on the manager remembering them.` with `# a new unit of work once the drive-loop pass's context is over its cap. drive-loop.sh registers it` / `# for every pass session, so an over-cap launch of an agent it denies (below) does not rest on the` / `# manager remembering the Context cap checkpoints.` Facts kept: drive-loop.sh registers the hook; it registers it for every pass session; the hook relates to the Context cap checkpoints and the manager remembering them.

## Acceptance criteria

1. Regression test: deny table over the deny set, with and without the prefix; the reason names the context cap; the marker is written. **pass**. `test_agent_cap_guard.py:56-64` covers it. The base record (implementer-8) shows the deny rows failing at `:61` with rc 127, because the script is missing at the base. That is the deny assertion failing, not setup. The script is still absent at the new base `5a52799` (implementer-14, `git ls-tree`).
2. Ticket (both forms), suite, tech-lead, babysitter, rebase, research, and non-code-factory names are allowed; the test fails on deny-any-launch and on a ticket denial. **pass**. See `:66-71` and `ALWAYS_ALLOWED` (`:12-13`), which includes `ticket` and `code-factory:ticket`. Both breaks are recorded in implementer-14: `*) exit 0` becomes `*) ;;`, and `ticket` is added to the deny set. Each fails `:70`.
3. `pipelines/debug.md` CONFIRMED prose: branch delete, checkout remove, and the RCA `Ticket` line now come before the spec-gate launch. **pass**. See `pipelines/debug.md:28-35`: "Before the spec-gate launch, delete the diagnostic branch ... and write the ticket path into the RCA's `Ticket` line ... then spec-gate as usual." The record quotes the base prose at `5a52799`, which launches spec-gate first, so the base prose does not already behave correctly. In the scenario, a denied spec-gate leaves the `draft` row, a `confirmed` RCA that carries its `Ticket` line, and no `debug/<id>` branch.
4. Below the cap allowed, cap off (0, unset, stream unset) allowed, exactly at the cap denied. **pass**. See `:73-83`.
5. Fail open on empty or non-JSON stdin, a payload without `tool_input` or `subagent_type`, an unreadable stream, and an invalid cap. **pass**. See `:91-112` and `agent-cap-guard.sh:30-38,45-46`.
6. Sub-agent events are not counted. **pass**. See `:85-87`. The measurement goes through `pass-context.sh`.
7. Every session gets a `--settings` JSON carrying the hook, also with no other plugin enabled, and it keeps `enabledPlugins`. **pass**. See `drive-loop.sh:244-250,269` and `test_drive_loop.py:1018-1020`.
8. Driver args carry no hook and keep their base value. **pass**. `driver_args` is still built from `settings_args` (`drive-loop.sh:251-252`). `want` is unchanged, and only `:1761` changed. A hook leaking into the driver args fails the unchanged `want` assertion (implementer-8 and implementer-14 records).
9. Only the named existing assertions were edited; `commands.lint` and `commands.acceptance` pass. **fail**. The edits are within the rule, and lint passes (I ran it; shellcheck was present and clean). But `test_allow_coverage.py:235` fails on the new manage.md mention (finding 1).
10. Docs say the launch hook backs the checkpoints; the manage.md paragraph and the header say the hook may deny where the manager makes no check and that ticket launches are not denied. **pass for the criterion's named statements**. See `commands/manage.md:261-267`, `docs/guide.md:470-472`, and `agent-cap-guard.sh:7-18`. Neither claims the checkpoint rules are unaffected. The separate overclaim at `agent-cap-guard.sh:3-4` is finding 2.
11. No INVARIANTS.md regressions. **pass**. See below.

## Invariants touched

- Rules agree across agents: holds. manage.md, the hook header, debug.md, and guide.md agree on the deny set, on ticket not being denied, and on denial at no-check points. pass-context.sh and `manage.md:1342` still describe the cap stop in checkpoint terms (see notes).
- Merging stays gated: holds. No `gh pr` call is added.
- Plugin paths stay portable: holds. drive-loop builds the hook command from `realpath`'d `$plugin_root` with `shlex.quote`. The fix for finding 1 names a script without a path, which the invariant allows (it forbids absolute paths).
- State upgrades are never skipped: not touched.

## Other checks

- Spec checklist: Key surfaces are unchanged. Nothing from Out of scope is implemented (`run-pass.py`, `pass-context.sh`, and the driver are untouched). No invented constants. No `gh pr` call.
- Bug type: the fix lands at the RCA's cause, that the checkpoints had no code counterpart. The prose-only part has its scenario record.
- Mutation record: I ran `mutation-items.sh` over `origin/main`. It printed `at d2ed43d... 5a37328f0108ecd9`, which equals the hash in implementer-14, so the record is not stale. No acceptance-test report exists. Every printed item has a row whose failing line is the item's own: `cap_guard` :56-:64, :66-:71, :73-:75, :77-:83, :85/:87, :91-:112, and `drive_loop` :1019, :1020, :1761. The subTest loops continue after a failure, so the `:71` and `:83` breaks reach their marker assertions. The helper assertions `:46/:49/:51` have rows in implementer-8: exit 3 on allow, exit 2 on the final exit, `deny` changed to `ask`. Their break sites and helper lines are unchanged since then.
- Pre-existing test edits: `SessionLaunchTest` `--settings` pins, the `PLUGIN_LIST_CASES` comment, and the driver-args comparison. All three are within Scope's Tests bullet.
- Doc claims: the drive-loop header (session flags, Pass driver paragraph), the guard header (stdin, stdout, exit always 0, deny set, not-enforced list), manage.md, guide.md, and debug.md all hold against the code, apart from finding 2.
- Conventions: the header follows `scripts/pass-context.sh:1-30`. `set -uo pipefail` without `-e` is deliberate, so the hook fails open. The test uses `ScratchCase` and subTest tables like `tests/acceptance/test_lock.py`, and imports `CAP`, `OLD_MARKER`, `top`, and `sub_agent` from `test_pass_context.py`.
- Correctness: every path in the guard exits 0. A `pass-context.sh` exit 1 or 2 leaves `out` empty, so the hook allows. A non-string or missing `subagent_type` allows. `${settings_args[1]:-}` is safe under `set -u`. Under drive-loop's `set -e`, a python failure in `session_settings` stops the loop before any session; its input is JSON that drive-loop itself generated. No processes or resources leak.
- Hygiene: no ticket ids or process history in code, comments, or commit messages.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.
- Review bot: REPO.md has no `reviewBot` block, so this step was skipped.
- Review checklist: ran Every diff (no REPO.md field change, so no migration is needed; `${CLAUDE_PLUGIN_ROOT}` is used; rules agree), Engine prompts (the hook runs headless from `--settings` and needs no Bash permission), and Scripts (the usage header matches; the script has no args, no git, and no destructive step; bash and python3 come from the same PATH drive-loop already relies on under systemd).

## Bot reconciliation

None (no review bot configured).

## Non-blocking notes

- `commands/manage.md:1342` defines **Context cap** as "the pass ended at a context cap checkpoint over the cap". A hook denial can now end a pass at a routing point that is not a checkpoint. A follow-up could say "at a checkpoint or a hook denial".
- `scripts/pass-context.sh:12-18` still calls "between an agent's return and its routing" a point "where ending the pass is unsafe". The hook now ends passes there for the deny set, on the respec's rule that those denials leave resumable state. The ticket puts `pass-context.sh` out of scope, so a backlog item could reword it.
- `docs/guide.md:470-472`, "denies the launch of an agent that starts a new unit of work (implementer, review, and the like)", reads broader than the deny set: ticket, suite, and babysitter also start units. It names only deny-set agents, so the criterion holds.
- `drive-loop.sh:248`: the matcher is `Agent` only. On a CLI that still names the tool `Task`, the hook never fires (this is the ticket's unverified assumption). `Agent|Task` would cover both.
- `tests/acceptance/test_drive_loop.py:986`: `session_hooks()` builds `"bash " + guard` without `shlex.quote`, unlike production. It can fail spuriously on an odd plugin path, but it cannot pass falsely.
- `docs/guide.md` script table (`LOOP` row) does not list `agent-cap-guard.sh`.
- implementer-14 records the helper items `:46/:49/:51` as a note, not as rows. The rows are in implementer-8.

## Coverage

Files reviewed: `scripts/agent-cap-guard.sh`, `scripts/drive-loop.sh` (diff plus the settings, `run_claude`, and cap-result code), `commands/manage.md` (Context cap checkpoints, Question board, debug checkout rule, Final summary), `pipelines/debug.md`, `docs/guide.md`, `tests/acceptance/test_agent_cap_guard.py`, and `tests/acceptance/test_drive_loop.py` (diff). Context read: `scripts/pass-context.sh` header, `scripts/allow.sh` rules, `tests/acceptance/test_allow_coverage.py`, and implementer reports 8, 10, 11, and 14. Not done: the full `commands.acceptance` run (acceptance-test's). I confirmed finding 1 from the test module's own collector without running any test file. Live Claude Code hook behavior (the ticket's unverified assumptions) is also not verified.

## Required fixes

- [ ] commands/manage.md:261 - (text) Replace `A loop session also has a launch hook, \`${CLAUDE_PLUGIN_ROOT}/scripts/agent-cap-guard.sh\`, that denies` with `A loop session also has a launch hook, \`agent-cap-guard.sh\`, that denies` (keeps the script name; fixes `test_allow_coverage.py:235`, which fails on a plugin-path mention with no allow rule or exemption).
- [ ] scripts/agent-cap-guard.sh:3-4 - (text) Replace the lines `# a new unit of work once the drive-loop pass's context is over its cap. drive-loop.sh registers it` and `# for every pass session, so the Context cap checkpoints do not rest on the manager remembering them.` with these three lines:
  `# a new unit of work once the drive-loop pass's context is over its cap. drive-loop.sh registers it`
  `# for every pass session, so an over-cap launch of an agent it denies (below) does not rest on the`
  `# manager remembering the Context cap checkpoints.`

## Verdict
verdict: REQUEST_CHANGES
tip: d2ed43d84ee9395d7dd43a16f1e0c547eea35331
text-only: yes
