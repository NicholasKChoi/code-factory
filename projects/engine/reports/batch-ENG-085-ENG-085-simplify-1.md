# ENG-085 simplify 1

New tip: eb223c5b5be9f8bbb5171d6a3bcfa59e659e972a (was 5c0431c).

Change: scripts/checkout.sh names the 30 s fetch default once. `fetch_limit=30` is the default, and
`check_fetch_limit` reads `${CODE_FACTORY_FETCH_TIMEOUT:-$fetch_limit}`. No other trim found; the rest of the
diff fits the house style and LESSONS (CHANGELOG entry matches the branch diff).

Checks: bash -n and shellcheck -S warning clean; commands.lint steps run directly (OK); bot unit tests OK
(21 skipped, discord.py absent); acceptance suite 386 tests OK.
Not rebased, not pushed.
