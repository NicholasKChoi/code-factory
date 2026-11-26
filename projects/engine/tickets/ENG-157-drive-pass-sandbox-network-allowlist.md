# ENG-157: Let drive passes reach the model API from a sandboxed session

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents (`commands/init.md`, `commands/manage.md` state the allow flags and the failed-pass rule); Merging stays gated (`scripts/**`; neither change opens or merges a PR); Plugin paths stay portable (`commands/init.md` edit uses `${CLAUDE_PLUGIN_ROOT}` only)
- **Unverified assumptions**: Claude Code reads `sandbox.network.allowedDomains` (an array of host strings) from `<code repo>/.claude/settings.local.json` and `~/.claude/settings.json`, and a host listed there is reachable through the sandbox proxy by a `claude -p` child process (the tests only read the written JSON; the issue's reproduction shows the host is what the proxy denies); a headless pass whose proxy tunnel is refused ends with a final `result` event whose result text contains `ERR_PROXY_TUNNEL` (the stub fakes it; when the real CLI instead ends with no result event, the pass takes the ordinary retry path)
- **LOC estimate**: 90 (`scripts/allow.sh` flag, type-checked JSON merge, domain output line and header about 45; `scripts/drive-loop.sh` result-event check, proxy-refusal stop and header about 25; `commands/init.md`, `commands/manage.md` and `docs/guide.md` about 20; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #209; BACKLOG.md standalone bug; discovery/standalone-2026-11-24-1.md

## Context

`drive-loop.sh` started from a session whose Bash tool runs in the OS sandbox fails every pass: each `claude -p` child inherits the sandbox proxy, the sandbox network allowlist lacks `api.anthropic.com`, the proxy answers CONNECT with 403, and the pass ends with `ERR_PROXY_TUNNEL`. Nothing in the factory writes that allowlist, and `scripts/drive-loop.sh` treats the failure as any failed pass (retry once, stop, "pass failed"), so the owner is left with a misleading "check its credentials" message and two burned passes. The tests and gates did not catch it because the drive-loop tests run a stubbed `claude` outside any sandbox.

Docs: `commands/init.md` Permissions, `commands/manage.md` (the drive loop's failed-pass rule), `docs/guide.md` (the drive loop section and the question-bot sandbox note naming `sandbox.network.allowedDomains`)

## Scope

- `scripts/allow.sh`: add an opt-in flag `--with-network` (own group, like `--with-prs`: it widens what the sandbox may reach, so it is not in the base rules). With the flag, merge the host set below into the `sandbox.network.allowedDomains` array of the settings file the script already writes (repo `settings.local.json`, or `~/.claude/settings.json` with `--user`), keeping every existing key and entry, adding no duplicate, creating the nested `sandbox.network` objects when absent. Without the flag the file gains no `sandbox` key. The merge goes in the existing python block; keep the atomic write.
  - (respec 3) Host set (owner answer, Q155 option C; source: the factory research 5 report for this ticket): exactly these 8 hosts, no more and no fewer: `api.anthropic.com` (model API), `api.github.com`, `github.com`, `platform.claude.com` (OAuth token refresh), `http-intake.logs.us5.datadoghq.com` and `browser-intake-us5-datadoghq.com` (Datadog log intake, optional telemetry), `claude.ai`, `mcp-proxy.anthropic.com`. The set is one constant in `allow.sh`, so the domain count line and the merge use the same list. Entries are exact hostnames; no wildcard or parent domain.
  - (respec 1) Type check before any write: when the flag is set and the file's `sandbox`, `sandbox.network`, or `sandbox.network.allowedDomains` exists with an unexpected type (null, a string, a number; an object is expected for the first two, an array for the last), the run exits non-zero with a message naming the key, and the settings file is left byte-identical with no `.tmp` file beside it (no rule is added either). The check runs before the `permissions.allow` merge writes anything.
  - (respec 1) Output: the existing `<path>: added N rule(s)` line keeps its form and counts only `permissions.allow` rules. With the flag, the script prints a separate count line for domains added, followed by each domain added, in a form that `parse_rules` in `tests/acceptance/test_allow_coverage.py` does not read as a rule line; a rerun's domain count line reports zero. Without the flag no domain line is printed. The implementer picks the wording.
  - (respec 1) Argv: the python block keeps receiving `settings rules...` as its argv, unchanged with or without the flag; the domain list reaches it by another channel (an environment variable, for example). `tests/acceptance/test_task_clones_migration.py` `test_allow_failure_prints_the_cleanup_command_and_still_converts` stubs `python3` to fail on more than two arguments and keeps its expected value.
  - Header: update the usage line and flag list. The `--with-network` description goes after the always-allowed list, which keeps ending where the `--with-run` description starts (`test_allow_header_names_*_among_always_allowed_scripts` in `tests/acceptance/test_checkout.py`, `test_checks_evidence.py`, `test_upgrade_plan.py`, and others split the header there).
- `scripts/drive-loop.sh`: in the failed-pass branch (after the usage-limit wait, before the retry decision), when the failed pass's proxy tunnel was refused, stop at once with exit 1 instead of retrying: the log's `stopped:` line says the sandbox proxy refused the model API connection and names `allow.sh --with-network` (run from a normal shell, since a `!` command runs in the same sandbox) as the fix. The `rerun` handoff file is still touched, as for any failed pass. Update the header comment's failed-pass sentence. The discovery session's failure path is unchanged.
  - (respec 1) Detection reads only the failed pass's last `result` event (the event `summarize` already keeps), its result text, for `ERR_PROXY_TUNNEL`. The string in a tool result, assistant text, a user event, or a non-JSON line of the stream does not count: factory tickets and issue #209 quote it, so a pass that failed for another reason while working on them must still be retried once. A failed pass with no result event takes the existing retry path. The check is not a grep of the whole stream file, unlike `limit_reset`.
- (respec 1) Docs the change makes untrue or must extend:
  - `commands/init.md` Permissions: the flag bullets and the printed `allow.sh` command lack `--with-network`; add it (that it is for drives launched from a sandboxed session, and what it opens: the model API, GitHub, the OAuth refresh host, the Datadog log intake hosts, `claude.ai` and the connector proxy, for every sandboxed command in the repo, or in every repo with `--user`).
  - (respec 3) Egress cost to state in `commands/init.md` and `docs/guide.md`: the list applies to every sandboxed command, not only `claude -p` children; the Datadog intake hosts accept logs for any Datadog account and GitHub accepts writes, so both are routes data could leave through. The docs name the hosts or the host groups.
  - `commands/manage.md`, the drive loop paragraph: the statement that a failed pass is retried once and only a second failure or a missing plugin stops the loop becomes untrue; it must cover the proxy-refused stop.
  - `docs/guide.md`: state which command adds the model API host and the other hosts of the set to the sandbox allowlist, next to the existing question-bot sandbox note on `sandbox.network.allowedDomains`. Its drive loop sentence "A failed pass stops the loop" stays true.
  - Unchanged, by rule: `commands/upgrade.md` Permissions (the printed `allow.sh [--with-prs] [--with-merge] [--user]` command and its flag-per-missing-rule mapping) and `commands/manage.md` Denied call (the flag-per-denied-script mapping) list only flags that add a `permissions.allow` rule a lookup can find missing or denied; `--with-network` adds no rule, so neither gains it.
- Tests: a test of the changed `allow.sh` output or the failed-pass stop gets its new expected value; any other test keeps its expected value. Examples found by search: `tests/acceptance/test_allow_coverage.py` (`ALL_FLAGS`, which feeds `rules()`; the new flag prints no `Bash(...)` rule, so rule parsing is unaffected), `tests/acceptance/test_checkout.py` `InstallDocsTest` (asserts `added 0 rule(s)` on a rerun, which the kept line form satisfies), `tests/acceptance/test_drive_loop.py` (`test_failed_pass_keeps_its_path`, the `FAILED` step; the stub's default result text has no proxy text, so those cases keep today's retry path). (respec 1) The `STUB` in `test_drive_loop.py` gains a step key that sets the result event's `result` text, default unchanged (`headline N`); its existing `raw` agent event already prints an arbitrary stream line, for the string outside the result event.
- Headless-pass permission (LESSONS): `--with-network` is a settings key, not a `Bash` rule, so `commands/upgrade.md`'s Permissions check does not look it up and `test_allow_coverage.py` needs no exemption; a pass never calls `allow.sh`.

**Out of scope:** hosts beyond the set above; a startup probe in `drive-loop.sh`; adding the domain automatically without the flag; changing the question bot's domains; repairing a malformed `permissions` key; a migration (no REPO.md field or state file changes).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 3) `allow.sh --with-network` writes exactly the 8 hosts of the Scope host set into `sandbox.network.allowedDomains` of the repo's `settings.local.json`, and into `~/.claude/settings.json` with `--user`; a test compares the written set from a fresh file to the Scope list literally, so it fails when a host is missing, extra, or altered, and it fails at the base, where the flag is rejected as unknown.
- [ ] (respec 1) A settings file that already holds other `sandbox.network.allowedDomains` entries, other `sandbox` keys, and `permissions.allow` rules keeps all of them after the run; a second run adds no duplicate (also when an entry such as `github.com` is already present), its domain count line reports zero, and its rule count line keeps today's form. A test fails if the array is replaced instead of merged.
- [ ] (respec 1) With `--with-network`, a settings file whose `sandbox`, `sandbox.network`, or `sandbox.network.allowedDomains` is null or a string makes the run exit non-zero, and the file is byte-identical afterwards with no temp file left; a test fails if the file is overwritten or a rule is added.
- [ ] (respec 1) A run without `--with-network` leaves no `sandbox` key in a fresh settings file and prints no domain line, the existing test that stubs `python3` to fail on more than two arguments keeps its expected value, and combining the flag with `--with-prs` or the other flags still writes every group's entries.
- [ ] (respec 1) A drive pass that fails with `ERR_PROXY_TUNNEL` in its final result event's text ends the loop after that one pass with exit 1, the log's stop line names `allow.sh --with-network`, and the `rerun` file exists. A test fails if the loop starts a second claude session.
- [ ] (respec 1) A failed pass whose stream carries `ERR_PROXY_TUNNEL` only outside its result event (for example a raw or tool line) is retried once and stops with the ordinary pass-failed line on a second failure, as is a failed pass without the string; a test fails if detection reads the whole stream.
- [ ] Every pre-existing drive-loop failure case (two error results, no result, `noplugin`) keeps its path and assertions.
- [ ] (respec 1) `commands/init.md` Permissions and `docs/guide.md` name `--with-network` and what it allows, and the drive loop's failed-pass rule in `commands/manage.md` covers the proxy-refused stop.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change, matching the whole diff.
- [ ] `bash -n` and `shellcheck -S warning` pass on both changed scripts.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-24

- Underspecified: where the proxy text is detected (the whole stream versus the final result event), the allow.sh output and argv shape, malformed `sandbox` values, and which docs state the flag set and the failed-pass rule (the docs criterion contradicted Scope).
- Changed: detection limited to the last result event with a criterion for the string outside it and a stub step key for result text; allow.sh type check, separate domain count line, unchanged python argv; `commands/manage.md` drive loop rule added to Scope; upgrade.md and manage.md Denied call named as unchanged by rule; docs criterion narrowed.
- No branch work exists yet.

## Re-spec 2 - 2026-11-25

- Underspecified: which hosts `--with-network` allows (only `api.anthropic.com` was written; owner answered Q152 to add the OAuth, GitHub and telemetry hosts).
- Changed: Scope host set (`api.anthropic.com`, `api.github.com`, `github.com`, OAuth and telemetry hosts as one constant), the two criteria that named only the one host, and the open question, now narrowed to the hostnames issue #209 does not give.
- Uncommitted implementer edits in the task checkout were not read; the next implementer decides.

## Re-spec 3 - 2026-11-25

- Underspecified: the host set named only three of its hosts; the owner answered Q155 (option C).
- Changed: Scope names all 8 hosts as one exact-name constant; criterion 1 pins the written set to that list; docs scope states what the flag opens, including the Datadog log intake and `claude.ai` hosts, and the egress cost; the Open question and the "does not guess" wording are removed; LOC estimate 90.
- No branch work exists yet; the uncommitted edits noted in Re-spec 2 were not read.

## Rework 1 - 2026-11-25 (review)

Findings:
- `tests/acceptance/test_allow.py:73, 98, 110-111`: five assertions have no failing break in the
  implementer's mutation record (reports/ENG-157-implementer-9.md): the `checkout.sh`, `pr.sh` and
  `merge.sh` rows of the flag-combination loop; the `returncode == 0` check on the run without the
  flag; the `returncode == 0` check on the rerun. See reports/ENG-157-review-10.md finding 1.

Required fixes:
- [ ] Record one break per assertion in the implementer report's Mutation checks, each failing on
  that assertion (or delete the assertion): `checkout.sh` row: reset `rules=()` when `--with-network`
  is set; `pr.sh` row: drop the `--with-prs` block; `merge.sh` row: `$with_merge && ! $with_network`;
  flagless run: drop the `ALLOW_DOMAINS=` prefix; rerun: exit 1 when no domain was added. Revert each
  break after. Test-only; change no script.
