# ENG-296 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md

## Summary

"Port migrate-state.sh to migrate-state.py behind a total state-machine model". Component scripts, Feature, M7, Risk high (`REPO.md` criticalPaths entry `scripts/migrate-state.sh` has no symbols; any non-test change applies). Size about 70 lines of logic. Depends on ENG-264, ENG-266, ENG-268 and also ENG-269 (see overlaps).

The ticket records the model on the live `.sh` first, then the `.py`, callers, and the deletion, per the port recipe. It covers:
- the "not a worktree" no-op;
- conversion with and without an origin;
- the success output lines, including the `cleanup:` branch;
- relative-path handling without `realpath`;
- fail-closed ordering (the old `.git` is removed only after the clone and its config succeed; only the post-move fetch and the admin-dir removal are lenient);
- the exit-3 `normal-shell:` output, whose rerun line becomes `python3 '<realpath>' '<dir>'`;
- migration 001 working through ENG-267's resolver with only the `.py` present;
- the init-state `worktree:` line naming `migrate-state.py`, per Q1 (owner answer).

No test names the script today, so a new `test_migrate_state.py` and a model test are added. A search found no parser of the init-state line, and no prompt, allow-rule check list, or allow table entry names the script.

Diagrams: none (single-component, outside the core loop).

## Findings from exploration

- At base the script is called only by `migrations/001-state-clone.sh` and named in the message in `scripts/init-state.sh`.
- Migration 001 is switched to the resolver by ENG-267. The ticket tells the implementer to verify that and fix only if it is still literal.
- The init-state message is handled as "edit whichever init-state exists at implementation time". ENG-295 (AE) did not exist as a ticket yet, so I could not name it in Depends on.

## Open questions

- designer: how to reach exit 3 (mount point, or `.git` not removable) on both impls. The archived `.sh` reads the literal `/proc/self/mountinfo`, and a real mount needs root. Options (a), (b), and (c) are in the ticket. Recommended: (b), which pins exit 3 through an `impossible` entry plus `.py`-only tests with a new documented env seam. This needs the designer's decision because it touches the design's `exits` and `impossible` rules and its "no new env var" rule. The ticket is not ready to implement until it is answered.

## Overlaps and lint

- Depends on ENG-269 because both edit `scripts/init-state.sh`. ENG-269 edits the header comment and this ticket edits the `worktree:` line.
- ENG-295 (init-state port) is not written yet. It will replace the file whole, and the ticket handles either order. Whoever writes ENG-295 should check the `worktree:` line, and add a `sibling-overlap` Depends on if ticket-lint then warns.
- ticket-lint exits 0 with three warnings, all left standing:
  - Two `code-search` warnings, false positives. They are on criteria that name the init-state line and the pre-existing tests; both are proven by tests, not by searches.
  - One `open-question` warning. It is the designer question above, which decides how the exit-3 rows are tested and not main-path behavior.
- The earlier `sibling-overlap` warnings against ENG-270 to ENG-289 (`commands/upgrade.md` and the readme) were cleared by rewording Scope. Those paths were only listed in the search sentence, not edited.
- A `bot/` reader search was done only over the committed tree at origin/main (`git grep`). Nothing reads the init-state line or the `normal-shell:` rerun command's interpreter word.

## Proposed BACKLOG follow-ups

None found while reading the `.sh`. The implementer reports any bug the model exposes as `[follow-up ENG-296]`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-296-port-migrate-state.md
risk: high
questions: 1
