# ENG-122: A drive pass launches every agent in the foreground and the loop flags a pass that leaves one running

- **Type**: Bug
- **Component**: commands
- **Milestone**: none
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents (`commands/manage.md`, `pipelines/standalone.md`, `pipelines/docs.md` state the agent launch rule; the rule must read the same in each); Merging stays gated (`scripts/**` matches `scripts/drive-loop.sh`; the change adds no PR open, un-draft, or merge step)
- **Unverified assumptions**: a `claude -p --output-format stream-json --verbose` stream shows a background agent launch as an assistant `tool_use` block of the agent-launch tool whose `input.run_in_background` is true, its completion as a later `task-notification` whose `<tool-use-id>` tag carries the launch's `tool_use_id` inside the text content of a user message (a JSON-escaped string, not a JSON field of its own, so the check finds the id in that text), that a notification may fire more than once for one id (each time the agent stops), and the final `result` event after the pass's last turn; the drive-loop test fakes that stream, so the implementer confirms the shape against a real pass stream (one is kept in `$XDG_STATE_HOME/code-factory/drive-<key>.out` after any pass) and records what it found. Found (implementer, against `~/.local/state/code-factory/drive-81c9f98dadbd36f9.out`, a live pass with 9 background launches): launches match (`type: assistant`, `parent_tool_use_id: null`, `tool_use` `name: "Agent"`, `input.run_in_background: true`, `input.description`); completion appeared as a top-level `{"type": "system", "subtype": "task_notification", "tool_use_id": ..., "status": "completed"}` event, and no top-level user-message `<task-notification>` text appeared in that stream (that text form is what session transcripts under `~/.claude/projects` hold); the stream also carries subagents' own messages with `parent_tool_use_id` set to the launching call, and `task_notification` events for background shell commands. The check accepts either completion form, matched by id, and counts only top-level launches; the test fakes both forms
- **LOC estimate**: 80 (`scripts/drive-loop.sh` one stream check beside `summarize` with id matching, plus its log line, `changed` handling before the skip branch, and header comment, about 50; `commands/manage.md` rule paragraph about 15; `docs/guide.md` and `CHANGELOG.md` prose)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #179; discovery report `discovery/standalone-2026-11-21-12.md` item 2 (discovery standalone 2026-11-21)

## Context

In a drive pass (`CODE_FACTORY_DRIVE_PASS=1`) `claude -p` ends the session when the manager's turn ends, and kills a still-running background agent about 10 minutes later, so its paid work is lost and a later pass relaunches it. `commands/manage.md` (Subagents paragraph, "In a drive pass ...") says both "Launch an agent in the foreground when no other agent is running" and "Never end the pass's turn while one is still running: wait for each background agent's result first"; the first sentence sends every agent launched beside another one to the background, and the second names nothing the manager can check, and any text reply (a summary after handling one result) ends the turn. This is the regression of #17 and has cost about $11 of lost agent work across several passes. The loop never looks at what the pass left running, so nothing catches it.

Docs: `docs/guide.md` Answering questions from Discord (the `driveOnAnswer` paragraph on `scripts/drive-loop.sh`; it says what a pass and its log record and says nothing of agent launching, so it matches the intended behavior except for the unfinished-agent line this fix adds)

### Cause

Rule prose in `commands/manage.md` that invites background launches in a drive pass, plus no check in `scripts/drive-loop.sh` (the stream is parsed only by `summarize` for status and cost). The existing tests (`tests/acceptance/test_drive_loop.py`) fake the pass with a stub that never launches an agent, so no gate sees it.

## Scope

- `commands/manage.md`, the paragraph that begins "In a drive pass": replace the "foreground when no other agent is running" rule with one the manager can follow: in a drive pass no agent is launched in the background; every agent is launched in the foreground, agents that may run in parallel together in one message, which returns when all of them have returned; a gate that becomes ready while a group runs waits for the next group. Keep the ticket stage's same-file exception and the statement that the pass's turn never ends while an agent runs. Other modes (interactive) keep launching agents as they do today. Statements of this rule elsewhere stay consistent: search `commands/`, `pipelines/`, `agents/`, and `references/` for the launch rule and for `background` and fix any that contradict it (examples to read: `pipelines/standalone.md` and `pipelines/docs.md` ticket stage exception, `pipelines/milestone.md` first-milestone discovery scanner "in the background", which runs in the interactive `manage <new slug>` first run and so stays unless it can run in a drive pass, the `ci-wait.sh` background shell wait in `commands/manage.md` babysit). The pass's background shell commands (`lock.sh --wait`, `ci-wait.sh`) are not agents; leave them unless they contradict the rule.
- `scripts/drive-loop.sh`: after each pass, check the pass's stream for an agent launched in the background that had not completed (no completion notification carrying its `tool_use_id`) by the pass's `result` event. Completion is matched to the launch by id, never by count or position, and a repeated notification for one id counts that launch once. When there is an unfinished one, append a line to the drive log that starts `issue:` and carries the unfinished count as a decimal number and, where the stream gives them, their descriptions; on an ok pass also treat the pass as `changed=yes` so the next pass runs at once and relaunches the work. A pass that launched only foreground agents, or whose background agents all completed, gets neither. A stream with no `result` event gets no line. Put the stream check beside `summarize` (a function over the stream file) so a test can drive it with a fake stream.
  - Loop interaction (the pass loop in `drive-loop.sh`, after `summarize` and the `fingerprint` comparison): the forced `changed=yes` is set before the `changed == no && forced == yes` skip branch, so an unfinished-agent pass with a `forced: yes` pick and no file movement neither counts toward `skipped` nor logs the skipped-pick line. A failed pass (status not ok: error, noplugin, usage limit) keeps today's path unchanged: the same usage-limit wait, `failed` count, rerun marker, retry, and stop as the same stream without the launch; the `issue:` line may still be logged for it. Repeated unfinished passes stay bounded by the existing `CODE_FACTORY_DRIVE_MAX` pass cap; the check adds no pass beyond it.
  - The script's header comment (it says the loop runs "until a pass changes nothing" and when a pass reruns) gains the unfinished-agent rerun.
- Tests: `tests/acceptance/test_drive_loop.py` gains cases on its existing `STUB` steps and table style (a step key that makes the stub print agent `tool_use` and `task-notification` lines before its `result` line): the detection cases and the loop-interaction cases in the criteria below. Existing cases keep their assertions.
- `docs/guide.md`: the drive-loop paragraph that lists what the pass log records; add that a pass ending with a background agent unfinished is logged and re-run. Grep `docs/guide.md` and `README.md` for statements about drive passes and agent launching and fix any the change makes untrue.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** reading subagent meta files under `~/.claude/projects` (path layout is not a contract); resuming or relaunching the killed agent inside the loop; interactive sessions; the `lock.sh`/`ci-wait.sh` shell waits; reordering the gate order.

## Diagrams

```mermaid
flowchart LR
  L[drive-loop.sh] -->|"claude -p drive once, stream-json"| P[manager pass]
  P -->|"foreground agent launches"| A[agents]
  P -->|"stream: tool_use run_in_background, task-notification, result"| L
  L -->|"issue: line, changed=yes"| G[drive log and next pass]
```

Pass loop in `drive-loop.sh` (core control loop), with the step this ticket adds:

```mermaid
flowchart TD
  subgraph read
    R1[next.sh pick, fingerprint before] --> R2[run pass, summarize stream]
    R2 --> R3[fingerprint after: changed yes or no]
    R3 --> R4["NEW: unfinished background agents in stream"]
  end
  subgraph act
    R4 -->|"unfinished > 0"| A0["NEW: log issue: line; ok pass sets changed=yes"]
    R4 -->|none| A1
    A0 --> A1{result ok?}
    A1 -->|"no (unchanged path)"| F[usage-limit wait, or retry once, or stop exit 1]
    A1 -->|yes| A2{"changed no and forced yes?"}
    A2 -->|yes| S[skipped+1: rerun, or stop exit 1 at 2]
    A2 -->|no| A3{changed?}
    A3 -->|yes| N[next pass, until the CODE_FACTORY_DRIVE_MAX cap]
    A3 -->|no| E[end, or rerun on queued answer]
  end
  subgraph record
    A1 -.-> L[pass line in drive log]
  end
```

## Acceptance criteria

- [ ] In a drive pass, `commands/manage.md` states that no agent is launched in the background and that agents which run in parallel launch together in one message; it no longer says to launch in the foreground only "when no other agent is running". No agent, command, or pipeline file states a launch rule that contradicts it (checked by reading, since wording is not tested).
- [ ] (respec 1) An ok pass whose stream launched an agent in the background that has no completion notification before the `result` event gets an `issue:` line in the drive log and `changed=yes` even when no state file moved; a test fails if the check is absent or only logs without setting `changed`.
- [ ] A pass whose stream shows only foreground agent launches, and a pass whose background agent's completion notification precedes the `result` event, get neither the line nor the forced `changed=yes`; a test fails if a completed background agent is reported (a check that flags every background launch would fail it).
- [ ] (respec 1) With two background launches where only the second-launched one has a completion notification, the `issue:` line carries the count 1 and names the first launch, not the second; a test fails if completion is matched by count or position instead of by `tool_use_id`. A stream whose one completed launch has two notifications for its id gets no line.
- [ ] (respec 1) An ok pass with an unfinished background agent, a `forced: yes` next.sh pick, and no state file moved logs no skipped-pick line, and the next pass runs; a test in `tests/acceptance/test_drive_loop.py` fails if the forced `changed=yes` is applied after the skip branch (two such passes in a row would then stop the loop with exit 1).
- [ ] (respec 1) A failed pass (an error result, or no result) whose stream also launched an unfinished background agent gets the same retry, stop, exit status, and rerun-marker outcome as the same pass without the launch; a test fails if the check changes the failure path (for example, a second failed pass in a row still stops with exit 1).
- [ ] (respec 1) A loop where every pass leaves a background agent unfinished and moves no file stops at the `CODE_FACTORY_DRIVE_MAX` cap with exit 0 and the cap line in the log; a test fails if the check runs a pass past the cap.
- [ ] (respec 1) The `issue:` line carries the unfinished count as a decimal number; tests assert the count, not the wording.
- [ ] A stream with malformed lines or non-object JSON does not crash the check or change the pass's status and cost summary (the existing `summarize` behavior is unchanged).
- [ ] Pre-existing `tests/acceptance/test_drive_loop.py` cases keep their assertions; `commands.lint` and `commands.unit` pass.
- [ ] `docs/guide.md` describes the logged unfinished-agent line, and no doc statement about drive passes and agent launching is left untrue.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: Risk was `standard` though the change alters `changed` in the drive-loop pass loop (a core control loop), and no criterion covered how the forced `changed=yes` interacts with the forced-pick skip count, the failure path, and the pass cap, or pinned id-based completion matching.
- Changed: Risk is `high`; Scope states where the forced change sits (before the skip branch, ok passes only), that the failure path is unchanged, that the pass cap bounds repeats, id matching with repeated notifications, the count in the `issue:` line, and the script header comment; criteria added for each (respec 1); Unverified assumptions records the notification's nesting in user-message text; a control-loop diagram added.
- Branch work: none exists yet (no branch).
