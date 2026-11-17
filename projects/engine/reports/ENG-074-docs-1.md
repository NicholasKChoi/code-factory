# ENG-074 docs report 1

- Branch: eng-074-coverage-test-prefix-limit-note
- Tip: b77069160d30fd0d5347e70532291bd48963b1b9 (one commit on origin/main f5133df)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-074-coverage-test-prefix-limit-note

## Docs touched

- tests/acceptance/test_allow_coverage.py: 4-line comment above `PREFIX_BREAKER`. Diff is 4 added lines, 0 removed.

## Doc claims

- "Recognizes only `timeout <one token>`, `env`, and a plain `VAR=token` assignment before the interpreter." True per the regex `\btimeout[ \t]+\S+|\benv|\b[A-Za-z_]\w*=\S*` at `PREFIX_BREAKER`.
- "It misses `timeout` with options or anything other than a single duration token (`timeout -k 5 60 bash`) and an assignment whose value contains whitespace (`FOO="a b" bash`)." The regex ends in `[ \t]+\Z` directly after one `\S+` token. `timeout -k 5 60 ` leaves `5 60 ` after `-k`, so it is not matched. `\S*` cannot span the space in `"a b"`.
- "A prompt must not use those forms: the allow rule `Bash(bash <path> ...)` would not match them." This matches the ticket Context and `RULE` in the same file.

## Removed claims

None.

## CONTEXT.md Design docs rows

None.

## Checks

- Acceptance suite, full (`python3 -m unittest discover -s tests/acceptance`): 326 tests, OK. Run before I fixed a stray space; test_allow_coverage.py was re-run afterwards (15 tests, OK).
- `py_compile` on the file: ok.
- Self-correction: my first edit dropped the space in `PREFIX_BREAKER = re.compile`. I fixed it and amended the commit. The final diff has no removed lines.
- Lint, codegen and link check: the full `commands.lint` was not run (py_compile only). No codegen (`commands.codegen` is empty). No links added.

## Out-of-scope findings

None.

## Status

needs_review
