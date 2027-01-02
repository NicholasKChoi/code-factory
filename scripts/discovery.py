#!/usr/bin/env python3
"""Schedules discovery scanners (pipelines/discovery.md) per repo, from REPO.md `discovery` and
<state dir>/discovery.json.
Usage: discovery.py due <state dir>      prints each due scanner; exit 0 when any is due, 1 when none
       discovery.py record <state dir> <scanner> [--sha <rev>] [key=value ...]
                                         stamps the scanner's run time and a base SHA, and merges
                                         the watermarks given. The SHA is the full commit SHA
                                         <rev> resolves to (exit 1, nothing written, when it is
                                         no commit), else the current origin/<baseBranch>
       discovery.py base <state dir>     prints the SHA `record` stamps without --sha (the local
                                         origin/<baseBranch>, else the local base branch; no
                                         fetch); exit 1, nothing printed, when none resolves
       discovery.py uncovered <state dir> [<above>]
                                         prints each open GitHub issue number (above <above>,
                                         default 0) by an author with write access, ascending,
                                         one per line, that no BACKLOG.md line,
                                         projects/*/tickets/*.md, or projects/*/QUESTIONS.md
                                         names as `#<n>`; when any open issue's author lacks
                                         write access, one stderr line `discovery.py uncovered:
                                         <k> issues by authors without write access left out`;
                                         exit 1 when gh fails
Issues are read over REST from the repo REPO.md `host` and `repo` name, and only those whose author
has write access (trust.py) count.
A scanner is due when its interval (e.g. 24h, 7d; "" or a missing block: off) has passed since its
last run. `docs` is due only when the base branch moved since its last run too. `standalone` is
also due before its interval when an open issue by an author with write access is numbered above
its `issue` watermark.
Exit 2: <state dir>/REPO.md cannot be read (its message is on stderr), or the `code-repo` script is
missing. A failing `code-repo` ends the script with its own exit code.
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

import ghapi
import plugin
import trust

NAME = "discovery.py"
USAGE = "usage: %s due|record|base|uncovered <state dir> ..." % NAME
RECORD_USAGE = "usage: %s record <state dir> docs|standalone|milestone [--sha <rev>] [key=value ...]" % NAME


def settings(d):
    out, inside = {}, False
    for line in open(os.path.join(d, "REPO.md")):
        if re.match(r"^discovery:\s*(#.*)?$", line):
            inside = True
        elif inside and re.match(r"^\S", line):
            break
        elif inside:
            m = re.match(r"^  (\w+):\s*(\"[^\"]*\"|[^\s#]*)", line)  # direct children only
            if m:
                out[m.group(1)] = m.group(2).strip('"')
    return out


def seconds(v):
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([mhdw])", v or "")
    return float(m.group(1)) * {"m": 60, "h": 3600, "d": 86400, "w": 604800}[m.group(2)] if m else None


def open_issues(d, seconds):
    """(the open issue numbers of REPO.md's repo by authors with write access, how many others are open);
    GhError when they are not read within `seconds`."""
    found = {}
    with open(os.path.join(d, "REPO.md"), errors="replace") as f:
        for line in f:
            m = re.match(r"(host|repo):[ \t]*[\"']?([^\"'\s#]+)", line)
            if m:
                found.setdefault(m.group(1), m.group(2))
    if len(found) != 2:
        raise ghapi.GhError("REPO.md has no host or repo")
    try:
        kept, left_out = trust.open_trusted_issues("%s/%s" % (found["host"], found["repo"]),
                                                   time.monotonic() + seconds)
    except ValueError as e:
        raise ghapi.GhError(str(e))
    return [i["number"] for i in kept], left_out


def new_issue(last, d):
    """True when an open issue by an author with write access is numbered above the `issue` watermark;
    False when gh fails."""
    try:
        mark = int(last.get("marks", {}).get("issue", 0))
        return max(open_issues(d, 30)[0], default=0) > mark
    except (OSError, ValueError, ghapi.GhError):
        return False


def run(cmd, d, sha, repo, args):
    path = os.path.join(d, "discovery.json")
    try:
        state = json.load(open(path))
    except (FileNotFoundError, ValueError):
        state = {}

    if cmd == "due":
        conf, now, due = settings(d), time.time(), []
        for scanner in ("docs", "standalone", "milestone"):
            every = seconds(conf.get(scanner))
            if every is None:
                continue
            last = state.get(scanner, {})
            if now - last.get("at", 0) < every and not (scanner == "standalone" and new_issue(last, d)):
                continue
            if scanner == "docs" and last.get("sha") and last["sha"] == sha:
                continue
            due.append(scanner)
        if due:
            print("\n".join(due))
        sys.exit(0 if due else 1)
    elif cmd == "record":
        if not args or args[0] not in ("docs", "standalone", "milestone"):
            sys.exit(RECORD_USAGE)
        rest = args[1:]
        if rest[:1] == ["--sha"]:
            if len(rest) < 2:
                sys.exit(RECORD_USAGE)
            done = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", rest[1] + "^{commit}"],
                                  capture_output=True, text=True)
            if done.returncode != 0 or not done.stdout.strip():
                sys.exit("not a commit: " + rest[1])
            sha, rest = done.stdout.strip(), rest[2:]
        for kv in rest:
            if not kv.partition("=")[1]:
                sys.exit("not key=value: " + kv)
        entry = state.setdefault(args[0], {})
        entry.update(at=int(time.time()), date=time.strftime("%Y-%m-%dT%H:%M:%S%z"), sha=sha)
        for kv in rest:
            k, _, v = kv.partition("=")
            entry.setdefault("marks", {})[k] = v
        with open(path + ".tmp", "w") as f:
            json.dump(state, f, indent=2, sort_keys=True)
            f.write("\n")
        os.replace(path + ".tmp", path)
    elif cmd == "base":
        if not sha:
            sys.exit(1)
        print(sha)
    elif cmd == "uncovered":
        uncovered(d, args)
    else:
        sys.exit("unknown command: " + cmd)


def uncovered(d, args):
    try:
        above = int(args[0]) if args else 0
    except ValueError:
        sys.exit("usage: %s uncovered <state dir> [<above>]" % NAME)
    try:
        numbers, left_out = open_issues(d, 60)
    except (OSError, ghapi.GhError) as e:
        sys.stderr.write("%s uncovered: gh failed: %s\n" % (NAME, e))
        sys.exit(1)
    if left_out:
        sys.stderr.write("%s uncovered: %d issues by authors without write access left out\n" % (NAME, left_out))
    files = [os.path.join(d, "BACKLOG.md")]
    files += glob.glob(os.path.join(d, "projects", "*", "tickets", "*.md"))
    files += glob.glob(os.path.join(d, "projects", "*", "QUESTIONS.md"))
    named = set()
    for f in files:
        try:
            named.update(int(n) for n in re.findall(r"(?<![\w#])#(\d+)(?!\d)", open(f).read()))
        except (FileNotFoundError, IsADirectoryError):
            pass
    for n in sorted(set(numbers)):
        if n > above and n not in named:
            print(n)


def code_repo(d):
    try:
        cmd = plugin.script_cmd("code-repo", d)
    except FileNotFoundError:
        sys.stderr.write("%s: no script named code-repo\n" % NAME)
        sys.exit(2)
    done = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    if done.returncode != 0:
        sys.exit(done.returncode)
    return done.stdout.rstrip("\n")


def base_branch(d):
    path = os.path.join(d, "REPO.md")
    try:
        with open(path, errors="replace") as f:
            for line in f:
                m = re.match(r"baseBranch:\s*([^\s#]*)", line)
                if m:
                    return m.group(1) or "main"
    except OSError as e:
        sys.stderr.write("%s: cannot read %s: %s\n" % (NAME, path, e.strerror))
        sys.exit(2)
    return "main"


def base_sha(repo, base):
    for ref in ("origin/" + base, base):
        done = subprocess.run(["git", "-C", repo, "rev-parse", "-q", "--verify", ref],
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        if done.returncode == 0:
            return done.stdout.rstrip("\n")
    return ""


def main(argv):
    if len(argv) < 2 or not argv[0] or not argv[1]:
        sys.stderr.write(USAGE + "\n")
        return 1
    cmd, d, args = argv[0], argv[1], argv[2:]
    repo = code_repo(d)
    base = base_branch(d)
    if cmd == "due":
        try:
            subprocess.run(["git", "-C", repo, "fetch", "--no-auto-maintenance", "-q", "origin", base],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass
    run(cmd, d, base_sha(repo, base), repo, args)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
