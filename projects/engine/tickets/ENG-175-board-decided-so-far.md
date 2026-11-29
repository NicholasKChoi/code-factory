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

Docs: `docs/guide.md` Agents (the research row); `docs/guide.md` Files behind the boxes; `docs/guide.md` Answering questions from Discord

## Scope

- New `scripts/decided.sh <PROJECT_DIR> <id>...`, in the `scripts/discovery.sh` exemplar's shape (usage header, `set -euo pipefail`, python heredoc), reading only state files, no git, no network. Each `<id>` is a task id, a milestone id, or `backlog`. The header states the stdout line forms, every exit code, and what the research agent does on each (Lint, LESSONS "script contract"). Sources, each line printed once however many ids reach it:
  - **Project decisions**: every line under `## Decisions` of `<PROJECT_DIR>/PROJECT.md` (comment lines and blanks skipped), for any id.
  - **Design defaults**: the entries under `## Defaults` of `<PROJECT_DIR>/design/<milestone>.md`, the choices the design settled, each what was picked and the alternative given up (`templates/DESIGN.md` Defaults; `agents/designer.md`). The milestone is the id itself when it is a milestone id, or the milestone column of the id's row in `TASK-GRAPH.md` or the archive file beside it. A milestone of `none`, an id with no row, or a missing design file yields no design lines (not an error). Entry rule: each top-level `- ` bullet line starts an entry; following indented lines up to the next bullet, blank line, or `##` heading are joined onto it with single spaces; the bullet marker is dropped; HTML comment lines (the template's `<!-- ... -->` guidance, which may span lines) are skipped. `## Owner decisions` is not a source: the template and the designer define it as choices still open, removed once answered, so its entries are not printed under any label.
  - **Answered board items**: items of `<PROJECT_DIR>/QUESTIONS.md` that carry an answer and whose `blocks` field names one of the ids; printed as the question plus the answer's first line. The python heredoc imports `bot/board.py` from the plugin's own tree, the directory `../bot` relative to the script's directory, by inserting it on `sys.path` and calling `board.parse` (the precedent is `scripts/control.py`, which inserts the plugin's `bot` dir the same way), never a second reader. `blocks` tokenization: split the value on commas, strip each part, and take each part's first whitespace-delimited token as the id, so a glossed `ENG-175 (title)` yields `ENG-175`; an item matches when one of those tokens equals one of the ids exactly, so `ENG-17` does not match `ENG-175`.
- Stdout: one line per entry, tab-separated `<source>\t<scope>\t<text>`, `source` one of `project`, `design`, `answered`, `scope` the milestone id, board item id, or `-`. Exits: 0 success, including no entries (prints nothing); 1 `PROJECT_DIR` has no `PROJECT.md` or a state file the script reads is unreadable (stderr names it); 2 usage (no `PROJECT_DIR`, no id, an empty argument). The research agent reads stdout only; on a non-zero exit it drafts the item without `Decided so far` lines and names the exit in its report, and never fails the question on it.
- `scripts/allow.sh`: add the script's rule to the always-allowed group and name the new script in the header's always-allowed list. Every other statement of that list names it too: `commands/init.md` "base, always" rule list, and `commands/upgrade.md` Permissions check "Always look up" list and its list of scripts `allow.sh` grants without a flag (`upgrade.md` "What each missing rule costs" gets a clause: the research agent's `decided.sh` call is denied and its items carry no `Decided so far` lines). `tests/acceptance/test_allow_coverage.py` checks the new prompt call against the rule.
- `agents/research.md`: in Board item, for each drafted item, call `bash "${CLAUDE_PLUGIN_ROOT}/scripts/decided.sh" "$PROJECT_DIR" <the item's blocks ids>` (a bare call in its own Bash call), and put at most 3 `Decided so far:` lines in the body, choosing the entries that bear on this question, each a plain-language sentence in the owner's terms with no ids (QUESTIONS.md rules). An item whose output holds nothing relevant gets none. An item whose `blocks` names no id (empty or absent) skips the call and gets no `Decided so far` lines, since the script exits 2 with no id. The call runs at every depth including `frame`, since it reads no web and costs one call, and does not count against the depth's tool-call budget.
- `templates/QUESTIONS.md`: state the rule in the body rules list and show a `Decided so far:` line in the item shape example. No change to board.py, the item fields, or the Discord rendering: the lines are body text. Because the format is unchanged, no migration and no `stateVersion` bump; existing boards keep working and new items follow the updated template.
- Docs the change makes incomplete, each to say that a drafted board item carries up to 3 `Decided so far` lines that the research agent picks from the output of the new `scripts/decided.sh` (the implementer writes the sentences against the code):
  - `docs/guide.md` Agents table, the `research` row, which names only options and a recommendation.
  - `docs/guide.md` Answering questions from Discord, which describes how items reach and are answered on Discord but not what an item shows; add that an item carries the owner's prior decisions on the same ticket or milestone.
  - `docs/guide.md` Files behind the boxes: no row or sentence names a script the research agent calls. The research agent drafts items for every box that asks the owner, so the new `scripts/decided.sh` goes in the prose under the table that names scripts not tied to one box (beside `fold-knowledge.sh` and the `run.sh`/`serve.sh` paragraph), not in a single box row.
  - `README.md` "research drafts each question you answer" stays true and is not changed.
- Tests: new `tests/acceptance/test_decided.py` on `tests/acceptance/fixture.py` (`ScratchCase`), running the script as a subprocess against a scratch `PROJECT_DIR`. Existing tests keep their assertions; the search over `tests/` found none that pins `allow.sh`'s whole rule list (`test_allow.py` and `test_checkout.py` pin only an `added 0 rule(s)` rerun).

**Out of scope:** the optional Context button; a design's open `## Owner decisions` (not yet decided); the answer log the owner asked to add separately (a later change adds it as a fourth source once it exists); changing `board.py`, the bot, or item fields; deciding which of the entries bear on a question (the research agent judges); any other agent reading the script.

## Diagrams

Crosses components (research agent, script, state files), so one diagram.

```mermaid
flowchart LR
  R[agents/research.md] -->|PROJECT_DIR, blocks ids| S[scripts/decided.sh]
  P[PROJECT.md Decisions] -->|project lines| S
  D[design/milestone.md Defaults] -->|design lines| S
  Q[QUESTIONS.md answered items] -->|answered lines| S
  G[TASK-GRAPH.md / ARCHIVE.md] -->|id to milestone| S
  S -->|source, scope, text lines| R
  R -->|at most 3 Decided so far lines in body| I[board item]
```

## Acceptance criteria

- [ ] (respec 1) A regression test on `decided.sh` (absent at the base) with a scratch project holding a `## Decisions` line, a design with `## Defaults` entries (one wrapped onto an indented continuation line, and the template's comment) and an open `## Owner decisions` entry, and an answered and an unanswered board item: a task id whose graph row names that milestone prints the project line, each Defaults entry as one line holding its continuation text, and the answered item; it omits the comment, the open Owner decisions entry, and the unanswered item. The test fails if Owner decisions entries are printed or a wrapped Defaults entry is split or cut.
- [ ] (respec 1) A task id whose row is only in the archive file beside `TASK-GRAPH.md` resolves its milestone the same way; a milestone id given directly prints that design's Defaults entries; a milestone of `none`, an unknown id, and a missing design file print no design lines and exit 0.
- [ ] (respec 1) A test fails if `blocks` matching is by substring or on the raw glossed value: an answered item blocking `ENG-17` is not printed for id `ENG-175`; one blocking `ENG-175 (title)` is; one blocking `ENG-9, ENG-175 (title)` is printed for `ENG-175`.
- [ ] Several ids that reach the same entry print it once.
- [ ] Exit codes: 2 on no `PROJECT_DIR`, no id, or an empty argument; 1 with the file named on stderr when `PROJECT.md` is missing; 0 with empty stdout when no source holds an entry.
- [ ] `allow.sh` adds the rule and `test_allow_coverage.py` passes with the research agent's call; every list that names the always-allowed scripts (`allow.sh` header, `commands/init.md`, `commands/upgrade.md`) names `decided.sh`.
- [ ] (respec 1) `agents/research.md` and `templates/QUESTIONS.md` state the same rule: call the script for the item's blocks ids, skip the call and write no `Decided so far` lines when `blocks` names no id, at most 3 `Decided so far:` lines, owner's terms, none when nothing bears on the question, drafting continues on a non-zero exit. Review reads both against each other (text no test can run).
- [ ] (respec 1) In `docs/guide.md`, the Agents table's research row and the Answering questions from Discord section say a drafted board item carries the owner's prior decisions on the same ticket or milestone, and the prose under the Files behind the boxes table names `decided.sh` as the script the research agent calls. Review reads each against the code (doc text no test can run).
- [ ] No migration or `stateVersion` change is needed: an existing board and `board.py`'s tests pass unmodified.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-28

- Underspecified: the design source named `## Owner decisions`, which holds still-open choices; the docs sites named a guide statement that does not exist; the `board.py` import path, the glossed `blocks` tokenization, and an item with no `blocks` ids were left to guess.
- Changed: the design source is `## Defaults` with a stated entry rule and Owner decisions excluded (criteria 1-2, Diagram); Scope Docs names the guide's research row, Discord section, and the prose under Files behind the boxes, with README unchanged (criterion 8); Scope states the `../bot` import and the comma-then-first-token rule (criterion 3) and the skip on empty `blocks` (criterion 7).
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-28 (review)

Findings: review-6 at tip 2bf8241: the implementer's mutation record does not match `mutation-items.sh`; `templates/QUESTIONS.md:35` contradicts `agents/research.md` (criterion 7).

### Required fixes

- [ ] tests/acceptance/test_decided.py:83 - Re-run the mutation breaks against the final test file and record one row per item that `mutation-items.sh` prints, each with the item's own failing line: 83; 104 (ARCHIVE.md not read fails here, not at 105); 112 rows `ENG-3` (missing design file exits 1, which fails 83 inside the row), `ENG-99` and `backlog` (when no row matches, `milestone_of` returns the last data row's milestone, ARCHIVE's `M1`: `[]` becomes 3 design lines at 113); 127 (raw glossed value; only first comma part); 135/136 every row including `()` (drop the `$# -ge 2` check: exit 1, not 2); 142 and 143. Rewrite or delete any row no break fails, keeping one none, one unknown-id and one missing-file case for criterion 2.
- [ ] templates/QUESTIONS.md:35 - (text) Replace "Nothing relevant, or `blocks` names no id: no lines, no call. A non-zero exit from the script does not stop the draft." with "Nothing relevant: no lines. `blocks` names no id: no call and no lines. A non-zero exit from the script does not stop the draft."
