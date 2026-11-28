# ENG-168 implementer report

- Branch: eng-168-respec-ticket-lint-call-shape, tip eae9103dea489198cd0d73cf090e6cca7191d492, base 35350a65ed472330de555c00bc53a8ad0950939d
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-168-respec-ticket-lint-call-shape

## Files
- commands/manage.md: two ticket-lint.py calls (Rework step 1, line 811; re-spec paragraph, line 860) quote the script path.
- CHANGELOG.md: one Unreleased entry.

## Prose-only Bug record
Base (`git show 35350a6:commands/manage.md`):
- line 811: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>` and fix what it reports.
- line 860: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py <ticket>`; on errors, send them back...
Both are unquoted, mismatching Plugin script calls "Call shape".
Changed:
- line 811: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" <ticket>` and fix what it reports.
- line 860: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" <ticket>`; on errors, send them back...
`grep -n ticket-lint.py commands/manage.md` shows every call quoted (line 697 already was); `<ticket>` stays a placeholder.

## Tests
No tests added or edited, so no mutation checks or pre-existing test edits. `python3 -m unittest discover -s tests/acceptance`: OK. `bash -n` on scripts/run.sh clean. Build, codegen, and unit are not applicable to this prose change (build and codegen are empty in REPO.md). Lint and `commands.unit` were not run, since only a markdown file and the changelog changed.

## Doc claims
CHANGELOG: "quote the script path (`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" <ticket>`), the Plugin script calls shape the spec-check call already used." True per manage.md line 697 and the two changed lines.

Invariant check: upheld. Rules agree across agents (spec-gate and ticket quote the same way), and plugin paths stay `${CLAUDE_PLUGIN_ROOT}`. No migration is needed because no REPO.md field changed.

Unverified assumptions added: none. Out-of-scope findings: none new (other unquoted calls in manage.md are named out of scope by the ticket).

Status: needs_review
