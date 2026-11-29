# ENG-186 debugger pass 1

## Step taken

I extracted every tool call, with the top-level context at that turn, from session 0da8c53c, at `~/.claude/projects/-home-choin-git-schools/0da8c53c-4d3a-47ea-ac99-8cbaf0404b45.jsonl`. It is under the schools project dir, not code-factory's. The scratch extractor is `/tmp/debugger-ENG-186/extract.py`. I also read `scripts/pass-context.sh`, the drive-loop.sh session launch, and manage.md "Context cap checkpoints" at main. Then I ran pass-context.sh on a synthetic over-cap stream. No checkout was needed.

## Result

- The session made **no** `pass-context.sh` call. The name shows up only in the manage.md text injected into the session.
- Nine launches that are listed checkpoints ran while the context was over the cap, from 120152 to 156176 tokens. Seven were `gate` launch groups that ran before either Batch gate began. The other two were the first launches of the two Batch gates (suite at 22:19 UTC, simplify at 22:33 UTC), which are themselves `batch-gate` checkpoints.
- So this is a real defect (skipped checks), not the deliberate no-checkpoint span inside one Batch gate.
- The measurement is right. The transcript's last top-level context (166397) equals drive-loop's logged peak. pass-context.sh printed `over 120152 120000`, exited 3, and wrote the marker on a synthetic stream matching the first skipped checkpoint.
- Contributing (unconfirmed): manage.md gates the checkpoints, and the foreground-only rule, on `CODE_FACTORY_DRIVE_PASS=1`. The session never reads that env var, and its prompt (`drive once`) is the same as an interactive one. The same session launched background agents, which fits that reading (issue #240).
- Pattern: other schools drive passes sometimes do stop at the cap (`cap:` lines). So compliance is intermittent, and nothing enforces it.
- Baseline: the first turn was already at 79k tokens, which leaves about 41k of headroom.

## RCA diff

- Status investigating -> confirmed; Passes 0 -> 1.
- Evidence: added the transcript location, the zero-call finding, the per-checkpoint context list, the measurement check, the background-launch observation, and the drive-log pattern.
- Hypotheses: H1 is reframed as "checks skipped" (confirmed). H2 becomes "manager cannot see the drive-pass env" (contributing, unconfirmed).
- Ruled out: mismeasurement or a stale stream path; the by-design Batch-gate gap.
- Cause, Why it escaped, and Fix direction are filled in.

## Verdict

CONFIRMED.

- Cause: the `commands/manage.md` "Context cap checkpoints" section is prompt-only, with no code enforcement. Session 0da8c53c made no `pass-context.sh` call, so nine over-cap checkpoints passed.
- Fix direction: enforce the check in code. The main option is a drive-pass-only PreToolUse hook on Agent that denies launches over the cap at non-Batch-gate points. Also make drive-loop passes identifiable in the prompt, not only in the env.
- Failing test: none written. The fix's test is a synthetic-stream case asserting a `gate` launch is denied over the cap and an in-Batch-gate launch is allowed. It fails at main because no guard exists.
