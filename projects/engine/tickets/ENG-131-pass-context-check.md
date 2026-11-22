# ENG-131: Add pass-context.sh and the manager's context-cap checkpoints

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents (`commands/manage.md`, `commands/upgrade.md`, `commands/init.md` gain the checkpoint rule, the `context cap` terminal condition, and the two allow rules; every statement of a drive pass's terminal conditions and of the base rule group must agree); Merging stays gated (`scripts/**` matches the new `scripts/pass-context.sh` and `scripts/allow.sh`; neither adds a PR open, un-draft, or merge step); Plugin paths stay portable (the `commands/manage.md` calls name the script only as `${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh`)
- **Unverified assumptions**: the `claude -p --output-format stream-json` stream file is written one event per line while the pass runs, so a check run from inside the pass sees the current turn (seen in real `~/.local/state/code-factory/drive-*.out` files; the tests use a fixture file); a top-level assistant event carries `parent_tool_use_id` as JSON `null` and a sub-agent's event carries a tool-use id string, and its `message.usage` holds `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens` (seen in `drive-81c9f98dadbd36f9.out`; the tests use fixture events); the Bash tool inherits the session env, so the manager's call sees `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` (already relied on for `CODE_FACTORY_DRIVE_PASS`); a `Bash(bash <path>/pass-context.sh *)` allow rule matches the call `bash <path>/pass-context.sh check <unit>` in a headless pass (the same rule form as the existing base-group rules)
- **LOC estimate**: 135 (`scripts/pass-context.sh` about 85: usage header with the unit table, argument, unit, and env checks, python heredoc that reads the stream and writes the marker; `scripts/allow.sh` 4; `commands/manage.md` about 35; `commands/upgrade.md` about 6; `commands/init.md` 1; `docs/guide.md` 1; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: MILESTONES.md M3.1 (the cap check and the manager's clean end); design/M3.md C3, C6 (Terminal condition `context cap`), Behavior rules "manager cap checkpoint" rows; plan M3 outline A, design questions 1 and 2 (proposed answers adopted); spec-gate report `reports/ENG-131-spec-gate-2.md` (checkpoint decision moved into the script); GitHub issue #153

## Context

A drive-loop pass's context grows with every gate it runs, and nothing bounds it. This ticket adds the cooperative half of the cap: `scripts/pass-context.sh check <unit>` reads the live pass stream against the cap the loop exports, accepting only the checkpoint units in a fixed table in the script, so a check named for a point where ending the pass is unsafe (mid Batch gate, after a push or merge before its routing) can never end it; the manager runs it before each new unit of work in a drive-loop session and, on exit 3, launches nothing more and ends the pass cleanly through the Final summary order with `ended <HH:MM> context cap`, leaving rows in their statuses for the next pass. Until the loop exports `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` (ENG-133 changes `scripts/drive-loop.sh`), every valid check prints `off`, so this merges safely first.

## Scope

1. **`scripts/pass-context.sh`** (new; shape of the exemplar `scripts/discovery.sh`: usage header stating the contract, `set -euo pipefail`, python heredoc). One subcommand, `check <unit>`, with the unit as its one argument and the other inputs from env only (design C2 names, used as fixed constants here). The `<unit>` argument extends design C3's `check` (spec-gate report 2): it carries the checkpoint decision into code a test covers.
   - **Unit table**: a fixed set of names in the script, each stated in the header with the point where the manager runs it. The units, from the design's "manager cap checkpoint" where row (names are the implementer's):
     - a foreground launch group of Mode `run` steps 1 to 4 (one check per group, also when the group carries a Batch gate's first launch);
     - a Batch gate's first launch, when it launches on its own;
     - a milestone stage's agent launch (designer, planner);
     - a ticket-stage launch group (the standalone and docs ticket stage, and a milestone's tickets stage);
     - a discovery scanner group;
     - a debug pipeline's debugger launch (the ticket launch after its CONFIRMED is that return's routing, so no check);
     - a babysitter agent launch in Mode `babysit`, after `ci-wait.sh` returned.
   - **Never a unit** (the header names these as rejected, and the script has no name for them): between the agents of one Batch gate (simplify, suite, tech-lead, and the push, babysitting start, Auto-merge, and Rebases run-through that follows); a Rebases step (every Rebases call at the base routes a tech-lead update push, a babysitter FIXED, or an Auto-merge exit 0, so a check there would end the pass after a push or merge with its open PRs not yet rebased; this replaces the design's "rebase launch" and design question 1's Rebases checkpoint, which the design's own "never" row rules out now that `rebase.sh` runs on those three paths); between an owner question's research and its filing; between an agent's return and its routing.
   - `CODE_FACTORY_DRIVE_STREAM`: absolute path of the pass's stream file.
   - `CODE_FACTORY_DRIVE_CONTEXT_CAP`: the cap in tokens, `0` off.
   - **Context** of an event: `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` from `message.usage` of an event whose `type` is `assistant` and whose `parent_tool_use_id` is null; an absent usage field counts as 0. Output tokens do not count. The tokens the check compares are those of the **last** such event in the file, not the largest and not a sub-agent event (one whose `parent_tool_use_id` is set).
   - A line that does not parse as a JSON object (a line cut mid-write while the pass writes the file, a JSON array or scalar, an empty line) is skipped, and the check uses the last complete top-level assistant event before or after it (design question 2).
   - Cases, in this precedence (design C3, plus the unit):
     - no argument, a first argument other than `check`, `check` with no unit, a unit not in the table, or extra arguments: usage on stderr, exit 2. The env is not read, the stream is not read, and no marker is written, whatever the env holds.
     - `CODE_FACTORY_DRIVE_CONTEXT_CAP` set and non-empty but not a non-negative integer: usage on stderr, exit 2, whatever the stream variable holds.
     - either variable unset or empty, or the cap is `0`: stdout `off`, exit 0. The stream file is not read and no marker is written.
     - the stream file is missing or unreadable: a stderr message naming the path, no stdout, exit 1.
     - tokens below the cap (no top-level assistant event: tokens `0`): stdout `ok <tokens> <cap>`, exit 0, marker untouched.
     - tokens at or above the cap: stdout `over <tokens> <cap>`, exit 3. It also overwrites the cap marker `<CODE_FACTORY_DRIVE_STREAM>.cap` with `<tokens> <cap>\n`. When the marker cannot be written, a stderr message follows the stdout line and the exit stays 3.
   - Each stdout form is one line. The header lists the argument, the unit table and the rejected points, the inputs, the four stdout forms, every exit code with its meaning, and the marker path and content.
   - Callers per exit: the manager (item 3) continues on 0, ends the pass on 3, and continues with one `issue:` line per pass on 1, 2, or a denied call. `drive-loop.sh` reads only the marker, never the exit code (ENG-133).
2. **Allow rules** (design C3, C5 allow rules; plan outline A carries both so the two rules land in one edit of the same array lines):
   - `scripts/allow.sh`: add `Bash(bash $scripts/pass-context.sh *)` and `Bash(python3 $scripts/drive-cost.py *)` to the base `rules` array (no flag), and name both scripts in the header's "Always allowed" list. A rule for `drive-cost.py`, which ENG-134 adds, is inert until then.
   - `commands/upgrade.md` Permissions check: both scripts join the always-looked-up list and the list of rules that need no flag. "What each missing rule costs" gains the `pass-context.sh` clause: without it every cap check in a drive pass is denied, the pass logs an `issue:` and runs past the cap. The `drive-cost.py` cost clause belongs to the ticket that adds the retro's call to it.
   - `commands/init.md` Permissions: the base-group bullet names both scripts.
   - A headless pass needs only the base group for the manager's call; no flag changes.
3. **`commands/manage.md`** (design Behavior rules "manager cap checkpoint" rows, C6 Terminal condition):
   - **Files**, the drive-pass paragraph (or a paragraph beside it): in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) only, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check <unit>` before starting each unit of item 1's table, with that unit's name. Every call in the file names its unit literally (no placeholder), one per unit, so the item 5 prompt-call test can run each; the paragraph says where each runs (matching the script header) and that a check is never run at the rejected points of item 1. Each call is written with no env, `timeout`, or variable prefix in front of `bash` (`tests/acceptance/test_allow_coverage.py` flags a prefixed call), and is not run outside a drive-loop session. The rule is stated once here; the pipeline files that run those stages are not edited, and nothing in them may contradict it.
   - The same paragraph states the action per exit: 0 continue; 3 launch nothing more, log `cap: context <tokens> of <cap>` in the run log, then end through the Final summary order with the terminal condition `context cap`, every row keeping its current status for the next pass to resume; 1, 2, or a denied call: continue, logging one `issue:` line per pass that names the exit or the denial.
   - **Mode `drive`, Terminal conditions**: add **Context cap**: the pass ended at a checkpoint over the cap; `ended <HH:MM> context cap`; it is not a human-stop and files no handoff of its own (other Needs you items of the pass still follow Handoffs). Keep it distinct from the rework **cap hit** in Human-stop (Cap section).
   - **Run log**: name the `cap:` line among the logged events.
   - Fix any other statement in `commands/`, `agents/`, `pipelines/`, `references/` that lists every way a drive pass ends and becomes incomplete with the new condition (the search at writing found only manage.md's Terminal conditions list).
4. **`docs/guide.md`**: the flow table's `LOOP` row lists the scripts a loop pass uses (`lock.sh`, `next.sh`); add `pass-context.sh`. The drive-loop paragraph's description of when a loop pass ends is left to ENG-133 (until then no pass can hit the cap).
5. **Tests**:
   - `tests/acceptance/test_pass_context.py` (new; `ScratchCase`, exemplar `tests/acceptance/test_lock.py`): one table over the item 1 cases, run as a subprocess with the argument and env set per row on fixture stream files that hold top-level and sub-agent usage events. Fixture events follow the design's Layouts sample. The unit rows run every table unit and rejected names against an over-cap stream with the env set.
   - A prompt-call test (in the new `test_pass_context.py`, for the new script; reusing the call collector in `tests/acceptance/test_allow_coverage.py`): it collects every `pass-context.sh` call in `commands/`, `agents/`, `pipelines/`, `references/`, first asserts at least one exists, then runs each with the arguments it is written with and both env variables unset, and requires `off` and exit 0. It checks that each call is one the script accepts, not prompt wording.
   - `tests/acceptance/fixture.py` `REMOVED_VARS` gains `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP`, so a test run from inside a drive pass that exports them does not leak them into the unset rows.
   - Existing tests: the search for `allow.sh` and its rule lists found tests that assert one rule is present (`test_checkout.py` `InstallDocsTest`, `test_simplify_proof.py` `SimplifyProofAllowTest`, examples) and `test_allow_coverage.py`, which checks every prompt call against the printed rules; none pins the whole rule list or a rule count. Any test that pins the base group's whole rule set gets the two new rules; every other test keeps its assertions.
6. **`CHANGELOG.md`** `## Unreleased`: one entry.

Overlap with tickets in flight (rebase onto whichever merges first; no dependency, since none changes what this ticket's lines decide):
- ENG-128 (`needs_review`): `commands/manage.md` Mode `drive` Handoffs (next to Terminal conditions) and Question board, `docs/guide.md`, `CHANGELOG.md`.
- ENG-129 (`needs_review`) and ENG-130 (`needs_spec`): `CHANGELOG.md` only.
- ENG-133 (`draft`, depends on this ticket): its stub runs `pass-context.sh check`, which now needs a unit argument; that ticket's stub call passes one of this ticket's unit names.

**Out of scope:** `scripts/drive-loop.sh` (exporting the two env vars, removing and reading the marker, the `cap:` and cap `issue:` drive-log lines, the `context=` field, cap validation and its default; ENG-133); what a loop-start `discover` session (not a `drive` pass, no run log) does on exit 3 (ENG-135); `scripts/drive-cost.py` and the retro's call to it (ENG-134); a `REPO.md` field for the cap; killing a session at the cap; checks in the Open-PR pass (it launches no agent and runs no gate); a migration (no `REPO.md` field, state file format, or state dir layout changes).

## Diagrams

The change adds a terminal condition and checkpoints to the manager's drive pass (a core control loop) and crosses scripts and commands.

```mermaid
flowchart TD
  subgraph read
    L[drive-loop.sh, ENG-133] -->|"env: CODE_FACTORY_DRIVE_STREAM, CODE_FACTORY_DRIVE_CONTEXT_CAP"| M[manager, drive pass]
    M -->|"before each table unit: pass-context.sh check unit"| P[pass-context.sh]
    S[(stream file, written live)] -->|last top-level assistant usage| P
  end
  subgraph act
    P -->|"unit not in table: exit 2"| I
    P -->|"exit 0: off / ok"| U[launch the unit]
    P -->|"exit 1, 2, denied"| I[log one issue: per pass, launch the unit]
    P -->|"exit 3: over"| E[launch nothing more]
  end
  subgraph record
    P -->|"over: write tokens cap"| K[(stream.cap marker)]
    E -->|"cap: context tokens of cap"| R[(run log)]
    E --> F[Final summary order: ended HH:MM context cap, commit, release]
    K -->|read after the pass, ENG-133| L
  end
```

## Acceptance criteria

- [ ] `test_pass_context.py` covers each case of Scope item 1 with its stdout, stderr presence, and exit code: usage errors (no argument, another subcommand, `check` with no unit, extra arguments) exit 2; an invalid non-empty cap exits 2 also with the stream variable unset; each variable unset, each empty, and cap `0` print `off` with exit 0 and read no stream file (a row with a missing stream path still prints `off`); a missing stream file exits 1 with no stdout. (respec 1)
- [ ] (respec 1) Every unit in the script's table, with an over-cap stream and the env set, prints `over` and exits 3; a name not in the table, including names for the rejected points of Scope item 1 (a point inside a Batch gate, a Rebases step), exits 2 with usage, prints no `over` line, and leaves an existing marker unchanged, with the same over-cap stream and env. A test fails if the script accepts any unit name (the rejected alternative: no table), or reads the env or stream before rejecting the unit.
- [ ] (respec 1) The prompt-call test runs every `pass-context.sh` call in `commands/`, `agents/`, `pipelines/`, `references/` as written, with both env variables unset, and each prints `off` with exit 0; it first asserts at least one call exists. A test fails if a prompt call names a unit the script rejects, or writes a placeholder instead of a unit.
- [ ] The boundary rows use the design's samples: cap `120000` with last top-level tokens `119999` prints `ok 119999 120000`, and with `120000` prints `over 120000 120000` and exits 3. A test fails if the comparison is strict at the cap.
- [ ] Only the last top-level assistant event counts: a stream where an earlier top-level event and a later sub-agent event are each over the cap, but the last top-level event is under it, prints `ok` with that last event's tokens. A test fails if the check takes the peak, or counts a sub-agent event.
- [ ] Context is the sum of the three input fields with an absent field as 0: a row whose last top-level event lacks one field and carries output tokens prints the sum of the other two. A test fails if a field is dropped from the sum or output tokens are added.
- [ ] A stream with no top-level assistant event prints `ok 0 <cap>`.
- [ ] A stream whose last line is a cut-off JSON object, and one with a non-object JSON line after the last top-level event, still report that event's tokens with exit 0 or 3 per the cap; a test fails if the script exits non-zero on the bad line or ignores the events before it.
- [ ] On `over`, the marker `<stream>.cap` holds exactly `<tokens> <cap>` and a newline, replacing a marker with other content written before the run; on `ok` and `off` an existing marker is left unchanged. When the marker path cannot be written (it is a directory), the script still prints the `over` line, writes a stderr message, and exits 3.
- [ ] `allow.sh` with no flag prints and writes `Bash(bash <plugin>/scripts/pass-context.sh *)` and `Bash(python3 <plugin>/scripts/drive-cost.py *)`; a test asserts both in the base group.
- [ ] `tests/acceptance/test_allow_coverage.py` passes with the new `commands/manage.md` calls, which are unprefixed and covered by the base rule. (respec 1)
- [ ] `commands/manage.md` states, once, the checkpoint rule of Scope item 3 (a call per table unit, where each runs, the rejected points, the action per exit) gated on `CODE_FACTORY_DRIVE_PASS=1`, and lists `context cap` among Mode `drive` Terminal conditions as not a human-stop. Review also reads each call's placement against the script header's unit table, and every statement in `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` of how a drive pass ends and of the base allow group against it; the unit table and prompt-call tests above are what a broken checkpoint fails. (respec 1)
- [ ] `commands/upgrade.md` and `commands/init.md` name both scripts wherever they list the base group's scripts, and `docs/guide.md`'s `LOOP` row names `pass-context.sh`.
- [ ] `tests/acceptance/fixture.py` strips both env names, so the unset rows pass when the suite runs with them exported.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the checkpoint placement and the "never" points lived only in `commands/manage.md` prose with a review-only criterion (spec-gate report 2, untested hotspot).
- Changed: `check` takes a unit argument checked against a fixed unit table in the script (any other name exits 2 before the env or stream is read, so a rejected point can never end the pass); a prompt-call test runs every manage.md call against the script; the Rebases checkpoint is dropped, since every Rebases call now routes a push, FIXED, or merge; ENG-123 left the overlap list (integrated) and ENG-133's stub call is named.
- No branch work exists yet.

## Rework 1 - 2026-11-22 (review)

Gate bounced: review (report reports/ENG-131-review-6.md, tip 701014947d27406d61deb3c60c1f5c2044580996). No earlier gate had passed it.

### Findings
- `tests/acceptance/test_pass_context.py:63-92`: the tests that claim the script rejects a bad argument or unit before reading the env or the stream run every row with the env set and an over-cap stream present, so no assertion tells which happens first. Moving the `case $2` block (`scripts/pass-context.sh:42-45`) below the `off` block (lines 49-53) survives all current rows.

### Required fixes
- [x] Run the rejected unit names and the argument-error forms under three env setups: both variables unset; cap `0` with an over-cap stream; cap `120000` with a stream path that does not exist. Each expects exit 2 and no stdout.
- [x] Confirm by mutation that moving the unit check below the `off` block, and moving the stream read before the unit check, each fail a row.
