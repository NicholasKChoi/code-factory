# ENG-267 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-267-allow-py.md`

## Summary

ENG-267, "Port allow.sh to allow.py with both rule forms; resolve the script calls in migrations 001 and 005". Type Feature, component scripts, M7, risk high, about 240 LOC, Depends on ENG-264 and ENG-265.

Scope covers:
- the model first (`models/allow.json`, `test_allow_model.py`, passing on the live `.sh` before the `.py` exists);
- `scripts/allow.py`, with a stdout and exit contract (0, 1, 2);
- the one name table, with the python3 rule always and the bash rule only while the `.sh` exists;
- the pinned `serve`, `question-bot start` and bare `locate` shapes;
- the logical (not resolved) plugin path in rules;
- `locate` called through `script_cmd`;
- the callers: init, manage, upgrade, retro, common.md, guide, the `drive-loop.sh` stop line and header, and the `EXEMPT` key rename;
- every test that runs `allow.sh`;
- an inline resolver in migrations 001 and 005;
- deleting `allow.sh`.

The criteria are test-backed except the doc one, which is review-checked.

Diagrams: one flowchart (the callers, `locate`, and the settings file). No state-machine diagram.

Open questions: none.

## Decisions to check

- **Migration resolver form.** The design's shorthand `[ -e f ] && python3 f || bash x.sh` falls through to the `.sh` when the `.py` fails. Scope requires an if/else, and a criterion says a failing `.py` is not retried with the `.sh`.
- **Model stdout counts.** The `.py` emits python3 rules for unported scripts that the archived `.sh` does not, and rule paths differ between the live and archived dirs. ENG-264 requires the stdout line count to equal the pattern count. Scope item 1 therefore requires rows that add rules to fix the number added through the state builder (for example a union pre-fill minus a fixed number of rules). Worlds the model does not declare (unparsable JSON, not a git repo) go to plain tests in `test_allow.py`.
- **Rule-set equivalence.** The first criterion compares `allow.py --print` against the archived `allow.sh --print` at `origin.commit`, so the table is checked without a hard-coded name list.

## Conflict with ENG-265

ENG-265's Scope says `script_cmd` uses `Path(__file__).resolve().parent`. The design says "`os.path.dirname(os.path.abspath(__file__))`, never `resolve()`". ENG-267 follows the design for `allow.py`'s rule paths and has a symlinked-plugin-root criterion. ENG-265's own assumption ("no component is a symlink") hides the conflict. The manager or ENG-265's author should align ENG-265 with the design.

## Overlap warnings left standing (lint exit 0)

- **ENG-266: `scripts/drive-loop.sh` and `tests/acceptance/test_drive_loop.py`.** Both depend on ENG-265 and can run in parallel. ENG-267 edits only the proxy-refused stop `printf`, the one header comment that names `allow.sh`, and `ProxyRefusedTest`. ENG-266 edits the plugin-updated check, the lock calls, `session_settings`, and the header paragraphs on yield and drive request. ENG-266's Scope names the allow stop text as out of scope. The overlap is line-disjoint, so a rebase conflict is mechanical.
- **ENG-266: `docs/guide.md`.** A hub file per the plan; the edits are in different sections.
- **ENG-282: `tests/acceptance/test_checkout.py`.** ENG-267 edits only the `allow.sh` calls in it; ENG-282's Scope leaves `test_checkout.py` unchanged. The `origin/main` token in the lint output is a Scope false positive from the model's `origin.commit` line.
- **Other siblings.** ENG-266 is the plan's C, and C and D have no edge in the plan. No sibling ticket for E (migration 020) exists yet.

## Searches done (items 2, 11, 17)

I searched the prompts, docs, templates, scripts, bot, hook, CLAUDE.md, and tests for `allow.sh`. Every site is listed in Scope: `init.md`, `manage.md`, `upgrade.md`, `retro.md` (2 lines), `common.md`, `guide.md`, `drive-loop.sh` (header and stop line), and the tests that run it. `ticket-lint.py`'s docstring example stays (arbitrary file name, still true). `migrations/*.md` stays frozen.

## Checks run

`ticket-lint.py --graph --spec` exits 0 with only the warnings above plus the review-only warning on the doc criterion (a doc criterion, so it stands). I ran no mutation or command criteria, because the ticket has none. I made no scratch checkout.

## Verdict

verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-267-allow-py.md
risk: high
questions: 0
