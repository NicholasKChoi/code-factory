# ENG-006 review 2 (delta mode)

Branch eng-006-rewrite-checkout-statements, tip 18c9748, reviewed `73ac991..18c9748` (5 files, prose only).

## Verdict: APPROVE

## Required fixes
1. manage.md Simplify rebase-up: landed verbatim. The old tip is now a SHA written out, with the order and the fetch command kept. Pass.
2. review.md:28 and tech-lead.md:25-26: landed verbatim (`origin/<baseBranch>` for an unstacked base). Pass.
3. manage.md:453-454 exit 2 parenthetical: landed verbatim and matches `cmd_remove` (untagged clone, dir holding checkouts, non-directory, path inside another checkout). Pass.
4. Optional: guide.md reworded as suggested; debug.md:33 rewrapped (the Log sentence moved to its own line). Pass.

## Scope check
- The delta touches only the five files above and no code or tests. Nothing else changed.
- Non-blocking: some rewrapped lines run past 100 columns (review.md remove line, manage.md exit-2 and fetch lines, guide.md). Cosmetic.

## Criteria and invariants
- All criteria that failed in review 1 (rebase-up order, `checkout.sh` exit-code statements, rules agree across agents) now pass. The rest were not touched by the delta and stay passed.
- Invariants: "Rules agree across agents" holds. The others are untouched.

## Bot and UI
No reviewBot block. No UI.

## Coverage
Read the full delta diff. I did not re-run lint because only prose changed.
