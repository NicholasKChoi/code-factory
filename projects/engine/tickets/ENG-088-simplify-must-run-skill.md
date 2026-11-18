# ENG-088: batch gate simplify agent must run /simplify and prove it

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents (Paths match `commands/manage.md`, `commands/init.md`, `commands/upgrade.md`; keep the simplify brief, the always-allowed script set, and the exit-code mapping consistent wherever they are stated); Merging stays gated (Paths match `scripts/**`; the new script reads the report and git refs only and never pushes, opens, or merges a PR); Plugin paths stay portable (Paths match `commands/**`; the new manage.md calls name the script as `${CLAUDE_PLUGIN_ROOT}/scripts/...`)
- **Unverified assumptions**: a general-purpose subagent can invoke the `/simplify` skill (Skill tool) from a task checkout, and the skill ends with output the agent can quote; unit tests cannot exercise a live agent launch, so this is only observable in a real batch gate
- **LOC estimate**: 125 (new `scripts/` proof-check script about 80; `commands/manage.md` Batch gate step 2 prose about 30; one `scripts/allow.sh` rule and its header; `commands/init.md` and `commands/upgrade.md` Permissions prose about 10)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #67; discovery report `.claude/code-factory/discovery/standalone-2026-11-17-5.md` (the launch prompt's `reports/discovery/` path does not exist)

## Context

Chore: no behavior the owner sees changes except that a batch gate whose simplify pass skipped the skill is now caught.

`commands/manage.md` Batch gate step 2 launches one general-purpose agent (there is no `agents/simplify.md`) and its brief says "run `/simplify` in each task checkout". In a real run (issue evidence: SGS-157 batch gate) the agent reviewed the diff by hand and never invoked the skill. Nothing in the brief asks for proof, and step 2 says nothing about what the manager does with a report that lacks it, so the gate passed on findings that did not come from the skill.

Step 2 trims bottom-up: after each member's trim it rebases the next member up onto the new tip (fork point recorded first), and the manager then records the new tips as each row's branch tip ("Record the new tips"; Recorded PR head notes the row's `branchTip` holds simplify's tips before any push). A relaunch can add a trim commit to a lower member, so every member above it must be rebased again in the same order. The relaunch bound follows the owner's answer to Q103: one relaunch, matching the Rules entry that reruns an agent once when its report is missing; when that relaunch also fails, the batch stops under Needs you.

Risk is `high` (owner answer Q107): the change adds a fail, relaunch, stop branch to the Batch gate control loop and decides the rebase range on a relaunch, both strongModelTriggers. A wrong decision pushes code that was never simplified or leaves upper members off the new tip, so the decision (which members lack a verified proof line, the relaunch range, and the once-only bound) moves out of prose into a script the manager calls, and an acceptance test on that script guards it. The prose keeps only the call and what the manager does with each outcome.

The commit check uses ancestry, not existence: the Rules entry on verifying agent claims uses `git cat-file -e <sha>^{commit}`, which proves only that the object is in the checkout, so a SHA from another branch would pass it. Known limits the script accepts: a quoted-output proof and a "no change, names the skill" proof are self-attestation the script can only check for presence, and a SHA that is an ancestor of the branch but predates the simplify run (an implementer commit) also passes the ancestry check.

## Scope

- (respec 2) New script under `scripts/` (bash, following the `scripts/discovery.sh` exemplar: usage header, `set -euo pipefail`, parsing in a python heredoc when needed) that makes the proof decision for one simplify run. Inputs: the simplify report path, which run it is (the first run or the relaunch), and the batch members bottom-up, each with its branch, its task checkout, and whether simplify trims it in this run. Its argument syntax is the implementer's; the usage header states it. Output lines, one per fact, in a fixed parseable form the implementer documents in the usage header:
  - one line per trimmed member that lacks a verified proof line, bottom-up;
  - on the first run with any such member, the relaunch range: every member from the lowest trimmed member lacking the line through the top of the batch, in order, each marked as rerunning `/simplify` (it lacks the line) or rebase-only;
  - a final verdict line: pass, relaunch, or stop.
  Exit codes distinguish pass, relaunch, stop, and a usage or unreadable-report error (four distinct codes; the values are the implementer's and are stated in the usage header and in the manage.md call). A missing line on the relaunch run is always stop, never a second relaunch; the script, not the prose, enforces the once-only bound. On the relaunch run it checks only the members marked trimmed in that run (the ones rerunning `/simplify`).
- (respec 2) Same script, the proof line: the step 2 brief fixes one report line per trimmed member in a form the script parses (a flat line naming the member's branch and the proof kind; at most five fields, so it is checked by hand, no schema library). Proof kinds: the skill's quoted output, the trim commit SHA, or no change made naming the `/simplify` skill. A SHA proof verifies only when `git -C <member checkout> merge-base --is-ancestor <sha> <member branch>` exits 0; a non-zero exit (not an ancestor, or not a commit) counts as a missing line. A line for a branch that is not a trimmed member is ignored. Skipped-trim members keep their existing report line.
- (respec 2) `scripts/allow.sh`: add an allow rule for the new script, so `tests/acceptance/test_allow_coverage.py` covers the new call from `commands/manage.md`. (respec 3) The rule joins the plain-`allow.sh` group (the `rules` array every run adds, no flag), like `next.sh` and `discovery.sh`.
- (respec 3) Every doc that names the always-allowed script set, each of which becomes untrue without the new script:
  - the `scripts/allow.sh` usage header, "Always allowed: the plugin's bookkeeping scripts (...)";
  - `commands/init.md` Permissions, the "base, always" rule group item;
  - `commands/upgrade.md` **Permissions check**: the "Always look up" script list, the list of scripts that need no flag (`allow.sh` grants these without a flag), and the "What each missing rule costs" sentence (without the rule the batch gate's proof-check call is denied in a headless pass). Without this an existing owner whose settings lack the rule is never told to rerun `allow.sh`.
- (respec 3) Tests for the new rule, in the style of `ChecksEvidenceAllowTest` in `tests/acceptance/test_checks_evidence.py` and the allow tests in `tests/acceptance/test_upgrade_plan.py` (examples): plain `allow.sh` (no flag) adds the rule; the header's "Always allowed" part names the script; `commands/init.md`'s "base, always" item names it; and `commands/upgrade.md`'s Permissions check names it in the always-look-up list, in the no-flag list, and in the missing-rule cost sentence. Each check reads only the part of the doc it covers, so a name that moves to the wrong sentence fails it.
- (respec 2) New `tests/acceptance/test_simplify_proof.py` (or the name matching the script), on `tests/acceptance/fixture.py` `ScratchCase` in the shape of `tests/acceptance/test_lock.py`, running the script as a subprocess against real git branches in a scratch repo. Cases are in the Acceptance criteria.
- `commands/manage.md`, Batch gate step 2 (Simplify), the brief: `/simplify` must be invoked through the Skill tool in each trimmed task checkout, and reviewing the diff by hand is not a substitute. (respec 2) The brief gives the per-member proof line form the script parses.
- (respec 2) Same step, the manager's check: after each simplify run the manager runs the script with the run's report and members. A pass verdict continues to suite. A relaunch verdict fails the pass (suite does not run on it): the manager logs an `issue:`, as the Rules entry for a missing report does, and relaunches simplify once over exactly the range the script printed. A stop verdict, or a usage or unreadable-report exit, stops the batch as below. The step does not restate the range or SHA rules in prose; it points at the script's output.
- (respec 3) Same step, the exit mapping in fixed form: the step holds two call lines, the first-run call passing the script's first-run marker and the relaunch call passing its relaunch marker, and one fixed-form line per exit (pass, relaunch, stop, error), each naming the exit code, the verdict, and the manager's action. The action each line must state: pass continues to step 3 suite; relaunch runs no suite, records the tips, logs an `issue:`, and relaunches once over the printed range with the relaunch call; stop records the tips, runs no suite, keeps every batch task `tested`, pushes nothing, and puts the cause under Needs you; error does what stop does. The line wording is the implementer's.
- (respec 2) Same step, the relaunch: the range keeps step 2's fork-point and rebase order; members below it are not touched. The brief names the members that run `/simplify` again (marked rerunning by the script) and tells the agent that earlier trim commits stay on their branches (it runs on top of them and reverts nothing); every other member in the range is only rebased onto the new tip below it. Skipped-trim members, `low` risk members, and base-only branches keep their existing step 2 rules. The relaunch writes its own report at a new `next.sh report` path, and the manager runs the script on it as the relaunch run.
- (respec 2) Same step, the stop: on a stop verdict every batch task stays `tested`, nothing is pushed, and the cause (naming each member the script printed as lacking proof) goes under Needs you, filed on the board when `questionBoard` is true, as step 2 already does for a failed rebase. A relaunch that fails for another reason (a `checkout.sh fetch` exit, a rebase conflict) follows step 2's existing rules for that failure.
- Same step, recorded tips: after each simplify run (the first and the relaunch), on the failing path too, the manager records each member's tip as it stands, so every row's `branchTip` matches its checkout; the trim commits stay on the branches and nothing resets them.
- A batch where every member is a skipped trim or `low` risk has no trimmed member, so the proof requirement does not apply and the script returns pass.
- (respec 2) `tests/acceptance/test_manage_next_calls.py` `REQUIRED` (or a sibling table in the same style): a row that the `## Batch gate` section holds the call to the new script, so a prose edit that drops the call fails a test. (respec 3) Rows also pin each of the two call lines (first-run marker, relaunch marker) and each of the four exit lines verbatim, so dropping a line or changing its action text fails a test; the existing moved-item test covers the new rows as it iterates the table.
- (respec 3) Same test file (or the new script's test): a test that reads the exit codes from the new script's usage header and the codes the `## Batch gate` exit lines cite, and fails unless each verdict has the same code in both.
- Grep `commands/`, `agents/`, `pipelines/`, `references/`, `README.md`, and `docs/guide.md` for any other statement of simplify's brief, report contract, or what follows a simplify report (examples: the Gate order table row, the line near "Record the new tips", Recorded PR head's note on `branchTip`) and keep them consistent; name no new wording here.
- (respec 2) The new script passes `bash -n` and `shellcheck -S warning` (CI runs both through `commands.lint`) and is run in a scratch repo before commit, per CLAUDE.md.
- `CHANGELOG.md` `## Unreleased`: one entry covering the brief, the proof check script, and the new allow rule (owners rerun `/code-factory:allow` or `scripts/allow.sh` to pick it up). No `REPO.md` field or state format changes, so no migration.

**Out of scope:** adding an `agents/simplify.md`; changing what `/simplify` does; verifying quoted-output or no-change proofs beyond their presence; the step 1 sync and the fork-point and rebase mechanics in step 2 (the relaunch reuses them unchanged); a second relaunch; changing the Rules entry's `cat-file` check for other agents' claims.

## Diagrams

```mermaid
flowchart TD
  M[manager: Batch gate step 2] -->|brief, members bottom-up| S1[simplify agent, first run]
  S1 -->|report + trim commits on task branches| M
  M -->|report, members, run=first| P[proof-check script]
  P -->|pass| SU[step 3 suite]
  P -->|relaunch + range| R[log issue:, record tips]
  R -->|brief: rerun members, rebase-only members| S2[simplify agent, relaunch]
  S2 -->|new report| M2[manager]
  M2 -->|report, range members, run=relaunch| P2[proof-check script]
  P2 -->|pass| SU
  P2 -->|stop| N[record tips; tasks stay tested; Needs you]
  P -->|usage or unreadable report| N
```

## Acceptance criteria

- [ ] (respec 2) `tests/acceptance/test_simplify_proof.py` covers, with each case failing when its rule breaks:
  - the range starts at the lowest trimmed member lacking the line and runs through the top; a trimmed member below it that has proof is not in the range, and a non-trimmed member inside it is marked rebase-only (fails if the range starts at the bottom of the batch or at the first member of any kind);
  - a SHA proof naming a real commit that is on another branch, not the member's, counts as missing (fails if the check is existence, as with `cat-file -e`);
  - a SHA proof naming a commit on the member's branch verifies, and a malformed or unknown SHA counts as missing;
  - on the relaunch run, a missing line gives stop, never relaunch (fails if the once-only bound is dropped);
  - members with no trim (none trimmed) give pass with no relaunch range;
  - each of the three proof kinds alone satisfies a trimmed member, and a report with no line for a trimmed member does not;
  - the exit code differs for pass, relaunch, stop, and an unreadable report.
  The implementer mutation-checks each case and records it in the report.
- [ ] (respec 2) Scenario record: a batch of three trimmed `standard` members (bottom to top A, B, C) where the report quotes `/simplify` output for A and describes a hand review with no proof line for B and C. The base prose (Batch gate step 2 at the base SHA, `commands/manage.md`) lets the gate continue to suite; the corrected prose has the manager run the script, fail the pass, relaunch once over the range it prints (B and C; A untouched; earlier trim commits kept; C rebased onto B's new tip), and stop the batch with every task `tested`, nothing pushed, and the cause under Needs you when the script returns stop on the relaunch report. The implementer's report quotes the base step 2 prose (file and base SHA) and the changed prose, and shows the script's output for this scenario.
- [ ] The step 2 brief requires invoking `/simplify` via the skill in each trimmed checkout and forbids a hand review in its place, and gives the proof line form the script parses.
- [ ] (respec 2) Step 2 calls the new script after each simplify run and states what the manager does on each verdict and on the error exit; a test in `tests/acceptance/` fails when the `## Batch gate` section no longer holds the call.
- [ ] (respec 2) `tests/acceptance/test_allow_coverage.py` passes with the new script's call in `commands/manage.md`.
- [ ] (respec 3) Plain `allow.sh` with no flag adds the new script's rule, and a test checks that the `scripts/allow.sh` header's always-allowed list, `commands/init.md`'s "base, always" group, and `commands/upgrade.md`'s Permissions check (always-look-up list, no-flag list, and missing-rule cost sentence) each name the script; the test fails when the name is removed from any one of them. The implementer mutation-checks the upgrade.md part and records it.
- [ ] (respec 3) `## Batch gate` holds the first-run call with the first-run marker, the relaunch call with the relaunch marker, and one line per exit (pass, relaunch, stop, error) stating the action in the Scope rule; `test_manage_next_calls.py` fails when any of these lines is dropped or its text changes (for example, a stop line that continues to suite or drops "nothing is pushed", or a relaunch call that passes the first-run marker). The implementer mutation-checks one exit line and one call line and records it.
- [ ] (respec 3) A test fails when an exit code in the new script's usage header differs from the code the matching `## Batch gate` exit line cites; the implementer mutation-checks it by changing one code on one side.
- [ ] Step 2 states that tips are recorded after each simplify run, including on the stopped path, so each row's branch tip matches its checkout.
- [ ] Every other doc statement of the simplify brief, report contract, or what follows a simplify report found by the grep agrees with step 2.
- [ ] `commands.lint` passes (it runs `bash -n` and `shellcheck -S warning` on the new script); `commands.acceptance` passes; no instruction in step 2 about the fork point, the rebase command, its abort and failure handling, or skipped trims changes meaning.
- [ ] No INVARIANTS.md regressions; the new script makes no `gh` call and no push.

## Open questions

None.

## Re-spec 1 - 2026-11-17

- Underspecified: the relaunch bound (owner question Q103), what a relaunch does to the bottom-up rebase chain and existing trim commits, what happens to recorded tips when the batch stops, and a proof line that the skipping agent could write unchecked.
- Changed: owner answer folded in (one relaunch, then stop the batch under Needs you); Scope and criteria now state the relaunch range, kept trims, recorded tips, and a checkable proof line (quoted output, a verified commit SHA, or "no change" naming the skill); the open question is removed.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 2 - 2026-11-17

- Underspecified: Risk was `standard` though the change adds a fail, relaunch, stop branch and a rebase-range decision to the Batch gate, guarded only by a prose record; the SHA check said "exists" where only ancestry proves the commit is on the branch.
- Changed (owner answer Q107, option A): Risk `high`; the missing-proof, relaunch-range, and once-only decisions move into a new `scripts/` proof-check script with stated inputs, output lines, and exit codes, tested in `tests/acceptance/`; SHA verified with `merge-base --is-ancestor`; allow rule, manage.md call test, lint and CHANGELOG added; the parsing-script Out of scope entry is dropped.
- No branch work exists yet; nothing to keep or discard.

## Re-spec 3 - 2026-11-17

- Underspecified (spec-gate 6 and 7): the new always-allowed rule left the `allow.sh` header, `commands/init.md` "base, always", and `commands/upgrade.md` Permissions check untrue, so existing owners were never told to add it; the manager's reaction to each script exit lived only in prose, pinned by nothing beyond the call's presence.
- Changed: Scope adds the three docs and a test that each names the script (upgrade.md lookup included); step 2 holds two call lines (first-run and relaunch markers) and one fixed-form line per exit, pinned verbatim in `test_manage_next_calls.py`, plus a test that the usage header's exit codes match the codes manage.md cites; Invariants adds Plugin paths stay portable.
- No branch work exists yet; nothing to keep or discard.
