# ENG-028 review 1

Verdict: APPROVE. Branch eng-028-init-warn-automerge-no-ci, tip 60cc47a. Diff: commands/init.md, CHANGELOG.md.

## Blocking findings
None.

## Acceptance criteria
1. Warning on non-empty maxMergeRisk, requireChecks true, no CI; states PRs never auto-merge; offers requireChecks false. PASS (init.md:79-85).
2. Never sets false without owner's answer; warning is in the Confirm reply. PASS (init.md:84 "stays true until the owner answers in the Confirm reply"; init.md:138-140 prints it).
3. No warning with CI or empty maxMergeRisk. PASS (init.md:84-85).
4. (respec 1) CI detection defined once (Actions workflows only); babysit and autoMerge both refer to it; babysit outcome unchanged (true with Actions, false without). PASS (init.md:75-78).
5. No doc says init sets or defaults requireChecks regardless of CI. PASS. I grepped docs, README.md, templates, and commands. The only hits are templates/REPO.md:77 (field comment), manage.md:797 (merge condition), and the new init.md text.
6. CHANGELOG Unreleased entry. PASS.
7. No INVARIANTS regressions. PASS (see below).

## Invariants
- Rules agree across agents: holds. manage.md Auto-merge (requireChecks needs ci-wait exit 0) is unchanged and consistent with the new init text.
- State upgrades are never skipped: no REPO.md field or format change, so no migration is needed. Holds.
- Merging stays gated: untouched. Plugin paths stay portable: no absolute paths added.

## Ticket type (Bug)
The fix is prose in the prompt that is the cause site. A regression test cannot apply to prose; the implementer's report says so.

## Lint
Prose-only diff; no scripts changed, so commands.lint was not run.

## Bot
REPO.md was not checked for a reviewBot block beyond the first 60 lines, and no bot was run. Nothing to reconcile.

## Non-blocking notes
- init.md:81-82 says "so no PR has checks". A repo whose checks come from a non-Actions app (status or check-run integrations) would also have checks, so the sentence overclaims for it. The ticket decided Actions-only detection, so this is accepted as-is.
- CHANGELOG entry is longer than its siblings but accurate.

## Coverage
Reviewed the full diff, the ticket, the implementer report, INVARIANTS.md, and the grep of docs. No UI. No REVIEW.md exists.
