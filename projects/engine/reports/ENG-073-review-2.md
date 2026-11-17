# ENG-073 review 2

Verdict: APPROVE
Branch: eng-073-allow-rules-prompt-called-scripts, tip 1655bfd7b7f6790c40b3b51f3ab4c96b9f0dcc14, base origin/main (two commits; merge-base predates ENG-068 at 7172417, which touches CHANGELOG.md, agents/spec-gate.md, agents/ticket.md; `git merge-tree` against origin/main is clean).
Mode: full review, as asked, with the rework delta (b12e80b..1655bfd) checked against review 1's findings.

## Blocking findings

None.

## Review 1 findings

1. `tests/acceptance/test_allow_coverage.py:141` test: **fixed**. The test now computes `rules = self.rules()` (all three flags) once, asserts `problems(question-bot.sh start x, rules, {}) == []`, then loops `stop`, `status`, `forget`, `install-service`, `uninstall-service`, `run` against the same `rules`, each needing 1 problem. Mutations I ran in my scratch (run the single test, then reverted with `git checkout -- scripts/allow.sh`, working tree clean after):
   - `Bash(bash $scripts/question-bot.sh *)` added to the `--with-run` group (allow.sh:61): FAILED, 6 subtests, `0 != 1`.
   - the same rule added to the `--with-merge` group (allow.sh:64): FAILED, 6 subtests.
   - Unmutated: `test_allow_coverage` 15 tests OK.
   The deletion mutation (removing allow.sh:54) is recorded by the implementer as failing on the new `start` assertion; by reading, `covers` returns False with no `question-bot.sh` rule, so the list goes from `[]` to one item.
2. `commands/manage.md:1261` contract (text): **fixed verbatim**. The sentence is exactly the dictated text. Every fact survived: the four pushing roles (now `debugger`, matching `agents/debugger.md:2`), `gh pr create` or `push.sh` denied, the debug pipeline's own call (`pipelines/debug.md:30`), "do the same", `--with-prs`, "which allows both". The rework touched nothing else in manage.md.
3. CHANGELOG: "stays opt-in" is now "is opt-in", and "`push.sh` is picked up only with `--with-prs`" was added.

## CHANGELOG entry reread against the whole diff

Every clause is true at the tip: base rules for `next.sh`, `fold-knowledge.sh`, `discovery.sh`, `question-bot.sh start` (allow.sh:51-54); `push.sh` under `--with-prs` (allow.sh:63); "passes any argument to `git push`" (push.sh); rerun to pick up, `push.sh` only with `--with-prs`; the test file drops the five exemptions. It does not mention the doc updates in init.md and manage.md, which is acceptable for a one-entry summary.

## Spec gaps

None.

## Acceptance criteria

- Pre-existing tests keep their assertions: **pass**. The only edit to existing structure is removing the five `EXEMPT` entries, which Scope calls for. test_checkout.py and test_task_clones_migration.py are untouched.
- No-flag output covers `next.sh` (bare and with an argument), `fold-knowledge.sh`, `discovery.sh due|record`, and `question-bot.sh start`, with a test that fails if any is missing: **pass** (`test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs`).
- `question-bot.sh` allowed for `start` only, with a test: **pass**. The test now asserts `start` is allowed and the others are not, across all flag groups. The mutations above confirm it.
- `push.sh` covered only with `--with-prs`, with a test that fails either way: **pass**.
- `EXEMPT` holds only `init-state.sh` and `allow.sh` with accurate reasons; the stale-entry and coverage tests pass: **pass** (my run: test_allow_coverage 15 OK).
- Rerunning adds no rules: **pass**. The `added 0 rule(s)` assertions in test_checkout.py now cover the new rules (no flags, and `--with-prs --with-merge`).
- init.md and manage.md say `--with-prs` also allows `push.sh`, and no doc says it allows only `gh pr create`: **pass** (init.md:171-172, manage.md:1261, allow.sh header). A grep of agents/, commands/, pipelines/, references/, docs/, and README.md for `--with-prs` finds no other permission list (upgrade.md:33 and init.md:180 are command lines only).
- CHANGELOG entry: **pass**.
- No INVARIANTS.md regressions: **pass**.

Chore check: the owner sees no behavior change beyond the newly allowed calls, and no pre-existing assertion changed.

## Invariants touched

- Rules agree across agents: holds. manage.md now names the correct agent (`debugger`) and the pipeline-side call, and agrees with init.md and the allow.sh header.
- Merging stays gated: holds. No new `gh pr create`, `ready`, or `merge` call.
- Plugin paths stay portable: holds.
- State upgrades are never skipped: not touched.

## Lint

`commands.lint` exit 0, no findings (shellcheck ran). Unit tests not rerun (no code change since review 1; review 1 recorded 74 OK).

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes (carried from review 1, not addressed, still optional)

- `commands/init.md:172` "force-push included" could add "and branch deletion", as the allow.sh header does.
- `test_allow_coverage.py:119-124` `rules()` could be `return self.printed(*ALL_FLAGS)`.
- `fold-knowledge.sh *` accepts any directory; this is the ticket's choice.

## Coverage

Reviewed the whole branch diff (allow.sh, test_allow_coverage.py, init.md, manage.md, CHANGELOG.md) and the rework delta, plus debugger.md and debug.md:30 for the manage.md text. I ran only the single test file and the requested mutations, which the manager asked for. The full acceptance suite was not run (the implementer records 326 OK). The LSP tool was not available. Applied the REPO.md Review checklist sections Every diff, Engine prompts, and Scripts. No REPO.md field changed.
