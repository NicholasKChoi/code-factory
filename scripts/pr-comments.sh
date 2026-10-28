#!/usr/bin/env bash
# Prints review comments and reviews for the given PRs as compact JSON lines for the retro.
# Usage: pr-comments.sh <host/owner/repo> <pr>...
set -euo pipefail

repo=$1
shift
host=${repo%%/*}
slug=${repo#*/}

for pr in "$@"; do
  gh api --hostname "$host" --paginate "repos/$slug/pulls/$pr/comments" \
    --jq ".[] | {pr: $pr, kind: \"comment\", user: .user.login, path, line, body, inReplyTo: .in_reply_to_id}" -c
  gh api --hostname "$host" --paginate "repos/$slug/pulls/$pr/reviews" \
    --jq ".[] | select(.body != \"\") | {pr: $pr, kind: \"review\", user: .user.login, state, body}" -c
done
