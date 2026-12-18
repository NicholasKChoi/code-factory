# ENG-228 review 9 (rework 3, merge of origin/main)

Tip a030747edbb0f295047b4de34429993879ad1809, a merge commit of origin/main (1ecc272) into the branch. I reviewed `git diff origin/main...HEAD`, which holds only the ticket's own changes: commands/manage.md (+6/-3) and docs/guide.md (+23/-4). Docs only; no code, tests, linter, bot or UI inspection applied.

## Merge resolution
- No conflict markers remain in commands, docs or pipelines.
- commands/manage.md Mode `drive`: the terminal **design** sentence names `/code-factory:manage <slug> milestone <id>` and Remote Control from a phone. The Handoffs paragraph states the design handoff once (full slug command, interactive session in the code repo reachable through Remote Control, the design conversation whose polls are answered there as what waits). The paragraph's existing sentence follows with "what proceeds without it" and the options. The rule is stated once, and no other section restates it. Main's changes (the drive's-end Discord post, the rebase rule, the other main commits) are intact, and the diff against main touches only these lines.
- docs/guide.md: the `designQuestions: chat` paragraph names the slug form, says the slug may be left out with one project (this matches the argument rules), and points to the new section. The section "Running the design conversation from your phone" sits just before "## Developing", after the `bot/fake.py` paragraph. That is the placement rework 2 required. It holds the four steps, the machine-must-stay-running note, the manager-lock note (`acquire --wait`, the "Manager locks" section exists at guide.md:306), and the statement that code-factory does not start the remote session. Unconfirmed items (plan and login requirements, poll rendering) are worded as not guaranteed.

## Acceptance criteria (re-verified at the tip)
1. manage.md names the slug command and the Remote Control route: pass (manage.md:1344-1346).
2. Handoffs paragraph states the design handoff once, with command, where, what waits, and what proceeds without it: pass (manage.md:1405-1408 and the following sentence).
3. guide.md Remote Control section with four steps and the lock note: pass. I did not re-check the source list in the docs report; the steps are unchanged from earlier approved tips.
4. The `designQuestions: chat` paragraph no longer names the slugless command alone: pass.
5. No doc still describes the design handoff as slugless only: pass. The only remaining `manage milestone <id>` is the guide.md:261 flow-table row, which the ticket says to leave. pipelines/milestone.md has no design-handoff description.
6. Invariants: the command text matches in both files, and no absolute plugin path was added. Pass.

## Invariants
Rules agree across agents: holds. Merging stays gated: untouched. Plugin paths stay portable: holds.

## Checks run
- `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'`: OK (4 tests).
- `python3 -m unittest discover -s tests/acceptance -p 'test_allow_coverage.py'`: OK (19 tests).

## Non-blocking notes
- manage.md:1405-1408: the Handoffs sentence now reads "... and terminal phase **design**: its item names ... The item names the exact command and where to run it ...". It repeats "names the command" but is accurate.

Coverage: commands/manage.md and docs/guide.md in full diff against main. Nothing was left unreviewed.

## Verdict
verdict: APPROVE
tip: a030747edbb0f295047b4de34429993879ad1809
