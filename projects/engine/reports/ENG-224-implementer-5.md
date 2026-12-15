# ENG-224 implementer report 5

- Ticket ENG-224, branch `eng-224-filers-add-links`, tip `551784b154414418159c07c880856e6f0b5cf047`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-224-filers-add-links`
- Base: `origin/main` (1da0579). ENG-222 and ENG-223 are merged there (link.py and the board `links` field exist). The local `main` is behind origin.

## Files touched
- `templates/QUESTIONS.md`: new **Links** rule (the one statement of the limits and exits); "Answerable as is" rewritten.
- `agents/research.md`: "Board item" permalink recipe replaced by `link.py` calls into `links:`.
- `commands/manage.md`: Filing (report link, merge, retry without `links=`); Handoffs (`links=` rule).
- `agents/debugger.md`: Owner steps `links` bullet.
- `pipelines/debug.md`: WAITING filing passes `links=`.
- `docs/guide.md`: the four sites (research row, DBG row, scripts paragraph, Discord paragraph).

## Tests
- `test_allow_coverage.py`: 19 pass. `test_load_budget.py`: 4 pass (manage.md is 175141 bytes, limit 175146). `commands.unit`: 158 run, OK (61 skipped, discord.py absent). `migration-check.sh` passes.
- No new tests: the ticket says these are prose files and no test pins their wording.
- No pre-existing tests edited.

## Doc claims
- `templates/QUESTIONS.md` Links rule: states the limits (5, `https://`), the `state` path form, and the exits 0/3/2. These match `scripts/link.py`'s header and `bot/board.py` `LINKS_MAX = 5`.
- "Answerable as is": "A long body loses whole lines from the end on Discord, while links, options, and the footer stay". This matches `bot/discord_transport.py` ("Shed whole body lines first, then whole links; a header, option, or footer line is never cut"). It is slightly narrower than the ticket's wording: as a last resort whole links are shed too, and the rule's "never-cut links" claim is not made here.
- `docs/guide.md`: "up to 5 tappable links ... usually absent until the state is pushed". This matches `link.py state` exit 3 on an unpushed file.
- Prose-only: no pinned outputs, no Bug ticket.

## Mutation checks
Not applicable: no test was added or changed, so `mutation-items.sh` has no items. I did not run it or build a table.

## Codegen, build, lint
- No codegen or build is set.
- The lint's relevant stages (`test_allow_coverage.py`, `migration-check.sh`) pass. I did not run the full `commands.lint` chain (py_compile and shellcheck): no script changed.

## Invariant check
- Rules agree across agents: the limits and exit actions are in the template only. The other files point at it. The guide states "up to 5" as the ticket requires.
- State upgrades: `templates/QUESTIONS.md` changed in its rule list only, with no migration, as the ticket says.
- Merging stays gated: no PR step added.
- Plugin paths: every call is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/link.py"`.

## Notes
- manage.md was within 5 bytes of its size ratchet. To stay under, I tightened one existing sentence in Handoffs (the Auto-merge decline sentence, same meaning) and reflowed the Filing text. The Handoffs paragraph is where ENG-228 also edits, so a merge overlap is possible.
- Unverified assumptions: none added. The ticket's own list covers the headless `link.py` calls.
- Defects fixed in code this ticket adds or changes: none.
- Out-of-scope findings: none.

## Verdict
verdict: needs_review
tip: 551784b154414418159c07c880856e6f0b5cf047
