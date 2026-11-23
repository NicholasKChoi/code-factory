# ENG-151 spec gate 1

**Verdict**: NEEDS_SPEC

ticket-lint (graph and spec, base origin/main): no errors, no warnings. Read at origin/main; no Depends-on.

## Gaps

1. **Scope 3 CLI / Contracts - stdout key collision.** The CLI prints every block key as `<key>=<value>`,
   then its own summary lines `fixes=<n>` and `gaps=<n> owner=<k> mechanical=<m>`. design/M4.md Contracts
   gives spec-gate the block key `gaps: <n> owner=<k> mechanical=<m>`, so a parsed spec-gate report prints
   two `gaps=` lines, one from the block and one computed. The ticket does not say which the driver
   reads, or whether they must agree. An implementer must guess (suppress one, rename one, or print
   both). Fix: pick a rule, for example the derived lines use names that no block key can take (a prefix
   or a separate form), or the derived `gaps=` is dropped for spec-gate. Say what the CLI prints when a
   block key is named `fixes` or `gaps`. Add a criterion on a spec-gate fixture that carries `gaps:`.
2. **Scope 2 "verbatim" vs "ignored for every rule" fences.** Fenced lines are ignored for every rule, yet
   `Fix.text` and `Gap.text` are the item's lines verbatim. A fenced block inside an item, with indented
   continuation (a code sample in a `criterion:` line is plausible), is either dropped from `text` or
   kept; a fence line at column 0 inside Required fixes is either skipped or a stray line. The ticket
   does not decide, and the driver copies `text` into tickets. Fix: state that fenced lines inside a
   section body are kept in the item's text when indented, and that heading/stray/item detection skips
   them, or that fences in these sections are unparsed. Also state the closing-fence rule (same char,
   at least as long as the opener, up to 3 leading spaces) so the test and the parser agree.
3. **Scope 2 Spec gaps (mechanical).** "at most one" `## Spec gaps` heading has no stated failure, unlike
   Required fixes ("else unparsed"). Fix: state that two `## Spec gaps` headings are unparsed, and add
   it to the second acceptance criterion's list of exit-3 cases.

## Checks passed

- Scope files: `scripts/verdict.py` and `tests/acceptance/test_verdict.py` are new; `scripts/drive-cost.py`
  exists and is a fitting exemplar (docstring contract, stdlib). Lint's `py_compile scripts/*.py` covers
  the new file.
- Word table and keys match design/M4.md "Verdict block" and ENG-150 (implementer and docs share a set;
  key shapes `text-only`, `tip`, `sha`, `pr`, `fail` all fit `[a-z][a-z-]*`; spec-gate's `gaps:` value
  fits "value non-empty").
- Required fixes / Spec gaps grammar is compatible with design Contracts and ENG-150 Scope (ENG-150 writes
  `- [ ]` items one per line, `### <task id>` in suite, tags `[owner]`/`[mechanical]`); ENG-152 calls
  `verdict.parse(report, agent)` as the ticket defines. `[x]` items and continuation lines are a
  superset of the design, harmless.
- Risk `standard` matches plans/M4.md B; `scripts/verdict.py` is no criticalPaths entry and hits no
  strongModelTriggers (new contract the design specifies exactly). Size 150 LOC.
- Invariants: Merging stays gated and Rules agree across agents named; no contradiction.
- Open questions none; PROJECT.md decisions not contradicted. On merge `none` is right: no allow rule, no
  prompt calls it (checked `test_allow_coverage.py`: it checks prompt calls against rules, so an unlisted
  script causes no failure).
- Existing tests: no test depends on anything this ticket changes (new files plus CHANGELOG only).
- Docs: no doc names a script list that needs `verdict.py` (docs/guide.md, README mention only allow-listed
  scripts); ENG-150 owns the agent-side statements.
- Rule exceptions: none added. Unverified assumptions `none` is right (stdlib file parsing).
- No throwaway overlap: ENG-152 consumes this; no sibling rewrites it.

## Notes

- Unspecified edges, fine to leave if the implementer is told "report order, strict": a blank line inside
  an item between continuation lines (kept in `text` or ends the item?); heading with trailing spaces
  (`## Verdict `); duplicate `verdict` key is already covered by the non-repeatable rule, so "`verdict`
  appears once" is redundant.
- Criterion 5 and the `bash -n does not apply` line in the py_compile criterion read as filler; the
  criterion could simply say `py_compile` and the acceptance suite pass.
- ENG-152 should pass the bare agent name (`docs`, not `code-factory:docs`) to `parse`; worth a line in
  ENG-152, not here.
