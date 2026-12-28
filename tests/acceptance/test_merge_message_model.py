"""State-machine model of scripts/merge-message (tests/acceptance/models/merge-message.json).

A state is the whole world a call reads: the stub `gh` and the PR it prints, the project dir's files
other than reports/, and reports/ itself (its file names and mode). Builders write that world and a
predicate holds only when the world equals it, so states are disjoint by construction. The `prepared`
state holds any non-empty set of `pr-12-merge-body-<n>.md` files beside the others, because `next` picks
the number.

Every `prepare` and `clean` call runs with a `sitecustomize` that silences Python's traceback, so a crash
inside the body builder leaves one stdout line and an empty stderr under either impl, and with
PYTHONUTF8 so a ticket file that is not UTF-8 fails the same way under any locale.
"""
import json
import os
import re
import stat
import unittest
from collections import namedtuple

import ghstub
from modelcheck import ModelCase
from test_merge_message import GRAPH_HEADER, REPO, TITLE, pr_body

World = namedtuple("World", "view gh_code files reports mode bodies")

TICKET_PATH = "tickets/ENG-091-x.md"
PROJECT = "---\nslug: test\nidPrefix: ENG                     # ticket ids\n---\n"
TICKET = ("# ENG-091: x\n\n- **Type**: Chore\n- **Milestone**: none\n- **Source**: GitHub issue #86\n\n"
          "## Context\n\nbody\n")
BASE_REPORTS = frozenset({"pr-12-stale-body-4.md", "pr-123-merge-body-1.md", "pr-1-merge-body-2.md"})
STALE_BODIES = ("pr-12-merge-body-3.md", "pr-12-merge-body-5.md")
BODY_NAME = re.compile(r"pr-12-merge-body-\d+\.md")
QUIET = "import sys\nsys.excepthook = lambda *args: None\n"


def graph(pr="12"):
    return ("# Task graph\n\n" + GRAPH_HEADER + f"| ENG-091 | x | none | | commands | standard | | | b | "
            f"| in_review | 0 | {pr} | {TICKET_PATH} |\n")


def view(title=TITLE, body=None):
    return json.dumps(ghstub.rest_pr(title, pr_body() if body is None else body)).encode()


FILES = {"PROJECT.md": PROJECT.encode(), "TASK-GRAPH.md": graph().encode(), TICKET_PATH: TICKET.encode()}
BASE = World(view(), 0, FILES, BASE_REPORTS, 0o755, False)


def without(name):
    return {rel: data for rel, data in FILES.items() if rel != name}


WORLDS = {
    "ready": BASE,
    "prepared": BASE._replace(bodies=True),
    "stuck-bodies": BASE._replace(reports=BASE_REPORTS | {STALE_BODIES[0]}, mode=0o500),
    "gh-fails": BASE._replace(gh_code=1),
    "empty-title": BASE._replace(view=view(title="")),
    "no-profile": BASE._replace(files=without("PROJECT.md")),
    "no-graph": BASE._replace(files=without("TASK-GRAPH.md")),
    "no-row": BASE._replace(files={**FILES, "TASK-GRAPH.md": graph("13").encode()}),
    "no-ticket-file": BASE._replace(files=without(TICKET_PATH)),
    "ticket-bytes": BASE._replace(files={**FILES, TICKET_PATH: b"\xff\xfe not utf-8\n"}),
    "no-risk": BASE._replace(view=view(body=pr_body(risk="low risk"))),
    "counter-fails": BASE._replace(mode=0o300),
    "reports-readonly": BASE._replace(mode=0o500),
}


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class MergeMessageModel(ModelCase):
    MODEL = "merge-message"
    with_state = False

    def gh_stub(self, code):
        return ("#!/usr/bin/env bash\n"
                f"printf '%s\\n' \"$*\" >> {os.path.join(self.s.root, 'gh-calls')}\n"
                f"cat {os.path.join(self.s.root, 'gh-view.json')}\n"
                f"exit {code}\n")

    def build(self, name):
        world = WORLDS[name]
        write(os.path.join(self.s.root, "gh-view.json"), world.view)
        stub = os.path.join(self.s.root, "bin", "gh")
        write(stub, self.gh_stub(world.gh_code).encode())
        os.chmod(stub, os.stat(stub).st_mode | stat.S_IXUSR)
        for rel, data in world.files.items():
            write(os.path.join(self.s.project, rel), data)
        reports = os.path.join(self.s.project, "reports")
        os.makedirs(reports)
        for report in world.reports | (set(STALE_BODIES) if world.bodies else set()):
            write(os.path.join(reports, report), b"")
        self.addCleanup(os.chmod, reports, 0o755)
        os.chmod(reports, world.mode)

    def holds(self, name):
        world = WORLDS[name]
        reports = os.path.join(self.s.project, "reports")
        stub = os.path.join(self.s.root, "bin", "gh")
        view_path = os.path.join(self.s.root, "gh-view.json")
        with open(stub) as f, open(view_path, "rb") as v:
            if f.read() != self.gh_stub(world.gh_code) or v.read() != world.view:
                return False
        found = {}
        for base, dirs, names in os.walk(self.s.project):
            if base == reports:
                dirs[:] = []
                continue
            for item in names:
                path = os.path.join(base, item)
                with open(path, "rb") as f:
                    found[os.path.relpath(path, self.s.project)] = f.read()
        if found != world.files:
            return False
        mode = stat.S_IMODE(os.stat(reports).st_mode)
        os.chmod(reports, 0o700)
        try:
            listed = set(os.listdir(reports))
        finally:
            os.chmod(reports, mode)
        extra = listed - world.reports
        if world.bodies:
            return mode == world.mode and listed >= world.reports and bool(extra) and all(
                BODY_NAME.fullmatch(item) for item in extra)
        return mode == world.mode and listed == world.reports

    def state_ready(self): self.build("ready")
    def state_prepared(self): self.build("prepared")
    def state_stuck_bodies(self): self.build("stuck-bodies")
    def state_gh_fails(self): self.build("gh-fails")
    def state_empty_title(self): self.build("empty-title")
    def state_no_profile(self): self.build("no-profile")
    def state_no_graph(self): self.build("no-graph")
    def state_no_row(self): self.build("no-row")
    def state_no_ticket_file(self): self.build("no-ticket-file")
    def state_ticket_bytes(self): self.build("ticket-bytes")
    def state_no_risk(self): self.build("no-risk")
    def state_counter_fails(self): self.build("counter-fails")
    def state_reports_readonly(self): self.build("reports-readonly")

    def is_ready(self): return self.holds("ready")
    def is_prepared(self): return self.holds("prepared")
    def is_stuck_bodies(self): return self.holds("stuck-bodies")
    def is_gh_fails(self): return self.holds("gh-fails")
    def is_empty_title(self): return self.holds("empty-title")
    def is_no_profile(self): return self.holds("no-profile")
    def is_no_graph(self): return self.holds("no-graph")
    def is_no_row(self): return self.holds("no-row")
    def is_no_ticket_file(self): return self.holds("no-ticket-file")
    def is_ticket_bytes(self): return self.holds("ticket-bytes")
    def is_no_risk(self): return self.holds("no-risk")
    def is_counter_fails(self): return self.holds("counter-fails")
    def is_reports_readonly(self): return self.holds("reports-readonly")

    def call(self, *argv):
        quiet = os.path.join(self.s.root, "quiet", "sitecustomize.py")
        write(quiet, QUIET.encode())
        return list(argv), {"env": {"PYTHONPATH": os.path.dirname(quiet), "PYTHONUTF8": "1"}}

    def prepare(self, method="squash", *trailer, repo=REPO, pr="12", project=None):
        return self.call("prepare", repo, pr, project or self.s.project, method, *trailer)

    def input_prepare(self): return self.prepare()
    def input_prepare_merge_trailer(self): return self.prepare("merge", "Co-Authored-By: A <a@example.invalid>")
    def input_prepare_rebase(self): return self.prepare("rebase")
    def input_clean(self): return self.call("clean", self.s.project, "12")
    def input_usage_none(self): return self.call()
    def input_usage_unknown_subcommand(self): return self.call("show", REPO, "12", self.s.project, "squash")
    def input_usage_missing_method(self): return self.call("prepare", REPO, "12", self.s.project)
    def input_usage_bad_pr(self): return self.prepare(pr="x12")
    def input_usage_bad_method(self): return self.prepare("fast-forward")
    def input_usage_no_project_dir(self): return self.prepare(project=self.s.project + "-gone")
    def input_usage_trailer_newline(self): return self.prepare("squash", "a\nb")
    def input_usage_clean_no_pr(self): return self.call("clean", self.s.project)
    def input_usage_empty_repo(self): return self.prepare(repo="")


if __name__ == "__main__":
    unittest.main()
