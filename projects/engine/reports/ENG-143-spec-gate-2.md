# ENG-143 spec gate (report 2)

**Verdict: NEEDS_SPEC**

Lint: `ticket-lint.py --graph ... --spec` exited 0 with no errors or warnings.
Read at origin/main: `scripts/rebase.sh`, `commands/manage.md` (Rebases, Rework in place, Batch gate sync, Auto-merge),
`agents/rebase.md`, `agents/tech-lead.md`, `docs/guide.md`, `tests/acceptance/test_rebase.py` (case list), INVARIANTS.md.

The script half is sound. `fork` resolves after the fetch, before the step-3 loop, where `prev=$(rev "$old")` and the
`[[ $old =~ ... ]]` check at line 88 now reject it. The merge-base is then compared with itself, so every existing check still
runs. The "already contains origin/parent" case gives exit 4 through "old tip is the new parent tip", and an ancestor branch gives
exit 4 through "no own commits". At the base `fork` is exit 2, so the regression test fails there. Risk `high` is right, since
this is a force-push path. The manager-side half has the gaps below.

## Gaps

1. **Scope, Rebases (exit 3 and 4 handoff) - the rebase agent is handed `fork`, which it cannot use.** Ticket says "Exit handling
   is the existing exit table". That table launches `code-factory:rebase` with "the old tip", and `agents/rebase.md` Inputs and its
   base-mismatch branch work from a real parent old-tip SHA ("an old tip that is not the fork point"). An implementer would pass
   the literal `fork` or guess. Fix: say what the manager passes for the standalone caller (for example the PR's
   `git merge-base origin/<base> origin/<branch>`, or tell the agent to compute the fork point itself), and add that case to
   `agents/rebase.md` Inputs. Then `agents/rebase.md` is in Scope unconditionally, not "only if".

2. **Scope, Rebases (triggers) - the trigger detection is not defined.** "A Failed merge whose detail reports merge conflicts"
   and "a PR the manager finds conflicting or behind during reconcile" name no source. Nothing in manage.md reads a PR's
   mergeability: grep for mergeable, BEHIND, and DIRTY finds nothing, and Failed merge only logs the `merge.sh` detail.
   An implementer would invent the `gh` field and the matching string. Fix: name the exact check (for example
   `gh pr view <n> --json mergeStateStatus`, with `DIRTY` and `BEHIND` as the triggers, or the exact `merge.sh` detail text), the
   pass and step where it runs, and whether it runs for an `in_review` row only. Also say a PR that gets exit 3 or 4 here is not
   retried every pass: a repeat rule or a cap, as the decline line has. "The decline of an Auto-merge that follows" conflicts with
   Failed merge's "do not run it again this call", so say it re-evaluates in the next pass.

3. **Scope, Rework in place `(rebase)` (owner question possible) - the conflict path leaves the original defect.** Cause (2) says an
   implementer rebase rewrites the branch and tech-lead never force-pushes. The ticket then keeps the `(rebase)` implementer rework
   for conflicts and says it reaches the PR "by tech-lead's update push as today". That push is a plain push and is rejected as
   non-fast-forward (tech-lead.md line 100, 115). A rebased branch still has no pusher, so the same handoff recurs. Out of scope
   excludes changing tech-lead's push. Fix: say honestly what a conflicting standalone PR does. Either it goes to the human as today,
   with the exit-3 output under Needs you, and the `(rebase)` rework is limited to a sibling stack where no rewrite is needed; or
   the implementer resolves by a non-rewriting method. Do not state a path that does not work. If the owner wants a force-pusher for
   rewritten branches, that is a separate design question (`owner`).

4. **Scope, Rebases (after a pushed line) - the checkout reset is assumed, not guaranteed.** "A reset, since its local commits are
   patch-identical" holds only when the rebase did not change context lines (common.md notes this) and the checkout holds no
   unpushed rework or update commits. When it does not hold, `checkout.sh task` rebases or exits 4 (replay guard), and the ticket
   gives no handling. Fix: restrict the caller to a row whose local tip equals the recorded `headSha` (no pending rework or update),
   and say a non-zero `checkout.sh task` exit stops that task only, with the message under Needs you, as the Batch gate sync does.
   Add the own-commit check requirement or say why it is skipped.

5. **Docs (item 11, and Rules agree across agents) - other statements of the Rebases rule are left stale.** The ticket lists only the
   guide PR row and the Rebases and `(rebase)` paragraphs. These also state the stack-only rule and would be edited or contradicted:
   - manage.md line 1569: "When a branch under an open stack moves...";
   - manage.md line 1588: "Do not run the script when there are no children";
   - manage.md lines 247-248: the Rebases step "routes a push, a babysitter FIXED, or a merge";
   - manage.md line 852: the `(rebase)` cap;
   - `agents/rebase.md` description and Inputs (see 1);
   - `commands/upgrade.md` line 52 and `commands/init.md` line 182 ("force-pushes the open PRs of a stack").
   Fix: list these in Scope, or state the rule that the implementer greps `agents/ commands/ docs/ references/ pipelines/` for the
   stack-only wording and updates each.

6. **Acceptance criteria 7 - not observable.** "No doc ... says a branch with an open PR that fell behind the base is rebased by an
   implementer rework" has no defined phrase to search for. Fix: restate it as the content required. Rebases lists the standalone
   caller with its triggers and arguments; the `(rebase)` kind says an open PR that only fell behind goes through Rebases; and
   every doc in item 5 agrees (a doc/comment-wording search is allowed, but name the sentences to be absent).

7. **Item 16 (high risk) - prose-only hotspots with no failing test.** The decisions that make the force-push safe sit in manage.md
   text: which PRs qualify (no PR below it, no open gate or rework, local tip equals recorded `headSha`), recording `headSha`
   before any launch, and the post-push checkout reset. The script test criteria cover the fork resolution, the lease, exit 4, and
   exit 3. They do not cover "do not force-push a PR whose branch has an unpushed rework". Fix: move the qualification check into
   the script (or a small tested script the prose calls), or add a criterion with a test that fails when it breaks. For example,
   `rebase.sh` refuses `fork` when `origin/<child>` is not the tip the caller passes, or a `--expect-tip` check.

## Notes

- Unverified assumption on `git merge-base` is real git, which the tests run, so it is verified by the criterion 1 test and could
  read `none`. Also note that a criss-cross history gives an arbitrary one of several merge bases.
- A clean `fork` rebase force-pushes without re-running review or acceptance-test. Say that the Auto-merge `checks-evidence.sh`
  pass on the new head is what gates it (criterion or note), so the reader does not assume a gate re-ran.
- Criterion 5 and 6 are fine. Criterion 4 can fail: the existing exit-3 path applies to the `fork` form.
- No migration or REPO.md field change, so no `stateVersion` work. `On merge: none` is correct.
