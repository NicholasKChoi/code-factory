# ENG-095 review 6

Verdict: **APPROVE**

Branch eng-095-reconcile-cleans-merge-body, tip 8d9f22bdbed59c06613a7f79552315cfc0096418, base origin/main (0186748). Full review (not delta mode). Diff: CHANGELOG.md (+3), commands/manage.md (+4), tests/acceptance/test_merge_message.py (+36).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- (respec 1) manage.md `Mode: run` step 0 states the clean call for each merged PR and the non-zero-exit rule: **pass**. commands/manage.md:849-852, inside 0.2 Merges, right after the Merged -> `integrated` handling. The call matches the Auto-merge call verbatim (manage.md:1341), and the failure sentence matches Auto-merge's (manage.md:1342) except for "reconcile outcome" in place of "merge outcome".
- (respec 1) Separate test pins it in `## Mode: \`run\``, fails on removal and on a move past step 1: **pass**, judged by reading the test plus the implementer's mutation record. `RECONCILE_CLEAN`/`reconcile_problems`/`ReconcileCleanProseTest` (test_merge_message.py:366-399) key on `manage_sections()[RUN]` and reuse `CLEAN` and `norm`. Step 0 is `section[:find("1. spec-gate on")]`. That marker occurs once in the section, at manage.md:877, and the 0.x sub-steps use `1. **Tickets to rows**`, which does not match it. A missing marker makes step_zero empty, so the check fails closed. The dropped-phrase test asserts each phrase is present before removing it, and each row has a break that fails it (implementer mutations 1-3).
- Pre-existing tests keep their assertions; merge-message.sh unchanged: **pass**. The diff only adds lines to the test file and does not touch scripts/. No existing test pins text next to the insertion: a grep of tests/ for "On merge)" and "When the merged diff" finds nothing.
- (respec 1) CHANGELOG bullet: **pass**. CHANGELOG.md `## Unreleased`, first bullet. It is accurate against the whole branch diff and names no ticket id.
- No INVARIANTS.md regressions: **pass** (below).

## Chore check

No pre-existing test assertion changes. The only behavior change is removing inert `reports/pr-<n>-merge-body-<k>.md` files, which no later call reads. That is the cleanup the ticket's Context scopes as not owner-visible.

## Invariants touched

- Rules agree across agents: holds. Every other statement of the merge-message `clean` rule is in manage.md: Auto-merge 1341-1342, permission denial 1421-1422, and init.md and upgrade.md for allow rules. All agree. The drive open-PR pass (manage.md:974 and 1007) and the Auto-merge row reconcile (1353) both route through `run` step 0 (Merges). A PR that Auto-merge merged gets a second `clean`, which exits 0 when no file exists (merge-message.sh header lines 35-36).
- Merging stays gated: holds. The diff adds no `gh pr create`, `ready`, or `merge` call.
- Plugin paths stay portable: holds. The call uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades / No owner answer lost: their paths are not touched.

## Spec checklist

Contracts: no new names. Scope: nothing out of scope is implemented. Closed-unmerged PRs, `prepare`/`clean`, and the Auto-merge call are untouched. No invented constants. Engine invariants: covered above.

## Linter

I ran `commands.lint` through run.sh from a script file in the scratch: exit 0. shellcheck was present and ran, since the "not found" note did not print. The diff touches no script.

## Review bot

REPO.md has no `reviewBot` block, so I skipped this section.

## Conventions

The test follows the sibling `PROSE`/`prose_problems`/`AutoMergeProseTest` shape (test_merge_message.py:346, 413-434): a phrase table with a "what breaks" column, a problems function, and a dropped-phrase test using subTest. The manage.md sentence follows the Auto-merge clean sentence at manage.md:1340-1342. LESSONS: the CHANGELOG entry matches the whole branch diff. The script-contract lesson is met by the ticket, which names the exit-0-when-none behavior and the `allow.sh` plain group.

## Correctness

Trigger: "each PR the read reports merged". The batched read runs only when the base tip moved, and every merge moves it, so no merged PR is missed. Order: the clean call sits after the integrated/openPRs/On merge handling, and its failure changes no outcome, so no state write depends on it. `$PROJECT_DIR` is already used by the Auto-merge call in the same file.

## Non-blocking notes

- manage.md:1421 says what happens when the permission check denies `merge-message.sh`, but only for Auto-merge ("stop merging"). Reconcile's new call has no stated denied-call handling. Plain `allow.sh` grants the rule, so this only matters in a misconfigured pass, and the natural reading is to treat it like a non-zero exit. A later ticket could say so.
- "removes a merge-body file" (manage.md:850-851) is singular, but `clean` removes every `pr-<n>-merge-body-<k>.md`. This understates rather than contradicts, so it is not blocking.

## Coverage

Reviewed:
- the whole diff
- manage.md `Mode: run` and drive open-PR pass (lines 838-1011)
- the Auto-merge clean text and permission-denial text
- the merge-message.sh header
- the helpers in test_merge_message.py and test_manage_next_calls.py (`norm`, `sections`, `manage_sections`)
- INVARIANTS, spec-checklist, LESSONS, and REPO.md Review checklist (Every diff, Engine prompts)

The REPO.md Scripts, Bot, and Hook sections are not touched. No UI and `commands.preview` is empty, so I skipped the UI inspection. Per the review rules, I ran no acceptance tests.
