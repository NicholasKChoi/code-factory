#!/usr/bin/env python3
"""Decides whether the author of a GitHub issue, comment, or review has write access to the repo, so only
their text reaches an agent. A module and a command. Stdlib only.

Usage: trust.py issue <FACTORY_DIR> <n>
       trust.py check <host/owner/repo> <login> <association> [<type>]

Contract:
  Trust(repo, deadline=None), repo `<host>/<owner>/<name>` (ValueError otherwise).
  Trust.trusted(obj) -> bool for a GitHub REST issue, issue comment, review, or review comment. The
  first rule that holds decides:
    1. `user` missing, or its `login` missing or empty: untrusted.
    2. `user.type` is `Bot`: trusted.
    3. `author_association` is `OWNER`: trusted.
    4. `author_association` is `MEMBER` or `COLLABORATOR`: trusted when
       GET repos/<owner>/<name>/collaborators/<login>/permission answers `permission` `admin` or
       `write`. One call per login per Trust object; the answer is kept for the object's life.
    5. Any other association, missing or unknown included: untrusted, with no call.
  Fail closed: in rule 4, a GhError (a passed deadline included) or an answer with no string
  `permission` is untrusted, kept with no retry, and counted in Trust.failed (int).
  open_trusted_issues(repo, deadline=None) -> (list, int): the ghapi.open_issues dicts that are trusted,
  in the same order, and how many were left out. A GhError from the listing itself propagates.

issue: the repo is FACTORY_DIR REPO.md `host` and `repo`. Prints one JSON line
  {number, title, labels: [names], body, state} for an open issue (not a pull request) by a trusted
  author, exit 0. Exit 3 with `not open: #<n>` (a pull request or a closed issue) or
  `untrusted: #<n> opened by someone without write access` on stdout. Exit 1, the message on stderr:
  REPO.md cannot be read or names no repo, or the issue read fails or is not an issue.
check: prints `trusted` (exit 0) or `untrusted` (exit 3) for an object with that user login, association,
  and user type (default `User`); a failed lookup is untrusted.
Exit 2: usage.
"""
import json
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ghapi  # noqa: E402
import link  # noqa: E402

USAGE = ("usage: trust.py issue <FACTORY_DIR> <n>\n"
         "       trust.py check <host/owner/repo> <login> <association> [<type>]")
WRITE = ("admin", "write")
LOOKED_UP = ("MEMBER", "COLLABORATOR")


class Trust:
    def __init__(self, repo, deadline=None):
        parts = repo.split("/") if isinstance(repo, str) else []
        if len(parts) != 3 or not all(parts):
            raise ValueError("not <host>/<owner>/<name>: %r" % (repo,))
        self.repo, self.deadline, self.failed, self._known = repo, deadline, 0, {}

    def trusted(self, obj):
        user = obj.get("user") if isinstance(obj, dict) else None
        login = user.get("login") if isinstance(user, dict) else None
        if not isinstance(login, str) or not login:
            return False
        if user.get("type") == "Bot":
            return True
        association = obj.get("author_association")
        if association == "OWNER":
            return True
        if association not in LOOKED_UP:
            return False
        if login not in self._known:
            self._known[login] = self._can_write(login)
        return self._known[login]

    def _can_write(self, login):
        path = "collaborators/%s/permission" % urllib.parse.quote(login, safe="")
        try:
            answer = ghapi.get(self.repo, path, self.deadline)
        except ghapi.GhError:
            answer = None
        permission = answer.get("permission") if isinstance(answer, dict) else None
        if not isinstance(permission, str):
            self.failed += 1
            return False
        return permission in WRITE


def open_trusted_issues(repo, deadline=None):
    found = ghapi.open_issues(repo, deadline)
    gate = Trust(repo, deadline)
    kept = [i for i in found if gate.trusted(i)]
    return kept, len(found) - len(kept)


def issue(factory, n):
    """(exit code, stdout line) for `trust.py issue`; link.Exit or GhError for an exit 1."""
    host, slug = link.repo_identity(factory)
    repo = "%s/%s" % (host, slug)
    raw = ghapi.get(repo, "issues/%d" % n)
    if not isinstance(raw, dict):
        raise ghapi.GhError("gh api issues/%d output is not an issue" % n)
    if "pull_request" in raw or raw.get("state") != "open":
        return 3, "not open: #%d" % n
    if not Trust(repo).trusted(raw):
        return 3, "untrusted: #%d opened by someone without write access" % n
    labels = raw.get("labels") or []
    if not isinstance(labels, list) or not all(isinstance(lb, dict) and isinstance(lb.get("name"), str) for lb in labels):
        raise ghapi.GhError("gh api issues/%d labels are not named objects" % n)
    return 0, json.dumps({"number": n, "title": raw.get("title") or "", "labels": [lb["name"] for lb in labels],
                          "body": raw.get("body") or "", "state": raw["state"]})


def main(argv):
    if len(argv) == 3 and argv[0] == "issue" and re.fullmatch(r"[0-9]+", argv[2]) and int(argv[2]) > 0:
        try:
            code, line = issue(argv[1], int(argv[2]))
        except (link.Exit, ghapi.GhError) as e:
            sys.stderr.write("trust.py issue: %s\n" % e)
            return 1
        print(line)
        return code
    if argv[:1] == ["check"] and len(argv) in (4, 5):
        try:
            gate = Trust(argv[1])
        except ValueError as e:
            sys.stderr.write("trust.py check: %s\n%s\n" % (e, USAGE))
            return 2
        user = {"login": argv[2], "type": argv[4] if len(argv) == 5 else "User"}
        ok = gate.trusted({"user": user, "author_association": argv[3]})
        print("trusted" if ok else "untrusted")
        return 0 if ok else 3
    sys.stderr.write(USAGE + "\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
