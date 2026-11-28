# Triage research 6: issue #236, auto-merge counting a CI run that never started (Q170 follow-up)

Depth: high. Owner answer to Q170: "This is specifically about GitHub required checks. Idk if we want to
tie that into the plugin. Do some research and figure it out."

## Question

Should auto-merge's "checks passed" gate use GitHub's required-checks setting, or should the plugin
know on its own which checks must appear and pass before it merges?

What changes with the answer: whether `scripts/ci-wait.sh` (the single gate behind `checks-evidence.sh`,
the babysit GREEN log line, and `run-pass.py`) consults GitHub branch protection, a new REPO.md field,
or an inference; and so whether a migration is needed and whether this is a standalone ticket or a
milestone.

## Findings

1. The bug is in the plugin's own gate, not in GitHub's setting. `scripts/ci-wait.sh:12` runs
   `gh pr checks --watch --fail-fast`, which exits 0 when every check present has passed. All
   requireChecks callers go through it: `scripts/checks-evidence.sh:47`, `commands/manage.md:1714`
   (babysit, which writes `babysit: GREEN`, read back at `scripts/checks-evidence.sh:41`), and
   `scripts/run-pass.py:1328`.
2. GitHub required checks are unavailable on two of the owner's three factory repos. Branch protection
   and rulesets APIs return HTTP 403 "Upgrade to GitHub Pro or make this repository public to enable
   this feature" for `NicholasKChoi/schools` (the repo where #236 happened) and
   `NicholasKChoi/code-factory` (both checked this run with `gh api .../branches/main/protection` and
   `.../rules/branches/main`). schools' REPO.md says the same (`schools/.claude/code-factory/REPO.md:62`,
   "private repo on GitHub Free: no branch protection"). WOTR is public and has protection, but only
   review rules, and its REPO.md sets `admin: true` (`WOTR_Combat_Simulator/.claude/code-factory/REPO.md:83`).
   code-factory's REPO.md also sets `admin: true` (`$FACTORY_DIR/REPO.md`, autoMerge block), so any
   protection is bypassed at merge anyway.
3. `gh pr checks --required` on schools PR #40 printed "no required checks reported on the
   'sch-044-draft-answers-form' branch" and exited 1 (run this session, gh 2.45.0). Switching ci-wait.sh
   to `--required` would make every auto-merge on schools and code-factory fail the gate.
4. Even where required checks exist, gh does not list a required check that has not reported: cli/cli
   #8855 (open, tested on gh 2.45.0, maintainers unsure the API supports it) and #6448 (open, labelled
   platform/blocked: "the API doesn't return the data necessary"). So a GitHub-backed fix still needs
   the same "compare a name list against what reported at the head" code as a plugin-owned list, plus
   an admin-scoped API read.
5. The incident head, schools `0d871b4`, now carries `ci` (check run, started 04:26:06Z after the
   reopen), `Vercel` (commit status), and `Vercel Preview Comments` (check run); one Actions run, event
   pull_request. schools' `ci.yml` has no path filters (`on: pull_request` and push to main), so `ci`
   should appear on every PR; its absence earlier was a GitHub trigger miss, cause unverified.
6. The issue's suggested `gh pr checks --json name,state` does not exist in the installed gh 2.45.0
   (`unknown flag: --json`); JSON output for `pr checks` arrived in gh 2.50.0 per the cli/cli releases
   page. `gh pr view --json headRefOid,statusCheckRollup` works on 2.45.0 and returned all three
   contexts above with type, name, and state, so that is the read to use.
7. Base-branch inference is fragile. Base heads today: schools main has `ci` + `Vercel`; code-factory
   main has `check`; WOTR main has only `Vercel – wotr-combat-simulator`. These happen to be subsets of
   what PRs get, but any push-only workflow (a deploy job) on main never appears on a PR and would stall
   every merge. WOTR has a scheduled workflow (`aoe4-data-freshness.yml`, cron weekly); whether a
   scheduled run's check run lands on the main head is unverified here.
8. GitHub's own semantics, to mirror: a required check passes with `successful`, `skipped`, or
   `neutral`, and can be a check run or a commit status (GitHub docs, about protected branches).

Constraints checked: INVARIANTS.md (no PR merge outside the tech-lead gate and Auto-merge: unaffected,
the fix only tightens the gate); PROJECT.md Decisions: nothing on checks. CLAUDE.md: a new REPO.md
field needs a migration, a `stateVersion` bump in `templates/REPO.md` (now 11, migrations end at
`011-design-questions.sh`), and every reader updated in the same commit.

## Options

1. **Plugin-owned list (REPO.md `autoMerge.requiredChecks`)**: a list of check-run names or status
   contexts per repo. After the watch passes (or reports no checks), ci-wait.sh reads
   `gh pr view --json headRefOid,statusCheckRollup` and requires each listed name present at that head
   with SUCCESS, SKIPPED, or NEUTRAL; a missing name counts as pending and it keeps polling until the
   caller's timeout (checks-evidence.sh exit 124, `checks-pending`, retried next pass). Empty list:
   today's behavior. A migration (012) fills the list unattended from the check names on the most recent
   merged PR's head (schools: ci, Vercel, Vercel Preview Comments; code-factory: check), and init does the
   same detection. Cost: one field, one migration, ci-wait.sh + acceptance cases, init.md, manage.md
   Auto-merge wording (log `issue:` on a missing required check at the bound, no close/reopen), and the
   ci-wait argument from its three callers. Tradeoff: a misnamed check or a path-filtered workflow stalls
   auto-merge for that PR (fails safe, visible as checks-pending). Conflicts: none.
2. **GitHub required checks** (`--required`, or the protection/rulesets API): no plugin field.
   Tradeoff: 403 on schools and code-factory (Free private), `--required` exits 1 there and would block
   every merge, and it still misses never-started checks (cli/cli #8855, #6448), so it needs option 1's
   compare code anyway; admin bypass makes the setting moot. Rules out the owner's private repos.
3. **Infer each time from the base branch head's checks**: no field, no migration. Tradeoff: a
   deploy-on-push or scheduled workflow on main never appears on PRs and stalls every merge; Vercel
   production and preview contexts can differ by name; behavior changes silently when workflows change.
4. **Minimal guard**: when a repo workflow triggers on pull_request, require at least one GitHub Actions
   check run at the head. No field. Tradeoff: catches the observed case (whole CI missing) but not one of
   two workflows missing, and needs a fuzzy read of workflow triggers.

## Recommendation

Option 1, filed as a **standalone bug, Priority medium** (behavior the owner sees is wrong, cause plain;
this report settles the field's shape, so no design pass or milestone is needed; the migration rides in
the same ticket, as earlier single-field migrations did, e.g. 009 in commit 703c5d5). Deciding reason:
it is the only option that works on the owner's Free private repos and also catches a check that never
started; GitHub's setting is unavailable there and would need the same compare code anyway.

## Unknowns

- Why `ci` did not start on schools `0d871b4` after the rebase push (GitHub trigger miss; not
  reproducible from the API now). Does not change the choice.
- Whether scheduled workflow runs attach check runs to the main head (affects option 3 only).
- Whether "Vercel Preview Comments" appears on every schools PR; if not, the migration should seed only
  names seen on the last several merged PRs (an intersection). A check of the last 3 merged PRs at
  ticket time settles it.

## Sources

- `scripts/ci-wait.sh:12`, `scripts/checks-evidence.sh:41`, `scripts/checks-evidence.sh:47`,
  `scripts/run-pass.py:1328`, `commands/manage.md:1714`, `commands/manage.md:1192-1204`,
  `templates/REPO.md:81`, `commands/init.md:87-93`
- `$FACTORY_DIR/REPO.md` autoMerge block (requireChecks true, admin true)
- `$FACTORY_DIR/BACKLOG.md:27`, `$FACTORY_DIR/discovery/standalone-2026-11-28-1.md` item 2
- `/home/choin/git/schools/.claude/code-factory/REPO.md:60-62`,
  `/home/choin/git/WOTR_Combat_Simulator/.claude/code-factory/REPO.md:81-83`
- GitHub issue NicholasKChoi/code-factory#236 (body read with gh)
- gh API calls this session: branch protection and rulesets 403 on schools and code-factory; schools
  `0d871b4` check-runs, status, and actions runs; `gh pr checks 40 --required` exit 1; `gh pr view 40
  --json statusCheckRollup`; base-head checks on schools, code-factory, WOTR
- [cli/cli #8855: --required should include pending required checks](https://github.com/cli/cli/issues/8855)
- [cli/cli #6448: Expected checks aren't listed in gh pr checks](https://github.com/cli/cli/issues/6448)
- [cli/cli releases (2.50.0 adds pr checks --json)](https://www.Github.com/cli/cli/releases)
- [gh pr checks manual](https://cli.github.com/manual/gh_pr_checks)
- [GitHub docs: about protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)
- [loop-zero #181: a never-started required check looks like pending](https://github.com/feder-positronics/loop-zero/issues/181) (prior art, same failure)

## Board item

    ## Q<n>: Auto-merge: should the plugin keep its own list of checks that must pass? Yes: one bug-fix PR
    kind: decision
    blocks: backlog
    options: A) Own list per repo: filled from the last merged PR; a missing check waits | B) Use GitHub required checks: unavailable on your private repos | C) Guess from main's checks each time: no setting; deploy jobs can stall it | D) Drop: keep today's gate; this was caught by hand once
    recommendation: A: the only one that works on your private repos and catches a CI run that never started
    research: reports/triage-research-6.md
    priority: standard

    You decide whether the plugin owns this check (your Q170 reply); the fix for issue #236 waits on it.
    - It is not GitHub's required-checks setting. GitHub refuses that on schools and code-factory (private, Free plan: "Upgrade to GitHub Pro"), and your repos merge with the admin bypass anyway. The gap is the plugin's own wait, which passes once every check that showed up has passed: https://github.com/NicholasKChoi/code-factory/blob/0793c9f07b3ed89747bb7819f3acb08c6c21e63b/scripts/ci-wait.sh#L12
    - On schools PR #40 only Vercel showed up; the ci run never started, and the PR would have merged untested.
    - A: each repo's settings get a list of checks that must pass (schools: ci and Vercel; code-factory: check), filled in automatically by the settings upgrade. A missing one counts as still running, so the PR waits and is retried next pass. A wrong name stalls merges, which is safe and shows in the log. On A it is filed as a medium bug fix, one PR, no design pass.
    - B would also miss a check that never started (an open GitHub CLI bug), so it needs A's code anyway.
