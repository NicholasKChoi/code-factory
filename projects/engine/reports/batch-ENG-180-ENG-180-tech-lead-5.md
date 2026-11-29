# Tech-lead gate: batch ENG-180-ENG-180

## Decision

OPENED. No blockers, no untested hotspots. The earlier blocker (batch-ENG-180-ENG-180-tech-lead-2: a
stale option button in a handed-over thread answered the follow-up) is fixed by de5f13a. Buttons carry
`cfq:<Qid>:<letter>`, and `Sync.handle` refuses a press whose id is not the thread's current owner. Two
tests pin it: bot/tests/test_discord.py and bot/tests/test_sync.py.

## PRs

- https://github.com/NicholasKChoi/code-factory/pull/258 - base `main` - new - head 2d5781f185c7b13c24779a302a592b7adafd5ba4 (draft)

### Merge risk
**high** - changes which board item a Discord thread's replies and button presses answer in `bot/sync.py` (a critical path whose defect loses an owner answer), and changes the button `custom_id` contract that persistent buttons already posted in live threads depend on

### Review focus
- [`bot/sync.py:136-156`](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-7b35408faff37a4b7d40f2b229e30516ce05890a5d112f1aa8632a4ad28479fcR136-R156) - if `Sync.own` picks the followed item as owner when both items carry the thread (for example after a restart with a stale state file), the owner's reply is recorded as the old item's answer - check the tie-break when the board names no single free item - pinned by [`bot/tests/test_sync.py`: test_thread_owner_comes_from_the_board_not_the_state_file](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-49719790ab0b65b89d409b85a2a029f2b1fbc3f104e24c1f96934c43fff1dd67R414-R436)
- [`bot/sync.py:231-234`](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-7b35408faff37a4b7d40f2b229e30516ce05890a5d112f1aa8632a4ad28479fcR231-R234) with [`bot/discord_transport.py:171-174`](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-73872a2633cf48fe2177766a42988e2d988c566d560c8773748c99892c93f3feR171-R174) - a tap on the earlier item's leftover button in a handed-over thread would record that letter, mapped through the follow-up's options, as the follow-up's answer - check that the id parsed from `custom_id` is compared with the thread's current owner and that a legacy id-less button still answers - pinned by [`bot/tests/test_discord.py`: test_followed_items_button_is_refused_and_the_followups_button_records](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-dbec36c51eca7d919b73818481b5839976edbe3a5bc14624ce79be6ab286980dR248-R268)
- [`bot/sync.py:163-179`](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-7b35408faff37a4b7d40f2b229e30516ce05890a5d112f1aa8632a4ad28479fcR163-R179) - a follow-up deleted while it is being posted could close a thread its previous owner still holds, which drops that owner's open conversation - check that the withdrawn branch keeps the mapping on the previous owner on the reuse path - pinned by [`bot/tests/test_sync.py`: test_followup_withdrawn_while_posting_leaves_the_thread_to_its_owner](https://github.com/NicholasKChoi/code-factory/pull/258/files#diff-49719790ab0b65b89d409b85a2a029f2b1fbc3f104e24c1f96934c43fff1dd67R438-R461)

## What I reviewed

- Range: `7992c246c2b59631c9cc89128da1e7709697f17f...2d5781f185c7b13c24779a302a592b7adafd5ba4`. That is 7 commits: ff6a96d, 5ab67c0, 36fb966, e065efb, de5f13a, 65c4994, 2d5781f. The base is the merge base with `origin/main`.
- 15 files, +686/-32 in total. The reviewable part is +187/-29, excluding tests: bot/sync.py, bot/discord_transport.py, bot/board.py, bot/fake.py, migrations/013-board-followup.sh, commands/manage.md, docs/guide.md, templates/QUESTIONS.md, templates/REPO.md.
- Stack check: one member, its diff holds only its own task. The branch is 3 commits behind origin/main and `git merge-tree` reports a clean merge. origin/main still has no migration above 012, so 013 is free.
- Invariants:
  - State upgrades are never skipped: migration 013 and `stateVersion: 13`.
  - Rules agree across agents: manage.md Filing, the delete clause, docs/guide.md, the template, and the sync.py docstring agree.
  - No owner answer is lost: replies and presses go to the thread's owner, and a stale press is refused with a reply.
  - Merging stays gated and Plugin paths stay portable: not touched.
- Open questions: none in PROJECT.md or the ticket. The button fix follows the owner's Q176 answer (Fix A).
- Each Review focus entry was checked against the assertions of the test cited for it.

## Non-blocking notes

- A legacy `cfq:<letter>` button can still give the wrong answer. Such buttons are posted by the pre-change bot and stay in existing threads. If a thread that has them is later handed to a follow-up, a tap maps the letter through the follow-up's options. The owner chose to keep accepting the legacy form (Rework 2), so this window lasts only as long as threads that predate the deploy.
- The refusal reply says "<Qa> is closed" even while Qa is still on the board, waiting to be routed. This is wording only; nothing is recorded or lost.
- `DiscordTransport.post_into` catches only `discord.NotFound`. A `Forbidden` from unarchiving a locked thread propagates out of `reconcile`, the same way a failing `transport.post` already does. This is not a new failure class.
- No issue line: the ticket's Source is a BACKLOG item, not a GitHub issue.

## Verdict
verdict: OPENED
pr: ENG-180 258 2d5781f185c7b13c24779a302a592b7adafd5ba4 new
