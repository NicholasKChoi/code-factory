# Tech-lead report: batch ENG-249-ENG-249

Decision: no blockers, no untested hotspots. Opened draft PR.

- https://github.com/NicholasKChoi/code-factory/pull/340 (base `main`), new, head 05c702bec38085f6f34de55ceee0e3d67cc615ad

## Merge risk
**low** - prompt-only edit of one file, no public surface or `criticalPaths` symbol, a revert fully undoes it. The branch was cut at 2489f11; origin/main has since moved to 87bebda, which also edited `commands/manage.md` (a hub file). `git merge-tree` of origin/main and the branch reports a conflict in `commands/manage.md`, so the PR needs a rebase (rebase agent resolves hub-file conflicts) before merge.

## Review focus
No hotspots: prose-only change that removes statements the script headers already hold; no runtime logic is altered.

## Reviewed
Range 2489f11..05c702b, `commands/manage.md` only, +51/-139. Checked INVARIANTS.md: "Rules agree across agents" is the only relevant one; spot-checked that dropped rules (re-specced `needs_spec` rule, merge-candidate firing, drive-loop caps and `ERR_PROXY_TUNNEL`, checkout refusal exit 2) are stated in `scripts/next.py`, `scripts/drive-loop.sh`, and `scripts/checkout.sh` headers. No open questions answered; no secrets, schema, or concurrency change.

## Notes
- Expect a conflict on rebase onto 87bebda (see merge risk). The PR body notes it.
- Body was set with `pr.sh body`; the scratch was removed after reporting.

## Verdict
verdict: OPENED
pr: ENG-249 340 05c702bec38085f6f34de55ceee0e3d67cc615ad new
