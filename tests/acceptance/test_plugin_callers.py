"""Python callers of plugin scripts reach a callee that exists only as `<name>.py`.

Each row copies scripts/ and bot/ into a fake plugin, replaces each callee the call reaches with a
`<name>.py` stub (its `.sh` removed) that records its argv and prints canned output, then runs the
caller's function in a subprocess and checks the stub's argv and the function's result.
"""
import ast
import itertools
import json
import os
import shlex
import shutil
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

STUB = """import json, sys
with open({calls!r}, "a") as f:
    f.write(json.dumps([{name!r}, sys.argv[1:]]) + "\\n")
sys.stdout.write({out!r})
sys.stderr.write({err!r})
sys.exit({code})
"""

# argv: scripts dir, caller file, project, factory, code repo, then the row's snippet, which sets result.
DRIVER = r"""
import importlib.util, json, os, subprocess, sys, types
scripts, caller, P, F, C, snippet = sys.argv[1:7]
sys.path.insert(0, scripts)


def load(file):
    name = file[:-3].replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, os.path.join(scripts, file))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class Fake:
    def __init__(self, **kw):
        self.out = []
        self.__dict__.update(kw)

    def done(self):
        return self.out + ["done"]

    def action(self, text, *rest):
        return self.out + ["action " + text]

    def issue(self, text):
        self.out.append("issue " + text)

    def needs_you(self, text):
        self.out.append("needs-you " + text)

    def log(self, text):
        self.out.append("log " + text)

    def record(self, branch, sha):
        self.out.append("record %s %s" % (branch, sha))


m = load(caller)
result = None
exec(snippet)
print(repr(result))
"""

GATE_START = """
L = P + "/gate-log"
def init(self, project, group, data=None):
    self.project, self.group, self.d, self.out = project, group, data, []
    self.batch = types.SimpleNamespace(rows={"T1": {"risk": "low"}}, root="wt")
m.G.__init__ = init
m.G.fresh = lambda self: self.batch
m.batch.order = lambda b, repo: []
m.batch.check_handoff = lambda *a: {}
m.batch.Walk = lambda b: types.SimpleNamespace(run=lambda *a: ["new T1 br main"])
m.launch_simplify = lambda g, marks: ["simplify", marks, g.d["risk"]]
result = m.start(P, L, "h/o/r", "M1")
"""
GATE_START_STUBS = {"stale-body": ("", 0), "batch-risk": ("risk: standard\nsimplify: run\nmember: br skip\n", 0)}

REBASE_START = """
m.R = lambda project, d: Fake(project=project, d=d, base="main", open_prs=lambda: {}, pr_of=lambda b: "7")
result = m.start(P, P + "/log", "h/o/r", ["reconcile", "x", "merged-br", "a" * 40, "child"])
"""
REBASE_START_STUBS = {"pr": ("", 0),
                      "rebase": ("pushed child abcdef1 from x\n", 0, "rebase.py: head of child not recorded\n")}

PRESCAN = """
d = m.Pass(P)
d.cfg = {"baseBranch": "main", "reworkCap": 3}
base = subprocess.run(["git", "-C", C, "rev-parse", "origin/main"], capture_output=True, text=True).stdout.strip()
with open(P + "/checkpoint.json", "w") as f:
    json.dump({"lastBaseSha": base, "openPRs": {}}, f)
try:
    d.prescan()
except m.NeedsManager as e:
    result = [str(e), d.code_repo]
"""


class PluginCopyCase(ScratchCase):
    def copy(self, name):
        root = os.path.join(self.s.root, name)
        for d in ("scripts", "bot"):
            shutil.copytree(os.path.join(PLUGIN_ROOT, d), os.path.join(root, d),
                            ignore=shutil.ignore_patterns("tests", "__pycache__"))
        return os.path.join(root, "scripts")

    def drive(self, scripts, caller, snippet, env):
        done = subprocess.run([sys.executable, "-c", DRIVER, scripts, caller, self.s.project, self.s.factory,
                               self.s.code, snippet],
                              cwd=self.s.code, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stderr)
        return ast.literal_eval(done.stdout.strip().splitlines()[-1])


class CallerTest(PluginCopyCase):
    def rows(self):
        P, F, C = self.s.project, self.s.factory, self.s.code
        G = os.path.join(P, "TASK-GRAPH.md")
        rows_out = "ENG-1\tready\tlow\t\tbr\n"
        prescan = {"code-repo": (C + "\n", 0), "graph": ("ENG-1\tneeds_spec\n", 0), "next": ("gap\n", 0)}
        # caller, callee, snippet, stubs {name: (stdout, exit[, stderr])}, the callee's argv per call, result
        return [
            ("gate.py", "graph",
             'g = m.G.__new__(m.G); g.graph_path = P + "/TASK-GRAPH.md"\nresult = g.set_row("T1", status="x")',
             {"graph": ("", 0)}, [[G, "set", "T1", "status=x"]], None),
            ("gate.py", "checkout", 'g = m.G.__new__(m.G); g.project = P\nresult = g.sync("br")',
             {"checkout": ("x\nsynced\n", 0)}, [["task", P, "br"]], (0, "synced")),
            ("gate.py", "stale-body", GATE_START, GATE_START_STUBS,
             [["check", "h/o/r", P, P + "/gate-log"]], ["simplify", [("br", "skip")], "standard"]),
            ("gate.py", "batch-risk", GATE_START, GATE_START_STUBS,
             [["br", "low"]], ["simplify", [("br", "skip")], "standard"]),
            ("gate.py", "simplify-proof",
             'g = m.G.__new__(m.G); g.project, g.group, g.factory, g.out = P, "M1", F, []\n'
             'g.batch = types.SimpleNamespace(root="wt")\n'
             'g.d = {"log": P + "/gate-log", "relaunched": False, "members": [{"id": "T1", "branch": "br", '
             '"trim": "trim"}]}\n'
             'm.record_tips = lambda g: None\nm.launch_suite = lambda g: "suite"\n'
             'open(P + "/simplify.md", "w").write("ok\\n")\nresult = m.simplified(g, P + "/simplify.md")',
             {"simplify-proof": ("", 0)}, [["first", P + "/simplify.md", "br", F + "/wt/br", "trim"]], "suite"),
            ("rebases.py", "pr", REBASE_START, REBASE_START_STUBS, [["base", "h/o/r", "7", "main"]],
             ["record child abcdef1", "needs-you rebase reconcile child stopped (exit 0): pushed child abcdef1 "
              "from x", "done"]),
            ("rebases.py", "rebase", REBASE_START, REBASE_START_STUBS,
             [[P, "--caller", "reconcile", "main", "a" * 40, "--merged", "merged-br", "child"]],
             ["record child abcdef1", "needs-you rebase reconcile child stopped (exit 0): pushed child abcdef1 "
              "from x", "done"]),
            ("rebases.py", "checkout",
             'm.batch.Gate = lambda p, g: types.SimpleNamespace(rows={"T1": {"branch": "br"}}, '
             'pre_call=lambda row: "pre")\nm.batch.own_commits_pass = lambda g, row, pre: True\n'
             'result = m.task_sync(Fake(project=P), "br")',
             {"checkout": ("", 0)}, [["task", P, "br"]], None),
            ("rebases.py", "graph",
             'open(P + "/T1.md", "w").write("# T1\\n")\n'
             'r = Fake(project=P, base="main", row_by_branch=lambda b: {"id": "T1", "ticket": "T1.md"}, '
             'd={"branch": "br", "pr": "5", "expected": "e" * 40, "base_tip": "b" * 40, "call": None})\n'
             'out = m.rebase_rework(r, P + "/x.md")\n'
             'result = [[x for x in out if x.startswith("log T1")], out[-1], "(rebase)" in open(P + "/T1.md").read()]',
             {"graph": ("", 0)}, [[G, "set", "T1", "status=rework"]],
             [["log T1 #5: (rebase) rework 1 set; the base-behind conflict needs a merge"], "done", True]),
            ("rebases.py", "babysit-start",
             'r = Fake(project=P, d={"caller": "direct", "children": ["c"], "tips": {"c": "abc1234"}, '
             '"in_flight": ["9"]})\nresult = m.babysit_step(r)',
             {"babysit-start": ("start #12 c\n", 0)}, [[P, "direct", "--in-flight", "9", "c=abc1234"]],
             ["action babysit 12"]),
            ("run-pass.py", "lock",
             'd = m.Pass(P); d.env["CODE_FACTORY_LOCK_OWNER"] = "own-1"\n'
             'd.take_lock(); taken = d.lock_taken; d.release_lock()\nresult = [taken, d.lock_taken]',
             {"lock": ("", 0)}, [["acquire", P, "run"], ["release", P]], [True, False]),
            ("run-pass.py", "graph", "result = m.Pass(P).rows()", {"graph": (rows_out, 0)},
             [[G, "list", "status", "risk", "dependsOn", "branch", "branchTip", "reworkCount", "pr", "ticket",
               "milestone"]],
             {"ENG-1": {"id": "ENG-1", "status": "ready", "risk": "low", "dependsOn": "", "branch": "br",
                        "branchTip": "", "reworkCount": "", "pr": "", "ticket": "", "milestone": "", "deps": []}}),
            ("run-pass.py", "code-repo", PRESCAN, prescan, [[P]], ["row ENG-1 needs_spec not re-specced", C]),
            ("run-pass.py", "next", PRESCAN, prescan, [[P, "gaps", "ENG-1"]],
             ["row ENG-1 needs_spec not re-specced", C]),
            ("run-pass.py", "stale-body", PRESCAN,
             {"code-repo": (C + "\n", 0), "graph": ("", 0), "stale-body": ("open #5\n", 0)}, [["open", P]],
             ["stale-body item open", C]),
            ("run-pass.py", "checkout",
             'd = m.Pass(P); d.cfg = {"branchPrefix": "eng", "baseBranch": "main"}; d.start_status = ""\n'
             'r = {"branch": "", "ticket": "tickets/ENG-1-add-x.md", "status": "ready"}\n'
             'ok = d.prepare_impl({"id": "ENG-1", "row": r, "agent": "implementer"})\n'
             'result = [ok, r["branch"], r["status"], d.handoff]',
             {"checkout": ("", 0), "graph": ("", 0)}, [["task", P, "eng-1-add-x", "origin/main"]],
             [True, "eng-1-add-x", "in_progress", []]),
            ("run-pass.py", "push",
             'd = m.Pass(P); d.cfg = {"pushState": True}\nos.makedirs(P + "/reports", exist_ok=True)\n'
             'd.log_path = P + "/reports/run-x.md"\nopen(d.log_path, "w").write(scripts + "\\n")\n'
             'd.dirty, d.touched = True, {d.log_path}\nd.commit("ok")\n'
             'subject = subprocess.run(["git", "-C", F, "log", "-1", "--format=%s"], capture_output=True, '
             'text=True).stdout\nresult = [subject.startswith("code-factory: driver pass: "), '
             '"state push failed" in open(d.log_path).read()]',
             {"push": ("", 0)}, [["--project", P, F, "HEAD"]], [True, False]),
            ("run-pass.py", "ci-wait",
             'd = m.Pass(P); d.cfg = {"babysit": True, "host": "github.com", "repo": "o/r"}\n'
             'd.ci_wait("ENG-1", "5")\nresult = d.handoff',
             {"lock": ("", 0), "ci-wait": ("", 5)}, [["github.com/o/r", "5", "--factory", F]],
             [["ENG-1", "error", "-", "-", "5", "#5: autoMerge.requiredChecks unreadable (ci-wait.py)"]]),
            ("run-pass.py", "batch-risk",
             'rows = {"ENG-1": {"status": "tested", "pr": "", "deps": [], "branch": "br", "risk": "low"}}\n'
             'result = m.Pass(P).fast_path(rows)',
             {"batch-risk": ("simplify: none\ntech-lead: sonnet\n", 0)}, [["br", "low"]],
             ("ENG-1", {"simplify": "none", "tech-lead": "sonnet"})),
            ("control.py", "lock", "result = m.lock_holder(P)", {"lock": ('{"owner": "x"}\n', 0)},
             [["status", P]], {"owner": "x"}),
            ("control.py", "graph", "result = m.graph_rows(P)", {"graph": ("ENG-1\tready\n", 0)},
             [[G, "list", "status"]], [["ENG-1", "ready"]]),
            ("design-ahead.py", "lock", "result = m.lane_holder(P)", {"lock": ('{"owner": "x"}\n', 0)},
             [["status", "--lane", "design", P]], {"owner": "x"}),
            ("drive-end.py", "lock", "result = m.live_locks(P)", {"lock": ('{"owner": "x"}\n', 0)},
             [["status", P]], [{"owner": "x"}]),
            ("driver-handoff.py", "graph", 'result = m.row_status(P, "ENG-1")',
             {"graph": ("id=ENG-1\nstatus=ready\n", 0)}, [[G, "get", "ENG-1"]], "ready"),
            ("link.py", "code-repo", "result = m.code_repo(F)", {"code-repo": (C + "\n", 0)}, [[F]], C),
            ("next.py", "discovery", "result = m.read_state(P, F, False).due", {"discovery": ("due docs\n", 0)},
             [["due", F]], "due docs\n"),
            ("reconcile.py", "code-repo", 'result = m.fetch_tip(P, "main")', {"code-repo": (C + "\n", 0)},
             [[P]], self.s.git("rev-parse", "origin/main", cwd=C)),
            ("reconcile.py", "graph", 'result = m.graph_sh(P, "set", "ENG-1", "status=x")', {"graph": ("", 0)},
             [[G, "set", "ENG-1", "status=x"]], None),
            ("refresh.py", "graph", 'result = m.graph_row(P, "7")', {"graph": ("ENG-1\t7\tin_review\tnone\n", 0)},
             [[G, "list", "pr", "status", "dependsOn"]], None),
            ("rework.py", "graph", 'result = m._graph_set(P + "/TASK-GRAPH.md", "ENG-1", {"status": "rework"})',
             {"graph": ("", 0)}, [[G, "set", "ENG-1", "status=rework"]], None),
            ("automerge.py", "stale-body", 'result = m.stale_body("h/o/r", P, P + "/log", "5")',
             {"stale-body": ("open #5 unsaved\n", 3)}, [["check", "h/o/r", P, P + "/log", "5"]],
             ("gate", "open #5 unsaved")),
        ]

    def fake_plugin(self, n, stubs, both):
        scripts = self.copy("plugin-%d-%s" % (n, both))
        calls = os.path.join(scripts, "calls.jsonl")
        for name, (out, code, *err) in stubs.items():
            with open(os.path.join(scripts, name + ".sh"), "w") as f:
                f.write('echo "[\\"sh\\", []]" >> %s\n' % shlex.quote(calls))
            if not both:
                os.remove(os.path.join(scripts, name + ".sh"))
            with open(os.path.join(scripts, name + ".py"), "w") as f:
                f.write(STUB.format(calls=calls, name=name, out=out, err=err[0] if err else "", code=code))
        return scripts, calls

    def test_each_caller_runs_its_callee_from_a_py_alone_or_beside_its_sh(self):
        env = dict(self.s.env)
        env.pop("CODE_FACTORY_DRIVE_PASS", None)
        for (n, (caller, callee, snippet, stubs, argv, want)), both in itertools.product(
                enumerate(self.rows()), (False, True)):
            with self.subTest(caller=caller, callee=callee, both=both):
                scripts, calls = self.fake_plugin(n, stubs, both)
                result = self.drive(scripts, caller, snippet, env)
                with open(calls) as f:
                    ran = [json.loads(line) for line in f]
                self.assertEqual([(name, a) for name, a in ran if name in (callee, "sh")], [(callee, a) for a in argv])
                self.assertEqual(result, want)


BABYSIT = 'm.recorded = lambda ctx: "h1"\nm.settings = lambda ctx: ("high", True)\nctx = m.Ctx(P, "/l", "h/o/r", 5)\n'
OPEN_PR = 'm.settings = lambda ctx: ("high", True)\nm.head = lambda ctx, pr: "h1"\nctx = m.Ctx(P, "/l", "h/o/r")\n'
GATE = ('g = m.G.__new__(m.G); g.project, g.group, g.factory, g.out = P, "M1", F, []\n'
        'g.save = lambda: None\ng.d = {"repo": "h/o/r", "log": "/l", "queue": ["5"]}\n')


class PrintedTest(PluginCopyCase):
    """A command a caller prints for the manager starts with the interpreter word of the callee file that
    exists, never sys.executable. A callee whose `.sh` is gone from scripts/ is checked in the `py` form only."""

    # caller, callee, snippet that sets result to the printed text, the text before the command
    ROWS = [
        ("gate.py", "merge", GATE + 'result = m.qualify(g, "5", "none")[0]', "action: qualify "),
        ("gate.py", "checks-evidence",
         GATE + 'open(P + "/checkpoint.json", "w").write("{}")\nm.automerge.require_checks = lambda f: True\n'
         'result = m.next_pr(g)[0]', "action: wait foreground "),
        ("babysit.py", "checks-evidence",
         BABYSIT + 'os.environ["CODE_FACTORY_DRIVE_PASS"] = "1"\nresult = m.wait(ctx)[0]', "action: wait foreground "),
        ("babysit.py", "ci-wait", BABYSIT + "result = m.wait(ctx)[0]", "action: wait background "),
        ("babysit.py", "checks-evidence", BABYSIT + "result = m.green(ctx, None)[0]", "action: wait foreground "),
        ("babysit.py", "merge", BABYSIT + 'result = m.green(ctx, "ok")[0]', "action: qualify "),
        ("open-pr.py", "merge", OPEN_PR + 'result = m.qualify(ctx, "5", "none", []).out[0]', "action: qualify 5 "),
        ("open-pr.py", "checks-evidence", OPEN_PR + 'result = m.consider(ctx, ["5"]).out[0]',
         "action: wait foreground "),
    ]

    def plugin_with(self, n, callees, form):
        """A plugin copy in which each callee exists only as its `.<form>` file, an empty one when the
        copy lacks it."""
        scripts = self.copy("printed-%d-%s" % (n, form))
        for callee in callees:
            for ext in ("sh", "py"):
                path = os.path.join(scripts, callee + "." + ext)
                if ext != form and os.path.exists(path):
                    os.remove(path)
                elif ext == form and not os.path.exists(path):
                    with open(path, "w"):
                        pass
        return scripts

    def test_a_printed_command_starts_with_the_word_for_the_file_that_exists(self):
        env = dict(self.s.env)
        env.pop("CODE_FACTORY_DRIVE_PASS", None)
        for (n, (caller, callee, snippet, lead)), (form, word) in itertools.product(
                enumerate(self.ROWS), (("sh", "bash"), ("py", "python3"))):
            if form == "sh" and not os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", callee + ".sh")):
                continue
            with self.subTest(caller=caller, callee=callee, form=form):
                scripts = self.plugin_with(n, [callee], form)
                path = os.path.join(scripts, callee + "." + form)
                result = self.drive(scripts, caller, snippet, env)
                self.assertTrue(result.startswith("%s%s %s " % (lead, word, shlex.quote(path))), result)

    def test_control_prints_the_resolved_drive_loop_and_question_bot_commands(self):
        board = os.path.join(self.s.project, "QUESTIONS.md")
        open(board, "a").close()
        for n, (form, word) in enumerate((("sh", "bash"), ("py", sys.executable))):
            with self.subTest(form=form):
                scripts = self.plugin_with(n, ["drive-loop"], form)
                loop, bot = os.path.join(scripts, "drive-loop." + form), os.path.join(scripts, "question-bot.py")
                tail = self.drive(scripts, "control.py", 'result = m.waiting(P, "", "")', self.s.env)
                self.assertIn("\n" + shlex.join([word, loop, self.s.project]), tail)
                self.assertIn("\n" + shlex.join([sys.executable, bot, "start", board]) + "\n", tail)


if __name__ == "__main__":
    unittest.main()
