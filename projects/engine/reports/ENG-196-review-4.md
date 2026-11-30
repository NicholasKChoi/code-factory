# ENG-196 review 4

Branch `eng-196-chore-tag-follows-chore-test`, tip `f325ecc6e09296883fd46de7406314b2b1c23009`, base `origin/main`. This is a full review. No earlier review report exists, so delta mode does not apply.

## Blocking findings

- agents/discovery.md:83 - invariant (Rules agree across agents) - (text) - The Issues scanner bullet still says "`milestone` for one that adds behavior or needs a design". The diff narrows the milestone clause twice: manage.md Triage (line 439) now says "adds visible behavior however small", and discovery.md:30-32 says a chore is anything that changes nothing the owner or a user sees. Take an issue that adds behavior nobody sees and edits no pre-existing assertion. Line 83 recommends `milestone` for it. Triage, discovery.md:30-32 and agents/ticket.md Write all classify it as a chore. That makes acceptance criterion 4 fail, and the REPO.md Every-diff consistency check flags it. Before this diff, line 83 matched Triage's old "adds behavior" wording, so the diff is what made it stale. - Direction: replace the line text
  "  rules (manage.md Backlog intake); `milestone` for one that adds behavior or needs a design. When"
  with
  "  rules (manage.md Backlog intake); `milestone` for one that adds visible behavior, however small, or needs a design. When"
  Facts that must survive: the recommendation follows the triage rules (manage.md Backlog intake); `milestone` for an item that adds behavior; `milestone` for an item that needs a design. The only fact this changes is the defect itself: "adds behavior" becomes "adds visible behavior, however small".

## Acceptance criteria

1. pass - manage.md:436-440 Triage: a chore only when nothing the owner or a user sees changes (rendered output, copy, a message, owner-visible script output) and no pre-existing assertion changes. Milestone for added visible behavior however small. The bug clause is kept. I read it against agents/ticket.md:96-105 Write and found no case the two classify differently:
   - visible change: not a chore in either;
   - assertion edit: not a chore in either;
   - visible wrong behavior with a plain cause: bug in both;
   - new visible behavior: milestone, or a design decision in ticket.md;
   - an invisible change: chore in both.
2. pass - discovery.md:30-32 states the same test where it lists the pipelines, and says a small new visible behavior is `milestone`, never `standalone chore`. The three issue cases:
   - the visible scroll fix changes rendered output, so it is not a chore (it is a bug);
   - the copy pass is copy, which the sentence names, so it is not a chore;
   - the wake lock is new visible behavior, so it is `milestone`.
3. pass - retro.md:127-129: the backlog item paired with a lesson is "tagged by the Triage rule", and visible wrong behavior is `(standalone bug)`.
4. fail - discovery.md:83 (the blocking finding). Everything else I checked agrees: README.md:18, docs/guide.md, pipelines/standalone.md, bot/intake.py:18, agents/review.md:119, agents/spec-gate.md:103, pipelines/milestone.md:162, and the discovery.md:73 CI-flake line.
5. pass - The diff touches no test files. `commands.unit`: 113 tests, OK (36 skipped, discord.py absent). `commands.lint`: exit 0. Shellcheck was present and ran clean.
6. fail - The "Rules agree across agents" invariant is regressed by discovery.md:83 (see below).

## Invariants touched

- Rules agree across agents: does not hold. discovery.md:83 disagrees with the narrowed milestone clause.
- Merging stays gated: holds. The diff adds no gh pr create, ready or merge.
- Plugin paths stay portable: holds. The `` `commands/manage.md` `` in retro.md:128 names a rule's home; it is not a path that gets loaded.

## Type check (Chore)

- No pre-existing test assertion changes, because the diff touches no tests.
- The diff changes the triage recommendation the owner sees on the board. Strictly, that is owner-visible output of the engine.
- This project types prompt-rule fixes as Chores throughout (ENG-024, ENG-068, ENG-124, ENG-081), and the ticket and spec-gate both kept the Chore type.
- Given that precedent, I am raising this as a note rather than NEEDS_SPEC (see Non-blocking notes).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- agents/retro.md:128: sibling prompts cite manage.md sections as "(manage.md Backlog intake)", for example pipelines/retro.md:35 and pipelines/milestone.md:82. This is the only `` `commands/manage.md` `` citation of that kind in agents/. "the Triage rule (manage.md Triage)" would match the siblings.
- agents/retro.md:129 is 117 characters long. Neighbouring lines wrap near 100, although retro.md:124 is already 135.
- pipelines/retro.md:35-37 Apply files a repo-layer backlog item untagged unless it is a doc edit (`(docs)`). An untagged item gets the Triage question, so the "tagged by the Triage rule" outcome still holds. Any tag the retro agent writes in its proposal is not carried over, though, so the retro.md parenthetical only steers the recommendation.
- Type: the change alters an owner-visible triage recommendation. Under the factory's own definition, that could make it a prose-only Bug rather than a Chore. I did not block on this because of the project's precedent; the owner may want the Chore line for engine prompt changes stated explicitly.

## Coverage

- Files reviewed: commands/manage.md (Triage, Follow-ups, Backlog intake context), agents/discovery.md (whole pipeline and scanner sections), agents/retro.md (Propose).
- Cross-checked: agents/ticket.md Write, agents/spec-gate.md item 13, agents/review.md Chore, pipelines/standalone.md, pipelines/retro.md, pipelines/discovery.md, pipelines/milestone.md, README.md, docs/guide.md, bot/intake.py.
- `mutation-items.sh` printed no items, so no mutation record is needed. The implementer's report matches that.
- UI inspection did not run: `commands.preview` is empty and the diff has no UI.
- REPO.md Review checklist: I applied Every diff and Engine prompts. The diff adds no new step to trace and nothing sandbox-sensitive.
- No LSP: the diff is prose only.

## Required fixes

- [ ] agents/discovery.md:83 - (text) replace "  rules (manage.md Backlog intake); `milestone` for one that adds behavior or needs a design. When" with "  rules (manage.md Backlog intake); `milestone` for one that adds visible behavior, however small, or needs a design. When"

## Verdict
verdict: REQUEST_CHANGES
tip: f325ecc6e09296883fd46de7406314b2b1c23009
text-only: yes
