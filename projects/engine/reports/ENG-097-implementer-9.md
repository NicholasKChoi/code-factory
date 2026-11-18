# ENG-097 implementer 9 (Rework 1)

Branch eng-097-merge-message-pr-json-over-stdin, tip 7d0bf3a0fabada3b44c45af5f19f6a6c2880e34f (was 5b9d8f3). Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-097-merge-message-pr-json-over-stdin. checkout.sh left the tip unchanged, so no own-commit check was needed.

Files touched
- tests/acceptance/test_merge_message.py: oversize test pads inside Summary via `pr_body([*SUMMARY, padding.rstrip("\n")])`, with the precondition `assertGreater(body.index("## Merge risk"), 128 * 1024)`. The `prepare_utf8` docstring is replaced with the exact text from the ticket.
- Ticket Required-fixes boxes ticked.

Tests: `python3 -m unittest discover -s tests/acceptance -p test_merge_message.py` ran 27 tests, all OK. I ran only this file.

Doc claims: docstring `"""Runs prepare and returns its stdout and stderr as bytes, so no locale decodes them."""`. It is true: `prepare_utf8` calls `subprocess.run` without `text=`, so it returns bytes.

Mutation check: in scripts/merge-message.sh:138 I changed `data.get("body") or ""` to `(data.get("body") or "")[:100000]`. The oversize test failed with `1 != 0 : #12: merge risk read failed: the PR body's Merge risk section has no low, medium, or high tier`. I reverted the break with `git checkout`, and the commit contains only the test file.

Codegen, build, lint: none apply to this test-only change. I did not rerun bash -n or shellcheck, and the script is unchanged.

Invariants: upheld. The change is test-only.

Out-of-scope findings: none.

Status: needs_review
