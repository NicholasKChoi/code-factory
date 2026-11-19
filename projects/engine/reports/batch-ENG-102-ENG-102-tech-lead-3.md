# Tech-lead: batch ENG-102

## Decision

APPROVED - draft PR opened. No blockers, no untested hotspots.

## PRs (bottom to top)

- https://github.com/NicholasKChoi/code-factory/pull/159 - base `main` - **new** - head `268bc7f913aae5cbe41a68a4db5c77bd04ee0cfe` (pushed; draft; title set by pr.sh: "feat: Question bot /drive and /status; slash commands run control.py; request consumer and heartbeat")

### Merge risk
**high** - new concurrency: the bot now runs a background loop that consumes drive-request files written by separate `control.py` processes and starts detached drive loops from them.

### Review focus
- [`bot/run.py:179-214`](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR179-R214) - if the remove moves after the start, or the boot-drive cover applies past the first sweep, one request starts two drive loops or a later `/drive` is silently swallowed - check read, remove, start order and that `first` clears after one sweep - pinned by [`bot/tests/test_discord.py`: test_a_request_is_removed_then_started_once and test_booted_covers_a_request_on_the_first_sweep_only](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR644-R663)
- [`bot/run.py:217-234`](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-e116a9529b3c2ba96294bdd8198e505ef23fbe6e156a2f595429e685366b727cR217-R234) - if the request loop starts before the boot drives return, a request left across a restart starts a second drive beside the boot drive; if a slash sync failure aborts startup, no board syncs and owner answers stop flowing - check the order and the try around each step - pinned by [`bot/tests/test_discord.py`: test_heartbeat_first_boot_drives_before_the_request_loop](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR522-R565)
- [`bot/slash.py:48-63`](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-8ae9abb7b2dc8c0413fc25221eb5ccd894bd42a1a175a0b5920050f4e83b6ed5R48-R63) - if the defer moves before the owner check, a non-owner's refusal posts publicly; if any slow step precedes the defer, Discord's 3-second window lapses and the command fails - check that only the owner check and the picker lookup run before `defer` - pinned by [`bot/tests/test_discord.py`: test_refusals_are_ephemeral_before_any_defer_and_run_nothing](https://github.com/NicholasKChoi/code-factory/pull/159/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR451-R465)

## What I reviewed

- Range `30c6cce..268bc7f` (merge-base with origin/main `30c6cce`; 2 commits: cfed948 feature, 268bc7f simplify). origin/main has since moved to `bc9fdfa` (docs-only); `git merge-tree` against it is clean.
- Files: bot/run.py, bot/slash.py, bot/intake.py (docstring), scripts/control.py (Counter refactor), bot/tests/test_discord.py, docs/guide.md, README.md, CHANGELOG.md.
- LoC: +638/-112 total; reviewable +175/-65 (excluding tests +434/-33 and docs +29/-14).
- Checked against INVARIANTS.md: "No owner answer is lost" (bot/**) holds - `answered_in`, board sync start, and the reconnect guard are unchanged except `intake.drive_on_answer`, which is byte-identical to the deleted `run.drive_on_answer`; slash handlers defer after only the owner check and `intake.resolve` (pure lookups). "Merging stays gated" not touched. No open questions in PROJECT.md; the ticket's design questions 6 and 7 were adopted by the plan, not answered here.
- Irreversibility: none (no schema, migration, or state-format change; request and alive file formats came from ENG-100). Security: subprocess exec with argv list, no shell; owner-only; no secrets or PII logged.
- Stack check: single member on `main`; no existing PR; push was a new branch (no rejection).
- Every Review focus entry has a test whose assertions fail on the named break (read the assertions: start order via `still_there`, exact call-order list, ephemeral-only events with no stub run).

## Non-blocking notes

- `bot/slash.py:70` (filing) passes the summary as a positional to `control.py`'s argparse (`scripts/control.py:287`, `summary nargs="*"`) without a `--` separator. A Discord summary that starts with `-` (e.g. `-5% off totals`, `-h`) is parsed as an option: the owner gets a public argparse usage error (or the help text) and nothing is filed. Producer: owner input via the `/bug`/`/chore`/`/docs` callback -> `answer` -> `run_control`. Owner-only and visible, so not merge-stopping; fix by inserting `"--"` before the summary in the filing args (and in `control.py` callers generally). Before this change `intake.add` took any summary.
- `bot/run.py:186-189`: a request rewritten by `control.py` between the bot's read and its remove is removed with the old one; outside the first sweep a drive still starts, so nothing is lost. On the first sweep for a booted project, it is dropped as covered by a boot drive that started moments before. Microsecond window, accepted.
- Preview checks in the PR body list each ticket Unverified assumption (discord.py defer/followup, optional `project` default, kill on timeout, real control.py exit codes, shared state dir between bot and session); discord.py tests skip locally and run only in CI.
- PR body scratch file was `.pr-body-159.md` in the scratch checkout (removed with it).
