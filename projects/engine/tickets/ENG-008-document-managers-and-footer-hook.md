# ENG-008: Document /code-factory:managers and the prompt-footer hook

- **Type**: Docs
- **Component**: hook
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Rules agree across agents (`commands/**` paths; manage.md may change, and managers.md and guide.md state the same lock and takeover rules); Plugin paths stay portable (any path the new text names is written `${CLAUDE_PLUGIN_ROOT}/...` where the docs do so)
- **Unverified assumptions**: Claude Code renders the `SessionMode` modes list (the strings the `ui.render` handler appends) in the prompt footer; no test here can check the host's rendering. The docs therefore say the hook adds a label to the footer's mode list and do not claim styling.
- **LOC estimate**: 0 (docs only; about 30 lines of prose across README.md and docs/guide.md, plus one sentence fix in commands/manage.md and a CHANGELOG line)
- **Depends on**: ENG-007
- **On merge**: none
- **Source**: discovery docs 2026-11-14, report discovery/docs-2026-11-14-1.md

## Context

`/code-factory:managers` and the prompt-footer mod ship with the plugin, but README.md and
docs/guide.md never mention them; only CHANGELOG.md does. A user who sees `◆ factory: ...` in the
footer, or wonders how to tell whether a manager is already running, has no doc to read.

## Scope

Docs touched (no code changes), each with the code it describes. ENG-007 makes ticket-lint accept
Type Docs; this ticket depends on it so the lint error cannot block it. ENG-006 rewrites checkout
statements in README.md, docs/guide.md, and commands (different sections, but expect a merge conflict
in docs/guide.md): rebase on it if it merges first.

- **README.md**, section "Quick start": the command list shows only `init` and `manage`. Missing: that
  `/code-factory:managers` exists and what it answers (which managers run now, on any repo). Describes
  `commands/managers.md` (the command body, which calls `scripts/lock.sh` `status`).
- **docs/guide.md**, section "Quick start": same gap as README.md; add the command there too.
- **docs/guide.md**, a new subsection under "How it works" (e.g. near "Delivery" or after "Agents"),
  covering, each claim checked against the code:
  - One manager runs per project; `scripts/lock.sh` holds a lease lock (the subsection names the
    subcommands `acquire`, `phase`, `release`, `status`, `renew`, `end` but does not describe their arguments), which `/code-factory:manage` takes in every mode but `status` and
    `drive-loop.sh` holds across passes.
  - `/code-factory:managers` (`commands/managers.md`): what each row shows (slug, repo, kind
    interactive or drive, mode, phase, started, time since update), that lapsed locks are left out, that an
    idle session still holds its lock until the session ends, and how to take one over (tell the
    next `manage` run the other manager is gone).
  - The prompt-footer label (`hooks/register.ts`: `register`, the `ui.render` handler on
    `SessionMode`, constants `IDLE` and `RUNNING`): a label added to the footer's mode list, shown only in a repo that has a
    code-factory state dir (it appears once `/code-factory:init` creates it, even mid-session); it
    reads idle, or each running manager's slug, mode, phase, and age for this repo only, and it polls.
    Do not promise the manager kind or the full phase (the footer shows the mode, falling back to the
    kind, and a clipped phase).
  - The hook also renews this session's manager locks and ends them at `session.end`
    (`scripts/lock.sh` renew and end); when the plugin's hooks are not loaded, locks lapse after the lease
    and `lock.sh` warns. State this as behavior, not the lease length or poll interval. Do not state that a lapsed lock
    comes back on the owner's next renew or phase.
- **commands/manage.md**, Manager lock section: it says the "Claude Code status line and
  `/code-factory:managers` show" the phase, but the display is the prompt-footer label from the hook
  plus `/code-factory:managers`. Fix that sentence (prose only; no behavior, command flow, or
  script change). Also check `docs/guide.md` Developing section and `commands/managers.md` for a
  statement the new text contradicts; fix any found, prose only.
- **CHANGELOG.md**: add one line under `## Unreleased` naming the new docs (repo CLAUDE.md requires it).

**Out of scope:** any code, script, or command behavior change; the lease and poll values; describing
`scripts/lock.sh` subcommand arguments or other internals (the subsection only names the six subcommands).
Existing lease-time wording in manage.md, managers.md, the `lock.sh` header, and CHANGELOG.md stays.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] README.md "Quick start" and docs/guide.md "Quick start" each name `/code-factory:managers` and
      say it lists running managers on any repo.
- [ ] docs/guide.md has a subsection that names `/code-factory:managers`, the prompt-footer label,
      and `hooks/register.ts`, and it states each of these, each true of `commands/managers.md`,
      `hooks/register.ts`, and `scripts/lock.sh` at the branch tip (respec 1):
  - [ ] (a) one manager per project, held by a lease lock
  - [ ] (b) the managers table fields (slug, repo, kind, mode, phase, started, time since update)
  - [ ] (c) lapsed locks are omitted
  - [ ] (d) an idle session keeps its lock until the session ends
  - [ ] (e) how to take over another manager's lock
  - [ ] (f) the footer label appears only in a repo with a state dir
  - [ ] (g) the two footer forms: idle, and running (slug, mode, phase, age; this repo only)
  - [ ] (h) the hook renews and ends this session's locks, and without the hooks locks lapse and
        `lock.sh` warns
- [ ] The text this ticket adds to README.md and docs/guide.md states no lease length or poll interval
      (a search over those added lines for durations and "seconds"/"minute" finds none) (respec 1).
- [ ] The lock, phase, and takeover statements agree across docs/guide.md, `commands/manage.md`, and
      `commands/managers.md`; the manage.md sentence naming the status line is corrected (respec 1).
- [ ] `git diff --name-only` lists only `.md` files (README.md, docs/guide.md, `commands/manage.md`,
      CHANGELOG.md, and any other doc fixed); no `.sh`, `.py`, `.ts`, `.json` file changes, and any
      `commands/*.md` change is prose only (respec 1).
- [ ] CHANGELOG.md `## Unreleased` has a line for the docs (respec 1).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-14

- Underspecified: manage.md edit vs the "no command file" criterion, invariants, a literal "no doc quotes the lease length" that existing docs break, CHANGELOG, a host-rendering assumption, and a vague truth criterion.
- Changed: manage.md prose edits allowed, invariants listed, durations rule limited to added text, CHANGELOG in Scope, "dim" dropped with the assumption listed, checklist (a)-(h), Depends on ENG-007, ENG-006 conflict noted.
- Stands: all prior scope; no branch work existed.
