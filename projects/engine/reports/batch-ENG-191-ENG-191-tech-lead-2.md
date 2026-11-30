# Tech-lead gate: batch ENG-191-ENG-191

## Decision

No blockers, no untested hotspots. Pushed the branch and opened a draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/277 - base `main` - new - head e7dd5592966d3c19eec44f433742cc17db898876

### Merge risk (verbatim)

**high** - new concurrency: a cross-process claim of a dead bot's leftover request, where a wrong liveness or claim decision starts two drives or loses the owner's request.

### Review focus (verbatim)

- [`bot/run.py:238-256`](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR238-R256) - a request at the path that cannot be read must go back to the path with `os.link`, never `os.rename`. Otherwise it replaces a request that landed meanwhile, or stays at the bot's own taken name, where the leftover recovered next is renamed over it and the request is lost - check the put-back fails safe when a file is already at the path - pinned by [`bot/tests/test_discord.py`: test_a_request_that_cannot_be_read_stays_at_its_path_and_the_leftovers_are_still_taken](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR1090-R1099)
- [`bot/run.py:209-235`](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR209-R235) - if a live take counts as dead (a running pid, or one the bot cannot signal), a second sweep claims the file mid-read and the request starts twice - check `PermissionError` counts as running and only `ProcessLookupError` counts as dead - pinned by [`bot/tests/test_discord.py`: test_a_leftover_of_a_running_process_is_left_alone](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR1004-R1021)
- [`bot/run.py:288-307`](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR288-R307) - the full-over-lean choice across the path request and the leftovers: a wrong pick downgrades a full drive to lean, or a second sweep starts the losing request again - check every text is consumed before one drive starts - pinned by [`bot/tests/test_discord.py`: test_a_leftover_and_a_newer_request_start_one_full_drive](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR1023-R1033) and [`test_concurrent_recoveries_of_one_leftover_start_one_drive`](https://github.com/NicholasKChoi/code-factory/pull/277/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR1101-R1117)

## Reviewed

- Range: 77971430499da012012ac60a370c769bdc17d584...e7dd5592966d3c19eec44f433742cc17db898876 (4 commits, all ENG-191).
- Files: bot/run.py (+89/-11), docs/guide.md (+2/-1), bot/tests/test_discord.py (+209/-2), tests/acceptance/test_take_request.py (+281). Reviewable: +91/-12.
- Invariants checked: No owner answer is lost (the change closes a loss window and keeps the rename-before-read order), Merging stays gated (no PR step added), Rules agree across agents and Plugin paths stay portable (no prompt touched). No state format or REPO.md field changed (the `.taken` name already existed). Open questions: none in the project or ticket.
- Stack check: one member, base `origin/main` is an ancestor, and the diff holds only this task. No existing PR on the branch. ENG-178, the dependency, is integrated, so the stack footer lists #277 alone. No ticket Source names a GitHub issue, so the body has no Fixes/Refs line. The ticket's unverified assumption (EPERM from `os.kill`) is a kernel behavior with no preview deploy to check, so the body has no Preview checks section.

## Non-blocking notes

- bot/run.py:247-255 with :297: if the put-back `os.link(taken, path)` fails because a new request landed at the path during that read, the unreadable request stays at this bot's own taken name. The `recover` call in the same sweep then renames a leftover onto that name and replaces it. This needs an unreadable request (no production writer makes one: control.py and drive-loop.sh write through mkstemp plus rename) and a second request landing in the same microsecond window. No producer is cited, so this is a note only.
- A leftover whose pid an unrelated live process has taken is treated as a take in progress and is never recovered (the ticket marks it out of scope; ENG-207 is drafted for it).
- Suite: the bot tests ran with discord.py in a scratch venv (suite report), so the RequestLoopTest cases that pin the focus entries ran and passed.
- The PR attribution line sits above the `cf-stack` marker, so a footer regeneration does not drop it.

## Verdict
verdict: OPENED
pr: ENG-191 277 e7dd5592966d3c19eec44f433742cc17db898876 new
