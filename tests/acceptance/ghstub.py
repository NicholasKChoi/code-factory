"""A fake `gh` that answers REST pull request reads from PRs written with `gh pr --json` field names."""
import json
import os
import shlex

STUB = '''#!/usr/bin/env python3
import json, os, re, sys, urllib.parse
here = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[1:]
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(argv) + "\\n")
with open(os.path.join(here, "gh-answers")) as f:
    answers = json.load(f)


def rest(p, single):
    if not isinstance(p, dict) or "number" not in p:
        return p
    n = p["number"]
    out = {"number": n, "state": "open" if p["state"] == "OPEN" else "closed", "draft": p["isDraft"],
           "merged_at": p.get("mergedAt"), "head": {"ref": p["headRefName"], "sha": p.get("headRefOid", "f" * 40)},
           "base": {"ref": p["baseRefName"]}, "title": p.get("title", "t"), "body": p.get("body"),
           "labels": p.get("labels", [])}
    if single:
        out["merged"] = p["state"] == "MERGED"
        out["mergeable_state"] = p["mergeStateStatus"].lower()
    return out


def reply(code, out):
    sys.stdout.buffer.write((out if isinstance(out, str) else json.dumps(out)).encode("utf-8", "surrogateescape"))
    sys.stdout.flush()
    sys.exit(code)


code, listed = answers["list"]
prs = listed if isinstance(listed, list) else []


def view(n):
    if "view:" + n in answers:
        return answers["view:" + n]
    found = [p for p in prs if str(p["number"]) == n]
    return [0, found[0]] if found else [1, "no answer for " + n]


if argv[:2] == ["pr", "view"]:
    code, out = view(argv[2])
    reply(code, {k: out.get(k) for k in argv[argv.index("--json") + 1].split(",")} if isinstance(out, dict) else out)
if argv[0] != "api":
    reply(1, "GraphQL is not available")
path = argv[-1]
for part, body in answers.get("checks", {}).items():
    if part + "?" in path:
        reply(0, body)
one = re.search(r"/pulls/(\\d+)$", path)
if one:
    code, out = view(one.group(1))
    reply(code, rest(out, True))
query = dict(urllib.parse.parse_qsl(path.partition("?")[2]))
if not isinstance(listed, list):
    reply(code, listed)
if query["state"] == "open":
    prs = [p for p in prs if p["state"] == "OPEN"]
if "base" in query:
    prs = [p for p in prs if p["baseRefName"] == query["base"]]
size, page = int(query["per_page"]), int(query["page"])
reply(code, [rest(p, False) for p in prs[size * (page - 1):size * page]])
'''


def rest_pr(title="t", body="", sha="f" * 40, number=12, state="OPEN"):
    """GitHub's whole REST answer for one PR, for a stub that prints a fixed answer."""
    return {"number": number, "state": "open" if state == "OPEN" else "closed", "draft": True,
            "merged": state == "MERGED", "merged_at": None,
            "head": {"ref": "b", "sha": sha}, "base": {"ref": "main"}, "title": title, "body": body,
            "labels": [], "mergeable_state": "clean"}


def write_prs(path, rows):
    """Writes what pr_arms serves: rows of (number, head, base, merge state, author), the last two optional.
    Each PR has GitHub's REST fields and the `gh pr list --json` ones, so either reader can use it."""
    listed = []
    for number, head, base, *rest in rows:
        state, author = [*rest, *["CLEAN", "me"][len(rest):]]
        pr = dict(rest_pr(number=number), head={"ref": head, "sha": "f" * 40}, base={"ref": base},
                  mergeable_state=state.lower(), user={"login": author},
                  headRefName=head, baseRefName=base, mergeStateStatus=state)
        with open("%s-%d" % (path, number), "w") as f:
            json.dump(pr, f)
        listed.append(pr)
    with open(path, "w") as f:
        json.dump(listed, f)


def pr_arms(path, hook):
    """The arms of a bash `case "$*" in`: the signed-in user `me`, one PR, and the PR list. The file `hook`,
    when it exists, runs before the list is printed."""
    path, hook = shlex.quote(path), shlex.quote(hook)
    return ("  api*' user') echo '{\"login\": \"me\"}' ;;\n"
            f"  */pulls/[0-9]*) all=\"$*\"; cat {path}-\"${{all##*/}}\" ;;\n"
            f"  *) [ ! -f {hook} ] || bash {hook} >&2; cat {path} ;;\n")


def author(login="owner", association="OWNER", kind="User"):
    """The author fields GitHub puts on an issue, comment, or review."""
    return {"user": {"login": login, "type": kind}, "author_association": association}


def rest_issue(number, login="owner", association="OWNER", kind="User", **more):
    """GitHub's REST object for one issue, opened by the repo owner unless an author is named."""
    return {"number": number, "title": "issue %s" % number, "state": "open", "body": "body %s" % number,
            "labels": [], **author(login, association, kind), **more}


def rest_comment(ident, login="owner", association="OWNER", kind="User", body="c"):
    """GitHub's REST object for one issue comment."""
    return {"id": ident, "body": body, **author(login, association, kind)}


TRUST_STUB = '''#!/usr/bin/env python3
import json, os, re, sys, urllib.parse
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "gh-calls"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
with open(os.path.join(here, "gh-answers")) as f:
    answers = json.load(f)
path, _, query = sys.argv[-1].partition("?")
query = dict(urllib.parse.parse_qsl(query))


def reply(code, out):
    (sys.stderr if code else sys.stdout).write(out if isinstance(out, str) else json.dumps(out))
    sys.exit(code)


def page(code, rows):
    size, n = int(query["per_page"]), int(query["page"])
    reply(code, rows[size * (n - 1):size * n] if isinstance(rows, list) else rows)


m = re.search(r"/collaborators/([^/]+)/permission$", path)
if m:
    reply(*answers["permissions"].get(urllib.parse.unquote(m.group(1)), [1, "HTTP 404: Not Found"]))
m = re.search(r"/issues/(\\d+)/comments$", path)
if m:
    page(0, answers["comments"].get(m.group(1), []))
m = re.search(r"/issues/(\\d+)$", path)
if m:
    reply(*answers["views"].get(m.group(1), [1, "HTTP 404: Not Found"]))
if path.endswith("/issues") and query.get("state") == "open":
    page(*answers["list"])
reply(1, "no answer for " + sys.argv[-1])
'''


def stub_trust(bin_dir, issues=(), views=None, permissions=None, comments=None, code=0):
    """Installs a gh in bin_dir that answers over REST: the open issue list `issues` (exit `code`), one issue
    by number from `views` ({n: issue, or [exit code, output]}), `collaborators/<login>/permission` from
    `permissions` ({login: permission, or [exit code, output]}; a login not named fails with HTTP 404), and
    an issue's comments from `comments` ({n: [comment]}). Every call is logged for calls()."""
    def pair(v, wrap):
        return v if isinstance(v, list) else [0, wrap(v)]
    answers = {"list": [code, list(issues)],
               "views": {str(n): pair(v, lambda x: x) for n, v in (views or {}).items()},
               "permissions": {k: pair(v, lambda x: {"permission": x}) for k, v in (permissions or {}).items()},
               "comments": {str(n): v for n, v in (comments or {}).items()}}
    with open(os.path.join(bin_dir, "gh-answers"), "w") as f:
        json.dump(answers, f)
    path = os.path.join(bin_dir, "gh")
    with open(path, "w") as f:
        f.write(TRUST_STUB)
    os.chmod(path, 0o755)


def stub_issues(scratch, *numbers, prs=(), code=0):
    """Makes the scratch's gh list these open issues, each opened by the repo owner, and `prs` as GitHub lists
    open pull requests among them, over REST and to `gh issue list` alike. A number that is not an int makes
    both answers unusable."""
    rows = [rest_issue(n) for n in numbers] + [{"number": n, "pull_request": {}} for n in prs]
    listed = json.dumps(rows) if all(isinstance(n, int) for n in numbers) else str(numbers[0])
    path = os.path.join(scratch.root, "bin", "gh")
    with open(path, "w") as f:
        f.write('#!/usr/bin/env bash\ncase "$*" in\n'
                "  *' repos/owner/name/issues?state=open&per_page=100&page=1') printf '%%s\\n' %s ;;\n"
                "  'issue list '*) printf '%%s\\n' %s ;;\n  *) exit 1 ;;\nesac\nexit %d\n"
                % (shlex.quote(listed), shlex.quote("\n".join(map(str, numbers))), code))
    os.chmod(path, 0o755)


def rest_checks(entries):
    """{part of the REST path: answer} for checks written as `gh pr checks --json name,workflow,bucket` gives
    them. Each is its own workflow run with its own event, so two of one name both count."""
    ends = {"pass": "success", "fail": "failure", "cancel": "cancelled", "skipping": "skipped"}
    runs = [{"id": i, "name": e["name"], "status": "completed" if e["bucket"] in ends else "in_progress",
             "conclusion": ends.get(e["bucket"]), "details_url": f"https://github.com/o/r/actions/runs/{100 + i}/job/{200 + i}",
             "started_at": "2026-12-01T00:00:00Z",
             "check_suite": {"id": i}, "app": {"slug": "github-actions"}} for i, e in enumerate(entries)]
    workflows = [{"check_suite_id": i, "name": e["workflow"], "event": f"e{i}"} for i, e in enumerate(entries)]
    return {"/check-runs": {"check_runs": runs}, "/status": {"statuses": []},
            "/actions/runs": {"workflow_runs": workflows}}


def checks_cases(entries):
    """The arms of a bash `case "$*" in` that answer the reads of rest_checks."""
    return "".join(f"  *{part}*) printf '%s\\n' {shlex.quote(json.dumps(body))}; exit 0 ;;\n"
                   for part, body in rest_checks(entries).items())


def install(bin_dir):
    path = os.path.join(bin_dir, "gh")
    with open(path, "w") as f:
        f.write(STUB)
    os.chmod(path, 0o755)


def answer(bin_dir, listed, views=None, code=0, checks=()):
    """listed: the repo's PRs. views: {number: PR, or [exit code, output]} for one read alone. checks: what
    rest_checks takes, the same for every commit."""
    answers = {"list": [code, listed], "checks": rest_checks(checks)}
    for n, v in (views or {}).items():
        answers["view:%d" % n] = v if isinstance(v, list) else [0, v]
    with open(os.path.join(bin_dir, "gh-answers"), "w") as f:
        json.dump(answers, f)


def calls(bin_dir):
    path = os.path.join(bin_dir, "gh-calls")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f]
