# ENG-142 review 8

- Branch eng-142-allow-coverage-every-call-on-a-line, tip 6f104fdc443d63ab1e3f0b487da6006f7410e9ac, base origin/main
- Mode: full review (rework 1 after Re-spec 1; review-4 returned NEEDS_SPEC, so there is no approved tip)
- Type: Bug, Risk: standard
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None. Re-spec 1 resolved both review-4 gaps. The ticket is now typed Bug, a no-flag `allow.sh` criterion
was added, and the upgrade.md/init.md readers are now in scope.

## Acceptance criteria

1. Two mentions on one line give two calls, each with its own interpreter, subcommand, and bare-form flag;
   a test fails if the second mention is dropped, and one fails if the first call reads the second
   call's text: **pass**.
   - test_allow_coverage.py:109-115 pins both calls' fields.
   - Dropping the second mention fails test_allow_coverage.py:170 `assertEqual(len(lint), 2)`. It also
     breaks the unpacking in :110 and :118.
   - Under the whole-remainder alternative (every mention collected, `rest` running to end of line),
     :120 fails because `first.sub` becomes `"bash"`, and :123 fails because `bare.noargs` becomes False.
     I traced both against the regex.
2. The nested `ticket-lint.py ... "$(bash .../code-repo.sh ...)"` shape is reported when no rule covers
   it and not reported against the printed rules: **pass** (test_allow_coverage.py:167-174).
3. (respec 1) `allow.sh` with no flags prints a `code-repo.sh` rule and writes it to
   `settings.local.json`; the test fails at the base and fails if the rule moves to `--with-prs`:
   **pass**.
   - The test is test_allow_coverage.py:176-182.
   - The implementer's mutation record covers three cases:
     - Rule line deleted, which equals base `allow.sh` apart from the header comment: fails at the
       printed assertion.
     - Rule moved into the `--with-prs` group: fails at the printed assertion.
     - Writer disabled: fails at the settings assertion.
   - The rule sits in the unconditional `rules=(` array (scripts/allow.sh:63).
4. `test_every_prompt_call_is_allowed_or_exempt` passes with the stricter collector: **pass**, on the
   implementer's run plus my own check.
   - I ran `prompt_calls()` under the old and new `CALL`; this runs no test.
   - The new collector finds 114 calls and the old one 111. The only additions are the three
     `bash code-repo.sh` calls (`sub=None`, `noargs=False`, not prefixed), which the wildcard rule
     `Bash(bash $scripts/code-repo.sh *)` covers.
   - No call the old collector found changes any field.
   - No other uncovered script surfaced, so there are no new `EXEMPT` entries.
5. (respec 1) Every statement of the base rule set names `code-repo.sh`: **pass**.
   - commands/upgrade.md:31 is the "Always look up" list.
   - commands/upgrade.md:40 is the no-flag list.
   - commands/upgrade.md:56-58 is the cost sentence.
   - commands/init.md:170 is the base group list.
   - The allow.sh header (line 9) also names it.
   - I grepped agents/, commands/, pipelines/, references/, and docs/ for siblings (`pass-context.sh`,
     `drive-cost.py`, `batch-risk.sh`). There is no other base-rule list. The docs/guide.md hits are the
     per-component script column, which the ticket excludes.
6. Pre-existing tests keep their assertions: **pass**. The diff edits no pre-existing test, and no
   existing test pins the full printed set; the implementer ran test_checkout at 201 OK.
7. No INVARIANTS.md regressions: **pass** (see below).
8. `commands.lint` passes: **pass**. I ran it with shellcheck present; exit 0.
   `commands.acceptance` passes: **unverified by me**, since review runs no acceptance tests. The
   implementer ran test_allow_coverage, test_pass_context, and test_checkout (201 OK).

### Bug regression record

- **Collector bug:** under the base `CALL`, the second mention is dropped. That fails the length
  assertion at :170, which names the bug.
- **Missing-rule bug:** the implementer did not run the test in a separate base checkout. Mutation 1
  deletes the rule line, and the only behavioral difference between base and branch `allow.sh` is that
  one line. So mutation 1 reproduces the base, and it fails on the assertion that names the bug
  (`assertIn("  " + rule + "\n", out)`). I accept this as the base record.
- **Cause:** the fix lands at the cause the Context names: `CALL`'s `rest` and the missing base rule.

## Invariants touched

- **Rules agree across agents: holds.** `allow.sh`, its header, upgrade.md (lookup, no-flag list, cost),
  and init.md all name `code-repo.sh`. The new cost sentence is true. The three prompt lines
  (agents/spec-gate.md:38, agents/ticket.md:238, commands/manage.md:645) run `code-repo.sh` nested inside
  `ticket-lint.py --spec "$(...)"`, and the denial claim rests on the ticket's stated Unverified
  assumption.
- **Merging stays gated: holds.** scripts/code-repo.sh only runs `git config --get` and `git rev-parse`,
  then prints a path.
- **Plugin paths stay portable: holds.** The prompt edits add no paths.
- **State upgrades are never skipped: not touched.** No REPO.md field or state format changed.

## Checklist

- spec-checklist:
  - Rules agree: holds.
  - No new gh pr calls.
  - No path changes.
  - No Key-surface names changed.
  - Nothing out of scope (no prompt `ticket-lint` lines, `PREFIX_BREAKER`, flags, or other rules
    touched).
  - No invented constants.
- REPO.md Every diff:
  - CHANGELOG `## Unreleased` entry is present. Reread against the whole branch diff, every clause is
    true, including "`/code-factory:upgrade` reports the missing rule" (upgrade.md:31).
  - No REPO.md field changed, so no migration is needed.
  - No plugin path references changed.
  - Rule consistency holds.
- REPO.md Engine prompts:
  - The upgrade.md lookup is run by the upgrade command and reads settings files that exist.
  - The init.md list is prose for the owner.
  - No new steps.
- REPO.md Scripts:
  - The allow.sh header matches the rules array.
  - No new git commands or destructive steps.
- LESSONS.md:
  - The permission-rule lesson (scripts/commands) is met: the ticket names the base group.
  - The tests/acceptance git-version lesson does not apply, since the new test reads no git refs.
  - The CHANGELOG lesson: the entry was reread against the whole branch diff (see above).

## Bot reconciliation

REPO.md has no `reviewBot` block, so there is nothing to reconcile.

## UI inspection

Not run. The diff changes no UI, and `commands.preview` is empty.

## Doc claims checked

- upgrade.md:56-58, the cost sentence: true against the three prompt lines and the ticket's assumption.
- upgrade.md:31/40 and init.md:170: true against scripts/allow.sh:63, which grants the rule without a
  flag.
- The allow.sh header line 9: true.
- The CHANGELOG entry: true.
- The test_allow_coverage.py:13 comment: true. The negative lookahead stops `rest` at the next mention,
  interpreter included.

## Non-blocking notes

- test_allow_coverage.py:176-182 repeats the setup of test_pass_context.py:225-235 `AllowRuleTest`, which
  is already a table over base rules. Adding a `code-repo.sh` row there would keep one no-flag
  base-group test. The ticket explicitly let the implementer choose, and this is only two blocks, so it
  is not blocking.
- Carried from review-4, still present:
  - test_allow_coverage.py:12 `MENTION` repeats the head of `CALL` (:15) without its named groups. If
    the two drift apart, `rest` stops in the wrong place.
  - :172-173 compute `problems(lint, covering, {})` twice.
- `MENTION` also matches `${CLAUDE_PLUGIN_ROOT}/scripts/` followed by a non-name character (for example
  `scripts/*.sh`). That truncates `rest` before text that is not a call. No prompt line triggers it today.

## Coverage

- **Read in full:**
  - tests/acceptance/test_allow_coverage.py
  - the scripts/allow.sh diff and rules array
  - scripts/code-repo.sh
  - the commands/upgrade.md Permissions check (:28-59)
  - the commands/init.md diff
  - the CHANGELOG entry
- **Compared against:** test_pass_context.py:225-235 and commit 949ca8d (precedent).
- **Ran:**
  - `commands.lint` (exit 0).
  - A scratch-only script comparing the old and new collector over the prompt dirs; it ran no tests and
    was deleted.
- **Grepped:** agents/, commands/, pipelines/, references/, and docs/ for base-rule lists.
- **Not run:** acceptance tests (the gate does not run them).
- **Not applicable:** no design doc (Milestone none), no REVIEW.md, no LSP.
