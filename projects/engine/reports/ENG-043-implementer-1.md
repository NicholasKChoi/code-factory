# ENG-043 implementer report

- Branch eng-043-stackmarker-source, tip 375ad21120c1734c136f87b979d9bdb2eebbbb7d, checkout /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-043-stackmarker-source (base main 4e8a59d).

## Files
- agents/tech-lead.md: step 6 states the marker text is PROJECT.md `stackMarker` (REPO.md has none).
- agents/rebase.md: Bookkeeping step 2 states the same and has rebase read that one field from `$PROJECT_DIR/PROJECT.md`.
- CHANGELOG.md: Unreleased entry.

## Doc claims
- tech-lead.md step 6: "The marker text in `<!-- <stackMarker> -->` is `stackMarker` from `$PROJECT_DIR/PROJECT.md` (REPO.md has no such field)." True: templates/PROJECT.md:11 has the field; REPO.md template has none (grep).
- rebase.md step 2: "read that one field for this step (common.md skips the rest of PROJECT.md for rebase...)". Matches common.md profile table (PROJECT.md: everyone except suite, babysitter, rebase).

## Checks
- common.md left unchanged: it says rebase skips the PROJECT.md profile load; rebase's text reads only one field, so no contradiction. commands/manage.md rebase launch text does not mention stackMarker or REPO.md for it (grep stackMarker: only the two agents and the template).
- No tests, mutation checks, codegen, build or lint applicable (docs only; no scripts touched). No migration needed (no field/format change).
- Invariant "Rules agree across agents": tech-lead and rebase now agree.

Status: needs_review. Out-of-scope findings: none.
