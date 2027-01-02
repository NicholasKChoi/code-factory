# manage.md: Backlog intake

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

### Backlog intake

`$FACTORY_DIR/BACKLOG.md` holds work no ticket has taken up, one bullet per item. When an agent reports
out-of-scope findings (a bug, missing test, or follow-up outside its ticket), append each one there
as a bullet with the file, the evidence, and the reporting ticket, unless the finding matches an
existing item. Such a bullet starts with the marker `[follow-up <id>]`, `<id>` being the reporting
ticket, so triage can group it (Follow-ups, below); a tag written later goes before the marker.
Items from discovery, a retro, the owner, or the question bot carry no marker.

A finding matches an item by file and symbol, never by wording or title similarity alone. Decide it
with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py" match "$PROJECT_DIR" '<finding text>'`, the
finding passed as one literal argument. It compares the BACKLOG.md bullets, the open tickets of every
project, and the open board items (the last only when `questionBoard` is true) under the match table
its header states, and prints `match backlog <line>`, `match ticket <id>`, `match board Q<n>`, or
`file`. Exit 2: the state is unreadable; log an `issue:` line and file the finding.

On a match, write no new bullet. When the match is `match backlog` and the finding carries evidence
the bullet lacks (another reporting ticket, another file or symbol), add that evidence to the bullet.
When it is `match ticket` or `match board`, skip the finding and edit neither.

A tag assigns an item to a pipeline: `(milestone)`, `(standalone bug)`, `(standalone chore)`,
`(debug)`, or `(docs)`. A bullet's tag is what `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py" tag '<bullet line>'`
prints (`none`: untagged). Each
pipeline's first stage pulls its tagged items without asking, so the owner can start work by tagging
an item by hand. An untagged item only gets the triage question. Items the owner files from Discord (`/bug`,
`/chore`, `/docs`, `/feature`; the question bot writes them) arrive tagged and uncommitted: commit them with the next state commit.

**Triage**: each untagged item gets one owner question,
`A) standalone bug | B) standalone chore | C) debug: cause unknown | D) milestone | E) docs | F) drop`,
with a recommendation: a bug when behavior the owner sees is wrong and the cause is plain, debug when the
cause is unknown (above all a bug seen only in a deployed environment), a chore only when nothing the
owner or a user sees changes (rendered output, copy, a message, owner-visible script output) and no
pre-existing test assertion changes, milestone when it adds visible behavior however small or needs a
design, docs when only a doc is missing or wrong. A or B also recommends a
Priority (ticket template). Intake (below) asks them. An answer A to E writes its tag at the start of
the bullet (A or B adds `Priority: <p>` after it); F deletes the item. The item's pipeline then pulls
it: standalone and docs at the next `run`, debug at the next `next`, milestone at its stages 0 and 2.

**Follow-ups**: untagged items with the same `[follow-up <id>]` marker get one triage question
together, never one each: `<id> follow-ups: <k> items`, its body listing each item with its
recommendation, and options `A) Keep defects only | B) Triage each | C) Drop all`, recommending A
(C when no item is a defect). An item is a `defect` when it shows behavior that is wrong now: an
action that fails, is unsafe, or gives a wrong result, a crash, a race, or lost data; its
recommendation is then the tag the Triage rule gives (A, B, or C there). Every other item is a
`nit`: wording, logging, naming, two statements that disagree without changing behavior, pinning
output in a test, or a leftover that harms nothing. Answer A tags each defect with its
recommendation and deletes each nit; B removes the marker from each item, so each gets its own
triage question at the next intake; C deletes them all. One grouped question counts as one against
`$B free`. With `triage.auto: true`, a group with no nit is tagged without asking, and a group with a
nit is still asked.

With `REPO.md` `triage.auto: true`, tag each untagged item with the recommendation instead of
asking, and log `triage: <item> -> <tag> (auto)`. A drop recommendation is still asked, and so is
every item the milestone discovery scanner filed untagged (it adds scope; `discovery.autoFile`
decides those).

**Intake**: in a pass that holds the manager lock, intake runs exactly once, at the point the list
below gives for its mode, over every untagged item in the backlog, not only items filed this pass; a
mode the list does not place it in (`babysit`, a named `debug` or `retro`) does none. With `triage.auto`, tag each item it may tag; otherwise,
with `questionBoard` true, file one triage question per item not already on the board, at most
`$B free` of them (all when it prints `none`), bugs first, then by recommended Priority, then
oldest first (research `frame` drafts them together, one launch for the batch), each with
`backlog=<its line>` and the option labels above word for word, so a script applies a tap (Question board, Filing). The rest stay
untagged in BACKLOG.md and are counted as queued; a later pass files them as answers free slots.
With neither, an interactive session asks
them in chat and a drive pass leaves them. Intake never waits on an answer. Where it runs:

- `run` (picked or named): at step 0, after reconcile (0.1 to 0.5), so an item whose ticket just
  merged or that has a row is not asked again.
- `discover` (picked or named): at `${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md` step 4, after the
  scanners filed their items, so the new items reach the board the same pass.
- `merge` picked by `next`: after its reconcile (Mode: `merge` step 2), once; the `then:` mode it
  goes on with runs none.
- `milestone <id>`, `debug`, or `retro` picked by `next`: right after the lock, before the mode's own
  steps, except a drive's terminal `retro` (next bullet). Named `milestone <id>`: at stage
  `0 criteria` when it starts a milestone, and otherwise never. Named `debug` or `retro`: never.
- A drive's terminal pick that holds the drive lock (`retro` at milestone close, a `new milestone`
  stop): before the drive ends. For the terminal `retro` with open-PR pass candidates (Mode:
  `drive`, Open-PR pass), that is after the pass's reconcile, once. A pick that takes no lock
  (`next`'s "no active milestone" stop, a drive's `no milestone` terminal) does none.

A pick other than `run` gets intake only, not `run`'s reconcile, with two exceptions, each running
`run`'s reconcile first, then intake once: a drive's terminal `retro` with open-PR pass candidates,
and `merge` (Mode: `merge`). A
pass whose pick changes mid-pass (`milestone M1 -> run`) still does intake once, and milestone stage 0
files no second question for an item that intake already filed or tagged in this pass.

A pass that does intake and keeps a run log appends one line per pass, even when no item was
untagged: the line `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py" tally <found> <tagged> <filed> <asked> <left> <queued>`
prints (the script's header defines the six counts); and one `triage:` line per item, `triage: <item> -> <tag>
(auto)` for a tag or `triage: <item> -> Q<n> filed` for a question.
