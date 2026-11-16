# ENG-058 spec gate 1

Verdict: NEEDS_SPEC

Base read: origin/main commands/manage.md. The Final summary has 7 steps as the ticket says (closing board check, stale-body sweep, build message, ended, commit, release, return). Handoffs is at "Mode: drive" as described. Grounding, size, risk, docs, contracts and diagrams are fine.

## Gaps

1. Acceptance / Scope (failed filing) - the ticket says a failed filing logs an `issue:` line and "the existing allowed exception to `ended` being last applies, as for a commit failure". The filing sits before `ended`, so its `issue:` line lands before `ended` and needs no exception. The exception exists only because the commit comes after `ended`. An implementer would either write a needless exception or move the filing. Also the message is built at step 3, before the filing, so a failed filing's Factory issues bullet is not yet in it. Fix: state that the `issue:` line is appended before `ended` (no exception), and that the message already built is amended with the Factory issues bullet, as the commit-failure paragraph does; delete the exception clause.
2. Scope (Q numbers) - the message is built at step 3, but the filed handoff items get their `Q<n>` only at filing. The log rule names `Q<n>` on a `needs-you:` line "when it is on the board", and Owner questions has the message name each new `Q<n>`. The ticket does not say whether the message's Needs you items carry the handoff `Q<n>`, nor whether the message is amended after filing. The implementer would guess. Fix: say either (a) the message is amended to name each filed `Q<n>` before step 7, or (b) the handoff items are not named by `Q<n>` in the message. Pick one; an owner gap only if the owner has a preference, otherwise the ticket author can choose (a).

## Notes

- The "search of commands/ for handoff" criterion is allowed (doc wording), but phrase it as "no statement of the mode-end order in `commands/`..." and drop the search framing; the candidates are manage.md lines about terminal pick (about 741), Open-PR pass step 7 (about 826), and Open-PR step 5 and the phase paragraph (about 64).
- Final summary also serves `run` and `babysit`; the ticket correctly limits the filing to a drive pass with `questionBoard` true, so the list step must say "drive pass with `questionBoard` true only" explicitly.
- The base-reading criterion should quote base prose and the base SHA, which it already requires.
