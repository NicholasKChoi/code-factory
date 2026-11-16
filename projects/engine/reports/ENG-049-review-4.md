# ENG-049 review 4 (Rework 3)

**Verdict: REQUEST CHANGES** (two text-only fixes to the same exit-code mapping)

- Branch: eng-049-retro-pick-reconciles-open-prs at 6086b193e1dc475d86cda3400c94b2bc89079540.
- Mode:
  - Commit 6086b19 is reviewed in full against Rework 3's Required fixes.
  - The rest is reviewed in delta mode from a006e40, the tip earlier gates passed. Nothing outside 6086b19 changed.
- Diffs read:
  - `git diff a006e40..HEAD`, all five files.
  - `git diff origin/main...HEAD --stat`. The only test file on the branch is the new `tests/acceptance/test_checks_evidence.py`, and no pre-existing test was edited.

## Blocking findings

1. `scripts/checks-evidence.sh:14` - contract (text)
   - **What:** the header says `# Exit 1: gh pr view failed or returned no head; nothing else ran.`
   - **Why it is wrong:** the script also passes `ci-wait.sh`'s exit through (`exit "$code"`, line 62), and `gh pr checks --watch --fail-fast` exits 1 when a check fails. So exit 1 also means `ci-wait.sh` ran and found a failed check. The branch's own test proves this: `test_decisions` row 3 expects exit 1 with `pr checks` called (`test_checks_evidence.py:71-72`).
   - **Why it matters:** a reader who maps exit 1 to "no current head, nothing ran" mislabels a failed CI run. The implementer's Doc claims list maps this line only to the two `exit 1` branches.
   - **Direction:** replace the line with exactly:
     `# Exit 1: gh pr view failed or returned no head (nothing else ran), or ci-wait.sh exited 1.`
   - **Facts kept:** gh pr view failed; gh pr view returned no head; nothing else ran (now scoped to those two cases).

2. `commands/manage.md:778` - contract (text)
   - **What:** the same mapping in the open-PR pass checks bullet reads `Every other exit (1 no current head, 3 not qualified ...`.
   - **Why it is wrong:** exit 1 is also the code for a failed or missing check passed through from `ci-wait.sh`, as in finding 1.
   - **Direction:** replace `1 no current head,` with exactly `1 no current head or a failed or missing check,`. Re-wrap the paragraph at its existing width. Change nothing else.
   - **Facts kept:** 1 means no current head; 3 means not qualified with `babysit` false; 124 means checks still pending at the bound; any other exit is a failed or missing check; every non-zero exit means the PR does not qualify this pass and is checked again later.

Both fixes are text only. The behavior is correct: every non-zero exit already means "not qualified", and the `<reason>` comes from the script's output line, which is accurate for each path (`ci-wait.sh exited 1`).

## Spec gaps

None.

## Rework 3 Required fixes

| Fix | Landed |
|---|---|
| `scripts/checks-evidence.sh`: arguments, decision order, exits, one output line, fail-closed; header; `bash -n` and shellcheck clean | Yes. The exit 1 header line is wrong (finding 1). |
| `tests/acceptance/test_checks_evidence.py`: eight cases as table rows; the gh stub tells `pr view` from `pr checks` and records calls; `Scratch.stub_gh` unchanged; mutation record | Yes |
| `scripts/allow.sh`: rule and header list; acceptance case for a plain run | Yes |
| manage.md checks bullet calls the script, sets the Bash timeout, states the exits | Yes. The exit 1 gloss is wrong (finding 2). |
| CHANGELOG names the script and the allow rule; sweep re-run and listed | Yes |

## Acceptance criteria

1. (respec 1) Mode: `drive` open-PR pass, both retro branches, reconcile then Auto-merge over the candidate rows: **pass**. Delta: unchanged since a006e40, which review 3 passed.
2. (respec 1) Drive table, `next` step 2 pointers: **pass** (unchanged).
3. (respec 1) Candidate set, `openPRs` read only for the recorded head, milestone rows never candidates: **pass** (unchanged, manage.md:747-751).
4. (respec 3) Evidence sources, and checks decided only by calling the script: **fail**, on finding 2.
   - The call itself is correct: manage.md:771-783 passes `<host>/<repo> <PR> <recorded head> "$PROJECT_DIR" <babysit>`, runs in the foreground with a 6-minute Bash timeout over the 300 s bound, and says only exit 0 qualifies and a later pass re-checks.
   - No head comparison, GREEN match, or `ci-wait.sh` command of its own is left in the pass text.
   - It fails only because its exit gloss misstates exit 1.
5. (respec 3) Script behavior and the eight cases, each failing against the named wrong scripts: **pass**.
   - Rows 1-6 and the "nothing recorded" row, plus tests 7 and 8, each fail against the matching wrong script.
   - I checked each by reading. The mutation table in implementer-4 agrees.
6. (respec 3) Exit 2 without gh, fail-closed view, one output line naming the head, header lists arguments and exits, no writes: **fail**, on finding 1 (the header's exit 1 line). The behavior passes.
7. (respec 3) allow.sh rule matches the manage.md command form, the header names the script, and a test covers it: **pass**. The quoted `bash "${CLAUDE_PLUGIN_ROOT}/..."` form is the same one manage.md:1078 uses for `ci-wait.sh` under the `ci-wait.sh *` rule.
8. (respec 3) `ci-wait.sh` runs only with babysit true; Mode: `babysit` and `templates/REPO.md` are unchanged: **pass**. Exit 3 comes before any `timeout`/`ci-wait.sh` (script lines 50-53), and neither file is in the diff.
9. (respec 2) Babysit-in-flight skip, not-qualified handling: **pass** (unchanged).
10. (respec 2) A `not auto-merged:` line is never open: **pass** (unchanged). The script's output lines never contain `#<n> babysit: GREEN at`, so a reason logged into a `needs-you:` line cannot later count as a GREEN.
11. (respec 1) Merged candidates are reconciled per Merges, with no Rebases step: **pass** (unchanged).
12. (respec 1) Backlog intake sentences: **pass** (unchanged).
13. (respec 1) No re-pick, next milestone waits, retro never runs inside a pass: **pass** (unchanged).
14. (respec 1) Interactive `next` unchanged: **pass** (unchanged).
15. (respec 3) Auto-merge lists the caller and its conditions are unchanged; no new `gh pr ready`/`merge`: **pass**. The script's only gh call is `pr view`, and ci-wait.sh's only call is `pr checks`.
16. (respec 2) Retro-block scope agrees everywhere; sweep: **pass**.
    - I grepped README, docs, templates, agents, commands, and the workflow for script lists.
    - The only complete list is the allow.sh header, and it is updated.
    - init.md:167 is not an enumeration.
17. (respec 3) CHANGELOG entry: **pass**.
18. (respec 3) `bash -n`, shellcheck, and lint pass: **pass**.
    - I ran `commands.lint` and it exited 0 with shellcheck present.
    - Acceptance is not run by review. Implementer-4 records 279 tests OK.
19. No INVARIANTS.md regressions: **pass** (see below).

## Invariants

- **Merging stays gated:** holds. The new script reads only, and allow.sh adds no gh write rule.
- **Rules agree across agents:**
  - Holds for behavior: manage.md, the script header, the CHANGELOG, and the allow.sh header agree, and the GREEN line form at manage.md:1083 matches the script's regex.
  - Holds except for the exit 1 meaning (findings 1-2): the script header and manage.md agree with each other but not with the code.
- **Plugin paths stay portable:** holds (`${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`).
- **State upgrades:** not touched. No REPO.md field or state format changed.

## Correctness notes (checked, no finding)

- The SHA match is whole-token. The head is validated as lowercase hex before it reaches the ERE, so no regex metacharacters get in. The pattern is `#$pr babysit: GREEN at $head([^0-9a-f]|$)`: the space after `$pr` blocks `#123` for `#12`, and the terminator blocks extensions.
- An empty recorded head can never equal a validated non-empty head.
- A grep read error (exit 2) falls through to the babysit path, so it fails closed.
- `nullglob` with an empty array skips grep.
- GNU `timeout` without `--foreground` signals its process group, so the `gh pr checks` grandchild dies. Test 7 would hang for 30 s on captured pipes if it did not.

## Bot reconciliation

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Non-blocking notes

1. `scripts/allow.sh:7` is now 118 characters. The rest of the header wraps at about 100. Re-wrap when touching it.
2. Exit codes can collide on pass-through: if `gh pr checks` were ever to exit 2 (gh's "cancelled") or 3, it would read as a usage error or as "babysit false". Every non-zero exit is already "not qualified", so this is harmless today.
3. Type Bug, base-failure record:
   - The test pins a script that Re-spec 3 created, so at the base it can fail only because the file is missing (setup).
   - The mutation table in implementer-4 stands in for the base-failure record. It covers the three wrong scripts the ticket names.
   - The original defect is in prose, and earlier gates accepted it on that basis.
4. Implementer out-of-scope note, carried forward: repos that ran `allow.sh` before this change lack the new rule, and upgrade.md's Permissions check only probes `gh pr merge`. This fails closed (the PR goes to Needs you). Backlog candidate.
5. The `GREEN` regex is not anchored after the run log's time prefix, so a line that merely quotes `#12 babysit: GREEN at <sha>` would match. No writer produces such a line today.

## Coverage

- **Read in full:**
  - `scripts/checks-evidence.sh`
  - `tests/acceptance/test_checks_evidence.py`
  - the `scripts/allow.sh` diff and header
  - manage.md:740-800 and 1076-1090
  - CHANGELOG entry
  - `scripts/ci-wait.sh`
  - `tests/acceptance/fixture.py` (`Scratch`, `run`, `stub_gh`)
  - `InstallDocsTest` in `test_checkout.py`, for the allow-test style
- **Not run:**
  - acceptance tests (review does not run them)
- **Not done:**
  - UI inspection (`commands.preview` is empty and there is no UI)
  - LSP (not available)
- **REPO.md Review checklist:**
  - Every diff and Scripts sections applied.
  - The Bot and Hook sections are not touched.
