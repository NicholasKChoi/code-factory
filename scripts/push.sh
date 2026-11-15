#!/usr/bin/env bash
# Pushes a code branch to origin, falling back to HTTPS when the SSH transport fails or hangs.
# Usage: push.sh <checkout dir> <git push arguments after the remote ...>
#   e.g. push.sh "$DIR" my-branch
#        push.sh "$DIR" --force-with-lease=my-branch HEAD:refs/heads/my-branch
#        push.sh "$DIR" --delete debug/x
# Runs `git push origin <args>` in the checkout under `timeout`: CODE_FACTORY_PUSH_TIMEOUT seconds
# (default 30), then a hard kill 5 seconds later. When that attempt times out (124, or 137 after the
# hard kill) or git exits 128 (transport, connection, or SSH auth failure), and origin's URL is
# scp-style `git@<host>:<owner>/<repo>` or `ssh://git@<host>[:<port>]/<owner>/<repo>`, it retries once
# to `https://<host>/<owner>/<repo>.git` with credentials from `gh auth git-credential`. The retry
# still pushes to the remote `origin` (only its push URL is overridden for that command, so a bare
# --force-with-lease=<ref> resolves against origin/<ref>), and origin's configured URL is not changed.
# Any other status, including 1 (the remote rejected the push), is returned as is without a retry,
# and so is any origin URL that has no HTTPS form.
# Exit status: the last attempt's; 2 when CODE_FACTORY_PUSH_TIMEOUT is not a whole number of seconds or the checkout dir does not exist, 1 when no checkout dir is given.
set -euo pipefail

dir=${1:?usage: push.sh <checkout dir> <git push arguments ...>}
shift
limit=${CODE_FACTORY_PUSH_TIMEOUT:-30}
[[ $limit =~ ^[1-9][0-9]*$ ]] || { echo "push.sh: CODE_FACTORY_PUSH_TIMEOUT must be a whole number of seconds, got '$limit'" >&2; exit 2; }
[[ -d $dir ]] || { echo "push.sh: no checkout at $dir" >&2; exit 2; }

errs=$(mktemp -d "${TMPDIR:-/tmp}/push.XXXXXX")
trap 'rm -rf "$errs"' EXIT

attempt() {
  local log=$1
  shift
  local rc=0
  timeout --kill-after=5 "$limit" git -C "$dir" "$@" 2>"$log" || rc=$?
  return "$rc"
}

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

rc=0
attempt "$errs/first" push origin "$@" || rc=$?
if [[ $rc -eq 0 ]]; then
  cat "$errs/first" >&2
  exit 0
fi

origin_url=$(git -C "$dir" config --get remote.origin.url 2>/dev/null || true)
https_url=""
if [[ $rc -eq 124 || $rc -eq 137 || $rc -eq 128 ]]; then
  https_url=$(https_form "$origin_url") || https_url=""
fi
if [[ -z $https_url ]]; then
  cat "$errs/first" >&2
  exit "$rc"
fi

echo "push.sh: push over SSH failed (status $rc); retrying over HTTPS" >&2
rc2=0
attempt "$errs/second" \
  -c "url.$https_url.pushInsteadOf=$origin_url" \
  -c "credential.helper=!gh auth git-credential" \
  push origin "$@" || rc2=$?
if [[ $rc2 -eq 0 ]]; then
  cat "$errs/second" >&2
  exit 0
fi
{
  echo "push.sh: SSH attempt failed (status $rc):"
  cat "$errs/first"
  echo "push.sh: HTTPS attempt failed (status $rc2):"
  cat "$errs/second"
} >&2
exit "$rc2"
