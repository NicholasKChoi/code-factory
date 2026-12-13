# ENG-228 docs report

- Ticket: ENG-228. Branch: eng-228-remote-control-docs. Tip: d0022ac4979544748cbeeff0f337a45e5e3db51a.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-228-remote-control-docs

## Docs touched

- `commands/manage.md`: Mode `drive` table lead-in names the slug command and Remote Control; Handoffs paragraph lists terminal phase design (one statement of the rule).
- `docs/guide.md`: `designQuestions: chat` paragraph uses the slug form; new section "Running the design conversation from your phone" after the slash-command paragraph.

## Doc claims

- manage.md: "`/code-factory:manage <slug> milestone <id>` to run in an interactive session, from a phone through Remote Control if the owner wants" (argument rules in manage.md; Remote Control per source below).
- manage.md Handoffs: "terminal phase **design**: its item names the full command with the slug, ... an interactive session in the code repo as where to run it (reachable from a phone through Remote Control), and the milestone's design conversation, whose polls are answered in that session, as what waits on it." The usual options and what-proceeds-without-it come from the existing sentence that follows ("The item names ... options `A) Done | B) Not now`"). This is inside the paragraph's `questionBoard` true rule.
- guide.md: slug form with "the slug may be left out when the repo has one project" (matches the ticket's stated argument rule).
- guide.md new section, steps: start `claude --remote-control` (optionally with a name) or `claude remote-control`; open from the Claude mobile app (or claude.ai/code); run the command; answer the polls. "code-factory does not start the remote session itself" (no script does; out of scope).
- guide.md: "ends when the machine or the session does" (the session is a local interactive session).
- guide.md: lock note, "the session holds the project's manager lock ... a running drive is asked to hand over first (`acquire --wait`) ... the question bot starts the stopped drive again once you release the lock" (guide.md Manager locks and the footer label).

## Sources consulted for Remote Control steps

Only local: `claude --help` (v2.1.340) lists `--remote-control [name]` ("Start an interactive session with Remote Control enabled"), and `claude remote-control --help` says "Control local sessions from claude.ai/code or the Claude mobile app". This sandbox has no web access, so current online Claude Code docs were not consulted.

## Unconfirmed steps

- Plan and login requirements: not confirmed; the guide says they are Claude Code's to define and not guaranteed.
- That `AskUserQuestion` polls render and can be answered in the mobile app: not confirmed; the guide says so (not guaranteed). Step 4 states the intended flow only.
- That the machine must stay running: not in the sources; the guide states only that the session runs on the machine.

## Removed claims

The slugless `manage milestone <id>` handoff wording in the Mode `drive` sentence and the guide's `designQuestions: chat` paragraph was replaced. Left unchanged as the ticket directs: `pipelines/milestone.md` and the guide's flow table row.

## CONTEXT.md Design docs rows

None.

## Checks

- `commands.lint` was not run: it checks scripts and Python, not Markdown, and the diff touches only Markdown. No codegen is set.
- Link check: no links added. A grep of `docs/`, `commands/`, and `pipelines/` finds no slugless design handoff left apart from the flow table row.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: d0022ac4979544748cbeeff0f337a45e5e3db51a
