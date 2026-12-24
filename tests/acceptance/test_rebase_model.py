"""State-machine model of scripts/rebase (tests/acceptance/models/rebase.json).

The world is one origin built once per process and copied into each scratch:

    main:  init - m1 - m2                 E: e1 on m2
    A:     a1 (on m1) - a2 - fix'         fix' is a cherry-pick of P's fix
    B: b1 b2 on a1    C: c1 c2 on B       X: x1 x2 on B (x2 conflicts with a2)
    R: r1 on B (origin's update hook refuses R)
    P: p1 fix on a1   F: f1 f2 on m1      G: g1 on m1 (conflicts with m2)

plus graph rows for the test project (B 11, C 12, X 13, R 14, P 15, F 7, G 8, E 9, J awaiting_merge,
K twice, N with no origin branch), a project `other` whose graph has B with pr `#11` and no C, a project
`broken` whose graph no reader accepts, and a test-project checkpoint.json. Each input writes the gh
stub's PR list and, when it needs one, a step the stub runs while the list is read (move C on origin,
lock the checkout root, signal the script), a git shim that fails one git call, a hook that breaks
verify, or F's row set to awaiting_merge with a run log of decline lines. Every call starts from `ready`; a state after a call is which branches origin moved and how,
which PR heads checkpoint.json records, and whether the scratch checkout is still there.
"""
import atexit
import json
import os
import shlex
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, WORKTREE_ROOT, Scratch
from modelcheck import ModelCase

BRANCHES = ("main", "A", "B", "C", "X", "R", "P", "F", "G", "E")
ROWS = (("B", "11"), ("C", "12"), ("X", "13"), ("R", "14"), ("P", "15"), ("F", "7"), ("G", "8"), ("E", "9"),
        ("K", "17"), ("K", "17"), ("N", "18"))
CHECKPOINT = {"openPRs": {"99": {"headSha": "c" * 40}}, "other": 1}
MERGE_FAILED = "10:00 needs-you: #7 not auto-merged: merge-failed gh pr merge: not mergeable"
PR_HEAD = {"B": "11", "C": "12", "F": "7"}
REBASED = {"B": ("A", ["b1", "b2"]), "C": ("B", ["c1", "c2"]), "P": ("A", ["p1"]), "F": ("main", ["f1", "f2"])}
STACK_PRS = {
    "bc": [(10, "A", "main"), (11, "B", "A"), (12, "C", "B")],
    "b": [(11, "B", "A")],
    "bx": [(11, "B", "A"), (13, "X", "B")],
    "br": [(11, "B", "A"), (14, "R", "B")],
    "bq": [(11, "B", "Q"), (12, "C", "B")],
    "p": [(15, "P", "A")],
    "e": [(9, "E", "main")],
    "bc-wrong-base": [(11, "B", "A"), (12, "C", "A")],
    "bc-unlisted-lower": [(11, "B", "A"), (12, "C", "B"), (20, "Y", "B")],
    "bc-unlisted-top": [(11, "B", "A"), (12, "C", "B"), (20, "Y", "C")],
}
GIT_SHIM = """#!/usr/bin/env python3
import os, re, sys
argv = sys.argv[1:]
if re.search(os.environ.get("FAKE_GIT_FAIL") or "(?!)", " ".join(argv)):
    if not os.environ.get("FAKE_GIT_QUIET"):
        print("fake git: refused", file=sys.stderr)
    sys.exit(int(os.environ["FAKE_GIT_STATUS"]))
os.execv(%r, ["git"] + argv)
"""
SIGNAL_STEP = """p=$PPID t=
while [ "$p" -gt 1 ]; do
  tr '\\0' ' ' < /proc/$p/cmdline | grep -Eq '^(bash [^ ]*/scripts/rebase\\.sh|[^ ]*python3?[.0-9]* [^ ]*/scripts/rebase\\.py) ' && t=$p
  p=$(ps -o ppid= -p "$p" | tr -d ' ')
done
[ -n "$t" ] && kill -%s "$t"
"""
_world = {}


def _build_world():
    """The origin, graphs, and commit names every state starts from; built once per process."""
    s = Scratch(True)
    atexit.register(s.cleanup)
    w = os.path.join(s.root, "work")
    s.git("clone", "-q", s.origin, w, cwd=s.root)

    def on(branch, start=None):
        s.git("checkout", "-q", *(["-B", branch, start] if start else [branch]), cwd=w)

    def put(path, text, message):
        return s.commit(w, path, text, message)

    on("main")
    m1 = put("m.txt", "base\n", "m1")
    on("A", "main")
    a1 = put("s.txt", "base\n", "a1")
    for name, start, commits in (("B", "A", [("b.txt", "1\n", "b1"), ("b.txt", "2\n", "b2")]),
                                 ("C", "B", [("c.txt", "1\n", "c1"), ("c.txt", "2\n", "c2")]),
                                 ("X", "B", [("x.txt", "1\n", "x1"), ("s.txt", "child\n", "x2")]),
                                 ("R", "B", [("r.txt", "1\n", "r1")]),
                                 ("P", "A", [("p.txt", "1\n", "p1"), ("fix.txt", "fix\n", "fix")]),
                                 ("F", "main", [("f.txt", "1\n", "f1"), ("f.txt", "2\n", "f2")]),
                                 ("G", "main", [("m.txt", "child\n", "g1")])):
        on(name, start)
        for commit in commits:
            put(*commit)
    s.git("push", "-q", "origin", "main", "A", "B", "C", "X", "R", "P", "F", "G", cwd=w)
    on("A")
    put("s.txt", "parent\n", "a2")
    s.git("cherry-pick", "P", cwd=w)
    on("main")
    put("m.txt", "moved\n", "m2")
    on("E", "main")
    put("e.txt", "1\n", "e1")
    s.git("push", "-q", "origin", "A", "main", "E", cwd=w)
    with open(os.path.join(s.origin, "hooks", "update"), "w") as f:
        f.write('#!/usr/bin/env bash\n[ "$1" != refs/heads/R ] || { echo "R is protected" >&2; exit 1; }\n')
    os.chmod(os.path.join(s.origin, "hooks", "update"), 0o755)

    for n, (branch, pr) in enumerate(ROWS, 1):
        s.add_row(id=f"T-{n}", title="t", milestone="M1", status="in_review", branch=branch, pr=pr)
    s.add_row(id="T-90", title="t", milestone="none", status="awaiting_merge", branch="J", pr="16")
    other = os.path.join(s.root, "other-graph.md")
    shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"), other)
    s.run("scripts/graph.py", other, "add", "id=T-1", "title=t", "milestone=M1", "status=in_review",
          "branch=B", "pr=#11", check=True)
    with open(os.path.join(s.project, "TASK-GRAPH.md")) as f:
        graph = f.read()
    with open(other) as f:
        other_graph = f.read()
    tips = {b: s.git("rev-parse", f"refs/heads/{b}", cwd=s.origin) for b in BRANCHES}
    return {"origin": s.origin, "graph": graph, "other_graph": other_graph, "tips": tips, "m1": m1, "a1": a1}


def world():
    if not _world:
        _world.update(_build_world())
    return _world


class RebaseModel(ModelCase):
    MODEL = "rebase"

    # Plumbing.

    @property
    def root(self):
        return os.path.join(self.s.factory, WORKTREE_ROOT)

    def path(self, *parts):
        return os.path.join(self.s.root, *parts)

    def write(self, path, text, mode=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        if mode:
            os.chmod(path, mode)

    def project(self, name="test"):
        return os.path.join(self.s.factory, "projects", name)

    def tip(self, ref):
        return self.s.git("rev-parse", ref, cwd=self.s.origin)

    def state_ready(self):
        built = world()
        self.tips = built["tips"]
        shutil.rmtree(self.s.origin)
        shutil.copytree(built["origin"], self.s.origin, symlinks=True)
        self.write(os.path.join(self.project(), "TASK-GRAPH.md"), built["graph"])
        self.write(os.path.join(self.project(), "checkpoint.json"), json.dumps(CHECKPOINT))
        self.write(os.path.join(self.project("other"), "TASK-GRAPH.md"), built["other_graph"])
        self.write(os.path.join(self.project("broken"), "TASK-GRAPH.md"), built["graph"] + "| broken |\n")
        self.write(self.path("bin", "gh"),
                   "#!/usr/bin/env bash\n"
                   f"[ ! -f {shlex.quote(self.path('on-list.sh'))} ] || bash {shlex.quote(self.path('on-list.sh'))} >&2\n"
                   "[ -z \"${STUB_GH_FAIL-}\" ] || { echo 'gh: auth required' >&2; exit 4; }\n"
                   f"cat {shlex.quote(self.path('prs.json'))}\n", 0o755)

    def state_scratch_left(self): self.fail("only ready is built")
    state_b_pushed = state_bc_pushed = state_bc_recorded = state_b_recorded = state_scratch_left
    state_b_pushed_c_moved = state_p_pushed = state_f_pushed = state_f_recorded = state_scratch_left

    # Predicates: which branches origin moved and how, the recorded heads, and the scratch.

    def rebased(self, branch, refs):
        """origin/<branch> holds exactly its own commits on top of its parent's tip on origin now."""
        parent, subjects = REBASED[branch]
        done = subprocess.run(["git", "merge-base", "--is-ancestor", refs[parent], refs[branch]],
                              cwd=self.s.origin, env=self.s.env, timeout=TIMEOUT)
        log = self.s.git("log", "--reverse", "--format=%s", f"{refs[parent]}..{refs[branch]}", cwd=self.s.origin)
        return done.returncode == 0 and log.splitlines() == subjects

    def moved_by_stub(self, refs):
        return (self.s.git("log", "-1", "--format=%s", refs["C"], cwd=self.s.origin) == "moved"
                and self.tip(refs["C"] + "~1") == self.tips["C"])

    def classify(self):
        out = self.s.git("for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads/",
                         cwd=self.s.origin)
        refs = dict(line.split() for line in out.splitlines())
        if set(refs) != set(BRANCHES):
            return None
        moved = []
        for branch in BRANCHES:
            if refs[branch] == self.tips[branch]:
                continue
            if branch == "C" and self.moved_by_stub(refs):
                moved.append("C-moved")
            elif branch in REBASED and self.rebased(branch, refs):
                moved.append(branch)
            else:
                return None
        with open(os.path.join(self.project(), "checkpoint.json")) as f:
            cp = json.load(f)
        heads = {pr: e for pr, e in cp.get("openPRs", {}).items() if pr != "99"}
        if {k: v for k, v in cp.items() if k != "openPRs"} != {"other": 1} or cp["openPRs"].get("99") != CHECKPOINT["openPRs"]["99"]:
            return None
        recorded = sorted(b for b, pr in PR_HEAD.items() if heads.get(pr) == {"headSha": refs[b]})
        if len(recorded) != len(heads):
            return None
        for other in ("other", "broken"):
            if os.path.exists(os.path.join(self.project(other), "checkpoint.json")):
                return None
        scratch = any(os.path.lexists(os.path.join(self.root, n)) for n in ("rebase-A", "rebase-main"))
        return {
            ((), (), False): "ready",
            ((), (), True): "scratch-left",
            (("B",), (), False): "b-pushed",
            (("B", "C"), (), False): "bc-pushed",
            (("B", "C"), ("B", "C"), False): "bc-recorded",
            (("B",), ("B",), False): "b-recorded",
            (("B", "C-moved"), (), False): "b-pushed-c-moved",
            (("P",), (), False): "p-pushed",
            (("F",), (), False): "f-pushed",
            (("F",), ("F",), False): "f-recorded",
        }.get((tuple(sorted(moved)), tuple(recorded), scratch))

    def is_ready(self): return self.classify() == "ready"
    def is_scratch_left(self): return self.classify() == "scratch-left"
    def is_b_pushed(self): return self.classify() == "b-pushed"
    def is_bc_pushed(self): return self.classify() == "bc-pushed"
    def is_bc_recorded(self): return self.classify() == "bc-recorded"
    def is_b_recorded(self): return self.classify() == "b-recorded"
    def is_b_pushed_c_moved(self): return self.classify() == "b-pushed-c-moved"
    def is_p_pushed(self): return self.classify() == "p-pushed"
    def is_f_pushed(self): return self.classify() == "f-pushed"
    def is_f_recorded(self): return self.classify() == "f-recorded"

    # Input plumbing: argv after the project dir, the gh stub's PR list, and the scenario's extras.

    def call(self, *argv, prs="bc", caller=None, project="test", env=None):
        listed = []
        for row in STACK_PRS[prs] if isinstance(prs, str) else prs:
            pr = {"number": row[0], "headRefName": row[1], "baseRefName": row[2]}
            if len(row) > 3:
                pr["mergeStateStatus"] = row[3]
            listed.append(pr)
        self.write(self.path("prs.json"), json.dumps(listed))
        head = [self.project(project)] + (["--caller", caller] if caller else [])
        return head + list(argv), {"env": env or {}}

    def fork(self, child="F", state="DIRTY", caller=None, expect=None, project="test", extra=()):
        rows = [(7, child, "main", state)] + list(extra)
        tip = expect or self.tips.get(child, self.tips["F"])
        return self.call("main", "fork", "--expect", tip, child, prs=rows, caller=caller, project=project)

    def on_list(self, text):
        self.write(self.path("on-list.sh"), text)

    def git_fails(self, pattern, status, quiet=False):
        self.write(self.path("bin", "git"), GIT_SHIM % shutil.which("git"), 0o755)
        env = {"FAKE_GIT_FAIL": pattern, "FAKE_GIT_STATUS": str(status)}
        if quiet:
            env["FAKE_GIT_QUIET"] = "1"
        return env

    def verify_breaker(self):
        """Git config that makes the replay of a commit subjected c1 gain an extra commit."""
        hooks = self.path("hooks")
        self.write(os.path.join(hooks, "post-rewrite"),
                   '#!/usr/bin/env bash\n[ "$1" = rebase ] || exit 0\n'
                   'git log --format=%s -3 | grep -qx c1 || exit 0\n'
                   'git commit -q --allow-empty -m extra\n', 0o755)
        return {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.hooksPath", "GIT_CONFIG_VALUE_0": hooks}

    def lock_root(self):
        os.makedirs(self.root, exist_ok=True)
        self.addCleanup(lambda: os.path.isdir(self.root) and os.chmod(self.root, 0o755))
        self.on_list(f"chmod a-w {shlex.quote(self.root)}\n")

    @property
    def a1(self):
        return world()["a1"]

    # Inputs: the stack form.

    def input_clean(self): return self.call("A", self.a1, "B", "C")
    def input_clean_merged(self): return self.call("A", self.a1, "--merged", "Q", "B", "C", prs="bq")
    def input_copied(self): return self.call("A", self.a1, "P", prs="p")
    def input_conflict(self): return self.call("A", self.a1, "B", "X", prs="bx")

    def input_replay_fails(self):
        env = self.git_fails(rf"rebase --onto \S+ {self.tips['B']}$", 1)
        return self.call("A", self.a1, "B", "C", env=env)

    def input_verify_fails(self): return self.call("A", self.a1, "B", "C", env=self.verify_breaker())
    def input_push_rejected(self): return self.call("A", self.a1, "B", "R", prs="br")

    def input_push_silent(self):
        return self.call("A", self.a1, "B", prs="b", env=self.git_fails(r"push origin", 1, quiet=True))

    def input_lease(self):
        clone = self.path("mover")
        self.on_list(f"set -e\ngit clone -q -b C {shlex.quote(self.s.origin)} {shlex.quote(clone)}\n"
                     f"cd {shlex.quote(clone)}\necho moved > moved.txt\ngit add moved.txt\n"
                     "git commit -q -m moved\ngit push -q origin C\n")
        return self.call("A", self.a1, "B", "C")

    def input_mm_no_pr(self): return self.call("A", self.a1, "B", "C", prs="b")
    def input_mm_wrong_base(self): return self.call("A", self.a1, "B", "C", prs="bc-wrong-base")
    def input_mm_unlisted_lower(self): return self.call("A", self.a1, "B", "C", prs="bc-unlisted-lower")
    def input_mm_unlisted_top(self): return self.call("A", self.a1, "B", "C", prs="bc-unlisted-top")
    def input_mm_not_ancestor(self): return self.call("A", self.tips["A"], "B", "C")
    def input_mm_no_own_commits(self): return self.call("A", self.tips["B"], "B", "C")
    def input_mm_new_parent_tip(self): return self.call("main", self.tips["main"], "E", prs="e")
    def input_mm_not_fork_point(self): return self.call("A", world()["m1"], "B", "C")
    def input_mm_not_a_commit(self): return self.call("A", "0123456789abcdef", "B", "C")

    def input_ancestor_error(self):
        return self.call("A", self.a1, "B", "C", env=self.git_fails(r"merge-base --is-ancestor", 128))

    def input_count_error(self):
        return self.call("A", self.a1, "B", "C", env=self.git_fails(r"rev-list --count", 128))

    def input_scratch_fails(self):
        self.write(os.path.join(self.root, "rebase-Q"), "in the way\n")
        return self.call("Q", self.a1, "B", prs="b")

    def input_gh_fails(self): return self.call("A", self.a1, "B", "C", env={"STUB_GH_FAIL": "1"})
    def input_gh_bad_json(self):
        args = self.call("A", self.a1, "B", "C")
        self.write(self.path("prs.json"), "not json\n")
        return args

    def input_cleanup_fails(self):
        self.lock_root()
        return self.call("A", self.a1, "B", "C", prs="bc-wrong-base", caller="direct")

    def input_sigterm(self):
        self.on_list(SIGNAL_STEP % "TERM")
        return self.call("A", self.a1, "B", "C", caller="update-push")

    def input_sigint(self):
        self.on_list(SIGNAL_STEP % "INT")
        return self.call("A", self.a1, "B", "C", caller="update-push")

    # Inputs: --caller on the stack form, and the head record.

    def input_caller_fixed(self): return self.call("A", self.a1, "B", "C", caller="fixed")
    def input_caller_update_push(self): return self.call("A", self.a1, "B", "C", caller="update-push")
    def input_caller_direct(self): return self.call("A", self.a1, "B", "C", caller="direct")
    def input_caller_automerge(self): return self.call("A", self.a1, "B", "C", caller="automerge")
    def input_caller_reconcile(self): return self.call("A", self.a1, "B", "C", caller="reconcile")
    def input_record_skips(self): return self.call("A", self.a1, "B", "C", caller="fixed", project="other")
    def input_caller_conflict(self): return self.call("A", self.a1, "B", "X", prs="bx", caller="reconcile")
    def input_caller_mismatch(self): return self.call("A", self.a1, "B", "C", prs="bc-wrong-base", caller="automerge")
    def input_caller_failure(self): return self.call("A", self.a1, "B", "C", caller="fixed", env={"STUB_GH_FAIL": "1"})
    def input_caller_usage(self): return self.call("A", "nothex", "B", caller="fixed")

    # Inputs: the fork form.

    def input_fork_clean(self): return self.fork()
    def input_fork_behind(self): return self.fork(state="BEHIND", caller="behind")
    def input_fork_conflict(self): return self.fork("G", caller="behind")
    def input_refuse_merge_state(self): return self.fork(state="CLEAN", caller="behind")
    def input_refuse_no_row(self): return self.fork("H", caller="behind")
    def input_refuse_two_rows(self): return self.fork("K", caller="behind")
    def input_refuse_awaiting(self): return self.fork("J", caller="behind")
    def input_refuse_unexpected_tip(self): return self.fork(caller="behind", expect=world()["m1"])
    def input_refuse_no_origin(self): return self.fork("N", caller="behind")
    def input_refuse_without_caller(self): return self.fork(state="UNKNOWN")
    def input_fork_stacked(self): return self.fork(caller="behind", extra=[(20, "Y", "F", "CLEAN")])
    def input_fork_new_parent_tip(self): return self.fork("E", caller="behind")
    def input_graph_fails(self): return self.fork(caller="behind", project="broken")

    def awaiting_f(self, *declines, pr="7"):
        """F's row (T-6) set to awaiting_merge with the pr cell `pr`, and a run log of `declines`."""
        self.s.run("scripts/graph.py", os.path.join(self.project(), "TASK-GRAPH.md"), "set", "T-6",
                   "status=awaiting_merge", "pr=" + pr, check=True)
        self.write(os.path.join(self.project(), "reports", "run-20261223-000000.md"),
                   "".join(line + "\n" for line in declines))
        return self.fork(caller="behind")

    def input_fork_merge_failed(self): return self.awaiting_f(MERGE_FAILED)
    def input_refuse_awaiting_other_class(self):
        return self.awaiting_f("10:00 needs-you: #7 not auto-merged: checks-failed head " + "a" * 40)
    def input_refuse_awaiting_cleared(self):
        return self.awaiting_f(MERGE_FAILED, "11:00 resolved: PR #7 run-1.md (merged)")
    def input_refuse_awaiting_bad_pr(self):
        return self.awaiting_f("10:00 needs-you: #7a not auto-merged: merge-failed x", pr="7a")

    def input_refuse_awaiting_unreadable(self):
        os.makedirs(os.path.join(self.project(), "reports", "run-20261224-000000.md"))
        return self.awaiting_f(MERGE_FAILED)

    # Inputs: usage errors.

    def input_usage_bad_caller(self): return self.call("main", "fork", "--expect", self.tips["F"], "F", caller="babysit")
    def input_usage_behind_hex(self): return self.call("main", world()["m1"], "F", caller="behind")
    def input_usage_fork_other_caller(self):
        return self.call("main", "fork", "--expect", self.tips["F"], "F", caller="update-push")
    def input_usage_fork_no_expect(self): return self.call("main", "fork", "F")
    def input_usage_bad_branch(self): return self.call("A", self.a1, "bad..name")
    def input_usage_bad_old_tip(self): return self.call("A", "nothex", "B")
    def input_usage_repeated_child(self): return self.call("A", self.a1, "B", "B")
    def input_usage_child_is_base(self): return self.call("A", self.a1, "main")
    def input_usage_arg_count(self): return self.call("A", self.a1)
    def input_usage_fork_merged(self): return self.call("main", "fork", "--expect", self.tips["F"], "--merged", "Q", "F")
    def input_usage_expect_hex(self): return self.call("A", self.a1, "--expect", self.tips["F"], "B")
    def input_usage_fork_two_children(self): return self.call("main", "fork", "--expect", self.tips["F"], "F", "G")
    def input_usage_bad_expect(self): return self.call("main", "fork", "--expect", "xyz123g", "F")

    def input_usage_no_project(self):
        argv, options = self.call("A", self.a1, "B")
        return [self.path("nowhere")] + argv[1:], options


if __name__ == "__main__":
    unittest.main()
