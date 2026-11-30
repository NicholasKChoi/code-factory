# ENG-193 ticket report 10 (re-spec 3)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-193-no-env-skip-in-acceptance-specs.md`

## Summary

Both [mechanical] gaps from review 8 and the non-blocking wording note are folded in. Branch work (four edited files) stands; it needs the additions below.

- Unexplained-skip verdict: one verdict table by cause, the same in suite, acceptance-test and implementer. A setup-caused skip is BLOCKER (suite: no `fail:` line; implementer: `blocked`). A permitted, stated skip is listed and does not block. A skip that is neither is BLOCKER (implementer: `blocked`).
- discord.py decision: the skips in `bot/tests/test_discord.py` are a permitted condition. The permitted-condition clause in common.md Tests is now "no factory config can provide it, or `REPO.md` `## Tooling gaps` names it as unavailable". This repo's Tooling gaps already names discord.py as not installed in a fresh sandbox. No `REPO.md` edit. Local suite runs here stay PASS with the skips listed.
- `agents/acceptance-test.md` bare `shellSetup` becomes `commands.shellSetup`.
- From the review's non-blocking notes: suite step 3 runs `commands.codegen` in the same `run.sh` command as the setup, and the two suite BLOCKER bullets are folded into one.

## Type change (launch Type Chore, written Type Bug)

The manager asked for Feature. A Feature must name a milestone, and a standalone ticket (Milestone `none`) that corrects wrong behavior is a Bug under the ticket-author rules. Scope changes gate verdicts the owner sees (skip counted as pass), and the GitHub issue reports that as wrong today. So I wrote a Bug. It carries a Context cause (prose in acceptance-test, suite and common.md), a `Docs: docs/guide.md Agents` line, and prose-only scenario criteria. Those require the implementer's report to quote the base and changed prose. If you want a Feature, the ticket needs a milestone first.

## Details

- Size: about 40 lines of prose, risk standard, no dependencies, 0 open questions, no diagram.
- Lint: ticket-lint `--spec` has no errors. One `invariants` error was fixed by adding `No owner answer is lost`, which guards the `bot/tests/test_discord.py` path named in Scope.
- Standing warnings:
  - `sibling-overlap` with ENG-180, 183, 184, 185, 186, 187, 195, 197, 198 and 202. They name `README.md`, `docs/guide.md`, `commands/manage.md` and `templates/REPO.md` only as sites to search. ENG-193 edits none of them unless `docs/guide.md` states a pass without setup, which it does not. Overlapping edits are likely only with ENG-198 on `agents/implementer.md`; I did not check for a section overlap. It is a different paragraph (the acceptance-spec run), so I left no dependency.
  - `review-only` on three criteria. They are prose-only scenario criteria, which keep their review-checked form.
- Doc search: `docs/guide.md` has no statement of pass or skip. No `agents/`, `commands/`, `pipelines/` or `references/` file other than the four sites states the rule.

## Proposed docs item

Not applicable: `Docs:` names an existing doc.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-193-no-env-skip-in-acceptance-specs.md
risk: standard
questions: 0
