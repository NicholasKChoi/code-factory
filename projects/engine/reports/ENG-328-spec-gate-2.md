# ENG-328 spec gate

READY. Read at `origin/main` 0199545. ENG-327 is not integrated and has no branch, so its end state was taken from its ticket.

`ticket-lint.py --graph --spec` exits 0 with four `review-only` warnings. All four criteria are on guide prose that no test can run, so the review-checked form stands.

Checked by reading:

- Claim 1 matches `scripts/ticket-deps.py` `main`. Neither `ticket-lint.py` `sibling-overlap` nor any agent prompt reads `hubFiles`.
- Claim 2 matches the `templates/REPO.md` comment, `commands/manage.md` "Risk and model choice", `agents/tech-lead.md` "Merge risk and review focus", and `spec_checks`.
- Claim 3 matches ENG-327's Scope.
- Claim 4 matches `spec_checks`, `scope_paths`, and `ticket-deps.py` `main`, which compare exact strings.
- `docs/guide.md` and `README.md` have no statement about ticket dependencies from shared files, so nothing there becomes untrue.

## Notes

- Claim 3 says other list forms are rejected but does not mention that an entry's other keys, such as `why:`, are still ignored (ENG-327 Scope, Block form). The guide should not suggest that `why:` is rejected. `templates/REPO.md` and this repo's REPO.md both use it.
- The `templates/REPO.md` comment on `criticalPaths` mentions "a bare glob string", but neither script expands a glob. This is outside the ticket's scope. The guide can say that the scripts need exact paths.
- ENG-327's graph row is still `needs_spec`. If its accepted forms change before it integrates, claim 3 should follow the code, as criterion 3 already requires.

## Verdict
verdict: READY
