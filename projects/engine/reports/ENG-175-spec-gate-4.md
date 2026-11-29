# ENG-175 spec-gate 4

Lint: 0 errors, 2 warnings (review-only on criteria 7 and 8). Both criteria are on prompt and doc text no test can run, so reviewer confirmation is allowed.

## Notes

- Grounding checked at origin/main: `scripts/discovery.sh` header and heredoc shape, `scripts/control.py` inserting the plugin `bot` dir on `sys.path`, `bot/board.py` `parse`, `Item.answer`, and `blocks` as a field, `templates/DESIGN.md` `## Defaults` and `## Owner decisions` (open choices), the `TASK-GRAPH.md` milestone column, and the `allow.sh` always-allowed group. The `docs/guide.md` Agents row, Files behind the boxes prose, and Discord section, the `init.md` and `upgrade.md` lists, and `research.md` Work step 2, Board item, and the depth budget all match what the ticket says.
- `test_allow_coverage.py` collects `${CLAUDE_PLUGIN_ROOT}/scripts/` calls from `agents/` and checks them against the allow rules. The planned `research.md` call is therefore covered once the rule exists.
- The tool-call budget exemption lives only in `research.md`. No other statement of that rule exists, so item 17 finds nothing to list.
- Judgment left to the implementer: how the script decides an id is a milestone id when it has no graph row. Scope's "an id with no row yields no design lines" and "a milestone id given directly" together imply checking for `design/<id>.md`. This is not blocking.

## Verdict
verdict: READY
