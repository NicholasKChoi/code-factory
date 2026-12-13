# ENG-231: Port next.sh to Python and block a chat-mode design stage whose handoff is open

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 340 (`scripts/next.py`: argument checks and exit codes ported from the bash prelude, the state reader (checkpoint, board, backlog, graph, reports, REPO.md, PROJECT.md `designQuestions`), the ordered rule table and its decide function, the new chat-stage rule; `scripts/next.sh` shrinks to a wrapper; tests excluded. It stays one ticket because it is one decision table: splitting the port from the new rule would write the rule twice, once in bash)
- **Depends on**: none
- **On merge**: none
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
- Existing tests: every pre-existing test keeps its assertions and passes unchanged; `tests/acceptance/test_next.py` is the parity check and is not edited. The search found no test that sets `designQuestions: chat` and runs `next.sh` (the fixture project copies the PROJECT.md template, which says `board`), so none depends on the new rule. New cases go in a new file, `tests/acceptance/test_next_chat.py` (name is the implementer's), with the example cases and the property tests below.
- Property tests (owner scope on the issue) over generated state dirs (a projects/slug dir holding checkpoint.json, PROJECT.md, QUESTIONS.md, TASK-GRAPH.md, and reports, beside a factory dir holding BACKLOG.md and REPO.md, all in a temp dir), run through the real file reader under `CODE_FACTORY_DRIVE_PASS=1`, so discovery is never called. The generator covers: no record, a stale record, and a record at each stage name; `designQuestions` chat, board, and missing; `waiting` empty, all open, and partly answered; board items of each kind and state with `blocks` naming the milestone, another id, and a longer id sharing its prefix; tagged, untagged, and `(debug)` backlog items; standalone rows in gate-eligible, `needs_spec` (with and without a newer ticket report), and review statuses; `openPRs` present or absent; `maxOpenQuestions` leaving free slots or none. The test's oracle computes "a forced pick exists" and "something can move" from the generated model itself, never from the functions of `scripts/next.py`. The generator library is the Open question below.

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
- [ ] Parity: `tests/acceptance/test_next.py` is unchanged from the base (`git diff origin/main -- tests/acceptance/test_next.py` is empty) and passes, as does every other pre-existing acceptance and unit test with its assertions unchanged; the mutation check includes one break per pick rule of the decision table (rule removed or two rows swapped) and each is caught by `test_next.py` or the new tests.
- [ ] Property: across generated states in a drive pass (plain form), whenever the oracle finds a forced pick (a tagged standalone, chore, or docs item, or a re-specced `needs_spec` standalone row) and no earlier rule can fire (no investigating or answered-waiting RCA, no `(debug)` item, and the milestone record absent, stale, or blocked), the printed pick is that forced `run`, never `wait`, `continue`, or `milestone <id>`. A mutation that reproduces the base (the chat rule removed) makes this test fail.
- [ ] Property: across the same generated states, `pick: wait` is printed only when the oracle finds nothing that can move (no forced pick, no gate-eligible row, no answered board item, no `openPRs`, no untagged item while the board has a free slot, no firing merge candidate), and, for a blocked record, whenever it finds nothing that can move. A mutation that prints `wait` while an answered board item exists, and one that never prints `wait` for the chat rule, each make this test fail.
- [ ] `scripts/next.sh` is a wrapper that runs `scripts/next.py` (the parity tests call `next.sh`, so they exercise `next.py` through it), and `commands.lint` passes with `next.py` under its `py_compile` step and the wrapper under `bash -n` and `shellcheck -S warning`.
- [ ] Review reads: commands/manage.md Mode `next` rule 1 states the chat-mode blocked case and the **design** terminal states its handoff is filed with `blocks=<milestone id>`; `docs/guide.md` (the `designQuestions: chat` paragraph and the `pick: wait` sentence) and the `scripts/declines.py` docstring match the code; `next.py`'s docstring carries the full former `next.sh` contract plus the new rule.
- [ ] `commands/manage.md` at the branch tip is no larger in bytes than at the base it is rebased on, and when `tests/acceptance/test_load_budget.py` exists at that base it passes.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: Hypothesis is not usable as the issue asks without new setup. The sandbox has no `pip` (`python3 -m pip` is missing, and REPO.md Tooling gaps already notes no `python3-venv`), the CI acceptance job installs nothing, and PROJECT.md Decisions makes plugin scripts stdlib-only (tests are not named, but the suite has run stdlib-only so far). Which generator do the property tests use? A) Hypothesis: add a pinned test requirements file, install it in `.github/workflows/ci.yml`'s acceptance job, add it to REPO.md Tooling gaps, and let the property tests skip locally naming that gap; the implementer and review then cannot run or mutation-check them, only CI runs them. B) Stdlib generator: draw states from `random.Random(seed)` over a fixed list of seeds with a fixed example count, printing the failing state on failure; no shrinking, but it runs in the sandbox and in CI with no new dependency. Recommendation: B.
