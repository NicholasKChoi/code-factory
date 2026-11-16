# Triage board research 1 (frame depth)

Seven untagged BACKLOG.md bullets, one board item each, in `triage-board-research-1.sh` (same dir). Not run, not filed. All use kind=decision, blocks=backlog, options A-F as specified. Based only on the bullet text; no code checked.

| # | Bullet | Rec | Priority |
|---|--------|-----|----------|
| 1 | Stacked rework updates never reach PR | A bug | standard |
| 2 | Merged PRs keep openPRs entry | B chore | low |
| 3 | tested task with tip == headSha stays tested | A bug | standard |
| 4 | tech-lead update path stale body/risk | A bug | high (auto-merge safety) |
| 5 | gh pr edit --body-file fails | A bug | standard |
| 6 | checkout.sh task sync after origin moved | A bug | standard |
| 7 | tech-lead rule: superseded ticket blocks issue close | A bug | low |

Notes:
- Items 4, 5, 6 overlap (all in the tech-lead update-push path); the owner may want to answer them alike or fold them into one ticket.
- Unverified: whether 3 is plain-cause (the bullet names the skip rule, so assumed yes). If wrong, C.
- Item 7 evidence is one tech-lead report (batch-ENG-027-ENG-027-tech-lead-1.md), not read.
- Ids (ENG-027, step numbers) are stripped from item text for the owner.
