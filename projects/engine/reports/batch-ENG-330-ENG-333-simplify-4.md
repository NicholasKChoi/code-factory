# Batch ENG-330..ENG-333 simplify 4

No rebases: no member line carried `base=`.

Skipped trims:
- eng-332-board-digest-auto-fields: mark `skip`, /simplify not run.

Each `/simplify` run was a single-pass inline review, because the Agent tool was unavailable. It was not the 4-agent fan-out.

- eng-330-trust-rule-issue-readers: reviewed the diff against origin/main and found nothing to trim. `ghapi.pages` is used only by its own test (tests/acceptance/test_ghapi.py). It is part of the documented `ghapi` contract, so it was left in place.
- eng-333-drive-notices-digest: reviewed bot/run.py and docs/guide.md against origin/main and found nothing to trim. Earlier trim commits had already shared the atomic JSON write and the notice helpers.

simplify-proof: eng-330-trust-rule-issue-readers no-change /simplify reviewed the diff against origin/main in one inline pass and found nothing to trim.
simplify-proof: eng-333-drive-notices-digest no-change /simplify reviewed the diff against origin/main in one inline pass and found nothing to trim.
