# ENG-119 review 4

Verdict: **APPROVE**

Branch eng-119-respec-route-docs-item-pointer, tip a98162b3efa1d8623d7b05b6de4aab5bfd37f52d, base origin/main.
Full review (not delta). One commit; diff touches `CHANGELOG.md`, `commands/manage.md`, `pipelines/docs.md`.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Re-spec route names the filing step, both paths: **pass**. `commands/manage.md:762-765` says that for a
  Bug ticket, each time the ticket agent returns a re-spec report, "whether it was continued with
  SendMessage or relaunched", file each `## Proposed docs item` "as `pipelines/standalone.md` `## ticket`
  says". It names the standalone.md step and does not restate the bullet format (no `(docs)` tag, title,
  `file:symbol`, or claim fields). It sits before the `ticket-lint.py` step and the spec check, as Scope 1
  asks, and says a lint format-fix resend files nothing again. Prose-only scenario: at base the Re-spec
  route (origin/main `commands/manage.md` lines 744-767) has no mention of a Proposed docs item, so a
  manager following it has no filing instruction. The changed text gives one.
- No contradiction with standalone.md: **pass**. `pipelines/standalone.md:27-30` files on return of a
  Bug ticket agent "including ... a re-spec", per Backlog intake with its match rule. The Re-spec route
  sentence uses the same trigger (a returned Bug re-spec report) and the same thing filed. "Files nothing
  again" on a lint resend matches the match rule, which already skips a duplicate.
- CHANGELOG entry: **pass**. `CHANGELOG.md:5-8`. I checked each clause against the branch diff.
  "Before, only the standalone `ticket` stage said so" is true for re-spec reports, since
  `pipelines/debug.md:29` covers only the debug CONFIRMED launch.
- Pre-existing tests keep their assertions and pass: **pass**. No test files changed.
  `python3 -m unittest discover -s bot/tests` gave 114 run, OK, 37 skipped (discord.py not installed locally).
- No INVARIANTS.md regressions: **pass** (see below).

Chore check: no runnable code changed and no test assertion changed. The owner sees no behavior change;
the rule already existed in standalone.md.

Doc claims (implementer list):
- manage.md Re-spec sentence: true against `pipelines/standalone.md:27-30` and `agents/ticket.md:213-214`
  (a Bug re-spec reports the item when it newly writes `Docs: none`).
- `pipelines/docs.md:11` "filed per `pipelines/standalone.md` `## ticket`, which also covers a re-spec":
  true per standalone.md:27. The base text's fact (the proposal on a Bug ticket is filed) survives.

## Invariants touched

- Rules agree across agents (`commands/**`, `pipelines/**`): **holds**. I grepped agents/, commands/,
  pipelines/, references/ and docs/ for "Proposed docs". Every statement (agents/ticket.md:73, :213, :240;
  pipelines/standalone.md:28; pipelines/debug.md:29; pipelines/docs.md:10-11; commands/manage.md:763)
  agrees on the trigger and the filing, and only standalone.md gives the bullet format.
- Merging stays gated: **holds** (no gh calls added).
- Plugin paths stay portable: **holds** (no plugin path added; the existing `${CLAUDE_PLUGIN_ROOT}` usage
  is unchanged).
- The rest (state upgrades, owner answers): their Paths are not touched.

spec-checklist: Contracts, Scope, and Naming have nothing to apply (no new names). Every Engine
invariants item checked above. No REPO.md field or state format changed, so no migration is needed.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning): clean, with no output.

## Bot reconciliation

REPO.md has no `reviewBot` block. Skipped.

## Conventions

The new sentence matches the surrounding Re-spec route prose: it points at another pipeline section by
backticked path plus heading, as in `pipelines/debug.md:29`. The CHANGELOG entry follows the shape of the
neighbouring Unreleased bullets (`CHANGELOG.md:10-13`): what changed, then "Before, ...". Shipped text has
no ticket ids or factory pointers.

## Non-blocking notes

- `commands/manage.md:533` Owner answers, "Affects one ticket", also launches a ticket re-spec, which could
  be a Bug. It carries no pointer to the filing step. standalone.md's rule ("a re-spec") still covers it,
  and the ticket scoped the pointer to the Re-spec route. This is a possible BACKLOG follow-up if that
  path runs outside the Re-spec route in practice.

## Coverage

Files reviewed: CHANGELOG.md, commands/manage.md (Re-spec route; Owner answers 528-545),
pipelines/docs.md, pipelines/standalone.md `## ticket`, pipelines/debug.md CONFIRMED step,
agents/ticket.md Docs line and re-spec steps. UI inspection: not applicable (no browser UI;
`commands.preview` empty). LSP: not applicable (prose only). Review checklist: Every diff and Engine
prompts applied; Scripts, Bot, and Hook are not touched.
