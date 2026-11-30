---
description: Set up code-factory for the current repo - create the state dir and draft REPO.md from the repo's own build, CI, lint, and style files.
argument-hint: "[state-dir]"
---

# code-factory: init

Set up the factory for the git repo you are in. Run from the repo's main checkout or any worktree.

## 1. Locate and create state

When the command has an argument, `FACTORY_DIR` is that argument and `locate.sh` is not called.
Otherwise call it on its own, and `FACTORY_DIR` is the path it prints:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh"
```

Then call, with that path written in:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/init-state.sh" "$FACTORY_DIR"
```

The default state dir is `<repo>/.claude/code-factory`, inside the repo so sandboxed sessions can write and
commit to it; `init-state.sh` adds it to `.git/info/exclude`. It is a standalone clone of the
`code-factory-state` branch with the code repo's origin, not a worktree: a worktree's gitdir lives in
the code repo's `.git/worktrees/`, which a sandbox may mount read-only.

If `init-state.sh` printed `worktree:`, or `REPO.md` exists and
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"` exits 1, the state is from an
older version: run `/code-factory:upgrade` instead of re-deriving anything, then go on here only if
the user wants REPO.md re-derived.

If `locate.sh` returned a legacy `<repo-parent>/<repo-name>-factory` dir, offer to move it in, with the
user running it themselves (it writes outside the sandbox): `! git worktree move <legacy-dir>
<repo>/.claude/code-factory`, then run `/code-factory:upgrade`.

Arguments: `$ARGUMENTS`. If a state dir was given and it is not the default, tell the user that other
sessions find it only through `CODE_FACTORY_DIR` or `.claude/code-factory.json`
(`{"stateDir": "<path>"}`, relative to the repo root), and offer to write that file.

If `$FACTORY_DIR/REPO.md` already exists, show its frontmatter and ask whether to re-derive it. Stop if
not.

## 2. Draft REPO.md

Start from `${CLAUDE_PLUGIN_ROOT}/templates/REPO.md`, keeping its `stateVersion`. Fill each field from evidence in the repo, not
guesses. Delegate the exploration to an Explore agent and have it return only the values and the file
each came from:

- `host`, `repo`, `baseBranch`: `gh repo view --json nameWithOwner,defaultBranchRef,url`.
- `commands.shellSetup`: what a fresh shell needs before the toolchain runs, from `.nvmrc`,
  `.node-version`, package.json `engines`, `.python-version`, or a checked-in venv, e.g.
  `source ~/.nvm/nvm.sh && nvm use 24`. Check that it works in a plain `bash -c`. Empty when the
  default PATH already has the right versions.
- `commands`: Makefile, package.json scripts, justfile, Taskfile, and what CI workflows actually run for
  build, lint, unit tests, codegen, and any integration or acceptance suite. Prefer the command CI runs.
  When CI type-checks in its own step (`tsc --noEmit`, `npm run typecheck`, `vue-tsc`, `mypy`,
  `pyright`), or `build` drops types unchecked (vite, esbuild, swc, tsup), append that check to
  `commands.lint` (`npm run lint && npm run typecheck`): every gate runs `lint`, and it runs in the
  task checkout (clone).
- `acceptanceHarness`: where integration-style tests live and what they boot (API server, database,
  HTTP server). See "Review versus acceptance" below.
- `commands.preview`: for a repo with a browser UI, the command that serves it, with the port as
  `{port}`: the Playwright `webServer` command, or the dev or preview script in package.json. Empty
  when the repo has no browser UI.
- `reviewBot`: the config or rule file the PR bot reads, whether a local review CLI is installed
  (`command -v`, then its `--help`), and the bot's comment login from a few recent merged PRs. Leave
  `botLogin` empty when the only commenter is a deploy or status bot (preview links, coverage).
- `styleSources`: AGENTS.md, CLAUDE.md, CONTRIBUTING.md, REVIEW.md, `.cursor/rules/`, linter configs,
  docs those files link to.
- `criticalPaths`: the few functions and types the repo's docs or invariants make production-critical,
  as `path` + `symbols` + `why` entries. Prefer symbols over whole files or directories: an entry that
  covers most of the code makes every ticket high risk.
- `hubFiles`: files many tickets edit where a conflict is mechanical (a doc index, a registry, a
  generated list), so the ticket stage adds no dependency for them. Leave `[]` unless two open PRs
  keep conflicting on one such file.
- `exemplars`: the best existing file of each kind agents write (a unit test, an acceptance spec,
  the shared fakes or fixtures module, a typical handler or component), each with a `shows:` line.
  Pick files that follow the repo's own conventions; a kind with no good example is left out.
- `schemaLibrary`: the runtime schema library the code already validates inputs with (zod, valibot,
  pydantic, ...), from the dependency files and its imports. A JSON Schema validator used only for
  docs or tests does not count. Empty when there is none; the first ticket that needs one adds it.
- CI behavior: required checks, typical CI duration, and flake notes if the repo documents any.
- CI detection: the repo has CI when `.github/workflows/` holds at least one workflow file (GitHub
  Actions). Other CI systems do not count. `babysit` and `autoMerge` below both use this check.
- `babysit`: ask the user whether the factory should watch CI on the PRs it opens after each push and
  fix red runs (the babysitter). Default true when the repo has CI, false when it has none. With
  `autoMerge.requireChecks` true, Auto-merge's checks step still waits on CI whatever `babysit` is.
- `autoMerge`: ask the user whether the factory may merge its own PRs, up to which merge risk, and
  whether branch protection needs `--admin`. Default: `maxMergeRisk` empty (never merge). When the
  owner enables merging (non-empty `maxMergeRisk`) and `requireChecks` is true, and CI detection finds
  no workflows, record a warning: no GitHub Actions workflows found, so no PR has checks, and PRs
  never auto-merge while `requireChecks` is true. Offer setting `requireChecks` false or keeping it.
  `requireChecks` stays true until the owner answers in the Confirm reply. With CI, or with
  `maxMergeRisk` empty, show no warning. `requireChecks` alone waits only on the checks that exist on a
  PR head, so a workflow that never started does not block a merge: when merging is enabled and CI
  detection finds workflows, offer `requiredChecks` filled with their workflow names as GitHub reports
  them in a check's `workflow` field: the `name:` of each workflow file, else its repo-relative path
  (`.github/workflows/<file>`), since a bare file name never matches. Their checks must then be
  present and passing on the head.
  Default: `requiredChecks: []` (only the checks that exist).
- `models`: leave `{}`. It overrides the manager's model per agent and risk (manage.md "Risk and
  model choice"); the owner sets it to experiment.
- `questionResearch`: ask the user how much research the factory should do on each decision question
  before asking it: `none`, `low` (repo only, haiku), `medium` (adds web, sonnet), or `high` (adds
  experiments, opus). Default: `none`.
- Stack: languages and frameworks (from go.mod, package.json, pyproject.toml, Cargo.toml, pom.xml, and
  the like) and the runtime model of the main code (HTTP service, CLI, library, background workers,
  event consumers, reconcilers or control loops, UI, data pipelines), each with the paths it covers.
- Areas: the pages, services, or packages a diff can touch, each with its path globs and its design
  doc if one exists.
- Recurring review findings: correctness and lifecycle issues human reviewers or the PR bot raised on
  recent merged PRs (`gh pr list --state merged --limit 20`, then their review comments). With no
  review comments, use fix commits (`git log`) instead.

### Review versus acceptance

These are separate gates. Keep them separate in REPO.md.

- **Review** reads the diff and the code around it. It never runs the app. The `## Review checklist`
  says how to read a change in this repo.
- **Acceptance test** exercises the behavior: it starts the app or calls the API and checks the
  ticket's acceptance criteria. `acceptanceHarness` and `commands.acceptance` say how. With neither
  set, the gate reports SKIPPED on every ticket. Tell the user so, and add a backlog item to build one.

### Review checklist

Draft `## Review checklist` as review steps grouped by area: `### Every diff`, one `###` section per
area, and `### Shared code`. Each area section starts with a `Paths:` line of globs and names the
area's design doc. Each bullet says what to read or trace to judge a change there, for example "trace
a changed form field through the handler, the model, and the response to the component that renders
it", or for a Go service "for each goroutine a handler starts, find its cancellation path". Every step
must be doable by reading code; anything that needs the app running belongs to acceptance. Base the
steps on how the repo has actually broken. Do not repeat the generic checks in `agents/review.md`
section 5 or rules the linter already enforces.

Propose best practices the repo lacks as backlog items rather than review rules: a shared fakes
module when tests copy fakes, a duplicate checker (or its scope widened to the test directories)
when copies recur, a lint rule for a convention the checklist would otherwise state. A rule a tool
enforces never needs restating to an agent.

Never list existing defects in the checklist. A missing acceptance harness and the best practices
above go in `$FACTORY_DIR/BACKLOG.md` (heading `# Backlog`), one bullet each with the evidence. Do not
hunt for bugs or missing docs here: the first discovery run (step 5) does, with its own agents. When
an area has no design doc, say so in its section; do not tell review to bounce changes for the
missing doc.

### Confirm

Write `$FACTORY_DIR/REPO.md` and `$FACTORY_DIR/BACKLOG.md`. Copy `LESSONS.md`, `INVARIANTS.md`,
`spec-checklist.md`, and `CONTEXT.md` from `${CLAUDE_PLUGIN_ROOT}/templates/` into `$FACTORY_DIR/` if
missing, filling CONTEXT.md's Component model and Design docs from the stack and areas above
(invariants come from the owner in `/code-factory:manage <slug>`). Write `vercel.json` if Preview
deploys below calls for it. In your reply, print the frontmatter with the source of each value, every field left
empty, any `autoMerge` no-CI warning with the `requireChecks` choice, the `requiredChecks` offer with
the workflow names found, the full review checklist, and
the backlog. Then ask the user to confirm or correct. Never ask
for confirmation in a question dialog alone; the dialog hides your reply.

### Preview deploys

A host that deploys every pushed branch also deploys the state branch, which has no app code, so each
state push adds a failed deployment. Check for one: a `vercel` bot on recent PRs, `vercel.json`, or
`.vercel/`. For Vercel, write `$FACTORY_DIR/vercel.json` on the state branch:

```json
{ "git": { "deploymentEnabled": { "code-factory-state": false } } }
```

Use the real state branch name if it differs. Vercel reads this file from the pushed commit, so it goes
on the state branch, not the base branch. For another per-branch deploy host (Netlify, Cloudflare
Pages, Render), tell the user to exclude the state branch in the host's settings, and record it under
CI behavior in REPO.md.

### Permissions

Subagents run many plugin scripts, and the PR steps run `gh`. Each call that is not allowed stops
for the owner's approval in the manager session, and is denied outright in a headless drive pass.
The owner installs the allow rules; init asks two things, then prints the command:

1. **Scope**: `A) This repo only` (`.claude/settings.local.json`, untracked; recommended) or
   `B) User level` (`~/.claude/settings.json`, every repo; adds `--user`).
2. **Rule groups**, each a flag:
   - base, always: the read-only and bookkeeping scripts, `next.sh`, `fold-knowledge.sh`,
     `merge-message.sh` (Auto-merge's commit message), `stale-body.sh`, `discovery.sh`, `decided.sh`, `simplify-proof.sh`,
     `batch-risk.sh`, `question-bot.sh start`, `pull-main.sh`, `pass-context.sh`, `code-repo.sh`, `babysit-start.sh`, `drive-cost.py`, `verdict.py`, `run-pass.py`, `retro-gather.sh`, `driver-handoff.py`, `ticket-deps.py`, and the state dir's files.
   - `--with-run`: `run.sh` and `serve.sh start`, which run any command string. It removes most
     prompts (toolchain and dev-server calls) but is broad; ask, never recommend it unasked.
   - `--with-prs`: `pr.sh`, which the tech-lead gate needs to open draft PRs and set their bodies, `push.sh`,
     which pushes branches (it passes any argument to `git push`, force-push included), and `rebase.sh`,
     which rebases and force-pushes the open PRs of a stack and a standalone PR that fell behind the
     base. Recommend it.
   - `--with-merge`: `merge.sh`, which readies and merges PRs for Auto-merge. Offer it only when
     `autoMerge.maxMergeRisk` is set, and recommend it then; without it every green PR waits on
     the owner.
   - `--with-network`: not a rule; adds hosts to `sandbox.network.allowedDomains`, for drive loops
     launched from a session whose Bash tool runs in the OS sandbox (without it every pass fails on
     the sandbox proxy). It opens the model API (`api.anthropic.com`), GitHub (`github.com`,
     `api.github.com`), the OAuth refresh host (`platform.claude.com`), the Datadog log intake hosts
     (`http-intake.logs.us5.datadoghq.com`, `browser-intake-us5-datadoghq.com`), `claude.ai`, and the
     connector proxy (`mcp-proxy.anthropic.com`) to every sandboxed command in the repo, or in every
     repo with `--user`, not only drive passes. The Datadog hosts accept logs for any Datadog account
     and GitHub accepts writes, so both are routes data could leave through; ask, never recommend it
     unasked. A drive pass refused by the proxy stops the loop and names this flag.

Then print the one command, for the owner to run in a normal shell or with `! ` in Claude Code (with
`--with-network`, a normal shell, since a `!` command in a sandboxed session runs in that sandbox):

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/allow.sh" [--with-run] [--with-prs] [--with-merge] [--with-network] [--user] "$(git rev-parse --show-toplevel)"
```

When the owner says it ran, read the settings file back and confirm each chosen rule is in
`permissions.allow`, and with `--with-network` each of its hosts in `sandbox.network.allowedDomains`;
name any that is missing.

## 3. Verify

Run `commands.lint` and `commands.unit` once from the main checkout if the user agrees (they can be
slow). If `reviewBot.cli` is set, run it once with `--help` or on an empty range to confirm it is
authenticated. Report what ran.

## 4. Commit

```bash
git -C "$FACTORY_DIR" add -A && git -C "$FACTORY_DIR" commit -m "code-factory: init repo profile"
```

Push the state branch if `pushState` is true.

## 5. First discovery

Run the `docs` and `standalone` discovery scanners once, as a baseline of the repo as it stands
(`${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md`, First runs): launch both `code-factory:discovery`
agents in parallel, then follow its steps 2 and 3. No project exists yet, so the launches pass no
`PROJECT_DIR`: the `standalone` scanner skips its lint-drift check and its report says why. Run both
whether or not REPO.md `discovery` sets an interval for them. Skip a scanner the owner turned off
(`""`) only if they say so now. The milestone scanner waits for a project's interview. Commit
(`code-factory: first discovery`) and push if
`pushState` is true.

Show the items each scanner filed, grouped by recommended pipeline. The first manager pass that runs
backlog intake triages them. Then point the user at `/code-factory:manage <slug>` to start a project.
