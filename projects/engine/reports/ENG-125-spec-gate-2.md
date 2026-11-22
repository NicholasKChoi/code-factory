# ENG-125 spec-gate (2)

Verdict: NEEDS_SPEC

ticket-lint (`--graph`, `--spec`, `origin/main`): no errors or warnings. Read at `origin/main`, with ENG-124's ticket as the dependency end state.

## Gaps

1. **Grounded scope / Correct as written: the claimed provisioning does not exist.** Scope says the scratch is "provisioned the way that step's scratch is (dependencies, `commands.acceptanceSetup` for an acceptance spec)". The `regress-<id>` step in `agents/implementer.md` provisions nothing. It runs `checkout.sh scratch`, copies the test in, runs it, and removes the scratch. `checkout.sh scratch` is a fresh clone with no installed dependencies, and `scripts/checkout.sh` has no `node_modules` or install handling. The implementer would guess how to provision, for example by installing, symlinking the task checkout's `node_modules`, or skipping. Proposed fix: state the rule in the ticket. After the scratch is created and the files are copied in, run `commands.acceptanceSetup` when set (acceptance spec), run tests through `run.sh <scratch>` (loads `shellSetup`), and take dependencies from `REPO.md`'s fresh-sandbox install notes, or reuse the task checkout's installed dependencies read-only. Name one. If dependencies cannot be provisioned, report `blocked`. Do not cite the `regress-<id>` step as the precedent.

2. **Testable criteria: the copy step is underspecified.** "A copy of every file the task checkout changes against the branch tip (tracked and untracked)" omits deletions and renames. A deleted or renamed production file would still exist in the scratch, so the break targets the wrong tree. Gitignored generated files (codegen output) are neither tracked nor untracked-visible, so they would be missing too. Proposed fix: say the scratch ends with the task checkout's working tree for every path `git status --porcelain` lists, deletions applied, and that gitignored outputs the tests need are regenerated or copied.

3. **Ambiguity: break reset between breaks.** The ticket says "undo the break" wording is replaced by "the scratch is discarded". One scratch holds many breaks in sequence (per test, row, case, assertion). Each break must still be reverted inside the scratch before the next, or a later break stacks on an earlier one and a failure is misattributed. Proposed fix: "reset the break in the scratch (`git checkout -- <file>`) before the next; the task checkout is never edited."

4. **Rules agree across agents: wrong blocked vocabulary for acceptance-test.** The criterion and Scope say each agent reports `blocked` on a non-zero `scratch` exit. `agents/acceptance-test.md` uses BLOCKER (lines 31 and 70) and has no `blocked` status. Only implementer uses `blocked`. This breaks the "Rules agree across agents" invariant that the ticket cites. Proposed fix: say "`blocked` (implementer) / BLOCKER (acceptance-test) with the script's message".

5. **Testable criteria: the unchanged-checkout report item has no baseline.** "A clean `git status` against what it held before" requires a pre-check record, but the ticket tells the agent to take none. Proposed fix: have the agent record `git status --porcelain` before the mutation checks and report that it is identical afterward.

## Notes

- Items 3 to 16 otherwise hold: standard risk is right, no hotspot item, Unverified assumptions `none` is fine, and the `common.md` Processes acceptance-spec exception stays true. The grep of `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/` found no other statement of where mutation checks run. Only `agents/implementer.md` (lines 71-77, 142), `agents/acceptance-test.md` (73-78, 90), and `references/common.md` (198) state the rule. `review.md`, `spec-gate.md`, and `ticket.md` only consume it or already use a scratch.
- The acceptance-test commits its tests after the mutation checks, so the copy-in of uncommitted tests is needed there; the ticket covers it.
