#!/usr/bin/env python3
"""Reads pull requests and issues over GitHub's REST API, through `gh api`. A module, not a command. Stdlib only.

`gh pr` and `gh issue` use GraphQL, which a Claude Code cloud session refuses (HTTP 403); `gh api` REST
calls work there and on the owner's machine. Callers keep the field names and values `gh pr --json` uses.

Contract:
  repo is `<host>/<owner>/<name>`, or `<owner>/<name>` for gh's default host.
  get(repo, path, deadline=None) -> the decoded JSON of GET repos/<owner>/<name>/<path>.
  pages(repo, path, deadline=None) -> [dict]   every object of a paged list answer at path (which may hold
      a query), 100 a page, ending at the first page that is not full; an answer that is not a list of
      objects is a GhError.
  login(repo) -> str   the user gh is signed in as on repo's host, what `@me` means to `gh pr list`.
  view_pr(repo, number, deadline=None) -> dict      one PR, with mergeStateStatus.
  list_prs(repo, state, limit, base=None) -> [dict]   newest first, at most `limit` (at least 1), only
      PRs into branch `base` when it is given; state is `open`, `closed`, or `all`. No mergeStateStatus:
      REST computes it only for a single PR. One call per 100, each page asked for by number, ending at
      the first page that is not full.
  open_issues(repo, deadline=None) -> [dict]   GitHub's own object for every open issue, newest first, pull
      requests left out; only its number (int) is checked.
  list_open_issues(repo, deadline=None) -> [int]   the numbers of those.
  list_files(repo, number) -> [str]   the path of every file the PR changes, a renamed one by its new path.
  list_checks(repo, sha, deadline=None) -> [dict]   the check runs and commit statuses of the commit;
      sha is all 40 characters (GitHub finds no workflows for a shorter one).
  A deadline is a time.monotonic() value: no call runs past it, and one due after it is a GhError.
  A check dict is what `gh pr checks --json name,workflow,bucket` gives: workflow is `` for a check no
  GitHub Actions workflow made; bucket is pass, fail, cancel, skipping (neutral too), or pending. As in
  gh, only the newest run counts among those with the same name, workflow, and event. Its `url` is the
  page GitHub links the check to, `` for none.
  A PR dict: number (int), state (OPEN, CLOSED, MERGED), isDraft, mergedAt (None unless merged),
  headRefName, headRefOid, baseRefName, title, body (`` when empty), labels (list of objects with
  `name`), author (object with `login`, `<name>[bot]` for a GitHub App), and from view_pr
  mergeStateStatus: REST mergeable_state in capitals (DIRTY, BEHIND, CLEAN, BLOCKED, UNSTABLE, ...),
  UNKNOWN when GitHub has not computed it. A closed PR is MERGED when its
  `merged` is true, or, where the answer has no `merged` (a list), when `merged_at` is set.
  REST has no reviewDecision; a caller that needs it still asks `gh pr view`.
  GhError: gh is missing, timed out (TIMEOUT seconds a call), or exited non-zero, its output is not
  UTF-8 JSON, or the answer does not have the documented form. The message is one line naming the call.
  ValueError: a malformed repo or state.
"""
import json
import subprocess
import time
import urllib.parse

TIMEOUT = 120
PAGE = 100
BUCKETS = {"success": "pass", "skipped": "skipping", "neutral": "skipping", "cancelled": "cancel",
           "failure": "fail", "error": "fail", "timed_out": "fail", "action_required": "fail"}


class GhError(Exception):
    """A read that did not give a usable answer."""


def _first_line(text):
    return next((s.strip() for s in text.splitlines() if s.strip()), "")


def _split(repo):
    parts = repo.split("/")
    if len(parts) not in (2, 3) or not all(parts):
        raise ValueError("not <host>/<owner>/<name>: %r" % repo)
    return (parts[0] if len(parts) == 3 else None), "/".join(parts[-2:])


def get(repo, path, deadline=None):
    host, slug = _split(repo)
    return _read(host, "repos/%s/%s" % (slug, path), "gh api %s" % path, deadline)


def login(repo):
    user = _read(_split(repo)[0], "user", "gh api user", None)
    if not isinstance(user, dict) or not isinstance(user.get("login"), str) or not user["login"]:
        raise GhError("gh api user output has no login")
    return user["login"]


def _read(host, endpoint, what, deadline):
    cmd = ["gh", "api", *(["--hostname", host] if host else []), endpoint]
    timeout = TIMEOUT if deadline is None else min(TIMEOUT, deadline - time.monotonic())
    if timeout <= 0:
        raise GhError("%s: the deadline passed" % what)
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=timeout)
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
            "author": {"login": (raw.get("user") or {}).get("login") or ""},
        }
    except (KeyError, TypeError, AttributeError):
        raise GhError("%s output is not a PR" % what)
    if out["state"] == "CLOSED" and raw.get("merged", bool(out["mergedAt"])) is True:
        out["state"] = "MERGED"
    return out


def view_pr(repo, number, deadline=None):
    path = "pulls/%s" % number
    raw = get(repo, path, deadline)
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


def _pages(repo, path, key, deadline):
    """Every object in the `key` list of a paged answer, or in the answer itself when key is None."""
    out, page = [], 1
    while True:
        at = "%s%sper_page=%d&page=%d" % (path, "&" if "?" in path else "?", PAGE, page)
        got = get(repo, at, deadline)
        items = got if key is None else got.get(key) if isinstance(got, dict) else None
        if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
            raise GhError("gh api %s output has no %s list" % (at, key or "object"))
        out.extend(items)
        if len(items) < PAGE:
            return out
        page += 1


def pages(repo, path, deadline=None):
    return _pages(repo, path, None, deadline)


def open_issues(repo, deadline=None):
    path = "issues?state=open"
    # GitHub lists pull requests as issues too, marked by this key.
    found = [i for i in _pages(repo, path, None, deadline) if "pull_request" not in i]
    if not all(isinstance(i.get("number"), int) for i in found):
        raise GhError("gh api %s output is not an issue list" % path)
    return found


def list_open_issues(repo, deadline=None):
    return [i["number"] for i in open_issues(repo, deadline)]


def list_files(repo, number):
    path = "pulls/%s/files" % number
    try:
        return [f["filename"] for f in _pages(repo, path, None, None)]
    except KeyError:
        raise GhError("gh api %s output is not a file list" % path)


def list_checks(repo, sha, deadline=None):
    runs = _pages(repo, "commits/%s/check-runs" % sha, "check_runs", deadline)
    statuses = _pages(repo, "commits/%s/status" % sha, "statuses", deadline)
    workflows = {}
    try:
        if any(r["app"]["slug"] == "github-actions" for r in runs if r["app"]):
            workflows = {w["check_suite_id"]: (w["name"] or "", w["event"])
                         for w in _pages(repo, "actions/runs?head_sha=%s" % sha, "workflow_runs", deadline)}
        latest = {}
        # A run with no start time is the newest: it must not hide behind an older finished one.
        for r in sorted(runs, key=lambda r: (r["started_at"] is None, r["started_at"] or "", r["id"])):
            workflow, event = workflows.get(r["check_suite"]["id"], ("", ""))
            state = r["conclusion"] if r["status"] == "completed" else r["status"]
            latest[r["name"], workflow, event] = {"name": r["name"], "workflow": workflow,
                                                  "bucket": BUCKETS.get(state, "pending"),
                                                  "url": r.get("details_url") or ""}
        return [*latest.values(), *({"name": s["context"], "workflow": "", "bucket": BUCKETS.get(s["state"], "pending"),
                                     "url": s.get("target_url") or ""} for s in statuses)]
    except (KeyError, TypeError):
        raise GhError("the checks of %s are not in the form GitHub documents" % sha)
