# ENG-330 implementer report

- Ticket: ENG-330 (Add the write-access trust rule and route every issue reader through it)
- Branch: eng-330-trust-rule-issue-readers
- Tip: d66c60ecd57ab20dc42676e54c80f0e02228160f (3 commits on origin/main 880eafd5)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-330-trust-rule-issue-readers
- First pass (no Rework or branch before); the checkout was created fresh, so the own-commit check was skipped.

## Files touched

- `scripts/trust.py` (new): `Trust`, `open_trusted_issues`, CLI `issue` and `check`, contract header.
- `scripts/ghapi.py`: public `pages()`; Contract block gains its line.
- `scripts/discovery.py`: `open_issues` returns (trusted numbers, left-out count) via `trust.open_trusted_issues`; `uncovered` prints the stderr count line; `new_issue` uses trusted numbers; header updated.
- `scripts/brief.py`: `issues_part` uses `open_trusted_issues`; `WRITERS` removed.
- `scripts/start-pass.py`: `issue_text` uses `trust.Trust(...).trusted(issue)`; `WRITERS` removed.
- `scripts/run-pass.py`: ticket `item` prompt line names `python3 <plugin>/scripts/trust.py issue <FACTORY_DIR> <n>` and says to leave out an issue it exits 3 on; `extra` carries `factory` in place of `repo`; `import shlex`.
- `scripts/allow.py`: BASE gains `("trust", " *")`.
- `agents/discovery.md`: Issues bullet reads through `trust.py issue`, skips exit 3, reports `untrusted issues: <k>`; watermark rule unchanged.
- `commands/plan.md`: step 1 runs `locate.py`, then `trust.py issue "$FACTORY_DIR" <n>`; exit 3 tells the user and stops; any other exit stops with stderr.
- `pipelines/discovery.md`: standalone row, the due sentence, and the `uncovered` usage comment say write-access authors only.
- `tests/acceptance/ghstub.py`: `author`, `rest_issue`, `rest_comment`, `stub_trust` (a Python REST gh: issue list, one issue, `collaborators/<login>/permission`, issue comments, logged calls); `stub_issues` rows are now owner-authored issues.
- `tests/acceptance/test_trust.py` (new).
- `tests/acceptance/test_ghapi.py`: `PagesTest`.
- `tests/acceptance/test_discovery.py`: two new tests; plugin-dir copies add `trust.py`, `link.py`.
- `tests/acceptance/test_brief.py`: `issues` helper uses `stub_trust` with authors; new test.
- `tests/acceptance/test_start_pass.py`: `gh_issue` uses `stub_trust`; new stop rows; new test.
- `tests/acceptance/test_run_pass.py`: new prompt test.
- `tests/acceptance/test_allow.py`: `AllowBothFormsTest.ADDED` gains `trust.py`.

## Tests run

- `test_trust` 12/12 pass: every C1 rule row, with OWNER and Bot making no permission call; a failed or formless lookup is untrusted, counted once, and not retried; a passed deadline is untrusted, not an exception; one lookup per login per object; `open_trusted_issues` keeps the listing order and counts the rest, and a failing listing raises; `trust.py issue` exits 0/3/3/1/2 per the contract; `trust.py check` exits 0 or 3 per the rows, and a failed lookup is untrusted.
- `test_ghapi` 21/21 pass, including `pages` (every object across pages, GhError for non-list or non-object answers). Existing ghapi assertions unchanged.
- `test_discovery` plus `test_discovery_model` 309 pass, then 7/7 modules under test-parallel at the final tip. Covers: uncovered lists only trusted numbers, prints the stderr line when some were left out and no line when none were; due is not early for an untrusted issue above the watermark, is early for a trusted one, and gh failure stays not-due (existing test).
- `test_brief` 12 pass: a MEMBER with `read` is counted under "opened by people without write access" and not listed.
- `test_start_pass` 17 pass: MEMBER `read`, MEMBER with a failed lookup, NONE, and missing association all stop with the existing "without write access" message; a MEMBER with `write` proceeds.
- `test_allow` 33 pass. `test_run_pass`: the new test plus `test_an_item_becomes_a_checked_ticket_and_nothing_is_built` pass; the whole `test_run_pass` module passed (test-parallel, first commit; later commits touched no code it runs).
- `commands.lint` (py_compile, `test_allow_coverage.py` 20 pass, `test_load_budget.py` 9 pass, migration-check): clean at the tip.
- `commands.unit` (`bot/tests`): 162 pass.
- Acceptance spec files I added or edited (harness `tests/acceptance`, no `acceptanceSetup`): each run alone, e.g. `python3 -m unittest discover -s tests/acceptance -p test_trust.py`, and `python3 scripts/test-parallel.py test_trust test_ghapi test_discovery test_discovery_model test_brief test_start_pass test_allow` (7/7 modules passed) at the tip; `test_run_pass` by `python3 scripts/test-parallel.py test_run_pass ...` (passed).
- `test_drive_loop` (not touched by this diff) failed one case in two of three runs: `PluginUpdateTest.test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed [lock]` (`manager=held` vs `free`), with a different failure count each run. That is a lease-timing case, and nothing in this diff runs there; see Out-of-scope findings.

## Pre-existing tests edited

- `tests/acceptance/test_discovery.py:test_it_runs_without_the_exec_bit_from_a_plugin_dir_holding_code_repo_through_the_resolver` and `:test_it_exits_2_naming_code_repo_when_the_plugin_dir_lacks_it`: the copied plugin dir adds `trust.py` and `link.py`, which discovery.py now imports. Same expected values. Rule: "any other keeps its expected value and trusts its issues in its setup".
- `tests/acceptance/test_brief.py:ShowTest.issues` (helper): issues now carry `user` through `ghstub.stub_trust`/`rest_issue`. `test_goals_step_holds_the_backlog_issues_tickets_and_limits` keeps every assertion. Same rule.
- `tests/acceptance/test_start_pass.py:gh_issue` (helper): now `stub_trust` with a `user`. `test_issues_that_stop` gains rows for MEMBER `read` and MEMBER with a failed lookup, and its NONE row passes the association through `rest_issue`. Expected messages unchanged. Rule: "a test of the changed behavior gets the new expected value".
- `tests/acceptance/test_allow.py:AllowBothFormsTest.ADDED`: adds `trust.py`, the new BASE rule. Same rule.
- `tests/acceptance/ghstub.py:stub_issues`: same signature. Rows are owner-authored REST issues, so existing discovery and model tests keep their numbers. `tests/acceptance/models/discovery.json` needed no change.

## Doc claims

- `scripts/trust.py` header, every sentence. It matches `Trust.__init__`, `Trust.trusted`, `Trust._can_write`, `open_trusted_issues`, `issue`, `main`, and `test_trust.py` checks each exit. "One call per login per Trust object" is `Trust.trusted` `_known`. "Fail closed: ... a GhError (a passed deadline included)" is `ghapi._read`, which raises GhError("the deadline passed") before any call, caught in `_can_write`.
- `scripts/ghapi.py` Contract: "pages(repo, path, deadline=None) -> [dict]   every object of a paged list answer at path (which may hold a query), 100 a page, ending at the first page that is not full; an answer that is not a list of objects is a GhError." This is `ghapi.pages` -> `_pages(key=None)` (PAGE=100, `len(items) < PAGE` return, isinstance check).
- `scripts/discovery.py` header: "prints each open GitHub issue number (above <above>, default 0) by an author with write access, ... when any open issue's author lacks write access, one stderr line `discovery.py uncovered: <k> issues by authors without write access left out`". See `uncovered` (`if left_out:`). "Issues are read over REST from the repo REPO.md `host` and `repo` name, and only those whose author has write access (trust.py) count." See `open_issues` -> `trust.open_trusted_issues`. "`standalone` is also due before its interval when an open issue by an author with write access is numbered above its `issue` watermark." See `new_issue` (`open_issues(d, 30)[0]`).
- `scripts/discovery.py` docstrings of `open_issues` and `new_issue`: as above.
- `scripts/run-pass.py` prompt line: "Read a GitHub issue the item names only with `python3 <PLUGIN_ROOT>/scripts/trust.py issue <FACTORY_DIR> <n>`. When it exits 3, the author has no write access or the issue is not open: leave that issue out." This is `trust.main` exit 3 for `not open:` and `untrusted:`.
- `agents/discovery.md`: "open issues above the watermark, opened by authors with write access, that no BACKLOG.md line, ticket, or board item names as `#<n>`. When its stderr holds `<k> issues by authors without write access left out`, report `untrusted issues: <k>`. Read each listed issue only with `trust.py issue` ..., which prints it as one JSON line; skip one it exits 3 on (its author has no write access, or it is no longer open), and read no issue text any other way." This is `discovery.uncovered` and `trust.main`.
- `commands/plan.md` step 1: "read it only with these two calls, each its own, `$FACTORY_DIR` being the path the first prints" (`locate.py` prints the state dir). "Exit 0 prints the issue as one JSON line ... Exit 3 means its author has no write access or it is not open: tell the user the line it printed and stop; they can describe the work in their own words instead ... Any other exit: tell the user its stderr and stop." This is `trust.main` exits 0, 3, 1, 2.
- `pipelines/discovery.md`: "open GitHub issues by authors with write access"; "`standalone` is also due as soon as an open GitHub issue by an author with write access is numbered above its `issue` watermark (an issue by anyone else never makes it due)"; the `uncovered` comment "open issues above <above> by authors with write access that no backlog line, ticket, or board item names; stderr counts the others". See `discovery.new_issue` and `uncovered`.
- `tests/acceptance/ghstub.py` docstrings for `author`, `rest_issue`, `rest_comment`, `stub_trust`, `stub_issues`: match their bodies.

## Pinned outputs

None. The ticket asks to pin no engine output.

## Choices made where the ticket was open

- The `uncovered` stderr `<k>` is `open_trusted_issues`'s second value: every open issue by an author without write access, including ones below `<above>` or already named. That matches design C1's "the count left out". `test_uncovered_lists_only_trusted_issues_and_counts_the_others_on_stderr` pins this total (3, of which one is below `<above>` and one is named).
- `discovery.py`'s local `open_issues` returns `(numbers, left_out)` rather than numbers alone, so `uncovered` gets the count with no second listing call. `new_issue` takes `[0]`.
- `trust.py issue` checks "not open" before trust, so a closed issue or a PR makes no permission call.
- `Trust(repo, deadline=None)` takes an optional deadline (design C1 `Trust(repo)`; the fail-closed rule names a passed deadline). `open_trusted_issues` passes its deadline through.

## Mutation checks

Table built from this run, at the final tip:

`at d66c60ecd57ab20dc42676e54c80f0e02228160f 63e37da7a921d6ad`

Each break was applied in the `mutate-ENG-330` scratch by a driver script. The script made one exact-text replacement, ran the single test (`python3 -m unittest <module.Class.test>` in `tests/acceptance`, `PYTHONDONTWRITEBYTECODE=1`, `__pycache__` cleared first so a same-size edit never reuses a stale .pyc), parsed the failing test-file line per subtest, then ran `git checkout -- <file>` and `git diff --exit-code`. Paths: T = `scripts/trust.py`, t = `tests/acceptance/test_trust.py`.

| item | break | failed at |
|---|---|---|
| tests/acceptance/test_brief.py:104 | scripts/brief.py issues_part: tag filter `author_association in (OWNER, MEMBER, COLLABORATOR)` over `ghapi.open_issues` (the base behavior) | tests/acceptance/test_brief.py:111 |
| claim tests/acceptance/test_brief.py:104 issues by authors without write access are not listed | same tag-filter break: #6 by a COLLABORATOR with read is listed | tests/acceptance/test_brief.py:111 |
| claim tests/acceptance/test_brief.py:104 issues by authors with write access are listed | T WRITE = ("admin",): #5 by a MEMBER with write is dropped | tests/acceptance/test_brief.py:113 |
| tests/acceptance/test_brief.py:111 | brief.py tag-filter break | tests/acceptance/test_brief.py:111 |
| tests/acceptance/test_brief.py:113 | brief.py `(others, "opened by people` -> `(others - 1, ...`; also T OWNER rule disabled (#8 missing) | tests/acceptance/test_brief.py:113 |
| tests/acceptance/test_discovery.py:166 | discovery.py open_issues: `ghapi.open_issues(...), 0` in place of `trust.open_trusted_issues` (base behavior) | tests/acceptance/test_discovery.py:175 |
| claim tests/acceptance/test_discovery.py:166 due early for a trusted newer issue | T WRITE = ("admin",) (row "a member who can write"); T OWNER disabled (row "the owner") | tests/acceptance/test_discovery.py:175 |
| claim tests/acceptance/test_discovery.py:166 only a trusted one (untrusted never makes it due) | base-behavior break above: rows "no write access" and "a member who can read" fail | tests/acceptance/test_discovery.py:175 |
| tests/acceptance/test_discovery.py:168 | discovery.py record: scanner list without `standalone` | tests/acceptance/test_discovery.py:168 |
| tests/acceptance/test_discovery.py:173 | rows: no write access and member-read by the base-behavior break; member-write by T WRITE=("admin",); owner by T OWNER disabled; each failed on its own subtest | tests/acceptance/test_discovery.py:175 |
| tests/acceptance/test_discovery.py:175 | base-behavior break | tests/acceptance/test_discovery.py:175 |
| tests/acceptance/test_discovery.py:177 | discovery.py base-behavior break (untrusted 14 printed) | tests/acceptance/test_discovery.py:182 |
| claim tests/acceptance/test_discovery.py:177 uncovered lists only trusted issues | base-behavior break | tests/acceptance/test_discovery.py:182 |
| claim tests/acceptance/test_discovery.py:177 counts the others on stderr | discovery.py `if left_out:` -> `if left_out and False:` | tests/acceptance/test_discovery.py:183 |
| tests/acceptance/test_discovery.py:182 | base-behavior break | tests/acceptance/test_discovery.py:182 |
| tests/acceptance/test_discovery.py:183 | `if left_out:` -> `if left_out and False:` | tests/acceptance/test_discovery.py:183 |
| tests/acceptance/test_discovery.py:186 | `if left_out:` -> `if True:` (a `0 issues` line when none were left out) | tests/acceptance/test_discovery.py:186 |
| tests/acceptance/test_ghapi.py:153 | scripts/ghapi.py pages: `[:100]` on the result | tests/acceptance/test_ghapi.py:158 |
| claim tests/acceptance/test_ghapi.py:153 every object | pages `[:100]` | tests/acceptance/test_ghapi.py:158 |
| claim tests/acceptance/test_ghapi.py:153 on every page is read | ghapi.py _pages `if len(items) < PAGE:` -> `if True:` (first page only) | tests/acceptance/test_ghapi.py:158 |
| tests/acceptance/test_ghapi.py:158 | pages `[:100]` | tests/acceptance/test_ghapi.py:158 |
| tests/acceptance/test_ghapi.py:159 | _pages `if len(items) < PAGE:` -> `... and page > 2` (reads an extra empty page; same result) | tests/acceptance/test_ghapi.py:159 |
| tests/acceptance/test_ghapi.py:162 | _pages `if not isinstance(items, list) or ...` -> `if isinstance(items, list) and not all(...)` | tests/acceptance/test_ghapi.py:165 |
| claim tests/acceptance/test_ghapi.py:162 an answer that is not a list of objects is an error | rows: `{'comments': []}` and `"x"` by the isinstance break; `[{'id': 1}, 'two']` by `all` -> `any` | tests/acceptance/test_ghapi.py:165 |
| tests/acceptance/test_ghapi.py:164 | rows as above, each failing on its own subtest | tests/acceptance/test_ghapi.py:165 |
| tests/acceptance/test_ghapi.py:165 | isinstance break | tests/acceptance/test_ghapi.py:165 |
| tests/acceptance/test_run_pass.py:581 | scripts/run-pass.py: restore the base `gh api repos/.../issues/<n>` line | tests/acceptance/test_run_pass.py:588 |
| claim tests/acceptance/test_run_pass.py:581 reads an issue through the trust gate | base line restored | tests/acceptance/test_run_pass.py:588 |
| claim tests/acceptance/test_run_pass.py:581 only (no other way) | add "When it fails, use gh api." to the prompt | tests/acceptance/test_run_pass.py:590 |
| tests/acceptance/test_run_pass.py:588 | base line restored | tests/acceptance/test_run_pass.py:588 |
| tests/acceptance/test_run_pass.py:589 | drop the "When it exits 3 ... leave that issue out" sentence | tests/acceptance/test_run_pass.py:589 |
| tests/acceptance/test_run_pass.py:590 | "When it fails, use gh api." added | tests/acceptance/test_run_pass.py:590 |
| tests/acceptance/test_start_pass.py:159 | scripts/start-pass.py: `if issue.get("author_association") != "OWNER":` in place of the trust call | tests/acceptance/test_start_pass.py:33 (the `start` helper's exit-code assertion the test calls) |
| claim tests/acceptance/test_start_pass.py:159 a member who can write | T WRITE = ("admin",) | tests/acceptance/test_start_pass.py:33 |
| claim tests/acceptance/test_start_pass.py:159 is not stopped | owner-only break above | tests/acceptance/test_start_pass.py:33 |
| tests/acceptance/test_trust.py:39 | T `if association not in LOOKED_UP: return False` removed (everyone looked up) | t:62 |
| claim tests/acceptance/test_trust.py:39 each rule decides | one break per row, each failing its own subtest: no user (`user` defaults to `{"login": "ghost"}`), empty login (`or not login` dropped), Bot rule off, OWNER rule off, WRITE=("admin",) (member write), WRITE=("write",) (collaborator admin), tag alone (MEMBER/COLLABORATOR trusted with no lookup; alternative to the lookup) fails "a member who can read", WRITE+("none",) (collaborator none), everyone looked up (contributor, first-time, NONE, missing, unknown) | t:62 |
| claim tests/acceptance/test_trust.py:39 only members and collaborators are looked up | T OWNER rule -> `return self._can_write(login) or True`; Bot rule likewise | t:63 |
| tests/acceptance/test_trust.py:59 | rows as in the claim above | t:62 |
| tests/acceptance/test_trust.py:62 | T OWNER rule off | t:62 |
| tests/acceptance/test_trust.py:63 | T OWNER rule makes the call | t:63 |
| tests/acceptance/test_trust.py:65 | T `except GhError: answer = {"permission": "write"}` | t:72 |
| claim tests/acceptance/test_trust.py:65 a failed lookup is untrusted | GhError -> write break | t:72 |
| claim tests/acceptance/test_trust.py:65 a formless lookup is untrusted | T formless branch `return True` | t:72 |
| claim tests/acceptance/test_trust.py:65 counted | T `self.failed += 1` removed | t:73 |
| claim tests/acceptance/test_trust.py:65 never retried | T cache write removed (`return self._can_write(login)`) | t:75 |
| tests/acceptance/test_trust.py:68 | rows: gh fails (GhError -> write), no permission (`answer.get("permission", answer.get("role_name"))`), not a string (`if permission is None:`, fails its count), not an object (`answer[0]` for a list), each on its own subtest | t:72 (not a string: t:73) |
| tests/acceptance/test_trust.py:71 | T `failed` starts at 1 | t:71 |
| tests/acceptance/test_trust.py:72 | GhError -> write | t:72 |
| tests/acceptance/test_trust.py:73 | `self.failed += 1` removed | t:73 |
| tests/acceptance/test_trust.py:75 | cache write removed | t:75 |
| tests/acceptance/test_trust.py:77 | T `ghapi.get(self.repo, path)` (deadline ignored) | t:81 |
| claim tests/acceptance/test_trust.py:77 a passed deadline is untrusted | deadline ignored | t:81 |
| claim tests/acceptance/test_trust.py:77 not an exception | T `except ghapi.GhError:` -> `except ValueError:` (GhError escapes; the test errors at the call) | t:81 |
| tests/acceptance/test_trust.py:79 | T deadline passed as `self.deadline - 120` | t:79 |
| tests/acceptance/test_trust.py:81 | deadline ignored | t:81 |
| tests/acceptance/test_trust.py:82 | T `except GhError: return False` (uncounted) | t:82 |
| tests/acceptance/test_trust.py:84 | T `if login not in self._known:` -> `if True:` | t:89 |
| claim tests/acceptance/test_trust.py:84 one lookup per login | no cache | t:89 |
| claim tests/acceptance/test_trust.py:84 per object | T cache shared across objects (class attribute) | t:91 |
| tests/acceptance/test_trust.py:88 | WRITE = ("admin",) | t:88 |
| tests/acceptance/test_trust.py:89 | no cache | t:89 |
| tests/acceptance/test_trust.py:91 | shared cache | t:91 |
| tests/acceptance/test_trust.py:93 | T accepts 2 parts | t:95 |
| claim tests/acceptance/test_trust.py:93 a malformed repo is refused | rows: owner/name (2 parts accepted), github.com/owner/ (`not all(parts)` dropped), a/b/c/d (`len(parts) < 3`), each on its own subtest | t:95 |
| tests/acceptance/test_trust.py:95 | rows as above | t:95 |
| tests/acceptance/test_trust.py:100 | T kept sorted by number | t:106 |
| claim tests/acceptance/test_trust.py:100 keep the listing order | sorted | t:106 |
| claim tests/acceptance/test_trust.py:100 the rest are counted | T count = non-bot `NONE` tags only (alternative: count by tag) | t:106 |
| tests/acceptance/test_trust.py:106 | sorted | t:106 |
| tests/acceptance/test_trust.py:107 | T returns `{"number": n}` copies | t:107 |
| tests/acceptance/test_trust.py:109 | T listing GhError swallowed (`found = []`) | t:111 |
| tests/acceptance/test_trust.py:111 | swallowed | t:111 |
| tests/acceptance/test_trust.py:120 | T `return 4, json.dumps(` | t:125 |
| claim tests/acceptance/test_trust.py:120 prints an open issue | labels raw objects; body None kept | t:126 |
| claim tests/acceptance/test_trust.py:120 by a trusted author | WRITE = ("admin",) (member write refused) | t:125 |
| tests/acceptance/test_trust.py:125 | `return 4` | t:125 |
| tests/acceptance/test_trust.py:126 | `"labels": labels` | t:126 |
| tests/acceptance/test_trust.py:129 | T trust check in `issue` -> `if False:` | t:137 |
| claim tests/acceptance/test_trust.py:129 refuses an untrusted author | no trust check (rows no write access, member read); tag alone (member read) | t:137 |
| claim tests/acceptance/test_trust.py:129 and what is not open | `pull_request` test dropped (PR row); state test dropped (closed row) | t:137 |
| tests/acceptance/test_trust.py:135 | rows as in the two claims, each on its own subtest | t:137 |
| tests/acceptance/test_trust.py:137 | no trust check | t:137 |
| tests/acceptance/test_trust.py:139 | T `issue` except branch `return 3` | t:142 |
| claim tests/acceptance/test_trust.py:139 exits 1 when gh fails | `return 3` | t:142 |
| claim tests/acceptance/test_trust.py:139 or REPO.md fails | T link.Exit from repo_identity -> `return 3, ""` | t:151 |
| tests/acceptance/test_trust.py:142 | `return 3` | t:142 |
| tests/acceptance/test_trust.py:143 | stderr `trust.py issue: failed` | t:143 |
| tests/acceptance/test_trust.py:151 | link.Exit -> `return 3, ""` | t:151 |
| tests/acceptance/test_trust.py:152 | link.Exit re-raised as GhError("cannot read the config") | t:152 |
| tests/acceptance/test_trust.py:154 | T OWNER rule off | t:161 |
| claim tests/acceptance/test_trust.py:154 check applies the rules | one break per row, each on its own subtest: OWNER off; others trusted (`return True`) for x NONE; WRITE=("admin",) for m MEMBER; tag alone for r COLLABORATOR; GhError -> write for f MEMBER; type ignored for app Bot; 5-arg form refused for m MEMBER User | t:161 |
| tests/acceptance/test_trust.py:160 | rows as above | t:161 |
| tests/acceptance/test_trust.py:161 | OWNER off | t:161 |
| tests/acceptance/test_trust.py:163 | T final usage `return 1` | t:170 |
| claim tests/acceptance/test_trust.py:163 usage | `return 1` | t:170 |
| tests/acceptance/test_trust.py:167 | rows, each on its own subtest: () (`if not argv: return 0`), issue without n (`len(argv) in (2, 3)`), n 0 (`>= 0`), n x (`\w+`), bogus (`in ("issue", "bogus")`), check short (`in (3, 4, 5)`), two-part repo (2 parts accepted), six args (`len(argv) >= 4`) | t:170 |
| tests/acceptance/test_trust.py:170 | `return 1` | t:170 |
| tests/acceptance/test_trust.py:171 | stderr `bad arguments` in place of USAGE | t:171 |

- The breaks ran in the `mutate-ENG-330` scratch (`checkout.py scratch ... mutate-ENG-330 eng-330-trust-rule-issue-readers eng-330-trust-rule-issue-readers`), made at the tip d66c60ec. The task checkout had no uncommitted or untracked files, so nothing was copied in. It needed no provisioning: stdlib only, no `## Tooling gaps` item, no codegen.
- `tree-record.py` on the task checkout before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After `checkout.py remove ... mutate-ENG-330`: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.
- Earlier passes at tips 12bda8a9 and af50c631 found dead assertions. I deleted them (`test_trust` retry-case second `assertFalse`, `test_start_pass` item-line regex), reordered `test_brief`'s loops, split `test_ghapi`'s `with` so the assertion has its own line, and renamed the start-pass test to `..._is_not_stopped`. Then I rebuilt the table at the final tip and re-ran every break.

## Codegen, build, lint

- codegen: not set. build: not set.
- lint (`commands.lint`): clean at the tip.
- unit (`commands.unit`): 162 pass.
- No stage was skipped. I ran no whole-suite `commands.acceptance`; that run belongs to acceptance-test.

## Invariant check

- Rules agree across agents: `agents/discovery.md`, `commands/plan.md`, and the `run-pass.py` prompt all read an issue only through `trust.py issue`. Discovery and run-pass leave out an issue on exit 3; plan stops. `pipelines/discovery.md` says write-access issues only. Upheld.
- Merging stays gated: no PR create, ready, or merge call added. Upheld.
- Plugin paths stay portable: prompts use `${CLAUDE_PLUGIN_ROOT}/scripts/trust.py` and `locate.py`. The run-pass prompt line uses the runtime `PLUGIN_ROOT`, as run-pass does for `--plugin-dir`. Upheld.
- Shell commands (common.md): early on I applied one `ghapi.py` edit through a Python heredoc in Bash, and ran `sed -i` on the scratch-only `breaks.py` and in the mutate scratch. No stray file was left in either checkout.

## Unverified assumptions added

None. What the fakes stand in for (the permission answer shape, 404/403 as a gh non-zero exit, `user.type == "Bot"`, `user` and `author_association` on listed and read issues) is already in the ticket's field.

## Defects fixed in code this ticket adds or changes

None beyond the ticket scope.

## Out-of-scope findings

- `tests/acceptance/test_drive_loop.py:PluginUpdateTest.test_an_end_without_lock_or_plugin_py_writes_its_request_once_the_lease_lapsed` (`[lock]` subtest) failed in two of three local runs, with differing failure counts: `['flock=free manager=held'] != ['flock=free manager=free']`. This diff touches no lock or drive-loop code, so it looks like a timing flake. I did not reproduce it at base.
- `scripts/brief.py` and `scripts/start-pass.py` build the repo as `"%s/%s" % (repo.get("host"), repo.get("repo"))`. A REPO.md with no `host` gives `None/owner/name`, which ghapi accepts as a host. This predates the diff.
- `ghapi.list_open_issues` has no callers left after this change, but its tests still use it.

## Verdict
verdict: needs_review
tip: d66c60ecd57ab20dc42676e54c80f0e02228160f
