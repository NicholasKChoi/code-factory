# ENG-003 review 1

- Branch: eng-003-checkout-sh-task-fetch-remove, tip d4af8245c50d5094c725b5c867889ada39e6ee00
- Base: main 118c181. Full review (not delta).
- Verdict: **REQUEST CHANGES**

## Blocking findings

1. `scripts/checkout.sh:250` - correctness - `untracked_hit` skips any path that is a directory on
   disk (`-e $ck/$prefix && ! -d $ck/$prefix`), so an untracked directory sitting where the incoming
   commit adds a file is never reported. On the reset move, `git reset --hard` then deletes the
   untracked files inside it silently. Reproduced on the fixture: task checkout `eng-c`, origin's
   `eng-c` rewritten by a rebase onto a `main` commit that adds file `foo` (same patch, so `git cherry`
   has no `+`), untracked `foo/x` ("precious") in the checkout. Repeat `task eng-c` exits 0, prints
   `updated`, and `foo/x` is gone. On the fast-forward move the same layout exits 1 (git's own
   "would lose untracked files" refusal, passed through `git_q`), not 4. - why it matters: this is
   the work-loss path the ticket names ("a move ... that would overwrite an untracked file in the tree
   exits 4 and touches nothing; `reset --hard` does not refuse this on its own, so the script checks
   before it moves"). - direction: in `untracked_hit`, when a path the move adds (or one of its
   parents) is a directory on disk, treat it as a hit when `git -C "$ck" ls-files --others --
   ":(literal)$prefix"` prints anything; keep the existing file/symlink branch. Then both the reset and
   the fast-forward exit 4 with `foo/x`, the branch, and the index unchanged. Acceptance should carry
   this case for both moves: before, `foo/x` content `precious` and branch at the old sha; after,
   exit 4, same content, same sha. It fails today on the reset (exit 0, file deleted) and on the
   fast-forward (exit 1).

2. `scripts/checkout.sh:439-457` - correctness - `remove` does not refuse a path inside a checkout.
   `remove eng-a/sub` (a valid branch name) where `<root>/eng-a` is a task checkout and `sub/` is a
   directory of its work tree: `kind_of` says `plain`, the walk finds no `.git` under it, and the
   script runs `rm -rf` on it and prints `removed .../eng-a/sub`. Reproduced: the checkout's
   `git status` then shows ` D sub/f.txt`. Any uncommitted file there is lost. - why it matters: the
   ticket's Context makes "whether `remove` ever deletes a checkout it was not pointed at" the risk the
   walk and tag rules guard; deleting part of a checkout's tree is that loss, and `task` already
   refuses the same path shape (`inside checkout <ancestor>`, `check_task_target` lines 333-338). -
   direction: before the `kind_of` switch, walk the ancestors of `<root>/<name>` strictly below
   `<root>` and exit 2 with `inside checkout <ancestor>` when one has a `.git` (file or dir), touching
   nothing. Share one helper with `check_task_target` instead of a second copy of the loop. Exit 2 is
   the design's "refused target" code; see Spec gaps for the design row.

3. `scripts/checkout.sh:41`, `:165-166`, `:173` - contract - errors from commands other than
   `git_q`-wrapped git calls reach stderr without the `checkout.sh: ` prefix, or with no message at
   all. Reproduced: `task eng-u origin/main` with `<root>` unwritable exits 1 with only
   `mktemp: failed to create directory via template '...': Permission denied`. Any other unexpected
   failure caught by `trap 'exit 1' ERR` (for example `mkdir -p` in `move_into_place`, `git
   update-ref --stdin` at line 200) exits 1 with an unprefixed line or nothing. - why it matters: the
   ticket's Usage criterion says "every warning and error goes to stderr with the `checkout.sh: `
   prefix", the design says the same, and the "failure partway through a create (... an unwritable
   or colliding target)" criterion exercises exactly this path. - direction: give the ERR trap a
   prefixed line, e.g. `trap 'printf "checkout.sh: failed: %s\n" "$BASH_COMMAND" >&2; exit 1' ERR`,
   and silence or prefix the raw stderr of the non-git write commands (`mkdir -p`, `mktemp -d`):
   either route them through a general form of `git_q` (run any command, prefix its output on
   failure) or use `2>/dev/null || die 1 "<what failed> <path>"`.

## Spec gaps (for the record; not the verdict)

- design/M1.md `remove` table has no row for a name whose path lies inside a checkout (an ancestor
  below `<root>` has `.git`). Finding 2 fills it with exit 2 `inside checkout <ancestor>`, mirroring
  `task`'s row and the exit-2 "refused target" meaning. The design owner should add the row so
  `scratch` and `clean` (later tickets) state it the same way.

## Acceptance criteria

Judged by reading the code and, where noted, by running the script on the ENG-001 fixture
(`tests/acceptance/fixture.py`, probe scripts in my scratch dir; no test file or
`commands.acceptance` was run). `test_checkout.py` does not exist yet (acceptance-test's), so every
"a test fails if" clause is unverified until it lands.

| criterion | verdict | evidence |
|-----------|---------|----------|
| create from both base forms, `created` line, no tmp left, no upstream, `a/b/c` | pass | `cmd_task` 365-385; branch made by `update-ref` + `symbolic-ref`, no `--track`; ran `task eng-a origin/main` |
| tmp named `.tmp-<slug>@<leaf>-XXXXXX` under `<root>`; slug with `@` exit 2 | pass | `make_tmp` 164-167 with `${branch##*/}`; `load_context` 69 runs first in all three subcommands; mktemp template seen in probe stderr |
| clone config table, no alternates, local branches, origin refs omit code-local branches | pass | `clone_into_tmp` 192-209 (`--dissociate`, branch deletion, origin-ref delete then fetch); `user.*` read with `config --get` at any scope |
| no `.git/worktrees`, code repo refs and config unchanged | pass | only read-only git calls on `$code` (rev-parse, config --get, remote get-url, clone/fetch source) |
| source order | pass | existing path (358), code `refs/heads` (367), origin (368), base (369) |
| exit 3 without base / unresolved base, repeat unchanged | pass | create: 370/372 before move, tmp removed by `on_exit`; repeat: `resolve_base` 360 before `reconcile_existing` |
| repeat `reused`, HEAD on another branch switched on clean tree, exit 4 dirty | pass | `reconcile` 290-308 |
| reconcile ff / reset on no-`+` cherry / exit 4 with count | pass | `decide_reconcile` 262-280 |
| dirty and untracked rules | **fail** | finding 1: an untracked directory at an added path is deleted by the reset (exit 0) and the ff exits 1, not 4. File-at-path case passes by reading 250-251 |
| bare-name base fetched forced on every call | pass | `fetch_base` in create (373) and repeat (`reconcile_and_fetch` 401-411) |
| origin fetch fails: `warn:`, fallback refs, exit 0 | pass | `fetch_origin` 181-188 |
| failure mid-create and race (empty dir, non-empty dir, file) | pass (behavior) / **fail** (stderr prefix, finding 3) | `move_into_place` 170-178 pre-check plus `mv -nT` plus post-check; unwritable root gives an unprefixed error |
| `task` refusals at an existing path | pass | `check_task_target` 340-344 |
| `task debug/x` inside a checkout exit 2 before fetch | pass | 333-338 run before any fetch |
| names, base equal branch, nested branch, missing REPO.md, no origin | pass | 351-354, 443; probe: `/abs`, `-x`, `a/../b`, `a//b`, `a/` all exit 2 for `remove`; 70, 79 |
| `worktreeRoot` honored, `""` and trailing comment | pass | `load_context` 71-75 strips comment, quotes, trailing space |
| `fetch` writes, order, repeat, rewritten source, HEAD and tree unchanged | pass | `cmd_fetch` 413-437, forced `+src:refs/heads/b` |
| `fetch` exit 2 (HEAD listed, not a checkout) and exit 3 partway | pass | 419-429, 433 |
| `remove` task / other-project scratch / absent / failed rm | pass | 445-460 |
| parent cleanup | pass | `cleanup_parents` 145-152 stops before `<root>` and at the first non-empty parent |
| `remove` refusals and walk | pass for the listed cases; see finding 2 for an unlisted path shape | `walk_checkouts` 128-142 skips symlinks, unbounded depth |
| `locate.sh` / `run.sh` from a clone | pass | `code-factory.repo` set (201); `code-repo.sh` reads it with `config --get` |
| usage errors and stderr prefix | **fail** | finding 3 |
| `allow.sh` rule and header; `code-repo.sh` header only | pass | diff: one rule added, header lists `lock` and `checkout`; `code-repo.sh` changes only header lines 2-5 |
| no `gh` call, no push | pass | grep finds no `gh` or `push` call in `checkout.sh` |
| CHANGELOG; lint, unit, acceptance pass | pass (lint run by me); unit and acceptance per implementer report | `commands.lint` passed on the tip |
| non-directory at task path or ancestor | pass | `check_task_target` 331-332 before any fetch |
| source checkout kinds fall through to origin | pass | `branch_source` 215-227 accepts only `kind_of == task` with no blocked ancestor |
| legacy worktree as a source exit 5 before any change | pass | `check_source_not_legacy` for every `fetch` branch (430) before `fetch_origin`; for `task` base in `check_task_target` 339 |
| exit 5 message names both remedies | pass | `die_legacy` 124 with `$self` and `$factory` |
| `task <x> main` as bare-name base | pass | only `origin/*` is the origin form (313, 323) |
| `<base>` `origin/<y>` never looked up as a task branch | pass | `resolve_base` 313-314 |
| No INVARIANTS.md regressions | pass | below |

## Invariants touched

- Merging stays gated (`scripts/**`): holds; no `gh` or push in `checkout.sh`.
- Rules agree across agents: holds; no prompt changed. The `allow.sh` header list matches its
  `rules` array, and no agent, command, pipeline, reference, or doc restates that list.
- State upgrades are never skipped: holds; no REPO.md field, template, state format, or migration
  changed (the worktree-to-clone layout move is migration 005's ticket).
- Plugin paths stay portable, No owner answer is lost: paths not touched.

## Contract, scope, and checklist

- Key surfaces: no REPO.md field or state format changed. Names in the header (subcommands, stdout
  lines, exit codes, config keys) match design/M1.md Contracts.
- Out of scope respected: no `scratch`, `clean`, `convert`, migration, prompt, template, `gh`, or push.
- No open question answered with an invented constant.
- Review checklist, Every diff: no REPO.md field change, so no readers or migration needed;
  CHANGELOG `## Unreleased` has the entry. Scripts: usage header matches the dispatch and arg
  counts; every git call on a possibly non-repo path uses `--git-dir=$p/.git` (`kind_of`) or runs only
  after the kind is known to be a clone, so a plain dir under `<root>` never falls through to the
  state clone's `.git`; no login-shell dependency; no staging.

## Doc claims

- `checkout.sh` header (lines 2-39): each claim checked against the code; the exit-code list matches
  the `die` calls and the design table for these three subcommands. Exit 4's "a move over ... an
  untracked file" is what the header promises and finding 1 shows the code does not yet do for an
  untracked directory; fixing finding 1 makes it true, no text change needed.
- `code-repo.sh` header: true; `code-repo.sh` line 9 reads `code-factory.repo`, and `clone_into_tmp`
  line 201 sets it.
- `allow.sh` header: true against the `rules` array.
- CHANGELOG entry: true once finding 1 lands ("refuses (exit 4) when that would lose ... an
  untracked file").

## Linter

`commands.lint` passes on the tip. shellcheck is not installed, so only `bash -n` checks the script.

## Review bot

`REPO.md` has no `reviewBot` block; skipped.

## Conventions

Compared with `scripts/discovery.sh:11-16` (usage header, `set -euo pipefail`, `sed` read of a
REPO.md field with `head -1`) and `scripts/code-repo.sh`. `checkout.sh` follows them; its
`worktreeRoot` parse strips a trailing comment and quotes as the ticket asks. No convention findings.

## Non-blocking notes

- Deviation accepted: `baseBranch` is not parsed because none of `task`, `fetch`, `remove` reads it;
  adding an unused variable would break the Code shape rule. The `scratch` ticket (ticket and spec
  name `origin/<baseBranch>` refs there) should add it.
- `load_context` line 76 refuses an absolute `worktreeRoot` or one with `.`/`..` segments with exit 2.
  The design does not list this refusal; it changes nothing for a relative value and keeps every path
  under the state dir. Fine, but the design's exit-2 row does not name it.
- `on_exit` line 159: after a failed move, `cleanup_parents` also `rmdir`s an empty parent dir that
  existed before this create (for example a pre-existing empty `<root>/debug`). Harmless in practice.
- `is_dirty` line 241: a failing `git status` reads as clean, so the dirty guard at 296 would let a
  move proceed; the move itself would most likely fail on the same broken repo. Consider
  `out=$(git status ...) || die 1 ...`.
- `untracked_hit` counts an ignored file at an added path as a hit (exit 4) even though git treats
  ignored files as expendable. Conservative and consistent with the ticket's wording.
- LOC over estimate (~400 vs ~320): no padding seen; the extra lines are the edge rules.

## UI inspection

Not applicable: no UI, and `commands.preview` is empty.

## Coverage

Reviewed in full: `scripts/checkout.sh` (all 471 lines), `scripts/allow.sh`, `scripts/code-repo.sh`,
`CHANGELOG.md` diffs; ticket, implementer report, design/M1.md Contracts and Behavior rules,
INVARIANTS.md, spec-checklist.md, LESSONS.md (empty), REPO.md review checklist. Probes run on the
fixture: remove inside a checkout, unwritable root, untracked dir vs incoming file (ff and reset),
bad remove names, failed create with a pre-existing parent. Not reviewed: behavior under SIGINT or
SIGTERM mid-create (tmp left for `clean`), and cross-mount cloning (no second filesystem here).
