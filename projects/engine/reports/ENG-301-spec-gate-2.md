# ENG-301 spec-gate report 2

Read at `origin/main` after `git fetch`. The Depends-on tasks ENG-264, ENG-266, and ENG-268 are integrated, so no dependency branch was needed. The change is a port that adds no behavior.

## Checks

- **ticket-lint**: its seven path errors are all benign. `scripts/decided.py` and `decided.py` are new files, and `ARCHIVE.md` is a project state file, not a repo path. `scripts/allow.sh` is named only as an out-of-scope table that no longer exists. The sibling-overlap warnings are all about `commands/upgrade.md` and similar files. Each sibling ticket edits a different line of those files, and the line this ticket edits is one list entry. They can run in parallel.
- **1 Grounded scope**: the sites match the base.
  - `agents/research.md:60` holds the `bash "${CLAUDE_PLUGIN_ROOT}/scripts/decided.sh"` call line.
  - `commands/upgrade.md:59` holds the `decided.sh` entry.
  - `templates/QUESTIONS.md:36` holds the `Decided so far` comment.
  - `tests/acceptance/test_decided.py` runs the script at lines 79 and 136, in `DecidedCase.decided` and `Exits`.
  - `scripts/decided.sh` has the heredoc, the `usage=` line, and the `decided.sh:` stderr prefixes at lines 22, 29, 57, and 95.
  - `models/` exists, and `modelcheck.py` already lists `decided` in `BASE_NAMES`.
  - `grep decided.sh` over `origin/main`, with `migrations/` excluded, finds exactly those sites. `docs/` and `README.md` do not name it.
  - The factory state files `CONTEXT.md`, `INVARIANTS.md`, and `LESSONS.md` do not mention it.
- **2 Testable criteria**: each criterion has an observable outcome.
  - The exit codes, the stdout order, and the working-directory import case are all runnable.
  - The only search criterion is the one over prompt, template, and doc wording, which item 2 allows.
  - The model's `sh` impl proves stdout equivalence.
- **3 Open questions**: none.
- **4, 5, 8, 9**: no gaps.
  - The invariants listed match the touched paths.
  - The ported script uses the `ModelCase` format from ENG-264.
  - Q1 is answered in the ticket's Source line.
  - `On merge` is `none`.
- **6 Size**: about 120 LOC.
- **7 Diagrams**: none required, as the ticket states.
- **10 Risk**: `standard` is right. The script is read-only and is not a critical path.
- **11 Docs**: there are no other stale docs. `docs/guide.md:321` describes the feature without naming the script.
- **12 Input validation**: not applicable.
- **13 Correct as written**:
  - `allow.py` at the base lists `("decided", " *")` and builds its rule with `plugin.script_cmd`/`RENAMES`. That function prefers a `.py` file when one exists, so adding `decided.py` needs no change to the allow table.
  - The call line and the shell checks quoted in Scope match the base.
- **14 Throwaway work**: no other open ticket removes or replaces this code.
- **15 Unverified assumptions**: listed. They are the `git archive` of the pinned commit and the import path of `board` and `mdtable`.
- **16 Untested hotspots**: not applicable, since Risk is `standard`.
- **17 Rule exceptions**: the ticket adds none.

## Notes

- Scope 5 says "`scripts/allow.sh` / `allow.py`". `allow.sh` is already gone at the base, so only `allow.py` exists. This is harmless, since the table is out of scope, but the implementer should not look for `allow.sh`.
- The `origin.commit` of the model is "the PR base" and cannot be known until the base is fixed. `checkout.json` set the precedent in ENG-282.

## Verdict
verdict: READY
