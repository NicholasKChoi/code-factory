# ENG-142 implementer report 3

- Ticket ENG-142, branch eng-142-allow-coverage-every-call-on-a-line, tip b6b790ffba2e6924be7c06d04d323d1e4bc58987
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-142-allow-coverage-every-call-on-a-line

## Files
- tests/acceptance/test_allow_coverage.py: `CALL`'s `rest` now stops at the next mention (shared `MENTION` pattern, negative lookahead), so each mention yields its own `Call`; 3 new tests.
- scripts/allow.sh: base rule `Bash(bash $scripts/code-repo.sh *)`; header usage lists `code-repo`.
- CHANGELOG.md: one Unreleased entry.
- docs/guide.md: not edited (lists scripts per box, not allow.sh base rules; already names code-repo.sh).

## Tests
- Acceptance dir: 619 pass. bot unit: 114 OK (37 skipped, discord.py absent). test_allow_coverage: 18 pass.
- New: `test_collects_every_mention_on_a_line_with_its_own_fields` (both calls with own interp/sub/noargs/prefixed), `test_each_call_reads_only_its_own_text` (first's sub and bare-form not read from second), `test_a_nested_script_is_checked_against_the_rules` (problem for code-repo.sh when uncovered; none against allow.sh printed rules).
- No pre-existing test edited. No acceptance spec file added (these are unit tests in the existing acceptance file).

## Doc claims
- allow.sh header "pass-context, code-repo, drive-cost, and ..." true via the rules array entry.
- CHANGELOG entry: true per the collector change and the rule.

## Mutation checks (scratch mutate-eng-142, provisioned with no commands: no deps; task checkout was committed and clean, status empty and diff hash e69de29 before and after, matching)
- test_allow_coverage.py `rest` back to `[^\n]*` (old behavior): both new collector tests ERROR (second mention dropped), nested-script test FAILS.
- sub read from whole remainder of line: own_text test fails on `('bash','stop') != (None,'stop')`.
- bare-form read from whole remainder: own_text test fails on `(False, False) != (True, False)`.
- allow.sh code-repo rule deleted: nested test and `test_every_prompt_call_is_allowed_or_exempt` fail.
- Each reset with `git checkout -- .` and `git diff --exit-code`; scratch removed. The stated choice (each call reads only its own text) is mutated as the whole-line-remainder alternative.

## Lint/build
- lint command: pass (bash -n, py_compile, shellcheck). Build, codegen: not set.
- Other uncovered scripts surfaced: none (prompt test passes).

## Invariants
Rules agree across agents, Merging stays gated (read-only rule), Plugin paths stay portable: upheld; no prompt edited.

## Unverified assumptions added
None beyond the ticket's listed one.

## Out-of-scope findings
None.

Status: needs_review
