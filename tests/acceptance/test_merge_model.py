"""State-machine model of scripts/merge (tests/acceptance/models/merge.json).

The world is three project dirs and a logging `gh` stub. Project `a` sits under a REPO.md with
`baseBranch: main` and Auto-merge on, project `b` under a REPO.md with neither, and project `c` holds
only a task graph no reader accepts. Projects `a` and `b` each hold what merge-message prepare reads
for PR 12, a run log with a checks-failed decline of PR 12 at PIN, and a checkpoint recording PIN.

A state is the list of gh calls the stub logged, with every argument, and the files of the three
projects: the states after a call differ only in those calls, in a merge-body file left in project
`a`'s reports/ (which the stub locks when STUB_LOCK is set), and in project `a`'s checkpoint.json.
Inputs pick the project and set the stub's answers through STUB_* variables, so every call starts
from `idle`; the model covers no second call on a world.
"""
import json
import os
import re
import shlex
import stat
import unittest

import ghstub
from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_merge_message import GRAPH_HEADER, REPO, pr_body

PIN = "a" * 40
OTHER = "b" * 40
NEW = "c" * 40
TIP = "d" * 40
TITLE = "chore: \"merge\" $(touch pwned) it's"
TRAILER = "Co-Authored-By: A \"B\" $(id) <a@example.invalid>"
CHECKS = f"0:#12: qualified at {OTHER} (checks passed)"
TICKET = "tickets/ENG-091-x.md"
LOG = "reports/run-20261220-0900.md"
CHECKPOINT = {"openPRs": {"12": {"headSha": PIN}}}
PROJECT_FILES = {
    "PROJECT.md": "---\nslug: test\nidPrefix: ENG\n---\n",
    "TASK-GRAPH.md": "# Task graph\n\n" + GRAPH_HEADER
                     + f"| ENG-091 | x | none | | scripts | low | | | b | | in_review | 0 | 12 | {TICKET} |\n",
    TICKET: "# ENG-091: x\n\n- **Type**: Chore\n- **Milestone**: none\n- **Source**: GitHub issue #86\n\n"
            "## Context\n\nbody\n",
    LOG: f"09:01 needs-you: #12 not auto-merged: checks-failed ci red head {PIN}\n",
    "checkpoint.json": json.dumps(CHECKPOINT),
}
A_REPO_MD = "---\nhost: github.com\nbaseBranch: main\nautoMerge:\n  maxMergeRisk: high\n  requireChecks: true\n---\n"
B_REPO_MD = "---\nhost: github.com\n---\n"
FILES = {
    "a/REPO.md": A_REPO_MD,
    **{"a/projects/test/" + rel: text for rel, text in PROJECT_FILES.items()},
    "b/REPO.md": B_REPO_MD,
    **{"b/projects/test/" + rel: text for rel, text in PROJECT_FILES.items()},
    "c/projects/test/TASK-GRAPH.md": "# Task graph\n\n" + GRAPH_HEADER + "| ENG-9 | x | y |\n",
}
BODY = re.compile(r"a/projects/test/reports/pr-12-merge-body-[0-9]+\.md")

PREPARE = ["pr", "view", "12", "--repo", REPO, "--json", "title,body"]  # what the shell version ran
PR_REST = ["api", "--hostname", "github.com", "repos/owner/repo/pulls/12"]
BASE = ["pr", "view", "12", "--repo", REPO, "--json", "baseRefName", "-q", ".baseRefName"]
READY = ["pr", "ready", "12", "--repo", REPO]
MERGE = ["pr", "merge", "12", "--repo", REPO, "--squash", "--match-head-commit", PIN, "--admin",
         "--subject", TITLE, "--body-file", "<body>"]
HEAD = ["pr", "view", "12", "--repo", REPO, "--json", "headRefOid", "-q", ".headRefOid"]
RISK = ["pr", "view", "12", "--repo", REPO, "--json", "body"]
STALE = ["pr", "view", "12", "--repo", REPO, "--json", "state,headRefOid", "-q", '.state + " " + .headRefOid']
REFRESH = ["pr", "view", "12", "--repo", REPO, "--json", "state,headRefOid,baseRefName"]
MERGED = [PREPARE, BASE, READY, MERGE]
MERGE_REST = ["api", "--hostname", "github.com", "-X", "PUT", "repos/owner/repo/pulls/12/merge",
              "-f", "merge_method=squash", "-f", "sha=" + PIN, "-f", "commit_title=" + TITLE,
              "-F", "commit_message=@<body>"]


class MergeModel(ModelCase):
    MODEL = "merge"
    with_state = False

    def project(self, name):
        return os.path.join(self.s.root, "w", name, "projects", "test")

    @property
    def calls_log(self):
        return os.path.join(self.s.root, "gh-calls")

    def write_stub(self):
        view = os.path.join(self.s.root, "gh-view.json")
        with open(view, "w") as f:
            json.dump(ghstub.rest_pr(TITLE, pr_body(), sha="@head@"), f)
        calls, reports = shlex.quote(self.calls_log), shlex.quote(os.path.join(self.project("a"), "reports"))
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {calls}; echo >> {calls}\n"
                    'head=${STUB_HEAD:-' + PIN + '}\n'
                    'case "$1 $2 $*" in\n'
                    "  'pr ready'*) [ -z \"$STUB_READY\" ] || { echo 'not allowed to ready' >&2; exit 1; } ;;\n"
                    f"  'pr merge'*|*pulls/12/merge*) [ -z \"$STUB_LOCK\" ] || chmod 500 {reports}\n"
                    "    [ -z \"$STUB_MERGE\" ] || { echo 'head commit mismatch' >&2; exit 1; } ;;\n"
                    "  *'state,headRefOid -q'*) echo \"OPEN $head\" ;;\n"
                    "  *state,headRefOid,baseRefName*) [ -z \"$STUB_VIEW\" ] || { echo 'HTTP 404' >&2; exit 1; }\n"
                    "    printf '{\"state\": \"OPEN\", \"headRefOid\": \"%s\", \"baseRefName\": \"main\"}\\n' \"$head\" ;;\n"
                    "  *headRefOid*) echo \"$head\" ;;\n"
                    "  *baseRefName*) [ \"${STUB_BASE:-main}\" != fail ] || exit 1; echo \"${STUB_BASE:-main}\" ;;\n"
                    f"  *) [ -z \"$STUB_VIEW\" ] || exit 1; base=main\n"
                    # From the second PR read on, the PR as merge.py run sees it.
                    f"    if [ \"$(grep -c 'pulls/12.$' {calls})\" -gt 1 ]; then base=${{STUB_BASE:-main}}; fi\n"
                    "    [ $base != fail ] || exit 1\n"
                    f"    sed \"s/@head@/$head/; s/\\\"ref\\\": \\\"main\\\"/\\\"ref\\\": \\\"$base\\\"/\" {shlex.quote(view)} ;;\n"
                    "esac\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def state_idle(self):
        self.write_stub()
        for rel, text in FILES.items():
            path = os.path.join(self.s.root, "w", rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(text)
        reports = os.path.join(self.project("a"), "reports")
        os.chmod(reports, 0o755)
        self.addCleanup(os.chmod, reports, 0o755)

    def logged(self):
        if not os.path.exists(self.calls_log):
            return []
        with open(self.calls_log) as f:
            calls = [line.rstrip("\x1f").split("\x1f") for line in f.read().splitlines()]
        shell = {"refresh": [REFRESH], "qualify": [RISK, STALE]}.get(self.sub, [PREPARE, BASE, HEAD])
        calls = [shell.pop(0) if c == PR_REST and shell else c for c in calls]
        prefix = re.escape(os.path.join(self.s.root, "w") + os.sep)
        calls = [[re.sub("^(commit_message=@)?" + prefix + BODY.pattern + "$", r"\1<body>", a) for a in c] for c in calls]
        return [MERGE if c == MERGE_REST else c for c in calls]

    def tree(self):
        top = os.path.join(self.s.root, "w")
        found = {}
        for base, _, names in os.walk(top):
            for name in names:
                path = os.path.join(base, name)
                with open(path) as f:
                    found[os.path.relpath(path, top)] = f.read()
        return found

    def holds(self, calls, kept=False, head=PIN):
        """The stub logged exactly `calls`; the projects hold FILES, plus a merge body ending in the
        trailer when `kept` (in a locked reports/), with project `a`'s checkpoint recording `head`."""
        if self.logged() != calls:
            return False
        found = self.tree()
        bodies = [rel for rel in found if BODY.fullmatch(rel)]
        if len(bodies) != int(kept) or (kept and not found.pop(bodies[0]).endswith("\n\n" + TRAILER + "\n")):
            return False
        mode = stat.S_IMODE(os.stat(os.path.join(self.project("a"), "reports")).st_mode)
        if mode != (0o500 if kept else 0o755):
            return False
        want = dict(FILES)
        if head != PIN:
            checkpoint = found.pop("a/projects/test/checkpoint.json", "")
            want.pop("a/projects/test/checkpoint.json")
            if json.loads(checkpoint or "null") != {"openPRs": {"12": {"headSha": head}}}:
                return False
        return found == want

    def is_idle(self): return self.holds([])
    def is_prepare_read(self): return self.holds([PREPARE])
    def is_base_read(self): return self.holds([PREPARE, BASE])
    def is_ready_refused(self): return self.holds([PREPARE, BASE, READY])
    def is_merge_refused(self): return self.holds(MERGED + [HEAD])
    def is_merged(self): return self.holds(MERGED)
    def is_merged_body_kept(self): return self.holds(MERGED, kept=True)
    def is_merge_refused_body_kept(self): return self.holds(MERGED + [HEAD], kept=True)
    def is_risk_read(self): return self.holds([RISK])
    def is_qualified(self): return self.holds([RISK, STALE])
    def is_refresh_read(self): return self.holds([REFRESH])
    def is_head_recorded(self): return self.holds([REFRESH], head=NEW)

    def state_prepare_read(self): self.fail("only idle is built")
    state_base_read = state_ready_refused = state_merge_refused = state_merged = state_prepare_read
    state_merged_body_kept = state_merge_refused_body_kept = state_risk_read = state_prepare_read
    state_qualified = state_refresh_read = state_head_recorded = state_prepare_read

    def call(self, *argv, **stub):
        self.sub = argv[0] if argv else None
        return list(argv), {"env": {"STUB_" + k.upper(): v for k, v in stub.items()}}

    def run_input(self, project="a", pin=PIN, method="squash", admin="true", **stub):
        return self.call("run", REPO, "12", self.project(project), method, pin, admin, TRAILER, **stub)

    def input_run_merged(self): return self.run_input()
    def input_run_prepare_fails(self): return self.run_input(view="fail")
    def input_run_base_read_fails(self): return self.run_input(base="fail")
    def input_run_base_differs(self): return self.run_input(base="eng-1-parent")
    def input_run_no_base_branch(self): return self.run_input("b")
    def input_run_ready_fails(self): return self.run_input(ready="1")
    def input_run_merge_fails(self): return self.run_input(merge="1")
    def input_run_head_moved(self): return self.run_input(merge="1", head=OTHER)
    def input_run_clean_fails(self): return self.run_input(lock="1")
    def input_run_merge_and_clean_fail(self): return self.run_input(lock="1", merge="1")

    def qualify(self, project="a", gate="pass", checks=CHECKS):
        return self.call("qualify", REPO, "12", self.project(project), "batch",
                         os.path.join(self.project(project), "reports", "run-20261220-1000.md"), gate, checks)

    def input_qualify_pass(self): return self.qualify()
    def input_qualify_gate_fails(self): return self.qualify(gate="fail")
    def input_qualify_off(self): return self.qualify("b")
    def input_qualify_checks_none(self): return self.qualify(checks="none")

    def input_open(self): return self.call("open", self.project("a"))
    def input_open_unreadable(self): return self.call("open", self.project("c"))

    def decline(self, cls, *rest):
        return self.call("decline", self.project("a"), "12", cls, *rest)

    def input_decline_new(self): return self.decline("risk", "medium > low", NEW)
    def input_decline_repeat(self): return self.decline("checks-failed", "", PIN)
    def input_decline_faked_head(self): return self.decline("risk", "x head deadbee")

    def refresh(self, pr="12", **stub):
        return self.call("refresh", REPO, pr, self.project("a"), "main", TIP, **stub)

    def input_refresh_recorded(self): return self.refresh(head=NEW)
    def input_refresh_view_fails(self): return self.refresh(view="fail")
    def input_refresh_skip(self): return self.refresh("13")

    def input_usage_none(self): return self.call()
    def input_usage_unknown(self): return self.call("merge", REPO, "12", self.project("a"))
    def input_usage_run_count(self): return self.call("run", REPO, "12", self.project("a"), "squash", PIN)
    def input_usage_bad_method(self): return self.run_input(method="fast")
    def input_usage_bad_pin(self): return self.run_input(pin=PIN[:6])
    def input_usage_bad_admin(self): return self.run_input(admin="yes")
    def input_usage_pr_zero(self):
        return self.call("run", REPO, "0", self.project("a"), "squash", PIN, "true", TRAILER)
    def input_usage_no_project_dir(self): return self.run_input("gone")

    def input_usage_trailer_newline(self):
        return self.call("run", REPO, "12", self.project("a"), "squash", PIN, "true", "a\nb")

    def input_usage_trailer_cr(self):
        return self.call("run", REPO, "12", self.project("a"), "squash", PIN, "true", "a\rb")

    def input_usage_bad_class(self): return self.decline("flaky")
    def input_usage_bad_head(self): return self.decline("risk", "x", PIN.upper())
    def input_usage_detail_newline(self): return self.decline("risk", "a\nb")
    def input_usage_detail_cr(self): return self.decline("risk", "a\rb")
    def input_usage_decline_pr(self): return self.call("decline", self.project("a"), "12a", "risk")
    def input_usage_qualify_repo(self):
        return self.call("qualify", "owner/repo", "12", self.project("a"), "batch", "x.md", "pass", CHECKS)

    def input_usage_bad_caller(self):
        return self.call("qualify", REPO, "12", self.project("a"), "drive", "x.md", "pass", CHECKS)

    def input_usage_empty_log(self):
        return self.call("qualify", REPO, "12", self.project("a"), "batch", "", "pass", CHECKS)

    def input_usage_bad_gate(self):
        return self.call("qualify", REPO, "12", self.project("a"), "batch", "x.md", "maybe", CHECKS)

    def input_usage_bad_checks(self):
        return self.call("qualify", REPO, "12", self.project("a"), "batch", "x.md", "pass", "x:0")

    def input_usage_checks_newline(self):
        return self.call("qualify", REPO, "12", self.project("a"), "batch", "x.md", "pass", "0:a\rb")

    def input_usage_qualify_pr(self):
        return self.call("qualify", REPO, "x", self.project("a"), "batch", "x.md", "pass", CHECKS)

    def input_usage_refresh_repo(self): return self.call("refresh", "github.com/owner", "12", self.project("a"),
                                                         "main", TIP)
    def input_usage_empty_branch(self): return self.call("refresh", REPO, "12", self.project("a"), "", TIP)
    def input_usage_bad_tip(self): return self.call("refresh", REPO, "12", self.project("a"), "main", "main")

    def input_usage_refresh_reads(self):
        argv, _ = self.refresh()
        return argv, {"env": {"CODE_FACTORY_REFRESH_READS": "0"}}

    def input_usage_refresh_interval(self):
        argv, _ = self.refresh()
        return argv, {"env": {"CODE_FACTORY_REFRESH_INTERVAL": "-1"}}

    def input_usage_open_count(self): return self.call("open", self.project("a"), "x")
    def input_usage_open_no_project(self): return self.call("open", self.project("gone"))


# The sh impl runs the historical merge.sh, which accepts a carriage return in the trailer and the
# detail; only the py impl holds these rows.
for _id in ("usage_trailer_cr", "usage_detail_cr"):
    delattr(MergeModel, "test_sh_" + _id)


class ModelOriginTest(unittest.TestCase):
    def test_the_live_merge_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "merge.sh")))


if __name__ == "__main__":
    unittest.main()
