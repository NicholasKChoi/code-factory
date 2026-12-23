# ENG-320 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md

Bug, standalone, component scripts, risk high, about 45 LOC, Depends on ENG-284 (rebase.sh becomes rebase.py there, so a fix to the .sh would be thrown away). Source `GitHub issue #398`.

Root cause: two guards treat `awaiting_merge` as "a human un-drafted it". They are `reconcile.py` `run` step 0.5 (`in_review` only) and the `rebase.sh` fork-form row check (ENG-284 ports it to `rebase.py`). Neither can tell that from Auto-merge's own un-draft. The one record that can is the PR's latest decline line: `declines.latest` class `merge-failed` exists only after Auto-merge qualified the PR and ran `gh pr ready` then `gh pr merge` on it.

Chosen shape (one rule, in both scripts): an `awaiting_merge` row is rebased only when its PR's latest decline is `merge-failed`. A human's PR (no such decline) stays refused. The issue's other shape, returning the row to `in_review`, was not taken. The Failed merge rule says not to re-draft, and the row status is the human-review signal.

Criteria cover:
- reconcile selection, with the decline cases (none, another class, cleared by a later `resolved:` line);
- the `in_review` selection staying as it is;
- rebase fork-form acceptance and refusal (unreadable decline files, a non-numeric `pr` cell);
- the conflict route;
- the model staying total;
- prose in `agents/rebase.md` and the script headers.

Self-check: none needed (risk high, so spec-gate runs it).

Diagram: one flowchart (reconcile, rebase, run log).

Lint: `ticket-lint.py --graph --spec` exits 0 with one warning that stands. The warning is `sibling-overlap` with ENG-304 on `scripts/reconcile.py`. ENG-304 only names reconcile.py in its prose ("does not name pull-main") and does not edit it, so the tickets can run in parallel. I dropped `commands/manage.md` and `references/manage/prs.md` from Scope. The search found no statement of the in_review-only rule in them, which also cleared the overlaps with ENG-309 and ENG-316.

Overlap: ENG-318 lists "widening reconcile's behind selection to awaiting_merge" as out of scope, and it touches only `refresh.py` and `merge.py`, so there is no conflict.

Open questions: 0. One risk for the owner: a human who un-drafted a PR that Auto-merge then failed to merge also gets rebased and force-pushed. The ticket accepts this because Auto-merge had already qualified the PR through the review gates.

Scratch checkouts: none made.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-320-rebase-awaiting-merge-after-failed-merge.md
risk: high
questions: 0
