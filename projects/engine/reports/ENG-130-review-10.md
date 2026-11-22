# ENG-130 review 10 (delta, fecb52e..8514302, Rework 2)

Verdict: REQUEST CHANGES

Delta reviewed: commit 8514302 (the rebase onto origin/main 2e56153 aside; range-diff shows 620cacd and eaf739f unchanged apart from CHANGELOG context). Files: scripts/allow.sh, tests/acceptance/test_allow_coverage.py, commands/init.md, CHANGELOG.md.

## Blocking findings

1. `commands/upgrade.md:31`, `:39`, `:51` - invariant (Rules agree across agents) / checklist(Every diff: rules consistent) - (text) - The delta adds `code-repo.sh` to the `allow.sh` base group and to init.md's base list, but upgrade.md's Permissions check, which lists every base rule an existing install must hold (precedent: 2e56153 added `batch-risk.sh` to these same three places), does not name it. An existing install never gets told to re-run `allow.sh`, so research's `code-repo.sh` lookup stays denied in a headless drive pass, which is the failure this rework exists to fix. Direction, apply verbatim:
   - line 31: replace ``` `simplify-proof.sh`, `batch-risk.sh`, `question-bot.sh start` (the entry must contain``` with ``` `simplify-proof.sh`, `batch-risk.sh`, `code-repo.sh`, `question-bot.sh start` (the entry must contain```
   - line 39: replace ``` `simplify-proof.sh`, `batch-risk.sh`, `question-bot.sh start`, `stale-body.sh`, `checks-evidence.sh`, or `merge-message.sh` (`allow.sh` ``` with ``` `simplify-proof.sh`, `batch-risk.sh`, `code-repo.sh`, `question-bot.sh start`, `stale-body.sh`, `checks-evidence.sh`, or `merge-message.sh` (`allow.sh` ```
   - line 51-52: replace ``every member as `high` (manage.md Batch gate);`` with ``every member as `high` (manage.md Batch gate); without the `code-repo.sh` rule research's code-repo lookup is denied, so its board items cite code as plain `path:line`;``
   Facts kept: every existing script name in both lists, their order, and the flag-free grouping ("`allow.sh` grants these without a flag"); the batch-risk cost clause is unchanged, the new clause only follows it. Change nothing else.

## Spec gaps

None blocking. See note 1.

## Rework 2 Required fixes

- Acceptance passes again: implementer-9 records 571 tests OK. Cause verified by reading `tests/acceptance/test_allow_coverage.py:11-13`: `CALL`'s `(?P<rest>[^\n]*)` consumes the rest of the line, so the nested `$(bash .../code-repo.sh ...)` in spec-gate.md:38, ticket.md:238, manage.md:615 (after the first `ticket-lint.py` match) is never collected; research.md:56 is the only call where it is the first match. No rule or exemption covered any caller, so adding a rule is the permitted branch. Landed.
- Rule breadth: one path only, `"Bash(bash $scripts/code-repo.sh *)"` (scripts/allow.sh:62). `code-repo.sh` only reads git config / rev-parse and prints a path, so it fits the base (read-only) group.
- Acceptance row: added to `test_base_rules_cover_...` (count 7 to 8). Mutation recorded in implementer-9 (rule removed, both this row and `test_every_prompt_call_is_allowed_or_exempt` fail on "no allow.sh rule matches"). The row can fail. The edit to this pre-existing test is covered by the Required fix's "a new rule needs its acceptance row".
- CHANGELOG: sentence added, true against allow.sh:62.

## Acceptance criteria

None are tagged (rework N); earlier criteria were passed in review-6/8 and the delta does not touch agents/research.md. Criterion 5 ("`scripts/` unchanged") is now literally false for scripts/allow.sh; see note 1.

## Invariants

- Rules agree across agents: violated (finding 1). allow.sh header, init.md:170, and CHANGELOG agree; upgrade.md does not.
- State upgrades are never skipped: not touched (no REPO.md field or state format).
- Merging stays gated: holds; the new rule allows a read-only script.
- Plugin paths stay portable: holds; no prompt path changed.

## Doc claims checked

- allow.sh header "code-repo" in always-allowed list: true (allow.sh:62).
- init.md:170 base list names `code-repo.sh`: true.
- CHANGELOG "adds a `code-repo.sh` rule to the base group, which the research step's code-repo lookup needs": true.

## Lint

`commands.lint` (bash -n, py_compile, shellcheck -S warning) via run.sh: clean, exit 0.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## Non-blocking notes

1. The ticket's criterion "`templates/QUESTIONS.md`, `bot/`, and `scripts/` are unchanged" contradicts the Rework 2 Required fix that allows the `allow.sh` rule. The manager should amend that criterion (for example, "scripts/ unchanged except the `allow.sh` `code-repo.sh` rule") so a later gate does not bounce on it.
2. Out of scope: the `CALL` regex blind spot at tests/acceptance/test_allow_coverage.py:13 hides any second script call on a line (the three nested `code-repo.sh` calls were unchecked). Worth a BACKLOG item: collect calls with a non-consuming `rest` or re-scan `rest`.

## Coverage

Reviewed: the full delta diff, test_allow_coverage.py collector and the edited test, scripts/code-repo.sh, every `code-repo.sh` reader in agents/commands/pipelines/references/scripts/docs, commands/upgrade.md Permissions check, docs/guide.md script table (GATES row already names code-repo.sh; no allow list there). Not run: acceptance tests (gate rule); relied on implementer-9's run and mutation record. No UI; no inspection.
