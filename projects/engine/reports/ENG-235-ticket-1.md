# ENG-235 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-235-babysitter-draft-pr-not-misread.md

Summary: Bug, component agents, standalone, Risk standard, about 10 lines of prose in `agents/babysitter.md` Tick step 1. Cause: step 1 lists the stop conditions as negations ("Not open, not a draft, or a head SHA different"), and the only field it names is `isDraft`, so the low-effort model reads `isDraft: true` as a stop. The fix states each stop as a field value and says a draft PR is the expected case. It is prose only, so the criteria are input scenarios (draft PR with a failed check continues to classification; non-draft, closed, and SHA-mismatch each stop with their own reason). The implementer's report must quote the base and changed prose. The original #316 and #317 transcripts were not read, so the cause is inferred from the wording. No other site uses this wording (grep over agents, commands, pipelines, docs, README). No diagram. No open questions. No dependency on ENG-234 and no overlap with it. The launch side in manage.md and ci-wait.sh is out of scope.

Lint: `sibling-overlap` warnings were first raised against ENG-224 to ENG-233 for `docs/guide.md` and `README.md`. I removed both from Scope, which now says no doc changes. The one remaining warning is `review-only`, expected for a prose-only Bug.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-235-babysitter-draft-pr-not-misread.md
risk: standard
questions: 0
