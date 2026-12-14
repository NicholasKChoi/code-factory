# ENG-222 review 6

Branch `eng-222-link-py-urls`, tip `6d8fec17829027118fb52a087249bb53b99ab851`, base `origin/main` (2828c80). Full review (first review of this ticket; no delta mode). Scratch `worktrees/review-eng-222-link-py-urls`.

## Blocking findings

1. `tests/acceptance/test_link.py:115` - test - The `("state", "README.md")` leg of `test_missing_or_unknown_repo_md_values_exit_3` cannot fail. The scratch state dir has no `README.md`, and nothing pushes `origin/code-factory-state` before this test. So `state README.md` exits 3 even with a valid REPO.md. My probe (a `LinkCase` subclass with the setUp REPO.md) printed `state 3 '' 'link.py: origin/code-factory-state does not exist'`, while `pr 7` and `code README.md` both exit 0. Criterion 8 says `code`, `state`, and `pr` exit 3 on a missing or empty `host`/`repo`. Nothing checks the state half of that. - Why it matters: if `state` builds its URL without `repo_identity`, it prints `https:///acme/widgets/blob/...` and the suite stays green. - Direction: at the start of the test, call `self.push_state("notes/a.md", "a\n")`. Use `("state", "notes/a.md")` in the loop. Before the loop, while REPO.md is valid, assert that each of the three legs prints a URL with `self.ok(kind, arg)`; that is the precondition. The production change it then fails on: in `scripts/link.py:190`, for `kind == "state"`, replace `repo_identity(factory)` with an unchecked `read_repo_md(factory, ("host", "repo"))` lookup that defaults to `""`. At this tip the state leg exits 3 with and without that break. With the fix it exits 3 at the tip and 0 under the break (the `host ""`, `host` empty, and `repo ''` rows), failing at `test_link.py:62`.

2. `tests/acceptance/test_link.py:294`, `:304`, `:313`, `:320` - convention - Four preview tests differ only in the deployments they stage and the URL they expect. Each is `self.stage([...])` followed by `self.assertEqual(self.ok("preview", "9"), <url>)`, which is copied blocks instead of a table (common.md Tests). The exemplar `tests/acceptance/test_lock.py:210-246` uses a named-row table with `self.subTest(name)`. - Direction: merge them into one table test, for example `test_preview_picks_the_newest_qualifying_deployment`. Make each row `(name, deployments, expected_url)`, with the rows `"a newest status that is not success skips the deployment"`, `"the newest status is chosen by time, not list position"`, `"an empty environment_url skips the deployment"`, and `"the environment name never filters"`. Loop with `with self.subTest(name): self.stage(deployments); self.assertEqual(self.ok("preview", "9"), expected_url)`. `test_newest_successful_deployment_wins_whatever_the_list_order` (`:285`) can be a row too, as long as its `sha=` assertion (`:292`) stays (in that row or in its own test). Record one mutation row per table row.

3. `tests/acceptance/test_link.py` (mutation record in `reports/ENG-222-implementer-5.md`) - test - The `mutation-items.sh` hash matches (`at 6d8fec17... de48ee6ce2ffead0`, the same as the report), so I checked the record row by row. The record keys its rows by test name, not by item `file:line`, and names no failing `file:line`. These items have no row with a failing break on their own assertion:
   - `:56` `assertEqual(done.stderr, "")`: no break is listed. One that fails it: print a line to stderr on success, for example in `tip_sha` after the fetch.
   - `:105` `assertEqual(self.link("preview", bad).returncode, 2)`: every listed `pr_number` break is in the shared `positive_int`, so `:104` fails first and `:105` never runs. A break that fails it: in `main` (`link.py:289`), give `preview` `int(argument)` without `positive_int`. `preview 0` then exits 3 instead of 2.
   - `:118` name claim "missing REPO.md" (`:120`): the only listed break (HOST/SLUG `.*`) checks the missing key at `:123`. Nothing is recorded for a missing file. Either record a break that fails `:120`, or delete the claim and the assertion if none can.
   - `:214` absolute path: the listed breaks do not fail it on its own. `rel = basename` fails `:213` first. I removed the `isabs` branch (`link.py:214-216`) in a probe of `state_path`, and it still returned `notes/a.md`, because `Scratch.root` is already `realpath`'d (`fixture.py:45`). A break that fails it: `if os.path.isabs(raw): raise no_url(...)` at the top of `state_path`.
   - `:331` rows `failure` and `[]`, and the no-deployments case at `:335`: the record says "not applicable". Breaks that fail them: drop the `!= "success"` test at `link.py:268` (the `failure` row prints `https://x.example/`), and index the first status or deployment without a guard for `[]` and `stage([])`.
   - Why it matters: an item with no failing break of its own is not shown to be able to fail (common.md Tests). - Direction: after fixes 1 and 2, re-run the breaks and write the record as one row per `mutation-items.sh` item: the item's `file:line`, the break, and the failing `file:line`. Add a claim row for each claim in a test name. Keep the precondition and guard notes for `:42` and `:137`.

## Acceptance criteria

1. pr URL, no network, `0`/negative/non-integer exit 2: pass (`test_link.py:97-105`; `link.py:276-293`).
2. code SHA is the full `origin/<baseBranch>` SHA, not HEAD or the branch name: pass (`:133-139`; `link.py:146-154`).
3. (respec 1) code exits 3 for absent, directory, past-end, `b < a`, and line 0, and accepts in-range lines with a suffix. The final-`\n`, no-final-`\n`, and empty-file boundaries each have a case: pass (`:149-184`; `link.py:173-178`, count `data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)`).
4. space and literal `#` encoded and resolved: pass (`:192-198`; `quote(os.fsencode(path), safe='/')`, the suffix regex is anchored at the end).
5. failed fetch falls back to the last fetched ref, and exits 3 without one, for code and state: pass (`:200-206`, `:262-268`).
6. (respec 1) state URL for relative and absolute paths, plus the line check: pass (`:210-228`). The `:214` record gap is in finding 3.
7. state exits 3 for pushState false, not at origin, unpushed edit, `..`, and absolute outside: pass (`:230-260`).
8. REPO.md missing or empty `host`/`repo` makes code, state, and pr exit 3, and an unknown form exits 3: **fail (test)**. The code behaves correctly (`link.py:108-113` runs before each subcommand), but the state leg of the test cannot fail (finding 1).
9. preview picks the newest qualifying deployment (ordering, newest status, empty URL, any environment): pass (`:285-325`). The table form is finding 2.
10. preview exits 3 with empty stdout on a gh failure or when nothing qualifies: pass (`:327-343`). A head-call or deployments-call failure ends at exit 3 by construction (no SHA, or no deployments), so the dropped rows could not fail, as the implementer noted.
11. one stdout line on exit 0, none on exit 3, and the usage errors exit 2: pass (`:53-64`, `:84-93`).
12. allow rule printed, and upgrade.md names `link.py` and its cost: pass (`:347-349`, `scripts/allow.sh:85`, `commands/upgrade.md:75`).
13. (respec 1) executable (`os.access`), and the header states stdout forms, exits, and caller actions: pass (`:81-82`; mode 0775; `link.py:12-21`).
14. No INVARIANTS.md regressions: pass.

## Invariants touched

- Merging stays gated (`scripts/**`): holds. The only gh calls are `gh pr view --json headRefOid` and `gh api` GETs with no `-X` or fields (`link.py:255`, `:259`, `:264`). Nothing creates, readies, or merges.
- Rules agree across agents: holds. The new upgrade.md bullet matches its siblings' form, and no other prompt lists the allow rules (I grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`).
- Plugin paths stay portable: holds. upgrade.md names `link.py` with no absolute path.
- State upgrades are never skipped: the diff touches none of its paths, and no REPO.md field changes, so no migration is needed. That matches the ticket.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Lint

`commands.lint`: passes (bash -n, py_compile, shellcheck, `test_allow_coverage.py` 19 OK, migration-check).

## Non-blocking notes

- `link.py:116-121`, `:149`: a fetch that hangs past `GIT_TIMEOUT` (120 s) raises `TimeoutExpired`. `run` turns that into exit 3 ("git could not run"). The header says "A failed fetch is not an error", and Scope says a failed fetch goes on with the last fetched ref. A hung fetch is a failed fetch too. Consider letting `tip_sha` ignore an `Exit` from the fetch call. I did not reproduce this: it needs a remote that hangs.
- `link.py:66`, `:271`: preview accepts `http://` environment URLs. The design's `links=` field (design/M5.md "links= board field") takes only `https://` URLs and makes `board.py add` exit 2 on anything else. An http preview would reach a filer as exit 0 and then be refused by the board. This belongs to the board ticket, but the two contracts should be made to agree.
- `link.py:62`: Python's `$` also matches before a trailing newline, so `f.txt#L1\n` is accepted as `f.txt#L1`. No production caller passes that.
- `test_link.py:42` (setup guard) and `:137` (precondition `HEAD != origin tip`) have no break. Both are the precondition assertions common.md asks for, and I accepted them.
- The REPO.md hand reader (`link.py:58-105`) does not reuse `run-pass.py` `read_fields`. That helper strips quotes and guesses at forms, and PROJECT.md Decisions 2026-11-23 requires a reader that rejects unknown forms, so a separate reader is justified.

## Coverage

I read `scripts/link.py`, `tests/acceptance/test_link.py`, `scripts/allow.sh` (diff), and `commands/upgrade.md` (diff) in full. I compared against `tests/acceptance/test_lock.py` (the exemplar), `tests/acceptance/fixture.py`, `scripts/run-pass.py` (REPO.md reader, fetch call), `scripts/ticket-deps.py` (gh `--repo` use), `scripts/driver-handoff.py` (header style), and `scripts/code-repo.sh`. I ran two probes under `/tmp/review-ENG-222`: the REPO.md-table legs with a valid REPO.md, and `state_path` without its `isabs` branch. I ran no acceptance tests. Review checklist: Every diff (no REPO.md field change, so no migration needed; the rule-agreement grep is done) and Scripts (header against parsing and exits, which match; the git commands run in the code repo from `code-repo.sh` or in FACTORY_DIR; no destructive step). There was no UI inspection: no UI changed, and `commands.preview` is empty.

## Required fixes

- [ ] tests/acceptance/test_link.py:115 - Push a state file first (`self.push_state("notes/a.md", "a\n")`) and use `("state", "notes/a.md")` in the loop. Before the loop, with REPO.md valid, assert that each of the three legs prints a URL with `self.ok`. Then the state leg fails when `link.py:190` reads host and repo unchecked for `state` (exit 0 with `https:///acme/widgets/...` instead of exit 3 on the `host ""` rows).
- [ ] tests/acceptance/test_link.py:294 - Merge the four preview tests at `:294`, `:304`, `:313`, and `:320` (and optionally `:285`, keeping its `sha=` assertion) into one named-row table, `test_preview_picks_the_newest_qualifying_deployment`, with rows `(name, deployments, expected_url)` looped with `self.subTest(name)`, as in the `test_lock.py:210-246` table.
- [ ] tests/acceptance/test_link.py:56 - After the two fixes above, re-run the breaks and write the mutation record as one row per `mutation-items.sh` item, with the item `file:line`, the break, and the failing `file:line`, plus one claim row per test-name claim. These have no failing break of their own today: `:56` (a stderr line printed on success), `:105` (preview skips `positive_int` at `link.py:289`), the missing-REPO.md claim at `:120` (record a break or delete it), `:214` (`state_path` rejects absolute paths), and `:331`/`:335` (drop the `!= "success"` test at `link.py:268`; an unguarded first status or deployment for `[]`).

## Verdict

verdict: REQUEST_CHANGES
tip: 6d8fec17829027118fb52a087249bb53b99ab851
text-only: no
