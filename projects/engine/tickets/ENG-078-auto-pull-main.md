# ENG-078: Pull the main checkout automatically after a plugin merge

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 110 (new scripts/pull-main.sh about 60, scripts/allow.sh rule and header, manage.md step 0.2 prose, init.md and upgrade.md permission text)
- **Depends on**: none
- **On merge**: REPO.md Conventions not captured in styleSources: rewrite the plugin-main-checkout bullet to say reconcile runs `pull-main.sh` and files a handoff only when it skips or `bot/` changed
- **Source**: BACKLOG.md "Automate the 'pull main' handoff" (owner asked in Q76)

## Context

The plugin loads from the code repo's main checkout, so after reconcile records a merge that changed a plugin directory the owner must `git pull --ff-only` there; today the manager files a handoff for it. That rule lives only in this repo's REPO.md Conventions bullet ("The plugin runs from this repo's main checkout ..."): it files the handoff when the merge changed a plugin directory and the main checkout's HEAD is not the new base tip. No prose in `commands/`, `agents/`, `pipelines/`, or `references/` describes the pull handoff today (searched for `pull --ff-only` and "pull main" at origin/main 5b13349), so the manage.md text this ticket adds is new.

The owner asked for the pull to happen automatically when it is safe. It changes no behavior the owner sees in the factory's gates; it removes a manual step. The rule is one only this repo's REPO.md carries (the only repo whose plugin runs from its own main checkout), so the manager prose stays conditional on that convention.

`tests/acceptance/test_allow_coverage.py` (`test_every_prompt_call_is_allowed_or_exempt`) scans every `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` call in `commands/`, `agents/`, `pipelines/`, and `references/` and fails when no rule printed by `allow.sh` covers it, or when `timeout`, `env`, or a `VAR=` assignment precedes the interpreter. `tests/acceptance/test_checks_evidence.py` (`test_allow_header_names_checks_evidence_among_always_allowed_scripts`) reads the `allow.sh` header's "Always allowed:" list, so the repo treats that list as maintained.

## Scope

- New `scripts/pull-main.sh <path in code repo> <baseBranch>`, modeled on `scripts/push.sh` and `scripts/code-repo.sh` (usage header, `set -euo pipefail`). `<path in code repo>` is any path `code-repo.sh` accepts (the code repo, a checkout, or the factory state dir); the script resolves the main checkout with `code-repo.sh`, then pulls only when every guard holds:
  - HEAD is on `<baseBranch>` (not another branch, not detached);
  - no tracked change, staged or unstaged, and no merge, rebase, cherry-pick, or bisect in progress. Decision: untracked files (`.claude/`, swap files, `tsconfig.json`) do not count as dirty, since the owner's main checkout always has some and a fast-forward never touches them; git itself refuses a fast-forward that would overwrite an untracked file, and that refusal is a skip;
  - the update is a fast-forward (`git pull --ff-only` semantics; never a merge commit, rebase, reset, or stash; never touches another branch or the working tree on a skip).
- Output is one line on stdout whose first word is a stable status word: `pulled` (the line names the old and new tip), `current` (already at origin's tip), or `skipped` (the line names the reason). Each skip reason is a distinct category the usage header lists (wrong branch, detached HEAD, tracked changes, operation in progress, not fast-forwardable, fetch or pull failed); the wording after the status word is the implementer's. A skip is exit 0 so the manager can read it; usage errors and an unresolvable checkout exit non-zero.
- `commands/manage.md` `run` step 0 (Reconcile), item 2 (**Merges**), new text. Drive's reconcile (Mode: drive, Open-PR pass, "Reconcile" and "Merged") runs `run` step 0 as written, so it needs no separate edit unless the implementer finds prose there that restates the rule. The new text says: where the repo's REPO.md Conventions say the plugin runs from the main checkout, after recording the merges, when any PR merged this pass changed a plugin directory, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" "$FACTORY_DIR" <baseBranch>` (written in a form `test_allow_coverage.py` accepts: `bash` first, no `timeout`, `env`, or `VAR=` prefix). The script runs in place of the Conventions bullet's "HEAD is not the new base tip" test: `current` means nothing to do and no handoff; `pulled` means no handoff unless `bot/` changed; `skipped` files (or extends) the single open handoff, which quotes the skip reason and asks the owner to pull. A `bot/` change still files or extends that handoff to restart the bot, naming it.
- `scripts/allow.sh`: add `Bash(bash $scripts/pull-main.sh *)` to the base rule list, and add `pull-main` to the header's "Always allowed:" list.
- `commands/init.md` Permissions, the "base, always:" bullet: it names the base scripts and becomes incomplete; add the new script.
- `commands/upgrade.md` Permissions check, statements that become untrue once the rule exists:
  - the "Always look up ..." list of scripts: add `pull-main.sh` (looked up like `next.sh`);
  - "the other five still run": reword so no count of looked-up rules remains;
  - the flag sentence "none for `next.sh`, `fold-knowledge.sh`, ...": add `pull-main.sh` to the no-flag scripts;
  - "What each missing rule costs": add that without the `pull-main.sh` rule the reconcile's pull call is denied.
- `tests/acceptance/test_pull_main.py` on `fixture.py` (`ScratchCase`, bare origin): the cases in the criteria, guard cases as rows of one parametrized table. If the existing `test_base_rules_cover_the_prompt_scripts_and_push_needs_with_prs` in `test_allow_coverage.py` is extended with a `pull-main.sh` call, its other assertions stay as they are.
- `CHANGELOG.md` `## Unreleased` entry.

**Out of scope:** restarting the bot; reloading prompts already loaded by the running manager; pulling when the owner works on a branch; changing REPO.md field formats (no migration).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] On a clean main checkout on the base branch that is behind origin, the script fast-forwards it and prints a line starting with `pulled` that names the old and new tip; the checkout's HEAD equals origin's tip afterward. (respec 1)
- [ ] A checkout already at origin's tip prints a line starting with `current` and changes nothing. (respec 1)
- [ ] Each of these skips with a line starting with `skipped` that names its reason category, exit 0, and leaves HEAD, index, and working tree byte-identical to before: another branch checked out; detached HEAD; a modified tracked file; a staged change; local commits on main that diverge from origin (not fast-forwardable); a merge in progress; a rebase in progress; a cherry-pick in progress; a bisect in progress. The test asserts the status word and the reason category, not the full text; a row fails if its guard is removed. (respec 1)
- [ ] Untracked files in the main checkout do not block the pull; an untracked file the incoming commit would overwrite makes it skip without losing the file.
- [ ] The script never creates a merge commit and never changes a branch other than the base branch.
- [ ] Given the script path resolves through `code-repo.sh`, passing the factory state dir (a clone carrying `code-factory.repo`) as `<path in code repo>` acts on the code repo's main checkout, not on the state dir. (respec 1)
- [ ] `manage.md` step 0.2 says: under the plugin-runs-from-main-checkout convention, the script runs whenever a merged PR changed a plugin directory; `current` and `pulled` file no handoff unless `bot/` changed; `skipped` files or extends the single handoff, which names the skip reason. (respec 1)
- [ ] `tests/acceptance/test_allow_coverage.py` passes with manage.md calling `pull-main.sh` (no `timeout`, `env`, or variable-assignment prefix), and a plain `allow.sh` run, with no flags, prints the `pull-main.sh` rule. (respec 1)
- [ ] The `allow.sh` header's "Always allowed:" list, init.md's "base, always:" bullet, and upgrade.md's Permissions check (lookup list, no-flag sentence, missing-rule cost sentence) name `pull-main.sh`, and upgrade.md's Permissions check states no count of looked-up rules. Pre-existing allow.sh and checks-evidence tests keep their assertions. (respec 1)
- [ ] `bash -n` and `shellcheck -S warning` pass on the new script; `commands.acceptance` passes.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-16

- Underspecified: the docs that list base allow rules (allow.sh header, init.md, three upgrade.md sentences), the allow-coverage test the new manage.md call must pass, the output line shape, the arg manage passes, and when the script runs relative to the Conventions HEAD test; rebase, cherry-pick, and bisect guards had no test rows.
- Changed: Scope names each stale doc statement and the call form; output starts with `pulled`/`current`/`skipped`; manage passes `$FACTORY_DIR` and runs the script in place of the HEAD test; criteria added for allow coverage, the docs, the state-dir path, and the three guard rows.
- Branch work: none exists for this ticket; nothing to keep or discard.

## Rework 1 - 2026-11-16 (review)

Bounced at tip 787f2aaf; no earlier gate had passed it. Findings from `reports/ENG-078-review-1.md`:

- `scripts/pull-main.sh:36` and `:42`: the operation-in-progress and tracked-changes guards test command output inside `[[ ]]`, which ignores git's exit status, so a failing `git status` lets the pull go ahead.
- `scripts/pull-main.sh:44`: the fetch lacks `--no-auto-maintenance`, which every other code-repo fetch passes; in the read-only sandbox it would fail and every headless reconcile would skip.
- `commands/manage.md:801-807`: no rule for a denied call or a non-zero exit of `pull-main.sh`.

Required fixes:

- [ ] Assign each guard's git output to a variable first so `set -e` stops the script on a git failure, then test the variable; list that non-zero exit in the usage header's exit-status line; add a test row for it. (rework 1)
- [ ] Add `--no-auto-maintenance` to the fetch at `scripts/pull-main.sh:44`. (rework 1)
- [ ] In `commands/manage.md` after the pull-main.sh step, append verbatim: "A denied call or a nonzero exit is handled like `skipped`: the handoff names plain `allow.sh` for a denied call (the rule is in its base group) or quotes the script's message." (rework 1)

## Rework 2 - 2026-11-16 (review, text)

Bounced at tip 3b91b61 (review-2, `reports/ENG-078-review-2.md`); the earlier review passed nothing. Finding: `CHANGELOG.md:9-10` says the reconcile files the pull handoff only when it skips or `bot/` changed, which is stale since Rework 1 (a denied call or nonzero exit also files it).

Required fixes:

- [ ] (text) In `CHANGELOG.md` `## Unreleased`, replace that sentence with, verbatim: "The manager's reconcile runs it, where the plugin runs from the main checkout, when a merged PR changed a plugin directory, and files the pull handoff only when it skips, exits nonzero, or is denied, or when `bot/` changed." (rework 2)
