# ENG-335 spec-gate report 4

Read at `origin/main` (880eafd5). The Depends-on tickets ENG-331 and ENG-332 are not integrated, so I read their tickets for `item_class` and `DIGEST_MAX`. Lint: 0 errors, 3 warnings, the same three that spec-gate-2 accepted:
- `sibling-overlap` with ENG-333 on `docs/guide.md`: a hub file, so the conflict is mechanical.
- `loc` 560: the estimate gives the one-unit reason (the REPO.md boolean-to-map change cannot land in parts).
- `review-only` on the docs-prose criterion: it is about prose, which a reviewer may confirm.

All three gaps from spec-gate-2 are closed:
- `board.digest` now ignores the `[triage each]` marker. The ticket has a Scope line and a criterion for it, and an unmarked bullet keeps its base digest. I checked that base `digest` hashes the whole text, and that `backlog.tag`'s `TAG` regex reads only the tag words.
- Only "no matching item" counts as `gone`. Any other failure keeps the digest item for a re-run, and a criterion tests it.
- `pipelines/milestone.md` is listed. I re-ran the search over `docs/`, `pipelines/`, `references/`, `agents/`, `commands/`, and `templates/`. Every hit that says a question is always filed is in Scope: the guide lines 205 and 215, the discovery.md lines 45, 65, and 87, the milestone.md lines 12 and 14, the standalone.md and docs.md NEEDS_DESIGN lines, and the `templates/REPO.md` line 113 comment. The `questions.md` sites stay true.
- Row 4 now states the mapping from recs tag to backlog tag.

Other checks:
- Every named file and function exists at the base: `answers.py` (`tag_item`, `label`, `act`), `backlog.py` (`tag`, `tally`), `board.py` (`digest`, `backlog_digest`), `templates/REPO.md` (`triage.auto` at line 103, `stateVersion: 24`), and `migrations/024`. New files are marked new.
- The migration number is "the next free", which handles the possible 025 collision with ENG-332.
- The `label()` rule gives `accept all recommended`, `ask me one at a time`, and `drop all` from the C6 option texts, so the rule fires on them.
- No test at the base pins the template's `triage` block or `stateVersion` by value. The `migration-check` models use their own fixtures. The ticket's rule for existing tests covers the rest.
- Risk `high` is right. The hotspots each have a failing test: the row order, the board-write-before-tag order (lock held), the `gone` rule (a duplicate digest keeps the item), the marker and digest, and migration idempotence.
- Unverified assumptions `none` is right: the code is local stdlib only.

Notes:
- `triage.py apply` with only auto-tag entries may not need the board lock at all. Criterion 4 (lock held, exit 1) should be built with a digest or ask in the recs. The implementer can pick that setup.
- `backlog.py` header line 55 mentions `triage.auto`. It is in the header that Scope already edits, so re-read it then.

## Verdict
verdict: READY
