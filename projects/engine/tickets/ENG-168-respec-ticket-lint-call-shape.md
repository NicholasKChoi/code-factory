# ENG-168: Manager's Rework and Re-spec ticket-lint calls use the Plugin script calls shape

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 4 (two prose lines in `commands/manage.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG follow-up of ENG-150 (`commands/manage.md` Re-spec route: the `ticket-lint.py` call is unquoted, the same Call-shape mismatch ENG-150 fixed for `verdict.py`)

## Context

`commands/manage.md` Plugin script calls "Call shape" says an allow-listed script is called as `python3` then `"${CLAUDE_PLUGIN_ROOT}/scripts/<script>"` with the path quoted. Two manager calls of `ticket-lint.py` write the path unquoted: the Rework route (Rework step 1, "then run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>`") and the Re-spec route ("After re-spec, run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>`"), while the spec-check call in the same file, `agents/spec-gate.md`, and `agents/ticket.md` quote it. The change is prose only: `tests/acceptance/test_allow_coverage.py` (`collect_calls`, `covers`) accepts the unquoted form because it matches the rule `Bash(python3 <scripts>/ticket-lint.py *)` on interpreter and script name alone, and CLAUDE.md forbids a test on prompt wording, so no gate saw the mismatch. Other unquoted script calls in `manage.md` (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh`, `fold-knowledge.sh`, `question-bot.sh`) are outside this ticket.

Docs: `commands/manage.md` Plugin script calls

## Scope

- `commands/manage.md`: in Rework step 1 and in the Owner answers re-spec paragraph (the "After re-spec, run" sentence), write the `ticket-lint.py` call with the script path quoted, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" <ticket>`, the shape the file's spec-check call already uses. Searched `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`: no other `ticket-lint.py` call is unquoted (the spec-check call in `manage.md`, `agents/spec-gate.md`, and `agents/ticket.md` are quoted; `commands/upgrade.md` and `docs/guide.md` only name the script). Searched tests: none pins these two sentences, so no test changes.

**Out of scope:** adding `--graph` or `--spec` to these two calls; other unquoted script calls in `manage.md`; changing `test_allow_coverage.py`.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

1. Prose only (no script or test can run it). Scenario: the manager, after appending a `## Rework N` section, reads Rework step 1 to lint the ticket. Base prose gives `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>` (unquoted path); corrected prose gives the quoted-path form, so the call matches Call shape and the `ticket-lint.py` allow rule. The same holds for the re-spec lint sentence. The implementer's report quotes the base prose (file and base SHA) and the changed prose for both sites; review treats a missing or non-discriminating record as a `test` finding.
2. Every `ticket-lint.py` call in `commands/manage.md` writes its script path quoted, as Plugin script calls "Call shape" states, and the `<ticket>` argument stays a placeholder with no command substitution.
3. `bash -n` and the existing acceptance suite (`commands.acceptance`) still pass with no assertion changed.

## Open questions

none
