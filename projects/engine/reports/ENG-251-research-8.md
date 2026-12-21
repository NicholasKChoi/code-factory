# ENG-251 research 8 (depth frame)

## Question
Who stops the launched rebase agent from force-pushing a PR the script refused to rebase: the script (prints `needs-you` for refusal causes) or a tested code-side guard the agent runs?

## Options
- A) Script splits the fork-form exit 4 - `action: needs-you` for refusal causes (row not `in_review`, PR not DIRTY or BEHIND, expected tip not `origin/<branch>`); `action: rebase-agent whole-stack` only for other fork-form exit 4 causes. Test rows per cause. - Tradeoff: the guard is tested; a refusal never launches an agent, so the already-CLEAN PR case stays a no-launch Needs-you, as before. Rules out agent help on refusals (only matters if a rebase could fix one, which the gate says it cannot). - Conflicts: none; fits design decision "decision scripts print actions, the manager acts". Partly narrows Q218 (B).
- B) Keep Q218 (B): refusals launch the agent too; Scope names a code-side guard script the agent calls before any push, with a tested exit. - Tradeoff: one more script and its tests; one sonnet launch per base tip for an already-CLEAN PR; a model can still skip the guard call, so protection is only as good as the prompt that calls it. - Conflicts: none stated.

## Recommendation
A: the script already knows the refusal cause, so a printed `needs-you` is testable and prevents the launch. B leaves an irreversible force-push of an `awaiting_merge` PR depending on the agent running the guard.

## Unknowns
Not verified at frame depth: the exact set of "other fork-form exit 4 causes" that still launch, and whether any refusal cause is one a rebase could fix. The spec gate lists three refusal causes; the implementer should check the script for others.

## Sources
- reports/ENG-251-spec-gate-7.md:19, 23 (gap and options)
- decided.sh output for ENG-251: design M6 "Decision scripts print actions and the manager acts"; `rebase.sh` gains `--caller`.

## Board item (draft, not filed)

## Q?: Should a refused rebase of a PR ever launch the rebase agent? No: the script sends it to you instead
kind: decision
blocks: ENG-251
options: A) Refusals go to Needs you, no agent launch: the script decides, with a test per cause | B) Refusals still launch the agent behind a tested check script: one extra launch per base change
recommendation: A: the script already knows why it refused, and a force-push of a PR awaiting merge cannot be undone by a revert
research: reports/ENG-251-research-8.md
links: https://github.com/NicholasKChoi/code-factory/blob/25c0dc5d42044ec263894ab39c28620b43d42617/projects/engine/tickets/ENG-251-rebase-caller-action-lines.md

You decide how much risk to accept on a PR that is awaiting merge; the rebase-caller ticket is stalled until this is settled.
Decided so far: Scripts print what to do and the manager acts; bookkeeping writes stay in the script.
- Today the only thing stopping the launched agent from force-pushing such a PR is a written rule in its prompt, with no test behind it.
- Refusal causes: the PR is not in review, it is already clean (not behind or conflicting), or the expected tip is not the branch tip.
- Under B, an already-clean PR launches one cheap agent per base change; under A it goes to Needs you, as it does now.

### Answer
