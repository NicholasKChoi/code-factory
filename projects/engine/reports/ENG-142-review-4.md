# ENG-142 review 4

- Branch eng-142-allow-coverage-every-call-on-a-line, tip b6b790ffba2e6924be7c06d04d323d1e4bc58987, base origin/main
- Mode: full review (no prior approved tip)
- Verdict: **NEEDS_SPEC**

## Spec gaps (NEEDS_SPEC)

1. **The ticket is typed Chore, but its own scope changes behavior the owner sees.** The new base rule
   `Bash(bash $scripts/code-repo.sh *)` (scripts/allow.sh:63) changes what `allow.sh` prints and writes
   into the owner's settings. It also stops the nested `code-repo.sh` call in the three
   `ticket-lint.py --spec "$(...)"` lines (agents/spec-gate.md:38, agents/ticket.md:238,
   commands/manage.md:645) from prompting, or from being denied in a drive pass. The Chore rule says the
   change must leave owner-visible behavior alone, and the ticket cannot be done that way. Because the
   ticket is a Chore, acceptance-test will not run, and no test pins the no-flag output that criterion 3
   names. Both rule tests use `ALL_FLAGS` (test_allow_coverage.py:142, :173, :226). If the rule moved
   into the `--with-prs` group, every test would still pass. The precedent is test_pass_context.py:225-235
   `AllowRuleTest.test_base_group_allows_pass_context_and_drive_cost`, which runs `allow.sh` with no
   flags.
   **Decide:** retype the ticket (Bug or Feature: without the rule, the nested call stops a headless
   pass) and add a criterion with a test that `allow.sh` with no flags prints and writes the
   `code-repo.sh` rule. **Who:** the ticket agent (re-spec). No owner input is needed.

2. **The scope leaves out the other readers of the base rule set.** The ticket's reader list is the
   allow.sh header and docs/guide.md. The base allow rules are also listed in:
   - commands/upgrade.md:31, the Permissions check "Always look up" list;
   - commands/upgrade.md:40, the "none for ..." list of scripts that need no flag;
   - commands/upgrade.md:47-57, the "What each missing rule costs" sentences;
   - commands/init.md:168-170, the base group list.

   Commit 949ca8d added the `pass-context.sh` and `drive-cost.py` base rules and updated all of these in
   the same change. Without the `code-repo.sh` lookup in upgrade.md, an owner whose rules were installed
   before this change is never told the rule is missing, so the lint call this ticket sets out to allow
   is still denied in their drive passes. This breaks the invariant "Rules agree across agents" (see
   Invariants below) and the REPO.md Every diff checklist item "Rules stay consistent across every agent".
   **Decide:** add those upgrade.md and init.md edits to the Scope, including the cost sentence (what is
   denied without the rule: the `ticket-lint.py --spec` call in spec-gate, ticket, and manage.md's
   low-risk spec check). **Who:** the ticket agent (re-spec).

## Blocking findings

None in the code as written. The two items above are spec gaps. Gap 2 also fails the REPO.md
checklist, and the re-spec should fold it into the scope.

## Acceptance criteria

1. Two mentions on one line give two calls, each with its own fields; one test fails if the second
   mention is dropped, and one fails if the first call reads the second call's text: **pass**.
   - `test_each_call_reads_only_its_own_text` (test_allow_coverage.py:116-122) fails under the
     whole-remainder alternative. The first `sub` becomes `"bash"` and the bare call's `noargs` becomes
     False. I checked both by tracing the regex.
   - If the second mention is dropped, the unpacking in both collector tests and `len(lint) == 2` fail.
   - The implementer's mutation record agrees.
2. The nested `ticket-lint`/`code-repo` shape gives a problem when no rule covers it and none against
   the printed rules: **pass** (test_allow_coverage.py:166-173).
3. `allow.sh` with no flags prints a rule allowing `bash <scripts>/code-repo.sh` with arguments: **pass,
   by reading the code**. The rule is in the unconditional `rules=(` array (scripts/allow.sh:63). No
   test runs `allow.sh` without flags (spec gap 1). `test_every_prompt_call_is_allowed_or_exempt` passes
   per the implementer's run. I ran no acceptance tests.
4. Pre-existing tests keep their assertions: **pass**. The diff edits no pre-existing test. Only new
   tests were added.
5. No INVARIANTS.md regressions: **fail**. "Rules agree across agents" does not hold (gap 2).
6. `commands.lint` passes: **pass** (I ran it; exit 0, shellcheck present). `commands.acceptance`
   passes: **unverified by me**. Review runs no acceptance tests. The implementer reports 619 passing.

## Invariants touched

- **Rules agree across agents: does not hold.** commands/upgrade.md:31/40/47-57 and
  commands/init.md:170 list the base allow rules without `code-repo.sh`.
- **Merging stays gated: holds.** `code-repo.sh` only runs `git config --get` and `git rev-parse`, then
  prints a path.
- **Plugin paths stay portable: holds.** No prompt file was changed.
- **State upgrades are never skipped: not touched.** No REPO.md field or state format changed.

## Checklist

- spec-checklist "Engine invariants" (rules agree): fails, see gap 2.
- REPO.md Every diff:
  - CHANGELOG entry: present, and true against the code.
  - No REPO.md field changed.
  - No `${CLAUDE_PLUGIN_ROOT}` path changes.
  - Rules consistency: fails (gap 2).
- REPO.md Scripts:
  - The allow.sh usage header (line 9) names `code-repo` among the scripts that are always allowed.
  - There are no destructive steps.

## Bot reconciliation

REPO.md has no `reviewBot` block, so there is nothing to reconcile.

## UI inspection

Not run. The diff changes no UI, and `commands.preview` is empty.

## Non-blocking notes

- test_allow_coverage.py:11 `MENTION` repeats the head of `CALL` (line 14) without its named groups. If
  one is later changed and the other is not, `rest` will stop in the wrong place. One option is a comment
  tying them together. Another is to build `CALL` from a shared piece written once with an optional named
  group.
- test_allow_coverage.py:111-112: the `lint` tuple's `sub=None, noargs=False` holds whether or not the
  fix is in place, because `--spec` never matches the subcommand regex. The fields that catch the
  regression are in the `repo` tuple and in the other test. The assertion still fails if the name or
  interpreter regresses, so it is not dead.
- test_allow_coverage.py:171-172 computes `problems(lint, covering, {})` twice.
- Doc claims: the allow.sh header line and the CHANGELOG entry are true against the code. The new comment
  at test_allow_coverage.py:12 is true: the negative lookahead stops `rest` at the next mention,
  interpreter included.

## Coverage

- Read in full: tests/acceptance/test_allow_coverage.py, scripts/allow.sh (header and rules),
  scripts/code-repo.sh, CHANGELOG entry.
- Compared against: test_pass_context.py:225-235 and test_checkout.py:2033-2080 (allow.sh tests), and
  commit 949ca8d (precedent for a base-rule addition).
- Grepped agents/, commands/, pipelines/, references/ for readers of the base rules.
- No design doc (Milestone none). No REVIEW.md. LESSONS.md has no entry that applies.
- Not run: acceptance tests (the gate does not run them).
