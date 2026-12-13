#!/usr/bin/env python3
"""Builds the URL a board item carries: a pull request, its preview, a code file at the base tip, or a
state file at the pushed state tip. Stdlib only. Reads REPO.md `host`, `repo`, `baseBranch`,
`stateBranch`, `pushState` from <FACTORY_DIR>/REPO.md.

Usage:
  link.py code <FACTORY_DIR> <path>[#L<a>[-L<b>]]   blob URL at origin/<baseBranch>, run in the code repo
  link.py state <FACTORY_DIR> <path>[#L<a>[-L<b>]]  blob URL at origin/<stateBranch>, run in FACTORY_DIR
  link.py pr <FACTORY_DIR> <n>                      https://<host>/<repo>/pull/<n>, no network call
  link.py preview <FACTORY_DIR> <n>                 environment_url of the PR head's newest successful deployment

stdout: on exit 0 exactly one line, the URL. On exit 3 nothing.
  code, state  https://<host>/<repo>/blob/<40-char sha>/<url-encoded path>[#L<a>[-L<b>]]
  pr           https://<host>/<repo>/pull/<n>
  preview      the deployment's environment_url (an http or https URL)

Exits:
  0  the URL line is printed. The caller uses it.
  3  no URL, one reason line on stderr. The caller writes the plain path, or nothing.
  2  usage error on stderr: unknown subcommand, wrong argument count, <n> not a positive integer,
     FACTORY_DIR not a directory. The caller treats it as a bug and names it in its report.

Rules:
  REPO.md is read with a hand reader: a top-level scalar that is bare or quoted, with an optional
  trailing `# comment`. Any other form of a key this script reads is exit 3, never guessed. A missing
  REPO.md, or an empty or missing host or repo, is exit 3.
  code and state first run `git fetch --no-auto-maintenance origin`. A failed fetch is not an error:
  the last fetched origin/<branch> is used, and exit 3 when it does not exist. The SHA in the URL is
  that ref's full SHA, never a branch name.
  The `#L<a>[-L<b>]` suffix is parsed only at the end of the argument; any other `#` is part of the
  path. Lines are 1-based and counted as the host's blob view numbers them: a line ends at `\\n`, a
  final `\\n` opens no further line, a last line without it counts, an empty file has no line. `a` and
  `b` must be at most the count, and b < a is exit 3. The count is read from the blob at the SHA.
  code is exit 3 for a path that is not a file at origin/<baseBranch>.
  state takes a path relative to FACTORY_DIR, or an absolute one under it; a path that resolves
  outside FACTORY_DIR is exit 3. It is also exit 3 when pushState is not true, the file is not at
  origin/<stateBranch>, or it differs from the working copy, so an unpushed edit is never linked.
  preview takes the PR head SHA from `gh pr view`, lists that SHA's deployments (first 100), orders
  them newest first by created_at, and takes each one's newest status by created_at. The first
  deployment whose newest status is `success` with a non-empty environment_url wins, whatever its
  environment. A failed gh call, or no such deployment, is exit 3.
"""
import json
import os
import posixpath
import re
import subprocess
import sys
from datetime import datetime
from urllib.parse import quote

USAGE = (
    "usage: link.py code|state <FACTORY_DIR> <path>[#L<a>[-L<b>]]\n"
    "       link.py pr|preview <FACTORY_DIR> <n>"
)
GIT_TIMEOUT = 120
GH_TIMEOUT = 60
SCALAR = (
    r"^{key}:[ \t]*(?:\"(?P<dq>[^\"\\]*)\"|'(?P<sq>[^']*)'"
    r"|(?P<bare>[^\s\"'#\[\]{{}}&*!|>%@`,?:-][^\s#]*))?[ \t]*(?:(?<![^\s:])#.*)?$"
)
LINES = re.compile(r"^(?P<path>.*)#L(?P<a>[0-9]+)(?:-L(?P<b>[0-9]+))?$", re.DOTALL)
SHA = re.compile(r"^[0-9a-f]{40}$")
HOST = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]*(:[0-9]+)?$")
SLUG = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
HTTP_URL = re.compile(r"^https?://\S+$")


class Exit(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def no_url(message):
    return Exit(3, message)


def read_repo_md(factory, keys):
    try:
        with open(os.path.join(factory, "REPO.md"), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except (OSError, UnicodeDecodeError) as err:
        raise no_url(f"REPO.md unreadable: {err}")
    if not lines or lines[0].rstrip() != "---":
        raise no_url("REPO.md has no frontmatter")
    front = []
    for line in lines[1:]:
        if line.rstrip() == "---":
            break
        front.append(line)
    else:
        raise no_url("REPO.md frontmatter is not closed")
    values = {}
    for key in keys:
        pattern = re.compile(SCALAR.format(key=re.escape(key)))
        for line in front:
            if not line.startswith(key + ":"):
                continue
            match = pattern.match(line)
            if not match:
                raise no_url(f"REPO.md {key}: a form this reader does not know")
            values[key] = next((g for g in match.group("dq", "sq", "bare") if g is not None), "")
            break
    return values


def repo_identity(factory):
    values = read_repo_md(factory, ("host", "repo"))
    host, repo = values.get("host", ""), values.get("repo", "")
    if not host or not repo:
        raise no_url("REPO.md host or repo is empty or missing")
    if not HOST.match(host) or not SLUG.match(repo):
        raise no_url("REPO.md host or repo is not a host name and an owner/name slug")
    return host, repo


def run(cmd, timeout, cwd=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError) as err:
        raise no_url(f"{cmd[0]} could not run: {err}")


def git(repo, *args):
    return run(["git", "-C", repo, *args], GIT_TIMEOUT)


def code_repo(factory):
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "code-repo.sh")
    done = run(["bash", script, factory], GIT_TIMEOUT)
    path = done.stdout.decode(errors="replace").strip()
    if done.returncode != 0 or not os.path.isdir(path):
        raise no_url("the code repo cannot be located")
    return path


def split_lines(arg):
    match = LINES.match(arg)
    if not match:
        return arg, None
    a = int(match.group("a"))
    b = int(match.group("b")) if match.group("b") else None
    return match.group("path"), (a, b)


def tip_sha(repo, branch):
    if not branch:
        raise no_url("REPO.md has no branch for this subcommand")
    git(repo, "fetch", "--no-auto-maintenance", "origin")
    done = git(repo, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}^{{commit}}")
    sha = done.stdout.decode().strip()
    if done.returncode != 0 or not SHA.match(sha):
        raise no_url(f"origin/{branch} does not exist")
    return sha


def repo_path(raw):
    if not raw or "\0" in raw or "\n" in raw:
        raise no_url("the path is empty or holds a control character")
    norm = posixpath.normpath(raw)
    if norm.startswith("/") or norm == ".." or norm.startswith("../"):
        raise no_url("the path is outside the repo")
    return norm


def blob_bytes(repo, sha, path):
    kind = git(repo, "cat-file", "-t", f"{sha}:{path}")
    if kind.returncode != 0 or kind.stdout.strip() != b"blob":
        raise no_url(f"{path} is not a file at {sha}")
    done = git(repo, "cat-file", "blob", f"{sha}:{path}")
    if done.returncode != 0:
        raise no_url(f"{path} cannot be read at {sha}")
    return done.stdout


def check_lines(data, span):
    a, b = span
    count = data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
    last = a if b is None else b
    if a < 1 or last > count or (b is not None and b < a):
        raise no_url(f"lines {a}{'' if b is None else f'-{b}'} are outside the file's {count} lines")


def blob_url(host, repo_slug, sha, path, span):
    url = f"https://{host}/{repo_slug}/blob/{sha}/{quote(os.fsencode(path), safe='/')}"
    if span:
        a, b = span
        url += f"#L{a}" + ("" if b is None else f"-L{b}")
    return url


def blob_link(factory, argument, kind):
    host, slug = repo_identity(factory)
    values = read_repo_md(factory, ("baseBranch", "stateBranch", "pushState"))
    raw, span = split_lines(argument)
    if kind == "code":
        repo = code_repo(factory)
        branch = values.get("baseBranch", "")
        path = repo_path(raw)
    else:
        if values.get("pushState") != "true":
            raise no_url("pushState is not true")
        repo = factory
        branch = values.get("stateBranch", "")
        path = state_path(factory, raw)
    sha = tip_sha(repo, branch)
    data = blob_bytes(repo, sha, path)
    if kind == "state":
        check_unpushed_edit(repo, branch, path)
    if span:
        check_lines(data, span)
    return blob_url(host, slug, sha, path, span)


def state_path(factory, raw):
    root = os.path.realpath(factory)
    if os.path.isabs(raw):
        norm = os.path.normpath(raw)
        full = os.path.join(os.path.realpath(os.path.dirname(norm)), os.path.basename(norm))
    else:
        full = os.path.normpath(os.path.join(root, raw))
    rel = os.path.relpath(full, root)
    if not raw or rel == "." or rel == ".." or rel.startswith("../"):
        raise no_url("the path is outside the state dir")
    return repo_path(rel.replace(os.sep, "/"))


def check_unpushed_edit(factory, branch, path):
    if not os.path.isfile(os.path.join(factory, path)):
        raise no_url(f"{path} has no working copy")
    done = git(factory, "diff", "--quiet", f"refs/remotes/origin/{branch}", "--", path)
    if done.returncode != 0:
        raise no_url(f"{path} differs from origin/{branch}")


def gh_json(*args):
    done = run(["gh", *args], GH_TIMEOUT)
    if done.returncode != 0:
        raise no_url(f"gh {' '.join(args[:2])} failed")
    try:
        return json.loads(done.stdout)
    except ValueError:
        raise no_url(f"gh {' '.join(args[:2])} printed no JSON")


def newest_first(items):
    def stamp(item):
        try:
            return datetime.fromisoformat(item["created_at"].replace("Z", "+00:00"))
        except (KeyError, AttributeError, ValueError):
            raise no_url("a deployment or status has no readable created_at")

    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise no_url("gh api returned an unexpected shape")
    return sorted(items, key=stamp, reverse=True)


def preview_url(factory, number):
    host, slug = repo_identity(factory)
    head = gh_json("pr", "view", str(number), "--repo", f"{host}/{slug}", "--json", "headRefOid")
    sha = head.get("headRefOid") if isinstance(head, dict) else None
    if not isinstance(sha, str) or not SHA.match(sha):
        raise no_url("the PR head SHA is unreadable")
    deployments = gh_json("api", "--hostname", host, f"repos/{slug}/deployments?sha={sha}&per_page=100")
    for deployment in newest_first(deployments):
        deployment_id = deployment.get("id")
        if not isinstance(deployment_id, int):
            raise no_url("a deployment has no id")
        statuses = gh_json(
            "api", "--hostname", host, f"repos/{slug}/deployments/{deployment_id}/statuses?per_page=100"
        )
        latest = newest_first(statuses)[:1]
        if not latest or latest[0].get("state") != "success":
            continue
        url = latest[0].get("environment_url")
        if isinstance(url, str) and HTTP_URL.match(url):
            return url
    raise no_url(f"no successful deployment with an environment_url for {sha}")


def positive_int(text):
    if not re.fullmatch(r"[0-9]+", text) or int(text) < 1:
        raise Exit(2, f"<n> must be a positive integer, got {text!r}\n{USAGE}")
    return int(text)


def main(argv):
    if len(argv) != 3 or argv[0] not in ("code", "state", "pr", "preview"):
        raise Exit(2, USAGE)
    kind, factory, argument = argv
    if not os.path.isdir(factory):
        raise Exit(2, f"FACTORY_DIR is not a directory: {factory}\n{USAGE}")
    if kind in ("pr", "preview"):
        number = positive_int(argument)
        if kind == "preview":
            return preview_url(factory, number)
        host, slug = repo_identity(factory)
        return f"https://{host}/{slug}/pull/{number}"
    return blob_link(factory, argument, kind)


if __name__ == "__main__":
    try:
        print(main(sys.argv[1:]))
    except Exit as stop:
        print(f"link.py: {stop}", file=sys.stderr)
        sys.exit(stop.code)
