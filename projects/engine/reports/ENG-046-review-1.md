# ENG-046 review 1

Verdict: **REQUEST CHANGES**
Branch: eng-046-replay-guard-message-when-origin-did-not-move, tip 63f5345a3cf8a5320c63652494308d165ea7ffce, base origin/main (one commit).
Mode: full review (first review of this branch).

The code change is correct. Two sentences the diff adds to `commands/manage.md` say more than the code does. Both are text-only fixes.

## Blocking findings

1. `commands/manage.md:773` - contract (text) - The new clause "the stop's message says which relation it found." claims more than the code does. `guard_replay` (scripts/checkout.sh:409-412) adds a statement only when `prev` equals `origin/<branch>`. The other stops (empty `prev`, the squash-merged case at line 420) say nothing about how `prev` relates to origin. A reader of Needs you would also take "which relation" to mean the message picks between a squash-merged lower branch and a local rewrite. The ticket rules that out: the message names both causes, and the implementer's Doc claims flag the sentence as loose. Direction: replace that clause, keeping the preceding text of the sentence, with exactly:
   "when this call's fetch did not move `origin/<branch>`, the stop's message says so and names both possible causes: a local rewrite, or an earlier call that fetched an origin move and stopped before reconciling."
   Fact to keep: the message marks the unmoved-origin case.

2. `commands/manage.md:844-845` - contract (text) - "That rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so step 4's re-check of it stops on the replay guard (exit 4)." This holds only when the lower branch's tip moved and the upper is an update task. When simplify commits nothing to the lower branch, or skips it as `low` risk, the lower tip equals the recorded fork point. `rebase --onto <lower> <fork point>` is then a no-op, and step 4's re-check passes `decide_reconcile` with no stop. A new upper task has no `origin/<upper>`: `decide_reconcile` returns at scripts/checkout.sh:380, and step 4 re-checks only update tasks anyway. Direction: replace the sentence with exactly:
   "When the lower branch's tip moved, that rebase rewrites the upper branch's commits while `origin/<upper>` stays put, so for an update task step 4's re-check of it stops on the replay guard (exit 4)."
   Facts to keep: the rebase rewrites the upper commits; `origin/<upper>` stays put; step 4's re-check stops on the replay guard; exit 4.

## Spec gaps

None blocking. See note 1 about the ticket Type.

## Acceptance criteria

- (respec 1) Local-rewrite test: **pass**. `test_local_rewrite_with_origin_unmoved_exits_4_naming_both_causes` rewrites the pushed tip locally (reset to `HEAD~1` plus a new commit; origin untouched). It asserts exit 4, the leading statement, an unchanged snapshot (refs, HEAD, index, config, files), the unmoved clause, and both causes. It fails if the stop carries only the leading statement: the implementer's mutation flipping `!=` to `==` broke it, and by reading, any build without `note` fails the `assertIn` checks. (Note 2 covers the reset-versus-rebase wording.)
- (respec 1) Repeat-call case: **pass**. The test now calls `assert_unmoved_stop`, which runs the unchanged `assert_guard_stop` first and then adds the new statements. `prev == origin/eng-1` there (the earlier stopped call fetched), so the note applies.
- (respec 1) Squash-merged and empty-`prev` cases: **pass**. Empty `prev` dies at line 408, before the note. The squash case stops at line 420, which never carries the note. Both tests keep `assert_guard_stop` and add `assertNotIn("did not move")`.
- Real relation test: **pass**. `test_local_rewrite_with_origin_moved_by_this_call_omits_the_unmoved_statement` advances origin, then rewrites locally. `prev` (the created tip) differs from the fetched tip, the branch does not descend from `prev`, and the run stops at line 412 without the note. A guard that always adds the note fails it (the implementer's unconditional-note mutation confirmed this).
- Pre-existing tests keep their assertions; nothing but the message changes: **pass**. The diff only adds assertions. Exit codes, the moves, and the replay conditions are unchanged: the new parameter feeds only the message string.
- No statement in manage.md or agents/ describes the guard stop as only the squash-merged or origin-moved case: **pass**, with findings 1 and 2 on the new wording. Grep of agents/, commands/, pipelines/, references/, docs/, and README.md: tech-lead.md:108-112 and manage.md:781 and :894-896 give no reason for the stop that this change makes untrue.
- No INVARIANTS.md regressions: **pass**, apart from the text findings above.

## Invariants touched

- Rules agree across agents (commands/**): holds once findings 1 and 2 land. Every other statement of the guard agrees.
- Merging stays gated (scripts/**, commands/manage.md): holds. No gh pr call was added.
- Plugin paths stay portable: holds. The manage.md lines still use `${CLAUDE_PLUGIN_ROOT}`, and no absolute path was added.
- State upgrades: not touched.

## Data path check

`cmd_task` reads `prev` from `refs/remotes/origin/<branch>` before `fetch_origin`. `decide_reconcile` reads `remote_sha` after the fetch, through the same `sha_of`, so the two compare as full SHAs. `guard_replay` sets `note` only when they are equal, and appends it only to the `rc == 1` stop. As the ticket's Context says, that is the only stop reachable when `prev == remote_sha`. The empty-`prev` stop exits first, so the note never applies there. Exit codes are unchanged (4, and 1 on a failed merge-base).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint` exited 0 (bash -n, py_compile, and shellcheck -S warning; shellcheck is installed at /usr/bin/shellcheck).

## Conventions

- `[[ $prev != "$remote_sha" ]] || note=...` matches the neighbouring `[[ -n $prev ]] || die` (scripts/checkout.sh:408). The new 248-char line follows an existing long line (line 101).
- The test helpers `assert_unmoved_stop` and `rewrite_tip_locally` sit next to `assert_guard_stop` in `RepeatTest` (test_checkout.py:852), the same placement and style.
- The CHANGELOG entry is merged into the existing replay bullet, as the ticket asks.

## Non-blocking notes

1. Ticket Type is `Chore`, but the change is to a stop message the owner reads under Needs you, and the repeat-call test gains assertions. Review's Chore rule says no behavior the owner sees may change. The ticket names the message change as its whole scope, and its criteria require the new tests. I read those tests in place of acceptance-test and they hold. The manager may want to retype similar tickets (Bug or Feature) so acceptance-test runs.
2. Criterion 1 says "a rebase that changes its commits". The test rewrites the tip with `reset --hard HEAD~1` plus a new commit. The script decides only on ancestry and `git cherry`, so a rebase reaches the same stop at line 412. Not blocking.
3. When `fetch_origin` fails, it warns and continues (scripts/checkout.sh:270-271). `prev` then equals `remote_sha`, and the stop says "this call's fetch did not move origin/<branch>". That is literally true of the ref, and the warning line precedes it.
4. The `assertNotIn("did not move")` added to the squash-merged test does not fail under the unconditional-note mutation, because that case stops at line 420 (the implementer recorded this). It still catches the note being added to the line 420 or line 408 stop. It is an extra assertion in a test that can already fail, not a test that cannot fail.

## Coverage

- Reviewed: scripts/checkout.sh (usage header, exit-code header, `decide_reconcile`, `guard_replay`, `reconcile`, `cmd_task`, `fetch_origin`); commands/manage.md Batch gate steps 1-4 and Record origin's tip; CHANGELOG.md; tests/acceptance/test_checkout.py (`RepeatTest` and its helpers).
- Grepped agents/, commands/, pipelines/, references/, docs/, and README.md for other statements of the guard.
- No tests were run (review runs none); the implementer reports 154 checkout tests passing.
- No UI inspection: `commands.preview` is empty and the diff has no UI.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts were applied. No destructive step changed, and no REPO.md field or state format changed.
- LESSONS entry (fail closed) applied: no destructive step changed.
