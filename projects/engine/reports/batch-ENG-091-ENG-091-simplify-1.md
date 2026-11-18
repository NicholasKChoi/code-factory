# Batch ENG-091 simplify, run 1

Branch eng-091-squash-commit-type-badge-and-body, tip 0ecd603ce80c8d2178302219e1c9c01bba5b35e4 (unchanged, no trim commit).

Ran /simplify (Skill tool) in the task checkout: 4 parallel cleanup agents (reuse, simplification, efficiency, altitude).

Applied: none. One candidate (drop `str()` in merge-message.sh title normalisation) was tried and reverted: a non-string JSON title would then raise AttributeError outside the `except`, a behavior change.

Skipped, with reason:
- Reuse/altitude: share graph/ticket parsing with ticket-lint.py/graph.sh, move merge into the script, pass titles via file. No importable shared module exists; these need changes beyond the diff or alter the reviewed design.
- Simplification: python/bash stdout split in merge-message.sh, header trim, test consolidation, dropping prose-pinning tests, trimming manage.md/tech-lead.md/CHANGELOG prose. These alter script contract or test coverage the spec calls for, or are cosmetic; high-risk ticket, so left for review judgment.
- Efficiency: one fork or parse per merge, millisecond-level. Not worth it.

Tests: `python3 -m unittest discover -s bot/tests` OK (83, 21 skipped); acceptance files test_merge_message.py (20) and test_pr_title_prose.py (3) OK on the unchanged tip.

simplify-proof: eng-091-squash-commit-type-badge-and-body no-change /simplify ran with four cleanup agents and its findings were skipped or reverted as behavior-changing or out of scope.

Final branch tip: 0ecd603ce80c8d2178302219e1c9c01bba5b35e4
