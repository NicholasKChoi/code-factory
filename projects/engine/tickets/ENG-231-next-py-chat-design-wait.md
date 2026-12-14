# ENG-231: Port next.sh to Python and block a chat-mode design stage whose handoff is open

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: Hypothesis at the pinned version (its source could not be read: no `pip` in the sandbox, and it is not installed), each confirmed only by the CI run: `@settings(deadline=None)` turns off the per-example deadline (each example writes a state dir and runs the reader, which trips the default deadline); `derandomize=True` with `database=None` makes a run deterministic and writes no `.hypothesis/` directory; a failing property prints its falsifying example in the test output, so a CI failure reproduces from the log; a health check (`too_slow`, `data_too_large`) may fire on the composite state strategy and is suppressed only by name when it does. GitHub Actions sets `CI=true` in every job's environment. (implementer) `hypothesis==6.100.0` installs with pip on the runner's Python 3.12 and provides `HealthCheck.too_slow`, `HealthCheck.data_too_large`, `strategies.composite`, `sampled_from`, `lists(..., unique=True, max_size=...)`, `tuples`, and `booleans` as `tests/acceptance/test_next_property.py` uses them; locally a random-draw stand-in package (not committed) ran the module.
- **LOC estimate**: 340 (`scripts/next.py`: argument checks and exit codes ported from the bash prelude, the state reader (checkpoint, board, backlog, graph, reports, REPO.md, PROJECT.md `designQuestions`), the ordered rule table and its decide function, the new chat-stage rule; `scripts/next.sh` shrinks to a wrapper; tests excluded. It stays one ticket because it is one decision table: splitting the port from the new rule would write the rule twice, once in bash)
- **Depends on**: none
- **On merge**: REPO.md `## Tooling gaps`: add that Hypothesis (pinned in `tests/acceptance/requirements.txt`) is not installed in a fresh sandbox, so the `next` property tests skip locally and run only in CI, which installs it; append the same note to the `commands.acceptance` line's comment, as `commands.unit` carries for discord.py.
- **Source**: GitHub issue #310 (and its owner-approved scope comment of 2026-12-12); retros/20261212.md Pattern 1

## Context

Under PROJECT.md `designQuestions: chat`, milestone stages `0 criteria` through `2b design questions` record no `milestone.waiting` ids and a drive pass stops before them (pipelines/milestone.md "Design stages in chat"; commands/manage.md Mode `drive` table, terminal **design**), but `scripts/next.sh` does not model that mode, so in a drive-loop pass it prints `pick: milestone <id>` (forced no) and exits before every later rule. drive-loop then starts a manager session that only stops at **design**, it never gets `pick: wait`, and a tagged standalone item behind the milestone is never picked (engine 2026-12-07..12-12: 11 no-change passes, standalone chore GitHub issue #309 starved).

### Cause

`scripts/next.sh`, the embedded Python's rule 1 (the `blocked` assignment on `checkpoint.json` `milestone`): a record at a stage 0-4 step is treated as blocked only when `waiting` is non-empty and every listed id is `open` or `queued` on `board.py list`; otherwise it calls `out("milestone <id>", ...)`, which exits. The script never reads `PROJECT.md`, so an empty `waiting` list under chat mode always resumes the milestone, even while the design handoff the previous pass filed (kind `handoff`, `blocks` naming the milestone, e.g. Q199 `blocks: M5`) is still open. The rule lives only in prompt prose (pipelines/milestone.md, manage.md's drive table), and `tests/acceptance/test_next.py` has no case with `designQuestions: chat` (the fixture project uses the template's `board`), so no gate saw the pick across passes. The same gap is in commands/manage.md Mode `next` rule 1, which describes the blocked case only as a `waiting` list that is all open, and nothing states that the design terminal's handoff carries `blocks=<milestone id>`, the field the fix keys on.

Docs: `docs/guide.md` Answering questions from Discord

## Scope

Port (owner scope on the issue): replace the logic of `scripts/next.sh` with `scripts/next.py`, keeping every CLI form, stdout line, exit code, and header rule unchanged apart from the new rule below.

- `scripts/next.py` (new, stdlib only, per PROJECT.md Decisions): the whole of what `next.sh` does today, the bash prelude included: the usage and argument checks with their exit codes and stderr messages (missing `<PROJECT_DIR>` exits 1; not a directory, unknown subcommand, wrong argument count, bad id, agent, or count exit 2 with empty stdout), the `report` and `gaps` subcommands, the `discovery.sh due` call (skipped under `CODE_FACTORY_DRIVE_PASS=1`, and its failure read as "not due", as now), and the `board.py list` / `board.py free` calls (a failed call reads as empty output, as the bash `|| true` does now). Tables are read through the mdtable module and declines through `scripts/declines.py`, as the embedded Python does today.
- Structure: reading the state files produces one state value; a decide function over that value applies the pick rules as one ordered decision table in code, each rule a row (a name, its condition, its pick, `forced`), not a chain of branches, so a test can call decide on a built state without files. The merge rule's `then:` (the pick the same state gives with the merge rule off) is computed from the same table.
- `scripts/next.sh` becomes a thin bash wrapper that runs the new `scripts/next.py` with its arguments and exit code, so its callers keep their command lines and none of them is edited (examples found by search, not a closed list: drive-loop.sh, pr.sh, merge-message.sh, run-pass.py, commands/manage.md, the allow rule `Bash(bash $scripts/next.sh *)` in allow.sh, and the allow-coverage acceptance test). The usage header moves to the module docstring of `scripts/next.py`; the wrapper's header says it runs `scripts/next.py` and points there for the contract.
- New rule, part of the record rule (rule 1): the milestone record is blocked, exactly as an all-open `waiting` list is today (later rules pick first; with none matching and nothing able to move, `pick: wait`), when all of these hold:
  - `CODE_FACTORY_DRIVE_PASS` is exactly `1` and the call is the plain pick form (lean already defers a milestone record);
  - the record's step is one of `0 criteria`, `1 design`, `1b design approval`, `2 plan`, `2b design questions`;
  - `$PROJECT_DIR/PROJECT.md` frontmatter has a column-0 `designQuestions:` line whose value is `chat` (a ` #` comment dropped, one pair of quotes allowed). A missing file, a missing line, or `board` means board mode. Any other value exits 1 with a stderr line naming the value and empty stdout, but the file is read only when the two conditions above hold, so an interactive `next` never fails on it (the same read-only-when-needed shape as `maxMergeRisk`);
  - `board.py list` holds an item of kind `handoff`, state `open` or `queued`, whose `blocks` cell's first token (split on whitespace and commas) is exactly the milestone id (the cell is glossed, e.g. `M5 (title)`; `M50` does not name `M5`).
  The blocked pick's reason, and the `wait` reason, name the milestone, its step, and the handoff id. Without such an item the milestone pick stands, so the pass runs and files the handoff.
- commands/manage.md:
  - Mode `next` step 2, the `checkpoint.json` `milestone` rule bullet: becomes untrue by omission; it must also say that in a drive-loop pass a chat-mode design stage whose handoff is open is blocked like an all-open `waiting` list.
  - Mode `drive`, the sentence that defines terminal phase **design** ("Needs you names `/code-factory:manage milestone <id>`..."): must state that its handoff item is filed with `blocks=<milestone id>`, since the new `scripts/next.py` keys on that cell.
  - The file must not grow: its byte size at the branch tip is at most its size at the base the branch is rebased on (sibling ENG-230 adds a ratchet test that fails on any growth). Pay for the added words by tightening the same rule bullet, which restates details the `scripts/next.py` docstring owns.
- `docs/guide.md`, Answering questions from Discord: the `designQuestions: chat` paragraph ("a drive stops before them with a handoff naming that command") is incomplete once a drive loop no longer starts a pass for that stage while the handoff is open and runs other work first; the `pick: wait` sentence of the drive-loop paragraph ("only your answers can move the project") must cover the waiting interactive session. Flow's files table rows `LOOP` and `NEXT` name `next.sh` and stay true through the wrapper.
- `scripts/declines.py` module docstring: "Imported by merge.sh decline and next.sh" becomes untrue (the importer is the new `scripts/next.py`).
- Searched and left unchanged, none of them edited (they stay true through the wrapper or describe the unchanged `wait` path): the drive-loop.sh header (`pick: wait` / `drained` paragraph), the run-pass.py docstring, the pr.sh, merge-message.sh, and stale-body.sh headers, agents/tech-lead.md, the upgrade command's denied-call list, the milestone pipeline's "Design stages in chat" (its statements stay true), README.md (names neither).
- Existing tests: every pre-existing test keeps its assertions and passes unchanged; `tests/acceptance/test_next.py` is the parity check and is not edited. The search found no test that sets `designQuestions: chat` and runs `next.sh` (the fixture project copies the PROJECT.md template, which says `board`), so none depends on the new rule. `tests/acceptance/test_ci_shard.py`'s workflow checks read `ci.yml`, which this ticket edits; they keep their assertions. New cases go in a new file, `tests/acceptance/test_next_chat.py` (name is the implementer's), with the example cases and the property tests below.
- Property tests (owner scope on the issue) over generated state dirs (a projects/slug dir holding checkpoint.json, PROJECT.md, QUESTIONS.md, TASK-GRAPH.md, and reports, beside a factory dir holding BACKLOG.md and REPO.md, all in a temp dir), run through the real file reader under `CODE_FACTORY_DRIVE_PASS=1`, so discovery is never called. The generator covers: no record, a stale record, and a record at each stage name; `designQuestions` chat, board, and missing; `waiting` empty, all open, and partly answered; board items of each kind and state with `blocks` naming the milestone, another id, and a longer id sharing its prefix; tagged, untagged, and `(debug)` backlog items; standalone rows in gate-eligible, `needs_spec` (with and without a newer ticket report), and review statuses; `openPRs` present or absent; `maxOpenQuestions` leaving free slots or none. The test's oracle computes "a forced pick exists" and "something can move" from the generated model itself, never from the functions of `scripts/next.py`. The generator is Hypothesis (owner answer): a composite strategy draws the model, and the properties run deterministically (derandomized, no example database, no per-example deadline; see Unverified assumptions) with a fixed example count.
- Hypothesis setup (owner answer):
  - `tests/acceptance/requirements.txt` (new) pins Hypothesis to one exact version (`==`), the form the bot's requirements file uses.
  - `.github/workflows/ci.yml`, the `acceptance` job: a step installs that file with `python3 -m pip install -r` before the shard step, as the `check` job's "Install bot dependencies" step does for the bot. The shard step and its `ci-shard.py` arguments are unchanged, so the existing workflow checks in `tests/acceptance/test_ci_shard.py` keep passing with their assertions unchanged.
  - The property tests skip when `hypothesis` cannot be imported, with a skip reason naming the missing package and the requirements file (common.md Tests allows the skip once REPO.md Tooling gaps names it; that entry is this ticket's On merge). Under `CI=true` a missing `hypothesis` fails the property tests instead of skipping, so a broken install step cannot pass CI silently. Only the property tests skip: the example cases (criteria 1 to 3) import nothing outside the stdlib and run everywhere.
  - A workflow check (beside the existing ones in `tests/acceptance/test_ci_shard.py`, or in its own file) reads `ci.yml` and fails when the job that runs the acceptance shards has no step installing the new `tests/acceptance/requirements.txt` before the shard step.
  - `docs/guide.md` Developing: its command block notes the bot tests' optional dependency; it gains the same note for the acceptance suite (the property tests run when the pinned file is installed). The new `scripts/next.py` itself stays stdlib only.

**Out of scope:** the manage.md split (GitHub issue #308); moving callers off the wrapper; any change to drive-loop.sh, board.py, or the pick rules other than the new one; the board-mode (`designQuestions: board`) record rule; an interactive or single-session `drive` without `CODE_FACTORY_DRIVE_PASS=1` (it keeps the milestone pick, since the owner is present).

## Diagrams

The pick decides what drive-loop's control loop does next, so the decision order with the new rule:

```mermaid
flowchart TD
  subgraph read
    R[next.py reads checkpoint.json, PROJECT.md designQuestions, board.py list/free, BACKLOG.md, TASK-GRAPH.md, reports, REPO.md]
  end
  subgraph act["act: decision table, first matching row"]
    M{"record at stage 0-4?"}
    B{"waiting all open, or NEW: drive pass + chat + pre-ticket stage + open handoff blocks=id"}
    M -- no or stale --> D
    M -- yes --> B
    B -- no --> PM[pick: milestone id]
    B -- yes: blocked --> D[RCA -> debug item -> discover -> tagged item run forced -> re-specced row run forced]
    D -- none --> G[merge retry -> gate-status row run]
    G -- none --> W{"blocked and nothing can move?"}
    W -- yes --> PW[pick: wait]
    W -- "blocked, something moves" --> PB[pick: milestone id]
    W -- not blocked --> PC[pick: continue]
  end
  subgraph record
    O[stdout: pick / why / forced / then] --> L[drive-loop.sh: wait ends the loop with no session; other picks start a pass]
  end
  R --> M
  PM --> O
  PW --> O
  PB --> O
  PC --> O
```

## Acceptance criteria

- [ ] Regression: in a drive-loop pass (`CODE_FACTORY_DRIVE_PASS=1`), with PROJECT.md `designQuestions: chat`, a `checkpoint.json` milestone record at a stage before `3 tickets` with an empty `waiting` list, an open `handoff` board item whose `blocks` names that milestone, and a tagged `(standalone chore)` BACKLOG.md item, `next.sh` prints `pick: run` with `forced: yes`; a test in the new test file covers it and fails at the base, which prints `pick: milestone <id>`.
- [ ] The same state without the tagged item, and with nothing else able to move, prints `pick: wait` with `forced: no` and a `why:` naming the milestone, its step, and the handoff id; the test fails at the base. The same state keeps `pick: milestone <id>` in each of these cases, and a test fails if the rule fires on any of them: `CODE_FACTORY_DRIVE_PASS` unset or set to a value other than `1`; `designQuestions` `board` or absent; step `3 tickets` or `4 questions`; no handoff naming the milestone (none, one whose first `blocks` token is a longer id sharing the milestone's prefix, a `decision` item blocking it, or an answered handoff).
- [ ] An unknown `designQuestions` value while the rule's drive-pass and stage conditions hold exits 1 with stderr naming the value and empty stdout (the base ignores PROJECT.md and exits 0); with `CODE_FACTORY_DRIVE_PASS` unset the same file gives exit 0 and the milestone pick, and a test fails if the file is read then.
- [ ] (respec 1) Parity: `tests/acceptance/test_next.py` is unchanged from the base (`git diff origin/main -- tests/acceptance/test_next.py` is empty) and passes, as does every other pre-existing acceptance and unit test with its assertions unchanged; the mutation check includes one break per pick rule of the decision table (rule removed or two rows swapped) and each is caught by `test_next.py` or the new example tests, which run locally; no mutation claim rests on the property tests, which do not run in the sandbox.
- [ ] (respec 1) Property, Hypothesis, run in CI: across generated states in a drive pass (plain form), whenever the oracle finds a forced pick (a tagged standalone, chore, or docs item, or a re-specced `needs_spec` standalone row) and no earlier rule can fire (no investigating or answered-waiting RCA, no `(debug)` item, and the milestone record absent, stale, or blocked), the printed pick is that forced `run`, never `wait`, `continue`, or `milestone <id>`. The CI acceptance run on the PR head shows the property ran and passed, not skipped.
- [ ] (respec 1) Property, Hypothesis, run in CI: across the same generated states, `pick: wait` is printed only when the oracle finds nothing that can move (no forced pick, no gate-eligible row, no answered board item, no `openPRs`, no untagged item while the board has a free slot, no firing merge candidate), and, for a blocked record, whenever it finds nothing that can move. The CI acceptance run on the PR head shows the property ran and passed, not skipped.
- [ ] (respec 1) With `hypothesis` not importable, the property tests skip with a reason naming the package and `tests/acceptance/requirements.txt` when `CI` is unset, and fail when `CI=true`; a test runs the property module both ways with the package made unimportable and fails if either branch takes the other's path (at the base the module does not exist).
- [ ] (respec 1) The workflow check fails when the acceptance-shard job of `ci.yml` has no step installing `tests/acceptance/requirements.txt` ahead of the shard step, and passes on the edited `ci.yml`; at the base `ci.yml` the check fails, and removing the step from the edited file fails it again. `tests/acceptance/requirements.txt` pins Hypothesis with `==`.
- [ ] `scripts/next.sh` is a wrapper that runs `scripts/next.py` (the parity tests call `next.sh`, so they exercise `next.py` through it), and `commands.lint` passes with `next.py` under its `py_compile` step and the wrapper under `bash -n` and `shellcheck -S warning`.
- [ ] (respec 1) Review reads: commands/manage.md Mode `next` rule 1 states the chat-mode blocked case and the **design** terminal states its handoff is filed with `blocks=<milestone id>`; `docs/guide.md` (the `designQuestions: chat` paragraph, the `pick: wait` sentence, and the Developing note on the acceptance suite's optional dependency) and the `scripts/declines.py` docstring match the code; `next.py`'s docstring carries the full former `next.sh` contract plus the new rule.
- [ ] `commands/manage.md` at the branch tip is no larger in bytes than at the base it is rebased on, and when `tests/acceptance/test_load_budget.py` exists at that base it passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-13

- Underspecified: the property-test generator was an open owner question (Q201), so the Hypothesis install, CI step, local skip, and Tooling-gaps work were unscoped and criteria 5 and 6 claimed mutation checks that cannot run in the sandbox.
- Changed: owner chose Hypothesis; Scope adds `tests/acceptance/requirements.txt`, the `ci.yml` acceptance-job install step, a skip-locally / fail-under-`CI=true` guard, a workflow check, and the guide's Developing note; criteria 4 to 6 drop property-test mutation claims and two criteria cover the guard and the workflow check; On merge adds the REPO.md Tooling gaps entry; Unverified assumptions lists the Hypothesis behaviors relied on.
- No branch exists yet; no work to keep.
