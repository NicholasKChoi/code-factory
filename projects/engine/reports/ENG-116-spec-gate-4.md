# ENG-116 spec-gate report 4

**Verdict: READY**

ticket-lint --graph --spec at origin/main: no errors, no warnings (exit 0).

All four gaps from report 2 are closed:
1. Invariants now lists "Rules agree across agents" with the touched files.
2. The confirmed-RCA path is in Scope, with `Docs:` as the last line of Context after the RCA subsections.
3. The heading `## Proposed docs item` is named, and its readers are in Scope (`pipelines/standalone.md`, `pipelines/debug.md`, `pipelines/docs.md`).
4. The `none` rule is now "non-empty text after `none`".

Other items checked at origin/main:
- **Grounded scope**: every named file and function exists (`agents/ticket.md` bullets, `pipelines/*` sections, `commands/manage.md` Backlog intake, `spec_checks`, `missing_at`).
- **Existing tests**: `bot/tests/test_ticket_lint.py` `test_valid_types_pass` lints `Type: Bug` and asserts `(0, "")`. Scope covers it with the rule "keep the assertion, add a `Docs:` line to the fixture". No other Bug-typed lint fixture exists. `tests/acceptance/test_pr.py` uses Bug only for badges, not lint.
- **Template**: `test_template_lints_clean` holds because the template's Type is the placeholder and the new rule is skipped for the template.
- **Token filter**: `missing_at` skips extension-less tokens and tokens with spaces. This matches criterion 4.
- **Dependencies**: no other open ticket in TASK-GRAPH touches these files.
- **Risk**: `standard` is right. `ticket-lint.py` is not in criticalPaths.

## Notes (non-blocking)

- The standalone `## ticket` section describes launches for tagged items. Re-spec launches happen in the `commands/manage.md` needs_spec flow (around line 537), which does not point at it. Scope says the standalone sentence covers re-specs. Consider adding a short pointer in the manage.md re-spec step, or word the standalone sentence as "any ticket agent return for a Bug".
- Ticket does not say whether the filed bullet carries a `[follow-up <id>]` marker (Backlog intake). Either choice works. The proposal's `file:symbol` is what the match rule needs, and it is carried.
- The Scope token filter skips a token only through its own rules. The `new|create|add` line exemption in `spec_checks` is Scope-specific. A `Docs: none` line that names a new doc path in backticks would be reported under `--spec` unless the implementer also applies that exemption. Since `none` items are titles, this is unlikely to matter.
