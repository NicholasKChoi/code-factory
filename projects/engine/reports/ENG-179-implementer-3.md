# ENG-179 implementer report

- Ticket: ENG-179; branch eng-179-ticket-agent-doc-search-and-test-case; tip cca24308822e4b21af0390059358f0d695867b81
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-179-ticket-agent-doc-search-and-test-case

## Files touched
- agents/ticket.md: Lint paragraph now widens the docs-and-comments search to the code repo's source files; Write section gains a bullet requiring each test criterion to name a case the base gets wrong.

## Tests
None added: prose-only change; CLAUDE.md forbids wording tests. No pre-existing tests edited. Mutation checks: none (no test items). Codegen, build: not set. Lint and unit not run (no script or Python touched).

## Doc claims
- agents/ticket.md Lint: "The search for docs and comments the change makes untrue also covers the code repo's own source files (doc comments, docstrings, header comments at the seam, usage text) that name what the change alters." The directory list for rule exceptions is unchanged.
- agents/ticket.md Write: "Each test criterion names a case the base gets wrong ... so spec-gate item 13's 'case already holds at the base' flag cannot fire. The criterion leaves the test's setup to the implementer." Matches the existing "Do not dictate a test's setup" bullet.

## Invariant check
Plugin paths unchanged; no script/template/test changes; spec-gate wording untouched.

## Unverified assumptions
None added. Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: cca24308822e4b21af0390059358f0d695867b81
