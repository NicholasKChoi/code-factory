# ENG-199 implementer report 7 (rework 1)

Ticket ENG-199, branch `eng-199-ticket-stage-file-overlap-depends-on`, tip `c07131d555ee0210af18ffdc51379c86b226b63f` (one new commit over `0355f78e`), checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-199-ticket-stage-file-overlap-depends-on`. The checkout had no `origin/<branch>` ref, so no own-commit check applied.

## Files touched
- `docs/guide.md`: `SA` row middle cell now says "every row not `integrated`, `superseded`, or `discarded`", matching review's replacement text. Tools column unchanged.
- `tickets/ENG-199-...md`: Rework 1 Required fixes boxes ticked.

No test or production file changed. Test files are identical, so the `mutation-items.sh` hash is unchanged.

## Doc claims
- `docs/guide.md:146`: "adds to its `Depends on` every row not `integrated`, `superseded`, or `discarded` (ticket Scope, or the open PR's files) that shares a file with it, except `REPO.md` `hubFiles`". True by `scripts/ticket-deps.py` main: it skips every status in `lint.DONE`, and hubs are subtracted from both sides.

## Tests
Not rerun in full: only guide prose changed. The mutation runs below used the full files `test_hub_files_migration.py` and `test_ticket_deps.py`; each ran with a break and failed as listed. Lint (`bash -n` on scripts and migrations, `py_compile`) passes.

## Bug regression at base
Base `bb628173` (`origin/main`), scratch `regress-ENG-199` with the branch's `test_ticket_deps.py` copied in. Command: `python3 -m unittest discover -s tests/acceptance -p test_ticket_deps.py -k test_a_row_whose_ticket_scope_shares_a_file_is_added`. Result: FAIL at td:69, called from td:77 (`2 != 0`: `scripts/ticket-deps.py` does not exist at base, so python cannot open it). The base has no script at all, so this is the only failure the base can give. The assertion that names the bug (no dependency set) is covered by the base-behavior mutation below: `main` returns 0 at once, the script exits 0 and leaves the ticket alone, and td:78 fails (`none` != `ENG-1`). Scratch removed.

## Mutation checks
`mutation-items.sh` line: `at c07131d555ee0210af18ffdc51379c86b226b63f 90a39e02d0bee123` (the same hash as review's `0355f78e` run, since no test file changed; the tip differs only by the guide commit). Breaks ran in scratch `mutate-ENG-199` (stdlib only, no dependency install, codegen empty), with each file reset by `git checkout --` and `git diff --exit-code` clean after the run. `tree-record.sh` of the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status listing both times, identical. Scratch runner: `/tmp/implementer-ENG-199/run_breaks.py`.

`hub` = `tests/acceptance/test_hub_files_migration.py`, `td` = `test_ticket_deps.py`; all breaks in `migrations/013-hub-files.sh` unless noted.

| Item | Break | Failed at |
|------|-------|-----------|
| hub:44 | `print("added ...")` followed by `sys.exit(1)` (nonzero exit) | hub:44 (also the other migrate callers at 49, 54, 61) |
| hub:49 | `where = "after criticalPaths"` -> `"after crit"` | hub:49 |
| hub:50 | `lines[at:at] = ["\n"] + FIELD` -> `FIELD` (blank separator dropped) | hub:50 |
| hub:54 | `where = "at the end of the front matter"` -> `"at end"` | hub:54 |
| hub:55 | `lines[end:end] = FIELD` -> `lines[1:1] = FIELD` | hub:55 |
| hub:56 | line 53 `lines[end:end] = FIELD` -> `lines[end:end] = ["hubFiles: none\n"] + FIELD[1:]` (line 2 `hubFiles: []` becomes `hubFiles: none`) | hub:56 |
| hub:57 | `lines[end:end] = FIELD` followed by `lines.append("extra\n")` | hub:57 |
| hub:63 | `["\n"] + FIELD` -> `["\n"] + FIELD + FIELD` (doubled field) | hub:63 (the template-shape test also fails at hub:50) |
| hub:65 | existing-field guard `if "hubFiles" in keys:` -> `if False:` | hub:65 |
| hub:70 | guard only recognises a literal `hubFiles: []` line (block-list value not recognised) | hub:70 |
| hub:74 | missing REPO.md: file created before the message | hub:74 |
| hub:78 | no front matter: `hubFiles: []` appended | hub:78 |
| hub:85 | usage `exit 2` -> `exit 1` | hub:85 |
| hub:86 | usage text `013-hub-files.sh` -> `013` | hub:86 |
| hub:91 | `# required: no` -> `# required: yes` | hub:91 |
| hub:92 | `# unattended: yes` -> `# unattended: no` | hub:92 |
| td:78 | `scripts/ticket-deps.py` `main` returns 0 at once (base behavior: ticket untouched; field `ENG-1` before, `none` after) | td:78 |

The test-level items (hub:47, 52, 59, 72, 80, 88) are covered through their assertions' rows above. The remaining td and pd rows are unchanged from implementer-5's table (same test files, same hash) and were not rerun; the review accepted them.

## Codegen, build, lint
codegen and build unset. `bash -n` over scripts and migrations and `py_compile` over scripts and tests pass (shellcheck step not rerun: no shell file changed).

## Invariant check
Rules agree across agents: the guide's status wording now matches the script and the pipelines. No other invariant touched.

## Unverified assumptions
None added.

## Out-of-scope findings
None new (review's non-blocking notes stand).

## Verdict
verdict: needs_review
tip: c07131d555ee0210af18ffdc51379c86b226b63f
