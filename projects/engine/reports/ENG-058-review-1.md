# ENG-058 review 1

Verdict: REQUEST CHANGES
Branch: eng-058-handoff-filing-order-in-final-summary, tip 8b79e764a346fc9d194d6b6efe57ae0ef9a71ba9, base origin/main (merge-base 918c29d8f51a4ec7da255f8349cd25e18b65a600)

## Blocking findings

1. commands/manage.md:766 - invariant (Rules agree across agents) - (text) - Handoffs now says every
   handoff item is filed "at the step Final summary gives for it", and its own list includes "a required
   `/code-factory:upgrade`". But Load state (commands/manage.md:26-29) files that item under `claude -p`
   while loading state, before the lock is taken, and then stops with `blocked: state upgrade required`.
   That path never runs the Final summary, and Final summary step 4 assumes a held lock, a run log, and a
   built message. Load state's pointer "(Mode: `drive`, Handoffs)" now leads to a filing moment that
   never comes on that path, so a reader who follows it defers a filing that never happens. At the base,
   Handoffs named no moment, so the diff introduces this contradiction.
   Direction: in commands/manage.md:766, replace
   "is filed as a `kind=handoff` item, at the step Final summary gives for it: a terminal pick"
   with
   "is filed as a `kind=handoff` item, at the step Final summary gives for it, or, for a required upgrade found while loading state, at once before the pass stops (Load state): a terminal pick"
   (rewrap to about 100 columns; the current line 766 runs about 140). Facts to keep: filed as a
   `kind=handoff` item; at the Final summary step; only what the board does not already carry; the
   item list that follows is unchanged.

## Spec gaps

None.

## Acceptance criteria

- Final summary places the handoff filing after the message is built and before the `ended` line and
  the state commit: **pass** (step 4, between step 3 build and steps 5 `ended` and 6 commit).
- Base reading recorded: **pass**. The implementer report quotes the base Final summary at 918c29d.
  I checked it with `git show 918c29d:commands/manage.md`: there are 7 steps with no filing, and
  Handoffs names no moment. The changed prose is quoted too.
- Filing only in a drive pass with `questionBoard` true, and a skipped item is not filed twice:
  **pass** ("Other modes, and `questionBoard` false, skip this step"; "skipping any the closing board
  check routed or `$B list` shows open").
- (respec 1) Failed filing: **pass**. The item stays under Needs you without a `Q<n>`, the `issue:`
  line lands before `ended` (step 4 precedes step 5), and the message gets the Factory issues bullet.
  The commit-failure "one allowed exception" sentence is unchanged and now points at step 6.
- (respec 1) Message amended with each filed `Q<n>` before `ended` and the commit: **pass**.
- Every statement in `commands/` of the mode-end order agrees: **pass**. I checked lines 64 (phase
  paragraph), 223-224 (run log `ended`), 364 (closing board check), 747 (terminal pick), and 832
  (open-PR pass step 7, now lists the handoff filing). None puts the filing after the commit or before
  the message is built. commands/upgrade.md:10 and pipelines/retro.md:5 give no order and agree.
- CHANGELOG.md `## Unreleased` entry: **pass**. It is accurate against the changed text.
- No INVARIANTS.md regressions: **fail**. See finding 1 (Rules agree across agents).

## Invariants touched

- Rules agree across agents: does **not** hold (finding 1). Every other statement of the mode-end order
  agrees.
- Merging stays gated: holds. The diff adds no gh pr call.
- Plugin paths stay portable: holds. The diff adds no path.
- State upgrades are never skipped: not touched. The diff changes no REPO.md field, state format, or
  layout. The handoff item format is unchanged.

## Linter

I ran `commands.lint` in the scratch: exit 0 with no output. The diff touches no script, so lint does
not exercise it.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so I skipped this section.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- commands/manage.md:235: step 4 says "`$B list` shows open". Handoffs and Question board Filing say
  "shows open for the same action" / "for the same task or milestone". The shorter form reads the same
  in context. Adding "for the same action" would match Handoffs word for word.
- commands/manage.md:833: the open-PR step 7 line runs past the file's usual width. The base line had
  the same overflow.

## Coverage

- Reviewed: the full diff (commands/manage.md, CHANGELOG.md), plus the manage.md Load state, Manager
  lock, Run log, Final summary, Commits, Question board, Mode: `drive` (terminal conditions, Handoffs),
  Open-PR pass, and Stale PR body sweep text.
- Searched for "final summary" and "handoff" across agents/, commands/, pipelines/, references/,
  docs/, scripts/, and README.md.
- REPO.md Review checklist: I applied Every diff and Engine prompts. No REPO.md field, template, or
  state format changed, so no migration is needed. No `REVIEW.md` exists in the code repo.
- Not applicable: Scripts, Bot, and Hook sections, tests (prose-only Bug), and the LSP.
