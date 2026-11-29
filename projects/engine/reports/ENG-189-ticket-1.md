# ENG-189 ticket report 1

No ticket written. The defect in the BACKLOG item is already fixed on the open ENG-180 branch, so a ticket would duplicate unmerged work.

## Evidence

Read at `eng-180-board-followup-same-thread` tip `2d5781f` (the tip the graph records), against `origin/main`:

- `bot/discord_transport.py` `buttons()`: custom_id is `cfq:<item id>:<letter>` (commit `ff6a96d`, reinforced by `de5f13a`). At `origin/main` it is `cfq:<letter>`, which is the bug the item describes.
- `Router.on_interaction` parses the question id off the id (`rpartition(":")`) and passes it as `Answer.question`.
- `bot/sync.py` `Sync.handle`: when `answer.question` differs from the thread's current owner item, it replies "<old id> is closed; tap an option on <owner> instead." and records nothing. This is commit `de5f13a`, "Refuse a tap on an earlier item's button in a thread a follow-up took over".
- Tests: commit `2d5781f` pins that a stale option button in a handed-over thread is refused and the follow-up still answers (`bot/tests/test_discord.py` has a press helper over old and new button ids). `test_sync.py` has `test_button_without_a_question_id_answers_the_threads_current_item`.
- The BACKLOG item is a follow-up from ENG-180-review-6. The rework commits after that review fixed it, and the item was not removed.

## Only remaining gap

Buttons posted before ENG-180 deploys carry no question id. A late tap on one still resolves against the thread's current owner. The code cannot tell these taps from valid ones, so a ticket cannot fix them. Once the bot is redeployed, new questions carry ids. Disabling old views or expiring them would be a separate Discord UI change, and the item does not ask for it.

## Recommendation

Drop the BACKLOG item (the standalone bug, "follow-up ENG-180", review-6) when ENG-180 merges. Do not allocate ENG-189 to it. If the owner wants the legacy-button gap closed, that needs a design decision (for example editing old messages to remove their views), not a standalone ticket.

Overlap: ENG-180 (`bot/sync.py` `Sync.handle`, `bot/discord_transport.py` `buttons` and `Router.on_interaction`). Merging or depending on it adds nothing.

Scratch checkouts: none created. No Proposed docs item.

## Verdict
verdict: NEEDS_DESIGN
