#!/usr/bin/env bash
# Schedules discovery scanners (pipelines/discovery.md) per repo, from REPO.md `discovery` and
# <state dir>/discovery.json.
# Usage: discovery.sh due <state dir>      prints each due scanner; exit 0 when any is due, 1 when none
#        discovery.sh record <state dir> <scanner> [--sha <rev>] [key=value ...]
#                                          stamps the scanner's run time and a base SHA, and merges
#                                          the watermarks given. The SHA is the full commit SHA
#                                          <rev> resolves to (exit 1, nothing written, when it is
#                                          no commit), else the current origin/<baseBranch>
#        discovery.sh base <state dir>     prints the SHA `record` stamps without --sha (the local
#                                          origin/<baseBranch>, else the local base branch; no
#                                          fetch); exit 1, nothing printed, when none resolves
#        discovery.sh uncovered <state dir> [<above>]
#                                          prints each open GitHub issue number (above <above>,
#                                          default 0), ascending, one per line, that no BACKLOG.md
#                                          line, projects/*/tickets/*.md, or projects/*/QUESTIONS.md
#                                          names as `#<n>`; exit 1 when gh fails
# A scanner is due when its interval (e.g. 24h, 7d; "" or a missing block: off) has passed since its
# last run. `docs` is due only when the base branch moved since its last run too. `standalone` is
# also due before its interval when an open issue is numbered above its `issue` watermark.
set -euo pipefail

cmd=${1:?usage: discovery.sh due|record|base|uncovered <state dir> ...}
dir=${2:?usage: discovery.sh due|record|base|uncovered <state dir> ...}
repo=$(bash "$(dirname "${BASH_SOURCE[0]}")/code-repo.sh" "$dir")
base=$(sed -n 's/^baseBranch:[[:space:]]*\([^[:space:]#]*\).*/\1/p' "$dir/REPO.md" | head -1)
base=${base:-main}
if [[ $cmd == due ]]; then git -C "$repo" fetch --no-auto-maintenance -q origin "$base" 2>/dev/null || true; fi
sha=$(git -C "$repo" rev-parse -q --verify "origin/$base" 2>/dev/null ||
      git -C "$repo" rev-parse -q --verify "$base" 2>/dev/null || echo "")
shift 2
python3 - "$cmd" "$dir" "$sha" "$repo" "$@" <<'PY'
import glob, json, os, re, subprocess, sys, time
cmd, d, sha, repo, args = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
path = os.path.join(d, "discovery.json")
try:
    state = json.load(open(path))
except (FileNotFoundError, ValueError):
    state = {}

def settings():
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

def new_issue(last):
    """True when an open issue is numbered above the `issue` watermark; False when gh fails."""
    try:
        mark = int(last.get("marks", {}).get("issue", 0))
        out = subprocess.run(["gh", "issue", "list", "--state", "open", "--limit", "1",
                              "--json", "number", "--jq", ".[0].number // 0"],
                             cwd=repo, capture_output=True, text=True, timeout=30)
        return out.returncode == 0 and int(out.stdout.strip() or 0) > mark
    except (OSError, ValueError, subprocess.SubprocessError):
        return False

if cmd == "due":
    conf, now, due = settings(), time.time(), []
    for scanner in ("docs", "standalone", "milestone"):
        every = seconds(conf.get(scanner))
        if every is None:
            continue
        last = state.get(scanner, {})
        if now - last.get("at", 0) < every and not (scanner == "standalone" and new_issue(last)):
            continue
        if scanner == "docs" and last.get("sha") and last["sha"] == sha:
            continue
        due.append(scanner)
    if due:
        print("\n".join(due))
    sys.exit(0 if due else 1)
elif cmd == "record":
    if not args or args[0] not in ("docs", "standalone", "milestone"):
        sys.exit("usage: discovery.sh record <state dir> docs|standalone|milestone [--sha <rev>] [key=value ...]")
    rest = args[1:]
    if rest[:1] == ["--sha"]:
        if len(rest) < 2 or rest[1].startswith("-"):
            sys.exit("usage: discovery.sh record <state dir> docs|standalone|milestone [--sha <rev>] [key=value ...]")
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
    try:
        above = int(args[0]) if args else 0
    except ValueError:
        sys.exit("usage: discovery.sh uncovered <state dir> [<above>]")
    try:
        out = subprocess.run(["gh", "issue", "list", "--state", "open", "--limit", "1000",
                              "--json", "number", "--jq", ".[].number"],
                             cwd=repo, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        sys.stderr.write("discovery.sh uncovered: gh failed: %s\n" % e)
        sys.exit(1)
    if out.returncode != 0:
        sys.stderr.write("discovery.sh uncovered: gh failed: %s\n" % out.stderr.strip())
        sys.exit(1)
    try:
        open_issues = sorted({int(n) for n in out.stdout.split()})
    except ValueError:
        sys.stderr.write("discovery.sh uncovered: unexpected gh output\n")
        sys.exit(1)
    files = [os.path.join(d, "BACKLOG.md")]
    files += glob.glob(os.path.join(d, "projects", "*", "tickets", "*.md"))
    files += glob.glob(os.path.join(d, "projects", "*", "QUESTIONS.md"))
    named = set()
    for f in files:
        try:
            named.update(int(n) for n in re.findall(r"(?<![\w#])#(\d+)(?!\d)", open(f).read()))
        except (FileNotFoundError, IsADirectoryError):
            pass
    for n in open_issues:
        if n > above and n not in named:
            print(n)
else:
    sys.exit("unknown command: " + cmd)
PY
