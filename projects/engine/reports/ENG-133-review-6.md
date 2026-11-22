# ENG-133 review 6

- Branch: eng-133-drive-loop-run-claude-cap, tip bac6a33e0d408103faa007bf54004e4982e04ed0, base origin/main (31547f6)
- Mode: full review (risk high)
- Verdict: **REQUEST CHANGES** (text only: two doc sentences)

## Blocking findings

1. `commands/manage.md:1139-1141` - contract (text) - The sentence says a pass loads only code-factory with every other enabled plugin disabled, and that the loop logs an `issue:` line when the `init` event "still lists more". The code does not do that for builtins. `summarize` (`scripts/drive-loop.sh:241-242`) leaves out every plugin whose `source` ends in `@builtin`, and `--settings` cannot disable them (ticket Unverified assumptions). Real sessions list `cc-plugin-*@builtin` entries in `init`, so on every pass the init lists more than code-factory and no `issue:` line is logged. The script header (`drive-loop.sh:25`) and CHANGELOG ("builtins aside") state the rule correctly, so the files disagree (Rules agree across agents). Direction: replace
   "A pass loads only code-factory: no MCP servers (claude.ai connectors included) and every other enabled plugin disabled; the loop logs an `issue:` line when the session's `init` event still lists more."
   with
   "A pass loads only code-factory and Claude Code's builtin plugins: no MCP servers (claude.ai connectors included) and every other enabled plugin disabled; the loop logs an `issue:` line when the session's `init` event still lists another plugin (builtins aside) or an MCP server."
   Re-wrap the paragraph at its usual width. Facts kept: a pass loads only code-factory; no MCP servers; claude.ai connectors included; every other enabled plugin disabled; an `issue:` line driven by the `init` event.

2. `docs/guide.md:415-416` - contract (text) - "every other plugin disabled for that session" is false for builtin plugins. They still load and cannot be disabled (same evidence as finding 1). Direction: replace
   "Each pass loads only code-factory: no MCP servers or claude.ai connectors, and every other plugin disabled for that session."
   with
   "Each pass loads only code-factory and Claude Code's builtin plugins: no MCP servers or claude.ai connectors, and every other plugin disabled for that session."
   Facts kept: a pass loads only code-factory; no MCP servers; no claude.ai connectors; every other plugin disabled for that session.

## Spec gaps

None.

## Acceptance criteria

- argv and env (strict MCP, empty `--mcp-config`, the `--settings` map, the four env values): **pass**. `run_claude` (`drive-loop.sh:156-170`); `SessionLaunchTest` row 1 checks the exact map and the exact env dict.
- No `--settings` when there is no enabled foreign plugin; on a failed or non-JSON plugin list, `--plugin-dir` and no `--settings`; `plugin installed` header; `--strict-mcp-config` always: **pass**. `PLUGIN_LIST_CASES` rows 2-5. Pipefail makes the rc=1 row fall back.
- Cap validation (unset or empty gives 120000, 0 is off, 100000 accepted; 99999, negative, and non-integer exit 2 before the lock, with no call, no log, and the lock free): **pass**. `drive-loop.sh:68-77` runs before `exec 9>`. `CapValidationTest`'s held-flock rows catch validation placed after the flock; the 100000 row catches a strictly-greater floor.
- End to end through the real `pass-context.sh`: **pass**. `test_cap_hit_through_pass_context`: the stub runs `pass-context.sh check gate` with the inherited env.
- `capped` count and resets, including unfinished agents on both passes: **pass**. `moved` is computed before both overrides (`:360-366`). The `capped` block runs after the failure and usage-limit paths (`:415-425`). `test_capped_count` has 5 rows.
- Forced pick with a cap pass logs no skip line: **pass**. The override at `:370` runs before the skip branch at `:426`. The capped=False control row proves the pick is forced.
- A failed pass with a marker logs `cap:` and keeps the same outcome: **pass**. `test_failed_cap_pass_keeps_its_path` compares the outcome with and without the marker.
- Stale marker removed; dir, symlink, and fifo get the `issue:` line, no `cap:` line, and survive, and the symlink target is unchanged: **pass**. `run_claude`'s `-L || (-e && ! -f)` check; `cap_hit` re-checks `-f && ! -L` and `marker_unread`. `test_marker_paths`.
- Malformed marker is a hit and shows the peak and the loop cap: **pass**. `cap_hit` regex `^[0-9]+\ [0-9]+$` (bash ERE has no REG_NEWLINE, so the multi-line row is rejected). `test_malformed_marker_is_a_hit` has 5 rows.
- Peak at or above the cap with no marker gives the `issue:` line; cap off gives no line and no marker: **pass**. `:376`; `test_peak_over_the_cap_without_a_marker`. The "no marker" part is checked through `cap_lines`: a marker the check wrote would be read as a hit.
- `context=` is the largest top-level context and excludes sub-agent and output tokens: **pass**. `summarize :216-222`; `test_context_peak` pins the field order.
- `init` extras exclude builtins and do not change control flow: **pass**. `test_loaded_extras` compares each case with a control run.
- Existing tests keep their assertions: **pass**. Only the shared `drive` helper's setup moved into `start`. The implementer lists it.
- manage.md and guide.md state the launch, cap, and stop rules, and every statement agrees with the script: **fail**. Findings 1 and 2. Every other statement checked agrees: manage.md:1129-1150, 187-218, 1041; guide.md:412-433, 72, 140; commands/drive.md; README.md has no drive-loop statement.
- CHANGELOG describes the branch and claims nothing it does not do: **pass**. The removed ENG-131 sentence "Until drive-loop.sh exports ..." is correctly gone. The 42k-to-27k clause is carried over from the base.
- No INVARIANTS.md regressions: **fail** (Rules agree across agents, findings 1-2). See below.

## Invariants touched

- Merging stays gated: holds. No gh call was added.
- Rules agree across agents: **does not hold** for builtin plugins (findings 1-2). The cap and checkpoint rules agree between manage.md Fresh-session loop, Context cap checkpoints, and the terminal condition.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: not touched (no REPO.md field, state format, or layout change).

## Linter

`commands.lint` exit 0, with shellcheck present.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no UI.

## Non-blocking notes

- `drive-loop.sh:376` - The `issue: ... passed the context cap ... without stopping at a checkpoint` line can be wrong. When the marker path was not a regular file (`marker_unread`), the session may well have stopped at a checkpoint, but `pass-context.sh` could not write the marker, so the loop still logs this line. The earlier `cap marker ... not a regular file` line makes the cause visible.
- Out of scope (`scripts/pass-context.sh`, ENG-131): the marker write `open(stream + ".cap", "w")` follows a symlink. A symlink planted at the marker path makes the check overwrite its target, even though the loop itself never follows it. It lives in the per-user state dir, so the impact is low. A possible follow-up is `os.open` with `O_NOFOLLOW`, or refusing to write when the path is not a regular file.
- `CHANGELOG.md:16-17`: removing the sentence left a stray break, "`allow.sh` adds base" / "rules for ...". It renders fine; cosmetic only.
- `test_drive_loop.py`: `[line[6:] for line in lines if " issue: " in line]` appears 4 times; an `issue_lines` helper next to `cap_lines` would read better.
- "two such passes in a row": a failed pass between two cap passes does not reset `capped`, as the ticket specifies. Both docs say "in a row", which is close enough given that the failed pass is a retry.

## Coverage

Reviewed:
- `scripts/drive-loop.sh` (whole file)
- `tests/acceptance/test_drive_loop.py` (diff plus the helpers it uses)
- `commands/manage.md` (Fresh-session loop, Context cap checkpoints, terminal conditions)
- `docs/guide.md` (drive-loop paragraphs)
- `CHANGELOG.md`
- `scripts/pass-context.sh` (read for the marker contract)
- `tests/acceptance/fixture.py` (REMOVED_VARS)
- callers of `drive-loop.sh` (`bot/run.py`, `scripts/control.py`; neither branches on exit 2)

Per the review instructions, I ran no acceptance tests. I judged the tests by reading them and against the implementer's mutation record, which covers every row and assertion. REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied; no REPO.md field change, so no migration is needed.
