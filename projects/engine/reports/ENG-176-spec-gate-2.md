# ENG-176 spec-gate report 2

Lint: 0 errors, 1 warning (criterion 6 review-only; acceptable, it is a doc-wording criterion on text no test can run).

## Notes

- Criterion 1 "At the base the same sequence stamps the advanced ref" is not literally true: the base `record` rejects `--sha` as "not key=value" and exits non-zero. The test still fails at the base; reword to "fails at the base".
- Scope does not say `base` skips the fetch. `due` fetches and `record` does not. State that `base` reads the local ref and does not fetch, the same as `record`, or a test cannot assert equality with `record`.

## Spec gaps

- Scope / Docs (`agents/discovery.md`) - Scope has `pipelines/discovery.md` pass the captured SHA to each scanner "as its base-SHA window end", and Out of scope says the scanner itself reading a fixed SHA is not done. `agents/discovery.md` defines the window as `git log --name-only <last SHA>..origin/<baseBranch>` (line 48) and uses `<last SHA>..origin/<baseBranch>` for new debt (line 89). It also runs lint drift against `origin/<baseBranch>` (line 93). The agent has no input for a window end and keeps reading the moving ref, so the passed SHA is dead and an implementer would guess. The ticket also says to edit `agents/discovery.md` only if a statement there mentions the record-time SHA, which leaves that file unchanged. Fix: either (a) put `agents/discovery.md` in Scope, with the window end as a launch input (docs window, new-debt log, lint-drift scratch ref) and drop the Out-of-scope line, or (b) drop "passes it as each scanner's base-SHA window end" from the `pipelines/discovery.md` step 1 text, so step 1 only captures the SHA and step 3 passes it to `record`. With (b), step 1 must still say a scanner reading past S is safe, because the stamp is then only an earlier bound.
- Scope (`record --sha`) / criteria - "verified to be a commit in the repo" does not say which value is stored. `git rev-parse --verify` accepts an abbreviated SHA, a branch name, or a tag. `due` compares `sha` for exact equality with the full `origin/<baseBranch>` SHA, so a stored abbreviation or ref name makes `docs` look unscanned or look scanned forever. Fix: state that the stamped value is the full commit SHA the argument resolves to (or that only a full 40-hex SHA is accepted), and add a criterion that `record --sha <abbreviated or ref>` stores the full SHA or exits non-zero. [mechanical]

## Verdict

verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=1
