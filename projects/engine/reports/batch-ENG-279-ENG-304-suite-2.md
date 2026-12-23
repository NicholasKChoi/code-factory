# Batch gate suite: ENG-279..ENG-304

Top-of-stack SHA: 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f (ENG-304, branch eng-304-port-pull-main).
Scratch checkout: suite-ENG-279-ENG-304, created by checkout.sh with the top branch listed so the SHA resolved.
Command run: `commands.unit` = `python3 -m unittest discover -s bot/tests`, run through run.sh in the scratch.
`commands.codegen` and `commands.acceptanceSetup` are empty, so no setup or codegen step ran.
Log: /tmp/suite-ENG-279-ENG-304/unit.log (verbose rerun for skip causes: /tmp/suite-ENG-279-ENG-304/unit-verbose.log).

## Result

Summary line: `Ran 163 tests in 7.107s` / `OK (skipped=66)`. Exit status 0.

Tree check after the run: `git status --porcelain` printed nothing (clean).

## Skipped tests

66 skipped, all in `test_discord` (bot/tests), all with the cause `discord.py not installed`. This cause is
named in REPO.md `## Tooling gaps` as unavailable in the factory environment (CI installs discord.py, so CI
runs them). Permitted skip, so the verdict stays PASS. The skipped tests, by class:

- BootDriveTest: 4 (test_a_failing_project_does_not_stop_the_next, test_each_opted_in_project_starts_once_and_opted_out_never, test_returns_the_dirs_it_started, test_the_reason_logged_says_boot)
- DiscordTest: 17 (attachment, button, delete, archive, expired button, followed-items, followup, missed messages, other people/channels, oversize attachment, owner reply in thread, post message, post names thread)
- DriveHookTest: 2 (answer does nothing when not opted in; answer starts the loop when opted in)
- PluginCmdTest: 3 (launch with a directory, lock.sh then lock.py ordering, start_drive sh then py)
- ProxyTest: 4 (client through proxy, delete delay from env, no proxy without one set, proxy from env)
- RequestLoopTest: 35 (lean/full drive requests, leftovers, pid reuse, lock holds, boot coverage, duplicate boards, failing projects, unparseable content, write_alive, and related)
- SlashTest: 6 (filing starts no drive, defer and control follow-up, real control files, refusals, reply truncation, the six commands)
- StartupTest: 2 (shared project dir transport, heartbeat first boot ordering)

The full list is in the verbose log. Not run locally, so they are unverified here; CI is the check for them.

## Failures

None.

## Environment

Declared runtime: none. No `engines`, `.nvmrc`, `.node-version`, `.python-version`, `.tool-versions`, or `go.mod` in the repo. Installed through run.sh: Python 3.12.3. No mismatch.

## Verdict

verdict: PASS
sha: 2ce4ad22e417e9c12621a3236bc7a53f9ca23e4f
environment: ok
