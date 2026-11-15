# ENG-009 ticket 2 (re-spec 1)

File: tickets/ENG-009-drive-log-cost-totals.md. Lint passes. Type stays Chore; the open question is removed (Open questions: none).

Folded in:
- Rounding rule: at most 4 decimals, 0.1+0.2 prints 0.3, a sub-cent pass is not shown as 0. This is a Scope line and a criterion.
- Criterion 7: the guide.md paragraph never names cost, so Scope now requires one clause there. All three docs must say the log includes the cost total. Released CHANGELOG history stays unchanged.
- Invariants: added "Merging stays gated" with no `gh` calls added, plus a matching diff criterion.
- Test notes: the stub answers `plugin list --json` and emits an init record with `code-factory:manage`. Set CODE_FACTORY_DRIVE_RETRY_WAIT=0 and a short debounce. A boolean `total_cost_usd` is non-numeric (Scope and criterion). The usage-limit path is not required in tests.

Re-spec 1 section appended. No overlap with other tickets.
