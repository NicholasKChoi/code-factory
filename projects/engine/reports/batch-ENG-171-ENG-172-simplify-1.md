# Simplify pass: ENG-171, ENG-172

/simplify was invoked in each checkout (4-angle review by subagents, fixes applied).

## eng-171-merge-pass-retries-open-prs
Fixed (scripts/declines.py): dropped NON_FINAL (use `cls not in FINAL`), built CARRIED from one hex pattern.
Skipped: shared REPO.md reader across next.sh/run-pass.py, shared test base class, per-pass decline scan restructuring, header comment trims (behavior or cross-file scope; rule prose untouched).
Tests: test_next.py (50) and test_merge.py (20) pass.

## eng-172-retro-gather-script
Fixed: collector_child's two failure handlers folded into one; test helper commit() reuses head().
Skipped: git call batching (ls-tree/show/log -p), fork machinery replacement, SOURCES/COLLECTORS table merge, checkpoint loader extraction (behavior or wording changes).
Tests: test_retro_gather.py (25) passes; bash -n and shellcheck -S warning clean.

simplify-proof: eng-171-merge-pass-retries-open-prs commit cf935dcb6a5d1e9382383cb364e7ba41cd656711
simplify-proof: eng-172-retro-gather-script commit 44b8169848bee5b68a578f001e7d033deab4c632
