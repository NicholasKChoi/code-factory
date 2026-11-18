Verdict: re-spec done (Re-spec 5)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-091-squash-commit-type-badge-and-body.md
Lint: `scripts/ticket-lint.py` exits 0.

## Summary

ENG-091 "squash and merge commits carry a type badge and a context body" (Chore, commands, Risk high, Milestone none, no dependencies, about 190 LOC) re-specced for the three gaps in ENG-091-spec-gate-12. Every earlier resolution is kept, and nothing else changed.

1. No-id property: the property now covers the body file and stdout. Three things are exempt: the `subject:` line (the title as read; tech-lead's title rule keeps ids out of it, and the owner's own edits pass through), the `body-file:` path, and the `#<pr>:` prefix of the exit-1 line. That line's detail names the failed step, never a ticket path or id. The Summary skip rule now also drops lines that hold `Q<digits>` or `M<digits>` as a whole word, `.claude/code-factory`, or a factory state file name. The names come from the list in references/common.md. The Summary-lines criterion gains those rows, and the failure table gains a check that the unreadable-ticket line holds no ticket id or path.
2. Prose check: a new (respec 5) criterion asserts, by anchored phrases in the Auto-merge section:
   - the merge line names `--subject` and `--body-file`;
   - `clean` follows `gh pr merge`, and every branch runs it;
   - a non-zero prepare exit runs neither ready nor merge, and logs `merge-failed`;
   - the permission paragraph names `merge-message.sh`.
   It needs one prose mutation per assertion. Scope states that the ready and merge calls stay in prose because of the Merging stays gated invariant.
3. CRLF and Source matching:
   - Unverified assumptions now says that a web-edited body may return with `\r\n` line ends.
   - A Scope bullet requires the script to treat `\r\n` as a line end, so no `\r` reaches the file or stdout. A new criterion adds the CRLF case.
   - `Source` words now match as whole words, case-insensitively, and the script header must state this. The criterion gains one table row per boundary case, including `reviewer` and `designer`.

Diagrams: the existing Auto-merge flowchart, unchanged.
Open questions: none.
Overlap with other tickets: none found.
Branch work: tip 3c189a9 still stands as Re-spec 4 describes it. The Re-spec 5 section lists what this re-spec adds.
