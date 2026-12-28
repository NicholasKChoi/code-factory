#!/usr/bin/env python3
"""Reads pull requests over GitHub's REST API, through `gh api`. A module, not a command. Stdlib only.

`gh pr` and `gh issue` use GraphQL, which a Claude Code cloud session refuses (HTTP 403); `gh api` REST
calls work there and on the owner's machine. Callers keep the field names and values `gh pr --json` uses.

Contract:
  repo is `<host>/<owner>/<name>`, or `<owner>/<name>` for gh's default host.
  get(repo, path) -> the decoded JSON of GET repos/<owner>/<name>/<path>.
  view_pr(repo, number) -> dict      one PR, with mergeStateStatus.
  list_prs(repo, state, limit, base=None) -> [dict]   newest first, at most `limit` (at least 1), only
      PRs into branch `base` when it is given; state is `open`,
      `closed`, or `all`. No mergeStateStatus: REST computes it only for a single PR. One call per 100,
      each page asked for by number, ending at the first page that is not full.
  A PR dict: number (int), state (OPEN, CLOSED, MERGED), isDraft, mergedAt (None unless merged),
  headRefName, headRefOid, baseRefName, title, body (`` when empty), labels (list of objects with
  `name`), and from view_pr mergeStateStatus: REST mergeable_state in capitals (DIRTY, BEHIND, CLEAN,
  BLOCKED, UNSTABLE, ...), UNKNOWN when GitHub has not computed it. A closed PR is MERGED when its
  `merged` is true, or, where the answer has no `merged` (a list), when `merged_at` is set.
  REST has no reviewDecision; a caller that needs it still asks `gh pr view`.
  GhError: gh is missing, timed out (TIMEOUT seconds a call), or exited non-zero, its output is not
  UTF-8 JSON, or the answer is not a PR or a list of PRs. The message is one line naming the call.
  ValueError: a malformed repo or state.
"""
import json
import subprocess
import urllib.parse

TIMEOUT = 120
PAGE = 100


class GhError(Exception):
    """A read that did not give a usable answer."""


def _first_line(text):
    return next((s.strip() for s in text.splitlines() if s.strip()), "")


def _split(repo):
    parts = repo.split("/")
    if len(parts) not in (2, 3) or not all(parts):
        raise ValueError("not <host>/<owner>/<name>: %r" % repo)
    return (parts[0] if len(parts) == 3 else None), "/".join(parts[-2:])


def get(repo, path):
    host, slug = _split(repo)
    cmd = ["gh", "api", *(["--hostname", host] if host else []), "repos/%s/%s" % (slug, path)]
    what = "gh api %s" % path
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise GhError("%s: %s" % (what, e))
    if done.returncode:
        raise GhError("%s: %s" % (what, _first_line(done.stderr.decode("utf-8", "replace")) or "exit %d" % done.returncode))
    try:
        return json.loads(done.stdout.decode("utf-8"))
    except ValueError as e:
        raise GhError("%s output is not JSON: %s" % (what, e))


def _pr(raw, what):
    try:
        number, state, head, base = raw["number"], raw["state"], raw["head"], raw["base"]
        out = {
            "number": number,
            "state": state.upper(),
            "isDraft": raw["draft"],
            "mergedAt": raw["merged_at"],
            "headRefName": head["ref"],
            "headRefOid": head["sha"],
            "baseRefName": base["ref"],
            "title": raw["title"],
            "body": raw["body"] or "",
            "labels": raw["labels"],
        }
    except (KeyError, TypeError, AttributeError):
        raise GhError("%s output is not a PR" % what)
    if out["state"] == "CLOSED" and raw.get("merged", bool(out["mergedAt"])) is True:
        out["state"] = "MERGED"
    return out


def view_pr(repo, number):
    path = "pulls/%s" % number
    raw = get(repo, path)
    out = _pr(raw, "gh api %s" % path)
    out["mergeStateStatus"] = (raw.get("mergeable_state") or "unknown").upper()
    return out


def list_prs(repo, state, limit, base=None):
    if state not in ("open", "closed", "all"):
        raise ValueError("state is open, closed, or all: %r" % state)
    into = "&base=%s" % urllib.parse.quote(base, safe="") if base is not None else ""
    out, page = [], 1
    while True:
        path = "pulls?state=%s%s&per_page=%d&page=%d" % (state, into, PAGE, page)
        got = get(repo, path)
        if not isinstance(got, list):
            raise GhError("gh api %s output is not a PR list" % path)
        out.extend(_pr(p, "gh api %s" % path) for p in got)
        if len(got) < PAGE or len(out) >= limit:
            return out[:limit]
        page += 1
