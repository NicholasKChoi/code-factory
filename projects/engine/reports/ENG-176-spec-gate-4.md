# ENG-176 spec-gate report 4

Lint: 0 errors, 1 warning (the doc-wording criterion, review-only; allowed for text no test can run).

Both gaps from report 2 are closed: step 1 only captures the SHA (the scanners get no window end, and the ticket says a scanner reading past it is safe), and `record --sha` stores the full resolved SHA with its own criterion. `base` is stated as not fetching.

## Notes

- Grounded: `scripts/discovery.sh` has the `sha=` line and the `entry.update(... sha=sha)` call. `pipelines/discovery.md` has the call block and steps 1 and 3. The `DISC` row is at `docs/guide.md:143`. `due` compares `sha` by exact equality. `agents/discovery.md` only mentions "(time, base SHA, watermarks)" at line 13, which stays true.
- No existing test depends on the usage text. `test_record_rejects_bad_input_without_writing_state` only asserts a non-zero exit, so changing the usage text is safe.
- `base` runs after the script's existing `sha` resolution line, so the implementation can reuse it. It must exit non-zero with nothing printed when `sha` is empty.

## Verdict

verdict: READY
