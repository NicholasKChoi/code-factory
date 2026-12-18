# ENG-242 review 4

- Branch eng-242-refresh-timeout-reread, tip 6fab637208eedf5e305320f8655fdf74347aa25b, base origin/main (merge base 1dbdacda77c6dcd1fe5ef1faf73a6d496900ed08). One commit.
- Diff: `commands/manage.md` Mode `run` step 0.5 refresh paragraph only (+5/-2).
- Full review (first review of this ticket; not delta mode). No UI in the diff, and `commands.preview` is empty, so no UI inspection.

## Blocking findings

None.

## Acceptance criteria

1. Timeout scenario: pass. manage.md:1262-1263 now says to run `merge.sh refresh` "in the foreground with a Bash tool timeout of 600000 ms" and gives the reason. This is the same form the Rebases section uses for `rebase.sh` (manage.md:1982-1983). The base prose at 1dbdacd has no timeout. The implementer report quotes the base prose with its file and base SHA, and quotes the changed prose. The quoted base prose gives no timeout, so it does not already give the right behavior. The reason matches the code: `scripts/refresh.py:149-156` `push` sleeps and reads the head up to 12 x 5 s after the `update-branch` PUT, and `write_head` runs only after that, at `refresh.py:183-185`.
2. Re-read scenario: pass. manage.md:1264-1266 says: "It rewrites `checkpoint.json` (`openPRs.<n>.headSha`) itself, so re-read the file after each call returns and before your next write to it, never writing a copy read before the call." In the scenario (PR 7 pushed, then a write for another PR), the manager re-reads before that write, so PR 7's `headSha` survives. The base never mentions a re-read. The claim matches the code: `write_head` (`refresh.py:79-92`) replaces checkpoint.json on both the `recorded` path (:175) and the `pushed` path (:185).
3. Load budget and allow coverage: pass. I ran both inside `commands.lint` in the review scratch (test_allow_coverage.py: 19 tests OK; test_load_budget.py: 4 tests OK).
4. No INVARIANTS.md regressions: pass (see below).

## Invariants touched

- Rules agree across agents: holds. The other statements about refresh and the head record agree. manage.md:1809 (Recorded PR head) says `merge.sh refresh` "writes it itself". manage.md:1340 and docs/guide.md:519 name the call without a timeout or re-read, so they stay true. Running the grep over agents/, commands/, pipelines/, and references/ found no contrary rule.
- Merging stays gated: holds. The diff adds no gh pr create, ready, or merge call.
- Plugin paths stay portable: holds. The diff adds no path, and the call still uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched. The diff changes no REPO.md field or state format, since checkpoint.json's format is unchanged.

## Contract and type checks

- Bug, prose-only: the record is present (scenario, base prose quoted with file and SHA, changed prose). The fix lands at the cause the Context names: the step 0.5 refresh paragraph.
- Pre-existing tests edited: none. The diff has no tests, and `mutation-items.sh check` over origin/main with implementer-3 exited 0 with no output.
- Scope: no change to refresh.py, merge.sh, other merge.sh timeouts, or MANAGE_LIMIT. No invented constant: 600000 ms is the value the ticket prescribes and the Rebases section already uses.
- Doc claims: both claims in the implementer's list are true against `scripts/refresh.py` at the tip (checked above), even though the implementer did not re-read that file.

## Linter

`commands.lint` ran in full in the review scratch (bash -n, py_compile, shellcheck at /usr/bin/shellcheck, allow coverage, load budget, migration-check). It passed with no issues.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Conventions

The timeout sentence matches the Rebases sibling (manage.md:1982-1983). The edited line manage.md:1266 runs past the paragraph's wrap width, but manage.md already has many long lines (for example :2, :170, :1981), so this is not a finding.

## Non-blocking notes

- Worst case, refresh.py can run past 600 s: two gh calls before the push, the PUT, and 12 x (5 s + up to 120 s `GH_TIMEOUT`). 600000 ms is the Bash tool's maximum, and the ticket rules out changing refresh.py, so the residual risk stays. A future ticket could bound refresh.py's total wait below 600 s.

## Coverage

- Reviewed: `commands/manage.md` diff and the surrounding step 0.5, Rebases, and Recorded PR head sections; `scripts/refresh.py` `push`, `refresh`, and `write_head`; `docs/guide.md:519`; INVARIANTS.md, spec-checklist.md, LESSONS.md, and REPO.md Review checklist (Every diff and Engine prompts).
- Engine prompts checklist: the step is run by the manager, which reads and writes checkpoint.json in `$PROJECT_DIR`, which it already has. It needs no question dialog and writes nothing outside the state dir.
- Not reviewed: nothing.

## Verdict

verdict: APPROVE
tip: 6fab637208eedf5e305320f8655fdf74347aa25b
