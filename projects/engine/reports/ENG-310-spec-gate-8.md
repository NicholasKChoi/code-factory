# ENG-310 spec-gate report 8

Read at `origin/main`. No scratch checkout was made. Report 4 gave READY; this pass checks Re-spec 2 and the criteria it rewrote.

Lint: exit 0, one warning (`review-only` on the docstring criterion). It is accepted under item 2, because the criterion is on doc text no test can run.

## Notes

- Re-spec 2 criteria 4 and 5 now assert file contents only, since selection cannot be observed when `--prune` removes only rules under its own scripts dir. The two-part selection mutation in criterion 5 can fail: the file under another plugin path changes.
- Criterion 6 (permission bits, skips under root with the condition stated) matches 020's `not_writable` at the base. It checks `os.access` on the file when it exists, and on the nearest existing directory otherwise. Root makes `os.access` true, so the skip is right. The Unverified assumptions entry says the same.
- Criterion 7 is root-safe. A failing `allow` write (for example `<file>.tmp` made a directory) exits non-zero past the check. 020's loop (`migrations/020-python-allow-rules.py` around lines 150-165) prints `normal-shell:` for the failing file and each later one, and exits 3. That is the behavior the ticket copies.
- The Scope and Re-spec 2 tasks are test-only fixes on a branch that review 6 found matches the contract. They name concrete test changes, and each ties to a criterion.
- Risk `standard` holds: `allow.py` is not in `criticalPaths`, and `--prune` only removes rules.
- No rule exception is added (item 17). The docs search result from report 4 still holds. The LOC estimate is 110.

## Verdict
verdict: READY
