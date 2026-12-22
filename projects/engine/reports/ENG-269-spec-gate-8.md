# ENG-269 spec gate 8

Base origin/main. `code-repo.sh` and `ticket-lint.py` ran. Lint has no errors; every warning is `sibling-overlap`.

## Checked and fine

- Grounding: every file named in Scope exists at the base, or is marked new. I compared the `code-repo.sh` mentions (grep at origin/main, excluding frozen migrations) with Scope's lists, and they match. That covers the seven shell callers, `drive-loop.sh` line 156 `plugin_files` and its line 83 comment, the four prompt files, the script headers and docstrings, the `reconcile.py:181` message, and the tests named.
- Python and hook callers (`link.py`, `reconcile.py`, `run-pass.py`, `hooks/register.ts`) already call through `plugin.script_cmd("code-repo")`. `script_cmd` prefers a `.py` and falls back to a `.sh`, so the claim that no call code changes holds.
- The header's documented `Exit 128:` line and the model cases match the `.sh` behavior. The `.sh` prints nothing and exits 128 outside a repo, and it keeps the value unstripped except for the trailing newline.
- Dependencies ENG-264, ENG-266, and ENG-268 are integrated. The Risk of `high` is justified by the `lock.sh` criticalPaths entry. Each caller and the plugin-updated check have a test criterion that fails if the call line still names the `.sh`.
- Open questions: none. On merge: `none`. No input-validation, diagram, or throwaway-work issue. The tickets that depend on ENG-269 (ENG-283, 286, 289, 293, 294, 295, 296, 304) are sequenced right.
- Sibling-overlap warnings: the overlapping tickets either depend on ENG-269's predecessors, or edit different lines in the same prompt files. Both shapes of edit are single-line call-name changes and rebase mechanically. The one real conflict is ENG-312 (below).

## Notes

- `test_checkout.py` line 2119 and `test_code_repo.py` `header_exit_code` both split on `set -euo`. The Scope rule covers them.

## Spec gaps

- Dependencies / Docs - ENG-312 (status `tested`, standalone, no Depends on) adds a statement to `docs/guide.md` that describes `scripts/code-repo.sh`. `docs/` and `README.md` hold no mention of `code-repo` at the base, so Scope's search finds nothing there. If ENG-312 merges after ENG-269, the guide names a deleted file and breaks the criterion "No statement in ... `docs/` ... names `code-repo.sh`". If it merges first, ENG-269's search rule covers it only if Scope names `docs/guide.md`. An implementer cannot tell which order holds. Proposed fix: state the order in the ticket, either ENG-312 merges first and Scope adds `docs/guide.md` (the new `code-repo.py` name) to the edited docs, or ENG-312 is amended and depends on ENG-269 so it describes `code-repo.py`. Either way, record the dependency in the graph and name ENG-312 in the ticket.

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=0
