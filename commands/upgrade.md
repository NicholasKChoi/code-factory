---
description: Bring this repo's code-factory state up to the installed plugin version - run each pending migration (state dir layout, new REPO.md fields, format changes), then commit the state.
---

# code-factory: upgrade

Updating the plugin (`/plugin update`, or `git pull` in a local clone) changes the engine. This
command brings one repo's state dir up to it. Run it from the code repo's main checkout or any
worktree, in an interactive session: migrations may ask the owner, and one may need a normal shell.
With `REPO.md` `upgrade.auto` true, a manager pass that holds its project's lock runs steps 2 and 3
itself for the migrations that can run unattended (manage.md Load state), so this command then finds
nothing pending. It is left to the owner when `upgrade.auto` is false or missing, when another
project's manager on this repo holds its lock, and from the first migration that stops the
auto-upgrade (`unattended: no`, an exit 3 with `normal-shell:`, or another failure); a drive pass
files a handoff item for it (manage.md Mode: `drive`, Handoffs).

## 1. Check

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"
```

`FACTORY_DIR` is the path it prints. Then, each as its own call with the path written in:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.py" "$FACTORY_DIR"
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lock.py" status
```

- Exit 2 (no `REPO.md`): point the user at `/code-factory:init` and stop.
- Exit 3 (too old for this plugin): show its message, which names the plugin commit to upgrade from first, and stop.
- Exit 0: say the state is current (`stateVersion` n), do the permissions check below, and stop.

**Permissions check** (every run, also when the state is current): look up each rule independently
across `<code repo>/.claude/settings.local.json` and `~/.claude/settings.json`; a rule counts only when it is the
current rule: the exact `permissions.allow` entry `allow.py` would write for the script now in the
checked rule's form (`python3` or `bash`), with the current `${CLAUDE_PLUGIN_ROOT}` resolved. An entry for the same script name under another path (an older
install or plugin location) is reported missing. Look up every rule `allow.py --with-prs --print` prints (the base group and the `--with-prs` group; a
`python3` rule for each script, and a `bash` rule while its `.sh` exists), plus
the `--with-merge` group's when `REPO.md` `autoMerge.maxMergeRisk` is set. With `maxMergeRisk` empty, skip
the `merge-message` lookups, and skip the `checks-evidence` ones too unless `babysit` is true (babysit's
drive-pass CI wait calls it). `question-bot`'s current rules are its `start` entries; an entry for
`question-bot stop` or any other subcommand does not count, since only `start` is allowed.
Name every rule listed in neither file, by script, then print one
command for all of them, for the owner to run in a normal shell or with `! `:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/allow.py" [--with-prs] [--with-merge] [--user] "$(git rev-parse --show-toplevel)"`
The flags are the union of what the missing rules need, each at most once: none for a base-group rule
(`allow.py` grants it without a flag); `--with-prs` for a rule in the `--with-prs` group; `--with-prs --with-merge` for a rule in the
`--with-merge` group. So a gap of
only `checks-evidence` or `merge-message` rules prints plain `allow.py`.
`[--user]` stays as shown (init.md Permissions explains the scope and flags and recommends
`--with-prs`). `push.py` is the broad rule: it passes any argument to `git push`, so it can force-push
or delete a branch; `rebase.py` (run by `rebases.py`) force-pushes the open PRs of a stack and a standalone or milestone PR that fell behind the base; the owner can decline both by omitting `--with-prs`. The `checks-evidence.py` lookup
fires whatever `requireChecks` is, since `allow.py` is idempotent and re-running it is harmless.
What each missing rule costs, one entry per line:
- `merge.py`: every auto-merge in a drive pass is denied, and so is the base merge that gives a checks-failed PR a new head.
- `checks-evidence.py`: the auto-merge's checks-evidence call and babysit's drive-pass CI wait are denied.
- `merge-message.py`: the auto-merge's preparation call is denied.
- `next.py`, `fold-knowledge.py`, `discovery.py`, or `question-bot.py start`: the drive pass's call to that script is denied.
- `decided.py`: the research agent's call is denied and its board items carry no `Decided so far` lines.
- `simplify-proof.py`: the batch gate's proof-check call is denied.
- `gate.py`: every batch gate call is denied, so the pass stops each gate with an `issue:` line and opens no PR.
- `batch.py`: the batch gate's `order` and `members` calls are denied, so the gate cannot decide membership and the pass stops that gate with an `issue:` line.
- `batch-risk.py`: the batch gate's risk call is denied and the gate treats every member as `high` (manage.md Batch gate).
- `push.py`: the push of a task branch is denied.
- `pr.py`: tech-lead cannot open a PR or set its body.
- `rebase.py` or `rebases.py`: the manager's stack rebase and its rebase of a standalone or milestone PR behind the base are denied.
- `stale-body.py`: every stale-body check is denied.
- `pull-main.py`: the reconcile's pull call is denied.
- `pass-context.py`: every context-cap check in a drive pass is denied, so the pass logs an `issue:` and runs past the cap.
- `code-repo.py`: the nested call in the `ticket-lint.py --spec` lint of spec-gate, the ticket agent, and manage.md's low-risk spec check is denied in a drive pass.
- `verdict.py`: every gate agent's verdict check is denied in a drive pass.
- `babysit.py`: every babysitting step is denied in a drive pass, so no PR is babysat and CI failures reach the owner through GitHub.
- `open-pr.py`: every open-PR pass and Mode `merge` Auto-merge walk is denied in a drive pass, so no open PR is auto-merged there.
- `babysit-start.py`: the babysitting start after an update push or FIXED push that rebased PRs above it, and after a `direct` Rebases run, is denied, so nothing starts there.
- `drive-cost.py`: an interactive retro's cost call stops for the owner's approval.
- `run-pass.py`: an interactive call of the pass driver stops for the owner's approval.
- `retro-gather.py`: the retro agent's `gather` call and the retro pipeline's `record` call each stop for the owner's approval.
- `ticket-deps.py`: the standalone and docs ticket stage's dependency call is denied in a drive pass, so a new ticket gets no `Depends on` from files other open tasks touch.
- `driver-handoff.py`: the manager's Driver handoff calls are denied in a drive pass, so the handoff file stays and every later driver pass falls back to a session.
- `link.py`: the call that builds a board item's URL is denied in a drive pass, so the item carries no link.

From the `lock.py status` output, which prints one JSON line per live lock:
- A live manager lock whose `repo` is this repo: name its project, mode, and phase, and stop; a
  migration under a running manager can lose its writes. Go on only when the owner says it is gone.

## 2. Migrate

Run the pending migrations in the printed order, one at a time:

- `.py`: `python3 <file> "$FACTORY_DIR"`. Show its output. Exit 3 with `normal-shell:` lines means
  the sandbox blocks it: stop, show each printed command for the owner to run once from a shell outside Claude Code (a `!` command runs
  in the same sandbox), and say to run `/code-factory:upgrade` again afterwards, which goes on from
  the next migration. Any other nonzero exit stops the upgrade: report the migration, the error, and
  the version reached.
- `.md`: follow its instructions on the state dir. They are idempotent: skip any part already done.

After each one succeeds, set `stateVersion` in `$FACTORY_DIR/REPO.md` to its number (add the line
after `stateBranch` when missing), so a failure later resumes from there.

Collect every `cleanup:` line a migration prints: commands the sandbox cannot run.

## 3. Commit

```bash
git -C "$FACTORY_DIR" status --short
git -C "$FACTORY_DIR" add -A && git -C "$FACTORY_DIR" commit -m "code-factory: upgrade state to v<n>"
```

Push when `REPO.md` `pushState` is true. Report the version reached, one line per migration applied,
and the cleanup commands for the user to run from a shell outside Claude Code.

## Writing a migration

For maintainers of the plugin. Each change that existing state must follow (a `REPO.md` field added,
renamed, or reshaped; a file format change; a state dir layout change) ships with one file in
`migrations/`, numbered one above the last: `NNN-<slug>.py` taking the state dir
as its one argument, or `NNN-<slug>.md` with instructions for this command, never `.sh`. Migrations 001 to 019 were
removed: `scripts/state-version.py` stops a state older than 019 with exit 3. A `.py` file starts with
`#!/usr/bin/env python3` and puts its `required:` and `unattended:` lines below it as `#` comment
lines, still within the first five lines. Within its first five lines it says
`required: yes` when the manager cannot work correctly without it, else `required: no`. Next to it,
also within the first five lines, it says `unattended: yes` when it can run with no owner present (it
asks the owner nothing and needs no normal shell beyond its own `normal-shell:` exit 3), else
`unattended: no`; a manager pass's auto-upgrade stops before an `unattended: no` migration
(`${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.py` applies this rule). A missing
`unattended:` line means safe to run unattended, so a `.py` step that needs a normal shell
stops itself with exit 3 and a `normal-shell:` line. It must be
idempotent, and must keep every value the owner set. A migration that rewrites a file the question bot
also writes (a `QUESTIONS.md` board) holds `${CLAUDE_PLUGIN_ROOT}/bot/board.py` `locked()` on that file
from before its read until after its replace, and exits non-zero, leaving the file unchanged, when the
lock cannot be taken. Bump `stateVersion` in `templates/REPO.md` to
the new number in the same commit. CI runs `scripts/migration-check.py`, which fails when two
migrations share a number, a migration is numbered below 020 (where numbering starts), a number is
missing, the highest number differs from `stateVersion`, or a migration is a `.sh`. A
PR that loses the race for a number renumbers its migration and its `stateVersion` bump.
