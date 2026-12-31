import ast
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import unittest

import ghstub
from fixture import PLUGIN_ROOT, WORKTREE_ROOT, Scratch, ScratchCase
from modelcheck import require_history

OK, FAILED, USAGE, CONFLICT, MISMATCH = 0, 1, 2, 3, 4
MILESTONES = ("none", "M1")
# (shell header text, rebase.py header text): the fork-form status rule, which only rebase.py widens to a
# merge-failed awaiting_merge row, so the header-equality test leaves these statements out on both sides.
PORT_ONLY_STATEMENTS = (
    ("<project-dir>/TASK-GRAPH.md list` has exactly one row whose branch is <child>, and it has\n"
     "       status `in_review`, whatever its milestone (a graph that cannot be read is exit 1); `fork`\n"
     "       resolves to a merge base (none is a mismatch), and origin/<child> is the commit <tip> names.",
     "<project-dir>/TASK-GRAPH.md list branch status pr` has exactly one row whose branch is <child>,\n"
     "       whatever its milestone (a graph that cannot be read is exit 1), and it has status `in_review`,\n"
     "       or status `awaiting_merge` with a `pr` cell that is a bare PR number whose latest decline\n"
     "       (declines.py latest) is class `merge-failed`, the decline only Auto-merge's own merge attempt\n"
     "       logs (no decline, another class, one cleared by a later `resolved:` line, or decline files that\n"
     "       cannot be read fail it); `fork` resolves to a merge base (none is a mismatch), and\n"
     "       origin/<child> is the commit <tip> names."),
    ("its graph rows are not exactly one `in_review` row (an\n"
     "                                  `awaiting_merge` row included), or",
     "its graph rows are not exactly one row that passes the status\n"
     "                                  rule of step 3 (an `awaiting_merge` row whose latest decline is\n"
     "                                  not `merge-failed` included), or"),
)


class RebaseCase(ScratchCase):
    """A work clone of the fixture's origin, a gh stub that serves a PR list, and stack builders."""

    def setUp(self):
        super().setUp()
        self.w = os.path.join(self.s.root, "work")
        self.s.git("clone", "-q", self.s.origin, self.w, cwd=self.s.root)
        self.prs_file = os.path.join(self.s.root, "gh-prs.json")
        self.calls = os.path.join(self.s.root, "gh-calls")
        self.on_list = os.path.join(self.s.root, "gh-on-list.sh")
        self.write_exec(os.path.join(self.s.root, "bin", "gh"),
                        f"echo \"$*\" >> {shlex.quote(self.calls)}\n"
                        'case "$*" in\n' + ghstub.pr_arms(self.prs_file, self.on_list) + "esac\n")
        self.set_prs()

    @staticmethod
    def write_exec(path, body):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def set_prs(self, *pairs):
        ghstub.write_prs(self.prs_file, [(n, *pair) for n, pair in enumerate(pairs, 10)])

    def on(self, branch, start=None):
        self.s.git("checkout", "-q", *(["-B", branch, start] if start else [branch]), cwd=self.w)

    def put(self, path, text, message):
        return self.s.commit(self.w, path, text, message)

    def push(self, *branches):
        self.s.git("push", "-q", "-f", "origin", *branches, cwd=self.w)

    def tip(self, branch):
        return self.s.git("rev-parse", f"refs/heads/{branch}", cwd=self.s.origin)

    def refs(self):
        return self.s.git("for-each-ref", "--format=%(refname) %(objectname)", "refs/heads/",
                          cwd=self.s.origin)

    def subjects(self, spec):
        out = self.s.git("log", "--reverse", "--format=%s", spec, cwd=self.s.origin)
        return out.splitlines()

    def is_ancestor(self, a, b):
        return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=self.s.origin,
                              env=self.s.env).returncode == 0

    def children(self, names, start="A", conflict=None):
        prev = start
        for name in names:
            self.on(name, prev)
            low = name.lower()
            self.put(f"{low}.txt", "1\n", f"{low}1")
            self.put(f"{low}.txt", "2\n", f"{low}2")
            if name == conflict:
                self.put("s.txt", "child\n", f"{low}3")
            prev = name

    def stack(self, names=("B", "C"), conflict=None):
        """main <- A (a1) <- children (two commits each), pushed; then A moves to a2 by a plain push."""
        self.on("A", "main")
        a1 = self.put("s.txt", "base\n", "a1")
        self.children(names, conflict=conflict)
        self.push("A", *names)
        self.on("A")
        a2 = self.put("s.txt", "parent\n", "a2")
        self.push("A")
        self.set_prs(("A", "main"), *zip(names, ("A",) + tuple(names[:-1])))
        return a1, a2

    def rebase(self, parent, old, *children, merged=None, env=None):
        args = [self.s.project, parent, old] + (["--merged", merged] if merged else []) + list(children)
        return self.s.run("scripts/rebase.py", *args, env=env)

    def scratch(self, parent="A"):
        return os.path.join(self.s.factory, WORKTREE_ROOT, f"rebase-{parent}")

    def last(self, done):
        return done.stdout.splitlines()[-1]

    def move_on_list(self, branch):
        """The gh stub pushes a new commit to <branch> on origin while the PR list is read."""
        with open(self.on_list, "w") as f:
            f.write(f"set -e\ncd {shlex.quote(self.w)}\ngit checkout -q {branch}\n"
                    "echo moved > moved.txt\ngit add moved.txt\ngit commit -q -m moved\n"
                    f"git push -q origin {branch}\n")


class RebaseTest(RebaseCase):
    def test_only_the_prs_of_pr_author_count(self):
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        for author, login in (("@me", "Me"), ("octocat", "OctoCat"), ("app/helper", "helper[bot]")):
            with self.subTest(author):
                self.setUp()
                with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
                    f.write(re.sub(r"(?m)^prAuthor:.*$", f'prAuthor: "{author}"', text))
                a1, _ = self.stack(("B",))
                self.set_prs(("B", "A", "CLEAN", login), ("Y", "B", "CLEAN", "someone"))
                done = self.rebase("A", a1, "B")
                self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
                self.set_prs(("B", "A", "CLEAN", login), ("Y", "B", "CLEAN", login))
                done = self.rebase("A", a1, "B")
                self.assertRegex(done.stdout, r"unlisted PR #11 \(Y\) is based on B")

    def test_a_failed_scratch_call_names_checkout_py(self):
        a1, _ = self.stack(("B",))
        os.makedirs(os.path.dirname(self.scratch()), exist_ok=True)
        with open(self.scratch(), "w") as f:
            f.write("in the way\n")
        done = self.rebase("A", a1, "B")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertEqual(self.last(done), f"failed B: checkout.py scratch: checkout.py: not a directory: "
                                          f"{self.scratch()}; unprocessed above: none")
        self.assertNotIn("checkout.sh", done.stdout + done.stderr)

    def test_a_failed_scratch_remove_names_checkout_py(self):
        a1, _ = self.stack(("B",))
        root = os.path.dirname(self.scratch())
        self.addCleanup(lambda: os.path.isdir(root) and os.chmod(root, 0o755))
        with open(self.on_list, "w") as f:
            f.write(f"chmod a-w {shlex.quote(root)}\n")
        done = self.rebase("A", a1, "B")
        cleanup = [line for line in done.stdout.splitlines() if line.startswith("cleanup: ")]
        self.assertEqual(cleanup, [f"cleanup: checkout.py remove rebase-A failed: checkout.py: could not remove "
                                   f"{self.scratch()}"], done.stdout + done.stderr)
        self.assertNotIn("checkout.sh", done.stdout + done.stderr)

    def test_clean_stack_lands_each_child_on_the_new_parent_with_only_its_own_commits(self):
        a1, a2 = self.stack(("B", "C"))
        self.assertFalse(self.is_ancestor(a2, self.tip("B")))
        old = {b: self.tip(b) for b in ("B", "C")}
        done = self.rebase("A", a1, "B", "C")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertTrue(self.is_ancestor(a2, self.tip("B")))
        self.assertTrue(self.is_ancestor(self.tip("B"), self.tip("C")))
        self.assertEqual(self.subjects(f"{a2}..B"), ["b1", "b2"])
        self.assertEqual(self.subjects("B..C"), ["c1", "c2"])
        self.assertEqual(done.stdout.splitlines(), [f"pushed {b} {self.tip(b)} from {old[b]}" for b in ("B", "C")])

    def test_a_sibling_pr_on_the_parent_is_not_a_mismatch(self):
        a1, _ = self.stack(("B",))
        self.set_prs(("A", "main"), ("B", "A"), ("S", "A"))
        done = self.rebase("A", a1, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)

    def test_squash_merged_parent_is_not_replayed_and_either_lowest_base_is_accepted(self):
        for lowest_base in ("A", "main"):
            with self.subTest(lowest_base):
                self.setUp()
                self.on("A", "main")
                self.put("s.txt", "base\n", "a1")
                pin = self.put("a.txt", "a\n", "a2")
                self.children(("B", "C"))
                self.push("A", "B", "C")
                self.on("main")
                self.s.git("merge", "-q", "--squash", "A", cwd=self.w)
                self.s.git("commit", "-q", "-m", "A squashed", cwd=self.w)
                self.push("main")
                self.set_prs(("B", lowest_base), ("C", "B"))
                done = self.rebase("main", pin, "B", "C", merged="A")
                self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
                self.assertTrue(self.is_ancestor(self.tip("main"), self.tip("B")))
                self.assertEqual(self.subjects("main..B"), ["b1", "b2"])
                self.assertEqual(self.subjects("B..C"), ["c1", "c2"])

    def test_a_commit_already_on_the_new_parent_is_kept_once(self):
        self.on("A", "main")
        a1 = self.put("s.txt", "base\n", "a1")
        self.on("B", "A")
        self.put("b.txt", "1\n", "b1")
        copied = self.put("fix.txt", "fix\n", "fix")
        self.push("A", "B")
        self.on("A")
        self.s.git("cherry-pick", copied, cwd=self.w)
        self.push("A")
        self.set_prs(("B", "A"))
        done = self.rebase("A", a1, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertTrue(self.is_ancestor(self.tip("A"), self.tip("B")))
        self.assertEqual(self.subjects("A..B"), ["b1"])

    def test_conflict_aborts_and_pushes_only_the_children_below(self):
        a1, a2 = self.stack(("B", "C", "D"), conflict="C")
        old_b = self.tip("B")
        before = {b: self.tip(b) for b in ("C", "D")}
        done = self.rebase("A", a1, "B", "C", "D")
        self.assertEqual({b: self.tip(b) for b in ("C", "D")}, before)
        self.assertTrue(self.is_ancestor(a2, self.tip("B")))
        self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines()[0], f"pushed B {self.tip('B')} from {old_b}")
        self.assertRegex(self.last(done), r"^conflict C: .*s\.txt; unprocessed above: D$")

    def test_a_conflicted_replay_is_aborted_in_the_scratch(self):
        a1, _ = self.stack(("B",), conflict="B")
        log = os.path.join(self.s.root, "git-calls")
        self.write_exec(os.path.join(self.s.root, "bin", "git"),
                        f'echo "$*" >> {shlex.quote(log)}\nexec {shlex.quote(shutil.which("git"))} "$@"\n')
        done = self.rebase("A", a1, "B")
        self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
        with open(log) as f:
            calls = f.read().splitlines()
        self.assertIn(f"-C {self.scratch()} rebase --abort", calls)

    def mismatch_cases(self):
        """name -> (builder returning the rebase.py arguments, the cause the mismatch line must give)."""

        def wrong_base():
            a1, _ = self.stack(("B", "C"))
            self.set_prs(("B", "A"), ("C", "A"))
            return ("A", a1, "B", "C")

        def no_pr():
            a1, _ = self.stack(("B", "C"))
            self.set_prs(("B", "A"))
            return ("A", a1, "B", "C")

        def old_parent_not_ancestor():
            a1, _ = self.stack(("B", "C"))
            self.on("B")
            self.put("b.txt", "3\n", "b3")
            self.push("B")
            return ("A", a1, "B", "C")

        def no_own_commits():
            a1, _ = self.stack(("B",))
            self.s.git("push", "-q", "origin", "B:refs/heads/C", cwd=self.w)
            self.set_prs(("B", "A"), ("C", "B"))
            return ("A", a1, "B", "C")

        def unlisted_on_lower():
            a1, _ = self.stack(("B", "C"))
            self.set_prs(("B", "A"), ("C", "B"), ("X", "B"))
            return ("A", a1, "B", "C")

        def unlisted_on_top():
            a1, _ = self.stack(("B", "C"))
            self.set_prs(("B", "A"), ("C", "B"), ("X", "C"))
            return ("A", a1, "B", "C")

        def stale_old_tip_below_fork_point():
            self.on("A", "main")
            a1 = self.put("s.txt", "base\n", "a1")
            self.children(("B",))
            self.push("A", "B")
            self.on("A")
            a2 = self.put("a.txt", "2\n", "a2")
            self.s.git("rebase", "-q", "A", "B", cwd=self.w)
            self.on("A")
            self.put("a.txt", "3\n", "a3")
            self.push("A", "B")
            self.set_prs(("B", "A"))
            self.assertTrue(self.is_ancestor(a1, self.tip("B")))
            self.assertTrue(self.is_ancestor(a2, self.tip("B")))
            return ("A", a1, "B")

        def old_tip_not_on_new_parent():
            self.on("A", "main")
            a1 = self.put("s.txt", "base\n", "a1")
            self.children(("B",))
            self.on("A", "main")
            self.put("s.txt", "rewritten\n", "a1 rewritten")
            self.push("A", "B")
            self.set_prs(("B", "A"))
            self.assertTrue(self.is_ancestor(a1, self.tip("B")))
            self.assertFalse(self.is_ancestor(a1, self.tip("A")))
            return ("A", a1, "B")

        def old_tip_is_new_parent_tip():
            self.on("A", "main")
            self.put("s.txt", "base\n", "a1")
            a2 = self.put("s.txt", "parent\n", "a2")
            self.children(("B",))
            self.push("A", "B")
            self.set_prs(("B", "A"))
            return ("A", a2, "B")

        return {
            "wrong_base": (wrong_base, r"C: PR #\d+ base is A, not B;"),
            "no_pr": (no_pr, r"C: 0 open PRs have head C;"),
            "old_parent_not_ancestor": (old_parent_not_ancestor, r"C: old parent tip \w+ is not an ancestor"),
            "no_own_commits": (no_own_commits, r"C: no own commits above"),
            "unlisted_on_lower": (unlisted_on_lower, r"B: unlisted PR #\d+ \(X\) is based on B;"),
            "unlisted_on_top": (unlisted_on_top, r"C: unlisted PR #\d+ \(X\) is based on C;"),
            "stale_old_tip_below_fork_point": (stale_old_tip_below_fork_point, r"B: old tip \w+ is not the fork point"),
            "old_tip_not_on_new_parent": (old_tip_not_on_new_parent, r"B: old tip \w+ is not the fork point"),
            "old_tip_is_new_parent_tip": (old_tip_is_new_parent_tip, r"B: old tip is the new parent tip"),
        }

    def test_base_mismatch_fires_before_any_push(self):
        for name, (build, cause) in self.mismatch_cases().items():
            with self.subTest(name):
                self.setUp()
                args = build()
                before = self.refs()
                done = self.rebase(*args)
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertRegex(done.stdout, r"\Abase-mismatch " + cause + r"[^\n]*\n\Z")

    def verify_breaker(self):
        """Git config that makes the replay of a commit subjected c1 gain an extra commit."""
        hooks = os.path.join(self.s.root, "hooks")
        self.write_exec(os.path.join(hooks, "post-rewrite"),
                        '[ "$1" = rebase ] || exit 0\n'
                        'git log --format=%s -3 | grep -qx c1 || exit 0\n'
                        'git commit -q --allow-empty -m extra\n')
        return {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.hooksPath", "GIT_CONFIG_VALUE_0": hooks}

    def test_verify_failure_pushes_nothing_from_that_child_up(self):
        a1, a2 = self.stack(("B", "C", "D"))
        old_b = self.tip("B")
        before = {b: self.tip(b) for b in ("C", "D")}
        done = self.rebase("A", a1, "B", "C", "D", env=self.verify_breaker())
        self.assertEqual({b: self.tip(b) for b in ("C", "D")}, before)
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertTrue(self.is_ancestor(a2, self.tip("B")))
        self.assertEqual(done.stdout.splitlines()[0], f"pushed B {self.tip('B')} from {old_b}")
        self.assertRegex(self.last(done), r"^failed C: verify: commit \w+ is not one of the child's own commits")
        self.assertTrue(self.last(done).endswith("; unprocessed above: D"))

    def test_verify_matches_author_author_date_and_whole_message_not_the_subject(self):
        amends = {
            "author": "--no-edit --author='Other Tester <other@example.invalid>'",
            "author date": "--no-edit --date=2001-02-03T04:05:06",
            "message body": "-m b2 -m 'a body the child never had'",
        }
        for name, amend in amends.items():
            with self.subTest(name):
                self.setUp()
                a1, _ = self.stack(("B",))
                before = self.refs()
                hooks = os.path.join(self.s.root, "hooks")
                self.write_exec(os.path.join(hooks, "post-rewrite"),
                                '[ "$1" = rebase ] || exit 0\n'
                                'git log --format=%s -1 | grep -qx b2 || exit 0\n'
                                f'git commit -q --amend {amend}\n')
                env = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.hooksPath", "GIT_CONFIG_VALUE_0": hooks}
                done = self.rebase("A", a1, "B", env=env)
                self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
                self.assertRegex(done.stdout, r"\Afailed B: verify: commit \w+ is not one of the child's own commits")
                self.assertEqual(self.refs(), before)

    def refuse_on_origin(self, branch):
        self.write_exec(os.path.join(self.s.origin, "hooks", "update"),
                        f'[ "$1" != refs/heads/{branch} ] || {{ echo "{branch} is protected" >&2; exit 1; }}\n')

    def test_rejected_push_stops_the_cascade(self):
        a1, _ = self.stack(("B", "C", "D"))
        before = {b: self.tip(b) for b in ("C", "D")}
        self.refuse_on_origin("C")
        done = self.rebase("A", a1, "B", "C", "D")
        self.assertEqual({b: self.tip(b) for b in ("C", "D")}, before)
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertRegex(self.last(done), r"^failed C: push: .*; unprocessed above: D$")

    def test_lease_rejects_a_child_moved_after_the_fetch(self):
        a1, _ = self.stack(("B", "C"))
        self.move_on_list("C")
        done = self.rebase("A", a1, "B", "C")
        self.assertEqual(self.subjects("B..C")[-1], "moved")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertRegex(self.last(done), r"^failed C: push: .*; unprocessed above: none$")

    def test_scratch_checkout_is_removed_on_every_exit(self):
        def clean():
            a1, _ = self.stack(("B",))
            return ("A", a1, "B"), None, OK

        def conflict():
            a1, _ = self.stack(("B",), conflict="B")
            return ("A", a1, "B"), None, CONFLICT

        def mismatch():
            a1, _ = self.stack(("B",))
            self.set_prs()
            return ("A", a1, "B"), None, MISMATCH

        def verify():
            a1, _ = self.stack(("C",))
            return ("A", a1, "C"), self.verify_breaker(), FAILED

        def rejected():
            a1, _ = self.stack(("B",))
            self.refuse_on_origin("B")
            return ("A", a1, "B"), None, FAILED

        def lease():
            a1, _ = self.stack(("B",))
            self.move_on_list("B")
            return ("A", a1, "B"), None, FAILED

        def gh_fails():
            a1, _ = self.stack(("B",))
            self.write_exec(os.path.join(self.s.root, "bin", "gh"), "echo 'gh: auth required' >&2\nexit 4\n")
            return ("A", a1, "B"), None, FAILED

        for build in (clean, conflict, mismatch, verify, rejected, lease, gh_fails):
            with self.subTest(build.__name__):
                self.setUp()
                args, env, code = build()
                done = self.rebase(*args, env=env)
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertTrue(os.path.isdir(os.path.dirname(self.scratch())), "the scratch was made")
                self.assertFalse(os.path.exists(self.scratch()))

    def test_repo_md_gaps_are_usage_errors_with_no_gh_call_or_checkout(self):
        repo_md = os.path.join(self.s.factory, "REPO.md")
        with open(repo_md) as f:
            text = f.read()
        cases = {"no REPO.md": (None, "no REPO.md in ")}
        for key in ("host", "repo", "prAuthor"):
            cases[f"empty {key}"] = (re.sub(rf"(?m)^{key}:.*$", f'{key}: ""', text), f"REPO.md has no {key}")
        a1, _ = self.stack(("B",))
        for name, (content, message) in cases.items():
            with self.subTest(name):
                if content is None:
                    os.remove(repo_md)
                else:
                    with open(repo_md, "w") as f:
                        f.write(content)
                done = self.rebase("A", a1, "B")
                self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
                self.assertIn(message, done.stderr)
                self.assertFalse(os.path.exists(self.calls))
                self.assertFalse(os.path.exists(os.path.join(self.s.factory, WORKTREE_ROOT)))


class ForkCase(RebaseCase):
    """The fork form: one PR on main, with no PR below or above it, that fell behind main."""

    MERGE_FAILED = "10:00 needs-you: #7 not auto-merged: merge-failed gh pr merge: not mergeable"

    def standalone(self, conflict=False, behind=True, state="DIRTY", milestone="none", status="in_review", pr="",
                   declines=()):
        """B (b1, b2) built on main, pushed; then main moves on by m2 unless `behind` is false. `declines` are
        run-log lines; B's PR is 7."""
        self.on("main")
        self.put("s.txt", "base\n", "m1")
        self.push("main")
        self.on("B", "main")
        self.put("b.txt", "1\n", "b1")
        self.put("s.txt" if conflict else "b.txt", "2\n", "b2")
        self.push("B")
        if behind:
            self.on("main")
            self.put("s.txt", "moved\n", "m2")
            self.push("main")
        self.set_fork_pr(state)
        if status is not None:
            self.s.add_row(id="T-1", title="t", milestone=milestone, status=status, branch="B", pr=pr)
        if declines:
            self.run_log(*declines)
        return self.tip("B")

    def run_log(self, *lines):
        os.makedirs(os.path.join(self.s.project, "reports"), exist_ok=True)
        with open(os.path.join(self.s.project, "reports", "run-20261223-000000.md"), "w") as f:
            f.write("".join(line + "\n" for line in lines))

    def merge_failed(self, **kw):
        """B's one row is awaiting_merge for PR 7, whose latest decline is merge-failed."""
        return self.standalone(status="awaiting_merge", pr="7", declines=(self.MERGE_FAILED,), **kw)

    def set_fork_pr(self, state):
        ghstub.write_prs(self.prs_file, [(7, "B", "main", state)])

    def fork(self, *tail, env=None):
        return self.s.run("scripts/rebase.py", self.s.project, "main", "fork", *tail, env=env)


class ForkTest(ForkCase):
    def test_behind_pr_of_any_milestone_lands_its_own_commits_on_the_new_base(self):
        for milestone in MILESTONES:
            with self.subTest(milestone):
                self.setUp()
                old = self.standalone(milestone=milestone)
                done = self.fork("--expect", old, "B")
                self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
                self.assertEqual(self.subjects("main~1..B"), ["m2", "b1", "b2"])
                self.assertEqual(done.stdout.splitlines(), [f"pushed B {self.tip('B')} from {old}"])

    def test_only_an_in_review_or_merge_failed_awaiting_merge_row_of_any_milestone_reading_dirty_or_behind_is_pushed(self):
        cases = {
            "awaiting_merge": ({"status": "awaiting_merge"}, r"graph row status is 'awaiting_merge'"),
            "awaiting_merge merge-failed": ({"status": "awaiting_merge", "pr": "7", "declines": (self.MERGE_FAILED,)},
                                            None),
            "awaiting_merge merge-failed CLEAN": ({"status": "awaiting_merge", "pr": "7", "state": "CLEAN",
                                                  "declines": (self.MERGE_FAILED,)}, r"PR merge state is CLEAN"),
            "no row": ({"status": None}, r"0 graph rows have branch B"),
            "CLEAN": ({"state": "CLEAN"}, r"PR merge state is CLEAN"),
            "UNKNOWN": ({"state": "UNKNOWN"}, r"PR merge state is UNKNOWN"),
            "DRAFT": ({"state": "DRAFT"}, r"PR merge state is DRAFT"),
            "DIRTY": ({"state": "DIRTY"}, None),
            "BEHIND": ({"state": "BEHIND"}, None),
        }
        for milestone in MILESTONES:
            for name, (kw, cause) in cases.items():
                if name == "no row" and milestone != "none":
                    continue
                with self.subTest(milestone=milestone, case=name):
                    self.setUp()
                    old = self.standalone(milestone=milestone, **kw)
                    before = self.refs()
                    done = self.fork("--expect", old, "B")
                    if cause is None:
                        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
                        self.assertEqual(self.subjects("main~1..B"), ["m2", "b1", "b2"])
                        continue
                    self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                    self.assertEqual(self.refs(), before)
                    self.assertRegex(done.stdout, r"\Abase-mismatch B: " + cause)

    def test_expected_tip_other_than_the_fetched_origin_tip_pushes_nothing(self):
        self.standalone()
        self.on("B")
        local = self.put("l.txt", "l\n", "local only")
        before = self.refs()
        done = self.fork("--expect", local, "B")
        self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
        self.assertEqual(self.refs(), before)
        self.assertRegex(done.stdout, r"\Abase-mismatch B: origin/B is \w+, not the expected tip ")

    def test_lease_rejects_a_branch_moved_after_the_fetch(self):
        old = self.standalone()
        self.move_on_list("B")
        done = self.fork("--expect", old, "B")
        self.assertEqual(self.subjects("main..B")[-1], "moved")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertRegex(self.last(done), r"^failed B: push: .*; unprocessed above: none$")

    def test_branch_already_on_the_base_tip_is_a_mismatch(self):
        old = self.standalone(behind=False)
        done = self.fork("--expect", old, "B")
        self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"\Abase-mismatch B: old tip is the new parent tip")

    def test_conflict_of_any_milestone_is_reported_pushes_nothing_and_removes_the_scratch(self):
        for milestone in MILESTONES:
            with self.subTest(milestone):
                self.setUp()
                old = self.standalone(conflict=True, milestone=milestone)
                before = self.refs()
                done = self.fork("--expect", old, "B")
                self.assertEqual(self.refs(), before)
                self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
                self.assertRegex(self.last(done), r"^conflict B: .*s\.txt; unprocessed above: none$")
                self.assertFalse(os.path.exists(self.scratch("main")))

    def test_scratch_checkout_is_removed_on_every_exit(self):
        def clean():
            return self.standalone(), OK

        def conflict():
            return self.standalone(conflict=True), CONFLICT

        def mismatch():
            return self.standalone(state="CLEAN"), MISMATCH

        def lease():
            old = self.standalone()
            self.move_on_list("B")
            return old, FAILED

        def unreadable_graph():
            old = self.standalone()
            os.remove(os.path.join(self.s.project, "TASK-GRAPH.md"))
            return old, FAILED

        for build in (clean, conflict, mismatch, lease, unreadable_graph):
            with self.subTest(build.__name__):
                self.setUp()
                old, code = build()
                done = self.fork("--expect", old, "B")
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertFalse(os.path.exists(self.scratch("main")))

    def test_unreadable_graph_fails_before_any_push(self):
        old = self.standalone()
        os.remove(os.path.join(self.s.project, "TASK-GRAPH.md"))
        before = self.refs()
        done = self.fork("--expect", old, "B")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertEqual(self.refs(), before)
        self.assertRegex(self.last(done), r"^failed B: graph\.py list: ")

    def test_two_graph_rows_of_any_milestone_for_the_branch_are_a_mismatch(self):
        for milestone in MILESTONES:
            with self.subTest(milestone):
                self.setUp()
                old = self.standalone(milestone=milestone)
                self.s.add_row(id="T-2", title="t2", milestone=milestone, status="in_review", branch="B")
                before = self.refs()
                done = self.fork("--expect", old, "B")
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertRegex(done.stdout, r"\Abase-mismatch B: 2 graph rows have branch B")

    def test_a_pr_stacked_above_the_child_of_any_milestone_is_a_mismatch(self):
        for milestone in MILESTONES:
            with self.subTest(milestone):
                self.setUp()
                old = self.standalone(milestone=milestone)
                self.on("C", "B")
                self.put("c.txt", "1\n", "c1")
                self.push("C")
                ghstub.write_prs(self.prs_file, [(7, "B", "main", "DIRTY"), (8, "C", "B")])
                before = self.refs()
                done = self.fork("--expect", old, "B")
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertRegex(done.stdout, r"\Abase-mismatch B: unlisted PR #8 \(C\) is based on B")

    def test_expected_tip_may_be_an_abbreviated_commit_name(self):
        old = self.standalone()
        done = self.fork("--expect", old[:10], "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertEqual(self.subjects("main~1..B"), ["m2", "b1", "b2"])

    def test_expected_tip_that_names_no_commit_pushes_nothing(self):
        self.standalone()
        before = self.refs()
        done = self.fork("--expect", "0123456789abcdef", "B")
        self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
        self.assertEqual(self.refs(), before)
        self.assertRegex(done.stdout, r"\Abase-mismatch B: origin/B is \w+, not the expected tip ")

    def test_usage_errors_make_no_gh_call_and_no_checkout(self):
        old = self.standalone()
        cases = {
            "fork without --expect": (("fork", "B"), "fork needs --expect"),
            "--expect with a hex old tip": ((old[:12], "--expect", old, "B"), "--expect is accepted only with fork"),
            "--merged before --expect": (("fork", "--merged", "X", "--expect", old, "B"), "fork does not take --merged"),
            "--merged after --expect": (("fork", "--expect", old, "--merged", "X", "B"), "fork does not take --merged"),
            "two children": (("fork", "--expect", old, "B", "C"), "exactly one child"),
            "malformed tip": (("fork", "--expect", "xyz123g", "B"), "bad --expect tip"),
        }
        for name, (args, message) in cases.items():
            with self.subTest(name):
                done = self.s.run("scripts/rebase.py", self.s.project, "main", *args)
                self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
                self.assertIn(message, done.stderr)
                self.assertFalse(os.path.exists(self.calls))
                self.assertFalse(os.path.exists(os.path.join(self.s.factory, WORKTREE_ROOT)))


class CallerTest(ForkCase):
    """--caller: one action line last on every exit path, and the head record of each pushed child."""

    STACK_CALLERS = {"update-push": "babysit-start", "fixed": "babysit-start", "direct": "babysit-start",
                     "automerge": "bookkeeping", "reconcile": "bookkeeping"}

    def checkpoint_path(self):
        return os.path.join(self.s.project, "checkpoint.json")

    def write_checkpoint(self, data):
        with open(self.checkpoint_path(), "w") as f:
            json.dump(data, f)
        with open(self.checkpoint_path()) as f:
            return f.read()

    def read_checkpoint(self):
        with open(self.checkpoint_path()) as f:
            return f.read()

    def rows(self, *branches):
        """One in_review graph row per branch, the PR numbers set_prs gives (A is 10, then 11, ...)."""
        for n, b in enumerate(branches, 11):
            self.s.add_row(id=f"T-{n}", title="t", milestone="M1", status="in_review", branch=b, pr=str(n))

    def call(self, caller, *args, env=None):
        return self.s.run("scripts/rebase.py", self.s.project, "--caller", caller, *args, env=env)

    def assert_action(self, done, line):
        out = done.stdout.splitlines()
        self.assertEqual(out[-1:], [line], done.stdout + done.stderr)
        self.assertEqual([o for o in out if o.startswith("action:")], [line])

    def test_each_stack_caller_and_exit_prints_its_action_line_last(self):
        for caller, clean in self.STACK_CALLERS.items():
            cases = {
                "clean": (OK, clean, lambda: (self.stack(("B", "C"))[0], {})),
                "conflict": (CONFLICT, "action: rebase-agent from C",
                             lambda: (self.stack(("B", "C"), conflict="C")[0], {})),
                "verify failure": (FAILED, "action: needs-you",
                                   lambda: (self.stack(("B", "C"))[0], RebaseTest.verify_breaker(self))),
            }
            for name, (code, line, build) in cases.items():
                with self.subTest(caller=caller, case=name):
                    self.setUp()
                    a1, env = build()
                    done = self.call(caller, "A", a1, "B", "C", env=env)
                    self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                    self.assert_action(done, line if line.startswith("action:") else "action: " + line)
            with self.subTest(caller=caller, case="mismatch"):
                self.setUp()
                a1, _ = self.stack(("B", "C"))
                self.set_prs(("A", "main"), ("B", "main"), ("C", "B"))
                done = self.call(caller, "A", a1, "B", "C")
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertRegex(done.stdout, r"\Abase-mismatch B: ")
                self.assert_action(done, "action: rebase-agent whole-stack")
            with self.subTest(caller=caller, case="usage after --caller"):
                self.setUp()
                done = self.call(caller, "A", "nothex", "B")
                self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "action: needs-you\n")
                self.assertFalse(os.path.exists(self.calls))

    def test_behind_caller_routes_each_fork_exit(self):
        old = self.standalone()
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assert_action(done, "action: resync B")
        self.setUp()
        old = self.standalone(conflict=True)
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
        self.assert_action(done, "action: rebase-agent one-pr B")

    def test_behind_caller_routes_a_merge_failed_awaiting_merge_row_like_an_in_review_one(self):
        old = self.merge_failed()
        self.write_checkpoint({"openPRs": {"7": {"headSha": old}}})
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertEqual(self.subjects("main~1..B"), ["m2", "b1", "b2"])
        self.assertEqual(done.stdout.splitlines(), [f"pushed B {self.tip('B')} from {old}", "action: resync B"])
        self.assertEqual(json.loads(self.read_checkpoint()), {"openPRs": {"7": {"headSha": self.tip("B")}}})
        self.setUp()
        old = self.merge_failed(conflict=True)
        before = self.refs()
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
        self.assertEqual(self.refs(), before)
        self.assertRegex(done.stdout, r"\Aconflict B: .*s\.txt; unprocessed above: none\n")
        self.assert_action(done, "action: rebase-agent one-pr B")

    def test_behind_caller_sends_each_refusal_to_needs_you_and_pushes_nothing(self):
        def two_rows():
            old = self.standalone()
            self.s.add_row(id="T-2", title="t", milestone="none", status="in_review", branch="B")
            return old

        def unexpected_tip():
            self.standalone()
            self.on("B")
            return self.put("l.txt", "l\n", "local only")

        def awaiting(pr="7", *declines):
            return lambda: self.standalone(status="awaiting_merge", pr=pr, declines=declines)

        def unreadable_declines():
            old = self.merge_failed()
            os.makedirs(os.path.join(self.s.project, "reports", "run-20261224-000000.md"))
            return old

        refused = "graph row status is 'awaiting_merge', not in_review"
        cases = {
            "awaiting_merge": (lambda: self.standalone(status="awaiting_merge"), "graph row status is 'awaiting_merge'"),
            "awaiting_merge, no decline": (awaiting("7", "10:00 nothing"), refused),
            "awaiting_merge, another class": (
                awaiting("7", "10:00 needs-you: #7 not auto-merged: checks-failed head %s" % ("a" * 40)), refused),
            "awaiting_merge, merge-failed then another class": (
                awaiting("7", self.MERGE_FAILED, "11:00 needs-you: #7 not auto-merged: checks-pending"), refused),
            "awaiting_merge, merge-failed cleared": (
                awaiting("7", self.MERGE_FAILED, "11:00 resolved: PR #7 run-1.md (closed)"), refused),
            "awaiting_merge, pr cell not a bare number": (
                awaiting("7a", "10:00 needs-you: #7a not auto-merged: merge-failed x"), refused),
            "awaiting_merge, unreadable decline files": (unreadable_declines, refused),
            "draft, merge-failed": (lambda: self.standalone(status="draft", pr="7", declines=(self.MERGE_FAILED,)),
                                    "graph row status is 'draft'"),
            "no row":(lambda: self.standalone(status=None), "0 graph rows have branch B"),
            "two rows": (two_rows, "2 graph rows have branch B"),
            "CLEAN": (lambda: self.standalone(state="CLEAN"), "PR merge state is CLEAN"),
            "unexpected tip": (unexpected_tip, r"origin/B is \w+, not the expected tip"),
            "tip names no commit": (lambda: (self.standalone(), "0123456789abcdef")[1],
                                    r"origin/B is \w+, not the expected tip"),
        }
        for name, (build, cause) in cases.items():
            with self.subTest(name):
                self.setUp()
                old = build()
                cp = self.write_checkpoint({"openPRs": {"7": {"headSha": "a" * 40}}, "other": 1})
                before = self.refs()
                done = self.call("behind", "main", "fork", "--expect", old, "B")
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertEqual(self.read_checkpoint(), cp)
                self.assertRegex(done.stdout, r"\Abase-mismatch B: " + cause)
                self.assert_action(done, "action: needs-you")

    def test_behind_caller_refuses_an_awaiting_merge_row_whose_merge_failed_decline_belongs_to_another_pr(self):
        for name, line in {
            "other number": "10:00 needs-you: #8 not auto-merged: merge-failed gh pr merge: not mergeable",
            "longer number sharing the prefix": "10:00 needs-you: #70 not auto-merged: merge-failed x",
        }.items():
            with self.subTest(name):
                self.setUp()
                old = self.standalone(status="awaiting_merge", pr="7", declines=(line,))
                before = self.refs()
                done = self.call("behind", "main", "fork", "--expect", old, "B")
                self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertRegex(done.stdout, r"\Abase-mismatch B: graph row status is 'awaiting_merge', not in_review")
                self.assert_action(done, "action: needs-you")

    def test_behind_caller_launches_the_agent_for_a_mismatch_that_is_not_a_refusal(self):
        old = self.standalone()
        self.on("C", "B")
        self.put("c.txt", "1\n", "c1")
        self.push("C")
        ghstub.write_prs(self.prs_file, [(7, "B", "main", "DIRTY"), (8, "C", "B")])
        before = self.refs()
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, MISMATCH, done.stdout + done.stderr)
        self.assertEqual(self.refs(), before)
        self.assert_action(done, "action: rebase-agent whole-stack")

    def test_behind_caller_with_an_unreadable_graph_is_needs_you(self):
        old = self.standalone()
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "a") as f:
            f.write("| broken |\n")
        done = self.call("behind", "main", "fork", "--expect", old, "B")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assert_action(done, "action: needs-you")

    def test_caller_and_form_must_agree(self):
        old = self.standalone()
        cases = {
            "behind with a hex old tip": ("behind", ("main", old[:12], "B")),
            "fork with update-push": ("update-push", ("main", "fork", "--expect", old, "B")),
            "fork with reconcile": ("reconcile", ("main", "fork", "--expect", old, "B")),
        }
        for name, (caller, args) in cases.items():
            with self.subTest(name):
                done = self.call(caller, *args)
                self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "action: needs-you\n")
                self.assertFalse(os.path.exists(self.calls))
                self.assertFalse(os.path.exists(os.path.join(self.s.factory, WORKTREE_ROOT)))

    def test_a_bad_caller_value_is_a_usage_error_with_empty_stdout(self):
        old = self.standalone()
        for args in (("--caller", "babysit", "main", "fork", "--expect", old, "B"), ("--caller",)):
            with self.subTest(args):
                done = self.s.run("scripts/rebase.py", self.s.project, *args)
                self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertIn("--caller takes", done.stderr)
                self.assertFalse(os.path.exists(self.calls))

    def test_each_pushed_head_is_recorded_and_other_entries_kept(self):
        a1, _ = self.stack(("B", "C"))
        self.rows("B", "C")
        self.write_checkpoint({"openPRs": {"11": {"headSha": "b" * 40, "x": 1}, "99": {"headSha": "c" * 40}},
                               "lastBaseSha": "d" * 40})
        done = self.call("fixed", "A", a1, "B", "C")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        cp = json.loads(self.read_checkpoint())
        self.assertEqual(cp, {"openPRs": {"11": {"headSha": self.tip("B"), "x": 1},
                                          "12": {"headSha": self.tip("C")},
                                          "99": {"headSha": "c" * 40}},
                              "lastBaseSha": "d" * 40})
        self.assertEqual(done.stderr, "")

    def test_a_partial_push_records_only_the_children_pushed(self):
        a1, _ = self.stack(("B", "C"), conflict="C")
        self.rows("B", "C")
        done = self.call("reconcile", "A", a1, "B", "C")
        self.assertEqual(done.returncode, CONFLICT, done.stdout + done.stderr)
        self.assertEqual(json.loads(self.read_checkpoint()), {"openPRs": {"11": {"headSha": self.tip("B")}}})
        self.assert_action(done, "action: rebase-agent from C")

    def test_a_child_with_no_usable_pr_cell_is_not_recorded(self):
        cases = {
            "no row": ([], "0 graph rows have branch B"),
            "two rows": ([("T-1", "11"), ("T-2", "11")], "2 graph rows have branch B"),
            "empty pr": ([("T-1", "")], "pr cell '' is not a PR number"),
            "hash pr": ([("T-1", "#11")], "pr cell '#11' is not a PR number"),
            "leading zero": ([("T-1", "011")], "pr cell '011' is not a PR number"),
        }
        for name, (rows, cause) in cases.items():
            with self.subTest(name):
                self.setUp()
                a1, _ = self.stack(("B",))
                for rid, pr in rows:
                    self.s.add_row(id=rid, title="t", milestone="M1", status="in_review", branch="B", pr=pr)
                cp = self.write_checkpoint({"openPRs": {}})
                done = self.call("update-push", "A", a1, "B")
                self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
                self.assertEqual(self.read_checkpoint(), cp)
                self.assertIn("head of B not recorded: " + cause, done.stderr)
                self.assert_action(done, "action: babysit-start")

    def test_an_unreadable_checkpoint_records_nothing_and_keeps_the_exit(self):
        a1, _ = self.stack(("B",))
        self.rows("B")
        with open(self.checkpoint_path(), "w") as f:
            f.write("{not json")
        done = self.call("automerge", "A", a1, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertEqual(self.read_checkpoint(), "{not json")
        self.assertIn("head of B not recorded: checkpoint.json", done.stderr)
        self.assert_action(done, "action: bookkeeping")

    def test_without_caller_nothing_is_recorded_and_no_action_line(self):
        a1, _ = self.stack(("B", "C"))
        self.rows("B", "C")
        cp = self.write_checkpoint({"openPRs": {"11": {"headSha": "b" * 40}}})
        done = self.rebase("A", a1, "B", "C")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertEqual(self.read_checkpoint(), cp)
        self.assertNotIn("action:", done.stdout)

    def test_the_action_line_follows_a_cleanup_line(self):
        a1, _ = self.stack(("B",))
        root = os.path.join(self.s.factory, WORKTREE_ROOT)
        self.addCleanup(lambda: os.path.isdir(root) and os.chmod(root, 0o755))
        with open(self.on_list, "w") as f:
            f.write(f"chmod a-w {shlex.quote(root)}\n")
        done = self.call("direct", "A", a1, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        out = done.stdout.splitlines()
        self.assertRegex(out[-2], r"^cleanup: ", done.stdout + done.stderr)
        self.assert_action(done, "action: babysit-start")

    def test_the_action_line_is_printed_on_a_signal_exit(self):
        for sig in ("TERM", "INT"):
            with self.subTest(sig):
                self.setUp()
                a1, _ = self.stack(("B",))
                with open(self.on_list, "w") as f:
                    f.write("p=$PPID t=\n"
                            "while [ \"$p\" -gt 1 ]; do\n"
                            "  tr '\\0' ' ' < /proc/$p/cmdline | grep -Eq '^[^ ]*python3?[.0-9]* [^ ]*/scripts/rebase\\.py ' && t=$p\n"
                            "  p=$(ps -o ppid= -p \"$p\" | tr -d ' ')\n"
                            "done\n"
                            f"[ -n \"$t\" ] && kill -{sig} \"$t\"\n")
                before = self.refs()
                done = self.call("update-push", "A", a1, "B")
                self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
                self.assertEqual(self.refs(), before)
                self.assertEqual(done.stdout, "action: needs-you\n")
                self.assertTrue(os.path.isdir(os.path.dirname(self.scratch())), "the scratch was made")
                self.assertFalse(os.path.exists(self.scratch()))


class PortTest(ForkCase):
    """What only the Python port can show: its header, the `.py` names in its lines, and an exception's exit."""

    # Step 2 of the header: what rebase.sh did, and what rebase.py does instead.
    SHELL_PR_LIST = (
        '#   2. `gh pr list --repo <host>/<repo> --search "is:open is:pr author:<prAuthor>"\n'
        "#      --json number,headRefName,baseRefName --limit 100` (the fork form adds mergeStateStatus).\n")
    REST_PR_LIST = (
        "#   2. The open PRs whose author is <prAuthor> (`@me` is the user gh is signed in as, `app/<name>` a\n"
        "#      GitHub App), read over REST (ghapi.py). The fork form also reads the child's PR alone, for its\n"
        "#      mergeStateStatus. A failed read is a failure.\n")

    def test_the_header_is_the_shell_header_with_the_name_changed(self):
        with open(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "rebase.json")) as f:
            commit = json.load(f)["origin"]["commit"]
        require_history(self, PLUGIN_ROOT, commit)
        with open(os.path.join(Scratch.old_scripts(commit), "scripts", "rebase.sh")) as f:
            shell = f.read()
        self.assertEqual(shell.count(self.SHELL_PR_LIST), 1)
        lines = shell.replace(self.SHELL_PR_LIST, self.REST_PR_LIST).splitlines()[1:]
        header = []
        for line in lines:
            if not line.startswith("#"):
                break
            header.append(line[2:] if line.startswith("# ") else line[1:])
        with open(os.path.join(PLUGIN_ROOT, "scripts", "rebase.py")) as f:
            doc = ast.get_docstring(ast.parse(f.read()))
        base = "\n".join(header).replace("rebase.sh", "rebase.py")
        for n, (shell, port) in enumerate(PORT_ONLY_STATEMENTS):
            self.assertEqual((base.count(shell), doc.count(port)), (1, 1), n)
            base, doc = base.replace(shell, "<port-only %d>" % n), doc.replace(port, "<port-only %d>" % n)
        self.assertEqual(doc, base)

    def test_usage_lines_and_the_head_record_name_rebase_py(self):
        done = self.s.run("scripts/rebase.py", self.s.project, "A", "nothex", "B")
        self.assertEqual(done.returncode, USAGE, done.stdout + done.stderr)
        self.assertEqual(done.stderr.splitlines(), [
            "rebase.py: bad old tip: 'nothex'",
            "usage: rebase.py <project-dir> [--caller <caller>] <parent> <old-tip> [--merged <merged>] <child>...",
            "       rebase.py <project-dir> [--caller behind] <parent> fork --expect <tip> <child>"])
        a1, _ = self.stack(("B",))
        done = self.s.run("scripts/rebase.py", self.s.project, "--caller", "fixed", "A", a1, "B")
        self.assertEqual(done.returncode, OK, done.stdout + done.stderr)
        self.assertEqual(done.stderr, "rebase.py: head of B not recorded: 0 graph rows have branch B\n")

    def test_a_failed_push_names_push_py(self):
        a1, _ = self.stack(("B",))
        self.write_exec(os.path.join(self.s.root, "bin", "git"),
                        f'case " $* " in *" push origin "*) exit 1 ;; esac\nexec {shlex.quote(shutil.which("git"))} "$@"\n')
        done = self.rebase("A", a1, "B")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "failed B: push: push.py exited non-zero; unprocessed above: none\n")

    def test_an_unexpected_exception_exits_1_through_the_cleanup(self):
        a1, _ = self.stack(("B", "C"))
        runner = os.path.join(self.s.root, "raising.py")
        with open(runner, "w") as f:
            f.write("import importlib.util, sys\n"
                    f"spec = importlib.util.spec_from_file_location('rebase', {os.path.join(PLUGIN_ROOT, 'scripts', 'rebase.py')!r})\n"
                    "rebase = importlib.util.module_from_spec(spec)\n"
                    "spec.loader.exec_module(rebase)\n"
                    "def boom(self):\n"
                    "    raise RuntimeError('boom')\n"
                    "rebase.Rebase.check_commits = boom\n"
                    "sys.exit(rebase.main(sys.argv[1:]))\n")
        before = self.refs()
        done = self.s.run(runner, self.s.project, "--caller", "fixed", "A", a1, "B", "C")
        self.assertEqual(done.returncode, FAILED, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.refs(), before)
        self.assertTrue(os.path.isdir(os.path.dirname(self.scratch())), "the scratch was made")
        self.assertFalse(os.path.exists(self.scratch()))
        self.assertEqual(done.stdout.splitlines(), ["failed B: unexpected error: RuntimeError: boom; unprocessed above: C",
                                                    "action: needs-you"])


if __name__ == "__main__":
    unittest.main()
