# ENG-183 review

- Branch `eng-183-allow-rules-single-source`, tip `d3296c27a8814ce5f51ebaacf15796142add25e1`, base `origin/main`. Full review after rework 1 (text-only fix to review-4's finding). Type: Chore.
- Scratch: `review-eng-183-allow-rules-single-source`.
- Commits: `65d0357` (the change), `d3296c2` (the rework: 2 lines added to `commands/upgrade.md`).

## Blocking findings

none

## Rework check

The review-4 Required fix landed verbatim. `commands/upgrade.md:72-74` now has a blank line after the `retro-gather.sh` cost entry, then "From the `lock.sh status` output, which prints one JSON line per live lock:", then the lock bullet, unchanged. The lock check is its own list again and is no longer read as a cost entry. The lead-in sentence is true: `scripts/lock.sh:33` reads "Prints one JSON line per live lock". `git diff 65d0357..HEAD` touches nothing else.

## Acceptance criteria

1. `--print` (alone and with `--with-prs`, `--with-merge`, `--with-run`) prints exactly the rules a normal run adds to an empty file, and a test fails if they differ: pass. `test_allow.py:130` checks five flag sets against the normal run's `added` lines and against the file's `permissions.allow`. `allow.sh:93-96` prints the same `rules` array the write path uses.
2. `--print` writes nothing: pass. `test_allow.py:142` covers the no-file case. `test_allow.py:150` covers an existing file: the bytes stay identical, and more than 30 rules print even when every rule is already present. `--print` exits at `allow.sh:95`, before any `mkdir` or write.
3. `--print --user` leaves `~/.claude/settings.json` untouched: pass (`test_allow.py:144` `--user` rows, and the `:157` user-file row).
4. An unknown flag still exits 2 with the existing message: pass. `allow.sh:40` is unchanged, and `test_allow.py:163` covers it.
5. `upgrade.md` reads its lookups from `allow.sh --print` and lists no base-group script in a look-up or no-flag list: pass. See `upgrade.md:37-48`. Scripts are named only inside conditions or notes: the `merge-message.sh` and `checks-evidence.sh` skips, the `question-bot.sh start` note, and the plain-`allow.sh` example. The group mapping matches `allow.sh:51-92` and `manage.md:47`.
6. `init.md` and the `allow.sh` header enumerate no base-group script: pass (`init.md:176`, `allow.sh:5-7`). I read the other base-group statements against `rules=(...)` and all agree: `manage.md:47`, `retro.md:29,64`. A grep of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` found no other enumeration.
7. The cost sentences are one entry per line: pass (`upgrade.md:52-70`, all 18 entries kept).
8. Pre-existing tests keep their assertions except the removed header-wording ones; acceptance, unit, and lint pass: pass.
   - Only the four named header assertions are removed. Their rule-presence assertions stay.
   - No test still splits on `Always allowed:` (grep of `tests/`).
   - I ran `commands.lint`: rc 0, and shellcheck ran.
   - For acceptance and unit I rely on the implementer-3 record. The rework adds no code.
9. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. The base group and the flag mapping agree with `rules=(...)` everywhere I checked (criteria 5 and 6).
- Merging stays gated: holds. The diff adds no `gh pr` call and changes no group's rules.
- Plugin paths stay portable: holds. The diff adds no absolute path, and the printed command keeps `${CLAUDE_PLUGIN_ROOT}`.

## Spec checklist

- Contracts and Key surfaces: the diff changes no named surface.
- Scope: none of the Out of scope items is implemented. No constant was invented.
- Naming: `print` states intent.
- Engine invariants: as above.
- Migration item: does not apply. No REPO.md field or state format changes.

## Chore check

`allow.sh` without `--print` behaves as before. No pre-existing assertion changes beyond the ticket's rule, and no existing message changes.

## Mutation record

`mutation-items.sh` on `origin/main..HEAD` lists 17 items, all in `test_allow.py`, and the rework adds none. I checked them against the Mutation checks table in `ENG-183-implementer-3.md`. Every row and assertion item has a failing break on its own line. The test-level items `:142` and `:150` are covered by rows whose failing lines fall inside those tests (`144 row, 146`; `157 row, 159`). Neither test has changed since that record.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Non-blocking notes

1. `upgrade.md:42` says "Name every rule listed in neither file, by script". The state-dir Read/Write/Edit rules, which `--print` now brings into the lookup, name no script. A later wording pass could add "or as the rule for a non-script entry". This carries over from review-4.
2. A later mutation record should name the test-level lines (`:142`, `:150`) in its rows. This carries over from review-4.

## Coverage

- Files reviewed: `scripts/allow.sh`, `commands/upgrade.md`, `commands/init.md`, and `tests/acceptance/test_allow.py`, `test_checkout.py`, `test_checks_evidence.py`, `test_merge_message.py`, `test_upgrade_plan.py`.
- Compared against: the `scripts/lock.sh` header, `commands/manage.md:47`, `spec-checklist.md`, and LESSONS.md.
- REPO.md Review checklist:
  - Every diff: no REPO.md field changes, `${CLAUDE_PLUGIN_ROOT}` is kept, and the rules stay consistent.
  - Engine prompts: the `--print` step runs only in the owner-run `/code-factory:upgrade`.
  - Scripts: the usage header matches the parsing, and no git or destructive step is added.
- No UI, so the UI inspection does not apply. I did not use LSP (the files are bash and markdown).

## Verdict
verdict: APPROVE
tip: d3296c27a8814ce5f51ebaacf15796142add25e1
