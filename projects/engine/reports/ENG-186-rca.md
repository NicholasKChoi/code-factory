# ENG-186 root cause: a drive pass overshoots the context cap (166k vs 120k) across two batch gates without a cap stop

- **Status**: confirmed
- **Passes**: 1 of 6; board round trips 0 of 3
- **Debug branch**: none
- **Ticket**: tickets/ENG-186-enforce-context-cap-with-agent-hook.md

<!-- The debug loop's state (pipelines/debug.md). The debugger reads this file at the start of
     every pass and rewrites it at the end; nothing about the bug lives anywhere else. Owner
     attachments the bot saved are cited by path (reports/attachments/...). Never paste a secret,
     token, cookie, or user record here or into a diagnostic log line. -->

## Symptom

GitHub issue #241 (NicholasKChoi/code-factory): a drive pass ran past `CODE_FACTORY_DRIVE_CONTEXT_CAP` (166397 vs 120000) across two Batch gates with no `cap:` line and no stop. Filed by discovery standalone 2026-11-29 (discovery/standalone-2026-11-29-1.md). Related: issue #240 (background agents in a drive pass).

## Evidence

- Issue body (`gh issue view 241`); first step per discovery: read session 0da8c53c (transcript under ~/.claude/projects/-home-choin-git-code-factory/) and the drive log it belongs to.
- The transcript is in the schools project dir, not code-factory's: `~/.claude/projects/-home-choin-git-schools/0da8c53c-4d3a-47ea-ac99-8cbaf0404b45.jsonl`. It opens with `/code-factory:manage game-mvp drive once` (drive-loop.sh line 540, which sets `CODE_FACTORY_DRIVE_PASS=1`, `CODE_FACTORY_DRIVE_STREAM`, `CODE_FACTORY_DRIVE_CONTEXT_CAP`).
- The session made **zero** `pass-context.sh` calls. The string appears 4 times in the transcript, each in the injected manage.md text (the Context cap checkpoints section); no tool_use runs it. The manager never read `CODE_FACTORY_DRIVE_PASS` either (no `echo`/`printenv` of it).
- Top-level context (input + cache tokens, the same sum pass-context.sh and drive-loop's peak use) at each launch that is a listed checkpoint, with the turn's context just before it (UTC; the run log is UTC-8):
  - 21:58:39 implementer SCH-046 (gate), 120152 already over the cap
  - 22:06:53 implementer rework SCH-045 + review SCH-046 (gate), 128021
  - 22:11:35 implementer rework SCH-046 (gate), 132607
  - 22:13:01 review SCH-046 (gate), 134994; 22:13:54 acceptance-test SCH-046 (gate), 137340
  - 22:19:33 suite, first launch of the SCH-046 Batch gate on its own (batch-gate), 140771
  - 22:24:15 review SCH-045 (gate), 151344; 22:25:39 acceptance-test SCH-045 (gate), 153560
  - 22:33:23 simplify, first launch of the SCH-045 Batch gate (batch-gate), 156176
  - last top-level turn 22:39:45 at 166397, equal to drive-loop's logged peak, so the stream measure is the transcript measure.
- Nine checkpoint launches ran over the cap without a check, seven of them `gate` launches outside any Batch gate, so the overshoot is not the no-checkpoint span inside a Batch gate.
- The session's first turn was already at 79227 tokens (manage.md and the profile), leaving about 41k of headroom under the default cap.
- The same session launched agents in the background at 21:04, 21:54, and 22:06 ("Async agent launched"), against manage.md's drive-pass rule (lines 220-227) that also keys on `CODE_FACTORY_DRIVE_PASS=1`.
- Drive logs in schools (`projects/*/reports/drive-*.md`) show both outcomes across passes: several `cap: pass N ended at context ...` stops (the check works when called) and many `issue: pass N passed the context cap` lines, most 0.5k to 8k over (consistent with a Batch-gate tail), plus two large ones (166397 here, 165982 in another pass).
- `scripts/pass-context.sh` read at main: stream path from `CODE_FACTORY_DRIVE_STREAM`, which drive-loop sets to the same `$stream` it summarizes for the peak; the token sum and the last top-level assistant event rule match drive-loop's peak. Run on a synthetic stream whose last top-level event sums to 120152 (this pass's context at 21:58:36), plus a sub-agent event that must be skipped, it printed `over 120152 120000`, exited 3, and wrote the `.cap` marker (scratch `/tmp/debugger-ENG-186/stream.jsonl`). So a check at the first skipped checkpoint would have stopped the pass.

## Hypotheses

1. (confirmed) The manager skipped every checkpoint call: the checkpoints exist only as prompt text in `commands/manage.md` "Context cap checkpoints", nothing in code runs or enforces them, and this session did not follow them.
2. (contributing, unconfirmed) The manager cannot see that it is in a drive-loop pass: manage.md gates the checkpoints (and the foreground-only rule) on the env var `CODE_FACTORY_DRIVE_PASS=1`, which the session never reads, and the prompt `drive once` is the same one an interactive `drive once` gets. The background launches in the same session fit this. Confirming it would need the manager's reasoning, which the transcript does not state.

## Ruled out

- `pass-context.sh` mismeasured or read a stale stream path - it was never called; its formula and stream path match drive-loop's peak, which logged the true 166397.
- By-design gap (no unit between agents of one Batch gate) - seven of the nine skipped checkpoints were `gate` launches before either Batch gate began, and both Batch gates' first launches (22:19:33 suite, 22:33:23 simplify) were themselves `batch-gate` checkpoints, each over the cap.

## Cause

`commands/manage.md` "Context cap checkpoints" (no code counterpart): the cap check is an instruction to the manager model with no enforcement in `scripts/drive-loop.sh` or a hook, and its trigger is an env var (`CODE_FACTORY_DRIVE_PASS=1`) the model never sees unless it runs a command to read it. In session 0da8c53c the manager made no `pass-context.sh` call at all, so nine checkpoint launches at 120152 to 156176 tokens went ahead and the pass ran to 166397. drive-loop.sh only detects this afterwards (the `issue:` line at line 567).

## Why it escaped

Compliance with the checkpoint rule was never tested or enforced. pass-context.sh's tests cover the script, and drive-loop's after-the-fact `issue:` line was taken as enough. The previous game-mvp retro (`retros/20261128.md`) put repeated overshoots down to the deliberate no-checkpoint span inside a Batch gate, which hid that some passes skipped the check entirely. Passes that do stop at the cap made the mechanism look like it worked.

## Fix direction

Enforce the check in code, not prose (CLAUDE.md: a mechanical prompt step moves into a script). Options, cheapest first:
- A PreToolUse hook on the Agent tool, active only when `CODE_FACTORY_DRIVE_PASS=1`, that runs the `pass-context.sh` measurement and denies the launch once over the cap, with a message telling the manager to end through the Final summary with terminal condition **context cap**. It has to let through the launches inside one Batch gate (simplify after a passing proof, suite, tech-lead, babysitter) and the routing launches manage.md excludes. Either the manager declares the unit (for example a marker file `pass-context.sh check` writes, which the hook requires before a launch over the cap), or the hook allows a launch only when the last `pass-context.sh` call returned 0 since the last Agent return.
- Make the drive-pass state visible in the prompt: drive-loop.sh line 540 passes a word (for example `drive once loop`) or the manage.md preamble prints the env, so the model does not rely on an env var it never reads. The same gap affects the foreground-only rule (issue #240).
- The issue's ask 4 (a checkpoint after one Batch gate's merge and Rebases finish, before an independent second Batch gate) is a separate design change. It is not needed for this pass's overshoot, since both batch-gate checkpoints were already over the cap.
Test: an acceptance case that runs the hook (or run-pass.py guard) on a synthetic stream over the cap and asserts the Agent launch is denied at a `gate` point and allowed between two agents of one Batch gate; it fails at main, where no guard exists.

## Owner repro steps

None needed.

## Pass log

<!-- One line per pass, appended: `<n> <YYYY-MM-DD> <step taken> -> <result>`. -->
1 2026-11-29 extracted tool calls and per-turn context from session 0da8c53c, read pass-context.sh and manage.md checkpoints -> no pass-context.sh call in the session; 9 checkpoint launches over the cap; measurement and by-design gap ruled out; confirmed
