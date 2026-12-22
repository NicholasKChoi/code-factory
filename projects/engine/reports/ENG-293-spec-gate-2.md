# ENG-293 spec-gate

Checked against `origin/main`. The Depends-on tickets ENG-266, ENG-268, ENG-269 and ENG-264 are not all integrated, so the ticket's end-state claims about them are taken as written. ENG-269's ticket confirms it edits `discovery.sh`'s `code-repo` call line and makes `code-repo.py` print `.` and exit 0 outside a git repo, which agrees with Scope item 1's last bullet.

## Notes

- Grounding: every `discovery.sh` mention at the base is covered by Scope. I searched the whole tree except `migrations/` and found these sites:
  - `agents/discovery.md:75`
  - `commands/manage.md:731`
  - `commands/upgrade.md:58`
  - `pipelines/discovery.md:20,31,35,58,66`
  - `scripts/drive-loop.sh:63,66,156,670,674`
  - `scripts/next.py:67-68`
  - `tests/acceptance/test_allow_coverage.py:154-155` (synthetic linter input, stays)
  - `tests/acceptance/test_discovery.py:31,35,105,156,252`
  - `tests/acceptance/test_drive_loop.py:1472,1988,2308,2314,2336`
- `scripts/next.py:312` already calls through `plugin.script_cmd`, so it needs no call edit. `test_plugin_callers.py:225` stubs the resolver and is unaffected.
- The model facts in Scope item 1 match `discovery.sh` at the base: the interval regex, the fixed scanner order, the `not a commit:` and `not key=value:` messages, and the `gh failed` and `unexpected gh output` stderr lines.
- I ran `discovery.sh` outside any git repo. It exits 128 at the base, because `code-repo.sh` fails there. The ticket's "code-repo prints `.`" and "missing `REPO.md` exits 2" claims hold only after ENG-269, with a state dir that is a git clone. The model fixture's state dir must therefore be a git repo, or the `.sh` impl exits with a different code. The ticket leaves this to the implementer, which is acceptable.
- `ticket-lint` printed many `sibling-overlap` warnings. ENG-270 to ENG-273 and others edit `drive-loop.sh`, `test_drive_loop.py`, `commands/upgrade.md`, `commands/manage.md` and `README.md`. These are textual merge conflicts on different lines, not duplicated work, and none of those tickets removes code this ticket extends. They need a rebase and no Scope change.
- Risk `standard` is consistent: no `criticalPaths` entry applies, and the listed paths are `scripts/lock.sh`, `scripts/migrate-state.sh`, `bot/sync.py` and `scripts/checkout.sh`. Items 16 and 17 do not apply to this ticket.

## Spec gaps

- Scope items 1, 2 and 3 - `ticket-lint` reports `discovery.py` (lines 29, 33, 35, 37) and `code-repo.py` (line 37) as paths that do not exist at origin/main. `discovery.py` is created by this ticket and `code-repo.py` by ENG-269, but only item 2's heading says "(new file)", so lint cannot tell, and a reader of item 1's last bullet or item 3's test rule may look for an existing file. Fix: in item 1's `{script}` bullet and in item 3's Prompts and Tests bullets, mark `discovery.py` as the new file from item 2, and in item 3's Tests bullet say `code-repo.py` is created by ENG-269 (Depends on). [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
