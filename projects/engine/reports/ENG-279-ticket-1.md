# ENG-279 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-279-port-pr.md`

## Summary

Port `scripts/pr.sh` to `scripts/pr.py` (title, create, body, footer, base). Type Feature, Milestone M7, component scripts, Risk standard (~230 lines, as the plan says; `pr.sh` is not a `criticalPaths` entry, and no strongModelTrigger applies since behavior is kept). Depends on ENG-264, ENG-266, ENG-268, ENG-270, as the manager gave. Scope follows the port recipe: model on the live `.sh` first, `pr.py` (docstring = old header with `.sh` to `.py`, embedded heredocs become functions over `mdtable`, the `next` call through `plugin.script_cmd`, `unsaved (next.py exit <c>)` per Q1), caller switches (agents/tech-lead.md, agents/rebase.md, commands init/manage/upgrade, references/manage/prs.md, docstrings in rebases.py, allow, stale-body), tests (`test_pr.py`, allow-rule expectations in `test_allow.py` and `test_checkout.py`), delete the `.sh`.

Criteria cover: model totality on both impls; subcommand and exit coverage; no `.sh`/interpreter pins in patterns (the one `next` line accepts both spellings, since the live `.sh` prints whatever ENG-270 left); the exit 3 and exit 4 body paths via a stub `next.py` (the exit 4 path has no test at the base); the "Merging stays gated" invariant (every gh call is `pr create --draft`, `pr view`, or `api`; none is `pr ready` or `pr merge`); the existing `test_pr.py` cases kept; `pr.sh` absent; `test_allow_coverage.py`; a doc/prompt search for `pr.sh`.

Findings:
- No shell caller of `pr.sh` exists at the base (only `allow` names it), so no shell call line changes. `rebases.py` is the only caller; it goes through `script_cmd` after ENG-265, and only its docstring changes.
- `test_pr.py` imports `MergeMessageCase` from `test_merge_message.py`. The merge-message port (ENG-277) will edit that file, and I added no edge to it. The ticket changes only `test_pr.py`, so a conflict is possible only if ENG-277 changes `MergeMessageCase.setUp` or the `script` attribute `PrCase` overrides.
- Q1: nothing parses pr's `unsaved (next.sh exit <c>)` line. `verdict.py` parses tech-lead's `unsaved <exit>` report value, and `stale-body` writes its own log line. The ticket says to re-grep for parsers of any line that names `pr`; none was found.

No diagram (single script). No open questions. Types: launch Type Feature, written Feature.

Lint: errors fixed (the invariants lines for `migrations/` and `bot/` were removed by rewording the Scope paths). Two warnings stand:
- `sibling-overlap` with ENG-282: both name `tests/acceptance/test_checkout.py`. ENG-282 only states that file is untouched. This ticket edits one allow-rule expectation line in it. The edit is mechanical, so the rebase agent can resolve it, and they can run in parallel.
- `review-only` on the criterion that the `pr.py` docstring equals the old header with `.sh` to `.py`. It is text no test runs, so review compares it to `git show <origin.commit>:scripts/pr.sh`. I kept this form on purpose, because a test pinning the docstring would block later edits to it.

Ticket-author self-check: not required (Risk standard). No scratch checkout made; code read through `git show origin/main` at 42dbe68.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-279-port-pr.md
risk: standard
questions: 0
