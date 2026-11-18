# ENG-085 spec gate (report 2)

**Verdict: NEEDS_SPEC**

Read at origin/main: scripts/checkout.sh (fetch_origin at line 274), scripts/push.sh (attempt, https_form), tests/acceptance/test_push.py, test_checkout.py (fail_git, git_wrapper), test_fetch_wording.py, REPO.md criticalPaths, INVARIANTS.md.

## Gaps

1. **Scope / criterion 5 - bad `CODE_FACTORY_FETCH_TIMEOUT` exit code and reach are unspecified.** The header says "unchanged exit codes", yet the bad-value case needs a nonzero code. checkout.sh uses 1, 2 (usage), 3, 4 and 5; push.sh uses 2 for this case. The ticket also does not say whether `remove`, `clean` and `convert`, which never fetch, are refused too. The implementer would guess both. Fix: validate with `^[1-9][0-9]*$` and exit 2 via `die 2 "CODE_FACTORY_FETCH_TIMEOUT must be a whole number of seconds, got '<v>'"`, for `task`, `scratch` and `fetch` only (the commands that call fetch_origin). Say `remove`, `clean` and `convert` ignore the variable. Add exit 2 to the header's code list, and make the test assert the code and the `checkout.sh:` prefix.

2. **Scope - "GIT_TERMINAL_PROMPT=0 and an SSH BatchMode" has no mechanism and no criterion.** Tests fake ssh through `GIT_SSH_COMMAND` (test_push.py line 63), and users may have their own `GIT_SSH_COMMAND` or `core.sshCommand`. An implementer who sets `GIT_SSH_COMMAND='ssh -o BatchMode=yes'` would override both and break the fake. Nothing tests either setting. Fix: state the rule. BatchMode is added to the user's configured ssh command and does not replace it (for example `${GIT_SSH_COMMAND:-ssh} -o BatchMode=yes`). Add a criterion that the bounded fetch runs with `GIT_TERMINAL_PROMPT=0` (the git shim logs the env) and that the fake ssh receives `-o BatchMode=yes`. Alternatively drop BatchMode and keep `GIT_TERMINAL_PROMPT=0` plus `timeout`.

3. **Criterion 1 - "within the configured timeout plus the retries" is not observable.** It has no number. Fix: elapsed time is below 2*(limit+5) plus a stated slack. For the test, use a hanging ssh and a retry that also hangs, so elapsed is at least about 2*limit, as in test_push `test_hanging_transport_is_killed_and_retried`. Say that `timeout --kill-after=5` applies to each attempt.

## Notes (non-blocking)

- Criterion 6 should name the cases: exit 1 via `fail_git`, plus one more status (for example 2) that is not retried, as a table.
- Criterion 4 refers to "the existing unreachable-origin test" by description. Name it, or say "every existing test in test_checkout.py that asserts the stale-refs warning".
- If the URL helper becomes a sourced file, check the fixture and tests that copy only specific scripts into a scratch plugin root. Keeping one copy per script avoids that. Either choice is acceptable.
- Docs grep: only CHANGELOG.md line 320 mentions `CODE_FACTORY_PUSH_TIMEOUT`, so the docs scope is adequate. test_fetch_wording scans only .md files, so the new script code is unaffected.
- Risk `standard` is correct: `fetch_origin` is not among the criticalPaths symbols (read_rows, judge_checkout, clear_scratch_path).
- Invariants: "Merging stays gated" is correctly listed. "Rules agree across agents" has Paths over references/**, which Scope greps; it is adjacent, so list it if references/ changes.
- Unverified assumptions are listed adequately. No open questions, diagrams not needed, On merge `none` is correct, and there is no throwaway overlap with other graph tickets.
