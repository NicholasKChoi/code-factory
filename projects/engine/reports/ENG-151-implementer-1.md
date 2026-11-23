# ENG-151 implementer report (1)

Ticket ENG-151, branch `eng-151-verdict-py`, tip `980135cb77f3d1092f6657a9fe1b6e0db80d04c3`, checkout `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-151-verdict-py`. Status: **needs_review**. Built by the interactive M4 session (plans/M4-session.md), not an implementer agent.

## Files touched
- `scripts/verdict.py` (new): header contract; `WORDS`, `REPEATABLE`; `fence_map`; block parse; Required fixes / Spec gaps item parse (groups, done, verbatim text, indented fences, `criterion:` lines); `RULES` table keyed by agent, plus the every-agent Spec-gaps word rule in `check_rules`; CLI. `Verdict` also carries `pairs` (block order, for the CLI), `has_gaps_section`, and `groups`.
- `scripts/allow.sh`: `Bash(python3 $scripts/verdict.py *)` always allowed; header names `verdict`.
- `commands/upgrade.md`: `verdict.py` in the always-looked-up and no-flag lists; cost sentence added.
- `commands/init.md`: `verdict.py` in the base rule group.
- `CHANGELOG.md`: Unreleased entry.
- `tests/acceptance/test_verdict.py` (new): 16 tests (subTests cover every agent and word, each unparsed shape, each cross-field rule in criterion 7, the allowed shapes, usage, and the allow rule).

## Tests
- `python3 -m unittest discover -s tests/acceptance`: 706 tests OK.
- Pre-existing tests edited: none.

## Interpretation choices
- Headings are column-0 lines outside fences; `# ` also ends a section, so a Required fixes section followed by a `# ` heading is not last.
- A blank line inside an item is kept only when an indented continuation line follows it.
- Review `text-only: no` needs at least one not-done fix without `(text)`.
- Suite group/fail-set equality and "every fix under a group" apply to every suite word (so PASS and BLOCKER have no fixes).
- A heading that repeats a `### <task id>` group in Required fixes is unparsed.

## Mutation checks
Scratch copy; each mutation reverted. All caught: fence detection off (2 fail), RULES off (20), Spec-gaps word rule off (2), duplicate key allowed (1), Required-fixes-last check off (1), criterion check off (3), text-only yes check off (1), suite group equality off (2), pr sha pattern loosened (1).

## Codegen, build, lint
None for Python beyond `py_compile` (clean). `bash -n` and `shellcheck -S warning` on `allow.sh` clean.
Scratch run: a real spec-gate report with no block exits 3 `no ## Verdict heading`; with a block and a gap appended it exits 0 with `gaps=` and `section.gaps=` lines; one argument exits 2.

## Invariants
Merging stays gated: read-only parser, decides nothing. Rules agree across agents: `WORDS` and the rules follow design/M4.md Contracts and the ticket's Scope 2a, the ones ENG-150 writes. Plugin paths stay portable: commands name the script only.

## Unverified assumptions added
none.

## Out-of-scope findings
none.
