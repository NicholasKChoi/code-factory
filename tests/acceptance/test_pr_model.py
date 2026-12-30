"""State-machine model of scripts/pr (tests/acceptance/models/pr.json).

A state is the world one call runs in: the PR's body and base and which gh calls fail (a fake gh that
logs every argv and applies a PATCH to what it stores), and whether the counter call `next` can name a
file (a readable `reports/`). A source state holds no gh call yet and no saved body. A result state
records one call's effect and is read from the gh log and from `reports/`: what was created, which PATCH
went out and with what, and which body was saved. Inputs that read no gh state (titles, usage errors,
a refused create) run from every state and leave it unchanged.
"""
import json
import os
import shlex
import stat
import unittest

import ghstub
from fixture import PLUGIN_ROOT, Scratch
from modelcheck import ModelCase, load_model
from test_pr import gh_call_problem
from test_merge_message import GRAPH_HEADER, REPO

SCRIPTS = os.path.join(PLUGIN_ROOT, "scripts")
MODEL = os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "pr.json")
SHA = "c" * 40
MARKER = "code-factory:stack"
FOOTER = f"<!-- {MARKER} -->\n---\nStack: #1, #2\n"
ABOVE = "## Summary\nhello\n\n"
OLD_BODY = ABOVE + f"<!-- {MARKER} -->\nStack: #9\n"
BODY_FILE_TEXT = "## Summary\nhello\n"
URL = "https://github.com/owner/repo/pull/57"
TICKETS = (
    ("ENG-1", "Feature", "Add a", "none"), ("ENG-2", "Bug", "first bug", "none"),
    ("ENG-3", "Chore", "Tidy c", "none"), ("ENG-4", "Docs", "Doc d", "none"),
    ("ENG-5", "Bug", "second bug", "none"), ("ENG-6", "Epic", "no valid type", "none"),
    ("ENG-0", "Bug", "wrong heading", "none"), ("ENG-8", "Bug", "milestone work", "M1"),
)
GH = f"""#!/usr/bin/env python3
import json, os, shutil, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(root, "gh.json")) as f:
    cfg = json.load(f)
args = sys.argv[1:]
with open(os.path.join(root, "gh-calls.jsonl"), "a") as f:
    f.write(json.dumps(args) + "\\n")


def boom(message):
    print(message, file=sys.stderr)
    sys.exit(1)


if args[:2] == ["pr", "create"] or "POST" in args:
    cfg["create"] == "ok" or boom("create boom")
    print(json.dumps({{"number": 57, "html_url": {URL!r}}}) if "POST" in args else {URL!r})
elif args[:2] == ["pr", "view"]:
    cfg["view"] == "ok" or boom("view boom")
    print(cfg["base"] if "baseRefName" in args else cfg["body"])
elif "PATCH" in args:
    cfg["api"] == "ok" or boom("patch boom")
    for arg in args:
        if arg.startswith("body=@"):
            shutil.copy(arg[len("body=@"):], os.path.join(root, "sent.md"))
        if arg.startswith("base="):
            cfg["base"] = arg[len("base="):]
    with open(os.path.join(root, "gh.json"), "w") as f:
        json.dump(cfg, f)
elif args[-1] == "repos/owner/repo/pulls/57":
    cfg["view"] == "ok" or boom("view boom")
    print(json.dumps({{**{ghstub.rest_pr(number=57)!r}, "body": cfg["body"], "base": {{"ref": cfg["base"]}}}}))
else:
    boom("unexpected gh call")
"""
DEFAULTS = {"create": "ok", "view": "ok", "api": "ok", "body": OLD_BODY, "base": "eng-1-parent",
            "readable": True}
SOURCES = {
    "ok": {},
    "no-marker": {"body": ABOVE},
    "empty-body": {"body": ""},
    "on-target": {"base": "main"},
    "gh-down": {"create": "fail", "view": "fail", "api": "fail"},
    "patch-down": {"api": "fail"},
    "no-next": {"api": "fail", "readable": False},
}
PATCH_HEAD = ["api", "--hostname", "github.com", "-X", "PATCH", "repos/owner/repo/pulls/57"]


def kind(call):
    """What one gh call does, in pr.sh's `gh pr` form or pr.py's REST form: create, view, or patch."""
    if call[:1] == ["pr"]:
        return call[1]
    return "create" if "POST" in call else "patch" if "PATCH" in call else "view"


class PrModel(ModelCase):
    MODEL = "pr"
    with_state = False

    def world(self, **over):
        s = self.s
        self.config_now = {**DEFAULTS, **over}
        self.reports = os.path.join(s.project, "reports")
        self.body_file = os.path.join(s.root, "body.md")
        self.footer_file = os.path.join(s.root, "footer.md")
        self.bad_project = os.path.join(s.root, "bad-project")
        self.saved_path = os.path.join(self.reports, "pr-57-stale-body-1.md")
        self.sent = os.path.join(s.root, "sent.md")
        self.log_path = os.path.join(s.root, "gh-calls.jsonl")
        os.makedirs(self.reports)
        os.makedirs(os.path.join(s.project, "tickets"))
        os.makedirs(self.bad_project)
        rows = ""
        for tid, kind, title, milestone in TICKETS:
            rel = f"tickets/{tid}.md"
            heading = tid
            with open(os.path.join(s.project, rel), "w") as f:
                f.write(f"# {heading}: {title}\n\n- **Type**: {kind}\n- **Milestone**: {milestone}\n")
            n = tid.split("-")[1] if tid != "ENG-0" else "7"
            rows += (f"| ENG-{n} | x | {milestone} | | commands | standard | | | eng-{n} | | in_review "
                     f"| 0 | | {rel} |\n")
        with open(os.path.join(s.project, "TASK-GRAPH.md"), "w") as f:
            f.write("# Task graph\n\n" + GRAPH_HEADER + rows)
        with open(os.path.join(self.bad_project, "TASK-GRAPH.md"), "w") as f:
            f.write("# Task graph\n\n" + GRAPH_HEADER + "| ENG-1 | x | none |\n")
        for path, text in ((self.body_file, BODY_FILE_TEXT), (self.footer_file, FOOTER),
                           (self.footer_file + ".bare", "no marker here\n")):
            with open(path, "w") as f:
                f.write(text)
        path = os.path.join(s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(GH)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        with open(os.path.join(s.root, "gh.json"), "w") as f:
            json.dump({k: v for k, v in self.config_now.items() if k != "readable"}, f)
        if not self.config_now["readable"]:
            os.chmod(self.reports, 0o300)
            self.addCleanup(os.chmod, self.reports, 0o755)

    def _assert_state_after(self, expected):
        super()._assert_state_after(expected)
        self.assertEqual([p for p in map(gh_call_problem, self.calls()) if p], [])

    def log(self, *argv):
        with open(self.log_path, "a") as f:
            f.write(json.dumps(list(argv)) + "\n")

    def calls(self):
        if not os.path.exists(self.log_path):
            return []
        with open(self.log_path) as f:
            return [json.loads(line) for line in f]

    def stored(self):
        with open(os.path.join(self.s.root, "gh.json")) as f:
            return {**json.load(f), "readable": os.access(self.reports, os.R_OK)}

    def saved(self):
        """The text of the saved body, or None. The path is probed, since an unreadable `reports/`
        cannot be listed."""
        try:
            with open(self.saved_path) as f:
                return f.read()
        except OSError:
            return None

    def sent_text(self):
        try:
            with open(self.sent) as f:
                return f.read()
        except OSError:
            return None

    def untouched(self, name):
        return (not self.calls() and self.saved() is None and self.sent_text() is None
                and self.stored() == {**DEFAULTS, **SOURCES[name]})

    def patch_is(self, call, *extra):
        return call[:6] == PATCH_HEAD and all(a in call for a in extra)

    def only_patch_failed(self, readable):
        calls = self.calls()
        patches = [c for c in calls if "PATCH" in c]
        return (len(patches) == 1 and calls[-1] == patches[0] and self.stored()["api"] == "fail"
                and self.saved() is None and self.stored()["readable"] is readable)

    def state_ok(self):
        self.world(**SOURCES["ok"])

    def is_ok(self):
        return self.untouched("ok")

    def state_no_marker(self):
        self.world(**SOURCES["no-marker"])

    def is_no_marker(self):
        return self.untouched("no-marker")

    def state_empty_body(self):
        self.world(**SOURCES["empty-body"])

    def is_empty_body(self):
        return self.untouched("empty-body")

    def state_on_target(self):
        self.world(**SOURCES["on-target"])

    def is_on_target(self):
        return self.untouched("on-target")

    def state_gh_down(self):
        self.world(**SOURCES["gh-down"])

    def is_gh_down(self):
        return self.untouched("gh-down")

    def state_patch_down(self):
        self.world(**SOURCES["patch-down"])

    def is_patch_down(self):
        return self.untouched("patch-down")

    def state_no_next(self):
        self.world(**SOURCES["no-next"])

    def is_no_next(self):
        return self.untouched("no-next")

    def state_created(self):
        self.world()
        self.log("pr", "create", "--repo", REPO, "--draft", "--base", "main", "--head", "eng-9")

    def is_created(self):
        calls = self.calls()
        return (len(calls) == 1 and kind(calls[0]) == "create"
                and self.stored()["create"] == "ok")

    def state_refused(self):
        self.world(view="fail")
        self.log("pr", "view", "57")

    def is_refused(self):
        calls = self.calls()
        return (len(calls) == 1 and kind(calls[0]) in ("view", "create")
                and self.stored()[kind(calls[0])] == "fail")

    def state_body_title(self):
        self.world()
        self.log(*PATCH_HEAD, "-F", "body=@" + self.body_file, "-f", "title=feat: Add a")
        self.write_sent(BODY_FILE_TEXT)

    def is_body_title(self):
        calls = self.calls()
        return (len(calls) == 1 and self.patch_is(calls[0], "body=@" + self.body_file, "title=feat: Add a")
                and self.sent_text() == BODY_FILE_TEXT and self.stored()["api"] == "ok")

    def state_body_only(self):
        self.world()
        self.log(*PATCH_HEAD, "-F", "body=@" + self.body_file)
        self.write_sent(BODY_FILE_TEXT)

    def is_body_only(self):
        calls = self.calls()
        return (len(calls) == 1 and self.patch_is(calls[0], "body=@" + self.body_file)
                and not any(a.startswith("title=") for a in calls[0])
                and self.sent_text() == BODY_FILE_TEXT and self.stored()["api"] == "ok")

    def state_footer_spliced(self):
        self.world()
        self.log("pr", "view", "57")
        self.log(*PATCH_HEAD, "-F", "body=@/tmp/new")
        self.write_sent(ABOVE + FOOTER)

    def is_footer_spliced(self):
        calls, old = self.calls(), self.stored()["body"]
        above = old[:old.find(f"<!-- {MARKER} -->")] if f"<!-- {MARKER} -->" in old else old
        return (len(calls) == 2 and kind(calls[0]) == "view" and self.patch_is(calls[1])
                and self.sent_text() == above + FOOTER and self.stored()["api"] == "ok")

    def state_base_set(self):
        self.world(base="main")
        self.log("pr", "view", "57")
        self.log(*PATCH_HEAD, "-f", "base=main")

    def is_base_set(self):
        calls = self.calls()
        return (len(calls) == 2 and kind(calls[0]) == "view"
                and self.patch_is(calls[1], "base=main") and calls[1][-2:] == ["-f", "base=main"]
                and self.stored()["base"] == "main" and self.stored()["api"] == "ok")

    def state_base_unchanged(self):
        self.world(base="main")
        self.log("pr", "view", "57")

    def is_base_unchanged(self):
        calls = self.calls()
        return (len(calls) == 1 and kind(calls[0]) == "view" and self.stored()["view"] == "ok"
                and self.stored()["base"] == "main")

    def state_saved(self):
        self.world(api="fail")
        self.log(*PATCH_HEAD, "-F", "body=@" + self.body_file)
        with open(self.saved_path, "w") as f:
            f.write(f"<!-- stale-body head: {SHA} -->\n{BODY_FILE_TEXT}")

    def is_saved(self):
        calls = self.calls()
        return (len(calls) == 1 and self.patch_is(calls[0]) and self.stored()["api"] == "fail"
                and self.saved() == f"<!-- stale-body head: {SHA} -->\n{BODY_FILE_TEXT}")

    def state_patch_failed(self):
        self.world(api="fail")
        self.log("pr", "view", "57")
        self.log(*PATCH_HEAD, "-f", "base=main")

    def is_patch_failed(self):
        return self.only_patch_failed(True)

    def state_patch_failed_no_next(self):
        self.world(api="fail", readable=False)
        self.log("pr", "view", "57")
        self.log(*PATCH_HEAD, "-f", "base=main")

    def is_patch_failed_no_next(self):
        return self.only_patch_failed(False)

    def write_sent(self, text):
        with open(self.sent, "w") as f:
            f.write(text)

    def input_create_standalone(self):
        return ["create", REPO, self.s.project, "main", "eng-9", "ENG-2"], {}

    def input_create_milestone_on_branch(self):
        return ["create", REPO, self.s.project, "eng-1", "eng-9", "ENG-8"], {}

    def input_create_stacked_standalone(self):
        return ["create", REPO, self.s.project, "eng-1", "eng-9", "ENG-2"], {}

    def input_create_bad_graph(self):
        return ["create", REPO, self.bad_project, "main", "eng-9", "ENG-2"], {}

    def input_body_with_ids(self):
        return ["body", REPO, self.s.project, "57", self.body_file, SHA, "ENG-1"], {}

    def input_body_without_ids(self):
        return ["body", REPO, self.s.project, "57", self.body_file, SHA], {}

    def input_footer(self):
        return ["footer", REPO, "57", MARKER, self.footer_file], {}

    def input_footer_without_marker(self):
        return ["footer", REPO, "57", MARKER, self.footer_file + ".bare"], {}

    def input_base_main(self):
        return ["base", REPO, "57", "main"], {}

    def input_base_dash(self):
        return ["base", REPO, "57", "-main"], {}

    def input_base_bad_ref(self):
        return ["base", REPO, "57", "a..b"], {}

    def input_base_few_arguments(self):
        return ["base", REPO, "57"], {}

    def input_title_feature(self):
        return ["title", self.s.project, "ENG-1"], {}

    def input_title_bug(self):
        return ["title", self.s.project, "ENG-2"], {}

    def input_title_chore(self):
        return ["title", self.s.project, "ENG-3"], {}

    def input_title_docs(self):
        return ["title", self.s.project, "ENG-4"], {}

    def input_title_highest_wins(self):
        return ["title", self.s.project, "ENG-3", "ENG-5"], {}

    def input_title_graph_order_breaks_tie(self):
        return ["title", self.s.project, "ENG-5", "ENG-2"], {}

    def input_title_no_type(self):
        return ["title", self.s.project, "ENG-6"], {}

    def input_title_no_heading(self):
        return ["title", self.s.project, "ENG-7"], {}

    def input_title_no_row(self):
        return ["title", self.s.project, "ENG-9"], {}

    def input_title_bad_graph(self):
        return ["title", self.bad_project, "ENG-1"], {}

    def input_no_arguments(self):
        return [], {}

    def input_unknown_subcommand(self):
        return ["frob"], {}

    def input_body_bad_pr(self):
        return ["body", REPO, self.s.project, "x7", self.body_file, SHA], {}

    def input_body_bad_sha(self):
        return ["body", REPO, self.s.project, "57", self.body_file, "abc"], {}

    def input_body_no_body_file(self):
        return ["body", REPO, self.s.project, "57", os.path.join(self.s.root, "gone.md"), SHA], {}

    def input_body_no_project(self):
        return ["body", REPO, os.path.join(self.s.root, "no-project"), "57", self.body_file, SHA], {}


class ModelFileTest(unittest.TestCase):
    def input_argv(self):
        case = PrModel()
        case.s = Scratch()
        self.addCleanup(case.s.cleanup)
        case.world()
        return {name: getattr(case, "input_" + name.replace("-", "_"))()[0]
                for name in load_model(MODEL).inputs}

    def test_inputs_cover_every_subcommand_and_a_usage_error(self):
        argv = self.input_argv()
        subcommands = {a[0] for a in argv.values() if a}
        self.assertTrue({"title", "create", "body", "footer", "base"} <= subcommands, subcommands)
        self.assertIn([], argv.values())


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(SCRIPTS, "pr.sh")))
        self.assertTrue(os.path.isfile(os.path.join(SCRIPTS, "pr.py")))


if __name__ == "__main__":
    unittest.main()
