# ENG-132 review 6

- Branch `eng-132-tech-lead-sonnet-simplify-high-only`, tip `debb34920a13eb70378717622b0c05fcba098d61`, base `origin/main` (b393358). Full review (first review), risk high.
- Scratch: `worktrees/review-eng-132-tech-lead-sonnet-simplify-high-only` (removed after this report).

## Verdict: APPROVE

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Decision table (all low; low/standard mix; all standard; high bottom/middle/top), asserting risk, tech-lead model, simplify, and each member's trim/skip in input order: **pass**. `tests/acceptance/test_batch_risk.py:20-40`, one table, full stdout list equality plus empty stderr. Each listed wrong outcome changes the compared list. Implementer mutation record (standard -> opus, high -> sonnet/none, base "trim every non-low", reversed order, high -> skip) shows each caught.
2. Max over every member, not first or last: **pass**. Row "high in the middle" (`a:low b:high c:standard`) fails under bottom-only (low) and top-only (standard); both rejected alternatives are in the mutation record as caught.
3. Unknown risk word fails closed: **pass**. Rows: typo among non-high members, other case beside a high member, empty word as the only member (`test_batch_risk.py:42-59`). Each asserts exit 0, high/opus/run, that member `trim`, the others' own lines, and exactly one stderr warning naming branch and word. Script `scripts/batch-risk.sh:33-36`. I also ran `batch-risk.sh a "high "` (trailing space): warning, `risk: high`, `trim`, exit 0.
4. No args and odd count exit 2, usage on stderr, empty stdout: **pass**. `test_batch_risk.py:61-71`. Script `:18-21` checks before any output.
5. Plain `allow.sh` prints the rule, and `test_allow_coverage.py` covers the new call: **pass** by reading. Rule at `scripts/allow.sh:59` in the unconditional `rules=(...)` group. The implementer's record shows test_allow_coverage passing and failing with the rule removed. I did not run it (acceptance-test runs acceptance tests).
6. manage.md Batch gate prose: **pass** by reading. Step 1 **Risk** (`commands/manage.md:1187-1198`) calls the script once after members settle, passes lines through, logs a warning as `issue:`, and limits the all-high fallback to a non-zero exit or a denied call. Step 2 (`:1199`) skips the agent and the proof check on `none`. `:1229-1231`, `:1245`, and `:1263` key on `skip`, not `low`. Step 4 (`:1290-1292`) launches on the `tech-lead:` model after the `models` override. The Risk table row is at `:797`, the batch-risk definition at `:800-801`.
7. No stale statement that simplify skips only `low`, or that tech-lead runs on `opus` without a `high` member: **pass**. I grepped `agents/ commands/ pipelines/ references/ docs/ README.md` for simplify+low/risk/skip and tech-lead+opus/sonnet/reduced. The only hits are the updated lines. `pipelines/docs.md:56` is the Docs-ticket skip, which is unrelated. `agents/tech-lead.md:67` keys the reduced check on every member `low` and is consistent.
8. init.md and upgrade.md list `batch-risk.sh` wherever they list `simplify-proof.sh`: **pass**. `commands/init.md:169-170`, plus `commands/upgrade.md:31`, `:39`, and `:51-52` (cost text). A grep for every `simplify-proof` mention in .md/.sh/.py found no other list.
9. Pre-existing tests keep their assertions, and lint and acceptance pass: **pass** for lint and for the test diff. The diff edits no pre-existing test. I ran `commands.lint` in the scratch: exit 0, with shellcheck present at `/usr/bin/shellcheck`. **unverified** for the full `commands.acceptance`: acceptance-test runs it.
10. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: **holds**. The tech-lead model, the simplify high-only rule, and the base allow group read the same in manage.md (table, Lean, Batch gate), init.md, upgrade.md, guide.md, README.md, and the simplify-proof.sh header. The Lean clause "tech-lead runs on `sonnet`, since a lean batch holds only `low` rows" still holds, because the script prints `sonnet` for an all-low batch.
- Merging stays gated: **holds**. `batch-risk.sh` only runs `echo`/`case`/arithmetic, and the diff adds no gh or push call.
- Plugin paths stay portable: **holds**. The call is `${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh` (`manage.md:1188`). The other mentions are bare script names.
- State upgrades are never skipped: not touched (no REPO.md field, template, or state format change).

## spec-checklist

- Key surfaces: the new script output is a new surface. CONTEXT.md gains it under the ticket's On merge.
- Scope: nothing out of scope is changed. `agents/tech-lead.md`, `simplify-proof.sh` logic, acceptance-test's skip, and the simplify model are untouched.
- No invented constants. Names state intent.
- Engine invariants: covered above.

## Linter

`commands.lint`: exit 0, no issues.

## Review bot

There is no `reviewBot` block in REPO.md, so this section was skipped.

## Conventions

- The script header follows `scripts/simplify-proof.sh:1-20` (Usage, output lines, `Exits:`). Plain bash instead of a python heredoc is allowed by the ticket.
- The test follows `tests/acceptance/test_lock.py:213-245`: a `cases = [...]` list with `subTest(name)`. `with_state = False` matches siblings such as `test_stale_body.py` and `test_merge_message.py`. It uses the shared `fixture.Scratch.run` and repeats no setup.
- The `allow.sh` rule sits beside `simplify-proof.sh` in the base group. Shipped artifacts and the commit message contain no ticket ids or factory pointers.

## Correctness

`scripts/batch-risk.sh`: `(( $# == 0 || $# % 2 != 0 ))` exits before any stdout. `members` is never empty past that guard, so `set -u` with `"${members[@]}"` is safe. `case $word` matches exactly, so `High`, `''`, and `'high '` fall to `*`. The max uses a strict `>` from a `low` start, so the outcome is the same as with `>=`. Each rank maps to the three output lines as the header states. There is no file I/O and no external call. Spot runs gave the expected output: standard mix, trailing-space word, no args.

## Bot reconciliation

There is no bot.

## Non-blocking notes

- In a `lean` pass, the denied-call fallback puts tech-lead on `opus`, which Lean defers. That is fail-closed and consistent ("never lowers a model"), and with the base rule installed it cannot happen. No change needed.

## Coverage

- Reviewed every changed file in full diff context: `scripts/batch-risk.sh`, `tests/acceptance/test_batch_risk.py`, `scripts/allow.sh`, `scripts/simplify-proof.sh` (header), `commands/manage.md` (Risk and model choice, Lean, Batch gate steps 1-4), `commands/init.md`, `commands/upgrade.md`, `docs/guide.md`, `README.md`, and `CHANGELOG.md`.
- Doc claims: each claim in the implementer's list is true at the tip. The CHANGELOG entry matches the whole diff.
- REPO.md Review checklist: Every diff, Engine prompts, and Scripts sections applied. Scripts has no git commands and no destructive steps.
- I did not run acceptance tests (role rule). Acceptance coverage was judged by reading the tests and the implementer's mutation record.
- No UI is involved, so there was no UI inspection.
