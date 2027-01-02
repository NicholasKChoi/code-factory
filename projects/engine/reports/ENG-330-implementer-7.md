# ENG-330 implementer report 7 (Rework 1)

- Ticket: ENG-330 (Add the write-access trust rule and route every issue reader through it)
- Branch: eng-330-trust-rule-issue-readers
- Tip: d66c60ecd57ab20dc42676e54c80f0e02228160f (unchanged; this rework needed no code change, so I made no commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-330-trust-rule-issue-readers
- `checkout.py task ... eng-330-trust-rule-issue-readers origin/main` reused the checkout at d66c60ec. The checkout has no `origin/eng-330-trust-rule-issue-readers` ref, so the own-commit check was skipped (common.md Checkouts, Skips). The tip did not move.

## Required fixes (Rework 1)

- [x] tests/acceptance/test_trust.py:109: I added the claim row `claim tests/acceptance/test_trust.py:109 a failing listing raises` to the Mutation checks below. I ran its break again at d66c60ec: wrapping the `ghapi.open_issues` call in `open_trusted_issues` with `try: ... except ghapi.GhError: found = []`. The test then failed at `tests/acceptance/test_trust.py:111` with `AssertionError: GhError not raised`. Without the break, the same test passes. The box is ticked in the ticket.

## Files touched

- None in the code repo. In the state dir, the ticket's Rework 1 box is ticked.

## Tests run

- `test_trust.OpenTrustedIssuesTest.test_a_failing_listing_raises`, alone in the `mutate-ENG-330` scratch: 1/1 pass unbroken, and 1 failure at :111 under the break. The invariant it encodes is that a listing failure propagates as `GhError` and is not read as "no issues".
- Nothing else ran again, because no code or test changed since implementer-5. Its results stand at this same tip: test_trust 12/12, test_ghapi 21/21, test_discovery plus test_discovery_model 309, test_brief 12, test_start_pass 17, test_allow 33, the test_run_pass module, lint clean, unit 162.

## Pre-existing tests edited

None in this pass. The edits in implementer-5 stand.

## Doc claims

None added or changed in this pass.

## Pinned outputs

None.

## Mutation checks

Table built from this run, at the final tip:

`at d66c60ecd57ab20dc42676e54c80f0e02228160f 63e37da7a921d6ad`

The row added in this pass is the `claim tests/acceptance/test_trust.py:109` row. The other rows come from implementer-5 at this same tip and hash. No test file changed since then, so their breaks stand. Paths: T = `scripts/trust.py`, t = `tests/acceptance/test_trust.py`.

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
| claim tests/acceptance/test_trust.py:109 a failing listing raises | T listing GhError swallowed (found = []) | tests/acceptance/test_trust.py:111 |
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

- This pass's break ran in the `mutate-ENG-330` scratch, created with `checkout.py scratch ... mutate-ENG-330 eng-330-trust-rule-issue-readers eng-330-trust-rule-issue-readers` at d66c60ec. The task checkout had no uncommitted or untracked files, so nothing was copied in. No provisioning was needed: the code is stdlib only, there is no `## Tooling gaps` item, and there is no codegen. The break was an Edit to `scripts/trust.py` `open_trusted_issues`. I ran `PYTHONDONTWRITEBYTECODE=1 timeout 120 python3 -m unittest test_trust.OpenTrustedIssuesTest.test_a_failing_listing_raises` in `tests/acceptance`. It failed at line 111 with `GhError not raised`. I then ran `git checkout -- scripts/trust.py` and `git diff --exit-code`, which was clean. The scratch was removed with `checkout.py remove`.
- `tree-record.py` on the task checkout before the scratch: empty status listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After the remove: empty listing, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. The two match.

## Codegen, build, lint

- codegen and build are not set. Lint and unit were not rerun, because nothing changed since implementer-5 ran them clean at this tip.

## Invariant check

- Rules agree across agents, Merging stays gated, and Plugin paths stay portable all hold. This pass made no change, so implementer-5's check stands.

## Unverified assumptions added

None.

## Defects fixed in code this ticket adds or changes

None.

## Out-of-scope findings

None new. The findings from implementer-5 stand: the `test_drive_loop` lease-timing flake, the `None/owner/name` repo build in brief.py and start-pass.py, and `ghapi.list_open_issues` having no callers left.

## Verdict
verdict: needs_review
tip: d66c60ecd57ab20dc42676e54c80f0e02228160f
