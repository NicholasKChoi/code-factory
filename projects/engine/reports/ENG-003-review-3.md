# ENG-003 review 3

- Branch: eng-003-checkout-sh-task-fetch-remove, tip e0b5570760547bd7f46d1b4ce49d07b8d05c7229
- Base: main 118c181. Full review after Rework 2 (previous tip 9440f9b).
- Verdict: **REQUEST CHANGES**

All four Rework 2 sites now fail closed, and so does the `guard_untracked` subshell issue the
implementer found. I reproduced the cherry and status cases myself. Following the caller's
instruction, I swept the whole script for the same class of defect: a failing read treated as "safe"
before a destructive step. One site remains. In `remove`, the checkout walk ignores a failing
`find`, so `rm -rf` runs on a plain dir that holds a checkout. It is not a git call, but it is the
same defect on the other destructive path, and the walk is the helper that `clean` and `convert`
reuse. I reproduced it, and the exact fix below passes on a patched copy of the script.

## Blocking findings

1. `scripts/checkout.sh:143-144` and `:476`. **error-handling.** `remove` on a plain dir deletes
   files when the checkout walk cannot list a subdirectory.
   - **What happens.** `walk_checkouts` reads `find ... -print0 | sort -z` through a process
     substitution and never checks its exit status. When `find` cannot read a directory, the walk
     lists nothing for it. The caller, `[[ -z $(walk_checkouts "$path" | head -1) ]]`, takes the
     empty output as "no checkouts" and runs `rm -rf`.
   - **Reproduced on the ENG-001 fixture** (scratch probe `walk.py`; no test file run):
     1. `task p/sub/eng-1 origin/main` creates a task checkout two levels down.
     2. Add `p/notes.txt`, then `chmod 300` (and, as a second case, `000`) `p/sub`.
     3. `remove p` exits 1. Stderr has a raw unprefixed `find: ... Permission denied` line, then
        `could not remove`. `p/notes.txt` is deleted. The checkout survives only because `rm`
        fails on the same directory.
     4. Control: with `chmod 500` the walk succeeds, and the run exits 2 `holds checkouts` with
        everything kept.
   - **Why it matters.**
     - The ticket says a plain dir holding a checkout is "exit 2 with the path and its contents
       left intact". Instead, files are deleted and the exit is 1.
     - This is a swallowed error on a write path (`rm -rf`).
     - `clean` and `convert` reuse this walk in later tickets, and a later caller may not be saved
       by `rm` failing.
     - The unprefixed `find:` line also breaks the stderr-prefix criterion.
   - **Direction.** Use the same `mapfile` + `wait $!` pattern this tip already uses at `:263-264`,
     and make the caller check the walk's status. I applied this exact change to a copy of the
     script:
     - At `:142-144`, replace the `local -a entries=()` / `while ... done < <(find ...)` lines with:
       ```bash
       local -a entries=()
       mapfile -d '' -t entries < <(find "$dir" -mindepth 1 -maxdepth 1 -print0 2>/dev/null | LC_ALL=C sort -z)
       wait $! || die 1 "cannot list $dir"
       ```
       `pipefail` is inherited by the subshell, so a failing `find` fails the substitution.
     - At `:476`, replace the line with:
       ```bash
       found=$(walk_checkouts "$path") || exit 1
       [[ -z $found ]] || die 2 "$path holds checkouts"
       ```
       Add `found` to the `local` line at `:463`. Use `exit 1`, not `die`, because the `die` inside
       the walk's subshell already printed the prefixed message.
     - **Result on the patched copy:**
       - Modes `300` and `000` exit 1 with only `checkout.sh: cannot list <root>/p/sub`, and
         `notes.txt` and the checkout are kept.
       - Mode `500` still exits 2 `holds checkouts`.
       - A plain dir holding only a file and an empty subdir still prints `removed` and exits 0.
       - `remove d` with a checkout at `d/e1` still exits 2.
   - **Verification case** (implementer's `.verify`, then acceptance):
     - Layout: a task checkout at `p/sub/eng-1` and a file `p/notes.txt`, with `p/sub` at mode
       `000`. Restore the mode in cleanup.
     - Precondition: with `p/sub` at `755`, `remove p` exits 2.
     - At the tip: exit 1, and `notes.txt` is gone.
     - After the fix: exit 1, stderr has `cannot list`, and `notes.txt` and `p/sub/eng-1/.git` are
       both present.
     - The test fails again if `wait $! || die` is dropped, or if `:476` goes back to reading the
       walk's output without checking its status.

## Sweep: failing reads before a destructive step

These are every read the script makes before `reset --hard`, `merge --ff-only`, `checkout`, a forced
ref update, or `rm -rf`. Probes marked "probe" were run with a `git` wrapper first on PATH that fails
only the named subcommand (scratch `probe.py`).

| site | on failure | verdict |
|---|---|---|
| `:301` `git cherry` | `die 1` | holds. Probe: exit 1, HEAD stays at L, `l.txt` kept (the control run exits 4) |
| `:255` `is_dirty` `git status` | `die 1` | holds. Probe: exit 1, `a.txt` keeps `dirty edit` (the control run exits 4) |
| `:263-264` `git diff -z` via `wait $!` | `die 1` | holds. I checked that `wait $!` returns the process substitution's status on bash 5.2, also after it has exited |
| `:276` `ls-files --others` | `die 1` | holds (implementer mutation `0 != 1`) |
| `:270` `ls-files` of a tracked prefix | empty output counts as a hit, so exit 4 | fails closed |
| `:311` `guard_untracked` calls `untracked_hit` in the same shell | `die` exits the script | holds. This is the extra fix the implementer made; in the old `$(...)` form the failure read as "no hit" |
| `:294`, `:297` `merge-base --is-ancestor` | an error reads as "not an ancestor", which leads only to the cherry gate | fails closed. Probe: merge-base failing gives exit 4; merge-base and cherry both failing gives exit 1 |
| `:292` remote `sha_of` | `return 0`, action `none`, no move | fails closed |
| `:321` local `sha_of` | `die 1` | fails closed. Probe: rev-parse failing gives exit 1 and the edit is kept |
| `:319` `symbolic-ref` | `head_ref` is empty, so the dirty and untracked guards run as for a branch switch | fails closed. Probe: exit 4 |
| `:320` HEAD `sha_of` | skips `guard_untracked` for the branch switch, and git's own `checkout` refuses | fails closed, but exits 1 instead of 4 (note 1). Probe: the untracked `n.txt` is kept |
| `:100-101` `kind_of` `config --local` | the clone reads as untagged: `task` exits 1, `remove` and `fetch` exit 2 | fails closed. Probe: `config` failing gives exit 1 `not a task checkout`, and nothing changes |
| `:447` `fetch` HEAD `symbolic-ref` | the listed-HEAD check is skipped, but git refuses a fetch into the checked-out branch | fails closed (exit 1, not 2) |
| `:230` `branch_source` `sha_of` on a task source | falls through to `origin/<b>` | wrong source, but not lost work (note 2) |
| `:143-144` walk `find` | treated as "no checkouts" | **fails open: finding 1** |
| `:198`, `:206-215`, `:249`, `:396-403` writes in `git_q` or in a pipeline | ERR trap (with `-E`, including inside `$(...)`), exit 1 | holds; none of these runs in a conditional context |

## Spec gaps

None new. Carried from reviews 1 and 2: design/M1.md's `remove` table has no row for a path inside a
checkout. The script exits 2 with `inside checkout <ancestor>`, the same as `task`. The design owner
should add the row.

## Rework 2 fixes

| required fix | verdict | evidence |
|---|---|---|
| `die 1` at `:292` (cherry), `:253` (`is_dirty`), `:269` (ls-files), `:273` (diff) | landed | now at `:301`, `:255`, `:276`, `:263-264`; sweep table above |
| three verification cases with mutation checks | landed (5 cases), per implementer report 3 | mutation table: each break fails its case with `0 != 1`. I did not re-run `.verify` |
| lint, unit, acceptance re-run | landed | I re-ran `commands.lint` (pass) and `commands.unit` (67 OK, 18 skipped). Acceptance (27 OK) is from the implementer's report |

## Acceptance criteria

I judged these by reading the code at the tip and by fixture probes. I did not run
`commands.acceptance` or any test file. `tests/acceptance/test_checkout.py` does not exist yet
(acceptance-test writes it), so every "a test fails if" clause stays unverified until it lands.

| criterion | verdict | evidence |
|---|---|---|
| create from both base forms, `created` line, no tmp left, no upstream, `a/b/c` | pass | `cmd_task` `:386-406` |
| tmp named `.tmp-<slug>@<leaf>-XXXXXX`; slug with `@` exits 2 | pass | `make_tmp` `:178`; `load_context` `:71` |
| clone config table, no alternates, local branches, origin refs | pass | `clone_into_tmp` `:204-221` |
| no `.git/worktrees`; code repo refs and config unchanged | pass | only reads on `$code` |
| source order | pass | `:379`, `:388-392` |
| exit 3 with no base or an unresolved base; a repeat is unchanged | pass | `resolve_base` runs before reconcile and before the move |
| repeat `reused`; branch switch on a clean tree; exit 4 when dirty | pass; a failing `git status` now exits 1 | `reconcile` `:317-335`, `is_dirty` `:253-257` |
| reconcile: ff, reset when cherry has no `+`, exit 4 with count | pass; a failing cherry now exits 1 | `decide_reconcile` `:288-307` |
| dirty and untracked rules | pass | `:259-284`, `:309-314` |
| bare-name base fetched (forced) on every call | pass | `fetch_base` `:348-353`, `:394`, `:427`/`:429` |
| origin fetch fails: `warn:`, fallback refs, exit 0 | pass | `fetch_origin` `:193-200` |
| failure mid-create and the race (empty dir, non-empty dir, file) | pass | `move_into_place` `:182-190` |
| `task` refusals at an existing path | pass | `check_task_target` `:355-366` |
| `task debug/x` inside a checkout exits 2 before any fetch | pass | `refuse_inside_checkout` `:359` |
| names, base equal to branch, nested branch, missing REPO.md, no origin | pass | `:372-376`, `:464`, `:72`, `:81` |
| `worktreeRoot` honored, `""`, trailing comment | pass | `:73-77` |
| `fetch` writes, order, repeat, rewritten source, HEAD and tree unchanged | pass | `cmd_fetch` `:434-458` |
| `fetch` exit 2 and exit 3 partway | pass | `:440-450`, `:454` |
| `remove` of a task checkout, another project's scratch, an absent path, a failed `rm` | pass | `:467-482` |
| parent cleanup | pass | `cleanup_parents` `:157-164` |
| `remove` refusals and the walk | **fail on the failure path** (finding 1); pass on the normal path | `:475-477`, `walk_checkouts` `:140-154` |
| `locate.sh` and `run.sh` from a clone | pass | `code-factory.repo` set at `:213` |
| usage errors and the stderr prefix | pass, except the raw `find:` line in finding 1 | `:43`, `:50-57` |
| `allow.sh` rule and header; `code-repo.sh` header only | pass | the diff is unchanged since review 2 |
| no `gh` call, no push | pass | none in the script |
| CHANGELOG; lint, unit, acceptance pass | pass (I ran lint and unit) | |
| non-directory at the task path or an ancestor | pass | `:357-358` |
| source checkout kinds fall through to origin | pass | `branch_source` `:227-239` |
| legacy worktree as a source exits 5 before any change | pass | `:451`, `:360` |
| exit 5 message names both remedies | pass | `die_legacy` `:136` |
| `task <x> main` as a bare-name base | pass | only `origin/*` takes the origin form |
| `origin/<y>` base never looked up as a task branch | pass | `resolve_base` `:340-341` |
| No INVARIANTS.md regressions | pass | below |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. No `gh` call and no push.
- **Rules agree across agents:** holds. No prompt changed, the header's exit-1 line already covers
  "git or filesystem failure", and the `allow.sh` header matches its rules.
- **State upgrades are never skipped:** holds. No REPO.md field, template, or state format changed.
- **No owner answer is lost; Plugin paths stay portable:** their paths are not touched.

## Contract, scope, checklist

- **Key surfaces:** none changed.
- **Out of scope:** respected.
- **Open questions:** none answered with an invented constant.
- **Pre-existing tests edited:** none, and the branch adds no test files.
- **REPO.md "Every diff" checklist:** no field change, and `## Unreleased` has the entry.
- **REPO.md "Scripts" checklist:**
  - The header matches the dispatch.
  - Git calls on a path that may not be a repo use `--git-dir`, or run only after the path is
    known to be a clone.
  - Nothing depends on the login shell.
  - The script stages nothing.

## Doc claims

- **`untracked_hit` comment** (`:259-260`, "Sets hit to ... Runs in the caller's shell so a failed
  git read exits instead of reading as no hit"): true. It assigns `hit` and is called without
  `$(...)` at `:311`.
- **CHANGELOG** ("refuses (exit 4) when that would lose uncommitted work, an untracked file, or
  local-only commits"): true. A git failure now exits 1, which the sentence does not deny.
- **Header exit-1 line** ("git or filesystem failure"): it covers the new `die 1` sites and
  finding 1's fix.

## Linter

`commands.lint` passes at the tip. shellcheck is not installed.

## Review bot

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Conventions

- The new code reuses the script's own `die` and follows its process-substitution pattern.
- `mapfile` is used elsewhere in the repo (`scripts/question-bot.sh`).
- No convention findings.

## Non-blocking notes

1. **`:320`: a failing HEAD read makes a branch switch over an untracked file exit 1, not 4.**
   `head_sha=$(sha_of "$ck" HEAD || true)` turns the failure into an empty string, which skips
   `guard_untracked`. git's own `checkout` then refuses to overwrite the file, so nothing is lost
   (probe), but the exit code is 1 instead of 4.
2. **`:230`: a failing read on a task-checkout source silently falls through to origin.**
   `rev-parse -q --verify` exits 1 both when the ref is missing and when the read fails, so
   `branch_source` takes `origin/<b>` and force-writes that sha into the target's `refs/heads/<b>`.
   This is a stale copy, not lost work: the source checkout is untouched.
3. **`wait $!` on a process substitution needs bash 5.1 or newer.** `mapfile -d` needs 4.4. Neither
   works with macOS `/bin/bash` 3.2. The repo already relies on bash 4 or newer.
4. **Carried from reviews 1 and 2:**
   - Some git calls still pass raw stderr through.
   - `on_exit` may `rmdir` an empty parent that existed before the run.
   - `untracked_hit` counts ignored files as hits.
   - `baseBranch` is not parsed.
   - An absolute or `..` `worktreeRoot` exits 2.

## UI inspection

Not applicable: there is no UI and `commands.preview` is empty.

## Coverage

- **Reviewed in full:**
  - `scripts/checkout.sh`, all 493 lines at the tip.
  - The delta `9440f9b..e0b5570`.
  - The ticket, review 2, and implementer report 3.
  - REPO.md, INVARIANTS.md, spec-checklist.md, CONTEXT.md, and LESSONS.md (empty).
  - The fixture.
- **Probes**, from scratch scripts against the tip, plus a patched copy for finding 1:
  - cherry, merge-base, merge-base plus cherry, status, rev-parse, symbolic-ref, and config
    failures;
  - a failing HEAD read before a branch switch over an untracked file;
  - an unlistable subdir under `remove` at modes 300, 500, and 000;
  - after the patch: removing a plain dir, and refusing a dir that holds a checkout.
- **Not reviewed:**
  - SIGINT or SIGTERM in the middle of a create.
  - A clone across mounts (no second filesystem here).
  - The implementer's `.verify` tests, which I read but did not run.
