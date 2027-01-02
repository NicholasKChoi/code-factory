# ENG-330 spec-gate report 4

I read the code at origin/main. ticket-lint gave no error and one warning: criterion 12 is review-only. That criterion checks prompt and doc text that no test can run, so review may confirm it.

Re-spec 1 closed the one gap from report 2. Scope now lists the three stale `pipelines/discovery.md` statements: the `standalone` row source, the due sentence, and the `uncovered` usage comment. I grepped `agents/`, `commands/`, `pipelines/`, `scripts/` and `docs/` for other issue readers. The only readers are the ones Scope lists: `agents/discovery.md:77`, `commands/plan.md:15`, `run-pass.py:2089`, `discovery.py:71`, and the `WRITERS` uses in `brief.py:188` and `start-pass.py:119`. `pr-comments.py` and `retro.md` are explicitly out of scope. `test_ghapi.py` pins `list_open_issues`, which the ticket leaves in place.

## Notes

- The `discovery.py` header has two more issue lines besides "Issues are read over REST": the `uncovered` usage ("prints each open GitHub issue number") and "`standalone` is also due ... when an open issue is numbered above". Scope says the header must say trusted, so fix all three while editing it.
- The spec-gate 2 notes still apply. Failing the permission lookup closed in `start-pass.py` gives the existing "without write access" message.

## Verdict
verdict: READY
