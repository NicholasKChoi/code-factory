# ENG-053 spec gate 1

Verdict: READY

Checked at origin/main f774eaf.

- Grounded: the two quoted statements exist verbatim in commands/manage.md (Auto-merge: "A PR that does not qualify stays draft; list it under Needs you with the reason"; Open-PR pass step 5: "stays as it is (a draft stays draft)"). A grep of commands/, agents/, references/, and pipelines/ finds no other "stays draft" statement. This confirms the ticket's search claim.
- Other declined-PR statements (line 1110 "Otherwise never merge or un-draft", line 1142 "Never merge or un-draft except under Auto-merge") are consistent and need no change.
- Criteria are observable. The prose criteria use a base-reading criterion in place of a test, as the ticket template allows for prompt-only bugs. No tests depend on this wording.
- Open questions: none. Invariants named and not contradicted. Risk standard is correct: the change is prose only and touches no criticalPaths entry. Size is about 6 LOC. On merge is `none`. Docs: the only docs affected are the two statements plus the CHANGELOG, both in Scope.
- No overlap found with other open tickets.

Notes (non-blocking):
- The criterion "No statement in `commands/` says a declined PR is or becomes a draft" is a search over doc wording, which is allowed.
