# ENG-133 implementer 5

- Ticket: ENG-133 (resumed after an interrupted implementer)
- Branch: eng-133-drive-loop-run-claude-cap
- Tip: bac6a33e0d408103faa007bf54004e4982e04ed0 (on bd8404f, on origin/main 31547f6)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-133-drive-loop-run-claude-cap
- Status: needs_review

## What this pass did

The earlier implementer left commit bd8404f, which covers all of Scope items 1 to 5, plus an uncommitted
reorder in `test_cap_hit_through_pass_context` (it now checks `passes_run` before `changed_values`). I
checked bd8404f against every Scope item and Acceptance criterion and changed nothing in production
code. Then I ran lint, unit, and the drive-loop spec, and ran mutation checks on every new test, row,
and assertion. One assertion could not be failed by any break, so I deleted it. I committed that
deletion together with the reorder (bac6a33).

`checkout.sh task ... origin/main` reused the checkout and left the tip at bd8404f. The branch has no
`origin/<branch>` ref, so the own-commit check did not apply.

## Files touched (branch vs origin/main)

- `scripts/drive-loop.sh`: the cap is validated before the flock. `settings_args` is split out of
  `plugin_args`. Adds `run_claude`, which sets the flags and env and handles the marker before the
  session, and `cap_hit`. `summarize` gains the `context=` peak and the extras line. Adds the `moved`
  and `capped` variables and the `cap:`, `issue:` and `stopped:` lines. Header line and header comment
  updated.
- `tests/acceptance/test_drive_loop.py`: the STUB records argv and env and takes options for the
  plugin list, init, usage, check, and marker. `DriveLoopTest.drive` is split into a new `start`.
  Adds new classes: SessionLaunchTest, CapValidationTest, ContextCapTest, PassLineTest.
- `commands/manage.md`: the Fresh-session loop paragraph gains the context peak, plugin-only loading,
  the cap env, and the cap-pass and stop rules.
- `docs/guide.md`: the drive-loop paragraph gets the same additions.
- `CHANGELOG.md`: the Unreleased entry is extended. The ENG-131 entry's sentence "Until drive-loop.sh
  exports ... every check prints off" is removed, since the loop now exports both values.

## Tests

- `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`: 26 tests, OK (80 s). Run
  before and after the final edit.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 114 tests, OK, 37 skipped
  (discord.py is not installed, a known tooling gap).
- Acceptance spec edited: `tests/acceptance/test_drive_loop.py`. Single-file command:
  `python3 -m unittest discover -s tests/acceptance -p test_drive_loop.py`. Result: OK.
  `acceptanceSetup` is empty.
- Invariants the tests encode:
  - The session argv and env (SessionLaunchTest).
  - The cap is validated before any lock or log (CapValidationTest).
  - The marker goes from the real pass-context.sh to a `cap:` line and `changed=yes`.
  - `capped` reads the fingerprint, not `changed`.
  - The cap's change override comes before the forced-pick skip.
  - A failed cap pass keeps its failure path.
  - Paths that are not regular files are never followed or removed.
  - A malformed marker counts as a hit and shows the pass's peak.
  - The peak-over-cap `issue:` line.
  - The `context=` definition.
  - The `init` extras check: builtins are excluded and the line changes no control flow.

## Pre-existing tests edited

- `DriveLoopTest.drive` (shared helper; this is a setup change, not an assertion change). Its body
  moved to `DriveLoopTest.start`, which also sets `STUB_CALLS`, `STUB_PLUGIN_ROOT` and `STUB_MARKER`
  and drops env values passed as None. The default `plugin list` output stays `[]` because the STUB
  falls back to `STUB_PLUGINS` default `[]`.
- No existing assertion changed. Ticket Scope item 2 and criterion "Every existing test keeps its
  assertions" allow this.

## Doc claims (rechecked against code)

- drive-loop.sh header: "CODE_FACTORY_DRIVE_CONTEXT_CAP (default 120000 tokens; 0 turns the cap off;
  any other value below 100000, or a value that is not a decimal integer of at most 18 significant
  digits, exits 2 before any lock is taken)". Backed by the validation block before `exec 9>`. The
  regex `^0*([0-9]{1,18})$` plus the `== 0 || >= 100000` test enforce it.
- Header: "`context=<peak|->`, the largest top-level context (input plus cache tokens) in its stream".
  Backed by the `summarize` assistant branch with `parent_tool_use_id is None` and the three input
  fields.
- Header: "Every session starts in run_claude: ... env CODE_FACTORY_DRIVE_PASS=1,
  CODE_FACTORY_DRIVE_STREAM, CODE_FACTORY_DRIVE_CONTEXT_CAP (the cap, 0 when off), and
  ENABLE_CLAUDEAI_MCP_SERVERS=false". Backed by `run_claude`. The pass loop is its only caller.
- Header: "Before each session the loop removes the cap marker <stream>.cap (a path there that is not
  a regular file is left alone, logged as an `issue:`, and not read)". Backed by `run_claude`'s
  `-L || (-e && ! -f)` branch and the `marker_unread` guard in `cap_hit`.
- Header: "after an ok pass the pass counts as changed, and two such passes in a row that leave the
  state unchanged stop the loop with exit 1". Backed by `[[ $result == ok ]] && changed=yes` and the
  `capped` block (`moved == no`, `>= 2`, `status=1`).
- manage.md: "A pass loads only code-factory: no MCP servers (claude.ai connectors included) and every
  other enabled plugin disabled; the loop logs an `issue:` line when the session's `init` event still
  lists more." Backed by `run_claude` flags and env and by the extras printf. The `issue:` line skips
  builtins, and builtins are not plugins the user enabled.
- manage.md and guide.md statements on the cap default, `0` off, `cap:` line, counts as changed, and
  the two-in-a-row stop: backed by the same code as above.
- guide.md: "before each new unit of work it checks its context, and once over the cap it ends cleanly
  at that checkpoint". Backed by manage.md Context cap checkpoints (from ENG-131).
- CHANGELOG: "cutting a headless session's starting context from about 42k to 27k tokens per model
  call". Carried over from the base entry for 9920532, and that is not a claim this branch makes.
  Every other clause maps to the code listed above.

## Pinned outputs

None.

## Mutation checks

All checks ran in the `mutate-ENG-133` scratch, created with
`checkout.sh scratch ... mutate-ENG-133 eng-133-drive-loop-run-claude-cap eng-133-drive-loop-run-claude-cap`.
The task checkout's dirty `tests/acceptance/test_drive_loop.py` was copied in and committed in the
scratch as 2cf6e1f.

Provisioning: none was needed (only stdlib python3, bash, and git; no lockfile, codegen, or
acceptanceSetup).

Each break was applied by a driver script. For each one it ran the named test, ran
`git checkout -- scripts/drive-loop.sh`, and ran `git diff --exit-code`, so breaks never stacked.

Before and after the mutation checks:
- Status (`git status --porcelain --untracked-files=all`): ` M tests/acceptance/test_drive_loop.py`
  both times.
- Tracked-diff hash: `d00af30ddacab0eb71d1a34e32ddfa20ccdb9f5e` both times.
- The two records match. The scratch was removed afterwards.

All breaks are in `scripts/drive-loop.sh`. Each line below gives the break, then the row and test
assertion it failed (line numbers are in `test_drive_loop.py`).

### SessionLaunchTest.test_session_flags_and_env

- Drop `--strict-mcp-config` from `run_claude`: all 5 rows fail at :559, the assertIn.
- Non-empty `--mcp-config`: all rows fail at :560.
- Include `code-factory@` in the disable map: rows "enabled foreign plugin is disabled" and "no
  enabled foreign plugin" fail at :562.
- Pass `--settings` even when the map is empty (the rejected alternative to omitting it): row "no
  enabled foreign plugin" fails at :562.
- Always treat code-factory as installed: rows "no code-factory install", "fails" and "non-JSON" fail
  at :563, `--plugin-dir`.
- Ignore the `plugin list` exit code: row "plugin list fails" fails at :562.
- Read a parse failure as installed: rows "fails" and "non-JSON" fail at :563.
- Header always says `installed`: rows 3 to 5 fail at :564.
- Drop `ENABLE_CLAUDEAI_MCP_SERVERS`: all rows fail at :565, the env dict.

### CapValidationTest.test_accepted_values

- `${VAR-120000}`, so empty is not treated as unset: row "empty" fails at :588, rc.
- Default 100000: rows "unset" and "empty" fail at :591, header.
- Show 0 rather than `off`: row "zero" fails at :591.
- Session env gets `cap_shown`: row "zero" fails at :592.
- Floor checked as `> 100000` (the strictly-greater alternative): row "the floor itself" fails at :588.

### CapValidationTest.test_rejected_values

- Floor `>= 99999`: both 99999 rows fail at :607, rc.
- Negative values turn the cap off: both -120000 rows fail at :607.
- Non-digits stripped: the -120000 and 120000x rows fail at :607.
- Validation moved after the flock: all three `loop_lock_held=True` rows fail at :607 (exit 1).
- Validation moved after `lock.sh acquire` and before the release trap: the `held=False` rows fail in
  `assert_lock_free` (:336, called from :616).
- Validation moved after the log header: the `held=False` rows fail at :613, the drive log.
- Validation moved after the first session: the `held=False` rows fail at :610, `calls == []`.
- Message text changed: all rows fail at :608.

### ContextCapTest.test_cap_hit_through_pass_context

- `cap_hit` always returns 1 (marker ignored): fails at :626, `cap_lines`.
- Drop `CODE_FACTORY_DRIVE_STREAM` from the session env: fails at :626 (the check prints `off`).
- Drop `CODE_FACTORY_DRIVE_CONTEXT_CAP` from the session env: fails at :626.
- Drop the cap's `changed=yes`: fails at :627, `passes_run` 1.
- Pass line prints `$moved`: fails at :628, `changed_values`.
- Stop at `capped >= 1`: fails at :625, rc.

### ContextCapTest.test_capped_count

- `capped >= 3`: rows "two unchanged", "unfinished agents on both" and "failed cap pass between" fail
  at :648.
- Count cap passes regardless of the fingerprint: row "a cap pass that changes state between" fails.
- Reset only on a cap pass: row "an ok pass without a cap hit between" fails.
- `moved=$changed` read after the unfinished-agent override: row "unfinished agents on both cap
  passes" fails.
- `capped` reads `$changed` after both overrides: rows 1, 4 and 5 fail.
- A failed pass resets `capped`: row "a failed cap pass between" fails.
- Stop line text changed: rows 1, 4 and 5 fail on the `stopped` element.

### ContextCapTest.test_cap_pass_under_a_forced_pick_is_not_a_skip

- Cap `changed=yes` applied after the skip branch (the rejected order): row `capped=True` fails at
  :661.
- Skip printf removed: row `capped=False` fails at :661.

A first attempt at this break inserted the override right before the skip branch. That is still the
correct order, so the test rightly passed. The break was corrected to come after the branch.

### ContextCapTest.test_failed_cap_pass_keeps_its_path

- The cap's `changed=yes` applied without the ok guard: all 3 rows fail at :681, outcomes.
- `cap:` line only after an ok pass: all 3 rows fail at :680.

### ContextCapTest.test_marker_paths

- `rm -f` dropped: row "regular file" fails at :709.
- Flag only symlinks, plus `rm -rf`: rows "directory" and "fifo" fail at :711.
- Flag only `-L || -d`: row "fifo" fails at :711.
- `-e && ! -f` without `-L` (the follows-symlink alternative): row "symlink" fails at :711.
- `rm -rf` of a path that is not a regular file: rows dir, symlink and fifo fail at :713, lexists.
- Truncate through the symlink: row "symlink" fails at :715, target content.
- `cap_hit` tests only `-f` (reads through the symlink): row "symlink" fails at :709.

A break that blocks on the FIFO only shows up as the 10 s capture timeout, so I did not count it as a
check of that row. Row "fifo" is covered by the `-L || -d` break above.

### ContextCapTest.test_malformed_marker_is_a_hit

- Malformed content ignored: all 5 rows fail at :724.
- Regex not anchored at the end: rows "1 2 3" and "1 2\n3 4\n" fail.
- Regex accepts a single integer: row "130000" fails.
- Any non-empty content used raw: rows garbage, 130000, "1 2 3" and multi-line fail.
- `-s` (empty is not a hit): row "" fails.
- `changed=yes` only when the peak is at or above the cap: all rows fail at :725.

### ContextCapTest.test_peak_over_the_cap_without_a_marker

- `peak > cap`: row "at the cap" fails at :742.
- No comparison: row "below the cap" fails at :742.
- No `cap > 0` guard: row "cap off" fails at :742.
- Session gets 120000 when off: row "cap off" fails at :741, `cap_lines`.
- Peak at the cap treated as a hit: row "at" fails at :741.
- Peak at the cap forces `changed`: row "at" fails at :744.

The assertion `assertFalse(os.path.lexists(<stream>.cap))` survived every break that writes the
marker, because the extra pass that a cap hit triggers removes the marker before its session. It is
deleted in bac6a33. The "writes no marker" claim is still checked through `cap_lines` (:741), which
fails when cap off still passes a cap to the session.

### PassLineTest.test_context_peak

All breaks fail at :767.

- `input_tokens` only: rows "sums" and "absent".
- An event is skipped unless it has all three fields: row "absent" (and others).
- Last event, not largest: row "largest, not last".
- No `parent_tool_use_id` filter: row "sub-agent".
- `output_tokens` added: row "output tokens".
- Missing usage counted as `{}`: row "no usage object".
- Peak starts at 0: rows "no usage" and "no assistant event".

### PassLineTest.test_loaded_extras

- `@builtin` filter dropped: rows 1 and 2 fail at :796.
- Non-string names kept via `str()`: row 3 fails at :796.
- Missing init reported: row "no init event" fails at :796.
- Extras stop the loop: rows 1 and 3 fail at :798, outcomes.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint` through `run.sh`): exit 0. `shellcheck` is present at `/usr/bin/shellcheck`
  and ran.
- No stage was skipped. No acceptance spec was blocked.
- `git diff --stat origin/main` lists only the 5 files the ticket names, with no tool residue.

## Invariant check

- Merging stays gated: the diff adds no PR open, un-draft, or merge step.
- Rules agree across agents: the manage.md Fresh-session loop points at the ENG-131 Context cap
  checkpoints and the `context cap` terminal condition without restating them. Both describe the same
  `cap:` line and the same cap env.
- Plugin paths stay portable: manage.md adds no absolute plugin path.

## Unverified assumptions added

None. Everything the stub fakes is already listed in the ticket: the plugin list JSON, the init
plugins and mcp_servers, usage events with `parent_tool_use_id`, and the live stream read by
pass-context.sh.

## Out-of-scope findings

None.

## Notes

- A cap value of 19 or more significant digits is rejected (exit 2) to avoid bash 64-bit overflow.
  The header comment states this. The ticket's wording ("a decimal integer of at least 100000") is
  silent on such values.
- The `cap:` line and the extras/peak `issue:` lines come after the `pass <n>:` line. Their order
  among themselves is not fixed, as the ticket allows.
