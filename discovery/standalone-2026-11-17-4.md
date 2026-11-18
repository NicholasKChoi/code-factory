# Discovery report: standalone, 2026-11-17 (4)

Window: base SHA 7f40dca onward; last run watermarks alerts=none, ci=44152374384, issue=39.

## Checked

- Issues: `discovery.sh uncovered ... 39` exited 0 and listed 40 41 42 44 50 67 68 73 76 77 86 87 (12). maxItems is 5, so the first five were reported. 67 through 87 were cut and come back next run.
- CI, dependencies, new debt, lint drift: not run. The caller asked for the issue check first, up to maxItems, and the five items filled the cap.

## Items

1. GitHub issue #40: designer must enumerate what can already exist at each name-addressed target. Pipeline: standalone chore (edit to agents/designer.md). Priority: medium. Confidence: standard.
   Evidence: issue #40 cites ENG-003, ENG-004 and ENG-005 re-specs (about 8 spec-gate rounds) on checkout.sh edge cases. `agents/designer.md` has the "ordering, conflict, repeat, no-target" check but no list of occupant kinds. Standard, not high, because it is a prompt-wording change whose effect cannot be shown.
   Why: this would cut repeated spec-gate rounds on any design that touches filesystem or name-addressed targets.

2. GitHub issue #41: implementer and acceptance-test mutation-check each table row, named claim, and assertion. Pipeline: standalone chore (agents/implementer.md, agents/acceptance-test.md, references/common.md Tests). Priority: medium. Confidence: high.
   Evidence: 3 occurrences across ENG-001 and ENG-002 (lock.sh:139, discovery.sh:55). A comment adds 5 more reworks from WOTR_Combat_Simulator and a suggested `references/common.md` Tests addition (assert the data precondition on the same run as the check). The diff is named in the issue.
   Why: dead rows and claims inside live tests pass the implementer and cost a rework plus a review rerun.

3. GitHub issue #42: designer must trace every caller of a new contract to the arguments it has. Pipeline: standalone chore (agents/designer.md, and the Engine prompts check in REPO.md). Priority: medium. Confidence: standard.
   Evidence: ENG-006 reworks (scratch clone has no local base branch; discovery launched without PROJECT_DIR; init step 5 launches discovery with no project). The common.md:12 contradiction is already fixed (common.md now makes PROJECT_DIR optional for discovery), so only the process rule remains.
   Why: prevents contract changes that break callers lacking one input.

4. GitHub issue #44: bound git network calls and fall back to HTTPS in sandboxed sessions. Pipeline: standalone bug. Priority: high. Confidence: standard.
   Evidence: 6 occurrences of hung `git push`, `fetch` or `ls-remote` over SSH (ENG-002, ENG-005 tech-lead reports; run-20261114-1811; drive-20261114-2050; run-20261114-2210). `grep` for `BatchMode`, `GIT_TERMINAL_PROMPT` and `timeout` around git calls in scripts/ finds no bound in checkout.sh. Standard because the fix design (env vars versus a wrapper, HTTPS fallback via `gh auth git-credential`) needs a judgment.
   Why: a hang stalls a whole run for the tool timeout, and a stalled agent read a stale origin/main.

5. GitHub issue #50: triage: cap open triage questions (`triage.maxOpen`, digest) and make auto-triage per class and confidence. Pipeline: milestone (new REPO.md fields, a migration, a stateVersion bump, manage.md intake changes). Priority: medium. Confidence: standard.
   Evidence: the issue reports 18 triage questions filed at once after the M1 retro. `grep maxOpen` finds no existing implementation in scripts, commands, agents or templates.
   Why: the owner answers from a phone and cannot clear 18 questions in one pass.

## Cut by maxItems (not reported, need a later run)

67, 68, 73, 76, 77, 86, 87.

## Not work

None among the five reported.

## Watermarks

alerts=none
ci=44152374384 (unchanged, not checked)
issue=66 (one below the lowest cut issue, 67)
