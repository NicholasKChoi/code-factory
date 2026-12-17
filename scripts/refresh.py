"""merge.sh refresh: gives a checks-failed PR a new head once its base moved. Stdlib only. Run only by
merge.sh, which checks the arguments and states the contract in its header.

Usage: refresh.py <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>
Environment: CODE_FACTORY_REFRESH_READS, CODE_FACTORY_REFRESH_INTERVAL (merge.sh checks both).
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import declines  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GH_TIMEOUT = 120


class Skip(Exception):
    pass


class Failed(Exception):
    pass


def first_line(text, fallback):
    return next((line for line in text.splitlines() if line.strip()), fallback)


def gh(*args):
    """(exit code, stdout, stderr) of one gh call; every value is its own argument."""
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)
    return done.returncode, done.stdout, done.stderr


def graph_row(project, pr):
    done = subprocess.run(["bash", os.path.join(HERE, "graph.sh"), os.path.join(project, "TASK-GRAPH.md"),
                           "list", "pr", "milestone", "status"], capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed("graph.sh list: " + first_line(done.stderr, "exited %d" % done.returncode))
    rows = [cells for cells in (line.split("\t") for line in done.stdout.splitlines())
            if len(cells) == 4 and cells[1] == pr]
    if len(rows) != 1:
        raise Skip("%d graph rows have pr %s, not one" % (len(rows), pr))
    _, _, milestone, status = rows[0]
    if milestone != "none":
        raise Skip("graph row milestone is '%s', not none" % milestone)
    if status not in ("in_review", "awaiting_merge"):
        raise Skip("graph row status is '%s', not in_review or awaiting_merge" % status)


def read_checkpoint(project, pr):
    """The checkpoint object; raises Failed when it or the PR's openPRs entry has the wrong shape."""
    try:
        with open(os.path.join(project, "checkpoint.json")) as f:
            data = json.load(f)
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise Failed("checkpoint.json unreadable: %s" % e)
    if not isinstance(data, dict):
        raise Failed("checkpoint.json is not a JSON object")
    prs = data.get("openPRs", {})
    if not isinstance(prs, dict):
        raise Failed("checkpoint.json openPRs is not an object")
    if not isinstance(prs.get(pr, {}), dict):
        raise Failed("checkpoint.json openPRs.%s is not an object" % pr)
    return data


def write_head(project, checkpoint, pr, head):
    """Sets openPRs.<pr>.headSha and replaces checkpoint.json atomically."""
    checkpoint.setdefault("openPRs", {}).setdefault(pr, {})["headSha"] = head
    path = os.path.join(project, "checkpoint.json")
    fd, tmp = tempfile.mkstemp(dir=project, prefix=".checkpoint-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(checkpoint, f, indent=2)
            f.write("\n")
        if os.path.exists(path):
            os.chmod(tmp, os.stat(path).st_mode & 0o777)
        else:
            os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def recorded_head(checkpoint, pr):
    sha = checkpoint.get("openPRs", {}).get(pr, {}).get("headSha")
    return sha if isinstance(sha, str) and declines.HEX.fullmatch(sha) else None


def read_pr(repo, pr, base_branch):
    code, out, err = gh("pr", "view", pr, "--repo", repo, "--json", "state,headRefOid,baseRefName")
    if code != 0:
        raise Failed("gh pr view: " + first_line(err, "exited %d" % code))
    try:
        view = json.loads(out)
    except ValueError:
        view = None
    head = view.get("headRefOid") if isinstance(view, dict) else None
    if not isinstance(head, str) or not declines.HEX.fullmatch(head):
        raise Failed("gh pr view printed no PR head")
    if view.get("state") != "OPEN":
        raise Skip("PR state is %s, not OPEN" % view.get("state"))
    if view.get("baseRefName") != base_branch:
        raise Skip("PR base is %s, not %s" % (view.get("baseRefName"), base_branch))
    return head


def failed_here(project, pr, base_tip):
    """Whether the PR's latest refresh line in the run logs is `failed` at the same commit as base_tip."""
    line = re.compile(r"refresh: #%s (\S+) at (%s)\b" % (re.escape(pr), declines.HEX.pattern))
    latest = None
    for path in sorted(glob.glob(os.path.join(project, "reports", "run-*.md"))):
        with open(path, errors="replace") as f:
            for text in f:
                if m := line.search(text):
                    latest = m.groups()
    return latest is not None and latest[0] == "failed" and declines.same_commit(latest[1], base_tip)


def behind_by(host, slug, base_tip, head):
    code, out, err = gh("api", "--hostname", host, "repos/%s/compare/%s...%s" % (slug, base_tip, head))
    if code != 0:
        raise Failed("gh api compare: " + first_line(err, "exited %d" % code))
    try:
        n = json.loads(out).get("behind_by")
    except (ValueError, AttributeError):
        n = None
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise Failed("gh api compare printed no behind_by")
    return n


def push(host, slug, repo, pr, head):
    """Merges the base into the PR's head with one update-branch call and returns the new head."""
    code, _, err = gh("api", "--hostname", host, "-X", "PUT", "repos/%s/pulls/%s/update-branch" % (slug, pr),
                      "-f", "expected_head_sha=" + head)
    if code != 0:
        raise Failed("gh api update-branch: " + first_line(err, "exited %d" % code))
    reads = int(os.environ.get("CODE_FACTORY_REFRESH_READS") or 12)
    interval = float(os.environ.get("CODE_FACTORY_REFRESH_INTERVAL") or 5)
    for _ in range(reads):
        time.sleep(interval)
        code, out, _ = gh("pr", "view", pr, "--repo", repo, "--json", "headRefOid", "-q", ".headRefOid")
        new = out.strip()
        if code == 0 and declines.HEX.fullmatch(new) and not declines.same_commit(new, head):
            return new
    raise Failed("update-branch accepted, but the head stayed %s after %d reads %gs apart"
                 % (head, reads, interval))


def refresh(repo, pr, project, base_branch, base_tip):
    """Returns the stdout line, or raises Skip or Failed."""
    host, slug = repo.split("/", 1)
    graph_row(project, pr)
    last = declines.latest(project, pr)
    if last is None or last.cls != "checks-failed" or last.head is None:
        raise Skip("latest decline is not checks-failed carrying a head")
    checkpoint = read_checkpoint(project, pr)
    head = read_pr(repo, pr, base_branch)
    if not declines.same_commit(head, last.head):
        recorded = recorded_head(checkpoint, pr)
        if recorded is not None and declines.same_commit(recorded, head):
            raise Skip("head %s moved since the decline and is already recorded" % head)
        try:
            write_head(project, checkpoint, pr, head)
        except OSError as e:
            raise Failed("could not record head %s: %s" % (head, e))
        return "recorded at %s head %s" % (base_tip, head)
    if failed_here(project, pr, base_tip):
        raise Skip("the latest refresh line already failed at %s" % base_tip)
    if behind_by(host, slug, base_tip, head) == 0:
        raise Skip("head %s is not behind %s" % (head, base_tip))
    new = push(host, slug, repo, pr, head)
    try:
        write_head(project, checkpoint, pr, new)
    except OSError as e:
        raise Failed("pushed head %s but did not record it: %s" % (new, e))
    return "pushed at %s head %s" % (base_tip, new)


def main(repo, pr, project, base_branch, base_tip):
    try:
        print("refresh: #%s %s" % (pr, refresh(repo, pr, project, base_branch, base_tip)))
    except Skip as e:
        print("merge.sh refresh: #%s skipped: %s" % (pr, e), file=sys.stderr)
    except Failed as e:
        print("refresh: #%s failed at %s: %s" % (pr, base_tip, e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:6]))
