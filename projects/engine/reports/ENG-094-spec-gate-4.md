# ENG-094 spec gate 4

**Verdict: READY**

Read at origin/main after fetch.

## Checks of note
- Parse claims in Context match `scripts/simplify-proof.sh`. The `PROOF` regex with lazy `(.*?)` and optional trailing backtick gives these values:
  - A lone backtick gives an empty value, which is dropped.
  - A doubled backtick gives the value `` ` ``, which `verified` accepts for `skill`.
  - `...` is accepted for `skill`.
  - `no-change` punctuation values already fail the `/simplify` test.
  - Empty and whitespace-only values are dropped.
  So the failing rows (punctuation-only `skill`) and the guard rows are correctly split.
- `tests/acceptance/test_simplify_proof.py` has no empty or content-free case today. Existing tests use real text and keep their assertions.
- `header_exits()` reads the `# Exits:` line before `set -euo`; the header edit must keep that line, which Scope already requires.
- `commands/manage.md` (line 1142) and the other docs do not claim content checks beyond presence, so no doc is made untrue. `test_manage_next_calls.py` asserts only the proof line form.
- Risk `standard` is correct: `scripts/simplify-proof.sh` is not in `criticalPaths`. No schema or validation threshold applies. `Unverified assumptions: none` is fine (no external service). Invariant (Merging stays gated) is not contradicted. The owner open question is about a separate ticket and does not affect the main path.
- Size is about 15 LOC and there are no dependencies. No overlapping ticket was identified.

## Notes (non-blocking)
- The implementer should check that the `.strip()` / alnum check applies after the wrapper backtick is consumed, as Scope says. A value like `` `a` `` is consumed as `a` by the regex, so the check sees only the inner text.
