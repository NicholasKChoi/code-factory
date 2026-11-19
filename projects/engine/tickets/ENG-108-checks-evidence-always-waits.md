# ENG-108: checks-evidence.sh always waits on CI, whatever babysit is

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Merging stays gated; Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 30 (scripts/checks-evidence.sh: drop the babysit argument and the exit-3 branch; the rest is prose and test edits)
- **Depends on**: none
- **On merge**: REPO.md `babysit` comment: replace "false leaves CI on open PRs entirely to humans" with the new `templates/REPO.md` wording (false turns off the babysitter and the post-push watch; Auto-merge's checks step still waits on CI)
- **Source**: GitHub issue #151; owner decision Q115 (reports/ENG-104-ticket-1.md)

## Context

With `babysit: false` and `requireChecks: true`, an open PR from an earlier pass can never auto-merge, because
`scripts/checks-evidence.sh` (the `$babysit == false` branch) exits 3 without running `ci-wait.sh`, and no GREEN
is ever logged. The owner decided (Q115) that `babysit` gates only the babysitter agent and the post-push CI
watch, and that Auto-merge's checks step always watches CI under the bound. The existing tests pinned exit 3
(`test_decisions` in `tests/acceptance/test_checks_evidence.py`), so they passed while the gap existed.
Cost the owner accepted: a pass with `babysit: false` may block up to the bound (5 min) per candidate.

## Scope

- `scripts/checks-evidence.sh`: the script no longer takes a `babysit` argument (its only caller is the
  open-PR pass in `commands/manage.md`). Remove the argument, its validation, the exit-3 branch, and the header
  lines for both. When there is no logged GREEN at the current head (or the current head differs from the
  recorded head), it always runs `ci-wait.sh` under the bound. A logged GREEN at a current head equal to the
  recorded head still qualifies without a wait. Exit codes otherwise unchanged; exit 3 is no longer produced
  by this script, and the header says so by omitting it.
- `commands/manage.md`: Open-PR pass step 3 (checks): the call line and its `<babysit>` argument, the text
  "runs `ci-wait.sh` only when `babysit` is true", the exit list that names exit 3, and the paragraph saying a
  `babysit` false pass watches no CI. Step 5 if it repeats this. Auto-merge decline classes: the `no-green`
  class is tied to exit 3 and no longer reachable from this script; remove it and keep `scripts/merge.sh`
  `CLASSES` (and its header class list) consistent with the manager's list. Mode `babysit <PR>` intro: it says
  the factory "never watches CI on its own" and that "PRs stay `in_review` until a human acts"; both become
  untrue. Reword so it states that `babysit` false turns off the babysitter and the post-push watch, while
  Auto-merge's checks step still waits on CI, and drop the `in_review`-until-a-human clause.
- `templates/REPO.md` `babysit` comment, `commands/init.md` `babysit` question (line "watch CI on the PRs it
  opens"), `docs/guide.md` babysitter row: each statement that `babysit: false` leaves all CI watching off or
  to humans becomes untrue; fix those the grep finds, noting the Auto-merge wait with `requireChecks`.
- `tests/acceptance/test_checks_evidence.py`: every test that passes the babysit argument or expects exit 3
  (examples: `test_decisions`, `test_7_*`, `test_8_*`, the usage cases, `test_header_lists_arguments_and_exit_codes`)
  moves to the new argument list and expected values; a case that used `babysit false` with no qualifying
  GREEN now expects `ci-wait.sh` to run. Check other tests and scripts that call `checks-evidence.sh` or list
  `no-green` (grep `tests/`, `scripts/`) and update them.
- `CHANGELOG.md` `## Unreleased`: the contract change and the removed argument.
- No migration: no `REPO.md` field, state file format, or state dir layout changes (`babysit` keeps its
  meaning for the babysitter). `scripts/allow.sh` rule is `checks-evidence.sh *`, unaffected.

**Out of scope:** changing `babysit`'s meaning for the babysitter agent or the post-push watch; the bound
value; `ci-wait.sh`; rejecting any `babysit`/`requireChecks` combination at init.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] With no logged GREEN at the current head, the script runs `ci-wait.sh` and exits with its result
      (0 qualified; 1, 124, or the failing code otherwise); a regression test for this case fails at the base,
      where the equivalent run (`babysit` false) exits 3 without calling `gh pr checks`.
- [ ] A logged GREEN at a current head equal to the recorded head qualifies without calling `gh pr checks`; a
      GREEN at an older head, another SHA, another PR, a prefix or extension of the head, or with no recorded
      head does not, and each of those falls through to the wait (a test per case fails if the GREEN check is
      loosened).
- [ ] The script prints one line whose `qualified at <head>` pin is unchanged for the merge pin, and a
      declined line never matches the pin.
- [ ] A call in the old shape (five arguments whose fifth is `true` or `false`, or six arguments: the four
      positional arguments, a babysit value, and a bound) or with a missing argument exits 2 with `usage:` and
      makes no gh call. (respec 2)
- [ ] The script header lists the arguments and the exit codes it can produce. It names no `babysit` argument
      and no exit 3. It still states the `#<pr> babysit: GREEN at <head>` run-log line it accepts. (respec 1)
- [ ] No doc under `commands/`, `templates/`, `docs/`, or `agents/` says `babysit: false` stops Auto-merge's
      checks step from watching CI, or names a decline class for it.
- [ ] `merge.sh decline <project-dir> <pr> no-green` exits 2 with `unknown class` on stderr and prints nothing
      on stdout; a usage row in `tests/acceptance/test_merge.py` checks it and fails at the base, where the
      class is accepted (exit 0). Every other class keeps being accepted, covered by the existing decline
      tests. (respec 2)
- [ ] When checks are still pending at the bound, the script exits 124 and leaves no `ci-wait.sh` or `gh`
      process running; the existing bound test (`test_7_*`) keeps that assertion under the new argument list
      and fails if the bound is not applied or a child process outlives the call. (respec 1)
- [ ] Pre-existing tests of other behavior keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-18

- Underspecified: Risk was `standard` though the change alters the `checks-evidence.sh` contract that
  `commands/manage.md` and `scripts/merge.sh` depend on and decides when an unattended pass merges; AC5
  forbade any `babysit` mention while Scope keeps the `#<pr> babysit: GREEN` log line in the header.
- Changed: Risk `high`; AC5 now forbids only the `babysit` argument and exit 3 and requires the GREEN log
  line; added a criterion for the bound and leftover processes (hotspot from item 16; AC1-AC4 already cover
  the others); On merge updates this state dir's REPO.md `babysit` comment.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-18

- Underspecified: AC6's "`merge.sh` accepts exactly the classes the manager's decline list names" could only
  be checked by reading code against manage.md, so no test proved `no-green` removed from `merge.sh`.
- Changed: split AC6; the doc-wording half stays, and a new criterion requires `merge.sh decline ... no-green`
  to exit 2 with `unknown class`, checked by a usage row in `test_merge.py`. AC4 names the exact old argument
  shapes; Scope adds manage.md's "PRs stay `in_review` until a human acts" clause to the babysit intro rewording.
- No branch work exists yet; nothing to keep or discard.
