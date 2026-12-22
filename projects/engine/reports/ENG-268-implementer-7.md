# ENG-268 implementer report (rework 1, text)

- Ticket: ENG-268, Migration 020 installs the python allow rules; upgrade runs `.py` migrations. This pass is Rework 1 (review, text), from reports/ENG-268-review-6.md.
- Branch: `eng-268-migration-020`, base `origin/main`
- Tip: c4819d4c5fd85d24cb8981fe4984ec783d1b8def. It is one commit on top of 459c7e0e09a33dc596fa31d2b567ff53e97be13a.
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-268-migration-020 (reused). `checkout.sh task` printed `reused ... 459c7e0`. There was no own-commit check: the checkout had no `origin/eng-268-migration-020` ref before the call, and the tip did not change.

## Required fixes applied

- [x] commands/manage.md:138 - I replaced "(for an exit 3, with the printed `normal-shell:` command)" with "(for an exit 3, with each printed `normal-shell:` command)", word for word, and ticked the box in the ticket.

## Files touched

- `commands/manage.md`: one word on line 138 ("the" becomes "each").

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py`: 8 run, OK.
- No test file changed in this pass. I edited no pre-existing test. I added or edited no acceptance spec.

## Doc claims

- `commands/manage.md:137-138`: "the migration left (for an exit 3, with each printed `normal-shell:` command)".
  - What makes it true: `migrations/020-python-allow-rules.py:152-153` and `:163-164` print one `normal-shell:` line per pending file, so one exit 3 can print more than one command.
  - `commands/upgrade.md` step 2 already says "show each printed command".

## Mutation checks

The table is the one in reports/ENG-268-implementer-5.md, built from this run:

`at 459c7e0e09a33dc596fa31d2b567ff53e97be13a 5e19f03cb8b09b97`

- At the new tip, `mutation-items.sh` prints `at c4819d4c5fd85d24cb8981fe4984ec783d1b8def 5e19f03cb8b09b97`.
- The content hash is unchanged and this pass changed no test file, so every item and its line is the same.
- No breaks were rerun, and this pass made no `mutate-ENG-268` scratch.
- That table, its scratch, its provisioning (none needed) and its tree records (`hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` before and after, matching) all stand.

## Codegen, build, lint

- codegen and build are empty in REPO.md, so there was nothing to run.
- `commands.lint` through `run.sh` at the tip exited 0. Within it, `test_allow_coverage.py` ran 20 tests (OK) and `test_load_budget.py` ran 8 (OK).
- `git diff --stat HEAD~1` shows only `commands/manage.md` (1 line changed). The task checkout is clean.

## Invariant check

- Rules agree across agents: upheld. manage.md now matches upgrade.md step 2 ("each printed command").

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None in this pass.

## Out-of-scope findings

None new. The `scripts/allow.py:148-150` finding in reports/ENG-268-implementer-5.md still stands.

## Verdict
verdict: needs_review
tip: c4819d4c5fd85d24cb8981fe4984ec783d1b8def
