# ENG-239 review 8

- Branch eng-239-babysit-stop-route, tip 06b4f416bf3ce782d20cfeebe0b3cc1714e3faf0, base origin/main ace800bb (includes ENG-238). Full review (first review of this ticket).
- Diff: `commands/manage.md` only: one new bullet in Mode `babysit <PR>` verdict list (lines 2216-2220), and "a step-1 stop report" added to the `ci` drive-line retirement statement (line 360).

## Blocking findings

None.

## Acceptance criteria

1. Pass. Prose-only Bug record: implementer-7 names the file and base SHA (ace800b) and quotes the changed bullet verbatim. I checked `git show ace800b:commands/manage.md` lines 2195-2216: the base verdict list has only GREEN; PENDING, RERAN, FIXED; ESCALATE with a scoped defect; ESCALATE otherwise, so "PR is no longer a draft, not babysitting" has no route at the base. The changed bullet (2216-2220) ends babysitting of the PR for this pass, records no GREEN, restarts no wait, launches no further babysitter, logs `#<PR> babysit: <the report's text>`, and moves to the next PR up the stack. That matches the scenario. (See note 1: the base list is summarized, not quoted.)
2. Pass. The bullet's trigger covers all three step-1 texts in `agents/babysitter.md:24-26` (not OPEN, which includes MERGED; no longer a draft; head moved). It says "restart no wait" and "keep `openPRs.<PR>.headSha` as is", so the new SHA is not recorded.
3. Pass. manage.md:359-361: "For `ci`, babysit has ended: ... a step-1 stop report ..." is in the list of ways babysit ends, and `done` runs "after the routing ends for that PR this pass", so a stop before it leaves the line and a stop after it retires it.
4. Pass. The bullet says "do not merge, un-draft, or rework it". It adds no gh call.
5. Pass. I ran `test_load_budget.py` in the scratch: 4 OK. manage.md is 175572 bytes, `MANAGE_LIMIT` is 180000, and the diff does not touch `tests/acceptance/test_load_budget.py`.
6. Pass. See Invariants.

## Invariants touched

- Rules agree across agents: holds. I searched `agents/ commands/ pipelines/ references/ docs/ scripts/` for the verdict set and the step-1 texts. The only other statement is `agents/babysitter.md` (description line 3 and Tick step 1). The ticket puts that file out of scope, and the new bullet does not contradict it. `docs/guide.md:299` (babysitter row) does not list verdicts. The Rebases babysitting step (2098-2145) and the `babysit-start.sh` walk agree with a walk that moves up the stack after the stop.
- Merging stays gated: holds. The route merges or un-drafts nothing and adds no gh call.
- Plugin paths stay portable: holds. No paths were added.
- Refunds never exceed the charge, State upgrades, No owner answer is lost: the diff does not touch their Paths.

## Spec checklist

- Key surfaces / names: no new field. `openPRs.<PR>.headSha` and the `#<PR> babysit:` log class match the neighbouring bullets (manage.md:2198).
- Out of scope: `agents/babysitter.md` and `scripts/` are untouched. PROJECT.md Out of scope is not affected.
- No invented constant.
- Engine invariants: covered above. No REPO.md field, state format, or template change, so no migration is needed.

## Test record

- `mutation-items.sh <scratch> origin/main` printed `at 06b4f416... e3b0c44298fc1c14` (the empty-input hash) and no items. The diff adds or changes no test, so there are no rows to check. Implementer-7 quotes no hash, which is moot with zero items.
- No pre-existing test was edited.

## Lint

`commands.lint` passed in full in the scratch: bash -n, py_compile, shellcheck (present at /usr/bin/shellcheck), test_allow_coverage (19 OK), test_load_budget (4 OK), migration-check (exit 0). Implementer-7 ran only the two test files; the full run here covers the rest.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

1. Implementer-7 summarizes the base verdict list ("bullets GREEN; PENDING, RERAN, FIXED; ...") instead of quoting it, and criterion 1 asks for a quote. I verified the base text myself at ace800b (above), so this has no material impact on the verdict. A future prose-only record should paste the base lines verbatim.
2. The bullet triggers on any babysitter report with "No verdict word", which is how the ticket's Scope frames it. A malformed or truncated babysitter report with no verdict word would also take this quiet route (no `issue:`, no handoff) instead of reaching the owner. An empty report still falls under Rules' missing-output rule. I could not reproduce this, since no test runs the manager, and the behaviour follows the ticket. Possible follow-up: also require that the text match one of the three step-1 texts.
3. `agents/babysitter.md:3` (description) still says it "Returns GREEN, PENDING, RERAN, FIXED, or ESCALATE", leaving out the step-1 stop. This predates the diff and the ticket puts it out of scope; a BACKLOG item could reword it.
4. manage.md:360 is now 123 characters, wider than its paragraph's wrap. The file already has 127 lines over 110, so this is not a convention finding.

## Coverage

- Reviewed: `commands/manage.md` diff hunks plus their surroundings (320-377 drive-line routing and retirement; 2098-2243 Rebases babysitting step, Mode babysit, On GREEN), `agents/babysitter.md`, `docs/guide.md` babysitter rows, `scripts/run-pass.py` and `scripts/driver-handoff.py` `ci` handling (they do not route babysitter words), INVARIANTS.md, spec-checklist.md, LESSONS.md (the commands/** entry concerns script contracts and does not apply), and PROJECT.md Out of scope.
- No REVIEW.md at the repo root. LSP is not applicable (prose).
- REPO.md Review checklist: Every diff (no REPO.md field or format change; no plugin path; rules consistency checked) and Engine prompts (the route is run by the manager in Mode babysit and reads only the babysitter's returned text; it works headless and asks no question) were applied. Scripts, Bot, Hook, and Shared code do not apply.
- Runtime behaviour of the manager model reading the free-text report is unverified, as the ticket's Unverified assumptions states.

## Verdict
verdict: APPROVE
tip: 06b4f416bf3ce782d20cfeebe0b3cc1714e3faf0
