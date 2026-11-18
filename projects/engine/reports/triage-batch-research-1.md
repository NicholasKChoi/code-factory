# Triage batch research 1: drafted board items (#40, #42, #44, #50)

Not filed. Each is the `$B add` argument set, in the shape of Q87. Research field omitted (frame depth).

## Item 1 (#40)

question=#40 designer: list what already exists at each target: how to track it?
kind=decision
options=A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation=B: one prompt edit, effect cannot be shown; Priority medium
--- body
You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #40: agents/designer.md should make the designer list what can already exist at each name-addressed target (file, directory, link, branch). Three tickets (ENG-003, 004, 005) were re-specified, about 8 spec-gate rounds, over checkout.sh edge cases.
- Recommended: B (chore), Priority medium. It is a prompt-wording change in one file; it should cut repeat spec rounds, but its effect cannot be proven.

## Item 2 (#42)

question=#42 designer: trace every caller of a new contract: how to track it?
kind=decision
options=A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation=B: one prompt rule, the contradiction is already fixed; Priority medium
--- body
You decide how this issue is tracked; the scanner's pick is chore. Nothing else waits on it.
- GitHub issue #42: agents/designer.md should make the designer trace every caller of a new contract to the arguments that caller actually has. ENG-006 was reworked because discovery was launched without a project directory and a scratch clone had no local base branch.
- The related contradiction in common.md is already fixed, so only the process rule remains.
- Recommended: B (chore), Priority medium. A small prompt edit that prevents contract changes breaking callers.

## Item 3 (#44)

question=#44 git network calls hang in sandbox: how to track it?
kind=decision
options=A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation=A: real defect with a clear fix; Priority high
--- body
You decide how this issue is tracked; the scanner's pick is a bug. Nothing else waits on it.
- GitHub issue #44: git push, fetch and ls-remote over SSH hung 6 times in sandboxed sessions. checkout.sh has no timeout or non-interactive setting around them. A hang stalls a whole run until the tool timeout, and one stalled agent read a stale origin/main.
- Fix: bound the calls and fall back to HTTPS. The exact design needs a judgment call, but the cause is known.
- Recommended: A (bug), Priority high. It repeatedly stalls runs.

## Item 4 (#50)

question=#50 cap open triage questions: how to track it?
kind=decision
options=A) Standalone bug: a defect ticket, one PR | B) Standalone chore: small upkeep ticket, one PR | C) Debug, cause unknown: investigate first | D) Milestone: plan with a design, several PRs | E) Docs only: write it down, no code | F) Drop: close it, no work
recommendation=D: new settings, a migration and intake changes need a design; Priority medium
--- body
You decide how this issue is tracked; the scanner's pick is milestone. Nothing else waits on it.
- GitHub issue #50: after the M1 retro, 18 triage questions were filed at once, too many to clear from a phone. Proposal: cap open triage questions (triage.maxOpen, with a digest) and make auto-triage depend on class and confidence.
- Nothing like it exists yet. It adds new REPO.md fields, a migration with a stateVersion bump, and changes to manage.md intake, so it spans several PRs.
- Recommended: D (milestone), Priority medium.
