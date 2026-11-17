# ENG-065 review 1

Verdict: APPROVE. Tip 05a389b, base origin/main. Scratch checkout review-eng-065-allow-coverage-acceptance-test.

## Blocking findings
None.

## Acceptance criteria
- Unlisted script fails: pass. test_unlisted_script_is_a_problem on synthetic text.
- Prefix in front fails, one case each for timeout and env assignment: pass. test_prefix_in_front_of_an_allowed_script_is_a_problem (timeout, VAR=) and test_flags_a_prefix_in_front_of_the_interpreter (also env, python3).
- Exempt reasons non-empty and stale entries fail: pass. test_exempt_entries_have_a_reason, test_exempt_entries_are_not_stale, and test_allowed_or_uncalled_exempt_entry_is_stale (it checks both stale causes).
- Collector finds quoted, unquoted, shell-variable forms: pass. test_finds_each_call_form asserts name, interpreter, and prefixed flag per form, plus the wrapped-line and python3 forms.
- Passes on base prompts, exempt table with reasons, gaps reported: pass. I read it; I did not run it. Gaps (next, fold-knowledge, question-bot, discovery, push) are listed in the implementer report. I grepped the prompts and each exempt script is called by the files expected (manage.md, pipelines/discovery.md, the agents, init.md).
- Pre-existing tests unchanged, lint and acceptance pass: pass. The diff adds a new file and a CHANGELOG line only. commands.lint ran clean (bash -n, py_compile, shellcheck). Per the harness rule, I relied on the implementer's recorded acceptance run (324 OK) and its mutation checks.
- No INVARIANTS regressions: none touched (Invariants: none).

## Contract, scope, conventions
- Scope held: allow.sh and the prompts are unchanged, no new allowances. CHANGELOG has one Unreleased line, which CLAUDE.md requires.
- The bare-mention decision (a mention without bash/python3 is not a call, and fails only when the script has no rule and no exemption) is sound. Only upgrade-plan.sh is mentioned that way.
- The layout follows ScratchCase and the table-driven siblings. No ticket ids or factory pointers appear in the test or comments. Every doc claim in the CHANGELOG bullet is true of the test.
- Review bot: REPO.md has no reviewBot block, so section 3 was skipped. UI inspection: not applicable.

## Non-blocking notes
- PREFIX_BREAKER (test_allow_coverage.py:14) matches only `timeout <one token> bash`. `timeout -k 5 60 bash` and `FOO="a b" bash` would slip through. No such call exists in the prompts today.
- The EXEMPT reason for fold-knowledge.sh ("manage runs it on a state dir it already holds Write access to") is a rationale the test cannot verify. It is harmless but speculative.
- Out-of-scope follow-up: allow.sh has no rule for next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, or push.sh, though prompts call them. The owner decides which to allow; push.sh and question-bot.sh may be deliberate.

## Coverage
Reviewed tests/acceptance/test_allow_coverage.py and the CHANGELOG diff in full. I read the call sites for the exempt scripts. I ran the lint command, not the acceptance suite.
