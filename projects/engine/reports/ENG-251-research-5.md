# ENG-251 research (frame): behind-caller exit 4

Depth frame: source only (reports/ENG-251-spec-gate-4.md, gap 1). Nothing else read; the facts below are the gate's, unverified by me.

## Question
When the base-behind caller of `rebase.sh --caller behind` gets exit 4, does the manager stop at Needs you (today) or launch the rebase agent (design table)? Changes: one row of the design mapping table and manage.md exit-routing table, plus a test row.

## Options
- A) `4 | behind | action: needs-you` - table row changes, test row added; today's Needs you handling and `failed` `behind:` result stay. Cost: small edit to the design table. Rules out: rebase-agent launch on exit 4. Conflicts: the design table as written (it is the row being changed).
- B) Keep the table (exit 4 -> `action: rebase-agent whole-stack`) and define launch arguments and a `behind:` result for it. Cost: new behavior and new spec. Rules out: nothing, but in the fork form exit 4 means the script refused (PR not DIRTY or BEHIND, graph row not `in_review`, unexpected tip), so it would rebase a PR the script just refused, and the fork form passes no old tip, so the arguments are undefined. Conflicts: the `awaiting_merge` refusal that manage.md Reconcile relies on.

## Recommendation
A: it keeps the safe existing behavior; B rebases a PR the script refused and has no defined arguments.

## Unknowns
Not verified against origin/main code (frame depth); relies on the spec gate's account. Gap 2 (mechanical: say the Babysitting step still follows `action: bookkeeping` for the reconcile caller) needs no owner decision.

## Sources
reports/ENG-251-spec-gate-4.md lines 23-24. decided.sh for ENG-251 returned only project and M6 script-design decisions (action lines printed, manager acts; `--caller` on rebase.sh); none bears on this choice.

## Board item

## Q?: Rebase script refuses a PR (exit 4): stop and ask you, or rebase it anyway?
kind: decision
blocks: ENG-251
options: A) Stop and ask you, as today: keeps the safe behavior, one table row changes | B) Rebase it anyway: new behavior, rebases a PR the script just refused
recommendation: A: keeps today's safe behavior; B would rebase a PR the script refused and has no defined arguments
research: reports/ENG-251-research-5.md
links: (none; ticket link not built, the call is outside the board draft step)

The spec for the rebase script's new caller-action lines says that when the base-behind check gets "refused" (exit 4), the manager rebases the whole stack. Today it stops and asks you instead. Only you can pick which; the rebase-action spec and the three tickets after it wait on it.
- Refusal means the PR is not out of date, is already awaiting merge, or its tip is not the expected one.
- Rebasing after such a refusal would change a PR the script judged unsafe to touch.
