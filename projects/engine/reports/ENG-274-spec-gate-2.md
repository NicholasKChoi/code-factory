# ENG-274 spec gate (report 2)

Read at `origin/main`. All Depends-on tickets (ENG-264, ENG-266, ENG-268) are integrated, so no dependency tip was needed. I read files and made no scratch checkout.

Lint: 1 error (Scope line 35). Its warnings are the sibling-overlap set and review-only on criterion 6; I judged both under Notes.

## Notes

- Grounding checked at base. `scripts/required-checks.sh` exists and its heredoc is the module body the ticket describes. The call lines are `ci-wait.sh:54` and `checks-evidence.sh:38`. The three comment sites are `ci-wait.sh` lines 6 and 20, `checks-evidence.sh` lines 7 and 17, and `run-pass.py:30`. `modelcheck.py` supports `one-shot`, `exits`, and the `{script}` placeholder. `tests/acceptance/models/` exists, and `test_required_checks.py` uses `bash SCRIPT`.
- Doc search found no other stale sites. `git grep required-checks` over commands, agents, pipelines, references, docs, README, CLAUDE.md, templates, bot, and hooks finds nothing. The only other hits are `migrations/014-required-checks.sh`, its migration test, and the `BASE_NAMES` entry in `modelcheck.py`. All of these are already out of scope or unaffected, as the ticket says. `test_checks_evidence.py:231` only has "required_checks" in a test name.
- Criterion 6's review-only warning: the targets are header comments and a docstring, which no test can run. Reviewer confirmation is acceptable there. The deletion half is already covered by the model test.
- Sibling-overlap warnings are benign. ENG-269, 270, 273, 278, 281, 283, 289, and 299 touch `run-pass.py` in other places. This ticket edits one docstring name in `run-pass.py`, so there is no semantic overlap. ENG-277 and ENG-276 touch `checks-evidence.sh`. ENG-276 depends on this ticket, and ENG-277 edits a different part of the file. Rebase conflicts are possible but small.
- Item 14: the call-line edits in `ci-wait.sh` and `checks-evidence.sh` are overwritten when ENG-275 and ENG-276 port them. That is the milestone's port recipe (callers first), and both tickets depend on this one, so it is not throwaway.
- Risk `standard` fits. `scripts/required-checks.sh` is not in `criticalPaths`, and the output is unchanged. The `Merging stays gated` invariant is named and respected.
- No open questions, no rule exceptions, and no input-validation threshold: the one argument is checked by hand, and the REPO.md value parsing is unchanged.

## Spec gaps

- Scope item 3 (tests bullet, line 35) - `required-checks.py` is written bare in "takes `required-checks.py`", and ticket-lint reports the path as missing at origin/main - the lint error counts as a gap, and a reader could take the name as an existing file - mark it as the new `scripts/required-checks.py` (or name the usage text by behavior: "the usage text names the `.py`"), so every mention of the new file is either a full path or marked new. [mechanical]
- Acceptance criterion 4 - for the exit-`5` stub case it says each script "ends with exit `5` and the script's existing message", but `ci-wait.sh` prints no message of its own on that branch: it only `exit "$CONFIG"`, and the stub's stderr passes through. `checks-evidence.sh` prints a line saying checks were not judged, naming the factory's REPO.md as unreadable. An implementer would invent a ci-wait message or skip the check - reword the case: with a stub exiting `5`, `ci-wait.sh` exits `5` and makes no gh call, and `checks-evidence.sh` exits `5` with its stdout line that names `autoMerge.requiredChecks` and the unreadable REPO.md (the behavior, not its text), and makes no gh call. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 2 owner=0 mechanical=2
