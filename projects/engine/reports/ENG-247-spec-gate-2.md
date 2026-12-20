# ENG-247 spec-gate report 2

Ticket: ENG-247 (Chore, standard). Read at origin/main (2489f11).

## Notes

- Lint: no errors. The `sibling-overlap` warnings (ENG-248 to ENG-257 all name `commands/manage.md`; ENG-249 also `checkout.sh`; ENG-250 `agents/tech-lead.md`; ENG-251 `agents/rebase.md`; ENG-256 `scripts/stale-body.sh`) are judged fine. ENG-247 edits only steps 2 to 4 and Stale PR body, and its Scope leaves step 1, Recorded PR head, step 5, and all other sections to the other tickets. The edits are disjoint hunks, so any rebase conflict is textual only. ENG-258 depends on all of them.
- Lint `review-only` warning on criterion 5 (line 44): the target is prose in a command file that no test can run, and CLAUDE.md bars wording tests, so reviewer confirmation is allowed.
- Item 1: the section sizes match. At origin/main, steps 2 to 4 are 13,052 B and Stale PR body is 1,921 B, which agrees with the ticket's 13.1 KB and 1.9 KB. The ticket cites c04359b, and main is one commit ahead (2489f11) with these sections unchanged. The design M6.md also cites c04359b, so no edit is needed.
- Item 13: the quoted facts check out. `checkout.sh`'s header covers the replay guard and exit 4. The `simplify-proof.sh` header carries the exit meanings. The `stale-body.sh` header names the manage.md sections. The "design Behavior rules, last row" is the simplify-rule row (M6.md line 310).
- Item 17: no exception clause is added. Both the simplify brief's rule sentence and the "never delete or merge" rule stay in the brief.
- Items 3, 5, 7 to 12, 14, 15: no gap. There are no open questions, and Depends on is none. The three invariants named exist in INVARIANTS.md. Risk standard fits prose-only work with no script change. Unverified assumptions is none, and there is no external call.
- Item 14: no overlap with the other open tickets' removals. ENG-250 decides step 1 and ENG-252 and ENG-256 own Auto-merge, so none rewrite steps 2 to 4.
- Criterion 2's "about 2.7 KB" comes from the design byte target (M6.md line 249), so it is not a stale pin.

## Verdict
verdict: READY
