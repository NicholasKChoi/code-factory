# ENG-266 review (report 12)

- Ticket: ENG-266 (Feature, risk high), after Rework 1. Branch `eng-266-drive-loop-plugin-updated`,
  tip `4b44447f9f98656976c180d20a32102bb7d8b110`, base `origin/main` (`fc5887b`).
- I bounced the previous tip (`8786ffd`, report 10). That rework was not text-only. Report 10 reviewed
  `origin/main...8786ffd` in full. So this review reads the one new commit (`8786ffd..4b44447`) line by
  line, re-checks the function and callers it touches, and re-runs the mutation-items check and the
  lint over the whole range.
- Scratch: `worktrees/review-eng-266-drive-loop-plugin-updated` (removed after this report).

## Blocking findings

None.

## Rework 1 Required fix

- Done. `scripts/drive-loop.sh:163-183` `plugin_missing`:
  - The heredoc now prints a missing name and `break`s. When every name resolves it exits 0 with no
    output.
  - `(( rc == 0 )) || { echo plugin.py; return 0; }` covers every non-zero rc, so an uncaught exception
    on import or inside `script_cmd` reads as missing.
  - It returns 1 ("none missing") only on rc 0 with empty output.
- Both callers keep their shape: the preflight `if missing=$(plugin_missing)` (:204) and
  `plugin_updated`'s `missing=$(plugin_missing) || return 1` (:707). Neither is exposed to `set -e`,
  since both run in a condition or `||` context.
- The comment at :160-162 ("a resolver that fails for another reason prints plugin.py") is now true.
- My probe ran the tip's `drive-loop.sh` from a copied plugin root against a bare project dir. It tried
  two broken `plugin.py` files: one with `def script_cmd(:`, and one that imports but raises
  `PermissionError` from `script_cmd`. Each exited 1 and printed the install-incomplete stderr line
  naming `plugin.py`. Each wrote a `stopped:` / `total cost: 0` / `ended` log. Neither reached
  `code-repo.sh` or any lock.
- Mid-run, the same function feeds `plugin_updated`, so a broken `plugin.py` ends the loop with
  `plugin-updated`. `lock_cmd release` then fails, because it goes through the broken `plugin.py exec`.
  The end path then takes the lease wait, which is keyed on `release_rc != 0` (:887-900), and writes
  the request.

## Acceptance criteria

1. pass - unchanged since report 10. The 10 non-broken rows of
   `test_a_script_missing_at_start_stops_the_loop_loudly` (`test_drive_loop.py:2087`) are still
   generated and checked the same way.
2. pass - unchanged since report 10 (`:2104`, `:2122`).
3. pass - unchanged since report 10 (`:2136`).
4. pass, partly by reading - unchanged since report 10 (see note 1).
5. pass - unchanged since report 10 (`:2158`, `:2181`). The failed-release wait is still keyed on
   `release_rc`, so a broken `plugin.py` mid-run also waits.
6. pass - unchanged since report 10.
7. pass - unchanged since report 10 (`:2200`).
8. pass - unchanged since report 10 (`:2219`, `:2247`).
9. pass - unchanged since report 10 (`:2219`).
10. pass - unchanged since report 10 (`:2247`).
11. pass - unchanged since report 10 (`:2263`).
12. pass - no pre-existing test changed in the delta. The edited test was added on this branch, and
    its new row is the one Rework 1 dictated.
13. pass - the delta adds or edits no doc or comment sentence. The existing comment at :160-162 now
    matches the code. The new helper docstring (`:2286`), "Removes a script from the copy, or keeps it
    (broken) and makes it fail to import.", is true of `make_missing`.
14. pass for lint - `commands.lint` passes in full at the tip: bash -n, py_compile, shellcheck
    -S warning (`/usr/bin/shellcheck`), allow coverage (19 OK), load budget (8 OK), and
    migration-check. I did not run the full suite, since review runs no acceptance tests.
    - The implementer records 97/97 modules passing at `bc2c38e`, whose `drive-loop.sh` is the same
      as the tip's.
    - The implementer also records `test_drive_loop.py` passing in full (79 tests) at `4b44447`.
15. (rework 1) pass - the `("plugin.py", True)` row of `:2087`:
    - `make_missing` (`:2285-2292`) asserts the file exists, then overwrites it with a syntax error.
      `plugin_copy` gives each row a fresh root, so no row is affected by an earlier one.
    - The row asserts exit 1, a stderr of exactly the install-incomplete line naming `plugin.py`, no
      claude call, no lock file, no request, and a classify of `stop`/`yes` with `plugin.py` in
      `reason`.
    - The implementer's B1 break (the base's rc-1 mapping restored) fails it at `:2094`, with the
      traceback plus the "a manager is already running" line on stderr. This is the defect from
      report 10.
16. pass - see Invariants.

Mutation record: I ran `mutation-items.sh check` over `origin/main` with `ENG-266-implementer-5.md`,
`-9.md`, and `-11.md`, and no `--skip-hash`, since no acceptance-test report exists. It printed nothing
(exit 0), and the hash is current.

I read the claim rows by hand:
- In report 11, the rows for "a script missing at start stops the loop" and "loudly" cite `:2093` and
  `:2094`, which check the exit code and the stderr line.
- The `:2089` row's B1 alternative is a working implementation of the rejected mapping.
- The `:2290` row breaks `plugin_copy`, and the failure lands on `make_missing`'s own precondition
  assertion.

## Invariants touched

- Merging stays gated (scripts/**): holds. The delta adds no gh call.
- No owner answer is lost: holds.
  - Report 10 found one path that dropped a request silently: a broken `plugin.py` reaching the
    `--from-answer` "already running" exit 0. That path is closed. The preflight now stops loudly with
    a notifying `stop` log.
  - Mid-run, the `plugin-updated` end waits out the lease before it writes the request.

## Bot reconciliation

REPO.md has no `reviewBot` block, so no bot ran.

## Non-blocking notes

1. Carried from report 10: criterion 4's `--lean`, no-downgrade, and failed-write clauses on this end
   are covered by reading, through the shared `leave_request`. No test runs them on this end.
2. When `plugin.py` is present but broken, the stop message says "plugin.py is missing from
   <root>/scripts". The criterion only requires a line naming `plugin.py`, but an owner looking at
   that file will see it is there. Wording like "is missing or broken" would be clearer. This is a
   follow-up, not a defect against the spec.
3. `make_missing` sits at the end of `PluginUpdateTest`, after the tests. The class's other helpers
   (`script`, `py_form`, `assert_updated_end`, `lock_calls`; `:2056-2083`) sit before the tests. The
   implementer chose this to keep the earlier items' line numbers stable for the mutation record.
4. Carried from report 10 (notes 2-8): the flock is held during the failed-release wait, the lease
   value is the loop's own, narrow windows between the check and use, loose wording at
   `docs/guide.md:348`, uneven wrapping, and `kill_loops` does not assert the processes are gone.

## Coverage

- Files reviewed:
  - The full delta `8786ffd..4b44447` (`scripts/drive-loop.sh`, `tests/acceptance/test_drive_loop.py`).
  - `plugin_missing` and its two callers.
  - The end path's release and lease wait (`drive-loop.sh:880-915`).
  - `lock_cmd` (:286).
  - `PluginUpdateTest.scratch` and `plugin_copy`.
- The rest of the branch was reviewed in full in report 10 and has not changed since.
- UI inspection: not applicable (`commands.preview` is empty and there is no browser UI).
- REPO.md Review checklist:
  - Every diff: no REPO.md field or state format change, and no prompt file touched.
  - Scripts: the delta changes no usage header or exit code that callers branch on, and adds no
    destructive step.
  - Bot, Hook, and Engine prompts: not touched by the delta.
- No LSP tool was available. I found the callers of `plugin_missing` by grep.

## Verdict
verdict: APPROVE
tip: 4b44447f9f98656976c180d20a32102bb7d8b110
