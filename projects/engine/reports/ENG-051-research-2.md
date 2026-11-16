# ENG-051 research 2 (frame): allow.sh rules for auto-upgrade

Question: let headless `claude -p` passes run upgrade-plan.sh, state-version.sh, and migrations/*.sh without a prompt?
Changes: scripts/allow.sh base rules. Blocks ENG-051 (Auto-upgrade state in manager pass).
Source: reports/ENG-051-ticket-6.md, ticket Scope 9. Frame depth: nothing new gathered.

Options
- A) Allow all three: .sh migrations run unattended; widest permission.
- B) Allow upgrade-plan.sh and state-version.sh only: a denied .sh migration stops auto-upgrade and falls back, naming the allow.sh command to run by hand.
- C) Add no allow rules: auto-upgrade works only where the owner already allowed these calls.

Recommendation: B. Least permission that makes the plan step work; migrations may edit the repo and stay a human step.

Unknowns: whether any shipped migration is .sh (not checked at frame depth).

Board item: filed as Q61 in QUESTIONS.md (kind=decision, blocks=ENG-051).
