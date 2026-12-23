#!/usr/bin/env bash
# Creates, reuses, shares branches between, and removes the factory's checkouts. Each checkout is a
# standalone clone of the code repo under $FACTORY_DIR/<worktreeRoot>/, so nothing writes the code
# repo's .git (no worktrees, refs, or config).
# Usage: checkout.sh task   <PROJECT_DIR> <branch> [<base>]
#          Task checkout at <root>/<branch>. Source order: the checkout already there, the code repo's
#          refs/heads/<branch>, origin/<branch>, a new branch from <base> (no upstream). <base> that
#          begins origin/ is read as origin/<x>; any other <base> is a task branch, fetched (forced)
#          into refs/heads/<base> on every call from a task checkout at <root>/<base>, else from
#          origin/<base>. A reused checkout is checked out on <branch>, then reconciled with
#          origin/<branch>: fast-forward; when diverged, reset when the branch tip is the
#          origin/<branch> the checkout held before this call's fetch (no commit since that fetch,
#          so a rebase pushed to origin is taken as is) or when `git cherry` finds no local-only
#          commits, else rebase onto origin/<branch> (commits patch-identical to one on origin are
#          dropped). The rebase runs only when the replay guard passes: the checkout held an
#          origin/<branch> before this call's fetch (the previous origin tip), the branch descends
#          from it, and every local-only commit is above it. A rebase that fails is aborted, leaving
#          the branch, HEAD, and tree as they were, exit 4.
#          A guard stop with the previous origin tip equal to the fetched one also says this call's
#          fetch moved nothing.
#        checkout.sh scratch <PROJECT_DIR> <name> <ref> [<task branch> ...]
#          Throwaway checkout at <root>/<name>, always a fresh clone, HEAD detached at <ref>. Each
#          listed task branch is fetched (forced) into refs/heads/<task branch> first, from the same
#          source fetch uses. <ref> is origin/<x>, a listed task branch, or any other commit the new
#          clone resolves (a SHA reachable from a listed branch or origin). An existing
#          <root>/<name> is removed first only when it is this project's scratch checkout or a plain
#          dir holding no checkout; anything else there is refused.
#        checkout.sh fetch  <PROJECT_DIR> <checkout dir> <task branch> ...
#          Forced update of refs/heads/<task branch> in the checkout for each branch, in order, from
#          the task checkout at <root>/<task branch>, else origin/<task branch>. HEAD and tree stay.
#        checkout.sh remove <PROJECT_DIR> <name or branch>
#          Deletes <root>/<name or branch> when it is a task or scratch checkout (no dirty or
#          unpushed guard) or a plain dir holding no checkout, then removes parents left empty.
#        checkout.sh clean  <PROJECT_DIR>
#          Reads branch and status of every row of every projects/*/TASK-GRAPH.md and ARCHIVE.md
#          (rows with an empty branch skipped), then removes this project's .tmp-<slug>@* dirs
#          directly under <root>, then walks <root> and judges each checkout: legacy worktree and
#          untagged clone kept; this project's scratch removed, another project's left silently; a
#          task checkout (branch = its path under <root>) kept when the branch is under debug/, on
#          a live row (status not integrated, superseded, or discarded) of any TASK-GRAPH.md, or on
#          no row; removed when it is only on retired or archived rows. Before any removal it also
#          prints one `cleanup:` line when the code repo's .git/worktrees holds stale admin dirs
#          (no gitdir file, an empty one, or a target that is gone; a dir with a `locked` file is not
#          counted), naming the count and `git -C <code repo> worktree prune` to run from a normal
#          shell. clean never prunes or writes the code repo.
#        checkout.sh convert <FACTORY_DIR>
#          Turns legacy worktrees under <root> (any checkout whose .git is a file) into task clones,
#          in sorted path order. Each is judged by the first matching case: a missing gitdir or no
#          parseable gitdir: line is skipped (broken worktree link); a worktree of another repo is
#          skipped (other repo); one whose admin dir records a rebase, merge, cherry-pick, or revert is
#          skipped (operation in progress); a detached one is deleted with its admin dir, whatever
#          it holds, uncommitted files included (an old scratch checkout); one whose HEAD branch is
#          not its path under <root> is skipped (branch differs from path); the rest are converted in
#          place on that branch, keeping commits and uncommitted files. Skips change nothing and do
#          not change the exit code; a rerun prints them again. CODE_FACTORY_MOUNTINFO overrides the
#          mount table path (/proc/self/mountinfo) for tests only.
# The origin fetch that task, scratch, and fetch make runs under `timeout`: CODE_FACTORY_FETCH_TIMEOUT
# seconds (a whole number of at least 1, default 30), then a hard kill 5 seconds later, with
# GIT_TERMINAL_PROMPT=0. When that attempt times out (124, or 137 after the hard kill) or git exits
# 128, and origin's URL is scp-style `git@<host>:<owner>/<repo>` or
# `ssh://git@<host>[:<port>]/<owner>/<repo>`, it retries once, bounded the same way, over
# `https://<host>/<owner>/<repo>.git` with credentials from `gh auth git-credential`; origin's
# configured URL is not changed. Any other status, and any URL with no HTTPS form, is not retried.
# When no attempt succeeds, checkout.sh warns and uses the code repo's last-fetched origin refs.
# Stdout, one line per action: task prints `created|reused|updated <path> <sha>`; scratch prints
# `created <path> <sha>`; fetch prints `fetched <branch> <sha>` per branch; remove prints
# `removed <path>` or `absent <path>`; clean prints `removed <path>` or `kept <path> (<reason>)`,
# reason one of `live row`, `debug branch`, `no graph row`, `legacy worktree`, `no checkout tag`,
# `remove failed`, and at most one `cleanup: <text>` line for stale admin dirs (not a kept
# reason); convert prints `converted <path> <branch>`, `removed <path>`,
# `skipped <path> (<reason>)` with reason one of `other repo`, `broken worktree link`,
# `operation in progress`, `branch differs from path`, a `cleanup: <text>` line after a skip other
# than `other repo` or when an admin dir cannot be removed, and `normal-shell:` followed by the
# command to rerun. Warnings and errors go to stderr prefixed `checkout.sh: `.
# FACTORY_DIR is realpath <PROJECT_DIR>/../.. and must hold REPO.md. The project slug is the basename
# of <PROJECT_DIR>; it must be non-empty and contain no `@`. <root> is $FACTORY_DIR/<worktreeRoot>
# (REPO.md; missing or "" means worktrees). A task branch passes `git check-ref-format --branch` and
# does not start with `.tmp-`; a scratch name matches ^[A-Za-z0-9][A-Za-z0-9._-]*$.
# Only a clone whose own config has code-factory.checkout=task (or =scratch with a non-empty
# code-factory.project) is a factory checkout; no subcommand removes any other clone.
# Exit codes:
#   0 done, including no-ops (`absent`, `reused`, a clean with nothing to do or no <root>, a clean that
#     prints the stale-admin-dir `cleanup:` line, convert
#     with nothing to convert or only skips); clean exits 0 after a `kept <path> (remove failed)`
#   1 git or filesystem failure, no origin remote, a create that lost a race to the path; task at a
#     path that is a plain dir, an untagged clone, or a scratch checkout; clean when a graph or
#     archive cannot be read (nothing is removed); convert stops at the first worktree it fails to
#     convert or remove, and those before it stay done
#   2 usage or refused target: wrong arg count, bad name, bad project slug, no REPO.md; a bad
#     CODE_FACTORY_FETCH_TIMEOUT given to task, scratch, or fetch (checked before any fetch or clone);
#     task path
#     inside another checkout or with the path or an ancestor below <root> a file or symlink, or
#     <base> equal to <branch>; fetch into a dir that is not a factory checkout or whose HEAD is a
#     listed branch; remove of an untagged clone, a plain dir holding a checkout, a non-directory,
#     or a path inside another checkout; scratch at a path that is a task checkout, an untagged
#     clone, another project's scratch, a plain dir holding a checkout, a file, or a symlink
#   3 not found: <base>, <ref>, or a fetched or listed branch resolves nowhere; task without <base>
#     for a branch that exists nowhere. For convert: a legacy .git file is a mount point (a sandbox
#     mounts it read-only), so it prints `normal-shell:` and the command, before any change
#   4 task would lose work: a move over a dirty tree or an untracked file, local-only commits the
#     replay guard stops (not all above the previous origin tip), or a rebase of local-only commits
#     onto origin/<branch> that conflicted or failed (aborted)
#   5 legacy worktree (.git is a file) at the path, or at <root>/<branch> for a branch source
set -Eeuo pipefail
on_err() {
  local cmd=$1
  # A `return` inside git_q reports the git call it wrapped; a handled git_q never reaches the trap.
  [[ $cmd != "return "* ]] || cmd="git $git_call"
  (( BASH_SUBSHELL > 0 )) || printf 'checkout.sh: failed: %s\n' "$cmd" >&2
  exit 1
}
# Only the top-level shell reports, so a failure inside $(...) is not printed twice.
trap 'on_err "$BASH_COMMAND"' ERR
git_call=""
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR

self=$(realpath "${BASH_SOURCE[0]}")
scripts=$(dirname "$self")
usage_text='usage: checkout.sh task <PROJECT_DIR> <branch> [<base>] | scratch <PROJECT_DIR> <name> <ref> [<task branch> ...] | fetch <PROJECT_DIR> <checkout dir> <task branch> ... | remove <PROJECT_DIR> <name or branch> | clean <PROJECT_DIR> | convert <FACTORY_DIR>'

die() {
  local code=$1
  shift
  printf 'checkout.sh: %s\n' "$*" >&2
  exit "$code"
}
warn() { printf 'checkout.sh: warn: %s\n' "$*" >&2; }
usage() { die 2 "$usage_text"; }

git_q() {
  local out
  if [[ $1 == -C ]]; then git_call=${*:3}; else git_call=$*; fi
  if ! out=$(git "$@" 2>&1); then
    [[ -z $out ]] || sed 's/^/checkout.sh: /' <<<"$out" >&2
    return 1
  fi
}

# Like git, but git's stderr is printed prefixed; stdout and the exit status pass through.
git_p() {
  local errf rc=0
  errf=$(mktemp)
  git "$@" 2>"$errf" || rc=$?
  [[ ! -s $errf ]] || sed 's/^/checkout.sh: /' <"$errf" >&2
  rm -f -- "$errf"
  return "$rc"
}

load_context() {
  local project_dir=$1
  slug=$(basename -- "$project_dir")
  [[ -n $slug && $slug != *@* ]] || die 2 "bad project slug $slug"
  load_factory "$project_dir/../.."
  load_origin
}

load_factory() {
  local wr
  factory=$(realpath -m -- "$1")
  [[ -f $factory/REPO.md ]] || die 2 "no REPO.md in $factory"
  wr=$(sed -n 's/^worktreeRoot:[[:space:]]*\([^#]*\).*/\1/p' "$factory/REPO.md" | head -1)
  wr=${wr//\"/}
  wr=${wr//\'/}
  wr=${wr%"${wr##*[![:space:]]}"}
  wr=${wr:-worktrees}
  if [[ $wr == /* || /$wr/ == */../* || /$wr/ == */./* ]]; then die 2 "bad worktreeRoot $wr"; fi
  root=$factory/$wr
  code=$(python3 "$scripts/code-repo.py" "$factory")
}

load_origin() {
  origin_url=$(git -C "$code" remote get-url origin 2>/dev/null) || die 1 "no origin remote in $code"
}

valid_branch() {
  local b=$1 norm
  [[ $b != .tmp-* && $b != *@\{* ]] || return 1
  norm=$(git check-ref-format --branch "$b" 2>/dev/null) && [[ $norm == "$b" ]]
}
valid_scratch_name() { [[ $1 =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; }

project_of() { git --git-dir="$1/.git" config --local --get code-factory.project 2>/dev/null || true; }

# The kind of whatever is at a path: absent, link, file, legacy, task, scratch, untagged, plain.
kind_of() {
  local p=$1 tag project
  if [[ -L $p ]]; then echo link
  elif [[ ! -e $p ]]; then echo absent
  elif [[ ! -d $p ]]; then echo file
  elif [[ -L $p/.git ]]; then echo untagged
  elif [[ -f $p/.git ]]; then echo legacy
  elif [[ -d $p/.git ]]; then
    tag=$(git --git-dir="$p/.git" config --local --get code-factory.checkout 2>/dev/null || true)
    project=$(project_of "$p")
    if [[ $tag == task ]]; then echo task
    elif [[ $tag == scratch && -n $project ]]; then echo scratch
    else echo untagged
    fi
  elif [[ -e $p/.git ]]; then echo untagged
  else echo plain
  fi
}

# Prints the first dir strictly between <root> and the path that is a symlink or not a directory.
blocked_ancestor() {
  local rel=$1 d=$root seg
  local -a segs
  IFS=/ read -ra segs <<<"$rel"
  for seg in "${segs[@]:0:${#segs[@]}-1}"; do
    d=$d/$seg
    if [[ -L $d || ( -e $d && ! -d $d ) ]]; then
      printf '%s\n' "$d"
      return 0
    fi
  done
  return 1
}

refuse_inside_checkout() {
  local d=$root seg
  local -a segs
  IFS=/ read -ra segs <<<"$1"
  for seg in "${segs[@]:0:${#segs[@]}-1}"; do
    d=$d/$seg
    if [[ -e $d/.git || -L $d/.git ]]; then die 2 "inside checkout $d"; fi
  done
}

die_legacy() { die 5 "legacy worktree at $1; run /code-factory:upgrade, or rerun bash '$self' convert '$factory'"; }

# Checkout walk: prints every checkout (an entry with .git) under a dir, depth-first in name order,
# skipping symlinks, and .tmp-* entries directly under <root>.
walk_checkouts() {
  local dir=$1 e
  local -a entries=()
  mapfile -d '' -t entries < <(find "$dir" -mindepth 1 -maxdepth 1 -print0 2>/dev/null | LC_ALL=C sort -z)
  wait $! || die 1 "cannot list $dir"
  for e in "${entries[@]}"; do
    [[ -L $e || ! -d $e ]] && continue
    [[ $dir == "$root" && ${e##*/} == .tmp-* ]] && continue
    if [[ -e $e/.git || -L $e/.git ]]; then
      printf '%s\n' "$e"
    else
      walk_checkouts "$e"
    fi
  done
}

# Parent cleanup: rmdir each now-empty parent of a removed path, up to but not including <root>.
cleanup_parents() {
  local d
  d=$(dirname "$1")
  while [[ $d == "$root"/* ]]; do
    rmdir "$d" 2>/dev/null || return 0
    d=$(dirname "$d")
  done
}

tmp=""
new_path=""
on_exit() {
  if [[ -n $tmp ]]; then
    rm -rf "$tmp"
    [[ -z $new_path ]] || cleanup_parents "$new_path"
  fi
}
trap on_exit EXIT

make_tmp() {
  mkdir -p "$root" 2>/dev/null || die 1 "cannot create $root"
  tmp=$(mktemp -d "$root/.tmp-$slug@$1-XXXXXX" 2>/dev/null) || die 1 "cannot create a tmp dir in $root"
}

# Moves the tmp dir to the path, refusing to replace anything that appeared there meanwhile.
move_into_place() {
  local path=$1
  new_path=$path
  mkdir -p "$(dirname "$path")" 2>/dev/null || die 1 "cannot create $(dirname "$path")"
  if [[ -e $path || -L $path ]]; then die 1 "lost a race: $path appeared during create"; fi
  mv -nT "$tmp" "$path" 2>/dev/null || true
  if [[ -e $tmp ]]; then die 1 "lost a race: $path appeared during create"; fi
  tmp=""
}

fetch_limit=30 # default; check_fetch_limit replaces it with CODE_FACTORY_FETCH_TIMEOUT

check_fetch_limit() {
  local v=${CODE_FACTORY_FETCH_TIMEOUT:-$fetch_limit}
  [[ $v =~ ^[1-9][0-9]*$ ]] ||
    die 2 "CODE_FACTORY_FETCH_TIMEOUT must be a whole number of seconds of at least 1, got '$v'"
  fetch_limit=$v
}

# The https:// form of an scp-style or ssh:// GitHub-style URL (same rule as push.py).
https_form() {
  local url=$1 host path
  if [[ $url =~ ^git@([^:/]+):([^/][^:]*)$ ]] || [[ $url =~ ^ssh://git@([^:/]+)(:[0-9]+)?/(.+)$ ]]; then
    host=${BASH_REMATCH[1]}
    path=${BASH_REMATCH[${#BASH_REMATCH[@]}-1]}
    path=${path%/}
    path=${path%.git}
    [[ $path =~ ^[^/]+/[^/]+$ ]] || return 1
    printf 'https://%s/%s.git\n' "$host" "$path"
  else
    return 1
  fi
}

# One bounded fetch of origin; extra arguments are git options placed before `fetch`.
fetch_attempt() {
  local ck=$1
  shift
  GIT_TERMINAL_PROMPT=0 timeout --kill-after=5 "$fetch_limit" git -C "$ck" "$@" fetch -q --prune origin 2>/dev/null
}

# Origin refs: fetch origin, retrying once over HTTPS after a timeout or exit 128 on an SSH URL;
# when that fails, take the code repo's own refs/remotes/origin/*.
fetch_origin() {
  local ck=$1 fallback=$2 rc=0 url https_url
  fetch_attempt "$ck" || rc=$?
  (( rc != 0 )) || return 0
  url=$(git -C "$ck" config --get remote.origin.url 2>/dev/null || true)
  if (( rc == 124 || rc == 137 || rc == 128 )) && https_url=$(https_form "$url"); then
    warn "fetch from origin failed in $ck (status $rc); retrying over HTTPS"
    rc=0
    fetch_attempt "$ck" -c "url.$https_url.insteadOf=$url" \
      -c "credential.helper=!gh auth git-credential" || rc=$?
    (( rc != 0 )) || return 0
  fi
  warn "fetch from origin failed in $ck; using the last-fetched refs"
  if [[ $fallback == yes ]]; then
    git_q -C "$ck" fetch -q "$code" '+refs/remotes/origin/*:refs/remotes/origin/*'
  fi
}

# A local clone of the code repo with no alternates, no local branch, a detached HEAD, origin refs
# from origin, and the clone config table except the code-factory.checkout tag.
clone_into_tmp() {
  local ref
  git_q clone -q --no-checkout --dissociate "$code" "$tmp"
  git_q -C "$tmp" update-ref --no-deref HEAD HEAD
  git_p -C "$tmp" for-each-ref --format='%(refname:short)' refs/heads/ | while IFS= read -r ref; do
    git_q -C "$tmp" branch -q -D "$ref"
  done
  drop_origin_refs "$tmp"
  set_clone_config "$tmp"
  fetch_origin "$tmp" yes
}

# A clone of the code repo copies its local branches into refs/remotes/origin/*.
drop_origin_refs() {
  git_p -C "$1" for-each-ref --format='delete %(refname)' refs/remotes/origin/ |
    git_p -C "$1" update-ref --no-deref --stdin
}

# The clone config table, except the code-factory.checkout tag.
set_clone_config() {
  local ck=$1 key value
  git_q -C "$ck" config code-factory.repo "$code"
  git_q -C "$ck" config remote.origin.url "$origin_url"
  git_q -C "$ck" config --replace-all remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
  for key in user.name user.email; do
    value=$(git -C "$code" config --get "$key" 2>/dev/null || true)
    [[ -z $value ]] || git_q -C "$ck" config "$key" "$value"
  done
}

sha_of() { git -C "$1" rev-parse -q --verify "$2^{commit}" 2>/dev/null; }

# Per-branch source: a task checkout at <root>/<branch>, else origin/<branch> in the target. Sets
# src_repo and src_ref, or returns 1 when the branch resolves nowhere.
branch_source() {
  local ck=$1 b=$2 p=$root/$2
  if ! blocked_ancestor "$b" >/dev/null && [[ $(kind_of "$p") == task ]] &&
     sha_of "$p" "refs/heads/$b" >/dev/null; then
    src_repo=$p
    src_ref=refs/heads/$b
  elif sha_of "$ck" "refs/remotes/origin/$b" >/dev/null; then
    src_repo=$(realpath -- "$ck")
    src_ref=refs/remotes/origin/$b
  else
    return 1
  fi
}

check_source_not_legacy() {
  local b=$1
  if ! blocked_ancestor "$b" >/dev/null && [[ $(kind_of "$root/$b") == legacy ]]; then
    die_legacy "$root/$b"
  fi
}

fetch_branch() {
  git_q -C "$1" fetch -q "$src_repo" "+$src_ref:refs/heads/$2"
  sha_of "$1" "refs/heads/$2"
}

is_dirty() {
  local out
  out=$(git_p -C "$1" status --porcelain --untracked-files=no) || die 1 "git status failed in $1"
  [[ -n $out ]]
}

# Sets hit to the first untracked file in the tree that moving from one commit to another would
# overwrite. Runs in the caller's shell so a failed git read exits instead of reading as no hit.
untracked_hit() {
  local ck=$1 from=$2 to=$3 f part prefix others added
  mapfile -d '' -t added < <(git_p -C "$ck" diff -z --name-only --no-renames --diff-filter=A "$from" "$to")
  wait $! || die 1 "git diff failed in $ck"
  for f in "${added[@]}"; do
    prefix=""
    while IFS= read -r -d / part; do
      prefix=${prefix:+$prefix/}$part
      if [[ -L $ck/$prefix || ( -e $ck/$prefix && ! -d $ck/$prefix ) ]] &&
         [[ -z $(git_p -C "$ck" ls-files -- ":(literal)$prefix") ]]; then
        hit=$prefix
        return 0
      fi
    done <<<"$f/"
    if [[ ! -L $ck/$f && -d $ck/$f ]]; then
      others=$(git_p -C "$ck" ls-files --others -- ":(literal)$f") || die 1 "git ls-files failed in $ck"
      if [[ -n $others ]]; then
        hit=$f
        return 0
      fi
    fi
  done
  return 1
}

# Returns 0 when <a> is an ancestor of <b> and 1 when it is not; any other git status exits 1.
is_ancestor() {
  local ck=$1 rc=0
  git_p -C "$ck" merge-base --is-ancestor "$2" "$3" || rc=$?
  (( rc <= 1 )) || die 1 "git merge-base failed in $ck"
  return "$rc"
}

# Decides how the branch meets origin/<branch>: sets the globals action (none, ff, reset, or replay
# for diverged with local-only commits) and ahead (the local-only commit count) for reconcile.
# <prev> is origin/<branch> as the checkout held it before this call's fetch, or empty.
decide_reconcile() {
  local ck=$1 b=$2 prev=$3 local_sha remote_sha cherry line
  action=none
  ahead=0
  local_sha=$(sha_of "$ck" "refs/heads/$b")
  remote_sha=$(sha_of "$ck" "refs/remotes/origin/$b") || return 0
  if [[ $local_sha == "$remote_sha" ]] ||
     is_ancestor "$ck" "$remote_sha" "$local_sha"; then
    return 0
  fi
  if is_ancestor "$ck" "$local_sha" "$remote_sha"; then
    action=ff
    return 0
  fi
  # No commit since the last fetch, so origin's rewrite (a rebase push) replaces nothing local.
  if [[ -n $prev && $local_sha == "$prev" ]]; then
    action=reset
    return 0
  fi
  cherry=$(git_p -C "$ck" cherry "$remote_sha" "$local_sha") || die 1 "git cherry failed in $ck"
  while IFS= read -r line; do
    [[ $line != +* ]] || ahead=$((ahead + 1))
  done <<<"$cherry"
  if (( ahead > 0 )); then
    guard_replay "$ck" "$b" "$prev" "$local_sha" "$cherry" "$remote_sha"
    action=replay
  else
    action=reset
  fi
}

# Exits 4 unless every local-only commit in the cherry output is above <prev>. A squash-merged lower
# branch's commits sit below it, and a rebase would replay them over what origin changed since.
guard_replay() {
  local ck=$1 b=$2 prev=$3 local_sha=$4 cherry=$5 remote_sha=$6 above line note=
  local -A is_above=()
  local stop="$b in $ck: its local-only commits are not all above the origin tip this checkout last fetched"
  [[ -n $prev ]] || die 4 "$stop (none); not replayed"
  [[ $prev != "$remote_sha" ]] ||
    note="; this call's fetch did not move origin/$b and $b does not descend from it: its history was rewritten locally (for example a rebase onto a new base), or origin moved in an earlier call that fetched the move and stopped before reconciling"
  is_ancestor "$ck" "$prev" "$local_sha" || die 4 "$stop ($prev)$note; not replayed"
  above=$(git_p -C "$ck" rev-list "$prev..$local_sha") || die 1 "git rev-list failed in $ck"
  while IFS= read -r line; do
    [[ -z $line ]] || is_above[$line]=1
  done <<<"$above"
  while IFS= read -r line; do
    [[ $line == "+ "* ]] || continue
    [[ -n ${is_above[${line#+ }]:-} ]] || die 4 "$stop ($prev); not replayed"
  done <<<"$cherry"
}

# Rebases the checked-out branch onto origin/<branch>. User config that would change a plain
# rebase (rerere resolving a conflict, autostash, moving other branches, signing, hooks) is off.
replay() {
  local ck=$1 b=$2
  git_q -C "$ck" -c rerere.enabled=false -c rebase.autoStash=false -c rebase.updateRefs=false \
    -c rebase.autoSquash=false -c commit.gpgSign=false -c core.hooksPath=/dev/null \
    -c core.editor=true rebase -q --no-fork-point "refs/remotes/origin/$b"
}

# Puts the branch, HEAD, and tree back as they were before a failed replay; exit 1 when it cannot.
undo_replay() {
  local ck=$1 b=$2 local_sha=$3 head_ref=$4 head_sha=$5 now
  if [[ -e $ck/.git/rebase-merge || -e $ck/.git/rebase-apply ]]; then
    git_q -C "$ck" rebase --abort ||
      die 1 "git rebase --abort failed in $ck; finish it with git -C '$ck' rebase --abort"
  fi
  now=$(sha_of "$ck" "refs/heads/$b") || die 1 "no branch $b in $ck after an aborted replay"
  [[ $now == "$local_sha" ]] || die 1 "$b moved to $now in $ck after an aborted replay; it was $local_sha"
  now=$(git_p -C "$ck" symbolic-ref -q HEAD) || die 1 "HEAD is not on $b in $ck after an aborted replay"
  [[ $now == "refs/heads/$b" ]] || die 1 "HEAD is on $now, not $b, in $ck after an aborted replay"
  if [[ $head_ref == refs/heads/* && $head_ref != "refs/heads/$b" ]]; then
    git_q -C "$ck" checkout -q "${head_ref#refs/heads/}" || die 1 "cannot check out ${head_ref#refs/heads/} again in $ck"
  elif [[ -z $head_ref && -n $head_sha ]]; then
    git_q -C "$ck" checkout -q --detach "$head_sha" || die 1 "cannot detach HEAD at $head_sha again in $ck"
  fi
}

guard_untracked() {
  local ck=$1 from=$2 to=$3 hit
  if untracked_hit "$ck" "$from" "$to"; then
    die 4 "moving $ck to $to would overwrite untracked $hit"
  fi
}

# Checks out <branch> if needed and reconciles it; every refusal happens before the first move.
reconcile() {
  local ck=$1 b=$2 prev=$3 head_ref head_sha local_sha
  head_ref=$(git_p -C "$ck" symbolic-ref -q HEAD || true)
  head_sha=$(sha_of "$ck" HEAD || true)
  local_sha=$(sha_of "$ck" "refs/heads/$b") || die 1 "no branch $b in $ck"
  decide_reconcile "$ck" "$b" "$prev"
  if [[ $head_ref != "refs/heads/$b" || $action != none ]] && is_dirty "$ck"; then
    die 4 "uncommitted changes in $ck; $b needs a move"
  fi
  if [[ $head_ref != "refs/heads/$b" ]]; then
    [[ -z $head_sha ]] || guard_untracked "$ck" "$head_sha" "$local_sha"
  fi
  [[ $action == none ]] || guard_untracked "$ck" "$local_sha" "refs/remotes/origin/$b"
  if [[ $head_ref != "refs/heads/$b" ]]; then git_q -C "$ck" checkout -q "$b"; fi
  case $action in
    ff) git_q -C "$ck" merge -q --ff-only "refs/remotes/origin/$b" ;;
    reset) git_q -C "$ck" reset -q --hard "refs/remotes/origin/$b" ;;
    replay)
      if ! replay "$ck" "$b"; then
        undo_replay "$ck" "$b" "$local_sha" "$head_ref" "$head_sha"
        die 4 "replaying $ahead local-only commit(s) of $b onto origin/$b conflicted or failed in $ck; aborted, $b left at $local_sha"
      fi
      ;;
  esac
}

# Resolves <base> in a checkout whose origin refs are fresh; sets base_sha, exit 3 when nowhere.
resolve_base() {
  local ck=$1 base=$2
  if [[ $base == origin/* ]]; then
    base_sha=$(sha_of "$ck" "refs/remotes/$base") || die 3 "no base $base"
  else
    branch_source "$ck" "$base" || die 3 "no base $base"
    base_sha=$(sha_of "$src_repo" "$src_ref")
  fi
}

fetch_base() {
  local ck=$1 base=$2
  [[ -z $base || $base == origin/* ]] && return 0
  branch_source "$ck" "$base" || die 3 "no base $base"
  fetch_branch "$ck" "$base" >/dev/null
}

check_task_target() {
  local branch=$1 base=$2 path=$root/$1 bad
  if bad=$(blocked_ancestor "$branch"); then die 2 "not a directory: $bad"; fi
  if [[ -L $path || ( -e $path && ! -d $path ) ]]; then die 2 "not a directory: $path"; fi
  refuse_inside_checkout "$branch"
  [[ -n $base && $base != origin/* ]] && check_source_not_legacy "$base"
  case $(kind_of "$path") in
    legacy) die_legacy "$path" ;;
    plain) die 1 "not a checkout: $path" ;;
    untagged | scratch) die 1 "not a task checkout: $path" ;;
  esac
}

cmd_task() {
  (( $# == 2 || $# == 3 )) || usage
  load_context "$1"
  check_fetch_limit
  local branch=$2 base=${3:-} path=$root/$2 src local_sha prev
  valid_branch "$branch" || die 2 "bad branch name $branch"
  if [[ -n $base && $base != origin/* ]]; then
    valid_branch "$base" || die 2 "bad base $base"
    [[ $base != "$branch" ]] || die 2 "$branch cannot be its own base"
  fi
  check_task_target "$branch" "$base"

  if [[ $(kind_of "$path") == task ]]; then
    prev=$(sha_of "$path" "refs/remotes/origin/$branch" || true)
    fetch_origin "$path" no
    [[ -z $base ]] || resolve_base "$path" "$base"
    reconcile_existing "$path" "$branch" "$base" "$prev"
    return 0
  fi

  make_tmp "${branch##*/}"
  clone_into_tmp
  if sha_of "$code" "refs/heads/$branch" >/dev/null; then src=code
  elif sha_of "$tmp" "refs/remotes/origin/$branch" >/dev/null; then src=origin
  elif [[ -n $base ]]; then src=base
  else die 3 "no branch $branch"
  fi
  [[ -z $base ]] || resolve_base "$tmp" "$base"
  fetch_base "$tmp" "$base"
  case $src in
    code) git_q -C "$tmp" fetch -q "$code" "+refs/heads/$branch:refs/heads/$branch" ;;
    origin) git_q -C "$tmp" update-ref "refs/heads/$branch" "refs/remotes/origin/$branch" ;;
    base) git_q -C "$tmp" update-ref "refs/heads/$branch" "$base_sha" ;;
  esac
  git_q -C "$tmp" symbolic-ref HEAD "refs/heads/$branch"
  git_q -C "$tmp" reset -q --hard
  reconcile "$tmp" "$branch" ""
  git_q -C "$tmp" config code-factory.checkout task
  local_sha=$(sha_of "$tmp" "refs/heads/$branch")
  move_into_place "$path"
  printf 'created %s %s\n' "$path" "$local_sha"
}

reconcile_existing() {
  local path=$1 branch=$2 base=$3 prev=$4 before after
  before=$(sha_of "$path" "refs/heads/$branch" || true)
  reconcile_and_fetch "$path" "$branch" "$base" "$prev"
  after=$(sha_of "$path" "refs/heads/$branch")
  if [[ $before != "$after" ]]; then
    printf 'updated %s %s\n' "$path" "$after"
  else
    is_dirty "$path" && warn "uncommitted changes in $path"
    printf 'reused %s %s\n' "$path" "$after"
  fi
}

reconcile_and_fetch() {
  local ck=$1 b=$2 base=$3 prev=$4 head_ref
  head_ref=$(git_p -C "$ck" symbolic-ref -q HEAD || true)
  if [[ $head_ref != "refs/heads/$b" ]]; then
    reconcile "$ck" "$b" "$prev"
    fetch_base "$ck" "$base"
  else
    fetch_base "$ck" "$base"
    reconcile "$ck" "$b" "$prev"
  fi
}

cmd_fetch() {
  (( $# >= 3 )) || usage
  load_context "$1"
  check_fetch_limit
  local target=$2 b head sha real_root real_target
  shift 2
  for b in "$@"; do valid_branch "$b" || die 2 "bad branch name $b"; done
  case $(kind_of "$target") in
    task | scratch) ;;
    *) die 2 "not a checkout: $target" ;;
  esac
  real_root=$(realpath -m -- "$root")
  real_target=$(realpath -- "$target")
  [[ $real_target == "$real_root"/* ]] || die 2 "not a checkout under $root: $target"
  head=$(git_p -C "$target" symbolic-ref -q --short HEAD || true)
  for b in "$@"; do
    [[ $b != "$head" ]] || die 2 "$b is checked out in $target"
  done
  for b in "$@"; do check_source_not_legacy "$b"; done
  fetch_origin "$target" no
  for b in "$@"; do
    branch_source "$target" "$b" || die 3 "no branch $b"
    sha=$(fetch_branch "$target" "$b")
    printf 'fetched %s %s\n' "$b" "$sha"
  done
}

cmd_remove() {
  (( $# == 2 )) || usage
  load_context "$1"
  local name=$2 path=$root/$2 bad
  valid_branch "$name" || valid_scratch_name "$name" || die 2 "bad name $name"
  if bad=$(blocked_ancestor "$name"); then die 2 "not a directory: $bad"; fi
  refuse_inside_checkout "$name"
  case $(kind_of "$path") in
    absent)
      printf 'absent %s\n' "$path"
      return 0
      ;;
    link | file) die 2 "not a directory: $path" ;;
    legacy) die_legacy "$path" ;;
    untagged) die 2 "untagged clone $path" ;;
    plain) refuse_holding_checkouts "$path" ;;
  esac
  remove_path "$path" || die 1 "could not remove $path"
  printf 'removed %s\n' "$path"
}

refuse_holding_checkouts() {
  local found
  found=$(walk_checkouts "$1") || exit 1
  [[ -z $found ]] || die 2 "$1 holds checkouts"
}

remove_path() {
  rm -rf -- "$1" 2>/dev/null || return 1
  [[ ! -e $1 && ! -L $1 ]] || return 1
  cleanup_parents "$1"
}

# Judges an existing <root>/<name> before any change; removes it only when it is a leftover this
# project owns.
clear_scratch_path() {
  local path=$1 project
  case $(kind_of "$path") in
    absent) return 0 ;;
    link | file) die 2 "not a directory: $path" ;;
    legacy) die_legacy "$path" ;;
    task) die 2 "task checkout at $path" ;;
    untagged) die 2 "untagged clone $path" ;;
    scratch)
      project=$(project_of "$path")
      [[ $project == "$slug" ]] || die 2 "scratch checkout of project $project at $path"
      ;;
    plain) refuse_holding_checkouts "$path" ;;
  esac
  remove_path "$path" || die 1 "could not remove $path"
}

resolve_ref() {
  local ck=$1 ref=$2 b
  shift 2
  if [[ $ref == origin/* ]]; then
    sha_of "$ck" "refs/remotes/$ref"
    return
  fi
  for b in "$@"; do
    if [[ $b == "$ref" ]]; then
      sha_of "$ck" "refs/heads/$b"
      return
    fi
  done
  sha_of "$ck" "$ref"
}

cmd_scratch() {
  (( $# >= 3 )) || usage
  load_context "$1"
  check_fetch_limit
  local name=$2 ref=$3 path=$root/$2 b sha
  shift 3
  valid_scratch_name "$name" || die 2 "bad scratch name $name"
  [[ -n $ref && $ref != -* ]] || die 2 "bad ref $ref"
  for b in "$@"; do valid_branch "$b" || die 2 "bad branch name $b"; done
  for b in "$@"; do check_source_not_legacy "$b"; done
  clear_scratch_path "$path"

  make_tmp "$name"
  clone_into_tmp
  for b in "$@"; do
    branch_source "$tmp" "$b" || die 3 "no branch $b"
    fetch_branch "$tmp" "$b" >/dev/null
  done
  sha=$(resolve_ref "$tmp" "$ref" "$@") || die 3 "no ref $ref"
  git_q -C "$tmp" update-ref --no-deref HEAD "$sha"
  git_q -C "$tmp" reset -q --hard
  git_q -C "$tmp" config code-factory.checkout scratch
  git_q -C "$tmp" config code-factory.project "$slug"
  move_into_place "$path"
  printf 'created %s %s\n' "$path" "$sha"
}

# Fills live and retired with the branches of every project's graph rows; exit 1 when any graph or
# archive cannot be read, so a missed live row never lets a checkout be removed.
read_rows() {
  local f rows line rest b status
  local -a files=()
  shopt -s nullglob
  files=("$factory"/projects/*/TASK-GRAPH.md "$factory"/projects/*/ARCHIVE.md)
  shopt -u nullglob
  for f in "${files[@]}"; do
    rows=$(python3 "$scripts/graph.py" "$f" list branch status 2>/dev/null) || die 1 "cannot read rows of $f"
    while IFS= read -r line; do
      [[ $line == *$'\t'*$'\t'* ]] || continue
      rest=${line#*$'\t'}
      b=${rest%%$'\t'*}
      status=${rest#*$'\t'}
      [[ -n $b ]] || continue
      if [[ ${f##*/} == ARCHIVE.md ]]; then
        retired[$b]=1
      else
        case $status in
          integrated | superseded | discarded) retired[$b]=1 ;;
          *) live[$b]=1 ;;
        esac
      fi
    done <<<"$rows"
  done
}

clean_remove() {
  if remove_path "$1"; then
    printf 'removed %s\n' "$1"
  else
    printf 'kept %s (remove failed)\n' "$1"
  fi
}

judge_checkout() {
  local path=$1 b
  case $(kind_of "$path") in
    legacy) printf 'kept %s (legacy worktree)\n' "$path" ;;
    scratch) [[ $(project_of "$path") != "$slug" ]] || clean_remove "$path" ;;
    task)
      b=${path#"$root"/}
      if [[ $b == debug/* ]]; then printf 'kept %s (debug branch)\n' "$path"
      elif [[ -n ${live[$b]:-} ]]; then printf 'kept %s (live row)\n' "$path"
      elif [[ -n ${retired[$b]:-} ]]; then clean_remove "$path"
      else printf 'kept %s (no graph row)\n' "$path"
      fi
      ;;
    *) printf 'kept %s (no checkout tag)\n' "$path" ;;
  esac
}

# Prints one cleanup: line when the code repo holds admin dirs `git worktree prune` would remove
# (no gitdir, an empty one, or a target that is gone; a locked dir is skipped). Never writes the repo.
report_stale_admin_dirs() {
  local common admin line target stale=0
  common=$(git_p -C "$code" rev-parse --path-format=absolute --git-common-dir) ||
    die 1 "cannot read the git dir of $code"
  for admin in "$common"/worktrees/*/; do
    admin=${admin%/}
    [[ -d $admin && ! -e $admin/locked ]] || continue
    line=""
    if [[ -f $admin/gitdir ]]; then IFS= read -r line <"$admin/gitdir" || true; fi
    [[ -z $line || $line == /* ]] || line=$admin/$line
    if [[ -z $line || ! -e $line ]]; then stale=$((stale + 1)); fi
  done
  (( stale == 0 )) ||
    printf "cleanup: %d stale worktree admin dir(s) in %s/worktrees; from a normal shell run: git -C '%s' worktree prune\n" \
      "$stale" "$common" "$code"
}

cmd_clean() {
  (( $# == 1 )) || usage
  load_context "$1"
  local e name found
  local -A live=() retired=()
  read_rows
  report_stale_admin_dirs
  [[ -d $root && ! -L $root ]] || return 0
  shopt -s nullglob dotglob
  for e in "$root"/.tmp-*; do
    name=${e##*/.tmp-}
    [[ $name == *@* && ${name%%@*} == "$slug" ]] && clean_remove "$e"
  done
  shopt -u nullglob dotglob
  found=$(walk_checkouts "$root") || exit 1
  [[ -n $found ]] || return 0
  while IFS= read -r e; do
    judge_checkout "$e"
  done <<<"$found"
}

# Mount points from the mount table: field 5, with \040 for a space.
mount_points() {
  local table=${CODE_FACTORY_MOUNTINFO:-/proc/self/mountinfo}
  if [[ ! -r $table ]]; then
    warn "cannot read mount table $table; assuming no .git file is a mount point"
    return 0
  fi
  awk '{print $5}' "$table" | sed 's/\\040/ /g'
}

# Judges one legacy worktree. Sets verdict to broken, other, operation, detached, differs, or branch;
# admin to its admin dir and head_branch to its HEAD branch when those are known.
classify_legacy() {
  local p=$1 gitdir common marker head
  admin=""
  head_branch=""
  gitdir=$(sed -n 's/^gitdir: //p' "$p/.git" 2>/dev/null | head -1 || true)
  [[ -z $gitdir || $gitdir == /* ]] || gitdir=$p/$gitdir
  if [[ -z $gitdir || ! -d $gitdir ]] ||
     ! common=$(git -C "$p" rev-parse --path-format=absolute --git-common-dir 2>/dev/null); then
    verdict=broken
    return 0
  fi
  gitdir=$(realpath -- "$gitdir")
  common=$(realpath -- "$common")
  if [[ $common != "$code_common" ]]; then
    verdict=other
    return 0
  fi
  # Anything but <common>/worktrees/<name> (a gitdir: line naming the main .git) is never removed.
  if [[ $(dirname -- "$gitdir") != "$common/worktrees" ]]; then
    verdict=broken
    return 0
  fi
  admin=$gitdir
  for marker in rebase-merge rebase-apply MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD; do
    if [[ -e $admin/$marker ]]; then
      verdict=operation
      return 0
    fi
  done
  head=$(head -1 "$admin/HEAD" 2>/dev/null || true)
  if [[ $head =~ ^[0-9a-f]{40}([0-9a-f]{24})?$ ]]; then
    verdict=detached
  elif [[ $head == "ref: refs/heads/"?* ]]; then
    head_branch=${head#ref: refs/heads/}
    if [[ $head_branch == "${p#"$root"/}" ]]; then verdict=branch; else verdict=differs; fi
  else
    verdict=broken
  fi
}

remove_admin_dir() {
  if ! rm -rf -- "$1" 2>/dev/null || [[ -e $1 ]]; then
    printf "cleanup: rm -rf '%s'\n" "$1"
  fi
}

# Steps 1 and 2 build a single-branch clone in a tmp dir inside the worktree and leave the .git file
# alone; step 3 swaps the .git file for the clone's .git dir, restoring the file if the move fails.
convert_worktree() {
  local p=$1 b=$2 left orig
  for left in "$p"/.cf-convert.*; do
    [[ -e $left || -L $left ]] || continue
    rm -rf -- "$left" 2>/dev/null || die 1 "cannot remove leftover $left"
  done
  tmp=$(mktemp -d "$p/.cf-convert.XXXXXX" 2>/dev/null) || die 1 "cannot create a tmp dir in $p"
  git_q clone -q --no-checkout --single-branch -b "$b" "$code" "$tmp/clone" ||
    die 1 "cannot clone $b from $code for $p"
  git_q -C "$tmp/clone" config --replace-all remote.origin.fetch '+refs/heads/*:refs/remotes/origin/*'
  drop_origin_refs "$tmp/clone"
  set_clone_config "$tmp/clone"
  git -C "$tmp/clone" config --remove-section "branch.$b" 2>/dev/null || true
  git_q -C "$tmp/clone" config code-factory.checkout task

  orig=$(<"$p/.git")
  rm -f -- "$p/.git" 2>/dev/null || die 1 "cannot remove $p/.git"
  if ! mv -T -- "$tmp/clone/.git" "$p/.git" 2>/dev/null; then
    printf '%s\n' "$orig" >"$p/.git"
    die 1 "cannot move the new .git into $p; restored its .git file"
  fi
  rm -rf -- "$tmp"
  tmp=""
  git_q -C "$p" reset -q || die 1 "git reset failed in $p; its .git is now a clone, run git -C '$p' reset"

  fetch_origin "$p" yes || warn "no origin refs fetched into $p"
  remove_admin_dir "$admin"
  printf 'converted %s %s\n' "$p" "$b"
}

convert_one() {
  local p=$1 rerun=$2
  classify_legacy "$p"
  case $verdict in
    broken)
      printf 'skipped %s (broken worktree link)\n' "$p"
      printf 'cleanup: %s is a broken worktree; move its files out and delete it\n' "$p"
      ;;
    other) printf 'skipped %s (other repo)\n' "$p" ;;
    operation)
      printf 'skipped %s (operation in progress)\n' "$p"
      printf 'cleanup: %s has a git operation in progress; finish or abort it, then run %s\n' "$p" "$rerun"
      ;;
    differs)
      local want=${p#"$root"/}
      printf 'skipped %s (branch differs from path)\n' "$p"
      printf 'cleanup: %s is on branch %s, not %s; switch it to %s or move its work out and delete it, then run %s\n' \
        "$p" "$head_branch" "$want" "$want" "$rerun"
      ;;
    detached)
      rm -rf -- "$p" 2>/dev/null || true
      [[ ! -e $p ]] || die 1 "could not remove $p"
      remove_admin_dir "$admin"
      printf 'removed %s\n' "$p"
      ;;
    branch) convert_worktree "$p" "$head_branch" ;;
  esac
}

cmd_convert() {
  (( $# == 1 )) || usage
  load_factory "$1"
  local found p rerun mounts
  local -a legacy=()
  [[ -d $root ]] || return 0
  found=$(walk_checkouts "$root") || exit 1
  [[ -n $found ]] || return 0
  while IFS= read -r p; do
    [[ -f $p/.git && ! -L $p/.git ]] && legacy+=("$p")
  done < <(LC_ALL=C sort <<<"$found")
  (( ${#legacy[@]} )) || return 0

  rerun="bash '$self' convert '$factory'"
  mounts=$(mount_points)
  for p in "${legacy[@]}"; do
    if grep -Fxq -- "$p/.git" <<<"$mounts"; then
      printf 'normal-shell: the sandbox mounts %s read-only; run from a shell outside Claude Code:\n' "$p/.git"
      printf '  %s\n' "$rerun"
      exit 3
    fi
  done

  load_origin
  code_common=$(git_p -C "$code" rev-parse --path-format=absolute --git-common-dir) ||
    die 1 "cannot read the git dir of $code"
  code_common=$(realpath -- "$code_common")
  for p in "${legacy[@]}"; do convert_one "$p" "$rerun"; done
}

(( $# >= 1 )) || usage
sub=$1
shift
case $sub in
  task) cmd_task "$@" ;;
  scratch) cmd_scratch "$@" ;;
  fetch) cmd_fetch "$@" ;;
  remove) cmd_remove "$@" ;;
  clean) cmd_clean "$@" ;;
  convert) cmd_convert "$@" ;;
  *) usage ;;
esac
