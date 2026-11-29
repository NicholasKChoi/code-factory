# ENG-175: Board items carry what the owner already decided about the same ticket or milestone

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; State upgrades are never skipped; No owner answer is lost; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 110 (`scripts/decided.sh` ~100 business-logic lines including the python heredoc; `scripts/allow.sh` one rule; prose in `agents/research.md`, `templates/QUESTIONS.md`, `docs/guide.md`, `commands/init.md`, `commands/upgrade.md`; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Board items lack what the owner already decided about the same ticket or milestone" (owner via session, 2026-11-28)

## Context

A board item the research agent drafts shows the owner only the question, so a phone-only owner cannot tell what they already settled about the same ticket or milestone and may be asked to re-decide it or to decide against it. The cause is `agents/research.md` Work step 2, which says only "Check PROJECT.md Decisions, INVARIANTS.md, and the milestone design" inside a tool-call budget, and the item shape in `templates/QUESTIONS.md`, which has no place for prior decisions; nothing collects them deterministically, so whether they reach the item depends on what the agent happens to read. No test or gate covers it because the whole step is prose.

Docs: `docs/guide.md` Answering questions from Discord (the item shape and the research agent's role)

## Scope

- New `scripts/decided.sh <PROJECT_DIR> <id>...`, in the `scripts/discovery.sh` exemplar's shape (usage header, `set -euo pipefail`, python heredoc), reading only state files, no git, no network. Each `<id>` is a task id, a milestone id, or `backlog`. The header states the stdout line forms, every exit code, and what the research agent does on each (Lint, LESSONS "script contract"). Sources, each line printed once however many ids reach it:
  - **Project decisions**: every line under `## Decisions` of `<PROJECT_DIR>/PROJECT.md` (comment lines and blanks skipped), for any id.
  - **Design decisions**: the numbered entries under `## Owner decisions` of `<PROJECT_DIR>/design/<milestone>.md`, where the milestone is the id itself when it is a milestone id, or the milestone column of the id's row in `TASK-GRAPH.md` or the archive file beside it. A milestone of `none`, an id with no row, or a missing design file yields no design lines (not an error).
  - **Answered board items**: items of `<PROJECT_DIR>/QUESTIONS.md` that carry an answer and whose `blocks` field names one of the ids (matched on the whole id token, so `ENG-17` does not match `ENG-175`); printed as the question plus the answer's first line. Reuse `bot/board.py`'s parser rather than a second reader.
- Stdout: one line per entry, tab-separated `<source>\t<scope>\t<text>`, `source` one of `project`, `design`, `answered`, `scope` the milestone id, board item id, or `-`. Exits: 0 success, including no entries (prints nothing); 1 `PROJECT_DIR` has no `PROJECT.md` or a state file the script reads is unreadable (stderr names it); 2 usage (no `PROJECT_DIR`, no id, an empty argument). The research agent reads stdout only; on a non-zero exit it drafts the item without `Decided so far` lines and names the exit in its report, and never fails the question on it.
- `scripts/allow.sh`: add the script's rule to the always-allowed group and name the new script in the header's always-allowed list. Every other statement of that list names it too: `commands/init.md` "base, always" rule list, and `commands/upgrade.md` Permissions check "Always look up" list and its list of scripts `allow.sh` grants without a flag (`upgrade.md` "What each missing rule costs" gets a clause: the research agent's `decided.sh` call is denied and its items carry no `Decided so far` lines). `tests/acceptance/test_allow_coverage.py` checks the new prompt call against the rule.
- `agents/research.md`: in Board item, for each drafted item, call `bash "${CLAUDE_PLUGIN_ROOT}/scripts/decided.sh" "$PROJECT_DIR" <the item's blocks ids>` (a bare call in its own Bash call), and put at most 3 `Decided so far:` lines in the body, choosing the entries that bear on this question, each a plain-language sentence in the owner's terms with no ids (QUESTIONS.md rules). An item whose output holds nothing relevant gets none. The call runs at every depth including `frame`, since it reads no web and costs one call, and does not count against the depth's tool-call budget.
- `templates/QUESTIONS.md`: state the rule in the body rules list and show a `Decided so far:` line in the item shape example. No change to board.py, the item fields, or the Discord rendering: the lines are body text. Because the format is unchanged, no migration and no `stateVersion` bump; existing boards keep working and new items follow the updated template.
- Docs the change makes untrue: `docs/guide.md` where it describes the board item and the research agent (the line says a research agent drafts items from the question and its research alone), and its scripts list or `Files behind the boxes` table, which lacks the new script. Scope names the statements; the implementer writes the replacements against the code.
- Tests: new `tests/acceptance/test_decided.py` on `tests/acceptance/fixture.py` (`ScratchCase`), running the script as a subprocess against a scratch `PROJECT_DIR`. Existing tests keep their assertions; the search over `tests/` found none that pins `allow.sh`'s whole rule list (`test_allow.py` and `test_checkout.py` pin only an `added 0 rule(s)` rerun).

**Out of scope:** the optional Context button; the answer log the owner asked to add separately (a later change adds it as a fourth source once it exists); changing `board.py`, the bot, or item fields; deciding which of the entries bear on a question (the research agent judges); any other agent reading the script.

## Diagrams

Crosses components (research agent, script, state files), so one diagram.

```mermaid
flowchart LR
  R[agents/research.md] -->|PROJECT_DIR, blocks ids| S[scripts/decided.sh]
  P[PROJECT.md Decisions] -->|project lines| S
  D[design/milestone.md Owner decisions] -->|design lines| S
  Q[QUESTIONS.md answered items] -->|answered lines| S
  G[TASK-GRAPH.md / ARCHIVE.md] -->|id to milestone| S
  S -->|source, scope, text lines| R
  R -->|at most 3 Decided so far lines in body| I[board item]
```

## Acceptance criteria

- [ ] A regression test on `decided.sh` (absent at the base) with a scratch project holding a `## Decisions` line, a design with `## Owner decisions` entries, and an answered and an unanswered board item: a task id whose graph row names that milestone prints the project line, each design entry, and the answered item, and omits the unanswered item.
- [ ] A task id whose row is only in the archive file beside `TASK-GRAPH.md` resolves its milestone the same way; a milestone id given directly prints that design's entries; a milestone of `none`, an unknown id, and a missing design file print no design lines and exit 0.
- [ ] A test fails if `blocks` matching is by substring: an answered item blocking `ENG-17` is not printed for id `ENG-175`, and one blocking `ENG-175 (title)` is.
- [ ] Several ids that reach the same entry print it once.
- [ ] Exit codes: 2 on no `PROJECT_DIR`, no id, or an empty argument; 1 with the file named on stderr when `PROJECT.md` is missing; 0 with empty stdout when no source holds an entry.
- [ ] `allow.sh` adds the rule and `test_allow_coverage.py` passes with the research agent's call; every list that names the always-allowed scripts (`allow.sh` header, `commands/init.md`, `commands/upgrade.md`) names `decided.sh`.
- [ ] `agents/research.md` and `templates/QUESTIONS.md` state the same rule: call the script for the item's blocks ids, at most 3 `Decided so far:` lines, owner's terms, none when nothing bears on the question, drafting continues on a non-zero exit. Review reads both against each other (text no test can run).
- [ ] `docs/guide.md` statements named in Scope match the new behavior; no doc says a research agent drafts an item without prior decisions.
- [ ] No migration or `stateVersion` change is needed: an existing board and `board.py`'s tests pass unmodified.
- [ ] No INVARIANTS.md regressions

## Open questions

none
