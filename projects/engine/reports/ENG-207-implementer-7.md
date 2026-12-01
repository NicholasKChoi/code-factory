# ENG-207 implementer report 7 (Rework 1)

- Ticket: ENG-207, Rework 1 (source reports/ENG-207-review-6.md)
- Branch: eng-207-taken-leftover-pid-reuse
- Tip: 6aa682f5ddd0184faac5b50ed3688d79c61f98e3 (one commit on top of the reviewed 857827bc)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-207-taken-leftover-pid-reuse

Own-commit check: skipped. Before the call the checkout had no `origin/eng-207-taken-leftover-pid-reuse` ref. `checkout.sh task` reused the checkout and left the tip at 857827bc, the same as before the call.

## Required fixes applied

- [x] bot/tests/test_discord.py:1261: added `self.assertEqual(self.contents(path), FULL_REQUEST)` inside the subTest, right after the `assertIn` on the log. It is now line 1262. The ticket checkbox is ticked.

## Files touched

- bot/tests/test_discord.py: one assertion added to `test_a_malformed_identity_part_is_skipped_and_another_projects_leftover_is_recovered`.

## Tests

- `RequestLoopTest` (stub `discord` package on PYTHONPATH, because discord.py is not installed; this is a REPO.md tooling gap): 30 run, 30 pass. The new assertion checks that a taken file with a malformed identity part is left in place with its content, not removed.
- `commands.unit` run as REPO.md defines it: 152 run, OK, 61 skipped. The skipped tests need discord.py, which CI installs.
- No acceptance spec was edited in this pass.
- Pre-existing tests edited: none. The test I changed was added earlier on this branch.

## Doc claims

None added or changed.

## Pinned outputs

None.

## Bug regression at base

This pass did not change it. Report 5 records it at base dfb625c0. In that run, the malformed-identity test failed at its starts assertion (then line 1262, now 1263) because the well-formed name was skipped at the base.

## Mutation checks

Final `mutation-items.sh` run (the table is built from it): `at 6aa682f5ddd0184faac5b50ed3688d79c61f98e3 bd34f35e5ced01dc`

The hash differs from report 5's `0fa6c04332fe6ebb` because test_discord.py changed. Adding the line shifted every later test_discord.py item down by one line. I re-ran the breaks for the edited test and for every item whose line moved; the table below covers those items. The items above line 1251 and all test_take_request.py items have the same line and text as before, and report 5's rows for them still apply.

All breaks were in bot/run.py.

| item | break (bot/run.py) | rejected alternative | failed assertion |
|---|---|---|---|
| test_discord.py:1251 test, :1253 row "a.b", :1258 | :211 IDENTITY `[A-Za-z0-9]+` -> `[A-Za-z0-9.]+` | dot accepted | test_discord.py:1258 |
| test_discord.py:1253 row "" | :283 `dot and identity and not IDENTITY.fullmatch(identity)` | empty part accepted | test_discord.py:1258 |
| test_discord.py:1261 | :284 warning without the name | | test_discord.py:1261 |
| test_discord.py:1262 (new) | :284-285 `os.remove(os.path.join(folder, name))` inserted before `continue` in the skip branch | malformed leftover removed | test_discord.py:1262 (`None != FULL_REQUEST`, both rows) |
| test_discord.py:1263 | :283 `dot and not IDENTITY.fullmatch(identity)` -> `dot` (base) | base behavior | test_discord.py:1263 |
| test_discord.py:1266 test, :1269 row reused=True, :1289 | :264 `if identity is None:` -> `if True:` (pid-only rule for every name) | identity ignored | test_discord.py:1289 |
| test_discord.py:1269 row reused=False, :1292 | :267 `return False` | every leftover dead | test_discord.py:1292 |
| test_discord.py:1275 | :295 `os.rename` -> `os.link` | | test_discord.py:1275 |
| test_discord.py:1278 | :345 identity part dropped from the taken name | base behavior | test_discord.py:1278 |
| test_discord.py:1290 | :298 `os.remove(taken)` -> `pass` | | test_discord.py:1290 |

How the checks ran:

- They ran in the `mutate-ENG-207` scratch, created with `checkout.sh scratch "$PROJECT_DIR" mutate-ENG-207 eng-207-taken-leftover-pid-reuse eng-207-taken-leftover-pid-reuse` at 6aa682f5. The task checkout was clean, so I copied nothing in.
- Provisioning: none, since the tests use only the standard library. The stub `discord` package came from the scratchpad at /tmp/claude/implementer-ENG-207/stub, outside every checkout.
- Before any break, the unbroken `RequestLoopTest` passed in the scratch: 30 run, OK.
- After each break, the script ran `git checkout -- bot/run.py` and then `git diff --exit-code`.
- The scratch was then removed.
- `tree-record.sh` on the task checkout returned `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` with an empty status listing, both before the scratch was created and after it was removed. The two records match.

## Codegen, build, lint

- codegen and build are not set in REPO.md.
- lint (`commands.lint`, shellcheck included): passes.

## Invariant check

No production code changed. All invariants stay as report 5 recorded them. The new assertion adds a check for "No owner answer is lost": a malformed leftover is not deleted.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 6aa682f5ddd0184faac5b50ed3688d79c61f98e3
