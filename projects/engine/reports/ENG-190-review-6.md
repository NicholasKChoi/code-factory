# ENG-190 review 6

- Branch: `eng-190-babysit-green-skipped-required-check`, tip `6a0d6040745db929937c89e29bb6e8c53ebafc5b`
- Base: `origin/main` at `7797143` (ENG-181 integrated). Full review (first review of this ticket).
- Diff: `commands/manage.md`, `commands/init.md`, `docs/guide.md`, `tests/acceptance/test_checks_evidence.py`.

## Blocking findings

None.

## Acceptance criteria

1. (respec 1) Script decision under test: **pass**. `test_checks_evidence.py:196-207` runs two rows. Row `[ci]` has a `ci` check `skipping` and a logged `#12 babysit: GREEN at A`, with recorded = current = A. It asserts exit 1, a `pr checks` call, and no `qualified at` line (`assert_pin` -> `not qualified at A`). Row `[]` asserts exit 0, no `pr checks` call, and pin A. The implementer's mutation `checks-evidence.sh:52` -> `[[ $head == "$recorded" ]]` (logged GREEN shortcuts a non-empty list) fails `:205` on row `[ci]`. I read `checks-evidence.sh:52` and `ci-wait.sh:123` and confirmed each break reaches the asserted value.
2. (respec 1) Prose scenario: **pass**. I traced Mode `babysit` (manage.md:2061-2104). With a babysitter GREEN and `requireChecks` true, the manager logs the GREEN line and then always makes the foreground `checks-evidence.sh` call before any `merge.sh run`. With `[ci]` skipped, that call runs `ci-wait.sh`, which exits 1 (`ci-wait.sh:123` counts `skipping` as bad). That gives a `checks-failed` decline under Decline line classes (manage.md:1855-1857, which name "skipped") with the call's line as detail, and no merge. With `[]`, the logged GREEN at the unmoved recorded head shortcuts with no wait. With `requireChecks` false, no call is made (2102).
3. (respec 1) Every babysit GREEN merge-path statement agrees: **pass**. I grepped `GREEN` over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md`. Every statement carries the rule or defers to On GREEN: open-PR step 2 (1377-1379), Stale PR body (1731), Auto-merge intro (1746-1748), checks condition (1763-1767), Head pin (1805-1809), Decline `<reason>` detail (1841-1842), Rebases `--in-flight` (1991-1993) and `start` (2000-2003), Mode `babysit` Exit 0 (2063), the verdict GREEN bullet (2069-2071), and On GREEN (2083-2104). Line 351 (the `ci` route retire point) lists outcomes only. `agents/babysitter.md` is out of scope.
4. init offer: **pass**. `commands/init.md:99-102` offers `CI` for the `ci.yml` workflow (which sets `name: CI`) and `.github/workflows/lint.yml` for the unnamed one. The base text said "else its file name", which gives `lint.yml`.
5. No doc under `docs/` or `README.md` calls a babysitter GREEN sufficient evidence: **pass**. `docs/guide.md:289` now says the opposite, and no other doc mentions it.
6. No INVARIANTS.md regressions: **pass** (see below).

Bug record: the regression test passes at the base. That is expected here. The ticket puts the defect in prose, Scope says "No script changes", and the fix has no runnable code. The implementer's report records the prose instead: the scenario, the base prose (manage.md Mode `babysit` GREEN bullet, On GREEN, and the checks condition) quoted with base SHA 7797143, and the changed prose quoted. The base prose does not give the corrected behavior. No base checks-condition source covers a babysitter GREEN, and no base text makes the `checks-evidence.sh` call. The high-risk hotspot (the script's list-gated shortcut) has a test that a mutation fails.

## Invariants touched

- Merging stays gated: holds. The new step adds only a read-only call (`checks-evidence.sh` never readies or merges, per its header lines 2-3). The call can only decline, and it runs before `merge.sh run`.
- Rules agree across agents: holds (criterion 3). The Decline class for exit 5 (`checks-failed`) and the exit-5 `issue:` and handoff handling match open-PR step 3 (1405-1407) and Mode `babysit` (2052-2055).
- Plugin paths stay portable: holds. The call is written `${CLAUDE_PLUGIN_ROOT}/scripts/checks-evidence.sh`.
- State upgrades: not touched. No REPO.md field or format changes.

## Mutation record check

`mutation-items.sh` over `origin/main...HEAD` printed `at 6a0d6040... 362261a5d05df235`, which equals the hash in `ENG-190-implementer-5.md`. Items `:196` (test), `:199` (row, both values), `:205`, `:206`, and `:207` each have a row whose failing line is the item's own. For `:207` the failure surfaces through `assert_pin` at `:74`, called from `:207`. The claimed case "skipped required check" has its own break (`skipping` removed from the `bad` set gives 124 != 1 on row `[ci]`).

The implementer edited no pre-existing test assertion.

## Linter

`commands.lint` (via run.sh): exit 0.

## Bot reconciliation

`REPO.md` has no `reviewBot` block. Skipped.

## UI inspection

Not run: `commands.preview` is empty, and this diff has no browser UI.

## Non-blocking notes

- `test_checks_evidence.py:196-207` repeats the shape of `test_logged_green_does_not_shortcut_a_required_check` (`:184-194`), varying only `entries`, the `[ci]` exit code, and the added `assert_pin`. Both could be rows of one table. Two blocks is below the three-block rule, and the ticket asked for the case "next to the existing test", so this is not blocking.
- With `requireChecks` true, On GREEN makes the call "always", before the other conditions are judged. A PR that fails `risk` or `stack` can still spend up to 300 s in the foreground. The ticket prescribes this ("always make the ... call ... before any `merge.sh run`").
- manage.md:1991-1993: "pinned to the recorded `headSha`, a babysitter GREEN only after its own ..." reads awkwardly, but its meaning is clear.

## Coverage

- Files reviewed: all four files in the diff, plus `scripts/checks-evidence.sh`, `scripts/ci-wait.sh` (the bad-bucket set), `agents/babysitter.md` (Tick), manage.md open-PR pass step 3, Auto-merge (conditions, Head pin, Decline line), Rebases, and Mode `babysit` in full.
- REPO.md Review checklist: Every diff (no REPO.md field change; plugin paths; rule consistency greps done) and Engine prompts. The step runs in the manager. Its inputs (`openPRs.<PR>.headSha`, `$PROJECT_DIR`) are present in both drive and interactive sessions, and the call is in `allow.sh`'s always-allowed group, so it works headless. Scripts, Bot, and Hook sections: not touched.
- I ran no acceptance tests, per my role. I judged the test by reading it and the implementer's mutation record.
- The init.md claim rests on the ticket's listed Unverified assumption: an unnamed workflow is reported by its path in `workflow`. I did not verify that against GitHub.

## Verdict
verdict: APPROVE
tip: 6a0d6040745db929937c89e29bb6e8c53ebafc5b
