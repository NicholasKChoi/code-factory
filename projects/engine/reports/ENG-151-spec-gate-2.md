# ENG-151 spec gate 2

**Verdict**: READY

ticket-lint (graph and spec, base origin/main): no errors, no warnings. Read at origin/main after fetch; no Depends-on.

## Gate 1 gaps, now closed

1. stdout key collision: derived lines are `section.fixes=` and `section.gaps=<n> owner=<k> mechanical=<m>`. A block key cannot contain `.`, so no collision. A criterion covers the spec-gate fixture with `gaps:`.
2. Fences: the opener, the closer and the same-character rule are stated. An indented fence inside an item is kept verbatim in `text`. A column-0 fence inside either section is unparsed. Criteria cover both cases.
3. Two `## Spec gaps` sections are unparsed and appear in the exit-3 criterion.

## Checks passed

- The word table and keys match design/M4.md "Verdict block" and ENG-150. ENG-152 calls `verdict.parse(report, agent)`, which matches `parse(path, agent)`.
- The Required fixes and Spec gaps grammar matches design Contracts and ENG-150 Scope. The two sections are mutually exclusive by verdict, so "Required fixes must be the last `##` before Verdict" does not conflict with a Spec gaps section.
- No existing test depends on the change: it adds new files plus a CHANGELOG entry. No test enumerates `scripts/*`.
- Risk standard, size 150 LOC, On merge none, Unverified assumptions none, Invariants, Diagrams (not required) and Docs are all fine, as in gate 1. No rule exceptions are added.

## Notes (non-blocking)

- Unstated edges: a column-0 content line inside an indented fence in an item (the implementer should treat it as part of the fence, kept in `text`, or unparsed). A blank line between continuation lines of an item. Trailing spaces on `## Verdict `.
- "`verdict` appears once" duplicates the non-repeatable key rule.
- The `bash -n does not apply` clause in the py_compile criterion is filler.
- ENG-152 should pass the bare agent name (`docs`, not `code-factory:docs`) to `parse`.
