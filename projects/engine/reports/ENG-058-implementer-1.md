# ENG-058 implementer report 1

Status: needs_review
Branch: eng-058-handoff-filing-order-in-final-summary, tip 8b79e764a346fc9d194d6b6efe57ae0ef9a71ba9, base 918c29d8f51a4ec7da255f8349cd25e18b65a600
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-058-handoff-filing-order-in-final-summary

## Files
- commands/manage.md: Final summary gets new step 4 (handoff filing), steps renumbered to 8, commit-failure paragraph refers to step 6; Handoffs refers to that step; open-PR pass step 7 lists handoff filing in the ending order.
- CHANGELOG.md: Unreleased entry.

## Base reading (prose-only Bug, no scratch checkout)
Base 918c29d, commands/manage.md Final summary: "3. Build the message ... 4. Append `ended ...` 5. Commit the state dir ... 6. `$L release` 7. Return the message". No handoff filing step, while Handoffs says "everything under Needs you that the board does not already carry is filed as a `kind=handoff` item" with no moment. A filing after step 5 is uncommitted.
Changed: step 4 "In a drive pass with `questionBoard` true, file the handoff items ... Log `needs-you: Q<n> <question>` for each, then amend the message to name each filed item's `Q<n>` ...", before `ended` (step 5) and the commit (step 6).

## Doc claims (all in commands/manage.md Final summary unless noted)
- Step 4 text: skips items the closing board check routed or `$B list` shows open (Handoffs: "Skip one `$B list` already shows open"; step 1 is the closing board check). Other modes and `questionBoard` false skip it (Handoffs: drive pass with `questionBoard` true).
- Failure: `issue:` line before `ended`, Factory issues bullet "as for a failed commit below", item stays under Needs you without a `Q<n>`. The existing "one allowed exception" sentence is only about the commit failure and is unchanged (the filing precedes `ended`).
- Handoffs: "at the step Final summary gives for it".
- Open-PR pass step 7: "(its handoff filing, `ended` line, commit, and release)".
- Log line `needs-you: Q<n>` follows the Question board Filing bullet; the Q<n> naming rule from the spec-gate note is satisfied by logging and amending the message.
- CHANGELOG entry restates the above.

## Checks
- Searched commands/ for `handoff`: the remaining statements (manage.md Mode: drive terminal pick, line ~741, Legacy handoff, Handoffs; upgrade.md line 10) do not order filing against the commit or message build. Line ~741 only says a terminal pick ends through the Final summary order.
- No code, tests, codegen, build, or lint apply (prose only; lint command covers scripts only, not run). Mutation checks: none, no tests.
- Unverified assumptions added: none. Invariants (Rules agree across agents): upheld, no other agent file states the order.
- Out-of-scope findings: none.
