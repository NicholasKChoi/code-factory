# Suite report: batch ENG-237-ENG-237

Task ENG-237 (branch `eng-237-rebase-conflicting-milestone-prs`), standalone, base `main`.
Scratch checkout at `9dc08d92c0227cab6e6a1126ac442f5b2fd1409b`, created with
`checkout.sh scratch` (top branch listed so the SHA resolves).

## Run

- Command: `python3 -m unittest discover -s bot/tests` (`commands.unit`, run verbatim through `run.sh`).
- Log: `/tmp/suite-ENG-237-ENG-237/unit.log`. Not written under `worktreeRoot` or the scratch.
- Summary line: `Ran 158 tests in 7.007s` / `OK (skipped=61)`, exit 0.
- `commands.codegen` is empty; no codegen step ran. `commands.acceptanceSetup` is empty; no setup step ran.
- `commands.acceptance` was not part of this suite's command list and was not run.
- `git status --porcelain` after the run: empty (clean tree).

## Skipped tests

All 61 skips have the same stated cause: `discord.py not installed`. `REPO.md` `## Tooling gaps`
names `discord.py` (bot/requirements.txt) as unavailable in a fresh sandbox and says the discord bot
tests skip without it locally (CI installs it). The skip is therefore a permitted, stated skip, and
the verdict stays PASS.

- `test_discord.BootDriveTest`: 4 tests (`test_a_failing_project_does_not_stop_the_next`,
  `test_each_opted_in_project_starts_once_and_opted_out_never`, `test_returns_the_dirs_it_started`,
  `test_the_reason_logged_says_boot`).
- `test_discord.DiscordTest`: 11 tests (attachment-only reply, button press recording, button without
  a question id, delete tolerance, archived-thread archiving, expired button press, followed-items
  button, vanished-thread followup, archived-thread reopen, missed owner messages, other people and
  channels ignored, oversize attachment, owner reply in thread, post with per-option buttons).
- `test_discord.DriveHookTest`: 2 tests (answer with and without opt-in).
- `test_discord.ProxyTest`: 4 tests (client proxy, delete delay from environment, no proxy, proxy from
  environment).
- `test_discord.RequestLoopTest`: 24 tests (recovery of leftovers, lock-read failures, lean and full
  requests, unreadable and malformed leftovers, duplicate boards, and related cases).
- `test_discord.SlashTest`: 5 tests (filing, defer and follow-up, refusals, reply truncation, the six
  commands).
- `test_discord.StartupTest`: 1 test (`test_heartbeat_first_boot_drives_before_the_request_loop`).
- The deferred drive test (`DeferredDriveTest`, bot-to-loop chain) skipped with the same cause.

Total: 61 skipped, all `discord.py not installed`. No skip has an unknown or setup-related cause.

## Environment

- Declared runtime: the repo declares no runtime version (no `package.json`, `.nvmrc`, `.node-version`,
  `.python-version`, `.tool-versions`, or `go.mod`). CI pins Python `3.12` (`.github/workflows/ci.yml`,
  `actions/setup-python`).
- Installed (via `run.sh`, `commands.shellSetup` empty): Python 3.12.3.
- Match with CI's pin. Environment: ok.

## Failures

None. Unit command passed with 158 tests, 97 run and passing, 61 skipped for the stated cause above.

## Verdict notes

- Verdict: PASS. Command ran at the tip SHA below. Skips are listed with their permitted stated cause.
- Tip SHA run: `9dc08d92c0227cab6e6a1126ac442f5b2fd1409b`.
- Scratch `suite-ENG-237-ENG-237` to be removed after this report is written.

## Verdict

verdict: PASS
sha: 9dc08d92c0227cab6e6a1126ac442f5b2fd1409b
environment: ok
