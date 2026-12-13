# ENG-231 ticket report 3 (re-spec 1)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md`

## Summary

"Port next.sh to Python and block a chat-mode design stage whose handoff is open". Bug, component scripts, Milestone none, Risk high. LOC estimate is still 340 business lines; the new requirements file and the CI step are config and add only a few lines. Depends on: none. I folded in the owner's answer to Q201, option A (Hypothesis):
- **Scope:** adds a new `tests/acceptance/requirements.txt` that pins Hypothesis with `==`.
- **CI:** adds a `python3 -m pip install -r` step to the `.github/workflows/ci.yml` `acceptance` job, ahead of the shard step. The shard step stays as it is, so the existing workflow checks in `test_ci_shard.py` keep their assertions.
- **Skip guard:** the property tests skip when `hypothesis` cannot be imported, with a reason naming the package and the requirements file. Under `CI=true` they fail instead of skipping, so a broken install step cannot pass CI silently. The stdlib example cases never skip.
- **Workflow check:** a new check fails when the acceptance-shard job does not install the requirements file before the shard step.
- **Docs:** adds a note to the `docs/guide.md` Developing section.
- **Properties:** they run deterministically: derandomized, no example database, no per-example deadline, a fixed example count.

Criteria changes:
- Criterion 4: the per-rule mutation check now rests only on `test_next.py` and the new example tests, which run locally.
- Criteria 5 and 6 (properties): the mutation claims are gone. Each is now proven by the CI run on the PR head, where the property ran and was not skipped.
- New criteria cover the skip/fail guard, the workflow check, and the `==` pin.
- The review criterion now includes the guide's Developing note.

Other changes:
- **On merge:** add a REPO.md `## Tooling gaps` entry for Hypothesis and a matching note in the `commands.acceptance` comment.
- **Unverified assumptions:** now lists the Hypothesis behaviors the tests rely on. I could not read Hypothesis's source: there is no pip in the sandbox and the package is not installed. CI is the only place these get confirmed.
- **Open questions:** Q201 is deleted, so there are none.
- **History:** added `## Re-spec 1 - 2026-12-13`.

Diagrams: the existing decision-order flowchart, unchanged.

Open questions: none.

## Searches

- **Tests and readers of the edited files:** `tests/acceptance/test_ci_shard.py` reads `ci.yml`. Its checks look only at the shard call and the concurrency block, so they stay true. `test_question_bot_stale.py` and `question-bot.sh` read only `bot/requirements.txt`, which this ticket does not touch.
- **Rule and doc statements:** REPO.md Tooling gaps is read by `references/common.md` Tests and the mutation-check provisioning step, and both stay true. The only doc that lists test commands is `docs/guide.md` Developing, now in Scope. `CLAUDE.md` names `commands.acceptance`, which is unchanged.
- **Overlap:** the open tickets that name CI files (ENG-177, 190, 197, 206, 219) are all integrated. ENG-010, 018, and 064 have no rows in the graph.

## Overlap and lint

- **ticket-lint:** exit 0, after two fixes. I rephrased the Scope mentions of `bot/requirements.txt` so the ticket no longer pulls in the "No owner answer is lost" invariant, and I marked the new paths as new.
- **Warnings left standing:**
  - sibling-overlap on `docs/guide.md` with ENG-223 to ENG-228: that file is a REPO.md `hubFiles` entry, so those tickets can run in parallel.
  - sibling-overlap on `scripts/next.sh` with ENG-224: ENG-224 names that file only as searched and left unchanged.
  - review-only on criterion 9: it covers prose in `commands/manage.md`, `docs/guide.md`, and a docstring, which no test can run.

Self-check of spec-gate items: skipped, since the ticket is `high` and spec-gate runs it.

Note for the manager: PROJECT.md Decisions says plugin scripts are stdlib-only. Test dependencies were never stated either way. The ticket keeps `scripts/next.py` stdlib-only and treats Hypothesis as a CI-only test dependency. If the owner wants that written down, it would be a new Decisions line.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md
risk: high
questions: 0
