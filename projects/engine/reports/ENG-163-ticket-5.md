# ENG-163 ticket report 5 (Re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-163-ticket-lint-review-only-criteria.md`

## Summary

ENG-163, "Warn on acceptance criteria proven only by a reviewer reading". Chore, component scripts, standalone, risk `standard`, about 35 LOC, no dependencies. Review 4 found a contradiction. The ticket had the ticket agent write "never by a reviewer reading", while spec-gate item 2 allows "a test or reviewer can confirm". The prose-only Bug and Docs rules also depend on review reading. The ticket's Context also wrongly said spec-gate already rejected review-only proof.

The fix narrows the rule and carves out text no test can run:
- A criterion on runnable code is proven by a test, the build, the typecheck, or lint.
- A criterion on prompt, doc, template, or prose-only Bug text keeps its review-checked form.
- The carve-out does not cover logic that a `high` ticket moves into a script.

To keep the rules in agreement, two more statements came into scope:
- `agents/spec-gate.md` item 2.
- The `high`-risk sentence of the `agents/ticket.md` "Logic a reviewer would have to check by eye" bullet.

Spec-gate item 16, review.md, common.md, manage.md and spec-checklist were searched and agree, so they stay unchanged.

Criteria now cover:
- Each phrasing family, with line attribution, exit 0, and a table test that fails when the warning is reported on the wrong line or as an error. This answers review 4's mutation gap and its untested-line note.
- A mention of review that is not a proof claim gives no warning.
- Without `--spec`, the rule does not run.
- The warning appears once per criterion.
- The message names the carve-out. The header and CHANGELOG list exactly the phrasings the pattern matches (review 4 non-blocking note).
- The ticket.md and spec-gate.md statements and their agreement.
- The CHANGELOG entry.
- No invariant regressions.

Spec-gate 2's note about false positives ("review checks that record") is handled in Scope: the noise is accepted because the rule only warns, and the author states why a warning stands. The pattern is unchanged, so the branch work stands.

The Invariants field gained "State upgrades are never skipped" because the search line names `templates/spec-checklist.md`, which is not edited.

## Diagrams

None (single-component change, no diagram required).

## Open questions

None. The carve-out follows existing rules: CLAUDE.md bans prompt-wording tests, and the existing prose-only Bug and Docs rules set the review-checked form. No owner decision is needed.

## Overlap

- ENG-165 (needs_review) edits the `agents/ticket.md` Type bullet and spec-gate item 13.
- ENG-150 edits spec-gate Report back.

Neither touches the sections this ticket edits. Both are named in Scope, and no Depends on is set.

## Branch work that stands

- Stands: the `review-only` rule, the pattern, and the three tests. The table test needs the line and exit-code assertions plus their breaks.
- Needs rewording: the header entry, the message, the CHANGELOG entry, and the ticket.md bullet.
- New: the spec-gate item 2 sentence and the ticket.md high-risk sentence.

## Lint

- `ticket-lint.py --graph --spec /home/choin/git/code-factory origin/main`: exit 0, no warnings. The first run flagged the missing "State upgrades are never skipped" invariant, which is now fixed.
- The branch's `ticket-lint.py` (with `review-only`) on this ticket gives no warnings.
- Self-check of spec-gate items 1-15 and 17 skipped, because the risk is `standard` and spec-gate runs it.
- The item 2, 11 and 17 searches ran over agents/, commands/, pipelines/, references/, docs/, README.md, templates/ and the tests. Every site is listed in Scope.
