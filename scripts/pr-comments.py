#!/usr/bin/env python3
"""Prints review comments, reviews, and conversation comments for the given PRs as compact JSON lines for the retro.
Usage: pr-comments.py <host/owner/repo> <pr>...
"""
import subprocess
import sys


def main(argv):
    if not argv:
        print("usage: pr-comments.py <host/owner/repo> <pr>...", file=sys.stderr)
        return 1
    repo = argv[0]
    host, slash, rest = repo.partition("/")
    slug = rest if slash else repo
    for pr in argv[1:]:
        calls = [
            (f"repos/{slug}/pulls/{pr}/comments",
             f'.[] | {{pr: {pr}, kind: "comment", user: .user.login, path, line, body, inReplyTo: .in_reply_to_id}}'),
            (f"repos/{slug}/pulls/{pr}/reviews",
             f'.[] | select(.body != "") | {{pr: {pr}, kind: "review", user: .user.login, state, body}}'),
            (f"repos/{slug}/issues/{pr}/comments",
             f'.[] | {{pr: {pr}, kind: "conversation", user: .user.login, body}}'),
        ]
        for endpoint, jq in calls:
            try:
                code = subprocess.run(["gh", "api", "--hostname", host, "--paginate", endpoint, "--jq", jq]).returncode
            except FileNotFoundError:
                print("pr-comments.py: gh: command not found", file=sys.stderr)
                return 127
            if code != 0:
                return code if code > 0 else 128 - code
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
