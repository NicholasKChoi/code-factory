# ENG-231 spec-gate 4

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-231-next-py-chat-design-wait.md` (Bug, Risk high, base main at 2828c80).

## Checks

- **ticket-lint**: exit 0. The warnings are sibling-overlap on `docs/guide.md` (ENG-223 to ENG-228) and on `scripts/next.sh` (ENG-224), plus review-only on criterion 9. Judgment:
  - The `docs/guide.md` overlap is acceptable: the file is a `hubFiles` entry and the edits are in different sections.
  - ENG-224 names `next.sh` only as searched and left unchanged.
  - Criterion 9 covers prose in manage.md, guide.md, and a docstring, which no test can run, so review may confirm it.
- **Open questions**: `none`. Q201 is answered (Hypothesis) and the ticket's Scope, criteria, On merge, and Unverified assumptions all carry the choice. This closes the one gap of spec-gate-2.
- **Grounding**: `scripts/next.sh`, `scripts/declines.py` (line 2 says "Imported by merge.sh decline and next.sh"), `commands/manage.md` Mode `next` rule 1 and the drive-table design terminal (line 1343), `tests/acceptance/test_ci_shard.py` (its `ci.yml` checks read only the shard call and the concurrency block), `.github/workflows/ci.yml` (the `acceptance` job has no install step today) and `tests/acceptance/test_load_budget.py` all exist at origin/main. `tests/acceptance/requirements.txt` is new and marked so. ENG-230 is integrated, so the manage.md byte ratchet exists.
- **Callers**: the search shows every caller runs `next.sh` as a command line. `allow.sh:64` and `test_allow_coverage.py` stay true through the wrapper.
- **Existing tests**: no test sets `designQuestions: chat`. `ci-shard.py` picks up the new test file with no other edit. Adding a pip step to the acceptance job does not affect the `ci.yml` checks.
- **Docs**: the stale statements found (manage.md rule 1 and the design terminal, the guide's `designQuestions: chat` paragraph and `pick: wait` sentence, the `declines.py` docstring, the Developing note) are all in Scope. The drive-loop.sh, pr.sh, merge-message.sh, and stale-body.sh mentions stay true through the wrapper.
- **Risk high, untested hotspots**: each has a failing test that runs locally.
  - The new rule's five conditions: criteria 1 to 3.
  - Rule order and the `then:` pick: `test_next.py` parity plus a per-rule mutation in criterion 4.
  - The wrapper's exit code and stdout passthrough: `test_next.py` runs through it.
  - The forced-pick and `wait` invariants: the CI property tests of criteria 5 and 6, plus the example cases locally.
- **Rule exception (item 17)**: the new blocked case is covered by editing every statement found (manage.md rule 1 and the drive terminal, the guide) and by moving the decision into the tested `next.py`.
- **Unverified assumptions**: the Hypothesis behaviors the tests rely on are listed and rest on the CI run.
- **Input validation**: one `designQuestions` line read by hand, under the threshold. `next.py` stays stdlib only per Decisions.

## Notes

- The property tests cannot run in the sandbox. Criteria 5 and 6 are proven only by the CI run on the PR head, as the ticket states. Tech-lead should confirm in that run that the property ran and was not skipped.
- The Tooling-gaps skip is allowed by common.md Tests only once the On merge entry lands. The skip guard makes `CI=true` fail instead, so nothing passes silently in the meantime.

## Verdict
verdict: READY
