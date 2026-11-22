import json
import os
import re
import shlex
import stat
import subprocess
import unittest

from fixture import WORKTREE_ROOT, ScratchCase

OK, FAILED, USAGE, CONFLICT, MISMATCH = 0, 1, 2, 3, 4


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
                        f"[ ! -f {shlex.quote(self.on_list)} ] || bash {shlex.quote(self.on_list)} >&2\n"
                        f"cat {shlex.quote(self.prs_file)}\n")
        self.set_prs()

    @staticmethod
    def write_exec(path, body):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def set_prs(self, *pairs):
        rows = [{"number": n, "headRefName": h, "baseRefName": b} for n, (h, b) in enumerate(pairs, 10)]
        with open(self.prs_file, "w") as f:
            json.dump(rows, f)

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
        return self.s.run("scripts/rebase.sh", *args, env=env)

    def scratch(self, parent="A"):
        return os.path.join(self.s.factory, WORKTREE_ROOT, f"rebase-{parent}")

    def last(self, done):
        return done.stdout.splitlines()[-1]


class RebaseTest(RebaseCase):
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

    def mismatch_cases(self):
        """name -> (builder returning the rebase.sh arguments, the cause the mismatch line must give)."""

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

    def move_on_list(self, branch):
        """The gh stub pushes a new commit to <branch> on origin while the PR list is read."""
        with open(self.on_list, "w") as f:
            f.write(f"set -e\ncd {shlex.quote(self.w)}\ngit checkout -q {branch}\n"
                    "echo moved > moved.txt\ngit add moved.txt\ngit commit -q -m moved\n"
                    f"git push -q origin {branch}\n")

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


if __name__ == "__main__":
    unittest.main()
