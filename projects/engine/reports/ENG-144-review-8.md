# ENG-144 review 8

- Branch eng-144-fold-mechanical-spec-gaps, tip f0539d22f4bdb387a6b82002b9de17c200c2ed3d, base origin/main (3af2768). Full review (first review of this ticket).
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `agents/spec-gate.md:130` - contract / invariant (Rules agree across agents) - (text) - The new closing sentence "Any other gap stays unmarked." contradicts the sentence five lines up, "Mark gaps only the owner can close as `owner`." Read literally, every non-`mechanical` gap, an owner-only one included, stays unmarked. The ticket Scope (spec-gate Report back bullet) says "Any other gap stays unmarked or, when only the owner can close it, marked `owner` as today", and the implementation dropped the `owner` clause. Why it matters: an owner gap that spec-gate leaves unmarked is no longer sent to the user as a question (manage.md Re-spec route, line 841). The manager re-specs it on `opus` instead, and the ticket agent has to guess an owner decision. Direction: replace `Any other gap stays unmarked.` with:
   "Any other gap stays unmarked, or is marked `owner` when only the owner can close it."
   Facts kept: a gap that is not `mechanical` gets no `mechanical` mark. Fact added back from Scope: an owner-only gap is marked `owner`.

## Spec gaps (NEEDS_SPEC)

None.

## Acceptance criteria

1. (respec 1) ticket.md: every risk, both modes, search and list sites in Scope; "grep and fix each" is not a Scope line; the low self-check is otherwise unchanged: **pass**. See ticket.md:240-246. Line 238 changed only as Scope directs.
2. Re-spec: a finding that names one site triggers a whole-pattern search: **pass** (ticket.md:245-246, referenced from step 2 at :215-216).
3. (respec 1) A `mechanical` gap is applied as its fix plus the pattern search, with no re-exploration; other findings keep step 2: **pass** (ticket.md:215-217). No other Re-spec step tells the agent to re-explore a `mechanical` gap.
4. spec-gate: every missing site in one report (items 2, 11, 17); `mechanical` defined with the three fix kinds and the no-decision condition; exact fix required; `owner` marking kept: **fail**. Items 2, 11 and 17 (:54, :85, :118-119) and the `mechanical` definition (:125-130) pass. The `owner` marking is undercut by the last sentence (finding 1).
5. (respec 1) manage.md defines the condition once in the `ticket` row, drops "gate's own wording fixes", and Owner answers and Re-spec route defer to it; the spec check is kept: **pass** (:872, :612-613, :618-619, :835; the lint and spec check at :846-852 are unchanged).
6. (respec 2) No prompt or doc states a contrary self-check skip, a gap format without the mark, or a different re-spec model: **pass**. I searched agents/, commands/, pipelines/, references/, docs/ and README.md for re-spec model statements, the gap format, "skips this", and "gate's own wording". The only re-spec model statements left are manage.md :613, :618-619, :835 and :872, which agree, and lean mode :910, which is neutral.
7. Pre-existing tests keep their assertions and pass; ticket-lint and commands.lint are clean: **pass**. No file under tests/ is in the diff and no script changed. `commands.lint` exit 0 in the review scratch, with shellcheck present. `ticket-lint.py` on the ticket exit 0. Acceptance was not run by review (common.md, Processes). The implementer records 653 tests OK.
8. No INVARIANTS.md regressions: **fail** (finding 1, Rules agree across agents). The other invariants hold.

### Invariants touched

- Rules agree across agents: **violated** in one place (finding 1). Otherwise the `mechanical` mark, its handling in ticket.md, and the model condition in manage.md agree.
- Merging stays gated: holds. No gh pr calls were added.
- Plugin paths stay portable: holds. No new plugin path references.
- State upgrades / No owner answer lost: not touched (no templates, migrations, or bot changes).

### Chore check

No pre-existing test assertion changes (no test files in the diff). The owner-visible behavior is unchanged, apart from the factory's internal model routing that the ticket defines. No `contract` finding on Type.

### Mutation record

Not applicable: the diff adds and edits no tests.

## Lint

`commands.lint`: clean (exit 0). `ticket-lint.py` on the ticket: clean.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `agents/ticket.md:242-243`: the search roots (`agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`) are this repo's own layout. The ticket agent is an engine prompt that runs in other repos, where item 11's "code comments at the seam" live under source dirs this list leaves out. The Write rules (:131-134) still ask for a general grep, so this is additive, not a regression. It follows the ticket's Scope verbatim, and item 17 already had the same list. Suggest a BACKLOG item: phrase the roots as "the repo's docs, prompts, source comments at the seam, and tests".
- `agents/ticket.md:240`: "first gets the searches" sits after the low self-check paragraph, which already says "Before the lint". The order between the two is clear enough, since the listing is how items 2, 11 and 17 are met, but "first" has no clear referent.
- `commands/manage.md:618-619`: on the `next.sh gaps` path, the report usually still holds the `owner` gap that raised the question. By the row, that launch runs on `opus`, so the parenthetical's sonnet case applies only when the passed gaps hold no `owner` mark. This is consistent with the row as the ticket defined it; noted for the owner only.
- `commands/manage.md:619` and `:835` are longer than the surrounding wrapped lines. The file already has many long lines, so this is not a convention finding.

## Coverage

- Reviewed: CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md (the whole diff, plus the surrounding Re-spec mode, Lint, Write, Owner answers, Re-spec route, Risk and model choice, and Lean sections).
- Cross-checked for other statements of the changed rules: agents/, commands/, pipelines/, references/, docs/guide.md, README.md, and scripts/next.sh (its `gaps` subcommand prints a report path and does not parse gap marks).
- LESSONS.md: the CHANGELOG lesson applies, and the entry matches the whole branch diff. No other lesson's Paths match.
- CONTEXT.md and PROJECT.md Out of scope: nothing implemented from them. Ticket Out of scope (skipping the re-gate) is respected: the spec check after a re-spec is unchanged.
- UI inspection: not applicable (`commands.preview` is empty, and the diff is prompt prose).
- REPO.md Review checklist: Every diff and Engine prompts were applied. No REPO.md field changed and no migration is needed. The new steps are run by spec-gate and the ticket agent, which read only inputs they already get.
- Not reviewed: acceptance suite execution (review does not run it).
