# ENG-335: Cap open triage questions, file the overflow as one digest, and make `triage.auto` a per-tag map

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M8
- **Priority**: high
- **Risk**: high
- **Invariants**: No owner answer is lost (`bot/board.py` `digest` changes, and the board is only read and written through its API); State upgrades are never skipped (`templates/**`, `migrations/**`); Rules agree across agents (`references/**`, `pipelines/**`); Plugin paths stay portable (prose calls `${CLAUDE_PLUGIN_ROOT}/scripts/triage.py`); Merging stays gated (`scripts/**` add no merge step)
- **Unverified assumptions**: none
- **LOC estimate**: 560, one unit (`scripts/triage.py` list, apply, slot and REPO.md readers ~280; `scripts/answers.py` digest rule and the split `tag_item` helper ~90; the migration ~90; `scripts/backlog.py` tally header and marker handling ~10; `bot/board.py` `digest` marker rule ~5; template lines ~20; prose is extra). The REPO.md map replaces a boolean that `references/manage/intake.md` reads, so the template, migration, script, and prose rewrite cannot land apart: a migrated `auto: true` repo would read a map the prose does not know.
- **Depends on**: ENG-331, ENG-332
- **On merge**: none
- **Source**: M8.4, M8.6, M8.3; design/M8.md C5 (triage and autoAccept fields), C7, C8, Layouts (migration for 025), Behavior rules "triage apply" and "digest answer"

## Context

Backlog intake files one owner question per untagged item, so a run of new items floods the board, and `triage.auto` is one all-or-nothing boolean. M8 moves the intake decision table into `scripts/triage.py` (auto-tag per tag and confidence, single questions up to `triage.maxOpen`, one digest item for the overflow, the rest queued) and adds the digest's answer rule to `scripts/answers.py`, so an owner tap on "Accept all recommended" applies every entry with no manager session.

## Scope

All paths are at `origin/main`. The design names the migration (new) `025-triage-autoaccept.py`; its number is the next after origin/main's highest `migrations/NNN-*` when this is built (ENG-332 may take 025 first; never a taken number).

`bot/board.py` (respec 1):
- `digest` names a BACKLOG.md item by its text with a `[triage each]` marker at the bullet's start removed, whitespace aside as today. A marked bullet and the same bullet unmarked have one digest, and a bullet without the marker keeps the digest it has at the base, so board items already filed with `backlog:` still match. Every digest of a BACKLOG.md item goes through it: `backlog_digest` (`board.py add backlog=<line>`), the `answers.py` helper below, and `triage.py list`/`apply`. The docstring and the module header's `backlog` sentence say the marker is ignored.

`scripts/triage.py` (new; the header states the contract below; stdlib only; reads the board through `bot/board.py`, BACKLOG.md through `backlog.blocks`):
- `triage.py list <PROJECT_DIR>`: one stdout line per untagged BACKLOG.md item, in file order: `<digest> line=<n> board=<Q>|- each=yes|no followup=<id>|- <first 160 chars>`. `board` is an open or queued board item that names the digest, in its `backlog` field or in a `digest` entry. `each` is yes when the bullet carries the `[triage each]` marker. `followup` is the `[follow-up <id>]` marker's id.
- `triage.py apply <PROJECT_DIR> <recs.json>`: recs.json is a list with one object per item the manager recommends: `digest`, `tag` (`bug`, `chore`, `debug`, `docs`, `milestone`, `drop`), `confidence` (`high`, `standard`, `low`), `priority` (`blocker`, `high`, `medium`, `low`; bug and chore only), `summary`, `reason`, `scope` (bool; true marks an item the milestone discovery scanner filed untagged). The manager holds the manager lock. Entries are processed sorted bugs first, then priority (blocker, high, medium, low, none), then BACKLOG.md line; each takes the first row that holds:
  1. its digest names no untagged item: no action, prints `skip: <d> not in the backlog`;
  2. the item carries a follow-up marker: no action, prints `skip: <d> follow-up`. Follow-up groups are still tagged or filed by the manager (manage.md Follow-ups); a group is auto-tagged only when it has no nit and each defect's tag and confidence are in `triage.auto`, and otherwise its one question counts as one single slot, filed only while the `slots:` line below shows one to spare;
  3. the digest is already on the board (open or queued): no action, prints `left: <d> Q<n>`;
  4. `confidence` is in `triage.auto[tag]` and `scope` is not true: the tag is written (a drop deletes the item) exactly as an `answers.py` triage tap writes it: recs tag `bug` is `(standalone bug)`, `chore` is `(standalone chore)`, `debug`, `docs`, `milestone` are themselves, with `Priority: <p>.` for bug and chore (respec 1), prints `auto: <d> -> <tag> (auto, <confidence>)`;
  5. single slots remain: no action, prints `ask: <d> <tag> <confidence>`, and the manager files the question;
  6. no triage digest is open or queued, `each` is no, and fewer than `DIGEST_MAX` (6, from the board) entries are in it: the entry goes into the one digest;
  7. otherwise: no action, prints `queued: <d>`.
- Single slots = `triage.maxOpen` minus the open single triage items (board class `triage` through `board.item_class`, follow-up group questions included, digest items excluded), capped by the board's free slots (`board.py free`; none = no cap). `maxOpen` none or 0 means only the board's free slots cap. A digest is filed only when free slots are none or at least one after the asks; otherwise its entries go to row 7. The digest is filed with `board.add` under the board lock as one item: kind `decision`, `blocks: backlog`, question `Backlog triage: <k> items`, options exactly `A) Accept all recommended: <k> items as listed | B) Ask me one at a time | C) Drop all`, recommendation `A: ...`, a `digest` field `<d>=<tag>[/<priority>] ...`, and a body of one line per entry (the summary and the reason, in the owner's terms). It prints `digest: Q<n> <k> items`. Tags are written only after the board write succeeded, so a board lock that cannot be taken writes nothing.
- Stdout order: the per-entry lines in processing order, then the digest line, then `slots: <n>` (single slots left after the asks, `none` when uncapped; this line is added here so the manager can tell whether a follow-up group question may be filed), then, last, the `backlog.py tally` output (`found`: entries plus the untagged items the file left out, `tagged`: auto, `filed`: one for a digest, `asked`: ask lines, `left`: row 3 lines, `queued`). It commits nothing; the pass's state commit does. Exit 0; 1 on a malformed recs file, an unreadable state file, or an unreadable `triage` block (nothing written, the message on stderr); 2 on usage.
- `triage.auto` and `triage.maxOpen` come from FACTORY_DIR (grandparent of PROJECT_DIR) REPO.md. The legacy `auto: true|false` reads too: `true` as the migrated map below, `false` as every list empty. A tag key missing from the map is `[]`; a missing `maxOpen` is none. A map value that is not a list of `high`, `standard`, `low` is exit 1 naming the field.

`scripts/answers.py`:
- A new rule in `act`, before the `backlog` rule, for an item with a `digest` field answered with one of its options (the label test `label()` already applies). Label `accept all recommended`: for each entry, the tag (with `Priority: <p>.` for bug and chore when the entry has a priority and the item states none) or, for drop, the deletion. `tag_item` is split so one helper takes (digest, tag, priority) per entry; the existing `backlog` rule calls it with the priority read from `recommendation` as today and its results are unchanged. Stdout detail `digest <k> tagged, <j> dropped, <m> gone`. Label `ask me one at a time`: `[triage each] ` goes at the bullet's start, after the bullet's `- `; a bullet that already carries it is left as it is (never a second marker); detail `<k> items to ask one at a time`. Label `drop all`: every entry's item deleted; detail `<k> dropped`. (respec 1) Only an entry whose digest matches no untagged item counts as `gone`; it stops nothing. Any other failure of an entry (two or more untagged bullets share its digest, or the BACKLOG.md write finds no item to replace) stops the rule: it returns no detail, so the digest item stays on the board with its answer, for a re-run or a manager; entries written before it stay written. A re-run finishes the rest: an entry the first run tagged or dropped is no longer an untagged item and counts as `gone`, and one it marked still matches (the digest ignores the marker) and is left as it is. When every entry is applied or `gone`, the digest item is deleted, also when every entry was gone. A free-form reply is left for a manager, as any prose answer is.
- The Triage question's tag and drop (the `backlog` rule) remove a `[triage each]` marker from the bullet they tag or drop.
- `backlog.tag` must return the same tag for a bullet with the marker as without; its header and `scripts/next.py`/`run-pass.py` readers of "untagged" see a marked bullet as untagged. Its `tally` header changes to say a digest counts once in `filed`, like a follow-up group's question.
- Header comment of `answers.py` lists the new rule.

`templates/REPO.md`: replace `triage.auto: false` with the design's C5 block: `triage.auto` a map with keys `bug`, `chore`, `debug`, `docs`, `milestone`, `drop`, each `[]`, `triage.maxOpen: 5`, and a new `autoAccept:` block after `triage:` with keys `triage`, `digest`, `confirmation`, `decision`, each `""`, with the comments of the design's C5 (the `milestone` key says a milestone discovery item is never auto-tagged). Bump `stateVersion` to the migration's number.

New migration `NNN-triage-autoaccept.py`, `required: no`, `unattended: yes`, header with contract, usage `<state-dir>`, modelled on `migrations/024-board-answer-fields.py` and the earlier REPO.md-block migrations (`migrations/003-discovery.md` shows the shape). It edits FACTORY_DIR REPO.md by text, preserving every other line. Input form to result:
- `triage:` with `auto: false` or no `auto`: the C5 map, every list `[]`, and `maxOpen: 5`;
- `auto: true`: `bug`, `chore`, `debug`, `docs`, `milestone` each `[high, standard, low]` and `drop: []` (today's behavior: every recommendation but a drop), and `maxOpen: 5`;
- `auto` already a map: kept; `maxOpen: 5` added when missing;
- `maxOpen` present: kept;
- no `triage:` block: the whole block goes before `discovery:`, else at the end of the frontmatter;
- no `autoAccept:` block: the C5 block goes after `triage:`; present: kept.
Output prints one line; a REPO.md that is already in the new form is left byte-identical; exit 1 when the frontmatter cannot be read (nothing written), 2 on usage. The migrated file is read by `triage.py` (above) and by the later `board.auto_accept` reader.

Prose, edited to call the scripts instead of describing the table (each statement below becomes untrue or obsolete):
- `references/manage/intake.md`: Triage and Intake. The per-item "file one triage question... at most `$B free`" and "With `triage.auto: true`" passages (and the same `triage.auto: true` sentence in Follow-ups) are replaced by: call `triage.py list`, draft each recommendation with its confidence (research `frame` for the `ask` ones, as today), write `$FACTORY_DIR/scratch/triage.json`, run `triage.py apply`, file each `ask` item with `backlog=<line>` and its `priority`, and keep the run-log lines (`triage:` lines now come from `apply`'s stdout; the tally is its last line). It states the confidence rules: a `high` drop is an exact duplicate (`backlog.py match` hit) or an item an open GitHub issue already tracks; `scope: true` for milestone-scanner items. The file stays within its cap in `tests/acceptance/test_load_budget.py`, which is not raised (PROJECT.md Decisions).
- `pipelines/discovery.md`: "Milestone items add scope, so `triage.auto` never tags them" now says the manager marks them `scope: true` so `apply` never auto-tags them; the step 4 text on intake keeps what it says about the same pass.
- Statements that every untagged item gets its own triage question (respec 1; an item may now be auto-tagged, queued, or in a digest). The search over `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `templates/`, and the top-level readme (no hit there) for `triage` found these sites; each is re-read against the new flow and edited only where it says a question is always filed:
  - the discover rows of `pipelines/standalone.md`, `pipelines/docs.md`, and `pipelines/milestone.md` ("its items get triage unless `discovery.autoFile` takes them");
  - the NEEDS_DESIGN sentences "file its triage question recommending milestone" in `pipelines/standalone.md` and `pipelines/docs.md`;
  - `pipelines/milestone.md`: the `0 criteria` row ("any triage question intake has not filed"), stage 0's "they are asked at the next triage", and the stage 0 text that files the criteria "together with any triage" question;
  - `pipelines/discovery.md` steps on items "that would get a triage question" and the recommendation "so the triage question carries it";
  - `docs/guide.md`: the discovery paragraph saying "the rest get a triage question";
  - `templates/REPO.md` `discovery.autoFile` comment ("the rest get the triage question").
  `references/manage/questions.md` Filing ("On a triage question for one backlog item add `backlog=`") and Owner answers ("A backlog triage item: routed per Backlog intake") stay true and are not edited; `agents/discovery.md`'s `askSlots` is out of scope below.
- `docs/guide.md`: the `① triage` row of the stage table and the paragraph that says `REPO.md` `triage.auto: true` tags items with the recommendation; both now describe the per-tag confidence map, the `maxOpen` cap, and the digest.
- `bot/board.py` header: the `backlog` field's "digest of the item's text" sentence (above).
- `scripts/backlog.py` header (`tally`'s `left` and `queued`) and `templates/QUESTIONS.md` needs no edit beyond the digest count above (ENG-332 documents the `digest` field).
- `commands/init.md`: searched for `triage` and a REPO.md field list; its step 2 starts from the template and lists no triage field, so no edit.

Tests (follow `tests/acceptance/test_answers.py` and `fixture.py` `ScratchCase`/`Scratch`): new `tests/acceptance/test_triage.py`, new `tests/acceptance/test_triage_migration.py`, additions to `test_answers.py` and `test_backlog.py`. Existing tests: a test that pins the template's `triage` block or `stateVersion` gets the new expected value (the migration test asserts `stateVersion` is at least its own number, never equal, per LESSONS); any other test keeps its assertions. `test_answers.py`'s copies of `templates/QUESTIONS.md` as a board must still pass with the `digest` field from ENG-332.

**Out of scope:** the `autoAccept` reader and the auto-answer behavior (`board.auto_accept`, `Sync.autoaccept`, Override); follow-up group filing through `apply` (row 2 only skips); the board fields and their migration (ENG-332); the answer log (ENG-331); this project's own REPO.md (the migration upgrades it); `agents/discovery.md`'s `askSlots` rule.

## Diagrams

```mermaid
flowchart LR
  M[manager intake] -->|list: untagged items| TR[triage.py]
  M -->|apply recs.json| TR
  TR -->|auto-tag, after board write| BL[BACKLOG.md]
  TR -->|digest item, ask slots under board lock| Q[QUESTIONS.md]
  Q -->|tap on a digest option| A[answers.py digest rule]
  A -->|tag, drop, or mark triage each| BL
  R[REPO.md triage map, maxOpen] --> TR
```

## Acceptance criteria

Each row of the decision table is a case in `test_triage.py` that fails at the base (`triage.py` does not exist).
- [ ] `apply` takes the first row that holds for each entry: a test per row 1 to 7, with the stdout line form of that row (`skip`, `skip`, `left`, `auto`, `ask`, digest filed, `queued`), and a mutation that swaps row 4 and row 5 order fails the row 4 case. Entries are processed bugs first, then by priority, then by line: a test gives them in the opposite order in the recs file and the asks go to the bugs.
- [ ] With `maxOpen` 5, 3 open single triage items, 10 untagged entries, and no `triage.auto` match (the board's own cap not binding): 2 `ask`, 6 entries in one digest item, 2 `queued`, and the digest item has the C6 shape (kind `decision`, `blocks: backlog`, the three option texts, a `digest` field of 6 entries). The digest item does not count as a single triage item in a later `apply`.
- [ ] Running `apply` twice with the same recs file files no second digest: the auto-tagged items are gone (row 1), the asks are on the board (row 3), and an existing digest (open or queued) sends overflow to `queued`.
- [ ] With the board lock held by another process, `apply` exits 1 and no BACKLOG.md item is tagged or deleted.
- [ ] An entry whose item carries `[triage each]` never goes into a digest: it is `ask` while a slot remains, else `queued`.
- [ ] A `scope: true` entry is never auto-tagged, whatever `triage.auto` holds. With `maxOpen` none or 0, only the board's free slots cap the asks; a digest is not filed when the board has no free slot after the asks, and its entries are `queued`.
- [ ] The last stdout line is the `backlog.py tally` line with counts matching the lines above it: `found` counts an untagged item the recs file left out, and the `slots:` line precedes it. A malformed recs file, an unknown tag, and an unreadable `triage` block each exit 1 with nothing written; a bad argument list exits 2; `list` prints the documented line per untagged item with `board`, `each`, and `followup` set for an item on the board, a marked item, and a follow-up item.
- [ ] `triage.py` reads the legacy `auto: true` as the migrated map and `auto: false` as all lists empty (a test per form against the same recs), and reads the map's per-tag lists: a tag is auto only at a confidence its list names.
- [ ] `answers.py`, on a digest item answered `A`, with the full option text, tags each entry (with its priority for bug and chore, none for others), deletes drop entries, counts an entry whose item is gone, prints the `digest <k> tagged, <j> dropped, <m> gone` detail, and deletes the digest item. Answer B marks each entry's bullet `[triage each]` (tag none, `triage.py list` reports `each=yes`); answer C deletes every entry. A digest whose every item is already gone is still deleted with `m gone`. A free-form reply leaves the item as it was. Each label is a case in `test_answers.py`.
- [ ] (respec 1) A bullet marked `[triage each]` by answer B keeps its digest: `triage.py list` prints the same digest for it before and after the marking, `board.py add backlog=<line>` on the marked bullet records that digest, and a later Triage question tap on that item tags it. A second B answer covering the same entry leaves one marker. A test fails if the digest is taken over the marker. A bullet without the marker has the same digest as at the base (a test pins `board.digest` of an unmarked bullet against the base formula).
- [ ] (respec 1) Answer A on a digest where one entry cannot be written (two untagged bullets share its digest) leaves the digest item on the board with its answer and prints no `answer:` line for it; once the duplicate is gone, a re-run applies the remaining entries, counts the entries the first run wrote as `gone`, and deletes the item. A test fails if the first run deletes the digest item.
- [ ] A later Triage question tap (tag or drop) on a bullet that carries `[triage each]` leaves the bullet without the marker; a test fails if the marker stays. Existing `backlog` rule results for a bullet without the marker are unchanged.
- [ ] The migration, run on a REPO.md for each of the seven input forms, produces the result in Scope, leaves every other line unchanged, and a second run is byte-identical; a REPO.md whose frontmatter cannot be read exits 1 with nothing written; the migrated file is accepted by `triage.py`. The test asserts the template's `stateVersion` is at least the migration's number.
- [ ] `templates/REPO.md` holds the C5 block, its `triage.auto` map has every listed tag key and `maxOpen: 5`, `autoAccept` has every class `""`, and the repo's migration numbering check (`commands.lint`) passes.
- [ ] `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py` and `-p test_allow_coverage.py` pass with the new script call in `references/manage/intake.md`, and `tests/acceptance/test_load_budget.py` is unchanged.
- [ ] No doc states the boolean form: no file under `references/`, `pipelines/`, and `docs/` describes `triage.auto` as `true` or `false`, and `docs/guide.md` names the `maxOpen` cap and the digest (review reads the prose against `triage.py`).
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2027-01-01

- Underspecified: whether a marked bullet's digest includes `[triage each]`, which failures of a digest entry count as `gone`, the recs-tag to backlog-tag mapping, and the full list of prose sites that say every item gets a question (`pipelines/milestone.md` was missing).
- Changed: `board.digest` ignores the marker (new `bot/board.py` Scope line and criterion); only "no matching item" is `gone`, any other entry failure keeps the digest item for a re-run (new criterion); row 4 states the tag mapping; the prose list names every site the search found.
- Branch work: none (no branch yet).
