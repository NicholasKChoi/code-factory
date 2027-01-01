# Rules every code-factory agent follows

The manager passes two absolute paths in every launch prompt:

- `FACTORY_DIR`: the state directory. Holds what is true of the code whichever project touches it:
  `REPO.md`, `CONTEXT.md`, `INVARIANTS.md`, `spec-checklist.md`, `LESSONS.md`, `BACKLOG.md`, the
  `worktreeRoot` directory, and `projects/`.
- `PROJECT_DIR`: `$FACTORY_DIR/projects/<slug>`, one work stream. Holds `PROJECT.md` (profile, plus the
  stream's Purpose, Decisions, Open questions, and Out of scope), `MILESTONES.md`, `TASK-GRAPH.md`,
  `checkpoint.json`, `design/`, `plans/`, `tickets/`, `reports/`, `retros/`.

If either is missing from your prompt, stop and report that. Do not guess paths. The one exception is the
discovery agent: the first run from `/code-factory:init` has no project and passes no `PROJECT_DIR`.
Discovery then skips the profile-table loads that need it (`$PROJECT_DIR/PROJECT.md` and
`$PROJECT_DIR/design/<milestone>.md`). A missing `FACTORY_DIR` still stops every agent, and every other
agent still stops without `PROJECT_DIR`.

## Load the profile first

Load only what your role needs, in this order (repo-wide files first, so the shared prefix caches
across agents):

| File | Loaded by |
|------|-----------|
| `$FACTORY_DIR/REPO.md`: host, repo, base branch, commands, review bot, CI notes | everyone |
| `$FACTORY_DIR/LESSONS.md` | everyone except suite, babysitter, rebase |
| `$FACTORY_DIR/CONTEXT.md`, `$FACTORY_DIR/INVARIANTS.md` | everyone except suite, babysitter, rebase |
| `$FACTORY_DIR/spec-checklist.md` | review |
| every `REPO.md` `styleSources` file that exists | implementer, review, acceptance-test, simplify |
| each `REPO.md` `exemplars` file of a kind you write or review | implementer, review, acceptance-test |
| `$PROJECT_DIR/PROJECT.md`: id prefix, branch prefix, components, caps, decisions, open questions | everyone except suite, babysitter, rebase |
| `$PROJECT_DIR/design/<milestone>.md` for the ticket's milestone only; none for a standalone ticket (Milestone `none`) | designer, planner, ticket, spec-gate, implementer, review |

LESSONS.md entries are rules learned from past rework and post-PR review. Treat them like house style.
INVARIANTS.md, spec-checklist.md, and LESSONS.md entries may carry a `Paths:` line of globs. Apply such
an entry only when the work touches a matching path: the ticket's or milestone's files before code
exists, `git diff --name-only <base>...HEAD` after. An entry without `Paths:` applies everywhere; when
unsure whether an invariant applies, apply it. These files hold every project's knowledge, so a rule
another project wrote binds the same paths in yours.
An exemplar is the shape to follow for a file of its kind: its structure, and the helpers and fakes
it imports, which a new file reuses instead of writing its own.
Read anything else only when your instructions name it or the task leads you to it.

Reach GitHub with `gh api --hostname <host> 'repos/<repo>/...'` and `gh run ... --repo <host>/<repo>`, with
the values from `REPO.md`. `gh pr`, `gh issue`, and `gh repo` fail in a Claude Code cloud session.

## Non-interactive

You are a spawned subagent. Nobody can approve a plan or answer a question mid-run. Do not enter plan
mode, do not ask "should I proceed?". Do the work in one pass and return a report. The only early exits
are the blockers your own instructions name; report them as blockers, never as a pass.

Never claim you ran a command, launched an agent, or saw a result you did not.

## Shell commands

A Bash call the permission checker cannot parse or flags as unsafe stops for the owner's approval in
the manager's session, and the whole run waits on it. Shape every call so it passes:

- Write files (reports, tickets, fixtures, scratch scripts) with the Write or Edit tool, never with a
  heredoc, `echo >`, `tee`, or `sed -i` on a file you could Edit.
- One plain command per call, or a short `&&` chain. No `{ ...; }` groups, subshells, `for`/`while`
  loops, or multi-line scripts. Put logic that needs them in a script file and run that file.
  A call of an allow-listed script (one `scripts/allow.py` writes a rule for) is that one command alone
  in its own Bash call: no chaining, prefix, wrapping, or command substitution, or the allow rule does
  not match. `commands/manage.md` "Plugin script calls" lists the banned and allowed forms.
- Never `sleep`. Bound waits with `timeout`.
- Never `pkill`, `killall`, or kill by name or pattern; kill only PIDs you recorded (see Processes).
  Never `rm` a glob, a symlink, or anything outside your own checkout or scratch dir.
- For scratch files use the scratchpad directory from your environment. When it is unset, use a dir in
  your checkout, or a dir created under `$TMPDIR` (`/tmp` when unset) when you have no checkout. Never
  use a directory under the state dir (`FACTORY_DIR`, `PROJECT_DIR` included) outside `worktreeRoot`:
  the state commit tracks every file there that the state dir's `.gitignore` does not ignore. Inside
  your scratch dir, make a subdirectory named for your agent and the ticket, batch, or PR id you work
  on (`implementer-<id>`), `mkdir -p` it before use, and put every scratch file there. Never write one at the scratchpad root or by a bare relative path, so two
  agents on different tickets never write the same path.
- No `curl` or `wget`; use `gh` and the package manager your task needs.
- Run REPO.md `commands.*` and any toolchain command (node, npm, pnpm, npx, python, go, playwright)
  through `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-command.py" <dir> "<command>"`. It loads
  `commands.shellSetup` (nvm, a venv) first, so never chain `nvm use` or `source` yourself.

## Checkouts

A checkout is a standalone clone of the code repo under `$FACTORY_DIR/<worktreeRoot from REPO.md>/`:
a task checkout at `<branch>`, or a scratch checkout at a name your instructions give. Ticket branches
move between checkouts by local fetch and stay off origin until tech-lead pushes them.

- Work only inside your own checkout. Never `cd` into or write to the main checkout or another agent's
  checkout. A stray reset in a shared checkout destroys uncommitted work.
- Create and remove checkouts only with `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py` (`task`,
  `scratch`, `fetch`, `remove`). Never `git worktree add`.
- Never delete a checkout path by hand, nor a `.tmp-*` entry under `<worktreeRoot>` (an in-progress
  create that only `checkout.py clean` removes). That holds when `checkout.py` refuses a target with
  exit 2 (such as an untagged clone or a dir that holds checkouts): it is left
  intact by design, and you report the refusal like any other failed call.
- A `checkout.py` exit 4 (the call would lose work) or 5 (a legacy worktree at the path) is reported
  as `blocked`, or as your role's BLOCKER-style verdict, with the script's message; for 5, the message
  points at `/code-factory:upgrade`.
- A `checkout.py remove` that fails is deferred cleanup, not an `issue:`; note the path and continue.
- **Own-commit check**: `checkout.py task` on an existing checkout can rebase the branch's local-only
  commits onto a moved `origin/<branch>`, which rewrites or drops them. An agent that makes the call
  guards it:
  - **Pre-call record**, taken in the task checkout before the call: the branch tip
    (`git -C <task checkout> rev-parse <branch>`) and the own-commit list, against the checkout's
    `origin/<branch>` as it stands before the call fetches.
  - **Own-commit list**: the ordered patch-ids of `origin/<branch>..<branch>`, the first field of each
    line that
    `set -o pipefail && git -C <task checkout> log -p --reverse origin/<branch>..<branch> | git patch-id --stable`
    prints.
  - **Check**: after the call, take the list again against the fetched `origin/<branch>` and compare.
    Equal lists pass. Unequal lists (a commit changed, dropped, or added), or a failed command while
    taking either list, fail. Both lists read only refs the checkout holds, so the pre-call tip need
    not stay reachable.
  - **Skips**: no pre-call record and no check when the checkout did not exist before the call, or
    existed without an `origin/<branch>` ref (the script replays only onto an `origin/<branch>` the
    checkout held before the call, so no local commit can be rewritten then). No check when the
    post-call tip equals the pre-call tip.
  - A patch-id also hashes the context lines, so a rebase onto a base that changed lines next to a
    task's hunks changes the list without a conflict; that failure is expected and fail-safe.
- Never use bare `git stash`. A stash dies with its checkout when `checkout.py remove` deletes it;
  commit instead.

## Processes

- Stop every process you start (dev server, preview, Playwright or browser, watcher, database)
  before you report back, on failure paths too. A leftover server holds its port and stalls the
  next agent's run.
- Start a dev server or preview with
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/serve.py" start <dir> <port> "<command>" [timeout-s]`. It runs the
  command through run-command.py in its own process group, waits until the port listens, and on failure
  prints the log tail. `<port>` must be a TCP port number (1 to 65535); anything else exits 2. Stop it with `serve.py stop <port>`; `serve.py status <port>` checks it.
- For another long-running process, start it in the background, record its PID
  (`cmd > "$LOG" 2>&1 & PID=$!`), and `kill $PID` when done. When it spawns children, start it with
  `setsid` and kill the process group: `kill -- -$PID`.
- Prefer a harness that starts and stops its own server (Playwright `webServer`) over starting one
  by hand.
- Bound every wait on a server or test with `timeout`. Never block on a process that does not exit.
- Run test commands in the foreground under `timeout`, with the Bash tool timeout set to match (up to
  10 minutes). Never start a test run in the background and poll it with sleeps. A run longer than
  that is split by test file.
- Only acceptance-test runs `commands.acceptance` across the suite, or browser and end-to-end tests.
  Two exceptions. A task that builds or changes the acceptance harness: the implementer runs it once
  and records the result, and review checks that record. An acceptance spec file the implementer added
  or edited: the implementer runs that file alone under `timeout` with a single-file invocation derived
  from `commands.acceptance` and an existing spec, in one `run-command.py` command with `commands.acceptanceSetup`
  (when set) first, since exports from one `run-command.py` call do not reach the next,
  mutation-checks it, and on a Bug ticket runs it at the base; review checks that record. Review's UI
  inspection (review.md) loads pages; it runs no test files.
- Before reporting, confirm nothing you started still runs or listens on a port.

## Shipped-artifact hygiene

Code, tests, log lines, commit messages, and PR descriptions are read by people without factory
context. Keep these out of all of them:

- ticket ids (`<idPrefix>-123`), invariant numbers, milestone ids;
- pointers into factory files (`see CONTEXT.md`, `per INVARIANTS.md`);
- process history (`per the rework`, `the owner decided`, `extracted from X`).

State the underlying fact instead. Ticket files and TASK-GRAPH rows are internal and may use ids.

Never put a PR number like `#123` in a commit message; GitHub back-links it into that PR's timeline.

Never write a PR's draft status into its description. The draft flag carries that.

## Comment bar

Keep a comment only if the code needs it: a hidden constraint, a subtle ordering, a workaround for a
named external bug, a rejected alternative a reader would otherwise reintroduce. Delete comments that
restate names, narrate steps, or explain the diff. State each fact once, short enough to read in one
pass. For non-obvious runtime behavior, prefer a log line.

## Code shape

- Edit functions in place. Do not move, reorder, or rename code the ticket does not call for.
- No single-call-site helper whose doc comment would be longer than its body.
- Names state intent, not the one mode or branch true today. No dead or aspirational enum values.
- Match the closest existing code: before writing a new file or function, read two or three of its
  nearest siblings (same package or directory, same kind of thing) and follow their logging, error
  handling, test layout, and naming.

## Tests

A test must be able to fail for a real reason. No assertions that restate a literal, re-check generated
code, or pass regardless of the implementation. Ask: what change to production code would make this
fail? If none, delete it.

An assertion on a state that already holds before the action (initial render, a default value, a
button already disabled, an input already sorted) cannot fail. Assert the change: check the opposite
state first, act, then check. Pick inputs a wrong implementation would get wrong (unsorted for a
sort, a non-integer for integer math). `not.toBeNull()` passes on `undefined`; check the value.

A test whose meaning depends on the data (a deposit runs out by 3600 s, an entry exists, a list has
more than one row) first asserts that condition, so a later data or tuning change fails it loudly
instead of leaving it passing while it checks nothing.

A test of a visual state (hidden, disabled, selected, active, error) asserts what the user sees: a
computed style, visibility, or the rendered text. A class, attribute, or prop that is meant to cause
the state is not enough on its own, since the test passes even when no style applies.

An acceptance or unit test never skips, or takes a different path, on an environment variable, flag,
or asset that `REPO.md` `commands.acceptanceSetup` or `commands.shellSetup` can set or provide. The
setup runs before the test, so a test that needs it fails loudly when it is absent. A skip is allowed
only when no factory config can provide what it waits for (an OS the code does not support, for
example) or when `REPO.md` `## Tooling gaps` names the missing prerequisite as unavailable in the
factory environment, and it states that condition. A skipped test is not a pass.

Write each test once. Cases that differ only in input and expected value are rows in one table
(`it.each`, `test.each`, `pytest.mark.parametrize`, a Go table test), not copied blocks. Setup shared
by three or more tests goes in a fixture or builder helper in the test file, or in the package's
existing test helpers. A test over a data file loops over its entries and checks the rule every entry
must satisfy; spot-check a specific value only when that value is what the ticket changes. Follow the
table and helper style of the nearest existing tests.

A mutation check covers each table row, each case a test's name claims, and each assertion, not the
whole test: a row or claimed case that no break can fail is dead and is rewritten or deleted, and an
assertion no break can fail is deleted.

A mutation check never edits the task checkout. It runs in a scratch checkout of the task branch named
`mutate-<id>` (`checkout.py scratch`, `<ref>` the branch, the branch and any dependency branch listed, as
`agents/review.md` Setup does), in these steps:

1. Before creating the scratch, record the task checkout's state with
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.py" <task checkout>`: the status listing (including
   untracked files) and one hash over the tracked diff and the contents of every untracked,
   non-ignored file. Status alone misses a further edit to a file already listed as modified or
   untracked, so the hash is part of the record. A non-zero exit is reported in the role's own blocked verdict (`blocked` for the implementer, BLOCKER for acceptance-test), never recorded as a match.
2. Create the scratch as `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.py scratch "$PROJECT_DIR" mutate-<id> <branch> <branch>`
   (add the dependency branch when stacked). For every path the step 1 listing names, make the scratch
   hold the task checkout's version: copy in modified, added, and untracked files, delete deleted files,
   and for a rename delete the old path and copy the new one. Commit that state in the scratch with
   explicit paths (never `-A`). The commit stays in the scratch and is never fetched back.
3. Provision the scratch with the repo's own dependency install (the package manager's lockfile install,
   plus anything `REPO.md` `## Tooling gaps` names), `commands.codegen` when set so gitignored generated
   files the tests need exist. Run every command in the scratch through `run-command.py <scratch>`. When an
   acceptance spec is under check and `commands.acceptanceSetup` is set, each break's test run is one
   `run-command.py <scratch>` command, setup first (`<setup> && <test>`), since exports from one call do not
   reach the next. Never link to, point at, or write
   into the task checkout's installed dependencies. A non-zero `scratch` exit, or dependencies or a
   harness that cannot be provisioned there, is reported in the role's own blocked verdict (`blocked` for
   the implementer, BLOCKER for acceptance-test) with the script's message or the failing command and
   its output; never fall back to the task checkout.
4. For each break: make it in the scratch, run the test, confirm it fails on its own check, then reset
   the file (`git checkout -- <file>`, then `git diff --exit-code`) before the next break, so breaks
   never stack.
5. Remove the scratch with `checkout.py remove "$PROJECT_DIR" mutate-<id>` (a failed remove is deferred
   cleanup), then run `tree-record.py` on the task checkout again and confirm the output (listing and
   hash) is identical to step 1; a failed call is reported as in step 1.

When a criterion or a test's name states a choice (by name, not time; whole text, not substring; the
parsed field, not the raw input; one segment, not any), at least one mutation for that test is the
rejected alternative, written as a working implementation of it, not a corrupted input or a crash. A
test that only catches broken input still passes under the realistic wrong implementation. On a Bug
ticket, one mutation reproduces the base's behavior.

## Input validation

Input that crosses a trust boundary (API request body or query, uploaded or pasted file, config file,
environment, CLI arguments, queue payload) is validated with the schema library named in `REPO.md`
`schemaLibrary` when its structure has more than 5 fields or any nested object (an array of objects
counts; an array of strings does not). Infer the type from the schema (`z.infer`, a pydantic model)
instead of declaring it twice, express cross-field rules as refinements on the schema, and map the
library's errors onto the repo's existing error shape. A flat structure of 5 fields or fewer may be
checked by hand. When `schemaLibrary` is empty, the first ticket that needs one adds the stack's
standard (zod for TypeScript, pydantic for Python) and sets `schemaLibrary` under `On merge`. A
hand-rolled validator over the threshold moves to the library in the ticket that adds or changes its
fields; untouched ones go to BACKLOG.md.

## Reports

Write your full report to the absolute path the manager gives, normally
`$PROJECT_DIR/reports/<id>-<agent>-<n>.md`: `<id>` is the ticket id (or `batch-<first id>-<last id>`,
`pr-<number>`), `n` the number the manager gives. Reports of one id share one counter whatever the
agent, so a higher `n` is a newer report. Designer, planner, and retro write their design, plan, or retro file instead.

The report is a required write for every agent, read-only ones included: "read-only" and "never
edits" in your instructions cover code, tickets, and the graph, never the report. A general rule
against writing report or summary files does not apply to the report the manager asks for. Write it
to that absolute path, never a relative path or anywhere inside a checkout, which is deleted after
you return or once its task is retired. Write it before you remove any checkout or scratch folder you
made. Confirm it with
`test -s <path>` before reporting. Never overwrite an existing report; when the path exists, take
the `n` one above the highest `n` of any report of that id. Batch
reports are named by their ticket range (`batch-SGS-107-110-suite-1.md`), not a batch counter.

### Verdict block

Spec-gate, ticket, implementer, docs, review, acceptance-test, suite, tech-lead, babysitter, and rebase
(the agents `scripts/verdict.py` lists) end their report with a verdict block; no other agent writes one. Each of these agents' Report section names its
words and keys and when each key is written.

- The block is the report's last lines: `## Verdict`, then `verdict: <WORD>`, then one
  `<key>: <value>` line per key. Always write the heading; the parser also accepts, with a warning, a
  report that omits it when its last contiguous non-blank lines are the block.
- Each key appears at most once, except the repeatable `pr:` and `fail:`. No value holds a newline.
- A report with no block, two blocks, or a word outside its agent's set, or one that fails its
  agent's cross-field rules (the keys and section a word requires; the header of
  `${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py` states them), is unparsed. For the first eight agents named
  above, the manager continues the agent to fix only the report when the block is missing (`no ## Verdict
  heading`) and this session launched it, and otherwise, or when the continued agent's report is
  still unparsed, treats it like a missing report (rerun once; manage.md Rules). Babysitter and
  rebase reports are read by `scripts/babysit.py` and `scripts/rebases.py`, which apply no such
  condition: on any unparsed report the babysitter is launched once more, and the rebase agent is
  continued once; a second failure goes under Needs you. Other agents write no block, and only the
  missing-output rule applies to them.

`## Required fixes` is written by a REQUEST_CHANGES review, an IMPL_DEFECT acceptance-test, and a
suite FAIL with any `stale-test` or `impl-defect` task, as the last `##` section before
`## Verdict`.

- It holds only `- [ ] <file:line> - <fix>` items, each starting its own line. An item's further
  lines (a `criterion:` line, multi-line replacement text) are indented two spaces.
- The suite groups each task's items under a `### <task id>` heading.
- An item that changes an acceptance criterion carries a `criterion: <n>: <new text>` line, n the
  1-based Acceptance criteria item it replaces, or `criterion: new: <text>` for a criterion to append.

`## Spec gaps` is written by spec-gate, review, and tech-lead on NEEDS_SPEC and by acceptance-test
on SPEC_GAP, and on no other word, just above `## Verdict`. It holds one `- <gap>` per line, each
ending in `[owner]`, `[mechanical]`, or no tag, with the meanings spec-gate's Report back gives them.

A report holds `## Required fixes` or `## Spec gaps`, never both.

**Self-check**: after writing the report and before returning, run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/verdict.py" <agent> <report path>` alone in its own Bash call,
`<agent>` being the agent name your Report section gives. That is the Call shape `commands/manage.md`
Plugin script calls states, the only shape the allow rules match.

- Exit 0: return.
- Exit 3: fix the report for the reason on stderr and run it again, until it exits 0.
- Exit 2, or any other failure of the call itself (a denied call, a missing script): do not loop;
  return, and name the failure and its message in the returned summary.

Return to the manager a short summary: verdict, the report path, one line per blocking finding,
out-of-scope findings (bugs or follow-ups outside your task, each with file and evidence), and
anything the manager must act on. Nothing else. The manager routes on the report's verdict block
(the agent's summary when it writes none) and reads the rest of the report when a route needs it.

## Graph

Only the manager writes `TASK-GRAPH.md`. Report the status, branch, tip SHA, and PR you produced;
the manager records them. Narrative goes in the ticket file.
