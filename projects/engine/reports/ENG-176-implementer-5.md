# ENG-176 implementer report 5

Branch eng-176-discovery-record-scanned-sha, tip 93649db59c3aa1b36c79df48eea848290e655d42 (3 commits on origin/main 7992c24).
Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-176-discovery-record-scanned-sha

## Files touched
- scripts/discovery.sh: `base <state dir>` subcommand; `record <scanner> [--sha <rev>] [key=value ...]`; usage header and usage errors updated.
- pipelines/discovery.md: call block lists `base` and `--sha`; step 1 captures the SHA and says why reading past it is safe; step 3 passes `--sha`.
- docs/guide.md: `DISC` row lists `base`.
- tests/acceptance/test_discovery.py: 5 new tests.

## Behavior
- `base`: prints the local `origin/<baseBranch>` (else local base branch), no fetch, exit 1 with nothing printed when none resolves.
- `record --sha <rev>`: `<rev>` is resolved with `git rev-parse -q --verify <rev>^{commit}` and the full SHA is stored. Exit non-zero with no write when it is not a commit or the value is missing. Validation runs before any write. Marks are validated before writing too.
- `record` without `--sha`: unchanged.

## Tests
- `cd tests/acceptance && python3 -m unittest test_discovery`: 22 pass (single file, no acceptanceSetup configured). `python3 -m unittest discover -s bot/tests`: 113 ok, 36 skipped (discord.py absent).
- Invariants encoded: stamp is the scanned SHA, not the record-time ref; full SHA stored; invalid rev leaves state untouched; marks and `--sha` coexist; `base` does not fetch and equals the no-`--sha` stamp.
- Pinned outputs: none.
- Pre-existing tests edited: none.

## Bug regression
Test `test_docs_recorded_at_a_scanned_sha_is_due_once_the_base_moved_past_it` (plus the other new tests), run in scratch regress-eng-176 at base 7992c24 with `python3 -m unittest test_discovery` from tests/acceptance. It fails at `self.assertEqual(self.record("docs", "--sha", scanned).returncode, 0)`: the base does not accept `--sha` (exit 1 "not key=value"). 5 new tests fail. The base-behaviour mutation (`--sha` accepted but ignored) fails the `read_state()["docs"]["sha"]` assertion (line 219).

## Mutation checks
Run in scratch mutate-eng-176 (branch tip 93649db, recreated after the last edit; provisioning: none needed, stdlib only). tree-record.sh on the task checkout before and after: empty status listing, hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f both times. Line numbers are test_discovery.py.

| item | break (scripts/discovery.sh unless noted) | failing assertion |
|---|---|---|
| 217 (precondition: base moved) | test `fetch_origin` made a no-op | 217 |
| 218 record --sha rc | `--sha` branch disabled (parsed as a mark) | 218 |
| 219 sha stored (the base behaviour) | `--sha` accepted but sha stays the current ref | 219 |
| 221 due prints docs | `due` skips docs whenever a sha is recorded | 221 |
| 227 abbreviation/ref rc | `--sha` branch disabled | 227 |
| 228 full SHA stored (rows abbreviation and ref name) | stores `rest[1]` verbatim (rejected alternative) | 228 |
| 234 sha + marks rc | `--sha` disabled | 234 |
| 236 sha stored with marks | `--sha` ignored | 236 |
| 237 marks stored | mark write replaced by `pass` | 237 |
| 240 setup record rc | every key=value rejected | 240 |
| 246 rejected rc (rows unknown name, a tree) | `^{commit}` peel removed (tree row); validation exit removed (both rows) | 246 |
| 247 state unchanged | state written before the reject exit | 247 |
| 253 base rc and stdout | `print(sha)` replaced by `pass` | 253 |
| 254 base did not fetch | base fetches after reading sha | 254 |
| 255 record rc without --sha | record exits 3 when no marks | 255 |
| 256 stamps current ref | no-`--sha` stamp set to "" | 256 |

## Clean
- Codegen and build: not set. Lint: `bash -n scripts/*.sh`, `py_compile tests/acceptance/*.py`, `shellcheck -S warning scripts/*.sh`: all clean.
- The first run of the `commands.lint` string through run.sh printed nothing, so I ran its three parts by hand as above.
- Diff has only the four files above.

## Doc claims
- pipelines/discovery.md step 1: "A scanner that reads past the captured SHA is safe: the stamp is then only an earlier bound, so the next `docs` run rescans the overlap and never skips a commit." True because `due` skips docs only on exact sha equality with the current ref (discovery.sh `due`), and the scanner window starts at the stamped sha.
- pipelines/discovery.md call block and discovery.sh header: `base` "prints the local origin/<baseBranch> SHA, no fetch; exit 1 when none resolves": `base` branch of discovery.sh and test 253/254.
- No remaining statement in pipelines/ or docs/ says `record` stamps the record-time base (grep "base SHA" shows only the scanner-input mention in step 1 and the corrected call block).

## Invariant check
Rules agree across agents: agents/discovery.md unchanged and has no statement of the stamp being the record-time base. Merging stays gated: no gh pr calls. Plugin paths: only `${CLAUDE_PLUGIN_ROOT}` form used. No state format change, so no migration.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 93649db59c3aa1b36c79df48eea848290e655d42
