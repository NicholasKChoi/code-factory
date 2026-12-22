# ENG-277 spec-gate report

Checked at `origin/main`. ENG-270 is a Depends-on task that is not integrated (graph status `needs_spec`) and has no branch, so I read its ticket instead of a tip.

## Notes

- Lint output other than the two items below is `sibling-overlap` warnings for ENG-269, ENG-271 and ENG-272. They touch the same prompt files (`commands/manage.md`, `commands/upgrade.md`, `README.md`, `CLAUDE.md`) but different script names, and `commands/manage.md` is a hubFile, so they can run in parallel.
- Item 2: the `.sh` files read match the ticket. `merge-message.sh` has the header, usage text, exit codes 0/1/2, and a `fail` helper that prints `#<pr>: <step> failed: <detail>`. `merge.sh` has the two call lines and the two fallback texts. `test_merge_message.py` has the script path at lines 37, 367 and 381, the header read at 404, and the allow rule at 416. `manage.md` lines 373 and 657 and `upgrade.md` lines 40, 49 and 57 name the script.
- `test_merge.py` only imports fixtures from `test_merge_message`. No other test, doc, template, hook or bot file names `merge-message` except `modelcheck.py` (its name list, which needs no change).
- Risk `standard` is right: no `criticalPaths` entry or strong-model trigger applies.
- Item 16 does not apply, since the risk is not high.
- Review-only warning on the `commands/manage.md` and `commands/upgrade.md` criterion: both files are prompt text, so reviewer confirmation is allowed.

## Spec gaps

- Scope item 2 (`next.sh` messages and the "accepts both names" hedge), Scope item 3 (the `full_device_body` stub), and Unverified assumptions - ENG-277 depends on ENG-270, and ENG-270's ticket already does the same work in `merge-message.sh` and `test_merge_message.py`. It changes the counter call line to `python3 ".../next.py"`, renames `next.sh exited <code>` and `next.sh printed no path` to `next.py`, updates the header text that names `next.sh`, and turns the `test_merge_message.py` fake plugin dir stub into a `next.py` stub. At ENG-277's base (after ENG-270) the `.sh` therefore already prints the `next.py` forms. The ticket still says "per the owner's answer", makes the model's pattern accept both names "when the base `.sh` still prints the `next.sh` form", and lists `next.sh` in its Unverified assumptions. An implementer cannot tell whether to rename messages or only port them, and ENG-277 would redo ENG-270's edit (item 14). Fix: state that the base is after ENG-270. Drop the rename and hedge text, or limit it to "port the `next.py` messages as the `.sh` prints them". Make the model pattern for those lines name `next.py` only. Reword the Unverified assumption so `next.py` and `mdtable.py` are the siblings found through `$here`. Add ENG-270 to the Depends-on text if it is not integrated when ENG-277 starts. The header sentence naming `next.sh <project-dir> report ...` must follow whatever ENG-270 leaves in the `.sh`.
- Scope item 3, `commands/upgrade.md` bullet - "the edit leaves `allow.sh` mentions for their own port" names a file that does not exist; `upgrade.md` at the base names only `allow.py` and has no `allow.sh` mention. An implementer would hunt for a mention that is not there. Lint reports it twice. Fix: delete the clause, or say "the edit leaves the `allow.py` mentions as they are". [mechanical]
- Scope items 2 and 3 (lint path errors) - lint flags `merge-message.py` at ticket lines 25 and 33 as not existing at the base. Line 25 is Scope item 2's "Arguments, stdout and stderr lines ..." paragraph, and line 33 is the `merge.sh` bullet. Item 2 already says the file is new, but those lines do not. Fix: mark `merge-message.py` as new where those two lines first name it, for example "`merge-message.py` (new, item 2)". [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2
