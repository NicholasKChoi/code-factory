# ENG-080 ticket (report 5, re-spec 2)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-080-backlog-intake-dedupe.md

## Summary

"Match new backlog findings to existing items by file and symbol". This is a standalone Chore in the commands component. It changes prose only: commands/manage.md Backlog intake, pipelines/discovery.md step 2, and in agents/discovery.md the opening paragraph and the standalone Issues bullet. LOC estimate went from 30 to 40. Risk is low, Depends on is none, On merge is none. Re-spec 2 folds in both gaps from spec-gate report 4:

1. **The second cover test.** agents/discovery.md's standalone "Issues" bullet ("no BACKLOG.md bullet, ticket, or open board item covers") is now in Scope. It points at the Backlog intake match rule. Its "never 'already filed'" clause and the `issue` watermark sentence stay, with "covered" meaning covered under that rule.
2. **The search for other restatements.** It now looks for the bare word "cover" and its forms (`git grep -n -i -w -E 'cover|covers|covered|covering'`). At the base, Scope names the four hits that are cover tests and lists the other hits as examples to leave alone.
3. **The identifier match.** A new case in the match rule: a finding that names a GitHub issue number, CI run URL, or dependency alert id matches an item that names the same identifier, whatever files either names. For a bullet or ticket the identifier can sit in its text or its Source; for a board item, in its title or body. A finding with no file and no such identifier is always filed. Context explains why: without this case, issues, CI failures, and alerts would be filed again.
4. **Board items.** They are candidates only when `PROJECT.md` `questionBoard` is true. With it false there are no board items to compare.

Criteria 1 to 4 are restated and tagged (respec 2). A `## Re-spec 2 - 2026-11-17` section is appended. ticket-lint.py reports no errors.

## Checks run

- I ran the widened search at origin/main. Its cover-test hits are commands/manage.md Backlog intake, pipelines/discovery.md step 2, and agents/discovery.md (lines 15 and 63, plus the watermark "covered" on line 67). Every other hit is the unrelated usage Scope lists, so the search criterion holds before and after the change.
- `questionBoard` lives in PROJECT.md, as commands/manage.md Mode section says, which matches the new clause.

## Diagrams

None: "no diagram required" is unchanged.

## Open questions

none

## Overlap

None found. As spec-gate report 4 noted, no other open ticket touches Backlog intake.
