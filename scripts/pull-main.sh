#!/usr/bin/env bash
# Fast-forwards the code repo's main checkout to origin's base branch when that is safe.
# Usage: pull-main.sh <path in code repo> <baseBranch>
#   <path in code repo> is anything code-repo.py accepts: the code repo, one of its checkouts, or the
#   factory state dir. The script acts on the code repo's main checkout.
# Prints one line, whose first word is the status:
#   pulled <old> -> <new>            the checkout was fast-forwarded
#   current <tip>                    the checkout is at origin's tip, or ahead of it; nothing changed
#   skipped: <reason>                nothing was changed; the reason is one of
#     wrong branch                   HEAD is on a branch other than <baseBranch>
#     detached HEAD
#     tracked changes                a tracked file has a staged or unstaged change
#     operation in progress          a merge, rebase, cherry-pick, revert, or bisect is under way
#     not fast-forwardable           the local branch has commits origin's tip does not contain
#     fetch failed                   origin could not be fetched within 60 seconds
#     pull failed                    git refused the fast-forward, for instance because an untracked
#                                    file would be overwritten
# Untracked files do not block the pull. It never makes a merge commit, rebases, resets, stashes, or
# touches a branch other than <baseBranch>.
# Exit status: 0 for every line above; 2 for bad arguments or a path with no resolvable checkout;
# git's own nonzero status when a git command that guards the pull fails (a corrupt index, say).
set -euo pipefail

[[ $# -eq 2 ]] || { echo "usage: pull-main.sh <path in code repo> <baseBranch>" >&2; exit 2; }
path=$1 base=$2
git check-ref-format --branch "$base" >/dev/null 2>&1 || { echo "pull-main.sh: invalid branch name '$base'" >&2; exit 2; }
[[ -d $path ]] || { echo "pull-main.sh: no directory at $path" >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
repo=$(python3 "$here/code-repo.py" "$path" 2>/dev/null) || repo=""
[[ -n $repo && -d $repo ]] && git -C "$repo" rev-parse --git-dir >/dev/null 2>&1 \
  || { echo "pull-main.sh: no code repo found for $path" >&2; exit 2; }

skip() { echo "skipped: $1"; exit 0; }
g() { git -C "$repo" "$@"; }

for marker in MERGE_HEAD CHERRY_PICK_HEAD REVERT_HEAD BISECT_LOG rebase-merge rebase-apply; do
  marker_path=$(g rev-parse --path-format=absolute --git-path "$marker")
  [[ -e $marker_path ]] && skip "operation in progress ($marker)"
done

branch=$(g symbolic-ref -q --short HEAD) || skip "detached HEAD"
[[ $branch == "$base" ]] || skip "wrong branch (on $branch, expected $base)"

changes=$(g status --porcelain --untracked-files=no)
[[ -z $changes ]] || skip "tracked changes"

timeout --kill-after=5 60 git -C "$repo" fetch --no-auto-maintenance -q origin "+refs/heads/$base:refs/remotes/origin/$base" 2>/dev/null \
  || skip "fetch failed"

old=$(g rev-parse HEAD)
new=$(g rev-parse "refs/remotes/origin/$base")
if [[ $old == "$new" ]] || g merge-base --is-ancestor "$new" "$old"; then
  echo "current ${old:0:12}"
  exit 0
fi
g merge-base --is-ancestor "$old" "$new" || skip "not fast-forwardable (local $base has commits origin/$base lacks)"

g merge --ff-only -q "$new" >/dev/null 2>&1 || skip "pull failed (git refused the fast-forward)"
echo "pulled ${old:0:12} -> ${new:0:12}"
