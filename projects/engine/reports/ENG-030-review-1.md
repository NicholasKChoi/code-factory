# ENG-030 review 1

Branch eng-030-drive-triage-every-pass, tip 4276c17421edcf14194ee38f86f12b38bf70a999, base origin/main. Full review (not delta).

**Verdict: REQUEST CHANGES**

All four blocking findings are text-only. Each direction below is replacement text to apply verbatim.

## Blocking findings

1. `commands/manage.md:162` - contract (text) - The first sentence of the new Intake paragraph says "a pass that holds the manager lock triages the backlog exactly once". The list below it then says a named `debug` or `retro` does intake "never", and a named `milestone <id>` does it "otherwise never". Manager lock (manage.md:43) says every mode except `status` takes the lock, so `babysit` and named `debug`/`retro` hold the lock and still do no intake. That makes the rule disagree with itself inside one paragraph, and a model reading only the lead sentence would triage in `babysit` or a named `debug`. Direction: replace the paragraph's first sentence (from "**Intake**:" through "not only items filed this pass.") with:
   "**Intake**: in a pass that holds the manager lock, intake runs exactly once, at the point the list below gives for its mode, over every untagged item in the backlog, not only items filed this pass; a mode the list does not place it in (`babysit`, a named `debug` or `retro`) does none."
   Facts kept: the pass holds the manager lock; intake runs exactly once; it covers every untagged item; not only items filed this pass.

2. `commands/manage.md:183-186` - contract (text) - The count-line format `triage: found <n> untagged, <filed <k> | tagged <k> | left (no triage.auto, no questionBoard) | none to do>` allows one action per pass. Backlog intake itself describes passes this format cannot record:
   - With `triage.auto` and `questionBoard` both on, a drop recommendation or a milestone-scanner item is still asked (manage.md:156-159) while the other items are tagged. That pass both tags and files.
   - In an interactive `run` with neither setting (`run` keeps a run log, manage.md:195), intake "asks them in chat" (manage.md:166), but the only matching alternative is "left (no triage.auto, no questionBoard)", which is false there.

   Criterion 4 requires the line to name the action taken, so the log misreports these passes. Direction: replace the paragraph starting "A pass that does intake and keeps a run log" with:
   "A pass that does intake and keeps a run log appends one line per pass, even when no item was untagged: `triage: found <n> untagged, tagged <t>, filed <f>, asked <a>, left <l>`, where `left` counts items whose question is already on the board and items a drive pass leaves because neither `triage.auto` nor `questionBoard` applies; and one `triage:` line per item, `triage: <item> -> <tag> (auto)` for a tag or `triage: <item> -> Q<n> filed` for a question."
   Facts kept: one line per pass; written even when none were untagged; the untagged count; the filed, tagged, and left outcomes (and "none to do", which becomes `found 0`); both per-item line formats.

3. `pipelines/milestone.md:102-103` - contract (text) - "Backlog intake files the triage questions each pass, so they are already on the board." is false in three cases:
   - With `questionBoard` false there is no board; intake asks in chat or leaves the items.
   - With `triage.auto`, items are tagged, not filed.
   - Backlog intake (manage.md:173-174) says a named `milestone <id>` that resumes past stage 0 does no intake, so "each pass" is wrong for that pass.

   Direction: replace that sentence with:
   "Design approval asks no triage question; backlog intake (manage.md Backlog intake) files, tags, or asks them."
   Facts kept: backlog intake handles the triage questions (which the ticket asks this sentence to say), and stage 1b adds none.

4. `commands/init.md:196-197` - invariant (Rules agree across agents) (text) - "They are triaged at the first `run` (Backlog intake)." is now stale. Under the new Backlog intake, the items init files are triaged by the first manager pass that does intake, which is often a `next`-picked `milestone` or a `discover`, not a `run`. The ticket's grep list left out init.md, and its Out of scope says "init/allow work". The owner's uncommitted init.md edits in the main checkout touch only `### Permissions` (lines 149-175), so this one-line edit does not collide with them. Direction: replace the sentence with:
   "They are triaged by the first manager pass that runs backlog intake (Backlog intake)."
   Facts kept: they are triaged; the pointer to Backlog intake.
   If the manager reads "init/allow work" as excluding this line, route it to BACKLOG.md as an invariant gap instead. It should not be dropped.

## Spec gaps

None blocking. Two items are for the manager:
- The ticket is Type Bug, but the change is prompt prose with no harness that reads it, and the ticket names no regression test. So there is no record of a test failing at the base, which the Bug rule asks for. I am not filing this as a `test` finding, because no setup could produce such a test. Spec-gate accepted the ticket on that basis, and this is noted for retro.
- The ticket says both "intake never waits on an answer" and "with neither, an interactive session asks them". In an interactive session without the board, asking in chat does wait. For a `next`-picked `milestone` that starts a milestone, intake asks triage in chat right after the lock and stage 0 then asks the criteria. That is two waits, which conflicts with criterion 6's "one owner wait". The board case is fine. The owner should decide whether no-board interactive intake for a picked starting milestone defers to stage 0's round.

## Acceptance criteria

1. Rule stated once; callers point at it: **pass with finding 1**. Every caller is a pointer with no copy of the branches: `run` step 0 (manage.md:657), discovery.md step 4, milestone.md stage 0 and the table row, `next` step 3 (manage.md:628-629), and the `drive` pass definition (manage.md:677-678). The rule's lead sentence contradicts its own list (finding 1).
2. Where intake runs: **pass**. manage.md:168-178 covers `run` after reconcile; `discover` at step 4; a picked `milestone`/`debug`/`retro` right after the lock; a named milestone at stage 0 only when it starts a milestone; named `debug`/`retro` never; and no reconcile outside `run`.
3. Terminal pick with the lock does intake and the count line before the drive ends; a no-lock pick does neither: **pass** (manage.md:175-177, 183).
4. One count line per pass, including when none were found and when the pick changes mid-pass; one `triage:` line per item: **fail** (finding 2). The format cannot record a mixed pass or an interactive ask.
5. Never waits, never asks interactively in a drive, never auto-tags milestone-scanner or drop items: **pass**. The existing rules at manage.md:156-159, 162-166, and discovery.md:61 are unchanged. The ticket's "milestone-recommended item" has no stricter base rule than these.
6. Stage 0 files no second question and keeps one owner wait: **pass for the board case** (milestone.md:89-92, manage.md:180-181). The no-board interactive case is under Spec gaps.
7. No doc says triage happens only at reconcile or stage 0, or that a drive leaves items when the board or auto applies: **pass** for the paths the criterion scopes (manage.md, pipelines/, docs/guide.md, README.md). A grep for triage, intake, and untagged across agents/, commands/, pipelines/, references/, docs/, and README.md found nothing left. Out of that scope, init.md:196-197 is finding 4, and milestone.md 1b's new sentence is finding 3.
8. manage.md hunks only in the allowed sections: **pass**. The four hunks are at Backlog intake (Triage paragraph and new Intake paragraph), `next` step 3, `run` step 0, and the `drive` pass definition.
9. `commands.lint` and `commands.unit` pass; CHANGELOG has an entry: **pass**. Lint exits 0 with shellcheck present and silent, and unit runs 71 tests, OK, 18 skipped. See note 1 on the CHANGELOG wording.
10. No INVARIANTS.md regressions: **fail** (finding 4).

## Invariants touched

- Rules agree across agents: **does not hold** until findings 1 and 4 land. finding 1 is the rule disagreeing with itself in one paragraph, and finding 4 is init.md.
- Merging stays gated: **holds**. No gh pr create, ready, or merge call was added.
- Plugin paths stay portable: **holds**. The new path is `${CLAUDE_PLUGIN_ROOT}/pipelines/discovery.md`.
- No owner answer is lost: **not touched** (no bot/** change).
- State upgrades are never skipped: **not touched**. No REPO.md field or state format changed. The run-log line is log text, not a state file format.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

1. `CHANGELOG.md:5-8` says "runs once in every pass that holds the manager lock". That shares finding 1's overstatement: a named `debug`/`retro` and `babysit` do no intake. Suggested wording: "Backlog intake now runs once in every `run`, `discover`, and `next`-picked pass, and in a named `milestone <id>` that starts a milestone (`run` after reconcile, `discover` at its step 4, other picks and a drive's terminal picks right after the lock), over every untagged item, so a `milestone`, `debug`, or `discover` drive pass no longer leaves them. Each such pass that keeps a run log logs a `triage: found <n> untagged, ...` line, plus one `triage:` line per item tagged or filed."
2. Two sentences say the new items "reach the board the same pass": discovery.md:47-49 and manage.md:170-171. Both are unconditional, but that only happens with `questionBoard` true (or never, when `triage.auto` tags them). The ticket's Scope uses the same words, so this is not a finding. A "when `questionBoard` is true" clause would make it exact.
3. The `drive` pass definition (manage.md:677-679) puts "terminal picks included" before "unless the pipeline stage the pick would run ends the drive". That reads awkwardly, because a terminal pick is exactly the one that ends the drive. Intake's own bullet (manage.md:175-177) is clear, so the meaning survives.

## Coverage

Files reviewed:
- The full diff: CHANGELOG.md, commands/manage.md, pipelines/discovery.md, pipelines/milestone.md.
- Context read in full: manage.md Manager lock, Backlog intake, Run log, Mode `next`, `run`, `drive`, `babysit`, `retro`, `discover`, `debug`, and `status`; discovery.md steps 1-5 and First runs; milestone.md stage table and stages 0 and 1b.
- Grepped for triage, intake, and untagged across agents/, commands/, pipelines/, references/, docs/guide.md, README.md, templates/, scripts/, and bot/.

Profile and rules applied: REPO.md Review checklist (Every diff and Engine prompts), INVARIANTS.md, spec-checklist.md, LESSONS.md (its one entry's `Paths:` do not match this diff), and the styleSources (CLAUDE.md, common.md, upgrade.md).

What I could not do:
- No LSP use: the change is prose.
- No UI inspection: `commands.preview` is empty and there is no browser UI.
- No acceptance run (not this gate's job).
