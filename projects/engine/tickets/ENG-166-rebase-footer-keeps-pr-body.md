# ENG-166: Keep the PR body above the stack footer when rebase bookkeeping rewrites the footer

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `gh pr view <n> --json body --jq .body` returns the body text byte-for-byte as stored (no added trailing newline other than the one jq prints); `gh api -X PATCH ... -F body=@<file>` stores the file contents as the body
- **LOC estimate**: 60 (a new `footer` subcommand in `scripts/pr.sh` with its header, plus the Bookkeeping step 2 prose in `agents/rebase.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md standalone bug (rebase bookkeeping wipes PR body); evidence `reports/pr-212-rebase-1.md`, `reports/run-20261127-165109.md`

## Context

The rebase agent's Bookkeeping-only run replaced PR #212's whole body with only the stack footer (80 bytes), dropping Summary, Merge risk, Review focus and Reviewer guide; `merge.sh run` then declined `merge-failed: merge risk read failed`. The footer repair in `agents/rebase.md` Bookkeeping step 2 already says "replace only the block from the marker to the end of the body", but the read, splice, temp file and PATCH are left to a low-effort model to carry out by hand, and a missed read or splice sends the footer alone as the body. Nothing runs between the splice and the PATCH to catch a body that lost its text above the marker, and no test covers the splice, so neither a gate nor a test could catch it.

### Cause

`agents/rebase.md`, Bookkeeping step 2 (Stack footer): the splice is prose carried out by the model (`effort: low`) with a raw `gh api -X PATCH ... -F body=@<file>`; there is no script that owns the "keep everything above the marker" rule. common.md and CLAUDE.md say a mechanical step like this belongs in a script under `scripts/` with a tested contract, which the prose then calls. The same hand-splice pattern appears nowhere else: `agents/tech-lead.md` rewrites the whole body with `pr.sh body` (grep `stackMarker` and `footer` across `agents/`, `commands/`, `pipelines/`, `scripts/` finds only these two agents).

Docs: `docs/guide.md` (the rebase row of the agent table, "repairs PR bases, footers, or native stack links", and the `PR` row listing `pr.sh`)

## Scope

- `scripts/pr.sh`: add a subcommand `footer <host/owner/repo> <pr> <marker> <footer-file>` and state its contract in the header, in the style of the existing `body` subcommand (exit codes, one result line). It reads the PR's current body through `gh`, keeps every character before the marker comment `<!-- <marker> -->`, replaces from that comment to the end of the body with the contents of `<footer-file>`, and PATCHes the result back, passing the body as a file (`-F body=@<file>`) as `body` does. Required behavior:
  - the marker is absent from the body: the footer is appended after the existing body;
  - the marker is present more than once: the first occurrence starts the replaced block;
  - the body read fails (gh error, non-zero exit): no PATCH is sent, a `failed:` line is printed, non-zero exit; a footer must never be sent as the whole body because the read did not work;
  - the new body must still begin with the old body's text above the marker; the script checks this before the PATCH and sends no PATCH if it does not hold;
  - an empty `<footer-file>`, or one that does not contain `<!-- <marker> -->`, is a usage error with no gh call;
  - the marker is passed as one argument and matched as plain text, never as a pattern.
- `agents/rebase.md`, Bookkeeping step 2 (Stack footer): replace the hand read, splice, temp file, and `gh api` PATCH with a call to `pr.sh footer`, keeping the rules the step states (marker from `stackMarker` in `$PROJECT_DIR/PROJECT.md`, footer recomputed from the current topology, bare `#<n>` entries only). The agent writes only the footer block to a file; it must not write a full body. The report's "footer updated" column stays. Allow rules already cover `pr.sh` under `--with-prs` (`scripts/allow.sh`), so no allow change is needed; confirm `tests/acceptance/test_allow_coverage.py` still passes.
- Docs and statements made untrue: `agents/rebase.md` frontmatter description and the Bookkeeping text stay consistent with the new call; `docs/guide.md` rows for `rebase` and `PR` (`pr.sh`) say what each script does, so check that the `pr.sh` description covers footer repair. Search `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md` for other statements of the footer-repair procedure and fix each found (`agents/tech-lead.md` step 6 writes the footer into whole bodies and is unaffected).
- Tests: `tests/acceptance/test_pr.py` (fake `gh` on PATH, the `PrCase.gh` helper style; the helper may need to return a configurable body for the read call and record the PATCH body file contents).

**Out of scope:** changing `agents/tech-lead.md` PR body writing; the rebase Cascade; restoring bodies already damaged; the babysit restart bug filed separately; the `merge.sh` merge-risk read.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Regression test (fails at the base, where `pr.sh` has no `footer` subcommand and the splice is hand-done): given a PR body with Summary, Merge risk, Review focus and a footer block below the marker, `pr.sh footer` PATCHes a body whose text above the marker is identical to the original and whose block from the marker on is the new footer.
- [ ] A body with no marker gets the footer appended with the original text unchanged above it; a test covers it.
- [ ] A body with the marker twice: only the block from the first occurrence on is replaced; a test covers it.
- [ ] When the body read fails, no PATCH call is made, output carries a `failed:` line, and the exit is non-zero; a test fails if the footer is sent as the whole body on a failed read.
- [ ] An empty body read successfully yields the footer alone as the body (a legitimate case), distinct from the failed read above; a test covers both.
- [ ] An empty footer file, or one missing the marker comment, exits 2 with no `gh` call; a test covers each.
- [ ] A marker containing regex or glob characters is matched as plain text; a test fails if it is treated as a pattern.
- [ ] `agents/rebase.md` Bookkeeping step 2 calls `pr.sh footer` and no longer tells the agent to splice the body or PATCH it with `gh api` itself; doc and prompt wording only, scoped to `agents/rebase.md` and `docs/guide.md`.
- [ ] Every existing test that pins `pr.sh` usage text, or the allow-rule coverage, keeps its assertions or takes the new usage line.
- [ ] No INVARIANTS.md regressions

## Open questions

none
