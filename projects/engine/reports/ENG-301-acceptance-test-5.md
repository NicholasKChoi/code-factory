# ENG-301 acceptance-test report (5)

Branch `eng-301-port-decided`, tip `dd35144d07fddd3964b0f1d324eddbe3eafe39fb`.

## Tests written

None. The diff already adds the spec files below, and they cover every criterion observable through the script boundary. Rewriting or duplicating them is forbidden.

- `tests/acceptance/test_decided_model.py` with `models/decided.json`: runs every (state, input) transition on the `py` impl and on the `sh` impl from `origin.commit`. It covers:
  - a task with all three sources, an archived-only task, a milestone, `backlog`, and an id with no design;
  - several ids reaching the same lines;
  - the first-token-only `blocks` match and a gloss word;
  - whitespace folding;
  - exit 1 for a bad encoding, a bad table, and a missing `PROJECT.md`;
  - exit 2 for each usage error.
  - Stderr patterns use `{script}`, so the usage line and the missing-file message must name `decided.py`.
- `tests/acceptance/test_decided.py` (existing cases run against `decided.py`, plus the new `test_imports_resolve_from_another_working_directory`): the other-working-directory case.

## Run

The command was run with `run.sh`, with no `acceptanceSetup` configured:

`python3 -m unittest discover -s tests/acceptance -p 'test_decided*.py' -v`

Result: 114 tests ran and all passed. The harness ran. Commit: none (no tests added). Tip is unchanged.

## Skipped tests

None. The verbose output contained no skip.

## Mutation checks

None. I added no test, row, or assertion. The implementer's own tests are outside this unit.

## Failures

None.

## Criteria not expressible in this harness

- The grep for `decided.sh` in prompts, templates, and docs is not a boundary test. CLAUDE.md forbids tests that assert prompt wording.
- `commands.lint` and the load-budget and allow-coverage tests are not part of this gate.

## Verdict

verdict: PASS
tip: dd35144d07fddd3964b0f1d324eddbe3eafe39fb
