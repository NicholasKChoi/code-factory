#!/usr/bin/env python3
"""Repairs the base branches and the stack footers of one stack of open PRs, for the clean rebase after a
merge and after the rebase agent (rebases.py). Stdlib only.

Usage: stack.py <host/owner/repo> <project-dir> <base> <pr>...
  <project-dir>  holds PROJECT.md, whose `stackMarker` delimits the footer
  <base>         the branch the lowest PR sits on
  <pr>...        every open PR of the stack, bottom-up

Reads every PR first (REST, ghapi.py): when a read fails, a PR is not open, or PROJECT.md has no
`stackMarker`, prints one line `failed: <why>` and changes nothing. Then for each PR, bottom-up, with
pr.py's own `base` and `footer` and their output lines: its base becomes the branch of the PR below it
(<base> for the lowest), and its footer the block agents/tech-lead.md (PR body) gives: `<!-- <stackMarker> -->`
and every PR of the stack, this one marked `->`. The body above the marker is kept. A failed one prints
`failed: #<pr> <base|footer>: <why>`, and the rest go on.
Exit 0: all done. 1: a `failed:` line was printed. 2: usage (argument count, a bad or repeated pr, no
project dir, an invalid base branch name), with a stderr message and no gh call.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402
import pr as prs_api  # noqa: E402

USAGE = "usage: stack.py <host/owner/repo> <project-dir> <base> <pr>..."


def footer_text(marker, prs, this):
    return "<!-- %s -->\n### Stack\n\nMerge bottom-up (this PR marked `->`):\n\n%s" % (
        marker, "".join("- %s#%s\n" % ("-> " if p == this else "", p) for p in prs))


def repair(repo, project, base, prs):
    try:
        marker = model.read_fields(os.path.join(project, "PROJECT.md"))[0].get("stackMarker", ("", 0))[0]
    except (OSError, ValueError) as e:
        raise prs_api.Failed("failed: cannot read PROJECT.md: %s" % e)
    if not marker:
        raise prs_api.Failed("failed: PROJECT.md has no stackMarker")
    found = [prs_api.view(repo, pr) for pr in prs]
    for pr, now in zip(prs, found):
        if now["state"] != "OPEN":
            raise prs_api.Failed("failed: #%s is %s" % (pr, now["state"]))
    code = 0
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "footer")
        for pr, below in zip(prs, [base] + [p["headRefName"] for p in found]):
            with open(path, "w") as f:
                f.write(footer_text(marker, prs, pr))
            for part, args in (("base", (repo, pr, below)), ("footer", (repo, pr, marker, path))):
                try:
                    getattr(prs_api, part)(*args)
                except prs_api.Failed as e:
                    code = 1
                    print("failed: #%s %s: %s" % (pr, part, str(e).removeprefix("failed: ")))
    return code


def problem(argv):
    if len(argv) < 4:
        return "too few arguments"
    project, base, prs = argv[1], argv[2], argv[3:]
    if not all(prs_api.NUMBER.fullmatch(p) for p in prs) or len(set(prs)) != len(prs):
        return "not a list of different PR numbers: " + " ".join(prs)
    if not os.path.isdir(project):
        return "no project dir: " + project
    if base.startswith("-") or subprocess.run(["git", "check-ref-format", "--branch", base], capture_output=True).returncode:
        return "not a usable branch name: " + base
    return None


def main(argv):
    why = problem(argv)
    if why:
        print("stack.py: %s\n%s" % (why, USAGE), file=sys.stderr)
        return 2
    try:
        return repair(argv[0], argv[1], argv[2], argv[3:])
    except prs_api.Failed as e:
        print(e)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
