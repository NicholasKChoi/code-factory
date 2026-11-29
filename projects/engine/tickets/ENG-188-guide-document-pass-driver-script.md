# ENG-188: Document the `passDriver: script` path in docs/guide.md

- **Type**: Docs
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: low
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 0 (docs only: three passages of `docs/guide.md`)
- **Depends on**: none
- **On merge**: none
- **Source**: discovery docs 2026-11-29, standard (`discovery/docs-2026-11-29-1.md`)

## Context

`scripts/drive-loop.sh` reads `REPO.md` `passDriver` at start; with `script`, a pass of a loop without `--lean` whose `next.sh` pick is `run` runs `scripts/run-pass.py` instead of a `drive once` session (`templates/REPO.md`, `passDriver`). `docs/guide.md` still says every headless pass is a `claude -p` session and never mentions `passDriver` or `run-pass.py`.

## Scope

Docs only; no code changes. Each claim below is checked against `scripts/drive-loop.sh` (header, "Pass driver") and `scripts/run-pass.py` (header).

- `docs/guide.md`, How it works, Flow intro: the sentence that the headless boxes run "in fresh `claude -p` passes that `scripts/drive-loop.sh` starts" is untrue for a `run` pass under `passDriver: script`. Fix it to say what `drive-loop.sh` starts (a session, or the script driver for a `run` pass when the field is `script`).
- `docs/guide.md`, component table, `LOOP` row: it lists `drive-loop.sh` starting each `claude -p` pass and its helper scripts, but not `scripts/run-pass.py` nor `passDriver`. Add both, with the claim that under `passDriver: script` a `run` pass of a loop without `--lean` runs `run-pass.py` (its agents still run as `claude -p --agent` sessions, but no manager session wraps them), and that a driver exit of needs-manager falls back to the usual `drive once` session for that pass.
- `docs/guide.md`, the drive paragraph that begins "To keep a project moving without a terminal" (`driveOnAnswer`): it says the loop "runs fresh headless Sonnet `drive once` passes". Add the `passDriver` setting there (default `session`, set in `REPO.md`, read once at loop start) and that `--lean` passes, every non-`run` pick, and loop-start discovery stay sessions. Touch only that sentence region.
- Search done for other statements this makes untrue: `docs/` and `README.md` have no other mention of `passDriver` or `run-pass`; every other `claude -p` mention in `docs/guide.md` (the `drive-loop.sh` pass-cap and foreground paragraphs) is about session passes and stays true. Re-run the search at the base before editing and fix any further statement that says all passes are sessions.

**Out of scope:** the drive-loop paragraph ending "A pass runs its agents in the foreground" and the context-cap sentences (other tickets edit them; leave those lines as they are); `templates/REPO.md`, `scripts/drive-loop.sh`, `scripts/run-pass.py`, and any code or test; documenting `run-pass.py` flags (`--max-parallel`, `--dry-run`) beyond what the claims above need.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The Flow intro in `docs/guide.md` no longer says every headless pass is a `claude -p` session; it states the `passDriver: script` exception, matching the header of `scripts/drive-loop.sh` (Pass driver).
- [ ] The `LOOP` row of the component table names `scripts/run-pass.py` and `passDriver`, and states when the script runs (a `run` pass, no `--lean`, `passDriver: script`) and the needs-manager fallback to a session, as `scripts/drive-loop.sh` implements them.
- [ ] The `driveOnAnswer` drive paragraph states the `passDriver` field, its default, and which passes stay sessions regardless of it.
- [ ] No claim in the edited passages states a value the code does not have (default, field name, exit behavior); review reads each against `scripts/drive-loop.sh`, `scripts/run-pass.py`, and `templates/REPO.md`.
- [ ] Only `docs/guide.md` changes, and the lines the sibling ticket ENG-187 edits (the foreground-agents sentences of the drive paragraph) are untouched.
- [ ] No INVARIANTS.md regressions

## Open questions

none
