# ENG-327 spec gate

Read at `origin/main` 0199545. `ticket-lint.py --graph --spec` exits 0 with no output.

The diagnosis holds by reading `read_critical_paths`: a non-empty one-line list yields nothing, and `[]` in a key-line comment empties a block list. All three test criteria fail at the base. `ticket-deps.py` and `ticket-lint.py` are the only callers. No scratch checkout was made and no test was run.

## Notes

- Multi-line flow lists and flow mappings can stay unsupported. The gap below is only about whether they are ignored silently.
- `docs/guide.md` mentions neither field, so the proposed docs item remains a sound follow-up.

## Spec gaps

- Scope / Out of scope - "reporting an error for an unrecognized list form" is excluded, but the PROJECT.md Decision of 2026-11-23 says hand readers of REPO.md reject any form they do not know, in place of the schema-library rule - the ticket adds an accepted input form to such a reader, and an implementer following Out of scope would leave a flow mapping, an unterminated or multi-line list, or a scalar silently read as no paths (or split into bogus ones), so `critical-path` is skipped without a word - bring the rejection into Scope for a key-line value that is neither empty, `[]`, nor a flat list of path strings; state what `ticket-lint.py --spec` and `ticket-deps.py` each print and exit with then (`ticket-deps.py` `main` catches only `OSError` and `UnicodeDecodeError` around this call); and add a test criterion for it. Only an owner waiver of the Decision would justify keeping the exclusion.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
