"""merge.py refresh: gives a checks-failed PR a new head once its base moved. Stdlib only. Run only by
merge.py, which checks the arguments and states the contract in its header.

Usage: refresh.py <host/owner/repo> <pr> <project-dir> <base-branch> <base-tip>
Environment: CODE_FACTORY_REFRESH_READS, CODE_FACTORY_REFRESH_INTERVAL (merge.py checks both).
"""
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import declines  # noqa: E402
import plugin  # noqa: E402
import state  # noqa: E402

GH_TIMEOUT = 120
RETIRED = ("integrated", "superseded", "discarded")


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
    try:
        cmd = plugin.script_cmd("graph", os.path.join(project, "TASK-GRAPH.md"), "list", "pr", "status", "dependsOn")
    except FileNotFoundError as e:
        raise Failed("graph.py list: no script named %s" % e)
    done = subprocess.run(cmd, capture_output=True, text=True)
    if done.returncode != 0:
        raise Failed("graph.py list: " + first_line(done.stderr, "exited %d" % done.returncode))
    table = [cells for cells in (line.split("\t") for line in done.stdout.splitlines()) if len(cells) == 4]
    rows = [cells for cells in table if cells[1] == pr]
    if len(rows) != 1:
        raise Skip("%d graph rows have pr %s, not one" % (len(rows), pr))
    tid, _, status, _ = rows[0]
    if status not in ("in_review", "awaiting_merge"):
        raise Skip("graph row status is '%s', not in_review or awaiting_merge" % status)
    for other, other_pr, other_status, other_deps in table:
        if other_pr and other_status not in RETIRED and tid in state.deps({"dependsOn": other_deps}):
            raise Skip("%s has PR %s open above this one" % (other, other_pr))


def read_checkpoint(project, pr):
    """The checkpoint object; raises Failed when it or the PR's openPRs entry has the wrong shape."""
    try:
        data = state.checkpoint(project)
    except state.NotAnObject:
        raise Failed("checkpoint.json is not a JSON object")
    except state.StateError as e:
        raise Failed("checkpoint.json unreadable: %s" % e.__cause__)
    except (OSError, ValueError) as e:
        raise Failed("checkpoint.json unreadable: %s" % e)
    prs = data.get("openPRs", {})
    if not isinstance(prs, dict):
        raise Failed("checkpoint.json openPRs is not an object")
    if not isinstance(prs.get(pr, {}), dict):
        raise Failed("checkpoint.json openPRs.%s is not an object" % pr)
    return data


def write_head(project, pr, head):
    """Sets openPRs.<pr>.headSha and replaces checkpoint.json atomically."""
    def record(cp):
        cp.setdefault("openPRs", {}).setdefault(pr, {})["headSha"] = head

    state.update_checkpoint(project, record)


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
    if not isinstance(n, int):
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
        recorded = state.recorded_head(checkpoint, pr)
        if recorded is not None and declines.same_commit(recorded, head):
            raise Skip("head %s moved since the decline and is already recorded" % head)
        try:
            write_head(project, pr, head)
        except (OSError, state.StateError) as e:
            raise Failed("could not record head %s: %s" % (head, e))
        return "recorded at %s head %s" % (base_tip, head)
    if failed_here(project, pr, base_tip):
        raise Skip("the latest refresh line already failed at %s" % base_tip)
    if behind_by(host, slug, base_tip, head) == 0:
        raise Skip("head %s is not behind %s" % (head, base_tip))
    new = push(host, slug, repo, pr, head)
    try:
        write_head(project, pr, new)
    except (OSError, state.StateError) as e:
        raise Failed("pushed head %s but did not record it: %s" % (new, e))
    return "pushed at %s head %s" % (base_tip, new)


def main(repo, pr, project, base_branch, base_tip):
    try:
        print("refresh: #%s %s" % (pr, refresh(repo, pr, project, base_branch, base_tip)))
    except Skip as e:
        print("merge.py refresh: #%s skipped: %s" % (pr, e), file=sys.stderr)
    except Failed as e:
        print("refresh: #%s failed at %s: %s" % (pr, base_tip, e))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:6]))
