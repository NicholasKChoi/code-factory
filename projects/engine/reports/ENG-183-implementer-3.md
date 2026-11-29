# ENG-183 implementer report

- Ticket ENG-183, branch `eng-183-allow-rules-single-source`, tip `65d0357c910db92936e641b68287e1585eaa3994`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-183-allow-rules-single-source` (base origin/main a15e37b)

## Files touched
- `scripts/allow.sh`: `--print` flag (prints `rules` array, exits 0 before any settings write or mkdir); header replaces the "Always allowed:" enumeration with a statement that the base group is the `rules=(...)` array.
- `commands/upgrade.md`: Permissions check looks up every rule `allow.sh --with-prs --print` prints (plus the `--with-merge` group's when `maxMergeRisk` is set), keeps the conditional merge-message/checks-evidence skips and the `question-bot.sh start` note, maps flags by group, cost sentences one entry per line.
- `commands/init.md`: base bullet refers to the scripts `allow.sh`'s base group grants.
- `tests/acceptance/test_allow.py`: new `AllowPrintTest`.
- `tests/acceptance/test_checkout.py`, `test_checks_evidence.py`, `test_upgrade_plan.py`, `test_merge_message.py`: header-wording tests/assertion removed.

## Tests
- Full `commands.acceptance`: 918 tests OK (562 s). `commands.unit`: 113 tests OK (36 skipped, discord.py absent locally).
- `AllowPrintTest` encodes: print equals the rules a normal run adds (and the file contents) for five flag sets; print writes no file or directory (also with `--user`, `--with-network`); an existing repo/user file stays byte-identical and the list is still printed when every rule is present; unknown flag with `--print` still exits 2 with the existing message.
- No acceptance spec was added beyond unit-style acceptance in the existing harness file (the file above is an acceptance spec; single-file run: `cd tests/acceptance && python3 -m unittest test_allow` passed, 28 tests).

## Pre-existing tests edited
- `test_checkout.py:test_allow_header_names_checkout_among_always_allowed_scripts`, `test_checks_evidence.py:test_allow_header_names_checks_evidence_among_always_allowed_scripts`, `test_upgrade_plan.py:test_allow_header_names_them_among_always_allowed_scripts`: deleted; ticket Scope names them.
- `test_merge_message.py:test_plain_allow_adds_the_merge_message_rule`: header assertion (2 lines) removed; rule-presence assertions kept; ticket Scope names it.

## Doc claims
- allow.sh header: "The base group, always allowed, is the `rules=(...)` array below: the plugin's bookkeeping scripts and Read/Write/Edit inside the factory state dir. `--print` lists it." True: unconditional `rules=(...)` array.
- allow.sh header: "--print prints every rule the run would grant, one per line, whether or not a settings file holds it, and writes nothing ... --with-network adds no rule and --user changes no output" - `if $print` block prints `rules` and exits before domains/settings logic; `--user` only selects the settings path.
- upgrade.md: "Look up every rule `allow.sh --with-prs --print` prints ... plus the `--with-merge` group's when ... `maxMergeRisk` is set. With `maxMergeRisk` empty, skip the `merge-message.sh` lookup, and skip `checks-evidence.sh` too unless `babysit` is true" - preserves the prior conditions (merge-message and checks-evidence are base rules but were conditional lookups).
- init.md: "the scripts `allow.sh`'s base group grants (`allow.sh --print` lists them) and the state dir's files."
- Grep of `agents/ commands/ pipelines/ references/ docs/ README.md` found no other base-group enumeration (`commands/manage.md:47` says "none for the base group", a group statement).

## Pinned outputs
None.

## Mutation checks
Run in scratch `mutate-ENG-183`; tree-record on the task checkout before and after: `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`, empty status, both identical. No provisioning needed (stdlib only). Scratch removed.

| item | break (allow.sh) | failing assertion |
|---|---|---|
| test_allow.py:130/132 row, 138 | print `${rules[@]:1}` (drop first rule) | test_allow.py:138 |
| 137 | print only `${rules[@]:0:5}` | 137 |
| 140 | `allow.extend(reversed(added))` | 140 |
| 144 row, 146 | print also emits `x: added 0 rule(s)` | 146 |
| 147 | print touches `$root/.claude/settings.local.json` | 147 |
| 148 | print `mkdir -p $HOME/.claude` | 148 |
| 157 row, 159 | print nothing when settings file exists | 159 |
| 161 (repo file) | print appends newline to repo settings file | 161 |
| 161 (user file row) | print appends newline to `$HOME/.claude/settings.json` | 161 |
| 163, 165 | `--print` handler prints and exits 0 (changes flag handling) | 165 |
| 166 | message changed to `bad flag` | 166 |
| 165 (alt) | unknown flag exits 1 | 165 |

## Codegen / build / lint
- codegen, build: not set. lint (`commands.lint`: bash -n, py_compile, shellcheck -S warning): rc 0.

## Invariant check
Rules agree across agents: allow.sh rules unchanged, `--print` reads the same array; test_allow_coverage passes (in full run). Merging stays gated and plugin paths stay portable: no rule changed, no absolute path added to prompts.

## Unverified assumptions added
None.

## Out-of-scope findings
None.

## Verdict
verdict: needs_review
tip: 65d0357c910db92936e641b68287e1585eaa3994
