#!/usr/bin/env bash
# Seven triage board items, one per untagged backlog bullet. Not yet run.
set -u
BOARD=/home/choin/git/code-factory/bot/board.py
Q=/home/choin/git/code-factory/.claude/code-factory/projects/engine/QUESTIONS.md
RES=reports/triage-board-research-1.md

python3 "$BOARD" "$Q" add \
  'question=Triage 1/7: a reworked stacked PR never gets its update pushed. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: stacked PRs stay stuck' \
  'recommendation=A: behavior is visibly wrong and the cause is plain; standard priority' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; the fix waits on your pick.
- When a stacked PR's lower PR is still in review, fixes to the upper PR never form a batch, so they never reach GitHub. Found while working on a ticket. Recommendation: standalone bug, standard.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 2/7: merged PRs stay in the checkpoint file. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug: a fix ticket, but nothing breaks visibly | B) Standalone chore, Priority low: clean-up, about 1 small PR | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: the stale entry stays | F) Drop: the file keeps growing' \
  'recommendation=B: no visible behavior changes, the run step just never removes the entry; low priority' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; nothing else waits on it.
- After a PR merges, its entry stays in the checkpoint file because the run step only says "update the checkpoint". Stale entries are harmless today but pile up. Recommendation: standalone chore, low.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 3/7: a finished task whose PR is unchanged never goes back to in-review. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: the task stays stuck' \
  'recommendation=A: the task state is visibly wrong and the skip rule that causes it is known; standard' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; the fix waits on your pick.
- A tested task whose branch tip equals the PR's last recorded commit stays "tested" and never returns to "in review", so it looks unfinished on the graph. Recommendation: standalone bug, standard.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 4/7: updated PRs can keep an old description and risk rating, so auto-merge may misjudge. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority high: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: auto-merge may read a stale risk' \
  'recommendation=A: wrong visible behavior, plain cause, and it touches auto-merge safety; high priority' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; the fix waits on your pick.
- When one PR in an update push is rejected as non-fast-forward, the PRs pushed before it keep their old description and merge-risk rating. Auto-merge could then read a stale risk. Recommendation: standalone bug, high.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 5/7: editing a PR description fails here with a GitHub Projects error. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority standard: switch to the working API call, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: write the workaround down, tool still fails | F) Drop: descriptions stay unedited' \
  'recommendation=A: it fails visibly (seen on two PRs) and the cause is plain, a known gh deprecation; standard' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; PR description updates wait on it.
- The gh edit command errors with a Projects (classic) deprecation message. The agents should call the GitHub API PATCH on the PR instead. Seen on two PRs. Recommendation: standalone bug, standard.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 6/7: reworking a task after its branch moved on GitHub fails or gets rejected. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority standard: a fix ticket, about 1 PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the limit, bug stays | F) Drop: rework pushes keep failing' \
  'recommendation=A: the failure is visible and the cause is plain, a sync that only runs before rework commits; standard' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; the fix waits on your pick.
- The checkout script syncs a task branch to a moved GitHub branch only if it moved before the rework commits landed. Otherwise the script stops with an error or the push is rejected. Recommendation: standalone bug, standard.
EOF

python3 "$BOARD" "$Q" add \
  'question=Triage 7/7: a superseded ticket leaves the shipping PR unable to close its issue. How do we handle it?' \
  kind=decision blocks=backlog \
  'options=A) Standalone bug, Priority low: a fix ticket, about 1 small PR | B) Standalone chore: no fix to behavior, wrong fit | C) Debug first: cause unknown, costs an investigation | D) Milestone: part of a bigger rework, slower | E) Docs only: note the rule, issue stays open | F) Drop: close such issues by hand' \
  'recommendation=A: the issue visibly never closes and the cause is plain; low since closing by hand works' \
  "research=$RES" <<'EOF'
You decide how this backlog finding is tracked; nothing else waits on it.
- When a discarded or superseded ticket names the same issue and depends on the shipping ticket, the shipping PR gets only "Refs #n", so GitHub never closes the issue. Seen once, in a tech-lead report. Recommendation: standalone bug, low.
EOF
