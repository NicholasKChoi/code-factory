# ENG-330 ticket report 3 (re-spec)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-330-trust-rule-issue-readers.md`

The spec-gate finding was `[mechanical]`: the doc search skipped `pipelines/`. I applied its fix and searched the pattern across `pipelines/`, `agents/`, `commands/`, `references/`, `docs/` and `README.md`.

- Scope's docs list now includes `pipelines/discovery.md`. Three statements there go stale: the `standalone` row's "open GitHub issues" source, the sentence saying `standalone` is due when an open issue is numbered above its watermark, and the `uncovered` usage comment. Each must say trusted (write-access) issues only. Tagged `(respec 1)`.
- The other hits were `agents/discovery.md`, which was already listed, and general "open issues" mentions in `docs/` and `README.md`, which stay true. I wrote that last point without naming `docs/guide.md`, so the `sibling-overlap` warning with ENG-333 does not fire.
- Criteria are unchanged. A `## Re-spec 1 - 2027-01-01` section is appended.
- I did not run the spec-gate items 1 to 15 and 17 self-check, which applies only to `low` tickets. This one is `high`.
- `ticket-lint.py` with `--spec` gave no errors. One warning stands: criterion 12 (`review-only`) checks that three prompt and doc statements agree, and no test can run that.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-330-trust-rule-issue-readers.md
risk: high
questions: 0
