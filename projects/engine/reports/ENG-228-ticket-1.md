# ENG-228 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-228-remote-control-docs.md

Summary: Docs ticket (milestone M5, criterion M5.4), component commands, risk low, about 40 prose lines, no dependencies. It changes `commands/manage.md` Mode `drive`, where the terminal **design** Needs you names the command without the slug and no Remote Control route is given. It also changes the Handoffs paragraph, so it covers the terminal **design** handoff item. In `docs/guide.md` it fixes the `designQuestions: chat` paragraph and adds a Remote Control section near the phone slash-command paragraph. The docs agent must confirm each Remote Control step against current Claude Code docs and list any it could not confirm. All criteria are review-checked prose.

Diagrams: none (single-component, no diagram required).

Open questions: none.

Overlap: no dependsOn on the C outline, because `commands/manage.md` and `docs/guide.md` are `hubFiles`. Lint reports no `sibling-overlap` warning.

Lint: the Invariants error (it needed `Merging stays gated`) is fixed. Three `review-only` warnings remain by design, because the criteria are on docs and prompt text no test can run.

Unverified assumptions listed in the ticket: Remote Control behavior, polls answerable from the app, and start command and plan requirements. I had no way to check these here.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-228-remote-control-docs.md
risk: low
questions: 0
