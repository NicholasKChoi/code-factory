# ENG-198 review 14

Branch `eng-198-standalone-behind-conflict-resolve`, tip 53cb715be44e24aef7971dbf59aaee70ae688001, base `origin/main` (587b5b3). Full review of the branch after Re-specs 3 and 4 (review 8 returned NEEDS_SPEC, and the manager passed no approved tip). Two commits (949e5ad, 53cb715) touch six prose files: README.md, agents/docs.md, agents/implementer.md, agents/rebase.md, commands/manage.md, and docs/guide.md.

## Blocking findings

1. commands/manage.md:1075-1076 - contract (text), invariant (Rules agree across agents) - Lean Rows now says reconcile's "only agent launch is the Rebases base-behind caller's rebase agent". That is false. The reconcile caller (`run` step 0.2, manage.md:1937-1948) also launches `code-factory:rebase`: for the whole stack when `headSha` is absent (1946), and on exits 0 (Bookkeeping, 2037-2039), 3 (2041), and 4 (2043). This diff added the sentence, and the code contradicts it. Why it matters: a lean-pass reader treats the base-behind launch as the only model launch inside reconcile and misses the 0.2 launches. That is the kind of stale statement the Scope item on Lean was meant to remove. Direction: replace the text from "over every row and PR." through "waits for a full pass." with:
   "over every row and PR. Its agent launches are the Rebases rebase agent's, from the reconcile caller (`run` step 0.2) and the base-behind caller (step 0.5). A lean pass makes the base-behind caller's launch for any row when that agent's model resolves to `sonnet` or `haiku`; when it resolves to `opus` the launch is deferred (logged as in Report) and the call's `behind:` line gets result `deferred`, so the next pass without `lean` calls the PR again at the same base tip. A non-`low` row that reconcile sets to `rework` (a `(rebase)` rework, Rebases) keeps that status and waits for a full pass."
   The replacement must keep these facts: reconcile runs over every row and PR; the base-behind launch is made for any row on `sonnet` or `haiku`; on `opus` it is deferred and logged as in Report; the `behind:` line gets result `deferred`; the next pass without `lean` calls the PR again at the same base tip; a non-`low` row set to `rework` keeps that status and waits for a full pass. Only the "only agent launch" claim is dropped.

## Acceptance criteria

1. Scenario A (mechanical): pass. The fork form runs when `rev-list --merges` prints nothing (manage.md:1968-1970). Exit 3 launches `code-factory:rebase` (2000-2005). The agent resolves mechanical conflicts only and pushes through `push.sh` with `--force-with-lease` (rebase.md:26-30, 81-85). On Pushed, the manager records `headSha` and applies the exit 0 handling: row stays `in_review`, no gate re-run (2006-2009).
2. Scenario B (semantic): pass. The agent aborts and pushes nothing (rebase.md:84-85). The Aborted outcome (manage.md:2010-2020) appends a `(rebase)` Rework, sets `rework` with no `reworkCount` bump, launches nothing in reconcile, and runs the agent at `run` step 2. Its Required fixes say merge, resolve, fix, and test. The path ends in tech-lead's plain update push. Rework step 2 agrees (950-953). implementer.md:18-21 merges and never rebases or force-pushes. A local merge commit on top of `origin/<branch>` is left in place by `checkout.sh task` (decide_reconcile returns `none` when local descends from origin, checkout.sh:448-450), so the Batch gate syncs keep it.
3. Scenario B for a Docs row: pass. manage.md:2011-2013 sends it to the same rework with `code-factory:docs`. docs.md:16-21 merges, resolves so the docs stay true of the merged code, runs Clean's checks, and returns `needs_spec` for a code change or an unnamed claim. `needs_review` and `needs_spec` are docs verdict words (docs.md:71-72; verdict.py:82).
4. Scenario E (merge form): pass. When `rev-list --merges origin/<baseBranch>..<branch>` prints a SHA, there is no `rebase.sh` call and the rebase agent's merge case runs with the expected tip (manage.md:1958-1967). rebase.md:31-35 and 87-96 check the expected tip, merge with `--no-ff` (never rebase), check both ancestors, and push through `push.sh` without force. Pushed then follows exit 0 handling with no rework. An abort in the merge case takes the Aborted route. The merge commit sits outside `origin/<baseBranch>` after an unrelated base move, so the check finds it.
5. Scenario F, where the aborted rework runs: pass. Mode `merge` step 3 (1284-1287) names the rebase agent launch and says the `(rebase)` rework waits for a later gate pass. Open-PR pass step 1 (1404-1405) says the same. Lean Rows (1079-1081) keeps a non-`low` `rework` row for a full pass. The opus deferral is at 1077-1079 and 2003-2005. The Lean picks sentence (1069-1070) is updated. The Rows sentence has the defect in finding 1.
6. Scenario F, `behind:` dedupe: pass. Step 0.5 (1225-1231) and the Rebases definition (2024-2032) give the fields `#<n>`, `exit <code>` or `merge`, a result word, and the base tip. Only `failed` at the current tip blocks a call. Old-format lines keep their meaning. Merge step 1 (1280) agrees.
7. Scenario C (escalation and cap): pass. manage.md:2018-2020 and Cap (1021-1022) cover it. A grep of commands/, agents/, pipelines/, references/, docs/, and README.md finds no "stays with the owner" and no "never to an implementer".
8. Scenario D (unchanged exits): pass. Exits 0, 1, and 4 and any other exit are unchanged (1992-1999). The fork form runs with no merge commit. The stack callers' exits (2035-2047) and the conflict, Cascade, and Bookkeeping text in rebase.md are unchanged.
9. Rule statements agree: pass. The Rebase kind (manage.md:973-982), the last paragraph of Rebases (2052-2055), implementer.md:18-21, and docs.md:16-21 all say the agent merges and never rebases or force-pushes. The merge case pushes without force (rebase.md:95-96). "Only `rebase.sh` and the rebase agent force-push" is kept.
10. Docs: pass. The guide `PR` row (guide.md:151), the agents-table `rebase` row (290), README.md:49, and the rebase.md description cover the conflict and merge cases. None says a standalone conflict always goes to the owner.
11. `tests/acceptance/test_rebase.py` unchanged and passing: pass on the evidence. The diff touches no test file. implementer-13 ran it (24 pass); per my role I did not run it.
12. No INVARIANTS.md regressions: fail (finding 1, Rules agree across agents).

Prose-only Bug record: present. implementer-7 and implementer-13 quote base prose from manage.md at 587b5b3 and the changed prose for A/B/Docs/C, E, and the F dedupe. The base prose gives Needs you, or the blocking dedupe, which is the wrong behavior. The fix lands at the cause, the base-behind exit handling in Rebases.

Mutation record: `mutation-items.sh` over origin/main prints `at 53cb715be44e24aef7971dbf59aaee70ae688001 e3b0c44298fc1c14` and no items. This matches the hash in implementer-13. No acceptance-test report exists.

## Invariants

- Rules agree across agents: does not hold (finding 1). Every other statement I checked agrees: Rework step 2, the Rebase kind, Cap, Mode `merge` steps 1 and 3, Open-PR pass step 1, step 0.5, the Rebases outcomes, rebase.md, implementer.md, docs.md, and the guide.
- Merging stays gated: holds. The merge case pushes a branch only, and there is no new `gh pr create`, `ready`, or `merge`.
- Plugin paths stay portable: holds. Only `${CLAUDE_PLUGIN_ROOT}` paths are added.

spec-checklist: Contracts (`openPRs.<PR>.headSha`) holds. Scope holds: no `rebase.sh` change and no new script. Naming holds. Engine invariants: the agreement item fails (finding 1). The gh-merge and plugin-path items hold. The migration and Discord items do not apply. The `behind:` log line format changed, but old lines are read by their older meaning, and no script reads the line (grep of scripts/ and bot/), so no migration is needed.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- agents/rebase.md:3 - the description now places "replaying only each child's own commits and force-pushing with lease" right after "by merging the base into it with a plain push". It reads as if the merge case force-pushes. Consider moving the merge clause after the stack clause. Suggested text: "Finishes a stack rebase ... (old head unknown), replaying only each child's own commits and force-pushing with lease; resolves a mechanical base-behind conflict of a standalone or docs PR (aborting a semantic one) the same way, or, for a branch that holds a merge commit, by merging the base into it with a plain push; and repairs ...".
- agents/rebase.md:14-16 ("runs `rebase.sh` first ... and launches you after it returned") and manage.md:2049 ("Every agent launch here comes after the script returned") do not hold for the merge form. They already did not hold for the whole-stack launch at the base, and the merge-case bullet says there is no call, so this is a loose general statement, not a contradiction this diff introduced.
- In the merge form, no `rebase.sh` call re-checks the row and merge state. Step 0.5's pre-filter selection (`DIRTY`/`BEHIND`, `milestone=none`, `in_review`) and the agent's open/base/expected-tip check stand in for it. That is acceptable, but rebase.sh no longer checks these "itself" (1224) for this form.
- If `origin/<branch>` moves while a `(rebase)` rework's local merge commit is still unpushed, the `checkout.sh task` replay (a plain `git rebase`, checkout.sh:495-499) would linearize it. This is rare, since a `rework` row is not selected by step 0.5, and it is outside this ticket's scope.
- implementer-13's prose record does not quote Scenario F's launch-timing base prose (Mode `merge` step 3's "(none)") separately. The A/B base quote covers the outcome.

## Coverage

I reviewed the full diff `origin/main...HEAD` (6 files). I also read the surrounding manage.md sections (Rework in place, Cap, Risk and model choice, Lean, `run` step 0.5, Mode `merge`, Open-PR pass, Rebases in full), agents/rebase.md in full, the implementer.md and docs.md Checkout and Report sections, tech-lead.md step 3, the scripts/checkout.sh header and decide_reconcile/replay, the push.sh header, graph.sh's rework guard, and verdict.py's docs words.

- Lint: `commands.lint` exited 0 with no output.
- Tooling: LSP was not used (prose diff).
- UI inspection: none, since there is no UI and `commands.preview` is empty.
- REPO.md Review checklist: I applied Every diff and Engine prompts. Scripts, Bot, Hook, and Shared code do not apply.
- REVIEW.md: there is none.
- Exemplars: none apply to prose.

## Required fixes

- [ ] commands/manage.md:1075 - (text) Replace "over every row and PR. Its only agent launch is the Rebases base-behind caller's rebase agent, made for any row when that agent's model resolves to `sonnet` or `haiku`; when it resolves to `opus` the launch is deferred (logged as in Report) and the call's `behind:` line gets result `deferred`, so the next pass without `lean` calls the PR again at the same base tip. A non-`low` row that reconcile sets to `rework` (a `(rebase)` rework, Rebases) keeps that status and waits for a full pass." with:
  "over every row and PR. Its agent launches are the Rebases rebase agent's, from the reconcile caller (`run` step 0.2) and the base-behind caller (step 0.5). A lean pass makes the base-behind caller's launch for any row when that agent's model resolves to `sonnet` or `haiku`; when it resolves to `opus` the launch is deferred (logged as in Report) and the call's `behind:` line gets result `deferred`, so the next pass without `lean` calls the PR again at the same base tip. A non-`low` row that reconcile sets to `rework` (a `(rebase)` rework, Rebases) keeps that status and waits for a full pass."

## Verdict
verdict: REQUEST_CHANGES
tip: 53cb715be44e24aef7971dbf59aaee70ae688001
text-only: yes
