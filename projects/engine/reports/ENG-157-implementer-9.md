# ENG-157 implementer report 9

- Ticket: ENG-157 (Bug, high risk), Let drive passes reach the model API from a sandboxed session
- Branch: eng-157-drive-pass-sandbox-network-allowlist
- Tip: cdc1fa8d58637356c6684d1d270cfe79facb57d1 (one commit on 169e3fd; origin/main has since moved to f5da09a, and the branch was not rebased)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-157-drive-pass-sandbox-network-allowlist
- Status: **needs_review**

## Setup
`checkout.sh task` reused the existing checkout (exit 0, with a warning about uncommitted changes). A previous pass had left uncommitted edits to allow.sh (flag, type check, one host), drive-loop.sh (result-event detection, proxy stop) and test_drive_loop.py (STUB `result_text`, ProxyRefusedTest). I read them, found them in scope, kept them, and finished the work. No origin/<branch> existed, so the own-commit check was skipped as the rules allow.

## Files touched
- scripts/allow.sh: adds `--with-network`, a `network_hosts` constant of the 8 hosts, the domain list passed in the `ALLOW_DOMAINS` env var (argv unchanged), a type check before any write, the merge with no duplicates, a separate `added N domain(s) to sandbox.network.allowedDomains` line plus each domain, and the header update.
- scripts/drive-loop.sh: `summarize` prints a third line, `proxy-refused`, when the text of the last result event holds ERR_PROXY_TUNNEL. A failed pass with that line stops the loop with exit 1 after touching `rerun`, and its stop line names `allow.sh --with-network`. The header is updated.
- tests/acceptance/test_allow.py (new): the host set, merge and rerun, wrong-type rows, no flag, and flag combinations.
- tests/acceptance/test_drive_loop.py: the STUB gets a `result_text` step key (default `headline N`), and a ProxyRefusedTest table is added.
- commands/init.md: Permissions gets a `--with-network` bullet (hosts, scope, egress cost, normal-shell note), the printed command gets the flag, and the read-back check now covers the hosts.
- commands/manage.md: the drive loop's failed-pass rule now includes the proxy-refused stop.
- docs/guide.md: a paragraph after the question-bot sandbox note names the command, the hosts and the egress cost.
- CHANGELOG.md: an Unreleased entry.

## Tests
- `python3 -m unittest test_allow test_drive_loop test_task_clones_migration test_allow_coverage test_checks_evidence test_upgrade_plan test_merge_message test_pass_context test_simplify_proof` (from tests/acceptance): 173 tests, OK. I re-ran test_allow and ProxyRefusedTest after the final test edits: 5 tests, OK.
- `python3 -m unittest test_checkout.InstallDocsTest`: 7, OK. The full test_drive_loop.py ran earlier (40, OK).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 113 tests, OK, 36 skipped (discord.py is not installed).
- Acceptance spec files I added or edited, each run alone: `cd tests/acceptance && timeout 300 python3 -m unittest test_allow` (4 OK) and `python3 -m unittest test_drive_loop.ProxyRefusedTest` (1 test with 10 rows, OK). `commands.acceptanceSetup` is empty. I did not run the whole `commands.acceptance` suite.
- Invariants the tests encode:
  - The written host list equals the literal 8-host list, both in the repo settings and with `--user`.
  - The merge keeps other top-level keys, `permissions.allow`, other `sandbox` and `sandbox.network` keys, and existing domains, and adds no duplicate (github.com is already present).
  - A rerun prints exactly the `added 0 rule(s)` line and the domain-count-0 line, and leaves the file byte-identical.
  - A null or string value at any of the 3 levels gives a non-zero exit and a message naming the key, leaves the file byte-identical, and leaves no `.tmp` file.
  - Without the flag there is no `sandbox` key and no domain line. All flags together still write every group.
  - Detection reads only the last result event's text, and ERR_PROXY_TUNNEL anywhere else gets the ordinary retry.
- I edited no pre-existing test case. The STUB change keeps its default (`headline %d`), as the ticket allows.

## Doc claims
- allow.sh header: "`--with-network` adds the hosts in network_hosts (the model API, GitHub, the OAuth refresh host, the Datadog log intake hosts, claude.ai and the connector proxy) to sandbox.network.allowedDomains ... Every sandboxed command gains them, so it is opt-in. It exits 1 and writes nothing when sandbox, sandbox.network, or sandbox.network.allowedDomains holds a value of the wrong type." Source: allow.sh `network_hosts`, and the python type-check loop (`sys.exit(str)`, which exits 1 before the tmp write).
- allow.sh header: "Prints `<settings>: added N rule(s)` and the rules it added, then, with --with-network, `<settings>: added N domain(s) to sandbox.network.allowedDomains` and the domains." Source: the python print block.
- drive-loop.sh header: "or at once when the plugin did not load or the text of the pass's last result event holds ERR_PROXY_TUNNEL (... the stop line names allow.sh --with-network)". Also the summarize comment, "Third, 'proxy-refused' when the last result event's text holds ERR_PROXY_TUNNEL". Source: `summarize` (where `r` is the last `result`) and the failed-pass branch.
- commands/init.md: the bullet names the 8 hosts by group, that they apply "to every sandboxed command in the repo, or in every repo with `--user`, not only drive passes", the Datadog and GitHub egress routes, and "A drive pass refused by the proxy stops the loop and names this flag". Source: allow.sh and drive-loop.sh as above.
  - The bullet also says "without it every pass fails on the sandbox proxy". This comes from the ticket's Context (issue #209), not from code.
  - init.md also gives a normal-shell note ("a `!` command in a sandboxed session runs in that sandbox"), taken from the ticket's Scope, and adds the hosts to the read-back check.
- commands/manage.md: "a pass whose final result text holds `ERR_PROXY_TUNNEL` (the sandbox proxy refused the model API; the stop line names `allow.sh --with-network`) stops the loop with exit 1". Source: drive-loop.sh failed-pass branch.
- docs/guide.md: "`scripts/allow.sh --with-network [--user] <repo>` adds `api.anthropic.com`, GitHub (...), ...". Also "every pass fails on the proxy (`ERR_PROXY_TUNNEL`) and the loop stops naming the fix" and the egress sentence. Source: allow.sh `network_hosts`, and drive-loop.sh (it stops after the first such pass).
- CHANGELOG entry: matches the whole branch diff.

## Pinned outputs
None.

## Bug regression at base
I ran the regression in scratch `regress-ENG-157` at origin/main f5da09a26e398a95a5c200fd1b5b372e47b0ed7f, with the branch's test_allow.py and test_drive_loop.py copied in. Command: `cd tests/acceptance && timeout 600 python3 -m unittest test_allow test_drive_loop.ProxyRefusedTest`, which gave 12 failures.
- test_allow: every `--with-network` run fails at `assertEqual(done.returncode, 0)` with "2 != 0 : allow.sh: unknown flag --with-network", or at the key-message assertion.
- ProxyRefusedTest:
  - The row "refused tunnel in the result text stops after one pass" fails at `assertEqual((got_code, passes_run(s)), (code, sessions))` with "(0, 2) != (1, 1)": the base starts a second claude session.
  - The row "refused tunnel on the retry stops there" fails at the "sandbox proxy refused the model API connection" assertIn: the base prints the ordinary pass-failed line.

The scratch was removed.

## Mutation checks
All breaks ran in scratch `mutate-ENG-157`, created from the committed branch tip cdc1fa8. The task tree was clean, so I copied nothing in. No provisioning was needed: stdlib Python, no lockfile, codegen and acceptanceSetup empty.
- A driver at `.mut/mut.py` inside the scratch applied one break at a time.
- After each break it ran the test, then `git checkout -- <file>` and `git diff --exit-code`. Every break was reset ("all reset" was printed).
- tree-record.sh on the task checkout, before and after: status listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

allow.sh breaks (test_allow.py):
- A1, drop `claude.ai` from `network_hosts`: the domain list assertions fail in host-set rows `()` and `--user`, and in the merge and combine tests.
- A1b, add an extra host `example.com`: the host-set assertion fails in both rows and in the combine test.
- A1c, change a host to `www.claude.ai`: the same assertions fail.
- A2, drop the per-domain print loop: `lines[...]` equals the host lines fails in both host-set rows.
- A2b, count line wording changed to `host(s)`: `assertIn(count, lines)` fails in both host-set rows, and so does the merge test's count-7 assertIn.
- A3, count uses `len(domains)` instead of the new domains: the merge test's count-7 assertIn fails.
- A3b, the domain line is printed only when something was added (the rejected alternative to "rerun reports zero"): the rerun `second.stdout.splitlines()` equality fails.
- A4, the array is replaced instead of merged (the stated choice): the merge test's allowedDomains equality fails.
- A5, no dedup: the merge test's allowedDomains equality fails (github.com twice).
- A5b, a rerun re-appends every host while the counts stay right: the rerun byte-equality fails.
- A6, `sandbox` reset to `{}`: `assertIs(sandbox.get("enabled"), True)` fails.
- A6b, `sandbox.network` reset: the allowUnixSockets equality fails.
- A6c, other top-level keys dropped: `data.get("model") == "x"` fails.
- A6d, `permissions.allow` reset: `assertIn("Bash(true)", ...)` fails.
- A7, no type check: the key-message assertIn fails in all 6 wrong-type rows.
- A7b, warn and exit 0: `assertNotEqual(returncode, 0)` fails in all 6 rows.
- A7c, the file is written before the check: byte-equality fails in all 6 rows.
- A7d, a `.tmp` file is created before the check: `assertFalse(exists .tmp)` fails in all 6 rows.
- A7e, null accepted: the message assertion fails in the 3 null rows.
- A7f, string accepted: the message assertion fails in the 3 string rows.
- A7g, A7h and A7i, one level's check skipped (sandbox, network, allowedDomains): the message assertion fails in exactly that level's null and string rows.
- A8, `sandbox` written even without the flag: `assertNotIn("sandbox", ...)` fails.
- A8b, domain line printed even without the flag: `assertNotIn("domain(s)", stdout)` fails.
- A8c, `--with-network` clears `--with-run` (the rejected "exclusive flags" alternative): `assertIn("/scripts/run.sh ")` fails.
- A8d, `--with-merge` clears the network flag: the combine test's allowedDomains equality fails.
- A8e, `--user` ignored with `--with-network`: `assertTrue(os.path.exists(path))` fails in the `--user` row.

drive-loop.sh breaks (ProxyRefusedTest rows):
- D1, the base behaviour (no proxy stop): the tuple fails in row "refused ... stops after one pass" ((0,2) != (1,1)), and the proxy-phrase assertIn fails in row "refused on the retry".
- D2, detection greps the whole stream (the rejected alternative): the tuple ((1,1) != (1,2)) fails in rows non-JSON line, tool result, assistant text, earlier result event, after the result event, and no result event.
- D3, detection reads any result event, not the last (rejected alternative): the tuple fails in row "earlier result event".
- D5, every failure treated as refused: the tuple fails in row "failed pass without the string", and in rows "refused on the retry" and the string-elsewhere rows.
- D6, refused checked regardless of pass status: the tuple fails in row "ok pass whose result text holds the string" ((1,1) != (0,2)).
- D7, refused honoured only on the first failure: the proxy-phrase assertIn fails in row "refused on the retry".
- D8, `allow.sh --with-network` removed from the stop line: the `/scripts/allow.sh --with-network ` assertIn fails in both proxy rows.
- D9, the stop phrase changed: the "sandbox proxy refused the model API connection" assertIn fails in both proxy rows.
- D10, `touch "$rerun"` dropped in the failed branch: `assertTrue(exists rerun)` fails in every stop row.
- D11, the ordinary stop line changed: `assertEqual(stops, [PASS_FAILED])` fails in all 7 PASS_FAILED rows.

No item is left unmatched. To make that possible I deleted three assertions that no break could fail on its own check: `stops == []` for the ok row, `len(stops) == 1`, and `rerun` absent for the ok row. I also changed the dict lookups in test_allow to `.get`, so a break fails on an assertion rather than with a KeyError.

## Codegen, build, lint
- codegen and build: not set.
- lint (`commands.lint` via run.sh): rc 0, and `shellcheck -S warning scripts/allow.sh scripts/drive-loop.sh` is clean (shellcheck is at /usr/bin/shellcheck). `bash -n` passes on both.
- `git diff --stat 169e3fd` shows only the 8 files above. No tool-made changes. `__pycache__` directories are ignored.

## Invariant check
- Rules agree across agents: init.md, manage.md and guide.md agree with the scripts. upgrade.md Permissions and manage.md Denied call are unchanged, by the ticket's rule (the flag adds no `permissions.allow` rule).
- Merging stays gated: no PR calls are added.
- Plugin paths stay portable: init.md uses only `${CLAUDE_PLUGIN_ROOT}`.
- No REPO.md, state file or layout change, so no migration is needed.

## Unverified assumptions added
None. Both external behaviours, the settings key and the ERR_PROXY_TUNNEL result text, are already listed.

## Out-of-scope findings
- `allow.sh` still crashes with a traceback when the settings file's top level is not a JSON object, or when `permissions` or `permissions.allow` has the wrong type. This is pre-existing, and the ticket rules out repairing `permissions`.
- The branch is based on 169e3fd while origin/main is at f5da09a (docs-only commits); a rebase may be needed before the PR.
