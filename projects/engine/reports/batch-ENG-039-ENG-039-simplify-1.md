# Simplify pass, batch ENG-039

Verdict: no trim needed. Tip unchanged: f3e0d777da987d0edce1eeda2dc5d478283a763c (nothing committed, nothing pushed).

Loaded: common.md, REPO.md styleSources (CLAUDE.md, references/common.md, commands/upgrade.md), LESSONS.md (one entry, scripts/migrations fail-closed rule; the diff adds no destructive step, and the fingerprint glob keeps its existing `|| true` on a non-destructive hash).

Reviewed the diff against origin/main (CHANGELOG, agents/tech-lead.md, commands/manage.md, scripts/drive-loop.sh, tests/acceptance/test_drive_loop.py). Comments pass the comment bar, the new test is table-driven and each row can fail, no single-call-site helpers or reuse misses found.

Checks run: `bash -n` and `shellcheck -S warning` on scripts/drive-loop.sh clean; `python3 -m unittest discover -s bot/tests`: 71 tests OK (18 skipped). No e2e or acceptance run.
