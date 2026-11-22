# ENG-131: Add pass-context.sh and the manager's context-cap checkpoints

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents (`commands/manage.md`, `commands/upgrade.md`, `commands/init.md` gain the checkpoint rule, the `context cap` terminal condition, and the two allow rules; every statement of a drive pass's terminal conditions and of the base rule group must agree); Merging stays gated (`scripts/**` matches the new `scripts/pass-context.sh` and `scripts/allow.sh`; neither adds a PR open, un-draft, or merge step); Plugin paths stay portable (the `commands/manage.md` call names the script only as `${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh`)
- **Unverified assumptions**: the `claude -p --output-format stream-json` stream file is written one event per line while the pass runs, so a check run from inside the pass sees the current turn (seen in real `~/.local/state/code-factory/drive-*.out` files; the tests use a fixture file); a top-level assistant event carries `parent_tool_use_id` as JSON `null` and a sub-agent's event carries a tool-use id string, and its `message.usage` holds `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens` (seen in `drive-81c9f98dadbd36f9.out`; the tests use fixture events); the Bash tool inherits the session env, so the manager's call sees `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` (already relied on for `CODE_FACTORY_DRIVE_PASS`); a `Bash(bash <path>/pass-context.sh *)` allow rule matches the call `bash <path>/pass-context.sh check` in a headless pass (the same rule form as the existing base-group rules)
- **LOC estimate**: 120 (`scripts/pass-context.sh` about 70: usage header, env and argument checks, python heredoc that reads the stream and writes the marker; `scripts/allow.sh` 4; `commands/manage.md` about 35; `commands/upgrade.md` about 6; `commands/init.md` 1; `docs/guide.md` 1; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: MILESTONES.md M3.1 (the cap check and the manager's clean end); design/M3.md C3, C6 (Terminal condition `context cap`), Behavior rules "manager cap checkpoint" rows; plan M3 outline A, design questions 1 and 2 (proposed answers adopted); GitHub issue #153

## Context

A drive-loop pass's context grows with every gate it runs, and nothing bounds it. This ticket adds the cooperative half of the cap: `scripts/pass-context.sh check` reads the live pass stream against the cap the loop exports, and the manager runs it before each new unit of work in a drive-loop session and, when the pass is over the cap, launches nothing more and ends the pass cleanly through the Final summary order with `ended <HH:MM> context cap`, leaving rows in their statuses for the next pass. Until the loop exports `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP` (a later M3 ticket changes `scripts/drive-loop.sh`), every check prints `off`, so this merges safely first.

## Scope

1. **`scripts/pass-context.sh`** (new; shape of the exemplar `scripts/discovery.sh`: usage header stating the contract, `set -euo pipefail`, python heredoc). One subcommand, `check`, with inputs from env only (design C2 names, used as fixed constants here):
   - `CODE_FACTORY_DRIVE_STREAM`: absolute path of the pass's stream file.
   - `CODE_FACTORY_DRIVE_CONTEXT_CAP`: the cap in tokens, `0` off.
   - **Context** of an event: `input_tokens + cache_creation_input_tokens + cache_read_input_tokens` from `message.usage` of an event whose `type` is `assistant` and whose `parent_tool_use_id` is null; an absent usage field counts as 0. Output tokens do not count. The tokens the check compares are those of the **last** such event in the file, not the largest and not a sub-agent event (one whose `parent_tool_use_id` is set).
   - A line that does not parse as a JSON object (a line cut mid-write while the pass writes the file, a JSON array or scalar, an empty line) is skipped, and the check uses the last complete top-level assistant event before or after it (design question 2).
   - Cases, in this precedence (design C3):
     - no argument, an argument other than `check`, or extra arguments: usage on stderr, exit 2.
     - `CODE_FACTORY_DRIVE_CONTEXT_CAP` set and non-empty but not a non-negative integer: usage on stderr, exit 2, whatever the stream variable holds.
     - either variable unset or empty, or the cap is `0`: stdout `off`, exit 0. The stream file is not read and no marker is written.
     - the stream file is missing or unreadable: a stderr message naming the path, no stdout, exit 1.
     - tokens below the cap (no top-level assistant event: tokens `0`): stdout `ok <tokens> <cap>`, exit 0, marker untouched.
     - tokens at or above the cap: stdout `over <tokens> <cap>`, exit 3. It also overwrites the cap marker `<CODE_FACTORY_DRIVE_STREAM>.cap` with `<tokens> <cap>\n`. When the marker cannot be written, a stderr message follows the stdout line and the exit stays 3.
   - Each stdout form is one line. The header lists the inputs, the four stdout forms, every exit code with its meaning, and the marker path and content.
   - Callers per exit: the manager (item 3) continues on 0, ends the pass on 3, and continues with one `issue:` line per pass on 1, 2, or a denied call. `drive-loop.sh` reads only the marker, never the exit code (a later M3 ticket).
2. **Allow rules** (design C3, C5 allow rules; plan outline A carries both so the two rules land in one edit of the same array lines):
   - `scripts/allow.sh`: add `Bash(bash $scripts/pass-context.sh *)` and `Bash(python3 $scripts/drive-cost.py *)` to the base `rules` array (no flag), and name both scripts in the header's "Always allowed" list. A rule for `drive-cost.py`, which a later M3 ticket adds, is inert until then.
   - `commands/upgrade.md` Permissions check: both scripts join the always-looked-up list and the list of rules that need no flag. "What each missing rule costs" gains the `pass-context.sh` clause: without it every cap check in a drive pass is denied, the pass logs an `issue:` and runs past the cap. The `drive-cost.py` cost clause belongs to the ticket that adds the retro's call to it.
   - `commands/init.md` Permissions: the base-group bullet names both scripts.
   - A headless pass needs only the base group for the manager's call; no flag changes.
3. **`commands/manage.md`** (design Behavior rules "manager cap checkpoint" rows, C6 Terminal condition):
   - **Files**, the drive-pass paragraph (or a paragraph beside it): in a drive-loop session (`CODE_FACTORY_DRIVE_PASS=1`) only, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pass-context.sh" check` before starting each new unit of work. The call is written with no env, `timeout`, or variable prefix in front of `bash` (`tests/acceptance/test_allow_coverage.py` flags a prefixed call), and is not run outside a drive-loop session. The units, from the design: a gate's launch group in Mode `run` steps 1 to 4; a Batch gate, before its first launch; a milestone stage's agent launch; a ticket-stage group; a discovery scanner group; a debug launch; a babysitter launch; and a Rebases step, once before its first call (the `rebase.sh` script or the rebase agent launch, whichever the Rebases section at the base runs first), with no check between that script and the conflict agent it launches, which are one unit (design question 1). Never: between the agents of one Batch gate (simplify, suite, tech-lead, and the auto-merge and Rebases run-through that follows the push, all one unit), between an owner question's research and its filing, or between an agent's return and its routing. The rule is stated once here; the pipeline files that run those stages are not edited, and nothing in them may contradict it.
   - The same paragraph states the action per exit: 0 continue; 3 launch nothing more, log `cap: context <tokens> of <cap>` in the run log, then end through the Final summary order with the terminal condition `context cap`, every row keeping its current status for the next pass to resume; 1, 2, or a denied call: continue, logging one `issue:` line per pass that names the exit or the denial.
   - **Mode `drive`, Terminal conditions**: add **Context cap**: the pass ended at a checkpoint over the cap; `ended <HH:MM> context cap`; it is not a human-stop and files no handoff of its own (other Needs you items of the pass still follow Handoffs). Keep it distinct from the rework **cap hit** in Human-stop (Cap section).
   - **Run log**: name the `cap:` line among the logged events.
   - Fix any other statement in `commands/`, `agents/`, `pipelines/`, `references/` that lists every way a drive pass ends and becomes incomplete with the new condition (the search at writing found only manage.md's Terminal conditions list).
4. **`docs/guide.md`**: the flow table's `LOOP` row lists the scripts a loop pass uses (`lock.sh`, `next.sh`); add `pass-context.sh`. The drive-loop paragraph's description of when a loop pass ends is left to the M3 ticket that makes the loop export the cap (until then no pass can hit it).
5. **Tests**:
   - `tests/acceptance/test_pass_context.py` (new; `ScratchCase`, exemplar `tests/acceptance/test_lock.py`): one table over the item 1 cases, run as a subprocess with the env set per row on fixture stream files that hold top-level and sub-agent usage events. Fixture events follow the design's Layouts sample.
   - `tests/acceptance/fixture.py` `REMOVED_VARS` gains `CODE_FACTORY_DRIVE_STREAM` and `CODE_FACTORY_DRIVE_CONTEXT_CAP`, so a test run from inside a drive pass that exports them does not leak them into the unset rows (the plan lists this under the later drive-loop ticket; it lands here because this ticket's tests need it first).
   - Existing tests: the search for `allow.sh` and its rule lists found tests that assert one rule is present (`test_checkout.py` `InstallDocsTest`, `test_simplify_proof.py` `SimplifyProofAllowTest`, examples) and `test_allow_coverage.py`, which checks every prompt call against the printed rules; none pins the whole rule list or a rule count. Any test that pins the base group's whole rule set gets the two new rules; every other test keeps its assertions.
6. **`CHANGELOG.md`** `## Unreleased`: one entry.

Overlap with tickets in flight (rebase onto whichever merges first; no dependency, since none changes what this ticket's lines decide):
- ENG-123 (`in_progress`): `scripts/allow.sh` (header and the `--with-prs` rules), `commands/upgrade.md` Permissions check (the same lookup list, flag rule, and costs sentences), `commands/init.md` Permissions, `commands/manage.md` Rebases (the step the Rebases checkpoint names), `docs/guide.md` flow table (`PR` row), `CHANGELOG.md`.
- ENG-128 (`in_progress`): `commands/manage.md` Mode `drive` Handoffs (next to Terminal conditions) and Question board, `docs/guide.md`, `CHANGELOG.md`.
- ENG-129 (`in_progress`) and ENG-130 (`needs_spec`): `CHANGELOG.md` only.

**Out of scope:** `scripts/drive-loop.sh` (exporting the two env vars, removing and reading the marker, the `cap:` and cap `issue:` drive-log lines, the `context=` field, cap validation and its default; a later M3 ticket); what a loop-start `discover` session (not a `drive` pass, no run log) does on exit 3 (the M3 ticket that adds that session); `scripts/drive-cost.py` and the retro's call to it; a `REPO.md` field for the cap; killing a session at the cap; a migration (no `REPO.md` field, state file format, or state dir layout changes).

## Diagrams

The change adds a terminal condition and checkpoints to the manager's drive pass (a core control loop) and crosses scripts and commands.

```mermaid
flowchart TD
  subgraph read
    L[drive-loop.sh, later ticket] -->|"env: CODE_FACTORY_DRIVE_STREAM, CODE_FACTORY_DRIVE_CONTEXT_CAP"| M[manager, drive pass]
    M -->|"before each new unit of work: pass-context.sh check"| P[pass-context.sh]
    S[(stream file, written live)] -->|last top-level assistant usage| P
  end
  subgraph act
    P -->|"exit 0: off / ok"| U[launch the unit]
    P -->|"exit 1, 2, denied"| I[log one issue: per pass, launch the unit]
    P -->|"exit 3: over"| E[launch nothing more]
  end
  subgraph record
    P -->|"over: write tokens cap"| K[(stream.cap marker)]
    E -->|"cap: context tokens of cap"| R[(run log)]
    E --> F[Final summary order: ended HH:MM context cap, commit, release]
    K -->|read after the pass, later ticket| L
  end
```

## Acceptance criteria

- [ ] `test_pass_context.py` covers each case of Scope item 1 with its stdout, stderr presence, and exit code: usage errors (no argument, another argument) exit 2; an invalid non-empty cap exits 2 also with the stream variable unset; each variable unset, each empty, and cap `0` print `off` with exit 0 and read no stream file (a row with a missing stream path still prints `off`); a missing stream file exits 1 with no stdout.
- [ ] The boundary rows use the design's samples: cap `120000` with last top-level tokens `119999` prints `ok 119999 120000`, and with `120000` prints `over 120000 120000` and exits 3. A test fails if the comparison is strict at the cap.
- [ ] Only the last top-level assistant event counts: a stream where an earlier top-level event and a later sub-agent event are each over the cap, but the last top-level event is under it, prints `ok` with that last event's tokens. A test fails if the check takes the peak, or counts a sub-agent event.
- [ ] Context is the sum of the three input fields with an absent field as 0: a row whose last top-level event lacks one field and carries output tokens prints the sum of the other two. A test fails if a field is dropped from the sum or output tokens are added.
- [ ] A stream with no top-level assistant event prints `ok 0 <cap>`.
- [ ] A stream whose last line is a cut-off JSON object, and one with a non-object JSON line after the last top-level event, still report that event's tokens with exit 0 or 3 per the cap; a test fails if the script exits non-zero on the bad line or ignores the events before it.
- [ ] On `over`, the marker `<stream>.cap` holds exactly `<tokens> <cap>` and a newline, replacing a marker with other content written before the run; on `ok` and `off` an existing marker is left unchanged. When the marker path cannot be written (it is a directory), the script still prints the `over` line, writes a stderr message, and exits 3.
- [ ] `allow.sh` with no flag prints and writes `Bash(bash <plugin>/scripts/pass-context.sh *)` and `Bash(python3 <plugin>/scripts/drive-cost.py *)`; a test asserts both in the base group.
- [ ] `tests/acceptance/test_allow_coverage.py` passes with the new `commands/manage.md` call, which is unprefixed and covered by the base rule.
- [ ] `commands/manage.md` states, once, the checkpoint rule of Scope item 3 (where, never, the action per exit) gated on `CODE_FACTORY_DRIVE_PASS=1`, and lists `context cap` among Mode `drive` Terminal conditions as not a human-stop; review checks every statement in `commands/`, `agents/`, `pipelines/`, `references/`, and `docs/` of how a drive pass ends and of the base allow group agrees with it, including the Rebases checkpoint against whichever Rebases text the base holds.
- [ ] `commands/upgrade.md` and `commands/init.md` name both scripts wherever they list the base group's scripts, and `docs/guide.md`'s `LOOP` row names `pass-context.sh`.
- [ ] `tests/acceptance/fixture.py` strips both env names, so the unset rows pass when the suite runs with them exported.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
