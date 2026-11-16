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
FACTORY_DIR=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")
bash "${CLAUDE_PLUGIN_ROOT}/scripts/state-version.sh" "$FACTORY_DIR"
bash "${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh" status
```

- Exit 2 (no `REPO.md`): point the user at `/code-factory:init` and stop.
- Exit 0: say the state is current (`stateVersion` n), do the permissions check below, and stop.

**Permissions check** (every run, also when the state is current): when `REPO.md`
`autoMerge.maxMergeRisk` is set, look up each rule independently across `<code repo>/.claude/settings.local.json`
and `~/.claude/settings.json`: a `gh pr merge` rule, and a rule for `checks-evidence.sh` (any
`permissions.allow` entry containing `checks-evidence.sh`; the path is not matched). When either is
listed in neither file, print the command that adds them, for the owner to run in a normal shell or with `! `:
`bash "${CLAUDE_PLUGIN_ROOT}/scripts/allow.sh" --with-prs --with-merge [--user] "$(git rev-parse --show-toplevel)"`
(init.md Permissions explains the scope and flags). The `checks-evidence.sh` half fires whatever
`requireChecks` is, since `allow.sh` is idempotent and re-running it is harmless. Without the merge rule
every auto-merge in a drive pass is denied; without the `checks-evidence.sh` rule the auto-merge's
checks-evidence call is denied.
- A live manager lock whose `repo` is this repo: name its project, mode, and phase, and stop; a
  migration under a running manager can lose its writes. Go on only when the owner says it is gone.

## 2. Migrate

Run the pending migrations in the printed order, one at a time:

- `.sh`: `bash <file> "$FACTORY_DIR"`. Show its output. Exit 3 with a `normal-shell:` line means
  the sandbox blocks it: stop, show the printed command for the owner to run once from a shell
  outside Claude Code (a `!` command runs in the same sandbox), and say to run
  `/code-factory:upgrade` again afterwards, which goes on from the next migration. Any other nonzero
  exit stops the upgrade: report the migration, the error, and the version reached.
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
`migrations/`, numbered one above the last: `NNN-<slug>.sh` taking the state dir as `$1`, or
`NNN-<slug>.md` with instructions for this command. Within its first five lines it says
`required: yes` when the manager cannot work correctly without it, else `required: no`. Next to it,
also within the first five lines, it says `unattended: yes` when it can run with no owner present (it
asks the owner nothing and needs no normal shell beyond its own `normal-shell:` exit 3), else
`unattended: no`; a manager pass's auto-upgrade stops before an `unattended: no` migration
(`${CLAUDE_PLUGIN_ROOT}/scripts/upgrade-plan.sh` applies this rule). A missing
`unattended:` line means safe to run unattended, so a `.sh` step that needs a normal shell stops
itself with exit 3 and a `normal-shell:` line. It must be
idempotent, and must keep every value the owner set. Bump `stateVersion` in `templates/REPO.md` to
the new number in the same commit.
