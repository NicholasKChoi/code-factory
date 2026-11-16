# Simplify pass, batch ENG-036

Verdict: no change. Tip stays 2a035a78a084436ea73c712c38e0c2685e539ead.

Reviewed the diff against origin/main (the checkout has no local `main` branch) in scripts/checkout.sh, tests/acceptance/test_checkout.py, commands/manage.md, agents/tech-lead.md, and CHANGELOG.md.

- Loaded common.md, the styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), and LESSONS.md. The fail-closed lesson holds: guard_replay and undo_replay die on every failed check, with no `|| true` on a deciding command.
- Reuse: the new helpers (guard_replay, replay, undo_replay) are each called once, but each has a body longer than its comment, and each isolates a distinct step. Merging them would hurt readability.
- Comments: they state hidden constraints (why the replay guard exists, which user config replay turns off), so they meet the comment bar. No ticket ids or factory-file pointers in shipped text.
- Efficiency: the loops run over a few commits, and the per-commit work is trivial.
- The `ahead` loop replaces `grep -c ... || true`, avoiding a swallowed failure.

No tests run, since nothing was edited.
