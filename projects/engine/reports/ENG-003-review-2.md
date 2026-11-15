# ENG-003 review 2

- Branch: eng-003-checkout-sh-task-fetch-remove, tip 9440f9b3365345a4808c4e5ece4d131b7aab708c
- Base: main 118c181. Full review (not delta), after Rework 1 (previous tip d4af824).
- Verdict: **REQUEST CHANGES**

All three Rework 1 Required fixes landed and hold on the fixture (see "Rework 1 fixes"). One new
blocking finding, in code present since the first commit: the read-only git checks that guard the
destructive moves fail open. When one of them errors, the script treats that as "safe" and runs
`reset --hard`.

## Blocking findings

1. `scripts/checkout.sh:292`, `:253`, `:269`, `:273`. **error-handling.** The guards in front of
   `reset --hard` / `merge --ff-only` swallow git failures and read them as "nothing to lose":
   - `:292`: `ahead=$(git -C "$ck" cherry "$remote_sha" "$local_sha" | grep -c '^+' || true)`.
     If `git cherry` fails, `|| true` masks the failed pipeline. `grep -c` prints `0`, so
     `ahead=0` and `action=reset`.
   - `:253`: `is_dirty` tests `[[ -n $(git status ...) ]]`. If `git status` fails, the output is
     empty, so the tree reads as clean and the dirty-tree guard at `:313` lets the move go ahead.
   - `:273`: the `git diff --diff-filter=A` list comes in through a process substitution, and its
     exit status is never checked. If it fails, `untracked_hit` finds no hits. Likewise at `:269`:
     if `ls-files --others` fails, it prints nothing, so no hit.

   Reproduced on the ENG-001 fixture with a `git` wrapper first on PATH (probe in my scratch dir; no
   test file was run):
   - **cherry fails:** task checkout `eng-1` has local-only commit L (adds `l.txt`), and origin's
     `eng-1` has a different commit. The control run (no wrapper) exits 4 with "diverged with 1
     local-only commit(s)". With the wrapper making `git cherry` exit 1, the repeat `task eng-1`
     exits 0 and prints `updated <path> <origin sha>`. HEAD is no longer L, and `l.txt` is gone.
   - **status fails:** origin's `eng-1` was rebased with the same patch (a reset case), and tracked
     `a.txt` is edited to `dirty edit`. The control run exits 4 with "uncommitted changes". With
     the wrapper making `git status` exit 128, the run exits 0 and prints `updated`, and `a.txt` is
     back to `a\n`: the edit is lost with no warning.

   **Why it matters.** These are the work-loss guards the ticket is about: exit 4 for local-only
   commits, a dirty tree, or an untracked file. Each is a swallowed error on a write path. The
   uncommitted edit cannot be recovered. Real triggers are rare (missing or corrupt objects,
   resource exhaustion, a killed git), but the result is silent data loss reported as success.

   **Direction.** Make each guard fail closed with exit 1 and a prefixed message, before any move:
   - `:292`: run `cherry=$(git -C "$ck" cherry "$remote_sha" "$local_sha") || die 1 "git cherry
     failed in $ck"`, then `ahead=$(grep -c '^+' <<<"$cherry" || true)`.
   - `:253`: `is_dirty() { local out; out=$(git -C "$1" status --porcelain --untracked-files=no) ||
     die 1 "git status failed in $1"; [[ -n $out ]]; }`.
   - `:273`: read the added-path list before the loop and check git's exit. For example, use
     `mapfile -d '' -t added < <(git ... diff -z ...)` followed by `wait $! || die 1 ...`, or write
     the list to a file in a `mktemp` path and check the `git diff` status.
   - `:269`: capture `ls-files --others` into a variable with `|| die 1`.

   **Verification cases** (implementer's `.verify`, then acceptance). Each case puts a `git`
   wrapper first on PATH that makes only the named subcommand fail:
   - **cherry:** layout as in the cherry probe above. Precondition: the control run exits 4.
     - At the tip: exit 0, HEAD moves from L to origin's sha.
     - After the fix: exit 1, HEAD still L, `l.txt` present.
     - Fails again if `:292` goes back to `|| true` on the whole pipeline.
   - **status:** layout as in the status probe above. Precondition: the control run exits 4.
     - At the tip: exit 0, `a.txt` is `a\n`.
     - After the fix: non-zero exit, `a.txt` still `dirty edit\n`, HEAD at the old sha.
     - Fails if `is_dirty` reads a failed `git status` as clean.
   - **diff:** untracked `foo/x`, and origin adds file `foo` (the review 1 layout, ff move). The
     wrapper fails `diff`.
     - At the tip: the script falls through to `merge --ff-only`. Git's own refusal exits 1, but on
       the reset layout `foo/x` is deleted and the exit is 0.
     - After the fix: exit 1, `foo/x` kept, HEAD unchanged.

## Spec gaps (for the record; not the verdict)

- Carried from review 1: design/M1.md's `remove` table has no row for a name whose path lies inside
  a checkout. The implementation now exits 2 with `inside checkout <ancestor>`, which mirrors
  `task`. The design owner should add the row so `scratch` and `clean` state it the same way.

## Rework 1 fixes (each verified)

| required fix | verdict | evidence |
|---|---|---|
| Untracked dir at an added path counts as a hit; reset and ff exit 4 | landed | `untracked_hit` `:268-272`. Probe with a nested variant (origin adds file `foo/bar`, untracked dir `foo/bar/` holds `x`): ff and reset both exit 4 with "would overwrite untracked foo/bar", `x` content kept, HEAD unchanged |
| `remove` inside a checkout exits 2 `inside checkout <ancestor>`, via one helper shared with `check_task_target` | landed | `refuse_inside_checkout` `:126-134`, called at `:349` and `:456`; the old inline loop is gone. Probe: `remove eng-1/sub` and `remove eng-1/sub/deeper` both exit 2, file kept; `remove plainp/q` (plain nested dir, no checkout) still removes it and cleans up the empty parent |
| ERR trap prints a prefixed line; `mkdir -p` and `mktemp -d` silenced or prefixed | landed | `:43`, `:177-178`, `:185`. Probe: unwritable `<root>` exits 1 with only `checkout.sh: cannot create a tmp dir in <root>`. A failed `update-ref --stdin` exits 1, prints one `checkout.sh: failed: ...` line, and leaves no tmp dir. Success paths (`created`, `reused`, `removed`) print nothing on stderr |
| Mutation-checked verification cases; lint, unit, acceptance re-run | landed per implementer report 2 | mutation table covers each fix; I re-ran `commands.lint` (pass) and `commands.unit` (67 OK, 18 skipped) |

## Acceptance criteria

Judged by reading the code at the tip plus fixture probes. I ran no test file and not
`commands.acceptance`. `tests/acceptance/test_checkout.py` does not exist yet (acceptance-test
writes it), so every "a test fails if" clause stays unverified until it lands.

| criterion | verdict | evidence |
|---|---|---|
| create from both base forms, `created` line, no tmp left, no upstream, `a/b/c` | pass | `cmd_task` `:376-396`; branch made by `update-ref` + `symbolic-ref`, no `--track` |
| tmp named `.tmp-<slug>@<leaf>-XXXXXX` under `<root>`; slug with `@` exits 2 | pass | `make_tmp` `:178`; `load_context` `:71` runs first in all three subcommands |
| clone config table, no alternates, local branches, origin refs omit code-local branches | pass | `clone_into_tmp` `:204-221` |
| no `.git/worktrees`; code repo refs and config unchanged | pass | only read-only git calls on `$code` |
| source order | pass | `:369`, `:378-381` |
| exit 3 without base or with an unresolved base; repeat unchanged | pass | `resolve_base` `:371`/`:383` runs before reconcile and before the move |
| repeat `reused`; HEAD on another branch switched on a clean tree; exit 4 when dirty | pass on the normal path; **fails open when `git status` errors** (finding 1) | `reconcile` `:307-325` |
| reconcile: ff, reset when cherry shows no `+`, exit 4 with count | pass on the normal path; **resets when `git cherry` errors** (finding 1) | `decide_reconcile` `:279-297` |
| dirty and untracked rules | pass (the Rework 1 fix landed; probe above); finding 1 for a failing git read | `:256-275`, `:313-319` |
| bare-name base fetched (forced) on every call | pass | `fetch_base` `:384`, `:417`/`:419` |
| origin fetch fails: `warn:`, fallback refs, exit 0 | pass | `fetch_origin` `:193-200` |
| failure mid-create and race (empty dir, non-empty dir, file) | pass | `move_into_place` `:182-190`; prefixed errors (probe) |
| `task` refusals at an existing path | pass | `check_task_target` `:351-355` |
| `task debug/x` inside a checkout exits 2 before fetch | pass | `:349` via the shared helper |
| names, base equal to branch, nested branch, missing REPO.md, no origin | pass | `:362-365`, `:454`, `:72`, `:81` |
| `worktreeRoot` honored, `""` and trailing comment | pass | `load_context` `:73-77` |
| `fetch` writes, order, repeat, rewritten source, HEAD and tree unchanged | pass | `cmd_fetch` `:424-448` |
| `fetch` exit 2 (HEAD listed, not a checkout) and exit 3 partway | pass | `:430-440`, `:444` |
| `remove` of a task checkout / another project's scratch / absent / failed `rm` | pass | `:457-472` |
| parent cleanup | pass | `cleanup_parents` `:157-164`; probe `plainp/q` |
| `remove` refusals and walk | pass | `:455-467`, `walk_checkouts` `:140-154` |
| `locate.sh` / `run.sh` from a clone | pass | `code-factory.repo` set at `:213` |
| usage errors and stderr prefix | pass (every failure now has a prefixed line; see note on raw git lines) | `:43`, `:50-57` |
| `allow.sh` rule and header; `code-repo.sh` header only | pass | diff: one rule plus header; `code-repo.sh` changes only lines 2-5 |
| no `gh` call, no push | pass | no `gh` or `push` in `checkout.sh` |
| CHANGELOG; lint, unit, acceptance pass | pass (I ran lint and unit; acceptance per implementer report 2: 27 OK) | |
| non-directory at the task path or an ancestor | pass | `:347-348` |
| source checkout kinds fall through to origin | pass | `branch_source` `:227-239` |
| legacy worktree as a source exits 5 before any change | pass | `:441` before `fetch_origin`; `:350` |
| exit 5 message names both remedies | pass | `die_legacy` `:136` |
| `task <x> main` as a bare-name base | pass | only `origin/*` takes the origin form |
| `<base>` `origin/<y>` never looked up as a task branch | pass | `resolve_base` `:330-331` |
| No INVARIANTS.md regressions | pass | below |

## Invariants touched

- **Merging stays gated** (`scripts/**`): holds. No `gh` call and no push.
- **Rules agree across agents:** holds. No prompt changed. The `allow.sh` header list matches its
  `rules` array, and nothing in `agents/`, `commands/`, `pipelines/`, `references/`, or `docs/`
  restates it (`commands/init.md:156` only invokes it).
- **State upgrades are never skipped:** holds. No REPO.md field, template, state format, or
  migration changed.
- **No owner answer is lost; Plugin paths stay portable:** their paths are not touched.

## Contract, scope, checklist

- **Key surfaces:** none changed. The header's names, stdout lines, exit codes, and config keys
  match design/M1.md Contracts.
- **Out of scope:** respected. No `scratch`, `clean`, `convert`, migration, prompt, template, `gh`,
  or push.
- **Open questions:** none answered with an invented constant.
- **Pre-existing tests edited:** none, and the branch adds no test files.
- **REPO.md "Every diff" checklist:** no REPO.md field change, and `## Unreleased` has the entry.
- **REPO.md "Scripts" checklist:**
  - The header matches the dispatch and the argument counts.
  - Git calls on paths that may not be repos use `--git-dir` or run only once the path is known to
    be a clone.
  - Nothing depends on the login shell, and the script stages nothing.

## Doc claims

- **Header exit-2 line, "or a path inside another checkout"** (`:35`): true; `cmd_remove` `:456`
  calls `die 2`.
- **Header exit-4 line, "a move over ... an untracked file":** true on the normal path, now that the
  directory case landed.
- **Comment at `:42`** ("Only the top-level shell reports, so a failure inside $(...) is not printed
  twice"): true. The `BASH_SUBSHELL` guard does this, and the probe printed one `failed:` line.
- **CHANGELOG** ("refuses (exit 4) when that would lose uncommitted work, an untracked file, or
  local-only commits"): true on the normal path. Finding 1 is the failure path where it does not
  hold; fixing the code makes the sentence true, so no text change is needed.
- **`code-repo.sh` and `allow.sh` headers:** true.

## Linter

`commands.lint` passes at the tip. shellcheck is not installed, so `bash -n` is the only check on the
script.

## Review bot

`REPO.md` has no `reviewBot` block, so this step was skipped.

## Conventions

Compared against `scripts/discovery.sh:11-16` (usage header, `set -euo pipefail`, `sed` read of a
REPO.md field) and `scripts/code-repo.sh`. The new helper `refuse_inside_checkout` follows the shape
of its sibling `blocked_ancestor` (`:112-124`). No convention findings.

## Non-blocking notes

- **Raw git stderr still appears for some git calls.** The non-`git_q` calls (`:208`, `:211-212`,
  `:253`, `:273`, `:285-292`, `:309`, `:437`) still let git's own stderr through unprefixed. Probe:
  a failing `update-ref --stdin` printed `fatal: boom`, then the prefixed `checkout.sh: failed: ...`
  line. The required fix (a prefixed line on every failure) holds. Routing the guard reads in
  finding 1 through `|| die` removes most of these lines.
- **The `failed:` line is uninformative after a `git_q` failure.** When the ERR trap fires after a
  `git_q` failure, it prints `checkout.sh: failed: return 1`. Git's prefixed error comes before it,
  so the reader still sees the cause.
- **`walk_checkouts` and an unreadable subdirectory** (`:144`). An unreadable subdirectory makes
  `find` print a raw error and list nothing, so `remove` of a plain dir could run `rm -rf`. That
  `rm` then fails on the unreadable dir and exits 1, but only after it has deleted the readable
  siblings. This is an edge case.
- **Carried from review 1:**
  - After a failed move, `on_exit` may `rmdir` an empty parent that existed before the run.
  - `untracked_hit` counts ignored files as hits. This is conservative.
  - `baseBranch` is not parsed, because none of the three subcommands uses it.
  - An absolute or `..` `worktreeRoot` is refused with exit 2, which the design does not list.

## UI inspection

Not applicable: there is no UI and `commands.preview` is empty.

## Coverage

- **Reviewed in full:**
  - `scripts/checkout.sh` (all 483 lines at the tip).
  - The delta `d4af824..9440f9b`.
  - The `allow.sh`, `code-repo.sh`, and `CHANGELOG.md` diffs.
  - The ticket, review 1, implementer report 2, and design/M1.md Contracts and Behavior rules.
  - INVARIANTS.md, spec-checklist.md, LESSONS.md (empty), CONTEXT.md, PROJECT.md, and the REPO.md
    review checklist.
- **Fixture probes** (my scratch script, run against the tip):
  - nested untracked dir, ff and reset;
  - `remove` inside a checkout (two depths) and of a nested plain dir;
  - unwritable root;
  - failing `update-ref --stdin`;
  - the success-path stderr;
  - a failing `git cherry` and a failing `git status` (finding 1).
- **Not reviewed:** SIGINT or SIGTERM mid-create, and cloning across mounts (no second filesystem
  here).
