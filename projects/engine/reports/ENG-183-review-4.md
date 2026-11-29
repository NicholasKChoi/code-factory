# ENG-183 review

- Branch `eng-183-allow-rules-single-source`, tip `65d0357c910db92936e641b68287e1585eaa3994`, base `origin/main` (a15e37b). Full review (first review of this ticket). Type: Chore.
- Scratch: `review-eng-183-allow-rules-single-source`.

## Blocking findings

1. `commands/upgrade.md:71` - contract (text) - The new cost list ("What each missing rule costs, one entry per line:") ends directly above the pre-existing `- A live manager lock whose `repo` is this repo: ... and stop` bullet with no break, so the two form one Markdown list: the lock check, a stop condition on the `lock.sh status` output that keeps a migration from running under a live manager, now renders and reads as the 19th "missing rule costs" entry. At the base it followed a paragraph and was its own list. A model running `/code-factory:upgrade` can read it as a cost description and not as a check to act on, and a migration under a running manager can lose its writes. Direction: separate the lists with a lead-in paragraph. Between the `- `retro-gather.sh`: ...` line (line 70) and the `- A live manager lock ...` line, insert one blank line followed by this exact line:
   "From the `lock.sh status` output, which prints one JSON line per live lock:"
   (true per `scripts/lock.sh:33`, "Prints one JSON line per live lock"). The lock bullet's own text stays unchanged; facts to keep: a live lock whose `repo` is this repo; name its project, mode, and phase; stop; a migration under a running manager can lose its writes; go on only when the owner says it is gone.

## Acceptance criteria

1. `--print` (also with `--with-prs`, `--with-merge`, `--with-run`) prints exactly the rules a normal run on an empty file adds, and a test fails if they differ: pass. `test_allow.py:130` compares printed lines to the normal run's added lines and to the file's `permissions.allow` for five flag sets, after deleting the file each time; `allow.sh:93-96` prints the same `rules` array the write path passes to Python.
2. `--print` writes nothing (no file; an existing file byte-identical, also when every rule is present and the list is non-empty): pass. `test_allow.py:142` (no repo file, no `~/.claude`) and `:150` (bytes equal, more than 30 lines printed). The code exits at `allow.sh:95`, before `mkdir -p` (`:111`) and the Python write.
3. `--print --user` leaves `~/.claude/settings.json` untouched, and a test fails if `--print` writes either file: pass (`test_allow.py:144` rows `--user`, `--user --with-network`; `:157` row `path=user_settings`).
4. Unknown flag still exits 2 with the existing message: pass (`allow.sh:40` unchanged; `test_allow.py:163`; `test_checkout.py:2114` still passes per the implementer's full run).
5. `upgrade.md` reads the rules from `allow.sh --print` and names no base-group script in a "look up" or "needs no flag" list: pass. `upgrade.md:37-48` looks up `allow.sh --with-prs --print` plus the `--with-merge` group when `maxMergeRisk` is set. The skips for `merge-message.sh` and `checks-evidence.sh`, the `question-bot.sh start` note, and the "plain `allow.sh`" example name a script only inside a condition or note. Checked against the script: both are in `rules=(...)` (`allow.sh:54-55`), `merge.sh` is only in the `--with-merge` group (`:92`), and `pr.sh`/`push.sh`/`rebase.sh` are only in `--with-prs` (`:90`). The flag mapping matches `allow.sh` and `manage.md:46-48`.
6. `init.md` and the `allow.sh` header enumerate no base-group script: pass (`init.md:176`; `allow.sh:5-7`). I read every other base-group statement: `manage.md:47` ("none for the base group"), `retro.md:29,64` (base rule for `retro-gather.sh` and `drive-cost.py`, both in `rules=(...)`). All agree. `docs/guide.md:135,137` list called scripts, not the group.
7. Cost sentences one entry per line: pass (`upgrade.md:52-70`). All 18 base entries survive with their content. The defect in finding 1 is the list's boundary, not its entries.
8. Pre-existing tests keep their assertions except the removed header-wording ones; acceptance, unit, lint pass: pass. The diff removes only the four header assertions the ticket names; the rule-presence assertions stay (`test_merge_message.py:416-418`, `test_checks_evidence.py:199-201`, `test_upgrade_plan.py:178-183`, checkout rule tests). No other test splits on `Always allowed:` (grep of `tests/`). I ran `commands.lint` (rc 0, shellcheck ran). For acceptance (918 OK) and unit (113 OK) I relied on the implementer's record.
9. No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Rules agree across agents: holds. Every statement of the base group and the flag mapping agrees with `rules=(...)` (criteria 5 and 6).
- Merging stays gated: holds. No `gh pr create/ready/merge` was added, and no group's rule changed.
- Plugin paths stay portable: holds. No absolute path was added to `commands/`; the printed command still uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades are never skipped: not touched. No REPO.md field or state format changed.

## Spec checklist

Contracts and Key surfaces: no named surface changed. Scope: the ticket's Out of scope items (`.gitattributes` union, group membership, an allow rule for `--print`) are absent. No invented constants. Naming: `print` states intent. Engine invariants: as above.

## Chore check

No pre-existing assertion changed beyond the ticket's rule, and no existing message changed. `allow.sh` without `--print` is unchanged. The one owner-visible shift is the one the ticket prescribes (note 1).

## Mutation record

I ran `mutation-items.sh` on `origin/main..HEAD`: 17 items, all in `test_allow.py`, checked against `ENG-183-implementer-3.md` Mutation checks. Every assertion and row item has a row whose failing line is its own. The two test-level items `:142` and `:150` have no row naming them by line (note 2).

## Bot reconciliation

`REPO.md` has no `reviewBot` block; skipped.

## Non-blocking notes

1. `upgrade.md:37`: the Permissions check now looks up every base rule. That newly includes `graph.sh`, `locate.sh`, `ci-wait.sh`, `pr-comments.sh`, `serve.sh stop/status`, `lock.sh`, `checkout.sh`, `state-version.sh`, `upgrade-plan.sh`, `tree-record.sh`, `mutation-items.sh`, `ticket-lint.py`, `control.py`, and the state-dir Read/Write/Edit rules. The ticket's Scope prescribes this, and the fix command stays plain `allow.sh`. `upgrade.md:42` "Name every rule listed in neither file, by script" does not fit the Read/Write/Edit rules, which name no script; a later wording pass could say "by script, or as the rule for a non-script entry".
2. The implementer's table covers tests `:142` and `:150` only through their rows and assertions ("144 row, 146", "157 row, 159"), whose failing lines are inside those tests. Substantively covered; a later record should name the test line too, as the `:130` row does.
3. `test_allow.py:148` checks only that the user-level `.claude` dir is not created. The repo-side `.claude` already exists in the fixture (it holds the state dir), so a repo-side `mkdir -p` could not be seen. That is harmless, since `mkdir -p` on an existing dir is a no-op.

## Coverage

Reviewed: `scripts/allow.sh`, `commands/upgrade.md`, `commands/init.md`, `tests/acceptance/test_allow.py`, `test_checkout.py`, `test_checks_evidence.py`, `test_merge_message.py`, `test_upgrade_plan.py`. Compared against `tests/acceptance/fixture.py`, `scripts/locate.sh`, `scripts/lock.sh` header, `commands/manage.md:21-50`, and `agents/retro.md:29,64`. Also grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `tests/`.

- REPO.md Review checklist: Every diff (no REPO.md field change; `${CLAUDE_PLUGIN_ROOT}` kept; rule consistency checked), Engine prompts (the new `--print` step runs in owner-run `/code-factory:upgrade` only, and no headless reader of the Permissions check exists), and Scripts (usage header matches the parsing; exit codes unchanged; no git or destructive step added).
- No UI; the UI inspection does not apply. LSP was not used (bash and markdown).

## Required fixes

- [ ] commands/upgrade.md:71 - (text) Between the `- `retro-gather.sh`: ...` line and the `- A live manager lock whose `repo` is this repo: ...` line, insert one blank line followed by this exact line: "From the `lock.sh status` output, which prints one JSON line per live lock:" Leave the lock bullet's text unchanged.

## Verdict
verdict: REQUEST_CHANGES
tip: 65d0357c910db92936e641b68287e1585eaa3994
text-only: yes
