# ENG-271 spec-gate report 2

Base read: `origin/main` c4a1099. Depends-on ENG-264, ENG-266 and ENG-268 are all integrated.
ticket-lint reported no errors. Its warnings were all `sibling-overlap`, covered in Notes.

## Notes

- Sibling overlap (lint): ENG-269, 270, 289, 290, 291, 293 and 307 also touch `scripts/drive-loop.sh` or
  `test_drive_loop.py`. Many siblings touch `commands/upgrade.md`, `references/common.md` and `agents/*.md`.
  Each ticket edits different lines (a guard command in `session_hooks`, one call line), so they can run in
  parallel, but whichever merges second will need a rebase. This does not block.
- Items 3, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16 and 17 are fine. Risk `standard` is acceptable: none of the
  three scripts is a criticalPaths entry. The `.sh` bodies match what the ticket describes: the guard's deny
  text, tree-record's exit codes and usage line, and pr-comments' three-calls-per-PR order. The doc search
  found only the files the ticket names: `agents/acceptance-test.md:109`, `agents/implementer.md:174`,
  `agents/retro.md:51`, `references/common.md:223` and `:246`, plus the `retro-gather.sh:42` header.
  `allow.py` already emits both forms.

## Spec gaps

- Scope 3 (comments naming a script) - the ticket says `scripts/drive-loop.sh`'s header holds an `agent-foreground-guard.sh` mention to change to `.py`. At the base, line 29 reads "the agent-cap-guard, agent-foreground-guard, and agent-phase PreToolUse hooks", with no extension, and nothing else in the file names the guard with `.sh`. Line 33 names `agent-phase.sh`, which is another script. An implementer would invent an edit or edit the wrong line, and the criterion "`bash -n`/`shellcheck` pass on the two edited shell files" assumes an edit that does not exist. Proposed fix: drop the `drive-loop.sh` header edit from Scope 3, and make that criterion name only `retro-gather.sh` (its `pr-comments.sh output` comment at line 42 does exist). [mechanical]
- Scope 3 (Tests) / criterion 8 - the ticket names only `session_hooks` in `test_drive_loop.py`, but the guard's `.sh` name is also baked into the copied-plugin helpers at the base. `DeferredDriveTest`'s `script(name)` returns `<name>.sh` for every resolved name, and `RESOLVED` includes `agent-foreground-guard`. With that guard now `.py`, the loops at about lines 2090, 2125 and 2139-2169 (tests that remove or swap each resolved name and expect a `plugin-updated` end or a rerun) look for a `.sh` that no longer exists. `test_guard_hooks_are_built_per_session` (line ~2266) swaps `agent-foreground-guard` from `.sh` to `.py` and expects hooks `[sh, py]`. That swap is not possible when the guard is `.py` from the start, so the test fails at the base-plus-change, and the ticket's rule "a test not naming them keeps its assertions" does not cover it. An implementer would guess which guard becomes the swapped one. Proposed fix: add to Scope the rule for these helpers. `script()` and `py_form()` must follow which form the copied plugin holds, and the per-session swap test must swap a guard that is still `.sh` (`agent-phase`) while `agent-foreground-guard` keeps its `.py` command in both sessions. Criterion 8 then states that the resolved-name tests (removal, swap and per-session hook tests) pass for all three guards. State it as a property, not a list of lines.
- Scope 3 (Tests) / criterion 7 - `test_retro_gather.py::test_a_pr_comments_py_alone_runs_and_its_output_is_the_source` (line ~449) starts with `os.remove(<plugin>/pr-comments.sh)`. Once `setUp` copies only the `.py`, that file is absent, so the test raises `FileNotFoundError`. The test also writes a stub `pr-comments.py` over the copied real one, so its purpose changes. The ticket names only the `setUp` copy loop. Proposed fix: say how this test changes. For example, drop the `os.remove` and keep the stub-overwrites-real check, or delete it as redundant now that the real `.py` is the only form. Say which, since one criterion must prove the resolver path stays covered once `.sh` is gone. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=0 mechanical=2
