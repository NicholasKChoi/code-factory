# ENG-080: Match new backlog findings to existing items by file and symbol

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 40 (prose in commands/manage.md Backlog intake, pipelines/discovery.md step 2, agents/discovery.md intro and standalone Issues bullet; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #48; discovery standalone 2026-11-15

## Context

BACKLOG.md held three duplicate pairs (`graph.sh list`, the drive-loop `sleep 20`, `gh pr edit`). commands/manage.md, Backlog intake, says only that an out-of-scope finding is appended "unless a ticket or backlog bullet already covers it", so the manager compares prose, and two agents describing the same defect in different words both get filed. The same prose test is restated in pipelines/discovery.md step 2 ("already covers it") in agents/discovery.md's opening paragraph ("skip anything they already cover", read against BACKLOG.md, the open tickets' titles, and QUESTIONS.md), and a second time in agents/discovery.md's standalone scanner, the "Issues" bullet ("Every one that no BACKLOG.md bullet, ticket, or open board item covers is an item").

Not every finding names a file. The standalone scanner reports open GitHub issues (evidence: an issue number), base-branch CI failures (a run URL), and dependency alerts (an alert id). A rule that matched by file alone would file an issue that a bullet, ticket, or board item already carries every time the scanner reports it, since the `issue` watermark only limits re-scans and a `maxItems` cut leaves issues above it to be reported again. The change is prose only and alters no behavior the owner sees in a delivered product; it changes how the manager and the discovery agent decide that an item is already covered.

INVARIANTS.md "Rules agree across agents" applies: the cover test is one rule stated in a command, a pipeline, and an agent, and a stale restatement is that entry's likely break.

## Scope

- commands/manage.md, `### Backlog intake`, the first paragraph: replace the bare "already covers it" test with a file-and-symbol match rule. Candidates are BACKLOG.md bullets, open tickets (any row in a project's TASK-GRAPH.md that is not `integrated`, `superseded`, or `discarded`), and open board items. Board items are candidates only when `PROJECT.md` `questionBoard` is true; with it false there are no board items to compare. The text compared is: for a bullet, the whole bullet; for a ticket, its title and its Scope section; for a board item, its title and body. A symbol is a function, type, constant, command, or flag named with its file. Wording or title similarity alone is never a match. The rule covers these cases:
  - Finding and item name the same file and share at least one symbol: match. With several symbols on either side, one shared symbol in the same file is enough.
  - Same file, both name symbols, no symbol in common: no match, filed.
  - Finding names a symbol in a file, the item names only that file (no symbol in it): no match, filed.
  - Finding names only a file, the item names that file plus a symbol in it: no match, filed.
  - Both name only the same file, neither a symbol in it: match.
  - Finding and item share no file and no identifier from the case below: no match, filed.
  - A finding or item naming several files is compared file by file; a match on any one file is a match.
  - Finding names an external identifier (a GitHub issue number, a CI run URL, or a dependency alert id), and the item names the same identifier (for a bullet or ticket, in its text or its `Source`; for a board item, its title or body): match, whatever files either names.
  - Finding names no file and no such identifier (a milestone idea, say): no match, always filed.
- Same paragraph, the outcome on a match: no new bullet. When the cover is a BACKLOG.md bullet and the finding carries evidence the bullet lacks (another reporting ticket, another file or symbol), that evidence is added to the existing bullet. When the cover is a ticket or board item, intake skips the finding and edits neither.
- pipelines/discovery.md step 2 restates "skip it when a BACKLOG.md bullet, an open ticket, or an open board item already covers it": point it at the Backlog intake match rule instead of restating a test, keeping the separate low-confidence skip.
- agents/discovery.md, the opening paragraph ("read ... the open tickets' titles ... and every `projects/*/QUESTIONS.md` first, and skip anything they already cover"): the agent reads the compared text the rule names (open tickets' title and Scope, not titles only, and each ticket's `Source` for the identifier case) and skips an item by the Backlog intake match rule. QUESTIONS.md entries stay a separate skip source for the discovery agent (a pending question is work already raised), compared by the same file-and-symbol rule; Backlog intake itself does not read QUESTIONS.md. The agent prompt points at commands/manage.md Backlog intake (via `${CLAUDE_PLUGIN_ROOT}/...`) or states the rule in words that agree with it.
- agents/discovery.md, the standalone scanner's "Issues" bullet ("Every one that no BACKLOG.md bullet, ticket, or open board item covers is an item, owner-authored proposals included"): an issue is skipped only by the Backlog intake match rule, which for an issue means the identifier case (an item naming the same issue number); the bullet points at that rule instead of stating its own test. Its "never 'already filed'" clause (an open issue is not itself a cover) and the `issue` watermark sentence ("reported, covered, or not work") stay, with "covered" read as covered under that rule. The CI and Dependencies bullets get the same pointer only if they state a cover test of their own.
- Other restatements: grep `agents/`, `commands/`, `pipelines/`, and `references/` for the bare word "cover" and its forms (`git grep -n -i -w -E 'cover|covers|covered|covering'`), plus the out-of-scope append. Fix any that state a cover test for backlog intake or discovery that disagrees with the rule; leave pure pointers to Backlog intake alone (example: pipelines/retro.md step 3 already routes through Backlog intake). At the base the hits that are cover tests are commands/manage.md Backlog intake, pipelines/discovery.md step 2, and agents/discovery.md's opening paragraph and Issues bullet. The rest use the word for unrelated rules and stay; examples at the base: agents/acceptance-test.md and agents/suite.md (a ticket's rule for existing tests), agents/tech-lead.md (`symbols` entries, gates, the type checker), agents/planner.md and pipelines/milestone.md (exit-criteria coverage), agents/implementer.md, agents/ticket.md, agents/review.md, agents/spec-gate.md (tests), commands/init.md, commands/manage.md outside Backlog intake (allow rules, commit messages, milestone coverage, drive steps), pipelines/discovery.md's scanner table and step 4, and references/common.md.
- CHANGELOG.md: one entry under `## Unreleased`.

**Out of scope:** removing the existing duplicates from BACKLOG.md (state-dir data, not the plugin); a script that checks for duplicates; any REPO.md field or format change (so no migration and no `stateVersion` bump); changing triage, tags, or where intake runs.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 2) commands/manage.md Backlog intake states that a backlog bullet, open ticket, or open board item covers a finding only by the match rule, names the text compared for each (whole bullet; ticket title and Scope; board item title and body), states that wording or title similarity alone is not a match, and states that board items are compared only when `questionBoard` is true.
- [ ] (respec 2) Backlog intake states the outcome of each case: same file and at least one shared symbol (several symbols allowed) is a match; same file with no shared symbol is filed; a symbol finding against a file-only item is filed; a file-only finding against an item naming a symbol in that file is filed; file-only against file-only is a match; no shared file and no shared identifier is filed; multi-file items match on any one file; a finding naming a GitHub issue number, CI run URL, or dependency alert id matches an item naming the same identifier regardless of files; a finding with no file and no such identifier is always filed. On a match no new bullet is written, new evidence is added only when the cover is a BACKLOG.md bullet, and a ticket or board item is not edited.
- [ ] (respec 2) pipelines/discovery.md step 2 and agents/discovery.md (its opening paragraph and the standalone Issues bullet) refer to the Backlog intake match rule and carry no different test; agents/discovery.md reads open tickets' title and Scope and keeps QUESTIONS.md as a skip source under the same rule; the Issues bullet skips an issue only when an item names the same issue number. A search of `agents/`, `commands/`, `pipelines/`, and `references/` for the word "cover" and its forms finds no statement of a backlog or discovery cover test based on prose or title similarity.
- [ ] (respec 2) Every statement of the backlog or discovery cover test under `agents/`, `commands/`, `pipelines/`, and `references/` agrees with the Backlog intake rule (candidates, compared text, case outcomes including the identifier case); none states a narrower or wider test (INVARIANTS.md "Rules agree across agents").
- [ ] CHANGELOG.md `## Unreleased` has an entry for the change.
- [ ] Pre-existing tests keep their assertions; `bash -n` and `shellcheck -S warning` runs are not needed (no script changes), and `python3 -m unittest discover -s tests/acceptance` still passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-17

- Underspecified: Invariants said `none` though the edited paths fall under "Rules agree across agents"; the grep for "already covers" missed agents/discovery.md's "already cover"; the file-only match rule left the symbol-vs-file-only, multi-symbol, and compared-text cases undefined.
- Changed: Invariants set; agents/discovery.md added to Scope with QUESTIONS.md kept as a discovery-only skip source; match rule given as a case list with compared text per candidate kind; evidence edits limited to BACKLOG.md bullets; criteria 1-3 restated and an agreement criterion added.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-17

- Underspecified: the grep terms missed agents/discovery.md's standalone Issues bullet, a second cover test; the match rule filed every finding with no file, so open issues, CI failures, and alerts already carried by a bullet, ticket, or board item would be filed again; board items had no meaning with `questionBoard` false.
- Changed: Issues bullet added to Scope; grep widened to the bare word "cover" with the non-cover-test hits listed as examples; an identifier case (issue number, CI run URL, alert id) added and file-less findings without one are always filed; board items compared only when `questionBoard` is true; criteria 1-4 restated.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 3 - 2026-11-17

- Underspecified: Scope called an open ticket "not `integrated` or dropped", a status TASK-GRAPH.md does not have; the identifier case reads a ticket's `Source` but the agents/discovery.md Scope did not say so.
- Changed: open ticket defined as not `integrated`, `superseded`, or `discarded`; agents/discovery.md Scope states it reads each ticket's `Source`.
- No branch work exists yet; nothing to keep or discard.
