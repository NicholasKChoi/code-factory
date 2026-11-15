# ENG-005 review 1

- Branch: `eng-005-migration-005-task-clones`, tip `b751917`, diffed against `origin/main` (`git diff origin/main...HEAD`)
- Mode: full review (first review)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

The diff adds no test file. acceptance-test owns `tests/acceptance/test_task_clones_migration.py` (the ticket and design M1.2 say so). Each verdict below rests on reading the code, plus two scratch probe scripts I ran against the branch on `tests/acceptance/fixture.py` (real git, 2.43). The probes are not acceptance tests, and I deleted them afterwards. Test coverage of each criterion is left to acceptance-test.

| Criterion | Verdict | Evidence |
|---|---|---|
| Branch worktree keeps work, becomes a directory-`.git` clone, admin dir gone, one `converted` line | pass | Probe: a local-only commit, a modified tracked file, a staged file (now unstaged, as the design says), and an untracked file all survived. The admin dir was removed and the run printed `converted <path> eng-a`. |
| Clone contents (HEAD, only local branch, no code-repo-only origin refs, no alternates, no upstream) | pass | Probe `for-each-ref`: only `refs/heads/eng-a` and `refs/remotes/origin/main`. `--remove-section branch.<b>` at `scripts/checkout.sh:593`. The clone has no `--shared`, so it has no alternates. |
| Config: repo, checkout=task, no project, origin URL, full fetch, user.* only when set; `locate.sh` works | pass | Probe `config --local --list` matches the design's config table. `set_clone_config` reads `user.*` from the code repo and sets each only when it is non-empty. |
| Origin refs: fetch, with fallback to the code repo's origin refs | pass | `fetch_origin "$p" yes \|\| warn` at `checkout.sh:605`, a best-effort fallback. The implementer's scratch run covered the unreachable case. |
| Walk: nested `debug/<id>` and `a/b/c`, symlinked worktree skipped, root `.tmp-*` skipped, sorted order | pass | Reuses `walk_checkouts`, then `LC_ALL=C sort` at `checkout.sh:651`. The probe converted `feat/x/y`. |
| Detached removed; other repo skipped; broken link or no `gitdir:` line skipped with `cleanup:` | pass | Probe 2 printed `skipped .../oth (other repo)` with no `cleanup:` line, and `skipped .../brk (broken worktree link)` followed by its `cleanup:` line. |
| Branch differs from path: skipped, design's `cleanup:` text, nothing touched | pass | The `cleanup:` text at `checkout.sh:627` matches the design row word for word. `head_branch` is compared with the path relative to `<root>`. Only printing happens on this row. |
| Operation in progress: all five markers, before the detached row | pass | Markers are checked at `checkout.sh:561` before the HEAD read. Probe: a detached worktree with `rebase-merge` was skipped with the design's exact `cleanup:` text. |
| Judging order, and only the four reasons | pass | `classify_legacy` returns in the order broken, other, operation, detached/differs/branch. Only the four reason strings appear in `convert_one`. |
| Skips leave the exit code alone; reruns repeat the skips; a fixed worktree converts | pass | Probe: rc 0 with a skip, and the rerun repeated the same lines. Skip rows only `printf`. |
| Exit 5 handoff names the upgrade and the convert rerun | pass | `die_legacy` at `checkout.sh:162` was already right at the base, so no change was needed. |
| Leftover `.cf-convert.*` removed | pass | Loop at `checkout.sh:583` runs before `mktemp`. |
| Mount check (`\040`, nested, before any change, exit 3) | pass | Probe: `has space/.git` listed as `has\040space/.git` gave exit 3, `normal-shell:` plus the command, and no conversions. The check runs before `load_origin` and the conversion loop. |
| Failure safety (clone/config failure, failed mv restore, earlier conversions stay) | pass | Probe 2 with a stub `mv` that always fails: exit 1 and the `.git` file restored, the later worktree untouched, no `.cf-convert.*` left, and the rerun converted both. The EXIT trap removes `$tmp` when steps 1 or 2 fail. |
| Admin dir removal failure prints `cleanup:` and exits 0 | pass | `remove_admin_dir` at `checkout.sh:572`: `! rm \|\| [[ -e ]]`, which is the right polarity. |
| No origin: exit 1 naming the code repo, nothing changed | pass | `load_origin` runs after the mount check and before any change. |
| Idempotent and quiet; no REPO.md exits 2; local task branches kept | pass | Probe 2: no REPO.md gives rc 2. Nothing deletes code-repo branches. `[[ -d $root ]] \|\| return 0`. |
| `task` after conversion prints `reused`/`updated`; `.git/worktrees` empty | pass | Probe 2: `reused <path> <sha>`, rc 0. |
| Migration and version (`required: yes`, `stateVersion` 5, `worktreeRoot` comment) | pass | `migrations/005-task-clones.sh:2`. The template diff matches item 4 word for word. |
| Migration passes `convert`'s output and exit code through | pass | `exec bash "$scripts/checkout.sh" convert "$1"`. |
| Opt-in detection (graph/lock at any path, `--with-run`, not-opted-in cases) | pass | Python `re.fullmatch` uses the ticket's patterns. Errors exit silently with nothing printed. Probe: an old-path `graph.sh` rule gained the `checkout.sh` rule. |
| `allow.sh` output passed through before `convert`'s lines | pass | Probe: the `added 12 rule(s)` block printed before the `removed`/`skipped` lines. Stdout is not captured. |
| Ordering, and `allow.sh` failure printing `cleanup:` | pass | `cleanup: bash '<allow.sh>' [--with-run ]'<code>'` is built with `${args[*]:+...}`, so `--with-run` appears only when that rule matched. |
| No `gh` call or push | pass | Neither file calls `gh` or `push`. |
| Usage exit 2; stdout carries only contracted lines | pass | Probe 2: no args gives rc 2 with a usage message prefixed `checkout.sh: ` on stderr. Warnings go through `warn`/`die`/`git_q` to stderr. |
| CHANGELOG entry; lint, unit | pass | Lint passes and unit passes (71 run, 18 skipped). I did not run acceptance, which is acceptance-test's job. |
| No INVARIANTS.md regressions | pass | See below. |

## Invariants touched

- **State upgrades are never skipped**: holds. Migration 005 is `required: yes`, and `stateVersion` goes to 5 in `templates/REPO.md` in the same commit. The `state-version.sh` scan picks it up through `head -5 | grep 'required: yes'`.
- **Rules agree across agents**: holds for this diff. The `normal-shell:` and `cleanup:` output shapes match `scripts/migrate-state.sh:18` and `commands/upgrade.md:29-38`. I grepped agents, commands, pipelines, references, and docs: nothing states `stateVersion: 4`, the old `worktreeRoot` comment, or `convert`. Prompt updates belong to ENG-006.
- **Merging stays gated**: holds. No `gh` call.
- **Plugin paths stay portable**: no command or agent file changed.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section is skipped.

## UI inspection

Not run. The diff has no UI, and `commands.preview` is empty.

## Non-blocking notes

1. `scripts/checkout.sh:590`: the `config --replace-all remote.origin.fetch` line is redundant, because `set_clone_config` sets the same refspec two lines later. It does no harm.
2. `scripts/checkout.sh:599`: if restoring the `.git` file itself fails (for example, the worktree dir became read-only between the `rm` and the `mv`), the ERR trap exits 1 with a generic `failed: printf ...` message. The original `gitdir:` line is never printed, so the owner cannot rebuild the file. A `|| die 1 "... original .git was: $orig"` would keep it. This is an edge case and not in the contract.
3. `classify_legacy` judges a worktree `broken` in two cases the design does not list. One is a `gitdir:` that is not `<common>/worktrees/<name>`, which protects the main `.git` from `rm -rf`. The other is a HEAD that is neither a SHA nor `ref: refs/heads/*`. Both are on the safe side and use an allowed reason. The broken row's `cleanup:` text ("move its files out and delete it") reads slightly odd when the gitdir exists.
4. The header sentence "FACTORY_DIR is realpath <PROJECT_DIR>/../.." predates this diff. For `convert`, FACTORY_DIR is the argument itself. This is harmless because the signature line says so.
5. CHANGELOG: "a rerun of `convert` picks it up once fixed" is grouped with "of another repo", which a rerun never converts. The sentence is loose but not false in practice.

## Coverage

- Files reviewed: `scripts/checkout.sh` (whole convert path, plus the refactor of `load_context` and `clone_into_tmp`, which changes no behavior for `task`, `fetch`, or `remove`), `migrations/005-task-clones.sh`, `templates/REPO.md`, `CHANGELOG.md`. Compared against siblings `scripts/migrate-state.sh` (in-place swap, mount check, output lines) and `migrations/001-state-clone.sh` (wrapper shape), and design/M1.md Contracts and Behavior rules for `convert`.
- Probes run: two scratch scripts on the fixture. They covered conversion with every kind of work, a nested branch, a detached worktree mid-rebase, the mount table with `\040`, migration opt-in and a second run, a relative `gitdir:`, other repo, broken link, a stub `mv` that always fails, a rerun, `task` after conversion, and usage and no-REPO.md exits.
- Checklist: Every diff (REPO.md field: migration and bump present; CHANGELOG present), Scripts (usage vs parsing, repo of each git command, no PATH reliance, no staging). Engine prompts, Bot, and Hook sections do not apply.
- Not reviewed: the acceptance test file, which does not exist yet because acceptance-test writes it. I did not run `commands.acceptance` (common.md), so `test_checkout.py` against the extracted `clone_into_tmp` helpers is unconfirmed until acceptance-test runs it.
