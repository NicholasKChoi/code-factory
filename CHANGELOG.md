# Changelog

## Unreleased

- The milestone discovery scanner lists the product's surfaces a person uses directly (from CONTEXT.md Component model and the PROJECT.md purposes; at most 3) and maps the field and gaps for each, so a secondary surface such as a chat bot is no longer lost under the product's main framing. The first surface keeps the old budget (about 10 searches, 40 tool calls); each other one gets about 4 searches and 15 tool calls. An item on a secondary surface is `high` only when it cites a comparable product and a named friction in this product.
- The prompt-footer label (`hooks/register.ts`) reads `◇ factory: disconnected` when no manager of the repo runs and no question bot process runs (`question-bot.sh status` says `not running`); `◇ factory: idle` now means the bot runs and no manager does. A failed bot check keeps `idle`.
- The manager's Rework and Re-spec `ticket-lint.py` calls in `commands/manage.md` quote the script path (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" <ticket>`), the Plugin script calls shape the spec-check call already used.
- `pr.sh footer <host/owner/repo> <pr> <marker> <footer-file>` rewrites a PR's stack footer: it reads the body, keeps everything above the first `<!-- <marker> -->` (matched as plain text), replaces from there to the end with the footer file (appended when the marker is absent), checks the new body still begins with the old text, and PATCHes it. A failed read sends nothing and prints `failed:`; an empty or marker-less footer file exits 2 with no `gh` call. The rebase agent's Bookkeeping footer step calls it instead of splicing the body by hand, which had replaced a whole PR body with the footer alone.
- `ticket-lint.py --spec` warns (`review-only`) on an acceptance criterion that says a reviewer reading proves it ("checked by review", "review confirms/checks/reads", "reviewer confirms/checks/reads", "by reading the diff", "by reading the code"); the exit code is unchanged. The ticket agent's Write rules now say a criterion on runnable code is proven by a test, the build, the typecheck, or lint, never by a reviewer reading the diff, and that a claim of absent code becomes a behavior with a test that fails when the code is present; a criterion on text no test can run (a prompt, a doc, a template, a prose-only Bug's prose) keeps its review-checked form. Spec-gate item 2 (Testable criteria) takes the same rule and carve-out, so a criterion on runnable code met only by a reviewer reading is a gap at every risk.
- The ticket agent no longer writes a Chore whose Scope would change owner-visible output, a message, or a pre-existing test assertion; it reports the mismatch with the Type it should be (Bug or Feature). Spec-gate item 13 flags such a Chore as a gap naming the correct Type, left unmarked so it is not `mechanical`. Review's Chore check stays as the backstop.
- A Chore whose Scope would change owner-visible output, a message, owner-visible script output, or a pre-existing test assertion is no longer written as a Chore. The ticket agent retypes it: Bug for a standalone ticket that corrects wrong behavior, Feature for a milestone ticket. A standalone ticket that adds new behavior is reported as needing a design decision on a new launch, and on a re-spec gets an `owner` Open question and keeps its Type until answered. Spec-gate item 13 flags such a Chore as a gap naming the Type (`owner` for the new-behavior standalone case, otherwise unmarked, so never `mechanical`). The standalone pipeline and the Re-spec route decide "Bug ticket" from the Type in the ticket file, so a retyped Bug gets its proposed docs item filed. Review's Chore check stays as the backstop.
- New `scripts/mutation-items.sh <checkout> <base>` prints one `file:line kind text` line per test, table row, or assertion the checkout adds or changes against the base (kind `test`, `row`, or `assertion`; JS/TS, Python, Go, and shell test files; untracked test files read in full; a moved or re-indented line is not an item; an unrecognized file under a test directory is named on stderr). The implementer's mutation record is now a table with one row per printed item (plus claimed cases) naming the break and the failing assertion's `file:line`, in place of one entry per break, and review checks that table against the script's output. `allow.sh` adds a rule for the script, so owners re-run `allow.sh`.
- New `scripts/mutation-items.sh <checkout> <base>` prints one `file:line kind text` line per test, table row, or assertion the checkout adds or changes since its merge-base with the base (kind `test`, `row`, or `assertion`; JS/TS, Python, Go, and shell test files; untracked test files read in full; a moved or re-indented line, or a line inside a Python triple-quoted string or JS/TS template literal, is not an item; an unrecognized file under a test directory is named on stderr). The implementer's mutation record is now a table with one row per printed item (plus claimed cases) naming the break and the failing assertion's `file:line`, in place of one entry per break, and review checks that table against the script's output. `allow.sh` adds a rule for the script, so owners re-run `allow.sh`.
- Agents put scratch files in a subdirectory of the scratchpad directory named for the agent and the ticket, batch, or PR id (`implementer-<id>`), created before use, never at the scratchpad root or by a bare relative path, so parallel agents on different tickets no longer overwrite each other's files. `agents/suite.md` logs to `<scratchpad>/suite-<batch>/unit.log` and `agents/research.md` uses a `research-<id>` subdirectory.

- `run-pass.py` no longer takes its lock under `CLAUDE_CODE_SESSION_ID`. The owner is `CODE_FACTORY_LOCK_OWNER` when set, else `run-pass-<pid>` (exported), so a pass run by hand inside a managing session is refused with `lock held` instead of sharing that session's lock and releasing it at exit.
- Spec-gate, ticket, implementer, docs, review, acceptance-test, suite, and tech-lead now end every report with a `## Verdict` block: `verdict: <WORD>`, then one `<key>: <value>` line per key, with the words and keys each agent's Report section names (`common.md` Reports states the rules once). A REQUEST_CHANGES review, an IMPL_DEFECT acceptance-test, and a suite FAIL with a stale-test or impl-defect task write `## Required fixes` above the block (`- [ ] <file:line> - <fix>` items, the suite's grouped under `### <task id>`, with `criterion: <n>:` or `criterion: new:` lines for a changed criterion); a NEEDS_SPEC or SPEC_GAP report writes `## Spec gaps` instead, each gap tagged `[owner]`, `[mechanical]`, or untagged. Each of these agents checks its report with `verdict.py` before returning and fixes it until the call exits 0. The manager routes on the block, copies a review, acceptance-test, or suite bounce's Required fixes verbatim into the Rework (a suite FAIL only that task's group), applies its `criterion:` lines, and reruns once a report from one of the eight that `verdict.py` rejects, as for a missing report. The verdicts `REQUEST CHANGES` and `NEEDS HUMAN REVIEW` are renamed `REQUEST_CHANGES` and `NEEDS_HUMAN_REVIEW`.
- Spec-gate, ticket, implementer, docs, review, acceptance-test, suite, and tech-lead now end every report with a `## Verdict` block: `verdict: <WORD>`, then one `<key>: <value>` line per key, with the words and keys each agent's Report section names (`common.md` Reports states the rules once). A REQUEST_CHANGES review, an IMPL_DEFECT acceptance-test, and a suite FAIL with a stale-test or impl-defect task write `## Required fixes` above the block (`- [ ] <file:line> - <fix>` items, the suite's grouped under `### <task id>` and each task's one `fail:` line carrying its highest class in the order spec-gap, impl-defect, stale-test, environmental, with `criterion: <n>:` or `criterion: new:` lines for a changed criterion); a NEEDS_SPEC or SPEC_GAP report writes `## Spec gaps` instead, each gap tagged `[owner]`, `[mechanical]`, or untagged. Each of these agents checks its report with `verdict.py` before returning and fixes it until the call exits 0. The manager routes on the block, copies a review, acceptance-test, or suite bounce's Required fixes verbatim into the Rework (a suite FAIL only that task's group), applies its `criterion:` lines, and reruns once a report from one of the eight that `verdict.py` rejects, as for a missing report. The verdicts `REQUEST CHANGES` and `NEEDS HUMAN REVIEW` are renamed `REQUEST_CHANGES` and `NEEDS_HUMAN_REVIEW`.
- Drive logs and the manager's run log are named with seconds (`drive-YYYYMMDD-HHMMSS.md`, `run-YYYYMMDD-HHMMSS.md`) and created with a no-clobber redirect, so two sessions that start in the same minute no longer interleave in one file. When the name is taken, `drive-loop.sh` adds a two-digit counter suffix (`_01` to `_99`, sorting after the plain name and before the next second's; it exits 1 past `_99`), and the run log uses the same suffix. `control.py` (`Last drive:`) and `drive-cost.py` (the date window) accept the seconds form and the suffix as well as the older minute-resolution names.
- `drive-cost.py` reads the drive log's `agent: <agent> <id> session=<sid> cost=<usd> model=<m>` lines. An agent session with a transcript is charged to its `<agent>` row (not `manager`, and one run of that agent) and to ticket `<id>` when that matches `idPrefix`-number, else to `-`; without a transcript its logged cost goes to `unattributed` as for any session; its subagents keep their own type and tickets, and `agent:` lines are not passes. A pass line with `session=driver` adds no session, no `manager` run or cost, and no `logged` cost (the `agent:` lines carry it), but still counts as a pass. An id on several lines is one session whose logged cost is the sum of their `cost=` fields, charged to the first `agent:` line.
- A drive loop started from a session whose Bash tool runs in the OS sandbox can now reach the model API. `allow.sh` gains an opt-in `--with-network` flag that merges eight hosts into `sandbox.network.allowedDomains` of the settings file it writes: `api.anthropic.com`, `api.github.com`, `github.com`, `platform.claude.com`, `http-intake.logs.us5.datadoghq.com`, `browser-intake-us5-datadoghq.com`, `claude.ai`, and `mcp-proxy.anthropic.com`. It keeps existing entries, adds no duplicate, prints a separate `added N domain(s)` line, and exits 1 writing nothing when `sandbox`, `sandbox.network`, or `sandbox.network.allowedDomains` has the wrong type. The hosts apply to every sandboxed command, and the Datadog and GitHub hosts are routes data could leave through, so the flag is off by default. `drive-loop.sh` now stops after one failed pass whose final result text holds `ERR_PROXY_TUNNEL`, with a stop line naming `allow.sh --with-network`, instead of retrying it and reporting a generic pass failure.
- New `PROJECT.md` field `designQuestions` (`board` default, or `chat`). With `chat`, milestone stages `0 criteria` through `2b design questions` ask the owner in the terminal instead of on the question board, and a drive stops before them (terminal phase **design**) with a handoff to run `manage milestone <id>` interactively. In those stages the session writes the design itself (agents/designer.md as its instructions, `Explore` agents for broad code reading) instead of launching the designer agent, so it asks the owner when a question comes up rather than guessing. Migration 011 adds `designQuestions: board` to each project; `stateVersion` is 11.
- New `scripts/verdict.py <agent> <report>` parses the fixed `## Verdict` block a gate report ends with, its `## Required fixes` items (task group, done state, `criterion:` lines) and `## Spec gaps` items (owner or mechanical tag), and checks each agent's cross-field rules; it exits 0 with `key=value` lines, or 3 with the broken rule. Fenced code is never read as a heading. `allow.sh` always allows it, and init and upgrade look up its rule. Nothing calls it yet (M4).
- New `scripts/verdict.py <agent> <report>` parses the fixed `## Verdict` block a gate report ends with, its `## Required fixes` items (task group, done state, `criterion:` lines) and `## Spec gaps` items (owner or mechanical tag), and checks each agent's cross-field rules; it exits 0 with `key=value` lines, or 3 with the broken rule. Fenced code is never read as a heading. `allow.sh` always allows it, init lists it in the base rule group, and upgrade looks up its rule. Nothing calls it yet (M4).
- New `scripts/run-pass.py <PROJECT_DIR> [--max-parallel N] [--dry-run]` runs one `run` pass with no manager model session: a prescan that hands off anything off the fast path (exit 10, nothing changed), then spec check, implementer, review and acceptance-test, each agent a headless `claude -p --agent` session whose verdict comes from `verdict.py`. It sets graph rows, writes Rework sections from the gate's Required fixes (with `Source:` and the delta tips), and writes `reports/driver-handoff.md` for every return it does not route. Nothing calls it yet.
- `scripts/run-pass.py` names its run log `run-YYYYMMDD-HHMMSS.md` (seconds) and creates it no-clobber, so two passes that start in the same minute no longer append into one log. When the name is taken it adds a two-digit counter suffix (`_01` to `_99`, sorting after the plain name and before the next second's), the rule `commands/manage.md` Run log states; past `_99` the pass fails as a driver error before its first change and overwrites nothing.
- `scripts/run-pass.py` now runs the Batch gate for a one-task batch: one `tested` row with no PR, its dependencies `integrated`, and `simplify: none` from `batch-risk.sh`. It runs suite on the row's tip, then tech-lead (never rerun, since it may already have pushed), checks the opened PR is an open draft at that tip, records `openPRs.<n>.headSha`, sets the row `in_review`, syncs the task checkout, and with `babysit` waits on CI in the foreground for at most `CODE_FACTORY_DRIVER_CI_TIMEOUT` seconds (default 3600). A suite failure writes the Rework, `needs_spec`, or a handoff item; every other `tested` set, a red CI, and Auto-merge go to the handoff. It never un-drafts or merges.
- A ticket's size limit is now about complexity, not a hard line count. `ticket-lint.py --spec` warns above 400 business-logic lines and errors only above 800; spec-gate, the ticket agent, and the planner accept up to ~800 lines when the LOC estimate says why the work is one unit a split would tear (one state machine, one contract).
- `question-bot.sh start --only <QUESTIONS.md>` runs the bot for that one board without touching the registry, so an owner no longer has to `forget` other projects and re-register them; a plain `start` goes back to every registered board. It combines with `--respect-manual`, and exits 1 naming `uninstall-service` while the systemd unit is installed, since the unit serves the registry.
- `question-bot.sh start --only <QUESTIONS.md>` runs the bot for that one board without touching the registry, so an owner no longer has to `forget` other projects and re-register them; a plain `start` goes back to every registered board. It combines with `--respect-manual`, and exits 1 naming `uninstall-service` while the systemd unit is installed, since the unit serves the registry. The `--only` run lasts while that bot runs: a manager pass, `drive`, or `file` (`start --respect-manual <board>`) leaves the bot alone, registering the board and printing a `skipped:` line for another board, until a plain `start`, `forget`, `stop`, or `install-service` ends the run.
- `drive-loop.sh` no longer lets a `claude` session inherit the loop's lock descriptor. A process a session left running (a background command, a server) used to keep `drive-<key>.lock` after the loop ended, so the next start, including the queued-answer restart, failed with "loop already running" or queued a pass nobody ran; `run_claude` now closes the descriptor for the discovery session and every pass.
- `question-bot.sh` no longer fails to find a live bot's pid intermittently, which made `stop` send no signal and report that the bot runs outside the session's view. `bot_pid`, the `required: yes` check in `state-version.sh`, and the `unattended: no` check in `upgrade-plan.sh` piped a command into `grep -q`, which under `pipefail` reported failure when the producer died of SIGPIPE after the match; each now tests the text without a pipe, so a required migration is no longer reported optional and a migration that needs the owner is no longer let through.
- The question bot no longer checks hourly for due discovery scanners and starts no drive for one. Discovery runs at each drive-loop start, so a new issue is picked up at the next loop start; the bot still starts loops at boot, on an answer, and for a drive request.
- Every ticket, of any risk, now lists every site of the tests, docs, and rule statements its change affects in
  Scope (the searches behind spec-gate items 2, 11 and 17), and a re-spec searches the whole pattern a finding names
  one site of. Spec-gate names every missing site in one report and marks a gap `mechanical` when its fix is only a
  site, a criterion for a case Scope states, or a wording correction; the ticket agent applies such a gap without
  re-exploring, and a re-spec launch of only decided answers, design changes, test cases, and `mechanical` gaps
  runs on `sonnet`, any other on `opus`.
- An open standalone or docs PR that fell behind or conflicts with the base branch is now rebased by
  `rebase.sh`, not sent to an implementer rework that has no pusher. `rebase.sh` gains a fork form,
  `rebase.sh <project-dir> <parent> fork --expect <tip> <child>`: `fork` resolves to the merge base of
  `origin/<parent>` and `origin/<child>` after the script's fetch, and before any push the script
  refuses (exit 4) a child whose origin tip is not `<tip>`, whose PR does not read `mergeStateStatus`
  `DIRTY` or `BEHIND`, or whose single `TASK-GRAPH.md` row is not `milestone` `none` and `in_review`.
  The manager's reconcile reads `mergeStateStatus` in its batched PR read when the base moved, holds
  `lastBaseSha` when such a PR reads `UNKNOWN` so the next pass reads it again, and runs a new Behind
  PRs step that syncs the task checkout, takes its tip as `--expect`, and calls the fork form; a
  non-zero exit goes to Needs you and launches no agent. A `(rebase)` rework on a branch with an open
  PR is now only a commit on top of `origin/<branch>`. `checkout.sh task` resets a checkout with no
  commit since its last fetch onto a rewritten `origin/<branch>` instead of stopping at the replay
  guard, so a task checkout takes a tip `rebase.sh` or the rebase agent pushed.
- `/code-factory:drive` and `/code-factory:file` now pass `--respect-manual` when they start the question bot, so a project with `questionBot: manual` starts nothing: the reply says the drive request waits for the owner's bot, and `file` still says the item is filed. `docs/guide.md` and the `questionBot` comment in `templates/PROJECT.md` now say no command starts the bot on a `manual` project.
- `/code-factory:drive` and `/code-factory:file` now pass `--respect-manual` when they start the question bot, so a project with `questionBot: manual` starts nothing: the reply says the drive request waits for the owner's bot, and `file` still says the item is filed. `docs/guide.md` and the `questionBot` comment in `templates/PROJECT.md` (and the comment migration 010 inserts) now say no command starts the bot on a `manual` project.
- The mutation check's before/after record is now `scripts/tree-record.sh <dir>`: the status listing plus one hash over the tracked diff and the contents of every untracked, non-ignored file, so a break in a new untracked file changes it. It exits non-zero with no hash line when the directory is not a git work tree or a git command fails, so two failed records no longer compare equal. `allow.sh` adds a rule for it; owners re-run `allow.sh`.
- `question-bot.sh start` no longer says "cannot reach" when a bot runs that does not match the start and the service is installed but not enabled, or the start runs inside the unit: it exits 1 and names the unit and the `systemctl --user restart` command.

- The allow-coverage test now checks every plugin-script call on a line, not only the first, so the `code-repo.sh`
  call nested in the `ticket-lint.py --spec "$(...)"` lines is covered. `allow.sh` adds a base rule for `code-repo.sh`;
  owners re-run `allow.sh` to get it (`/code-factory:upgrade` reports the missing rule).
- A call of an allow-listed plugin script is now one command in its own Bash call (`commands/manage.md`, Plugin script calls): no shell-variable shorthand (`$L`, `$G`, `$D`), assignment or command substitution around it or inside an argument, `cd`/env/`timeout` prefix, chaining, trailing exit-code `echo`, or `dangerouslyDisableSandbox`, since the allow rules match only that shape. Every example in the commands, agents, and pipelines follows it, and `ticket-lint.py` now takes the path `code-repo.sh` printed in a separate call. A denied allow-listed call now checks `permissions.allow` in `.claude/settings.local.json` and `~/.claude/settings.json` for the script's current rule first: with it absent the handoff gives the `allow.sh` command, with it present the handoff says the rule exists, names the denied call, and gives no `allow.sh` command. `/code-factory:upgrade`'s permissions check counts a rule only when it is the entry for the current plugin path, so a rule under an older path is reported missing.
- A call of an allow-listed plugin script is now one command in its own Bash call (`commands/manage.md`, Plugin script calls, pointed to from `references/common.md` Shell commands, whose `&&`-chain allowance no longer covers these calls): no shell-variable shorthand (`$L`, `$G`, `$D`), assignment or command substitution around it or inside an argument, `cd`/env/`timeout` prefix, chaining, trailing exit-code `echo`, or `dangerouslyDisableSandbox`, since the allow rules match only that shape. Every example in the commands, agents, and pipelines follows it, and `ticket-lint.py` now takes the path `code-repo.sh` printed in a separate call. A denied allow-listed call now checks `permissions.allow` in `.claude/settings.local.json` and `~/.claude/settings.json` for the script's current rule first: with it absent the handoff gives the `allow.sh` command, with it present (a missing or unreadable file counts as no rule) the handoff says the rule exists, names the denied call, gives no `allow.sh` command, and asks the owner to report the call or run it by hand. The flag list includes `--with-run`. `/code-factory:upgrade`'s permissions check counts a rule only when it is the entry for the current plugin path, so a rule under an older path is reported missing.
- `drive-loop.sh` now runs due discovery scanners once at loop start, before pass 1, in one
  `/code-factory:manage <slug> discover` session under the manager lock and a repo-level flock
  (`discovery-<key>.lock` in the per-user state dir, keyed by the factory dir); a loop that finds the
  flock held by another loop of the repo skips discovery. The session logs a `discovery:` line, adds
  its cost to the loop total, and does not count as a pass; a session that does not load the plugin
  stops the loop with exit 1. Its passes run `next.sh` with `CODE_FACTORY_DRIVE_PASS=1`, which skips
  the `discovery.sh due` rule, so a pass never picks `discover`. `next.sh lean` prints `pick: drained`
  only when no answered board item, open PR, or untagged backlog item with a free board slot remains
  (otherwise `pick: run` naming them), and a `--lean` loop starts no session on `drained`, as on
  `wait`. Both `next.sh` checks count a bullet as untagged only when no known tag is anywhere on it.
  `pass-context.sh` drops the `discovery` unit and the manager no longer checks the cap before a
  discovery scanner group.
- New `scripts/drive-cost.py <PROJECT_DIR> [--since] [--until] [--transcripts]` turns a window of drive logs
  and the session transcripts into a markdown cost report: cost per agent type and per ticket, split from
  each session's last `cost-state` record by weighted tokens across the session and its sub-agents, with
  logged cost for sessions without a transcript under `unattributed`. The retro runs it in a new Gather
  step 6 and adds `drive cost total`, `drive cost per ticket`, `manager share`, and `top 3 agent types by
  cost` rows to its Metrics, with a previous-window column; a failed call shows `-`.

- The Batch gate now decides its risk-keyed steps with `scripts/batch-risk.sh`: the batch risk is the
  highest member risk, tech-lead runs on `sonnet` for a `low` or `standard` batch and on `opus` only when a
  member is `high`, and simplify trims only `high` members (no simplify agent or proof check when there is
  none). An unknown risk word counts as `high`, and a failed or denied call treats every member as
  `high`. `allow.sh` adds the `batch-risk.sh` rule to the base group.
- New `scripts/pass-context.sh check <unit>` reads a drive-loop pass's live context (the last top-level
  assistant event's input and cache tokens in the pass stream) against the cap in
  `CODE_FACTORY_DRIVE_CONTEXT_CAP`, and on reaching it prints `over`, writes a `<stream>.cap` marker, and
  exits 3. It accepts only a fixed set of checkpoint units and has none for a point inside a Batch gate
  or a Rebases step. In a drive-loop session the manager runs it before each new unit of work and,
  over the cap, launches nothing more and ends the pass with the new terminal condition `context cap`.
  `allow.sh` adds base
  rules for `pass-context.sh` and `drive-cost.py`.
- In a drive pass, babysitting a PR no longer starts its CI wait as a background shell command, which `claude -p` kills when the pass ends its turn. Every start of the wait (first and restarts) runs `checks-evidence.sh` in the foreground at its default bound with a 6-minute Bash timeout: exit 0 records GREEN, 124 ends babysitting of that PR for the pass (a later open-PR pass re-checks it only when `autoMerge.maxMergeRisk` is set and `requireChecks` is true), and any other non-zero exit launches the babysitter. A denied `checks-evidence.sh` call logs an `issue:`, adds a handoff item with the plain `allow.sh` command, and ends babysitting for the pass. `/code-factory:upgrade` now looks up the `checks-evidence.sh` rule when `babysit` is true even with `maxMergeRisk` empty. The interactive path is unchanged.
- Research's board items now cite a repo line the agent confirmed at the fetched `origin/<baseBranch>` tip as a
  bare GitHub permalink (at most one or two per item, as a pointer the item does not depend on); every other
  citation, and the report's Sources, stay plain `path:line`.
- When a branch under an open PR stack moves, the manager now runs `scripts/rebase.sh` instead of launching
  the rebase agent: it checks the whole stack (PR bases, unlisted PRs, the old tip as the fork point) before
  any push, then replays, verifies, and force-pushes with lease each child bottom-up, stopping at the first
  failure with a distinct exit code for a conflict, a base mismatch, or any other failure. The rebase agent
  now runs only on a conflict or base mismatch, when the old head is unknown, and for PR bookkeeping after an
  auto-merge. `allow.sh --with-prs` adds the `rebase.sh` rule.
- `drive-loop.sh` runs each pass with `--strict-mcp-config`, an empty `--mcp-config`,
  `ENABLE_CLAUDEAI_MCP_SERVERS=false`, and every other enabled plugin disabled, cutting a headless
  session's starting context from about 42k to 27k tokens per model call, and logs an `issue:` line when
  the session's `init` event still lists another plugin (builtins aside) or an MCP server. It exports a
  context cap, `CODE_FACTORY_DRIVE_CONTEXT_CAP` (default `120000`, `0` off; a non-integer or another value
  below `100000` exits 2), and the stream path to each pass for `pass-context.sh`. A pass that ended at the cap gets a
  `cap:` line and counts as changed; two such passes in a row with no state change stop the loop with exit
  1, and a pass whose context passed the cap without stopping gets an `issue:` line. Each pass line gains
  `context=<peak>`, the largest top-level context in the pass.
- The implementer's and acceptance-test's mutation record is now keyed by break (file and symbol broken,
  the test, row, case, or assertion it was run against, the assertion that failed), and every test they
  add, and every row, case, or assertion they add or change, must match a failing break before they
  report. Review checks each such item in the implementer's tests against the implementer's reports and
  files a blocking `test` finding for one with no failing break.
- `question-bot.sh start` (and `forget` while boards remain) exits 4 with a `normal-shell:` line and the
  `systemctl --user restart` command when the systemd service is installed but this session cannot reach
  the user manager, instead of failing with exit 1 or starting a second, session-bound copy; the manager
  puts that command under Needs you instead of logging an `issue:`. New `PROJECT.md` field `questionBot`
  (`auto` or `manual`, migration 010 adds `auto`): with `manual` the manager's
  `start --respect-manual` registers and starts nothing.
- `drive-loop.sh` runs each pass with `--strict-mcp-config` and every other enabled plugin disabled, cutting a headless session's starting context from about 42k to 27k tokens per model call.
- A change that needs an exception to a rule stated in other files now has to design the exception out or
  move its decision into a tested script before writing a prose exception (ticket agent Write); spec-gate
  has a new all-risk item that flags an added exception clause that does neither nor edits every statement
  of the rule; and the Batch gate's simplify brief never deletes or merges a rule, exception, or pointer
  sentence in `agents/`, `commands/`, `pipelines/`, or `references/`.

- Implementer and acceptance-test now run mutation checks in a `mutate-<id>` scratch checkout of the task
  branch instead of breaking and undoing code in the task checkout. The scratch gets the task checkout's
  uncommitted state (deletions and renames included), its own dependency install, `codegen`, and
  `acceptanceSetup`, and each break is reset before the next. Reports give the task checkout's status
  listing and tracked-diff hash before and after. A failed `scratch` call or an unprovisionable scratch is
  `blocked` for the implementer and a BLOCKER for acceptance-test.
- Mutation checks now include the rejected alternative: when a criterion or test name states a choice (by
  name not time, whole text not substring), one break is a working implementation of the alternative, and the
  implementer and acceptance-test reports name it. On a Bug ticket one break reproduces the base's behavior.
- `scripts/ticket-lint.py` checks the `Invariants` field against INVARIANTS.md whatever its value, not only
  `none`: every entry whose `Paths:` match a Scope path must be named in the field (case-insensitive
  substring), and one run reports each missing entry. Older tickets are not edited.
- `commands/manage.md` now tells a drive pass to launch no agent in the background, where `claude -p`
  killed it after the pass ended its turn: every agent launches in the foreground, agents that may run
  in parallel together in one message. `scripts/drive-loop.sh` checks each pass's
  stream for an agent launched in the background with no completion notification (matched by
  `tool_use_id`) by the pass's result event, logs an `issue:` line with the count and the agents'
  descriptions, and on a successful pass treats it as changed, so the next pass runs at once instead
  of the pass counting as one that skipped a forced pick. Failed passes keep their retry and stop
  path, and the pass cap still bounds the loop.
- The ticket agent's existing-tests search and spec-gate's Check item 2 now also trigger when a change adds
  a member to a set (an `Allow` method, an exported key, an enum value): both search for the set's name and
  siblings, and a test that pins the whole set counts as depending on the change. Before, the search only
  covered things the change names, so tests pinning a whole set were missed.
- `RequestLoopTest` stops its request loop and waits for every drive it spawned before the test body ends, so
  `tearDown` no longer races a sweep or a detached drive over the temp dir (a rare `Directory not empty` in CI).
- `commands/manage.md` Re-spec route now tells the manager to file a Bug re-spec report's
  `## Proposed docs item` as `pipelines/standalone.md` `## ticket` says, for a SendMessage continuation
  and a relaunch alike. Before, only the standalone `ticket` stage said so, so a manager that followed
  just the Re-spec route after a gate bounce could skip the filing.
- `scripts/lock.sh wait <PROJECT_DIR> <mode> [timeout-seconds]` acquires the manager lock like
  `acquire`, but on a live holder retries until the holder releases or its lease lapses (default
  timeout 300 seconds, attempts every `CODE_FACTORY_LOCK_POLL` seconds, default 5). It prints
- `scripts/lock.sh acquire <PROJECT_DIR> <mode> --wait [timeout-seconds]` lets an interactive session
  wait for a running drive loop to hand over the manager lock. While the holder is a drive loop, it
  retries until the lock is released or its lease lapses (default timeout 3600 seconds, attempts every
  `CODE_FACTORY_LOCK_POLL` seconds, default 5, capped at half the lease), and keeps a yield request
  (`drive-<hash>.yield` in the state dir, live for one lease after its last write) that
  `drive-loop.sh` checks before each pass: the loop then ends with exit 0, releases the lock, and
  leaves a queued answer queued for its next start instead of restarting. Against an interactive
  holder, or from a drive pass, `--wait` prints `HELD` and exits 3 at once like `acquire`. It prints
  `ACQUIRED` (exit 0), or the last `HELD <holder>` line (exit 3) on timeout; any other `acquire` exit
  stops it with that code. Each attempt is a separate `lock.sh acquire` run, so nothing is held
  between attempts. `lock.sh yield-requested <PROJECT_DIR>` exits 0 when a live request exists, 3 when
  none does. `commands/manage.md` Manager lock now acquires with `--wait` in the background.

- `bot/run.py` treats an empty `XDG_STATE_HOME` as unset, like `board.state_dir` and the shell scripts.
  Before, an empty value made the bot write its thread files and `drive-loop.log` into a relative
  `code-factory` dir in its working directory while the heartbeat, drive requests, and locks used the
  per-user dir.

- `bot/board.py` now prints one line on stderr (`<command> failed: <error naming the path>`) and exits 1
  when a command hits an `OSError`, such as an unusable state dir for the lock or an unreadable board
  file, instead of a Python traceback. The write is still refused: no fallback dir, no unlocked write.
- A Bug ticket now ends its Context with a `Docs:` line linking the docs section(s) that cover the
  broken feature, or `Docs: none` plus a docs item to file. The ticket agent reports that item under
  `## Proposed docs item`, and the standalone ticket stage (also for the debug CONFIRMED launch) files
  it as a `(docs)` BACKLOG.md bullet. `scripts/ticket-lint.py` warns on a Bug with no `Docs:` line or a
  bare `Docs: none`, and with `--spec` errors on a `Docs:` doc path that is not at the ref.
- `scripts/serve.sh` keeps its pid and log files in the per-user state dir
  (`${XDG_STATE_HOME:-~/.local/state}/code-factory/serve`) instead of under `TMPDIR`, so `status` and
  `stop` see a server that a session with a different TMPDIR (sandboxed or not) started.
  `CODE_FACTORY_SERVE_DIR` still overrides it. When the dir cannot be created, `serve.sh` exits 1
  with a message and does not fall back to another dir. Servers an older `serve.sh` started under
  `${TMPDIR:-/tmp}/code-factory-serve` are not found; stop them by hand.
- `docs/guide.md` Flow now has a "Files behind the boxes" table naming the command, pipeline, agent,
  and script files each box runs, a note on `run.sh` and `serve.sh`, and a table of every `bot/`
  module with its role. Docs only.

- `bot/board.py` keeps its QUESTIONS.md and BACKLOG.md lock files in the per-user state dir
  (`${XDG_STATE_HOME:-~/.local/state}/code-factory`) instead of the system temp dir, so the bot and a
  sandboxed session with a different TMPDIR take the same lock and a concurrent edit can no longer
  drop an owner answer. When that dir cannot be created or the lock file cannot be opened, the write
  raises and the file is left unchanged; it never falls back to another dir or writes unlocked. So
  `control.py file` with an unusable state dir now exits 1 at `append to BACKLOG.md` without filing.

- `control.py` keeps its exit-4 reply within 1900 characters for a long project path: when the reply
  with the full `drive-loop.sh` (and `question-bot.sh start`) commands cannot fit, it prints a shorter
  form without the path that says the request waits and the path is too long to print.

- `scripts/checks-evidence.sh` no longer takes the `babysit` argument and never exits 3: its usage
  is `<host/owner/repo> <pr> <recorded-head> <project-dir> [bound-seconds]`, and with no logged
  GREEN at a current head equal to the recorded head it always runs `ci-wait.sh` under the bound.
  A call in the old shape exits 2. So with `babysit: false` and `requireChecks: true`, the drive's
  open-PR pass can now auto-merge a PR once its checks pass, at the cost of up to the bound (5
  minutes) per candidate. The `no-green` decline class is gone from `commands/manage.md` and
  `scripts/merge.sh` (`merge.sh decline ... no-green` now exits 2). `babysit: false` now turns off
  only the babysitter and the post-push CI watch; `templates/REPO.md`, `commands/init.md`,
  `docs/guide.md`, and the `babysit <PR>` mode intro say so.
- The question bot's `/bug`, `/chore`, and `/docs` now run `scripts/control.py file`, and two new
  commands, `/drive` and `/status`, run `control.py drive` and `control.py status`. Each command
  defers, then posts `control.py`'s reply in the channel, so a duplicate filing or a `/drive` refused
  under an interactive manager shows there too; owner and project-picker errors stay private. The
  bot no longer files items or starts a drive for a filing itself: every few seconds it rewrites
  its `bot.alive` heartbeat (the projects it serves) and starts `drive-loop.sh --from-answer` for
  each drive request it finds, removing the request first. A request a boot drive already covers is
  dropped on the first sweep. Restart the bot after updating.
- New `scripts/control.py <PROJECT_DIR> status` prints one read-only message of at most 1900
  characters: the manager lock holder, task counts by status, the ready ids, the open question board
  items, and the newest drive log's passes, outcome, and cost. It writes nothing and takes no lock. A
  source that fails prints `<Section>: unavailable (<error>)` for its line and the exit stays 0; a
  long message drops open items, then ready ids.
- New session commands `/code-factory:file [<slug>] <bug|chore|docs> <summary>` and
  `/code-factory:drive [<slug>]`, thin wrappers over `scripts/control.py`. `file` adds a tagged,
  uncommitted BACKLOG.md item; `drive` leaves a drive request and is refused while an interactive
  manager holds the project. On exit 4 (no running bot serves the project) each starts the question bot
  once when the project has a `QUESTIONS.md`, and otherwise shows the normal-shell fallback. A request
  does not start a drive at once. `commands/manage.md` Backlog intake now names a session as a
  second source of filed items.
- New `scripts/control.py <PROJECT_DIR> file|drive`, the one code path for filing a backlog item
  and asking for a drive. `file` appends a tagged BACKLOG.md bullet labeled `(owner via session, …)`
  or `(owner via Discord, …)` and, when `driveOnAnswer` is on, leaves a drive request. `drive`
  refuses (exit 3) while an interactive manager holds the project; otherwise it leaves a drive request
  in the per-user state dir (`drive-<key>.request`). Exit 4 says no running question bot serves the
  project (no fresh `bot.alive` heartbeat lists it). Replies are capped at 1900 characters.
  `allow.sh` always allows it; rerun it.
- The BACKLOG.md duplicate check, used by the Discord `/bug`, `/chore`, and `/docs` commands too,
  now compares each bullet's tag and text whatever its source, so a summary that is only the start
  of an existing item's text is filed instead of being dropped as a repeat.

- `next.sh` prints `pick: wait` when the milestone step waits on board items that are all still open
  and nothing else can move (no answered item, open PR, gate-eligible row, or untagged item with a
  free board slot), and `drive-loop.sh` then ends without starting a claude session, so an idle
  start (bot boot, a discovery trigger) costs nothing instead of about $0.38 for a pass that
  changes nothing. While a milestone waits that way, tagged standalone and docs work and other
  early picks run instead of being held behind it.
- `drive-loop.sh --lean` keeps `--lean` when it restarts itself for an answer that arrived as it ended.

- `next.sh` reads a backlog tag anywhere in a bullet's first line, as Backlog intake states, so
  `- [follow-up X] (standalone bug) ...` is no longer skipped.
- `ticket-lint.py --spec <code repo> <ref>` checks the mechanical items of spec-gate's checklist:
  Scope files missing at the base, a LOC estimate over 400, unknown dependencies, a `criticalPaths`
  file on a ticket below `high`, and criteria that pin a `file:line`, search code, or leave open
  questions. Every ticket agent runs it.
- Spec-gate runs on `standard` and `high` tickets again, reversing the `high`-only rule: it caught gaps no
  lint sees (a test that cannot observe the output, a circular design argument, an undefined rule), and a
  gap that reaches the implementer at `standard` costs an opus review round. Only a `low` ticket's own
  ticket agent checks it against spec-gate's items 1 to 15 and reports each, and the ticket passes the spec
  check when `ticket-lint.py --spec` is clean. Item 16 stays `high` only.
- A re-spec continues the ticket agent that last wrote the ticket (SendMessage) when this session
  launched it on the same model, instead of starting a fresh agent that must re-read the code.

- Tech-lead opens PRs and sets their bodies through `pr.sh`: `pr.sh title` computes the badge and
  title from the tickets, `pr.sh create` opens the draft, and `pr.sh body` PATCHes the body (and an
  update's title), saving a stale-body file itself when the PATCH fails. The manager's stale-body
  bookkeeping (retry, head-moved and unsaved lines, the open rule, the owner-deleted sweep) moves into
  `stale-body.sh` (`check`, `sweep`, `resolve`, `unsaved`, `open`). `allow.sh` grants `stale-body.sh`
  always and `pr.sh` under `--with-prs`, in place of `gh pr create`; rerun it.
- `CLAUDE.md`: never test prompt wording; move a mechanical step into a tested script instead.

- Removed the acceptance tests that pinned sentences in `manage.md` and `tech-lead.md` (and two that
  pinned CHANGELOG text). A step that needs a test belongs in a script with a tested header; the
  scans that check every prompt command (allow-rule coverage, `git fetch` flags) stay.

- Auto-merge runs through one script, `merge.sh`: `merge.sh run` prepares the commit message, runs
  `gh pr ready` and `gh pr merge --match-head-commit <pin>` with every value passed as one argument,
  always removes the body file, and prints `merged` (exit 0) or `declined ... merge-failed: <detail>`
  (exit 3); `merge.sh decline` applies the decline-line repeat rule. The Batch gate, babysit, and the
  open-PR pass call it instead of running the steps from prose. `allow.sh --with-merge` now grants
  `merge.sh` in place of `gh pr ready` and `gh pr merge`; rerun it, as `/code-factory:upgrade`'s
  permissions check will say.
- Backlog intake groups follow-up findings: a finding a gate or agent reports on a ticket is filed
  with a `[follow-up <id>]` marker, and the untagged items of one ticket get a single triage
  question, `A) Keep defects only | B) Triage each | C) Drop all`, recommending A. Wording, logging,
  naming, and consistency nits no longer become a ticket each.

- Lean mode: a trailing `lean` on `next`, `run`, or `drive` (and `drive-loop.sh --lean`) runs a
  low-cost pass that works only on `low` risk tickets and runs only steps whose model resolves to
  `sonnet` or `haiku`. Opus steps (designer, planner, debugger, retro, an `opus` re-spec or rework)
  are deferred, never downgraded, and listed under Needs you as Deferred (lean). `next.sh <dir> lean`
  defers milestone, RCA, and `(debug)` picks, counts only low-risk rows of any milestone, and prints
  `pick: drained` in place of `continue`.

- Auto-merge names the decline class and PR state when `gh pr ready` fails: a non-zero exit other than
  a permission denial runs no `gh pr merge`, is not retried, leaves the PR in its current state (a draft
  stays a draft), and is logged as a `merge-failed` decline with the first stderr line as the detail.
- Auto-merge passes the body file path and the co-author trailer to the shell single-quoted, as it
  already does the subject, so a path with a space or a trailer with `$`, backticks, or `"` is not
  split or expanded.
- The Open-PR pass (step 5) names a failed commit message preparation and a failed merge as declines
  alongside a PR that does not qualify. A non-qualifying or preparation-failed PR keeps its state; a
  failed-merge PR is already ready for review and open.
- `merge-message.sh prepare` now handles a PR body larger than 128 KiB instead of failing with
  `body build failed: python3 exited 126` and declining the merge: it passes the PR JSON to python3 on
  stdin, decoded and printed as UTF-8, and a `gh` output that is not valid UTF-8 ends in `PR read failed`.
- The acceptance fixture no longer inherits `CODE_FACTORY_FETCH_TIMEOUT` or `CODE_FACTORY_PUSH_TIMEOUT`
  from the developer's shell, so tests that expect the default limits pass when either is set.
- The Batch gate states that a batch stopped by a failed simplify rebase or fetch runs no proof
  check and no relaunch: stop wins over the `relaunch` the script would return, the tips are still
  recorded, and the cause goes under Needs you.
- `scripts/simplify-proof.sh` treats a `skill` or `no-change` proof value with no alphanumeric character
  (only punctuation or backticks) as missing, and its usage header states that only `commit` is verified
  against git while `skill` and `no-change` are presence-only.
- Reconcile (`Mode: run` step 0, Merges) now runs `merge-message.sh clean` for each tracked PR it
  records as merged, removing the merge-body file an Auto-merge that stopped between `prepare` and
  `clean` left in `reports/`. A non-zero `clean` exit logs an `issue:` line and changes no outcome.
- The Batch gate simplify brief requires invoking the `/simplify` skill with the Skill tool in each
  trimmed checkout (a hand review of the diff is not a substitute) and one
  `simplify-proof: <branch> <kind> <value>` line per trimmed member (`skill` output, a `commit` SHA,
  or `no-change` naming `/simplify`). The new `scripts/simplify-proof.sh` checks each line (a commit
  SHA must be an ancestor of the member's branch) and returns pass, relaunch with the range from the
  lowest member lacking proof through the top, or stop; the manager relaunches simplify once over that
  range and stops the batch under Needs you when the relaunch still lacks proof, recording the tips
  after each run. Plain `allow.sh` adds a rule for the script: owners rerun `scripts/allow.sh` to pick
  it up, and `/code-factory:upgrade`'s permissions check now looks it up.
- PR titles carry a type badge (`feat:`, `fix:`, `chore:`, `docs:`, the highest ticket type for a
  mixed PR): tech-lead sets the title with `gh pr create --title ... --body ""` and rewrites it as a
  raw `-f title=` field in an update's body PATCH, passing the title single-quoted. New `scripts/merge-message.sh prepare` writes a
  `squash` or `merge` auto-merge's commit body (Summary lines with references, ids, and factory paths
  dropped, `Source:` kinds, `Merge risk:`, `Pipeline:`, the co-author trailer; CRLF bodies read too)
  to `reports/pr-<n>-merge-body-<k>.md` and prints the subject (the PR title as read, no ` (#<n>)`)
  and the file; Auto-merge runs it before `gh pr ready`, passes `--subject` (single-quoted) and `--body-file`
  exactly when printed (`rebase` prints nothing), and removes the file with `merge-message.sh clean` after the
  merge call or a failed `gh pr ready`. A preparation failure runs neither call and logs a
  `merge-failed` decline. `allow.sh` always allows the script; upgrade's permissions check and init
  name it. manage.md Stale PR body now names tech-lead's step 3.
- The designer lists every caller or launch site of each contract it adds or changes, with the inputs
  each has and a rule for any input a caller lacks, found by reading the code, with a matching
  pre-report check; the planner's design-question list and `templates/DESIGN.md` name the same case.
- The designer enumerates what can already occupy each name-addressed target (nothing, same kind,
  different kind, stale leftover, concurrent occupant, two-form name) as Behavior rules rows, with a
  matching pre-report check; the planner's design-question list and `templates/DESIGN.md` name the same case.
- The implementer writes an acceptance spec when a ticket criterion names one, and runs it by file
  (`commands.acceptanceSetup` first, then a single-file invocation derived from `commands.acceptance`
  and the nearest spec, under `timeout`), mutation-checks it, and on a Bug ticket runs it at the base.
  A spec it cannot run is a blocker. acceptance-test reads the specs the diff already adds, writes only
  what they leave uncovered, and runs them with its own. common.md Processes, review.md, and the
  manage.md never-skip reason are updated to match.
- tech-lead blocks on a correctness bug only when the report entry names a production producer of the
  claimed bad input (file and symbol; a test counts only through a production entry point). An
  uncited claim is a non-blocking note that neither blocks the merge nor becomes a Review focus entry.
- Tech-lead saves a stale PR body to the path `next.sh report pr-<PR number> stale-body` prints,
  on the counter shared with the PR's other reports, instead of a hand-picked next number; when the
  call fails it writes no file and reports the failed PATCH with the call's exit. The manager logs
  such an unsaved rewrite as an open `needs-you: PR #<n> body rewrite unsaved ...` line that blocks
  Auto-merge until a `resolved: PR #<n> unsaved (...)` line closes it (body rewritten, a later saved
  file, the PR merged or closed, or the owner replacing the body); each Stale PR body check point reads
  the PR state for open unsaved lines, and the deleted-file sweep skips them. Acceptance test rows pin
  the tech-lead and manager text.
- `scripts/checkout.sh` bounds the origin fetch that `task`, `scratch`, and `fetch` make: each attempt
  runs under `timeout --kill-after=5 $CODE_FACTORY_FETCH_TIMEOUT` (whole seconds, at least 1, default
  30; a bad value exits 2 before any fetch or clone) with `GIT_TERMINAL_PROMPT=0`. After a timeout or
  git exit 128 on an SSH origin URL it retries once over HTTPS with `gh auth git-credential`, as
  `push.sh` does, without changing origin's URL; when no attempt succeeds, the existing warning and
  fallback to the code repo's last-fetched origin refs run. Other failure statuses are not retried.
- `PROJECT.md` `maxOpenQuestions` (default 5; none or 0: no cap) caps the owner questions open on
  the board at once. `bot/board.py` enforces it: `add` stores a decision or confirmation past the cap
  as `queued` (not posted by the bot), and every write promotes queued items by `priority` (new
  optional field: high, standard, low), then age, as answers and deletes free slots. Handoff and repro
  items always open. `board.py free` prints the free slots. Backlog intake files at most that many
  triage questions (bugs, then Priority, then oldest), the discovery scanners return at most that many
  items that need a question (`askSlots`), and each milestone stage passes the designer and planner a
  `questionSlots` budget: they settle the rest as Defaults or propose splitting the milestone.
  Migration 009 (optional, unattended) adds the field.
- `scripts/ticket-lint.py` errors (rule `invariants`) on `Invariants: none` when a backticked path in
  Scope, before `**Out of scope:**`, matches the `Paths:` globs of an INVARIANTS.md entry. It reads
  `--invariants <file>`, else the state dir's INVARIANTS.md found from the ticket path, and skips the
  check when neither exists. Older tickets are not edited.
- `scripts/graph.sh set <id> status=rework` refuses (non-zero, id on stderr, graph unchanged) unless the
  row's ticket file ends in a `## Rework N` section with an unticked `- [ ]` item or in a `## Re-spec N`
  section, so a rework can no longer be set before its Rework section is appended. Headings and boxes in
  code fences are ignored.
- The mutation check in the implementer and acceptance-test agents, and `references/common.md` Tests,
  takes each table-test row, each case a test name claims, and each assertion as its own unit, not the
  whole test. A break must fail on that unit's own check, an assertion no break can fail is deleted,
  and the report's "Mutation checks" line lists the break per row or claimed case.
- `scripts/discovery.sh uncovered <state dir> [<above>]` lists the open GitHub issues above a number
  that no BACKLOG.md line, ticket, or board item names as `#<n>`. The standalone scanner now takes its
  issues from it instead of judging coverage itself, so an issue named only in an earlier discovery
  report, or read as an owner proposal, is filed rather than skipped. A backlog item from an issue
  keeps `GitHub issue #<n>` in its bullet so the script sees it as filed.
- Backlog intake and the discovery scanners decide that a finding is already covered by file and symbol,
  not by wording. A finding matches a BACKLOG.md bullet, open ticket (title and Scope), or open board item
  (only with `questionBoard` true) when both name the same file and share a symbol, or both name only that
  file; a finding naming a GitHub issue number, CI run URL, or alert id matches an item naming the same
  one. A match writes no new bullet and adds new evidence only to a BACKLOG.md bullet. The standalone
  scanner skips an issue only when an item names its number, and the discovery agent reads open tickets'
  Scope and `Source`, not titles only.
- `question-bot.sh start` restarts a running bot when the committed `bot/` tree of the plugin checkout
  changed, not only when the board set did. The plugin runs from one checkout, so a pull that changed
  `bot/` left the old code running. Outside a git checkout the restart rule is unchanged.
- `next` now starts the next milestone after the last one closes: when every criterion is `done`,
  the milestone is the last in `MILESTONES.md`, its retro has run, and `BACKLOG.md` holds a
  `(milestone)` item, it picks `milestone M<n+1>`, and stage `0 criteria` appends that milestone's
  section before drafting criteria. A closed milestone whose rows were archived no longer matches the
  "no graph row" rule, so it is never restarted at stage 0.
- An item any discovery scanner recommends for the milestone pipeline (such as an issue proposing new
  behavior) is auto-filed only when `discovery.autoFile.milestone` lists its confidence;
  `autoFile.milestone: [high]` now lets such an item start the next milestone.
- The standalone scanner files every open issue no backlog item, ticket, or board item covers,
  owner-authored proposals included, and keeps its `issue` watermark below the first issue
  `maxItems` cut, so cut issues come back next run instead of being skipped for good. Migration 008
  (optional, unattended) resets the watermark so issues skipped before this fix are checked again.
- New `scripts/pull-main.sh <path in code repo> <baseBranch>` fast-forwards the code repo's main
  checkout to origin's base branch, only when HEAD is on that branch, no tracked file is changed, and no
  merge, rebase, cherry-pick, revert, or bisect is under way. It prints `pulled <old> -> <new>`,
  `current <tip>`, or `skipped: <reason>` and exits 0 for all three. The manager's reconcile runs it,
  where the plugin runs from the main checkout, when a merged PR changed a plugin directory, and files
  the pull handoff only when it skips, exits nonzero, or is denied, or when `bot/` changed. `allow.sh`
  allows it without a flag.
- The upgrade permissions check now looks up `next.sh`, `fold-knowledge.sh`, `discovery.sh`,
  `question-bot.sh start`, and `push.sh` allow rules (with or without `autoMerge.maxMergeRisk`), names
  each missing rule, and prints one `allow.sh` command whose flags are the union the missing rules
  need: plain for base-group rules, `--with-prs` for `push.sh`, `--with-prs --with-merge` for the merge rule.
- The prose-only Bug rule in `agents/ticket.md`, `templates/ticket.md`, `agents/review.md`, and
  `agents/implementer.md` now says a `high` risk ticket is still held to spec-gate's "Untested hotspots"
  item, so a prose-only fix is not enough there. The rule for a Bug that is not `high` risk is unchanged.
- `scripts/next.sh report <id> <agent>` now exits 2 for an agent that is not a lowercase letter then
  lowercase letters and `-`, the form its counter counts; such a name used to print a path the
  counter never counted, so a later report could reuse the same `n`.
- Reports of one id now share one counter across agents: a new `reports/<id>-<agent>-<n>.md` takes
  `n` one above the highest `n` of any report of that id, so a higher `n` is a newer report.
  `scripts/next.sh` gains `report <id> <agent> [count]` (prints the next report path, or `count`
  paths with consecutive `n`; creates nothing) and `gaps <id>` (prints the latest spec-gate report
  while no ticket report is newer); both count only names whose kind is a lowercase agent name, so a
  longer id such as `<id>-2-x-9.md` does not count for `<id>`, and both exit 2 on bad arguments. Its
  `needs_spec` re-gate pick reads the same order rule, so a row re-specced twice between gates no
  longer picks a forced `run` while it waits on the owner. `commands/manage.md` takes every launch
  prompt's report path from `report` (a failed call launches nothing; the parallel research launches
  for one id take distinct paths from one call with a count), and an owner answer to a
  `needs_spec` ticket runs `gaps` and re-specs with the answer and that report's Gaps together (a
  failed call runs no re-spec). `references/common.md` Reports states the shared counter. Existing
  reports keep their names; the next report of an id numbers past all of them.
  `tests/acceptance/test_manage_next_calls.py` fails when `commands/manage.md` loses one of these
  calls or rules from its section.

- `agents/spec-gate.md` Check item 16 holds a `high` risk ticket to tech-lead's untested-hotspot bar:
  every Review focus entry needs a criterion naming a test that fails when it breaks, and logic in
  text no test can run is moved into code the text calls. `agents/ticket.md` Write says the same for
  by-eye logic on a `high` risk ticket. Such a ticket no longer passes spec-gate on "review reads it"
  only to bounce at tech-lead after it is built.
- `scripts/allow.sh` now allows the scripts prompts call but had no rule for: `next.sh`,
  `fold-knowledge.sh`, `discovery.sh`, and `question-bot.sh start` in the base rules, and `push.sh`
  under `--with-prs` (it passes any argument to `git push`, so it is opt-in). Rerun `allow.sh`
  to pick them up; `push.sh` is picked up only with `--with-prs`. `tests/acceptance/test_allow_coverage.py`
  drops the five exemptions.

- Ticket agents for tagged standalone and docs items no longer all launch in parallel: standalone
  items go first, then docs items, each in BACKLOG.md order; items that name the same file launch one
  after another with the earlier ticket's path in the prompt, and an item that names no file waits for
  every item ahead of it. A later ticket that names a sibling in `Depends on` gets its row with
  `dependsOn` set to the sibling. Rules in `pipelines/standalone.md`,
  `pipelines/docs.md`, `commands/manage.md`, and `agents/ticket.md`.

- `tests/acceptance/test_allow_coverage.py` checks every `bash`/`python3` plugin-script call in
  `commands/`, `agents/`, `pipelines/`, and `references/` against the rules `allow.sh` prints with every
  flag, and fails on an unallowed script or a `timeout`/env prefix; scripts allowed nowhere are listed
  in a table with reasons.
- CI installs `bot/requirements.txt` before the unit tests, so the Discord transport, router, and
  boot-drive tests run there instead of skipping for lack of `discord.py`.

- `commands/manage.md` Batch gate step 2: simplify no longer trims a batch member that has an update
  task (one with an open PR) above it in the batch, directly or through other members; the manager
  names those members in the brief and simplify's report lists them as skipped trims. Trimming such a
  branch rebased the update task above it, rewriting commits its PR already holds, so step 4's
  re-check stopped the batch on exit 4, and tech-lead's no-force push could not have pushed it. An
  update task's own trim is a commit on its tip, which still descends from `origin/<branch>`. Step 4 still
  stops on exit 4 for a branch rewritten locally while `origin/<branch>` stayed put.
- The question bot now starts a drive pass (`--from-answer`, so after the usual debounce) for each
  project with `driveOnAnswer: true` when it starts, so waiting work resumes after a restart. Each
  restart costs one headless pass per opted-in project.
- `commands/manage.md` Load state now says what a pass does when its first `state-version.sh` call is
  denied or exits other than 0 or 1: the state version is unknown, so the pass fails closed (no
  auto-upgrade, no mode work, no lock) and `status` reports the outcome in place of a version. A
  denial names plain `allow.sh`; any other nonzero exit but 2 names the script's message; both end a
  `claude -p` pass with `blocked: state version check failed`, filing a handoff item when
  `questionBoard` is true. Exit 2 (no `REPO.md`) follows New project's `/code-factory:init` rule,
  which now applies whether or not the project dir exists. A headless drive pass on a repo that had
  not re-run `allow.sh` used to have no instruction for the denial.
- `commands/manage.md` Auto-merge now runs `gh pr merge` with `--match-head-commit <pin>`, also with
  `--admin`, where the pin is the head the qualifying evidence judged: the `qualified at` SHA from the
  drive's open-PR pass `checks-evidence.sh` call, otherwise the recorded `openPRs.<PR>.headSha`.
  A push between the check and the merge used to land unchecked. A failed merge is not retried, the
  PR stays ready for review and open, and it is logged as a decline line with the new `merge-failed`
  class (stderr first line, and the moved head when it moved).
- `commands/manage.md` Auto-merge now states one decline line for all three callers (Batch gate,
  babysit GREEN, the drive's open-PR pass): `needs-you: #<n> not auto-merged: <reason>`, where the
  reason starts with a cause class (`risk`, `gate`, `stale-body`, `stack`, `no-head`, `no-green`,
  `checks-pending`, `checks-failed`). Such a line is never an open stop, so a later Auto-merge
  re-checks the PR; Batch gate and babysit used to log free-form lines that read as open stops which
  nothing closed. A decline line is logged only with `autoMerge.maxMergeRisk` set, and only when
  the PR has no earlier decline line, its class differs from the PR's latest decline line, or a later
  `resolved: ... (merged|closed)` line follows that line; a drive files a handoff item for a decline
  only when the session's run log holds its line; the Final summary lists each PR's latest decline
  line once, only while the PR is open.
- A manager pass now applies pending state migrations itself when `REPO.md` `upgrade.auto` is true
  (new block, template default `true`; migration 007 adds it to existing state without changing a value
  already set). Every mode but `status` on an existing project takes its lock first (`next` under
  `next`), then runs the new `scripts/upgrade-plan.sh`, which lists the pending migrations that may
  run unattended and exits 4 when another project's manager on the same repo holds a live lock. The
  pass runs the listed migrations as `/code-factory:upgrade` step 2 does, commits as step 3 does,
  re-runs `state-version.sh`, and goes on in the same pass when nothing is left. A migration with
  `unattended: no` (new optional header, documented in `commands/upgrade.md` Writing a migration; a
  missing header means safe), an exit 3 with `normal-shell:`, or any other failure stops it there,
  and the pass falls back to the old behavior for what is left; a pass ending `blocked: state upgrade
  required` releases its lock first so `/code-factory:upgrade` can run. `scripts/allow.sh` now always
  allows `state-version.sh` and `upgrade-plan.sh`; re-run it so a drive pass may call them.
  `README.md`, `docs/guide.md`, and `commands/upgrade.md` no longer say a drive never upgrades the
  state.
- `commands/manage.md` Final summary now places the handoff filing of a drive pass with `questionBoard`
  true between building the message and the `ended` line. Filed handoff items used to have no place in
  the mode-end order and could land after the state commit, uncommitted. The message is amended with
  each filed `Q<n>`; a failed filing is logged as an `issue:` line before `ended` and the item stays
  under Needs you.
- `commands/manage.md` Final summary now states the mode-end order for `run`, `drive`, and `babysit`:
  closing board check, stale-body sweep, build the message, `ended` line, state commit and push,
  `$L release`, return the message. The commit used to sit at the `ended` line, ahead of the sweep's
  `resolved:` lines and the board check's routing, which stayed uncommitted until the next commit. A
  failed mode-end commit adds a Needs you item and a Factory issues bullet to the built message.
- `commands/manage.md` Auto-merge and the open-PR pass step 5 no longer say a PR that does not qualify "stays draft". The
  factory leaves it in its current state: a draft stays a draft, and a PR already ready for review (an
  `awaiting_merge` row under `humanReviewSignal: undraft`) stays ready. Qualification conditions are unchanged.
- The drive's open-PR pass (`commands/manage.md`) now skips its Auto-merge step when `REPO.md`
  `autoMerge.maxMergeRisk` is empty: it runs only the reconcile, intake, and end, with no
  `checks-evidence.sh` or `ci-wait.sh` wait and no `needs-you: ... not auto-merged` line, since no PR
  could qualify. `pipelines/retro.md` and the Auto-merge caller list agree.
- `commands/upgrade.md` Permissions check now also fires when no settings file has a `checks-evidence.sh`
  allow rule, so a repo that ran `allow.sh --with-merge` before that rule existed is told to re-run it
  (idempotent) instead of having every auto-merge's checks-evidence call denied. `commands/manage.md`
  Auto-merge treats a denied `checks-evidence.sh` call like a denied `gh pr merge`.
- New `scripts/next.sh <PROJECT_DIR>` computes `next` step 2's file-decidable picks (a live milestone
  step record, RCAs, `(debug)` items, due discovery, tagged standalone/docs items, standalone rows in a
  gate status) and prints `pick:`, `why:`, and `forced:`. `commands/manage.md` Mode `next` now starts
  from it and never picks from an old run log; drive passes had been copying a previous `pick: drive
  once ... drained` line past six tagged backlog items and a due scanner. A `checkpoint.json` `milestone`
  record whose step is not a stage 0-4 name is reported stale, and the pass deletes it.
  `scripts/drive-loop.sh` runs `next.sh` before each pass: a pass that changes nothing despite a
  `forced: yes` pick is rerun once, and a second one stops the loop with exit 1.
  A standalone `needs_spec` row re-specced since its last spec-gate (its latest
  `reports/<id>-ticket-<n>.md` numbered above its latest `<id>-spec-gate-<n>.md`) is a forced `run`, and the
  drive loop's change fingerprint now includes `tickets/*.md`, since a bounce and re-spec only rewrite
  the ticket.
- `commands/manage.md` Final summary: after the closing board check it now runs the Stale PR body run-log
  sweep (a `resolved:` line for each open stale-body line whose file the owner deleted), so Needs you no
  longer lists an item the owner handled after the session's last check point. The sweep retries no PATCH,
  deletes no file, and logs no `needs-you:` line; a line whose file still exists is still listed.
- `commands/manage.md` Mode: `drive`: a drive pass that picks `retro` (from either `next` step 2
  `retro` branch) now runs an open-PR pass before it ends on milestone close: with any
  `milestone=none` row `in_review` or `awaiting_merge`, it runs `run`'s step 0 reconcile, then
  Auto-merge over those rows, then intake once. The checks condition is decided by the new
  `scripts/checks-evidence.sh`: it reads the PR's current head from `gh pr view --json headRefOid`,
  accepts a logged babysit GREEN at that head (when it equals the recorded head) or, only with
  `babysit` true, a `ci-wait.sh` run bounded at 5 minutes, and exits 0 only then.
  `scripts/allow.sh` always allows `bash <plugin>/scripts/checks-evidence.sh *`, so a headless
  pass runs it without a permission stop.
  A PR that does not qualify is logged `needs-you: #<n> not auto-merged: <reason>`, a line that never
  blocks a later pass's re-check. Before, a drive ended on the retro pick without reconciling or
  auto-merging them. Babysit's GREEN log line now names the PR and the head SHA. `pipelines/retro.md`
  states that a pending retro blocks only the milestone pipeline, and `docs/guide.md` says a drive
  merges the open standalone and docs PRs that qualify before it stops at milestone close.
- `checkout.sh clean` now prints one `cleanup:` line when the code repo's `.git/worktrees` holds stale admin
  dirs (left by old worktrees; they make every `git fetch` report an auto-maintenance error in a
  read-only sandbox), naming the count and `git -C <code repo> worktree prune` to run from a normal
  shell. `clean` still never writes the code repo. Every `git fetch` the factory runs in the code repo
  (`discovery.sh due`, the ticket and spec-gate agents, manage.md Merges) now passes
  `--no-auto-maintenance`.
- tech-lead and rebase now name PROJECT.md `stackMarker` as the source of the stack-footer marker;
  rebase reads that one field from `$PROJECT_DIR/PROJECT.md` for footer bookkeeping.
- `commands/manage.md` Stale PR body: a failed body retry now logs its `needs-you:` line only when no run log
  holds an open retry-failed line for that PR and file, under one once-per-file rule shared with the
  head-moved line, instead of at every check point. The file still stays and still blocks Auto-merge.
- The implementer and docs agents now guard their `checkout.sh task` call with the own-commit check
  the manager already ran: a pre-call tip and patch-id list, compared after the call, ending the run
  as `blocked` when the sync changed the task's own commits. The definition moved to
  `references/common.md` Checkouts (skipped for a new checkout, one without `origin/<branch>`, or an
  unmoved tip); `commands/manage.md` keeps only the manager's extra skip and human-stop.
- `commands/manage.md` Batch gate step 2: when simplify's `git rebase --onto` exits non-zero (for
  example an upper task holding a copy of a lower rework that conflicts with the amended lower
  commit), simplify aborts the rebase, leaves the upper branch at its pre-rebase tip, simplifies no
  further branch, and reports the branch and commit; the batch stops with its tasks `tested`,
  nothing pushed, and the cause under Needs you. `tests/acceptance/test_checkout.py` covers the
  stacked sync where both origin branches moved and the upper holds a copy of the lower rework
  (identical, different context, conflicting): the rebase drops the first two and fails on the third.

- `checkout.sh task` now exits 1 when either `git merge-base --is-ancestor` check fails with a status
  other than 0 or 1, instead of reading the failure as "not an ancestor" and going on to reset or
  replay the branch.
- `checkout.sh task` now rebases a task branch's local-only commits onto a moved `origin/<branch>`
  (dropping commits patch-identical to one on origin) instead of exiting 4, but only when a replay
  guard passes: the checkout held an `origin/<branch>` before the call's fetch, the branch descends
  from it, and every local-only commit is above it. Otherwise it exits 4 with nothing moved, so a
  squash-merged lower branch's commits are never replayed over what origin has changed since. When
  the checkout's previous `origin/<branch>` equals the fetched one, the stop adds that this call's
  fetch did not move origin and the branch does not descend from it, naming a local rewrite and an
  earlier call's fetched move as causes. A rebase that conflicts or fails is aborted, the branch, HEAD, and tree are left as they
  were, and it exits 4; the dirty-tree and untracked-file guards still run first. The rebase ignores user config
  for rerere, autostash, update-refs, autosquash, signing, and hooks. The manager's Batch gate now
  syncs each `tested` task with an open PR in step 1 (bottom-up, before deciding new, update, or
  skipped), stops a task whose sync fails or whose own commits' patch-ids changed (with its
  dependents) under Needs you, re-checks update tasks before tech-lead, re-running the suite once
  for a move of the top task only, and syncs each task tech-lead pushed so its checkout holds the
  pushed head. `agents/tech-lead.md` states when a plain push suffices.

- `commands/manage.md`: the intake paragraph now says milestone stage 0 files no second question for an item that intake already filed or tagged in this pass, not for any item filed or tagged at any time.

- A Bug whose fix is prompt prose only now has a defined substitute for the base-failing regression
  test: Context says the change is prose only, the criterion names a concrete scenario and the
  behavior the corrected prose must produce, the implementer's report quotes the base prose (file and
  base SHA) and the changed prose (read with `git show`, no `regress-<id>` scratch checkout), and
  review files a `test` finding for a missing or non-discriminating record. A Bug with runnable code
  still needs the failing test. Edits in `templates/ticket.md`, `agents/ticket.md`,
  `agents/implementer.md`, `agents/review.md`, and `commands/manage.md`.

- A saved stale PR body now starts with `<!-- stale-body head: <SHA> -->`, the head it was written
  for, and the manager applies it only while the PR's current head is that SHA. When the head moved
  (or the file records none) it sends no PATCH, keeps the file so the PR is not auto-merged, and logs
  one `needs-you:` line asking the owner to replace the body by hand and delete the file. Every
  stale-body closure logs `resolved: PR #<n> <file> (<reason>)`, and a stale-body `needs-you:` line
  stays open, under Needs you and blocking Auto-merge, until such a line follows it in any of the
  project's run logs. `scripts/drive-loop.sh` also counts creating, changing, or deleting a
  `reports/pr-*-stale-body-*.md` file as a changed pass, so the loop no longer stops while that work
  is unfinished.
- A tech-lead push rejected as non-fast-forward no longer leaves update PRs pushed earlier in the
  run with their old body and merge risk: before reporting, tech-lead rewrites each one's body from
  the current diff. A failed rewrite is saved to `reports/pr-<n>-stale-body-<k>.md`; while that file
  exists and the PR is open, the manager retries the PATCH (when the PR's head is still the one the
  body was written for) on tech-lead's return, on each Batch gate entry, and whenever Auto-merge
  considers the PR, which does not qualify until the file is gone. A later body rewrite or the PR's
  merge or close also removes the file.
- `commands/manage.md` Batch gate step 1 now sets a `tested` task whose branch tip equals its open
  PR's recorded head to `in_review` at once, with no push and no gate agent, when each dependency is
  `integrated`, a `tested` task of the same group, or `in_review`/`awaiting_merge` at its recorded
  head. Before, the task was skipped but stayed `tested`, so `run` kept re-entering an empty batch.
  Skips are decided bottom-up, a group of only skipped tasks runs no simplify, suite, tech-lead, or
  auto-merge, and step 4's human-stops cover batch members only.
- `agents/tech-lead.md` Issue line no longer counts `discarded` or `superseded` tickets when choosing which PR carries `Fixes #<n>`, so a dropped sibling that depends on the shipping ticket no longer leaves the issue open. Status is read from the graph row, then the `ARCHIVE.md` row; a ticket with neither is live.
- `commands/manage.md` run step 0.4 removes the `checkpoint.json` `openPRs` entry (`headSha`, `rerunTally`) of each PR step 0.2 found merged, so `openPRs` no longer accumulates merged PRs.
- `commands/manage.md` run step 0.2 (Merges) removes a merged PR's `checkpoint.json` `openPRs` entry (`headSha`, `rerunTally`) when its row goes to `integrated`, and the recorded PR head is never filled for a merged PR.
- A reworked stacked task whose lower PR is open and unchanged now reaches its PR: the Batch gate
  batches the `tested` update with the lower branch as a **base-only** dependency (open PR, tip at
  its recorded head, below every batch member). Tech-lead lists it in its scratch, starts the
  combined diff at its tip, leaves it out of flags, risk, and hotspots, and never pushes it or edits
  its PR. A new task still waits for its dependency to be `integrated`.
- `agents/suite.md` step 4 names where the suite writes its unit log: `<scratchpad>/suite-<batch>.unit.log`, never under `worktreeRoot` or inside the scratch checkout.
- Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass that holds the
  manager lock, and in a named `milestone <id>` that starts a milestone. It runs at `run` after
  reconcile, at `discover` step 4, right after the lock for other picks, and before the drive ends
  for a drive's terminal picks. It covers every untagged item, so a `milestone`, `debug`, or
  `discover` drive pass no longer leaves them. Each such pass that keeps a run log logs a
  `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>` line, plus one `triage:`
  line per item tagged or filed.
- A PR that fixes a GitHub issue now closes it on merge: tickets carry `GitHub issue #<n>` in `Source`
  (ticket agent and template), and tech-lead writes `Fixes #<n>` as the last line of the PR's
  `## Summary` for the ticket no other ticket naming that issue depends on (highest id on a tie),
  and `Refs #<n>` for the rest.
- `/code-factory:init` warns when the owner enables `autoMerge` with `requireChecks` true and the repo has no GitHub Actions workflows: PRs would never auto-merge. The Confirm reply shows the warning and offers setting `requireChecks` false; the value stays true until the owner answers. `babysit` and this warning share one CI check (Actions workflows only).
- `scripts/drive-loop.sh`: the lock renewer runs with stdout and stderr on `/dev/null`, so its `sleep 20` no longer holds the loop's output open for up to 20 s after the loop ends; a caller reading the loop through a pipe sees end of file at once.
- An acceptance case pins that only `standalone` is due early for a newer open issue; `docs` and `milestone` stay not due.
- A root `.gitattributes` sets `CHANGELOG.md merge=union`, so branches that each add a bullet under the Unreleased section merge and rebase without a text conflict.
- `commands/init.md` (discovery step) and `commands/manage.md` (Batch gate Tech-lead item) each
  break one over-100-column line in two; only line breaks move, no wording changes.
- `references/common.md` now agrees with `agents/discovery.md` that `PROJECT_DIR` is optional for the
  discovery agent (init's first run has no project): discovery skips the `PROJECT.md` and design loads,
  while a missing `FACTORY_DIR`, or a missing `PROJECT_DIR` for any other agent, still stops the run.

- Tech-lead and rebase edit PR bodies and bases with `gh api -X PATCH repos/<repo>/pulls/<n>` (`-F body=@<file>`, `-f base=<parent>`) instead of `gh pr edit`, which fails on gh versions that query classic Projects. Rebase reads the current body with `gh pr view <n> --json body` before replacing the stack footer.
- Tech-lead and rebase edit PR bodies and bases with `gh api -X PATCH repos/<repo>/pulls/<n>` (`-F body=@<file>`, `-f base=<parent>`) instead of `gh pr edit`, which fails on gh versions that query classic Projects. Rebase reads the current body with `gh pr view <n> --json body --jq .body` before replacing the stack footer.
- `graph.sh <file> list` with no columns prints the ids and exits 0; it used to fail with `unknown column: `.
- `scripts/checkout.sh` failures print only `checkout.sh:`-prefixed lines: git's stderr from the origin-ref drop, the branch listing, and the status, diff, ls-files, cherry, merge-base, symbolic-ref, and git-common-dir reads is now prefixed too. The `checkout.sh: failed:` line names the git call that failed (`failed: git clone ...`) instead of `failed: return 1`.
- Code-branch pushes by tech-lead, babysitter, rebase, the debugger, and the debug pipeline go through
  `scripts/push.sh`. It runs the push under `CODE_FACTORY_PUSH_TIMEOUT` seconds (default 30) and, when
  the SSH transport fails (git exit 128) or times out, retries once over HTTPS with `gh auth
  git-credential`; a remote rejection (exit 1) is returned as is, never retried.
- `scripts/allow.sh` takes `--with-prs` (`gh pr create`), `--with-merge` (`gh pr ready`, `gh pr merge`),
  and `--user` (write `~/.claude/settings.json` instead of the repo's `.claude/settings.local.json`);
  flags go in any order before the repo dir, and an unknown one exits 2. Init's Permissions step asks
  the scope and rule groups, recommends `--with-merge` when `autoMerge` is set, and prints the command
  for the owner to run. Upgrade prints it when auto-merge is on and no settings file allows
  `gh pr merge`, and a denied merge or `gh pr create` names it under Needs you.
- CI lint and `commands.lint` run `shellcheck -S warning scripts/*.sh migrations/*.sh` (CI fails when shellcheck is missing; the local command skips it with a note). `scripts/drive-loop.sh` splits the declare-and-assign of `CODE_FACTORY_LOCK_OWNER`.
- A reworked task whose PR is already open now reaches that PR: the batch gate hands a `tested` task
  whose branch tip differs from the PR's recorded head to tech-lead as an update, instead of
  skipping it. Tech-lead pushes the branch (plain fast-forward, never force), creates no second PR,
  and rewrites the whole PR body from the current diff; a blocker or untested hotspot pushes nothing.
  The stack footer of every PR it writes lists every open PR in the dependency stack.
- A non-fast-forward rejection stops the batch, and tech-lead reports each branch it already pushed
  with its SHA. The manager records each pushed update's SHA, sets those tasks `in_review`, starts
  babysitting at the lowest of them when `babysit` is true, and rebases the open PRs above; a pushed
  new branch has no PR yet and stays `tested`.
- The manager records each PR's head in `checkpoint.json` `openPRs.<PR>.headSha` after tech-lead
  pushes, a babysitter fix, and a rebase, and, when `babysit` is true, starts babysitting once per
  stack at the lowest PR the run pushed. `drive` babysits batches that update PRs as well as those
  that open them. Migration 006 (`stateVersion: 6`, not required) documents the key; a missing value
  is filled from `gh pr view` on first read.
- `agents/babysitter.md` Mechanical fix stages with `git add -u` (plus explicit paths for newly generated
  files) after reading `git status`, instead of `git add -A`, which fails on sandbox placeholder dotfiles.
- README.md and docs/guide.md document `/code-factory:managers`; docs/guide.md adds a Manager locks and
  the footer label section covering the lease lock, the managers table, taking over a lock, and the
  prompt-footer label. `commands/manage.md` names the footer label, not a status line, as the phase display.
- The drive loop's log (`reports/drive-<time>.md`) shows the running total of pass costs on each pass
  line and ends with the loop total (USD, at most 4 decimal places). A pass with no numeric cost adds
  nothing.
- `scripts/ticket-lint.py` accepts `Type: Docs`, which `templates/ticket.md` and the docs pipeline already
  define; its type messages name all four types.
- `scripts/checkout.sh` creates and reuses task checkouts as standalone clones under the state dir's
  `worktreeRoot` (`task`), copies task branches between them (`fetch`), and removes them (`remove`),
  so no step writes the code repo's `.git/worktrees`. A reused checkout is reconciled with
  `origin/<branch>`, and refuses (exit 4) when that would lose uncommitted work, an untracked file,
  or local-only commits. `allow.sh` adds it to the always-allowed rules.
- `scripts/checkout.sh scratch` makes a throwaway checkout (a fresh clone, HEAD detached at a ref)
  with the named task branches fetched into it, and `checkout.sh clean` removes the calling
  project's leftover scratch checkouts and tmp dirs and the task checkouts whose branches appear
  only on retired or archived graph rows. It prints `removed <path>` or `kept <path> (<reason>)`,
  and nothing for another project's scratch checkouts and tmp dirs. A graph that cannot be read
  stops `clean` before it removes anything.
- Migration 005 (`stateVersion: 5`, required) turns the task worktrees under `worktreeRoot` into
  standalone clones in place with the new `checkout.sh convert`, keeping commits, local-only
  commits, and uncommitted files. Detached worktrees (old scratch checkouts) are deleted. A worktree
  with a git operation in progress, on a branch other than its path, of another repo, or with a
  broken link is skipped with a `cleanup:` line (none for another repo's), and a rerun of `convert`
  picks it up once fixed. When the owner allowed the plugin's scripts at init, the migration first
  reruns `allow.sh` to add the `checkout.sh` rule.
- Every agent, `commands/manage.md`, the debug pipeline, `references/common.md`, and `docs/guide.md`
  now make and remove checkouts only with `scripts/checkout.sh`, never `git worktree`: implementer
  and docs run `checkout.sh task` on every pass, gate agents work in named scratch checkouts they
  remove after their report, and the manager runs `checkout.sh clean` at the start of `run`,
  `drive`, and `babysit`. common.md's `Worktree safety` section is now `Checkouts`. tech-lead diffs
  and pushes the batch's branches from its own scratch checkout with a plain `git push`, and never
  force-pushes. The discovery scanner takes an optional `PROJECT_DIR`, which the manager passes, and
  makes its lint-drift scratch checkout under it. `/code-factory:init`'s first discovery passes none,
  so that `standalone` run skips the lint-drift check and says so in its report.
- `tests/acceptance/` gains cases for `lock.sh` (owners, lease lapse, `--force`, drive-pass release,
  exit codes), `graph.sh` (get, set, add, list, archive and its dependency refusal, rejected
  values), and `discovery.sh` (`due` intervals, the `docs` base-moved rule, the `standalone`
  new-issue rule, `record`).
- `tests/acceptance/` holds a `unittest` harness: `fixture.py` builds a scratch code repo, bare
  origin, and state repo in a temp dir and runs plugin scripts against them with an isolated
  environment (stub `gh`, private git config, and `CODE_FACTORY_DIR`, `CODE_FACTORY_LOCK_OWNER`,
  `CODE_FACTORY_DRIVE_PASS` and `CODE_FACTORY_LOCK_LEASE` unset). `test_init_state.py` and
  `test_locate.py` are its first cases; run them with
  `python3 -m unittest discover -s tests/acceptance`.
- The prompt-footer factory label appears in a session where `/code-factory:init` created the state
  dir after the session started; the hook re-checks for it on each poll instead of only at start.
- The `standalone` discovery scanner is due as soon as an open GitHub issue is numbered above its
  `issue` watermark, not only after its interval, so the bot's hourly check picks up new issues.
- A button press the bot acknowledges after Discord's 3-second window is still recorded as the
  answer (the thread gets "Recorded for Qn"), instead of being lost with "didn't respond"; the bot
  logs how late each slow press arrived.
- `question-bot.sh install-service` runs the Discord bot as a systemd user service (Linux, WSL with
  systemd): it starts at login, or at boot with linger, and systemd restarts it. `start` restarts
  the service when the board set changes rather than starting a second copy; `run` is the
  foreground mode the unit uses; `uninstall-service` removes it.
- The question bot archives the thread of an item answered outside Discord (in the terminal or by
  editing `QUESTIONS.md`), quoting the answer, and never posts an item that was answered before it
  was posted. A changed answer is quoted again; the thread is deleted as usual once the manager
  deletes the item.
- The README is now a short overview with an agents-only pipeline diagram; the full reference moved
  to `docs/guide.md`.
- A headless drive pass files everything it would leave under Needs you (a retro at milestone close,
  a required upgrade, an escalation, a normal-shell command) as a `handoff` board item with the exact
  command, so the owner on Discord learns a terminal is needed. `/code-factory:upgrade` is
  interactive only. README: a flowchart of the whole flow and a table of what runs headless, on
  Discord, and at a terminal.
- Discovery items carry a confidence. `REPO.md` `discovery.autoFile` (migration 004) lists, per
  scanner, the confidences filed straight into their pipeline without a triage question: by
  default high docs and standalone items and standard docs items; milestone ideas stay asked.
  Low-confidence items stay in the report. Auto-filed items are listed in the final summary.
- Discovery files the triage questions for its new items on the board in the same pass, so they
  reach Discord at once instead of waiting for the next `run`.
- `migrate-state.sh` (migration 001) checks first whether the sandbox has bind-mounted the
  worktree's `.git` read-only, and if so exits 3 before any change with the command to run from a
  normal shell; `/code-factory:upgrade` stops there and resumes after (#25).
- `discovery.maxItems: none` (or `0`) means no cap (#26).
- `/code-factory:init` ends with a first `docs` and `standalone` discovery run over the whole repo,
  replacing the bugs and missing docs it listed by hand; a new project's interview starts the first
  `milestone` scan. Discovery reports now live in `$FACTORY_DIR/discovery/`.
- Discord slash commands `/bug`, `/chore`, and `/docs` file a tagged `BACKLOG.md` item for a served
  project (picked by name when the bot serves several) and, with `driveOnAnswer`, start a drive that
  picks it up. Owner only. The bot now needs the `applications.commands` scope.
- Docs pipeline (`pipelines/docs.md`): `(docs)` backlog items become `Type: Docs` tickets that the
  new `docs` agent writes in place of the implementer, then go through the standalone gates (review
  checks each changed sentence against the code). Triage gains `E) docs`; drop moves to `F`. Retro
  files doc fixes in the code repo as `(docs)` items.
- Discovery (`pipelines/discovery.md`, `manage discover`): scheduled scanners file backlog items
  nobody wrote. `docs` finds docs that merges made stale, `standalone` reads base-branch CI, issues,
  dependency alerts, new TODOs, and lint drift, and `milestone` researches where the product stands
  in its field and proposes milestones, always asked. Intervals in `REPO.md` `discovery` (migration
  003), schedule in `discovery.json` via `scripts/discovery.sh`. `next` runs due scanners first; the
  question bot checks hourly and starts a drive for a due repo whose project has `driveOnAnswer`.
- `/code-factory:manage <slug>` on a slug with no project starts it (milestone stage `project`);
  `/code-factory:new-project` is now an alias for it and goes away next release.
- `manage plan` is gone. `run`'s reconcile now archives retired rows and prunes PROJECT.md
  `## Decisions` when the base branch moved, and records `lastBaseSha` so later passes skip the full
  PR check; `status` reports milestone coverage.
- `/code-factory:upgrade` brings a repo's state up to the installed plugin: it runs the pending
  `migrations/` in order, records `stateVersion` in `REPO.md`, and commits. The manager checks the
  version at start and stops when a required migration is pending. Migrations so far: 001 converts
  the state dir to a clone (required), 002 adds `triage.auto`.
- `scripts/code-repo.sh` finds the code repo from a state dir clone (its `code-factory.repo`
  config); `locate.sh`, `lock.sh`, and `drive-loop.sh` use it, since the clone's own git dir no
  longer leads back to the code repo.
- The state dir is now a standalone clone of `code-factory-state` (origin: the code repo's origin)
  instead of a git worktree, whose gitdir under `.git/worktrees/` a sandbox can mount read-only so
  state commits fail (#24). `/code-factory:init` converts an existing worktree in place with
  `scripts/migrate-state.sh`, keeping uncommitted state and task worktrees. A state or task-worktree
  commit that still fails with `Read-only file system` is reported under Needs you with the command
  to run, not retried.
- Work is organized into pipelines (`pipelines/`): milestone, standalone, debug, and retro. Each file
  holds the pipeline's stages, agents, owner questions, and what a drive does at each stage
  (`runs`, `board`, `interactive`); `manage.md` keeps the shared delivery gates and points each mode
  at its pipeline. `/code-factory:new-project` is now the milestone pipeline's `project` stage: it no
  longer asks for exit criteria (stage 0 drafts them), sets `questionBoard` before M1's criteria, and
  writes the step record so a drive can carry M1 on from the board.
- Pipelines pull tagged `BACKLOG.md` items: `(standalone bug)` and `(standalone chore)` become
  tickets at `run`'s reconcile, and `(debug)` items start the debug pipeline from `next`. Triage now
  tags items (`A) standalone bug | B) standalone chore | C) debug | D) milestone | E) drop`), and the
  new `REPO.md` `triage.auto: true` tags them with the recommendation without asking (a drop is still
  asked). `drive-loop.sh` counts backlog and RCA changes as progress.
- Bug and chore tickets outside milestones are called standalone tickets instead of the lane;
  backlog triage offers `A) standalone bug | B) standalone chore`. State files are unchanged
  (`milestone=none`).
- The question bot deletes a closed Discord thread `DISCORD_DELETE_CLOSED_HOURS` after closing it
  (default 24, `0` at once, `never` keeps it), so answered questions no longer pile up in the
  channel. Close times are kept in the bot's state file across restarts.
- The designer lists choices it settled under a new Defaults section, approved with the design in
  one answer; only choices it leaves open become board items (M8 and M9 had ten "all A, as written"
  taps).
- Board items that ask the owner to do something (repro, live check) carry a tappable skip; on skip
  the blocked work proceeds and the check goes to BACKLOG.md as an owner check.
- `new-project` asks every question in chat and turns on `questionBoard` only when it finishes.

- `retro` runs only in an interactive session: a drive pass puts "retro recommended" under Needs
  you instead, and retro proposals are discussed in the session, never filed on the board. Low
  proposals are listed, not asked, and stay in the report unless the owner picks one.

- The question bot reaches Discord through `HTTPS_PROXY` (or `ALL_PROXY`) when one is set, so it can
  start inside a sandboxed session. The start script says such a bot stops with the session, and its
  failure message names the proxy and the Discord hosts the sandbox must allow. Fixes #23.

- Board items are written for the owner's phone. A research agent drafts every board item, at a new
  `frame` depth for confirmations, which only rewrites the source for the owner. The question
  template gains rules and an example: the title names the decision, not a document; one decision
  per item, with bundles split; every option is a complete answer the owner can tap, so no
  "change: <what>"; entries are listed, never counted; no file must be opened to answer.

- Gates and cadence by work type. A Bug's regression test must fail at the base: the implementer
  runs it there and reports the failing assertion, and review checks that record and that the fix
  lands at the cause. A Chore skips acceptance-test; review instead checks that no visible behavior
  and no pre-existing assertion changed. Lane tasks never stack: they start from integrated work, get
  their own PRs on the base branch, and batch apart from milestone tasks. Lane chores wait while
  `REPO.md` `choreBudget` (default 2) or more open PRs wait on a human. The retro counts each Bug
  ticket's escape against the gate that missed it. The ticket template defines Priority as severity
  for bugs; nothing orders work by it yet.

- Drive passes keep agents in the foreground (#17). Under `claude -p`, a background agent still
  running when the pass ends its turn is killed about 10 minutes later. A lone agent now runs in the
  foreground, parallel agents launch together, and a pass never ends its turn with one running.

- Work types and the maintenance lane. Ticket `Type` is Feature, Bug, or Chore (Task and Sub-task
  are gone; a split keeps its parent's type), and `Milestone / criteria` becomes `Milestone`: one id
  or `none`, with the covered criteria only in the graph row. `Milestone: none` is a lane ticket:
  bugs always, chores unless they cover a criterion. Lane tickets skip design and planning; each
  backlog item gets one triage question (lane bug, lane chore, milestone, drop), filed by `run` when
  the board is on, and `next` runs lane rows before the milestone's next step, even with no
  milestone. Milestone criteria no longer take fix or debt items, and confirmed debug tickets go to
  the lane. ticket-lint checks Type, Milestone, and the graph row, and warns on the old fields.

- Removal is proven by a test or the typecheck, not a search (#18). A test that asserts absence names
  what is gone, so a code grep collides with it; search criteria are for doc and comment wording
  only. ticket, spec-gate check 2, review, and acceptance-test agree.
- Existing tests: the ticket agent searches the unit and acceptance tests for what Scope changes
  before stating the rule for existing tests, and may claim they are unaffected only when the search
  finds none (#19). Spec-gate runs the same search; review checks each edited pre-existing test
  against the rule; acceptance-test and suite classify a broken pre-existing test as impl-defect or
  stale-test when the rule covers it and spec-gap when it does not; the implementer applies the
  rule to acceptance tests too.
- Making a test able to fail is the implementer's job (#20). Tickets name the case and the break a
  test must catch, not its setup; spec-gate check 13 checks only mutation criteria and test cases
  that already hold at the base; review's NEEDS_SPEC for a test that cannot fail is limited to that
  case, and a vacuous setup is REQUEST CHANGES.
- acceptance-test runs on its frontmatter model, not a risk-picked one (#21).
- `ticket-lint.py` passes the blank `templates/ticket.md`: the template's Open questions guidance
  moved into a comment (its wording tripped the answered-question rule), and the template file
  skips the Risk value check. A real ticket with Risk unfilled still fails.
- `manage debug <bug>` runs an asynchronous debug loop for a bug with an unknown cause (#16). The
  new `debugger` agent does one pass per launch against `reports/<id>-rca.md` (new template
  `templates/RCA.md`): ranks hypotheses, takes the cheapest step that tests the top one (code and
  dependency source, a failing test, a `debug/<id>` branch whose preview deploy logs the suspect
  values, logs it can reach), and drafts a `repro` board item for any step only the owner can take.
  The answer starts the next pass. A confirmed cause becomes a Bug ticket whose Source is the RCA;
  the ticket agent copies its cause instead of re-deriving it. Caps: 6 passes, 3 round trips.
  Retro reads each RCA's Why it escaped.
- The Discord bot saves files the owner attaches to a reply under `reports/attachments/` and cites
  them in the answer; an attachment-only reply counts as an answer.
- Tickets gain an `Unverified assumptions` header field: external behavior the change relies on that
  tests only fake. Ticket writes it, the implementer adds what it finds, spec-gate check 15 flags an
  omission, and tech-lead turns each into a Preview checks item in the PR body. Spec-gate checks
  13-15 are renumbered 12-14.

- Knowledge about the code moves to the repo layer. `CONTEXT.md` (Component model, Key surfaces,
  Design docs, repo-wide Out of scope), `INVARIANTS.md`, `spec-checklist.md`, and `LESSONS.md` live
  in the state dir root and bind every project; a project's Purpose, Decisions, Open questions, and
  Out of scope move into its `PROJECT.md`. There is no project `LESSONS.md` any more. Migration:
  `manage` runs `scripts/fold-knowledge.sh` on its first run against an old state dir and commits the
  result.
- INVARIANTS, spec-checklist, and LESSONS entries take a `Paths:` line of globs; agents apply an entry
  only when the work touches a match.
- Retro gathers from every project in the repo, so a pattern in one project counts as evidence for a
  repo-layer fix.
- LESSONS entries carry `Retire when:`; the manager deletes an entry on merge once it holds and logs
  `lesson-retired`.
- Spec-gate drops its Lessons check (8); checks 9-12 become 8-11.
- `REPO.md` loses the unread `tracker` and `staging` blocks; `reviewBot` is optional and review skips
  its bot section without it.
- Stacking is footer-only: the `stacking` field and gh-stack linking are gone.

- The simplify brief loads common.md's simplify row (style sources, both LESSONS.md files) before
  running `/simplify`, so trims stop undoing house rules. Review in delta mode also checks every
  test file across the whole branch, so a rework that deletes or weakens a test outside the delta
  is caught.
- Root cause before fix: retro traces each pattern to its cause, says why every gate it passed
  missed it (absent rule, rule that did not fire, input never seen), checks the cause explains every
  occurrence, and tests the proposed edit against each before proposing; each pattern gets an `RCA:`
  line and confidence follows it. The ticket agent root-causes a bug (and other sites of the same
  defect) before scoping its fix, and on re-spec fixes why the ticket was wrong, not just the named
  case. The designer finds why a design allowed a failure before revising it.
- Retro gives each proposal a confidence (high, standard, low), and `REPO.md` `retro.autoFile` sets
  which confidences each layer files without the owner: by default high and standard engine
  proposals become code-factory issues and repo proposals become BACKLOG.md items; project proposals
  are always asked. Auto-filed items are logged and listed in the summary.
- New `REPO.md` `exemplars` field: canonical files per kind (unit test, acceptance spec, shared fakes
  module) that the implementer, review, and acceptance-test copy the shape of; review flags a copied
  fake as a `convention` finding. Init drafts exemplars and proposes missing best practices (shared
  fakes, a duplicate checker over test dirs, lint rules) as backlog items; retro prefers a tool rule,
  then an exemplar, then a gate edit, then a LESSONS line (#13).
- drive-loop waits for a usage-limit reset (capped by `CODE_FACTORY_DRIVE_LIMIT_WAIT`, default 6h)
  and redoes the pass without counting it toward the cap, instead of stopping after two failed
  passes (#15).
- Acceptance-test is never skipped when a diff adds or edits acceptance specs or the ticket calls for
  them; the test-only skip covers unit test files only (#8).
- Review: a test that cannot fail stays blocking even when the ticket prescribed it, other tests share
  the gap, or a mutation was caught elsewhere; a ticket that dictates one is NEEDS_SPEC; a dictated
  test states a precondition and before/after values; delta mode re-checks dictated tests (#14).
- Run log names and times come from `date` in the writing command, and resume picks the newest log by
  mtime (#9). EBUSY/EROFS worktree cleanup and a cleared `.git/config.lock` retry are not `issue:`
  lines (#12). Batch gates name reports `batch-<first>-<last>-<agent>-<n>.md`, and the simplify
  brief now names its report path (#11).
- `question-bot.sh start` waits for the bot to log in and fails loudly with the log tail when it
  crashes or hangs; the wrapper logs timestamped exits and signals. The manager puts the start
  command under Needs you when a sandboxed session cannot reach Discord (#7).

- Tickets state behavior and the cases that must hold, not guessed values. The ticket agent gives an
  expected value or exact message only when the design, CONTEXT.md, or an owner answer sets it, names
  the doc statement a change makes untrue instead of its replacement sentence, keeps current code
  names out of criteria, and folds re-spec findings in as rules rather than reviewer wording. Spec-gate
  flags unsourced dictated values (check 2), checks that what a ticket does dictate matches the code
  and can fail (check 14), and flags work another ticket throws away (check 15); the planner and
  ticket agent avoid such splits. A review `(text)` fix keeps every fact the current text states.
  Retro tags each Rework and Re-spec section `spec-wrong`, `spec-missing`, `impl`, `rebase`, or
  `owner-change` and reports the split.
- `REPO.md` `models` overrides the model the manager launches an agent on, per agent and
  optionally per risk tier (`review: sonnet`, `implementer: {high: sonnet}`).
- The manager lock is a session lease instead of a PID check. The hooks module renews this session's
  locks every 10 seconds and ends them with the session; `drive-loop.sh` renews its own. A sandboxed
  Bash call (its own PID namespace) no longer gets its lock deleted as dead by the status poll, and
  the 3-hour staleness rule is gone. New `lock.sh renew` and `end`.
- `drive-loop.sh` started by a relative path no longer fails to release its lock after it `cd`s
  into the repo.
- `init` appends the repo's CI type check (`tsc --noEmit`, `mypy`, ...) to `commands.lint` when CI
  runs it separately or `build` does not type-check, so type errors are caught before CI; subagents get
  no LSP diagnostics. The implementer runs `lint` after a signature change; the manager ignores the LSP
  diagnostics its agents' edits produce.

- Drive starts a new milestone through the board when `questionBoard` is true (#6): a new
  `milestone` step `0 criteria` drafts missing exit criteria and files their confirmation, the pass
  drains, and the answer resumes at design, so a drive loop now reaches the designer. Without the
  board, a new milestone stays terminal. Milestone close stays terminal: a due retro of the previous
  milestone is picked before the next one starts.

- Code-reading agents (implementer, review, acceptance-test, ticket, designer, planner) get the `LSP`
  tool, present only when an LSP plugin such as `typescript-lsp` is installed (#5). Implementer and
  review use it to find definitions and callers; subagents get no LSP diagnostics, so `lint` and
  `build` still catch type errors.

- Review inspects UI changes in a headless browser: it serves the task worktree with the new
  `REPO.md` `commands.preview` (init fills it in), loads the changed views at the ticket's widths, and
  checks overflow, overlap, mid-word wraps, and indistinct states, with screenshots. It still runs no
  test files.
- Review's worktree uses the local task branch; `origin/<branch>` does not exist before PRs open.
- spec-gate and ticket read an unintegrated dependency at its local branch tip.
- A third rebase-only rework is a human-stop.
- Simplified: one test-ownership rule and one EBUSY rule in common.md; rework kinds that leave
  `reworkCount` alone are listed together; review's text-only delta rule is shortened.

- Wall-clock cuts from the WOTR session timing review: only acceptance-test runs browser and
  end-to-end tests (review, implementer, and simplify no longer rerun them, except for a task that
  changes the harness); test commands run in the foreground under `timeout`, never polled in the
  background; the Batch gate launches as soon as a dependency-closed batch is `tested`, without
  waiting for sibling gates; a delta review after a text-only rework runs on `sonnet`.

- Retro 2026-11-10 engine proposals (#4): review never downgrades a test that cannot fail to a note,
  names the change a dictated test fails on, and blocks on visible UI defects; the launch prompt makes
  the report the deliverable; reports are never overwritten and batch reports are named by ticket
  range; spec-gate and ticket read code at `origin/<base>` or the Depends-on tip; a rework caused only
  by a sibling rebase does not bump `reworkCount`; a worktree remove or prune failing with EBUSY or
  EROFS is deferred cleanup, not an issue.

- Rule consistency: tech-lead blockers are a human-stop, not a rework; designer, planner, and retro
  are checked for their design, plan, or retro file instead of a report; "stop and ask" files on the
  board when `questionBoard` is true; a task blocked by a gate BLOCKER resumes at that gate, not the
  implementer; non-blocking notes route one way (re-spec, backlog, or dropped); review runs in delta
  mode after a text-only rework it bounced; implementer reads the milestone design; suite spec-gaps
  go through re-spec; ticket `designer` questions from a re-spec and planner `blocked-on:` outlines
  are routed; retro escape points include simplify and babysitter.

- Retro engine proposals are GitHub issue drafts (title, problem with evidence, suggested edit),
  never edits to code-factory. Retro mode files an approved one with `gh issue create` against the
  plugin's origin (default `NicholasKChoi/code-factory`) and logs the URL; it never edits plugin
  files from a project session (#3).

- Drive loop: a queued pass is no longer dropped. Each pass's `lock.sh release` removed the loop's
  manager lock, so the loop's next `lock.sh phase` failed (`NOT HELD`) and `set -e` killed it after
  pass 1. Passes now run with `CODE_FACTORY_DRIVE_PASS=1`: `lock.sh` treats the loop's lock as theirs
  without the start-time check (a sandboxed pass may not see the loop's process) and leaves its
  release to the loop. The loop's phase updates can no longer kill it, and an answer queued while
  the loop is ending starts it again.
- Closing board check: every mode re-runs `$B list` after its last step and before the final
  summary, and routes answers that arrived while it ran, instead of reporting them open.
- `question-bot.sh`: the bot's wrapper holds `bot.lock`, and `status`/`start` check that lock instead
  of the pid file, which a start from a sandboxed session filled with a PID from its own namespace
  (`status` said "not running" while the bot ran). `stop` kills only a PID whose command line is the
  bot. `drive-loop.log` lines from the bot carry a timestamp and the answered item.

- `drive` advances milestones. Each drive pass is `next`'s pick: `run`, or `milestone` resuming its
  recorded step or covering criteria of a milestone that already has tickets. Terminal phases end the
  drive: starting a milestone with no tickets (new milestone), the close-out `retro` (milestone
  close), and no milestone. Inside a drive, `milestone` files its step's questions and ends the pass
  instead of returning. New `drive once` runs one pass; `drive-loop.sh` runs `drive once` instead of
  `run`, and also counts a change to `checkpoint.json` `milestone` as progress.
- Ticket format is standardized and checked. New `scripts/ticket-lint.py` (no dependencies) checks
  header fields, section order, history headings, tags, On merge, and Open questions, and with
  `--graph` checks Risk against the graph row. History headings are now `## Rework N - <date>
  (<gate>)` and `## Re-spec N - <date>`, numbered by section count and appended oldest first, so
  `(rework N)`/`(respec N)` tags always resolve. The ticket agent lints as its last step and migrates
  old-format headings on re-spec; the manager lints after writing a Rework section and after each
  re-spec, and a lint fix is not a new re-spec round. Review no longer ticks criteria in the ticket;
  its report carries the per-criterion verdicts. `allow.sh` allows the lint.
- Tests that cannot fail: `references/common.md` "Tests" now rules out assertions on a state that
  already holds before the action and inputs a wrong implementation gets right, and makes a
  data-dependent test assert its precondition so a later data or tuning change fails it loudly.
  The implementer's and acceptance-test's mutation check must break a line the test reaches and fail
  on the assertion that names the behavior; their reports give the break's `file:line` and the
  failing assertion.
- `/code-factory:manage` with no mode now runs the new `next` mode: it finds the active milestone and
  does its next step (resume or start `milestone`, a `run` pass, planning uncovered criteria, or the
  close-out `retro`). It ends with no work only when the project has no milestone.
- `milestone` mode records its step and the board items it waits on in `checkpoint.json`
  `milestone`, and resumes there ("resuming M2 at step 2b; waiting on Q3") instead of looking like a
  restart. `status` shows it. Spec gaps and owner-only design questions go on the board the moment the
  planner returns, before anything else. The backlog question joins the design-approval round.
- The designer's first pass fills a new Criteria map (files, owning module, contracts, test approach
  per criterion) and Layouts section in `templates/DESIGN.md`, and runs a planner check before
  reporting, so the questions the planner used to raise reach the owner in the first round. The
  planner plans within both sections.

- With `questionBoard: true`, every manager mode files owner questions on the board, not just `run`,
  `drive`, and `babysit`. `milestone`, `plan`, and `retro` file a step's questions at once (approvals
  as `approve | change` items), finish the work that does not depend on them, and stop; the next
  turn picks up answers. Answers typed in chat are recorded with `board.py answer <id> chat` and
  routed like Discord answers. Every mode but `status` starts the bot. `AskUserQuestion` polls remain
  only for projects without a board. `/code-factory:new-project` sets `questionBoard: true` when
  `discord.env` exists.

- New `scripts/run.sh <dir> "<cmd>"` runs a command after REPO.md's new `commands.shellSetup` (nvm, a
  venv), and `scripts/serve.sh start|stop|status` starts a dev server in its own process group, waits
  for its port, and stops it. `references/common.md` sends toolchain commands and dev servers through
  them. In one repo's transcripts subagents ran `nvm use` about 2850 times and hand-rolled about 2860
  dev-server starts, chains the permission checker often cannot parse.
- New `scripts/allow.sh [--with-run]` merges allow rules for the plugin scripts and the state dir
  into `.claude/settings.local.json`; `/code-factory:init` offers it and detects `shellSetup`.
- New `scripts/lock.sh`: one manager per project. `/code-factory:manage` takes the lock in every mode
  but `status`, records its phase, and releases it at the end; `drive-loop.sh` holds it across its
  passes, so an interactive manager and a drive loop no longer run on the same project at once. A
  lock whose process died is taken over.
- The plugin ships a mod (`hooks/register.ts`) that adds a dim label to the prompt footer in repos
  with a code-factory state dir: `◇ factory: idle`, or `◆ factory: <slug> <mode> · <phase> · <age>`
  for each running manager. `/code-factory:managers` lists managers on every repo.
- Agents follow a new Shell commands section in `references/common.md`: files go through
  Write/Edit, never heredocs or redirects; Bash calls stay one plain command; no `sleep`, `pkill`,
  glob or symlink `rm`, or `curl`; scratch files go in the scratchpad, not an unset `$TMPDIR`. In a
  strategy-game-sim run, a tech-lead heredoc report write and a symlink `rm` each stopped for the
  owner's approval in the manager session. The research agent's `$TMPDIR` scratch dir is now the
  scratchpad.
- The question bot mentions the owner in each new thread's first message, so Discord adds them to
  the thread and pings them. Before, a new thread notified only its members, so whether a question
  reached the owner depended on their channel notification settings.
- With `questionBoard: true`, `run`, `drive`, and `babysit` file every owner question on the board
  even in an interactive session; polls are for other modes or boardless projects. Load state says
  so up front, and the run log records `questionBoard:` in its header so the rule survives `/clear`
  and compaction. A strategy-game-sim `run` had asked by poll while the bot was running.

- From the strategy-game-sim re-specs, many caused by numbers that went stale or were wrong.
  Ticket criteria state rules and properties: no match counts, no hand-computed simulation outputs
  (the test pins what the engine returns and the implementer records it), and no closed lists of
  exports, tests, or files. Spec-gate flags any of these as a gap.

- From the strategy-game-sim reworks, where about half the required fixes were doc wording. The
  implementer reports Doc claims (each doc or comment sentence it added, with the code that makes it
  true), and review checks that list. Tickets keep measured results out of docs and in the report and
  PR body. Review checks its replacement text against the code and the product's display format.
  Rework Required fixes hold only blocking findings; non-blocking notes go to the backlog.

- Text-only rework: review gives the exact replacement text for findings whose fix is wording only
  and marks them `(text)`. When every blocking finding is `(text)`, the implementer applies them
  verbatim, `reworkCount` is not bumped, and review re-checks in delta mode.
- Tests of a visual state assert what is rendered (computed style, visibility, text), not only the
  class or attribute meant to cause it (common.md `## Tests`, acceptance-test).
- Tickets name code by file and symbol, never by line number, describe code from unmerged
  dependencies as its end state, and give the exact text of user-facing messages.
- The designer writes UI behavior rules: what each state visibly changes, invalid input per control,
  and keyboard behavior.
- The manager reruns an agent once when it returns without its report, logs an `issue:`, and stops
  that step on a second miss.

- `drive-loop.sh` loads its own plugin with `--plugin-dir` when code-factory is not installed, so the
  question bot no longer needs a wrapper `CLAUDE_BIN`. Passes run with `stream-json`, and a pass that
  fails (CLI error, error result, or `/code-factory:manage` not loaded) no longer counts as a pass
  that changed nothing: it is retried once after `CODE_FACTORY_DRIVE_RETRY_WAIT` seconds, and a second
  failure in a row, or a missing plugin, stops the loop with exit 1 and leaves the answers queued.
- Tests are written once: cases differing only in input and expected value go in one table, setup
  shared by three or more tests goes in a helper, and data-file tests loop over entries (common.md
  `## Tests`). Review blocks three or more such copied test blocks as a `convention` finding.
- In interactive sessions the manager asks owner questions as `AskUserQuestion` polls, up to four
  per call, with the recommended option first; open-ended questions stay in chat.

- Every PR Review focus entry links the test that pins it. When the tech-lead finds no such test, it
  opens nothing and returns NEEDS_SPEC with the test case to add; the manager re-specs those tasks.
  Tickets name a test case for logic a reviewer would check by eye.
- New `REPO.md` `schemaLibrary` and common.md `## Input validation`: input at a trust boundary with
  more than 5 fields or any nesting is validated with a schema library and typed from it, not by
  hand. The first ticket that needs it adds the stack's standard. Ticket, spec-gate (check 13),
  implementer, review, designer, and init follow it.

- `criticalPaths` entries can name `symbols` (functions, types) with a `why`. A ticket is high risk,
  and a PR at least medium merge risk, only when it changes a listed symbol's behavior or signature,
  not when it merely touches the file. Bare globs still cover whole files. Init drafts symbol entries.

- Retro proposals from strategy-game-sim. Tickets that change a default or add behavior existing
  tests assert is absent state a rule for those tests (the changed behavior's tests get new values,
  others pin the old setting), and spec-gate checks it. The implementer runs the full unit suite
  before handoff and lists every pre-existing test it edits. Ticket and spec-gate check search, diff,
  and test criteria against the end state Scope requires, not only today's code. Review blocks on a
  doc sentence the diff edits that the code contradicts and on a test whose name overstates it.

- Agent rules made consistent. Only the manager writes `TASK-GRAPH.md`; it sets `ready` once
  dependencies allow, `in_progress` at implementer launch, and routes `bounced`, an acceptance-test
  BLOCKER, and an environmental suite failure. Tickets gain an `Invariants` field (spec-gate check 4)
  and mark each open question `owner` or `designer`. Delta-mode review and acceptance-test also
  re-check `(respec N)` criteria, and the implementer handles a re-spec on an existing branch. The
  ticket agent's mutation worktree moves under `worktreeRoot` so cleanup finds it. The model rule
  names research and tech-lead as manager-set. Retro escape points include designer, planner, and
  ticket.

- `scripts/drive-loop.sh <PROJECT_DIR>` runs manager `run` passes as fresh headless sessions
  (`claude -p`, Sonnet by default) until a pass changes neither the graph nor the board, one loop per
  project, logging each pass's session, cost, and headline to `reports/drive-<time>.md`. New
  `PROJECT.md` `driveOnAnswer` (default `false`): when true, the question bot starts the loop on each
  owner answer, a minute later so answers sent together share a pass.
- `drive` no longer stops at an owner question when `questionBoard` is true.

- `scripts/question-bot.sh start|stop|status|forget` runs the Discord bot in the background: it sets
  up discord.py on first start, serves every registered board from one process, restarts it when the
  board set or plugin version changes, and restarts it after a crash. `run`, `drive`, and `babysit`
  start it when `questionBoard` is true.

- Fewer Opus implementers on new work. The default `strongModelTriggers` count a contract only when
  it changes one current callers depend on (a new contract the design already names does not count),
  raise the line trigger to 250 and leave out UI components, tests, schema JSON, and data, and narrow
  the invariant and control-loop triggers to changed behavior. A re-spec that only applies a gate's
  own wording fixes runs on Sonnet.

- Discord question bot: `bot/discord_transport.py` opens one thread per board item in a channel,
  with a button per option (the recommendation highlighted), records only the owner's replies and
  taps, catches up on replies sent while it was down, and archives a thread when its item is
  deleted. `bot/run.py` runs it for one or more boards, reading the token, channel, and owner from
  `~/.config/code-factory/discord.env`. Setup is in the README.

- New `PROJECT.md` `questionBoard` (default `false`). When true, `run`, `drive`, and `babysit` file
  owner questions on `QUESTIONS.md` with `bot/board.py` instead of stopping, keep working on tasks the
  questions do not block, and every mode starts by routing answered items and deleting them.

- Fewer re-specs from design churn. The designer writes behavior rules (ordering, conflicts,
  repeats, no target, pause/cancel/failure; new `## Behavior rules` table in `templates/DESIGN.md`),
  drops the ~150-line cap, and answers every raised design question in one pass. The planner lists
  each outline's design questions, and `milestone` runs one designer pass on them before any ticket is
  written. Ticket waves batch their designer questions, and the manager holds re-specs until the last
  designer pass returns.
- Re-specs that only fold in decided answers or design changes run on sonnet; re-specs from gate
  findings or rework stay on opus.

- Implementer and acceptance-test break the code under each test, confirm it fails, undo the break,
  and list these mutation checks in their report.
- Spec-gate item 12 and a matching ticket rule: every doc the change makes untrue is fixed within
  the ticket.
- The designer runs a completeness check before reporting: starting state, the input behind each
  error code, first and last samples, and every allowed value present in its type.
- Reports: a general rule against writing report files does not cover the manager's report, and the
  report is written before the agent removes any worktree or scratch folder.
- No agent runs with `isolation: worktree`, whose sandbox kept suite from writing its report and
  acceptance-test from committing to the task branch. Acceptance-test works in the task worktree;
  review, suite, rebase, and babysitter add detached scratch worktrees under `worktreeRoot` and remove
  them after the report. The babysitter no longer checks the head branch out by name.
- `run`, `drive`, and `babysit` remove scratch worktrees left by an interrupted pass at the start and
  log a `cleanup:` line.
- Suite and implementer compare the installed runtime with the repo's declared version (`engines`,
  `.nvmrc`, `.tool-versions`, ...) and report a mismatch with the install command; the manager lists
  it under Needs you.
- `scripts/pr-comments.sh` drops the `-c` flag `gh api` rejects and also prints conversation
  comments (`kind: "conversation"`).

- New per-project question board `QUESTIONS.md` (`templates/QUESTIONS.md`) and `bot/board.py` to
  read and edit it (`list`, `get`, `add`, `set`, `answer`, `delete`). Writes are locked and atomic,
  ids are never reused, and an answer from a stale thread or for a deleted item is refused. `add` and
  `set` gloss each bare id in `blocks` with its title from the graph, archive, or milestones. Items
  stand alone on a phone: options name their tradeoffs, and the body holds at most three findings. It is the
  base for the Discord question bot; the manager does not use it yet. Tests:
  `python3 -m unittest discover -s bot/tests`.
- `bot/sync.py` keeps the board and a chat transport in step: posts new items, closes threads of
  deleted ones, records only the owner's replies and button presses, catches up on replies missed
  while down, and calls a hook when an answer lands. `bot/fake.py` is a terminal stand-in for
  Discord to try it without a server.
- New `REPO.md` `questionResearch` (`none | low | medium | high`, default `none`) and `research`
  agent: before asking the owner a decision question, the manager runs one researcher per question
  (low: repo only on haiku; medium: adds web on sonnet; high: adds extended search and scratch
  experiments on opus) and asks with its options and recommendation. Confirmations are asked as is.
- `plan` and `milestone` triage `BACKLOG.md`: the owner picks which items join the milestone. Agents
  report out-of-scope findings and the manager appends them to the backlog.
- `plan` reconcile deletes CONTEXT.md Decisions lines that a merged design doc or API schema change
  now states.
- `scripts/graph.sh archive <id>` moves a retired row to `ARCHIVE.md`, refusing one a live row
  depends on. `plan` retires rows with it.
- Reports: the manager passes an absolute report path and saves the returned text when the file is
  missing. Every agent writes its report, read-only ones included (they now have the Write tool),
  and never inside a worktree.
- New `REPO.md` `autoMerge` (`maxMergeRisk`, `requireChecks`, `method`, `admin`): when set, the
  manager merges PRs at or below that merge risk once every gate and check passed. Empty by default.
- The ticket agent runs its count, search, and mutation criteria before handing back.
- Acceptance-test is skipped for diffs that change only tests, at any risk.
- CONTEXT.md `## Decisions` holds only cross-component rules no design doc states (no ticket keys, PR
  numbers, or history). `plan` step 3 prunes lines a design doc now states or that name closed work,
  and a ticket's `On merge` can delete the Decisions line it writes into a repo doc.
- Every agent stops the servers and browsers it starts before reporting back, kills spawned process
  groups, and bounds waits with `timeout` (`references/common.md` `## Processes`).
- The manager keeps a run log in `reports/run-<timestamp>.md` (gate returns, owner asks, factory
  issues) and builds its final summary from it in a fixed order: headline, needs you, PRs,
  progress, next, factory issues. Each PR in it carries the tech-lead's merge risk and review focus.
  Retro reads the logs' `issue:` lines.
- PR bodies open with a merge-risk rating (low, medium, high, from stated factors) and up to three
  review-focus line ranges, or `No hotspots:` with a reason when none qualify.
- The manager deletes the acceptance-test and suite worktrees (and the harness's scratch branch)
  after each reports back.
- New `designer` agent: each milestone gets a technical design (modules, contracts, extension points)
  that the owner approves before planning. Planner, ticket, spec-gate, and review check against it.
- Owner answers live in one place: re-specced into the ticket, the design, or one line in CONTEXT.md
  `## Decisions`. Re-spec rewrites the ticket in place; no appended notes sections.
- Tickets that share a contract are written in dependency order, and read their dependencies' names.
- `scripts/graph.sh` reads and edits TASK-GRAPH.md rows by column name; the manager and agents use it
  for every graph write.
- `run` reconciles merges first. A ticket's new `On merge` field lists state-dir updates (such as
  `commands.unit`) the manager applies when it integrates.
- Acceptance-test skip rules cover docs-only changes, harness-building tickets, and no harness. Suite
  falls back to build and lint when `commands.unit` is empty, and removes its scratch worktrees.
- Planner lists environment prerequisites for new tools; implementer checks them first and reports
  `blocked` with a working install command.
- Implementer reverts incidental tool changes (lockfile metadata, unrelated reformatting) before
  handoff.
- Init stops Vercel from deploying the state branch with a `vercel.json` on that branch.
- Merge spec-review and code-review into one `review` agent; it also reads REVIEW.md.
- Per-ticket risk tier (`low | standard | high`) drives models and which gates run.
- Reworks re-run only the bouncing gate in full; the others check the delta. `reworkCap` 3,
  `respecThreshold` 2.
- CI is watched by `scripts/ci-wait.sh`; the babysitter runs only on a red result.
- Agents load only the files their role needs and write full reports to `reports/`.
- Cheaper default models: haiku for suite and babysitter, sonnet for spec-gate, acceptance-test,
  ticket, and implementer.
- Simplify runs once per batch; tech-lead runs a reduced check on all-low-risk batches.
- Per-repo `babysit` switch in REPO.md to turn CI watching off.
- Native GitHub stacks (`stacking: gh-stack`), now the default.
- State dir defaults to `<repo>/.claude/code-factory` so sandboxed sessions can write it; legacy sibling dirs
  are still found and init offers to move them.
- Init: review checklist is review steps grouped by area, not a bug list. Review reads code;
  acceptance exercises behavior. Defects and missing docs or harnesses go to `BACKLOG.md`, which
  new-project turns into tickets.
- Retro gathers PR comments with `scripts/pr-comments.sh` and runs at cap hits and milestone close.
- REPO.md review checklist drafted by init for the repo's stack.
- `.github/workflows/ci.yml` runs `commands.lint`, `commands.unit`, and `commands.acceptance` on every
  PR and push to `main`, so PRs carry a check and `autoMerge.requireChecks` can pass.

## 0.1.0

- Initial engine: manager, init, new-project commands; 12 agents; templates; state-dir scripts.
