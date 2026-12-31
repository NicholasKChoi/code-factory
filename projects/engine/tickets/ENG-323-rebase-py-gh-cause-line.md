# ENG-323: Stop rebase.py gluing gh's stderr to its fallback text

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths `scripts/**`; the change only words a failure line and calls no gh create, ready, or merge); Rules agree across agents; Plugin paths stay portable (both guard the agent prompts, which this change does not edit)
- **Unverified assumptions**: none
- **LOC estimate**: 5 (the gh failure branch of `list_prs` in scripts/rebase.py)
- **Depends on**: ENG-284, ENG-320
- **On merge**: none
- **Source**: BACKLOG.md follow-up of ENG-284 (reports/ENG-284-implementer-5.md, reports/ENG-284-review-6.md)

## Context

When `gh pr list` exits non-zero, `rebase.py` builds the failure cause as `first_line(said + (prs or "exited non-zero"))`, where `said` is gh's trimmed stderr. With stderr set and no stdout the two strings are concatenated with no separator, so the owner sees `gh pr list: gh: auth requiredexited non-zero`. The line is kept from `rebase.sh` (`$(cat "$gh_err")${prs:-exited non-zero}`), so the port inherited the defect; the existing gh-failure cases (`gh_fails` in `tests/acceptance/test_rebase.py`, `STUB_GH_FAIL` in `test_rebase_model.py`) assert only the exit code and that the scratch is removed, never the cause text. The same concatenation happens when both stderr and stdout are non-empty (stderr's last line fused with stdout's first).

Cause: `scripts/rebase.py`, `Rebase.list_prs` (file exists only on branch `eng-284-port-rebase`, tip 6933ff67 at writing). Other fallbacks in the file (`git rebase: ` and `push.py` via `out or "..."`) substitute rather than concatenate, so they do not share the defect.

Docs: none, `Document how rebase.py reports a failed gh pr list`

## Scope

- In `Rebase.list_prs` (scripts/rebase.py), build the `gh pr list: ` cause from one source, never a concatenation: gh's stderr when non-empty, else gh's stdout when non-empty, else the `exited non-zero` fallback. The cause stays the first non-empty line, the action line and exit code stay as they are.
- Scan `scripts/rebase.py` for any other place that joins two output strings with `+` before `first_line`; none is expected at the base of this ticket.
- Docs and comments made untrue: a search of the docs, the agent, command, pipeline and reference prompts, and the header of `scripts/rebase.py` for `exited non-zero` and `gh pr list:` found no statement describing the glued form; the implementer repeats the search after ENG-284 integrates and fixes any that does.
- Tests: add the regression test to `tests/acceptance/test_rebase.py`. Existing tests that depend on the changed text: none found (the gh-failure cases assert only the exit code); tests of other behavior keep their assertions.

**Out of scope:** `rebase.sh` (removed by ENG-284); the `git rebase` and `push` cause lines; retrying a failed gh call.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With gh exiting non-zero, writing a message on stderr and nothing on stdout, the failure line's cause is that message's first line and does not contain the `exited non-zero` fallback; a test fails at the base, where the two are glued.
- [ ] With gh exiting non-zero and writing nothing on stderr or stdout, the cause is the `exited non-zero` fallback.
- [ ] With gh exiting non-zero, writing on both stderr and stdout, the cause is the stderr line only, with no stdout text glued to it.
- [ ] The exit code, the `failed` action line shape, and scratch removal for a gh failure are unchanged; the existing gh-failure tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Discarded - 2026-12-31

Obsolete: scripts/rebase.py no longer calls `gh pr list`; it reads PRs through scripts/ghapi.py (`Rebase.list_prs`). Owner approved discarding it.
