import hashlib
import os
import re
import shutil
import subprocess
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = "scripts/checkout.sh"
ACTION_LINE = re.compile(r"^(created|reused|updated) \S+ [0-9a-f]{40}$|^fetched \S+ [0-9a-f]{40}$"
                         r"|^(removed|absent) \S+$")


class CheckoutCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.s.factory, "worktrees")
        self.gh_log = os.path.join(self.s.root, "gh-calls")
        self.git_log = os.path.join(self.s.root, "git-calls")
        self.others = 0
        self.checkout_sh = os.path.realpath(os.path.join(PLUGIN_ROOT, SCRIPT))
        self.uses_legacy = False
        self.write_gh_logger()
        self.origin_refs = self.refs(self.s.origin)
        self.addCleanup(self.assert_no_gh_call_and_origin_untouched)

    def write_gh_logger(self):
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "$@" >> "{self.gh_log}"\nexit 1\n')
        os.chmod(path, 0o755)

    def assert_no_gh_call_and_origin_untouched(self):
        if os.path.exists(self.gh_log):
            self.assertEqual(open(self.gh_log).read(), "", "checkout.sh called gh")
        self.assertEqual(self.refs(self.s.origin), self.origin_refs, "origin refs changed")

    def refs(self, repo):
        return self.s.git("for-each-ref", "--format=%(refname) %(objectname)", cwd=repo)

    def heads(self, repo):
        return self.s.git("for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", cwd=repo)

    def head(self, path, ref="HEAD"):
        return self.s.git("rev-parse", ref, cwd=path)

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def co(self, *args, env=None):
        done = self.s.run(SCRIPT, *args, env=env)
        for line in done.stdout.splitlines():
            self.assertRegex(line, ACTION_LINE)
        for line in done.stderr.splitlines():
            self.assertTrue(line.startswith("checkout.sh: "), f"unprefixed stderr line: {line!r}")
        return done

    def task(self, *args, env=None):
        return self.co("task", self.s.project, *args, env=env)

    def fetch(self, target, *branches):
        return self.co("fetch", self.s.project, target, *branches)

    def remove(self, name):
        return self.co("remove", self.s.project, name)

    def ok(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def assert_exit(self, done, code, text=""):
        self.assertEqual(done.returncode, code, done.stderr + done.stdout)
        self.assertIn(text, done.stderr)

    def assert_exit5(self, done, path):
        self.assert_exit(done, 5, path)
        self.assertIn("/code-factory:upgrade", done.stderr)
        self.assertIn(f"bash '{self.checkout_sh}' convert '{self.s.factory}'", done.stderr)

    def tmp_left(self):
        found = []
        for dirpath, dirs, _ in os.walk(self.root):
            found += [os.path.join(dirpath, d) for d in dirs if d.startswith(".tmp-")]
        return found

    def cfg(self, path, key):
        done = subprocess.run(["git", "config", "--local", "--get", key], cwd=path,
                              env=self.s.env, capture_output=True, text=True)
        return done.stdout.strip() if done.returncode == 0 else None

    def push_branch(self, name, path="f.txt", text="x\n"):
        self.s.git("checkout", "-q", "-b", name, "main")
        sha = self.s.commit(self.s.code, path, text, name)
        self.s.git("push", "-q", "origin", name)
        self.s.git("checkout", "-q", "main")
        self.s.git("branch", "-q", "-D", name)
        self.origin_refs = self.refs(self.s.origin)
        return sha

    def origin_clone(self, branch):
        self.others += 1
        other = os.path.join(self.s.root, f"other-{self.others}")
        self.s.git("clone", "-q", "-b", branch, self.s.origin, other, cwd=self.s.root)
        return other

    def push_from(self, other, branch, force=False):
        self.s.git("push", "-q", *(["-f"] if force else []), "origin", branch, cwd=other)
        self.origin_refs = self.refs(self.s.origin)

    def advance_origin(self, branch, path="g.txt", text="g\n"):
        other = self.origin_clone(branch)
        sha = self.s.commit(other, path, text, "remote")
        self.push_from(other, branch)
        return sha

    def rebase_origin(self, branch, old, path, text):
        """Rewrites origin/<branch> as a new base commit plus the patch of `old` (same patch)."""
        other = self.origin_clone(branch)
        self.s.git("reset", "-q", "--hard", old + "~1", cwd=other)
        self.s.commit(other, path, text, "new base")
        self.s.git("cherry-pick", old, cwd=other)
        self.push_from(other, branch, force=True)
        return self.head(other)

    def make_clone(self, path, tag=None, project=None, branch="side"):
        self.s.git("init", "-q", "-b", branch, path)
        self.s.commit(path, "w.txt", "w\n", "w")
        if tag:
            self.s.git("config", "code-factory.checkout", tag, cwd=path)
        if project:
            self.s.git("config", "code-factory.project", project, cwd=path)
        return path

    def make_scratch(self, path, project="other-project"):
        return self.make_clone(path, "scratch", project)

    def git_wrapper(self, body):
        real = shutil.which("git", path=os.environ["PATH"])
        wrap = os.path.join(self.s.root, "bin", "git")
        with open(wrap, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body + f'\nexec {real} "$@"\n')
        os.chmod(wrap, 0o755)

    def fail_git(self, pattern):
        self.git_wrapper(f'case " $* " in *"{pattern}"*) exit 1;; esac')

    def log_git(self):
        self.git_wrapper(f'echo "$*" >> "{self.git_log}"')

    def git_calls(self):
        return open(self.git_log).read().splitlines() if os.path.exists(self.git_log) else []

    def snap(self, path):
        """Everything a refusal must leave alone: refs, HEAD, index, config, and the files."""
        files = {}
        for dirpath, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if d != ".git"]
            for n in names:
                full = os.path.join(dirpath, n)
                files[os.path.relpath(full, path)] = hashlib.sha1(open(full, "rb").read()).hexdigest()
        if os.path.isdir(os.path.join(path, ".git")):
            git = (self.heads(path), self.s.git("symbolic-ref", "-q", "HEAD", cwd=path),
                   self.s.git("ls-files", "-s", cwd=path),
                   open(os.path.join(path, ".git", "config")).read())
        else:
            git = None
        return git, files

    def set_repo_md(self, line):
        repo = os.path.join(self.s.factory, "REPO.md")
        text = open(repo).read()
        text = re.sub(r"(?m)^worktreeRoot:.*\n", line, text)
        with open(repo, "w") as f:
            f.write(text)


class CreateTest(CheckoutCase):
    def test_create_from_origin_base_prints_base_sha_and_leaves_no_tmp_or_upstream(self):
        main = self.head(self.s.code)
        out = self.ok(self.task("eng-1", "origin/main"))
        self.assertEqual(out, f"created {self.p('eng-1')} {main}")
        self.assertEqual(self.head(self.p("eng-1")), main)
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.p("eng-1")), "eng-1")
        self.assertEqual(self.tmp_left(), [])
        self.assertEqual(self.s.git("for-each-ref", "--format=%(upstream)", "refs/heads",
                                    cwd=self.p("eng-1")), "")
        self.assertIsNone(self.cfg(self.p("eng-1"), "branch.eng-1.remote"))

    def test_create_from_bare_base_only_in_another_task_checkout(self):
        self.ok(self.task("eng-1", "origin/main"))
        sha = self.s.commit(self.p("eng-1"), "a.txt", "a\n", "a")
        self.assertNotEqual(sha, self.head(self.s.code))
        out = self.ok(self.task("eng-2", "eng-1"))
        self.assertEqual(out, f"created {self.p('eng-2')} {sha}")
        self.assertEqual(self.s.git("branch", "--format=%(refname:short)", cwd=self.p("eng-2")).split(),
                         ["eng-1", "eng-2"])

    def test_three_segment_branch_is_created_at_nested_path(self):
        out = self.ok(self.task("a/b/c", "origin/main"))
        self.assertTrue(out.startswith(f"created {self.p('a', 'b', 'c')} "))
        self.assertTrue(os.path.isdir(self.p("a", "b", "c", ".git")))
        self.assertEqual(self.tmp_left(), [])

    def test_tmp_dir_is_under_root_named_with_slug_at_and_leaf(self):
        log = os.path.join(self.s.root, "seen")
        self.git_wrapper(f'ls -a "{self.root}" >> "{log}" 2>/dev/null')
        self.ok(self.task("debug/x", "origin/main"))
        seen = open(log).read().splitlines()
        self.assertTrue(any(re.fullmatch(r"\.tmp-test@x-\w{6}", line) for line in seen), seen)

    def test_slug_with_at_is_refused_by_every_subcommand_changing_nothing(self):
        bad = os.path.join(self.s.factory, "projects", "a@b")
        os.makedirs(bad)
        os.makedirs(self.p("keep"))
        existing = self.snap(self.p("keep"))
        for args in (("task", bad, "x", "origin/main"), ("fetch", bad, self.p("keep"), "y"),
                     ("remove", bad, "keep")):
            self.assert_exit(self.co(*args), 2, "bad project slug")
        self.assertEqual(os.listdir(self.root), ["keep"])
        self.assertEqual(self.snap(self.p("keep")), existing)

    def test_clone_config_has_code_repo_origin_url_and_refspec_without_project(self):
        self.ok(self.task("eng-1", "origin/main"))
        path = self.p("eng-1")
        self.assertEqual(self.cfg(path, "code-factory.repo"), self.s.code)
        self.assertEqual(self.cfg(path, "code-factory.checkout"), "task")
        self.assertIsNone(self.cfg(path, "code-factory.project"))
        self.assertEqual(self.cfg(path, "remote.origin.url"), self.s.origin)
        self.assertEqual(self.cfg(path, "remote.origin.fetch"), "+refs/heads/*:refs/remotes/origin/*")
        self.assertFalse(os.path.exists(os.path.join(path, ".git", "objects", "info", "alternates")))

    def test_clone_copies_user_identity_the_code_repo_reports(self):
        self.s.git("config", "--local", "user.name", "Code Local")
        self.assertEqual(self.s.git("config", "--get", "user.email"), "scratch@example.invalid")
        self.ok(self.task("eng-1", "origin/main"))
        self.assertEqual(self.cfg(self.p("eng-1"), "user.name"), "Code Local")
        self.assertEqual(self.cfg(self.p("eng-1"), "user.email"), "scratch@example.invalid")

    def test_clone_has_no_identity_when_the_code_repo_has_none(self):
        for key in ("user.name", "user.email"):
            self.s.git("config", "--file", self.s.env["GIT_CONFIG_GLOBAL"], "--unset", key)
            done = subprocess.run(["git", "config", "--get", key], cwd=self.s.code, env=self.s.env,
                                  capture_output=True, text=True)
            self.assertEqual(done.returncode, 1, f"{key} still set in the code repo")
        self.ok(self.task("eng-1", "origin/main"))
        for key in ("user.name", "user.email"):
            self.assertIsNone(self.cfg(self.p("eng-1"), key))

    def test_clone_branches_and_origin_refs_exclude_code_repo_local_branches(self):
        self.s.git("branch", "local-only")
        self.ok(self.task("eng-1", "origin/main"))
        path = self.p("eng-1")
        self.assertEqual(self.s.git("branch", "--format=%(refname:short)", cwd=path), "eng-1")
        remotes = self.s.git("for-each-ref", "--format=%(refname)", "refs/remotes", cwd=path)
        self.assertIn("refs/remotes/origin/main", remotes)
        self.assertNotIn("local-only", remotes)

    def test_code_repo_gets_no_worktrees_dir_and_keeps_refs_and_config(self):
        self.push_branch("eng-1")
        refs, config = self.refs(self.s.code), open(os.path.join(self.s.code, ".git", "config")).read()
        self.ok(self.task("eng-1"))
        self.ok(self.task("eng-1"))
        self.advance_origin("eng-1")
        self.assertTrue(self.ok(self.task("eng-1")).startswith("updated "))
        self.ok(self.task("eng-2", "eng-1"))
        self.ok(self.fetch(self.p("eng-2"), "eng-1"))
        self.ok(self.remove("eng-2"))
        self.assertFalse(os.path.exists(os.path.join(self.s.code, ".git", "worktrees")))
        self.assertEqual(self.refs(self.s.code), refs)
        self.assertEqual(open(os.path.join(self.s.code, ".git", "config")).read(), config)

    def test_locate_and_run_work_from_inside_a_created_checkout(self):
        self.ok(self.task("eng-1", "origin/main"))
        path = self.p("eng-1")
        self.assertEqual(self.ok(self.s.run("scripts/locate.sh", cwd=path)), self.s.factory)
        repo = os.path.join(self.s.factory, "REPO.md")
        text = re.sub(r'(?m)^(\s*shellSetup:\s*)""', r'\1"export CF_PROBE=1"', open(repo).read())
        self.assertIn("CF_PROBE", text)
        with open(repo, "w") as f:
            f.write(text)
        self.assertEqual(self.ok(self.s.run("scripts/run.sh", path, "echo $CF_PROBE")), "1")


class SourceOrderTest(CheckoutCase):
    def test_code_repo_branch_wins_over_origin_branch(self):
        origin = self.push_branch("eng-2")
        self.s.git("fetch", "-q", "origin")
        self.s.git("checkout", "-q", "-b", "eng-2", "origin/eng-2")
        local = self.s.commit(self.s.code, "z.txt", "z\n", "z")
        self.s.git("checkout", "-q", "main")
        self.assertNotEqual(local, origin)
        out = self.ok(self.task("eng-2", "origin/main"))
        self.assertEqual(out, f"created {self.p('eng-2')} {local}")

    def test_code_repo_branch_behind_origin_is_fast_forwarded_after_checkout(self):
        origin = self.push_branch("eng-2")
        self.s.git("branch", "eng-2", "main")
        self.assertNotEqual(self.head(self.s.code, "refs/heads/eng-2"), origin)
        out = self.ok(self.task("eng-2", "origin/main"))
        self.assertEqual(out, f"created {self.p('eng-2')} {origin}")

    def test_origin_branch_wins_over_base(self):
        origin = self.push_branch("eng-2")
        self.assertNotEqual(origin, self.head(self.s.code))
        out = self.ok(self.task("eng-2", "origin/main"))
        self.assertEqual(out, f"created {self.p('eng-2')} {origin}")

    def test_base_is_used_when_the_branch_exists_nowhere(self):
        main = self.head(self.s.code)
        self.assertEqual(self.ok(self.task("eng-2", "origin/main")), f"created {self.p('eng-2')} {main}")

    def test_existing_checkout_wins_over_code_repo_and_origin_branches(self):
        self.push_branch("eng-1")
        self.ok(self.task("eng-1"))
        mine = self.s.commit(self.p("eng-1"), "m.txt", "m\n", "mine")
        self.s.git("branch", "eng-1", "main")
        code = self.head(self.s.code, "refs/heads/eng-1")
        self.assertNotIn(code, (mine, self.head(self.s.code, "origin/eng-1")))
        self.assertEqual(self.ok(self.task("eng-1")), f"reused {self.p('eng-1')} {mine}")

    def test_no_base_and_branch_nowhere_exits_3_creating_nothing(self):
        self.assert_exit(self.task("eng-9"), 3)
        self.assertFalse(os.path.exists(self.p("eng-9")))
        self.assertEqual(self.tmp_left(), [])

    def test_unresolved_base_on_create_exits_3_creating_nothing(self):
        self.assert_exit(self.task("eng-9", "nope"), 3)
        self.assertFalse(os.path.exists(self.p("eng-9")))
        self.assertEqual(self.tmp_left(), [])

    def test_origin_prefixed_base_is_never_a_task_branch_lookup(self):
        self.ok(self.task("origin/zz", "origin/main"))
        self.assert_exit(self.task("eng-9", "origin/zz"), 3)
        self.assertFalse(os.path.exists(self.p("eng-9")))

    def test_main_is_a_bare_base_from_origin_without_a_task_checkout(self):
        main = self.head(self.s.code, "origin/main")
        out = self.ok(self.task("eng-8", "main"))
        self.assertEqual(out, f"created {self.p('eng-8')} {main}")
        self.assertEqual(self.head(self.p("eng-8"), "refs/heads/main"), main)

    def test_main_task_checkout_is_the_source_of_main_base(self):
        self.ok(self.task("main", "origin/main"))
        mine = self.s.commit(self.p("main"), "m.txt", "m\n", "only here")
        self.assertNotEqual(mine, self.head(self.s.code, "origin/main"))
        out = self.ok(self.task("eng-8", "main"))
        self.assertEqual(out, f"created {self.p('eng-8')} {mine}")
        self.assertEqual(self.head(self.p("eng-8"), "refs/heads/main"), mine)


class OfflineAndFailureTest(CheckoutCase):
    def test_unreachable_origin_warns_and_uses_code_repo_remote_refs(self):
        self.s.git("branch", "local-only")
        os.rename(self.s.origin, self.s.origin + ".gone")
        self.addCleanup(os.rename, self.s.origin + ".gone", self.s.origin)
        done = self.task("eng-1", "origin/main")
        self.ok(done)
        self.assertIn("checkout.sh: warn:", done.stderr)
        remotes = self.s.git("for-each-ref", "--format=%(refname)", "refs/remotes",
                             cwd=self.p("eng-1"))
        self.assertIn("refs/remotes/origin/main", remotes)
        self.assertNotIn("local-only", remotes)

    def test_failed_clone_removes_tmp_dir_and_leaves_target_absent(self):
        self.fail_git(" clone ")
        done = self.task("eng-1", "origin/main")
        self.assert_exit(done, 1)
        self.assertEqual(self.tmp_left(), [])
        self.assertFalse(os.path.exists(self.p("eng-1")))

    def test_failed_config_step_removes_tmp_dir_and_leaves_target_absent(self):
        self.fail_git(" config code-factory.repo ")
        self.assert_exit(self.task("a/b", "origin/main"), 1)
        self.assertEqual(self.tmp_left(), [])
        self.assertFalse(os.path.exists(self.p("a", "b")))
        self.assertFalse(os.path.exists(self.p("a")))

    def test_unwritable_root_exits_1_with_prefixed_message_only(self):
        os.makedirs(self.root)
        os.chmod(self.root, 0o555)
        self.addCleanup(os.chmod, self.root, 0o755)
        self.assertFalse(os.access(self.root, os.W_OK), "running as root")
        done = self.task("eng-1", "origin/main")
        self.assert_exit(done, 1, "checkout.sh: ")

    def test_target_appearing_during_create_is_never_replaced(self):
        makers = {
            "empty": ('mkdir "{t}"', {}),
            "full": ('mkdir "{t}" && echo keep > "{t}/keep"', {"keep": "keep\n"}),
            "file": ('echo hi > "{t}"', None),
        }
        for kind, (make, contents) in makers.items():
            with self.subTest(kind=kind):
                target = self.p(f"r-{kind}")
                flag = os.path.join(self.s.root, f"flag-{kind}")
                trigger = make.format(t=target)
                self.git_wrapper(f'if ls "{self.root}"/.tmp-*/.git >/dev/null 2>&1 && '
                                 f'[ ! -e "{flag}" ]; then touch "{flag}"; {trigger}; fi')
                done = self.task(f"r-{kind}", "origin/main")
                self.assert_exit(done, 1)
                self.assertEqual(self.tmp_left(), [])
                if contents is None:
                    self.assertEqual(open(target).read(), "hi\n")
                else:
                    self.assertEqual(sorted(os.listdir(target)), sorted(contents))
                    self.assertFalse(os.path.exists(os.path.join(target, ".git")))


class RefusalTest(CheckoutCase):
    def test_existing_path_that_is_not_a_task_checkout_is_refused_untouched(self):
        cases = {}
        os.makedirs(self.p("plain"))
        open(self.p("plain", "keep"), "w").write("k")
        cases["plain"] = (self.p("plain"), "not a checkout: ")
        cases["no-tag"] = (self.make_clone(self.p("no-tag")), "not a task checkout: ")
        cases["unknown-tag"] = (self.make_clone(self.p("unknown-tag"), "bogus"),
                                "not a task checkout: ")
        cases["scratch"] = (self.make_scratch(self.p("scratch")), "not a task checkout: ")
        for name, (path, message) in cases.items():
            with self.subTest(kind=name):
                before = self.snap(path)
                self.assert_exit(self.task(name, "origin/main"), 1, message + path)
                self.assertEqual(self.snap(path), before)

    def test_clone_not_tagged_task_is_never_reconciled_or_checked_out(self):
        self.push_branch("side")
        path = self.make_scratch(self.p("side"))
        before = self.snap(path)
        self.assert_exit(self.task("side"), 1, "not a task checkout")
        self.assertEqual(self.snap(path), before)

    def test_legacy_worktree_at_path_is_exit_5_naming_both_remedies(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("eng-5")
        before = self.snap(path)
        self.assert_exit5(self.task("eng-5", "origin/main"), path)
        self.assertEqual(self.snap(path), before)
        self.assertTrue(os.path.isfile(os.path.join(path, ".git")))

    def test_path_inside_a_checkout_is_exit_2_before_any_fetch(self):
        self.ok(self.task("debug", "origin/main"))
        before = self.snap(self.p("debug"))
        self.log_git()
        done = self.task("debug/x", "origin/main")
        self.assert_exit(done, 2, f"inside checkout {self.p('debug')}")
        self.assertEqual([c for c in self.git_calls() if "fetch" in c.split()], [])
        self.assertEqual(os.listdir(self.p("debug")).count("x"), 0)
        self.assertEqual(self.tmp_left(), [])
        self.assertEqual(self.snap(self.p("debug")), before)

    def test_path_inside_a_legacy_worktree_is_exit_2_before_any_fetch(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("debug")
        before = self.snap(path)
        self.log_git()
        self.assert_exit(self.task("debug/x", "origin/main"), 2, f"inside checkout {path}")
        self.assertEqual([c for c in self.git_calls() if "fetch" in c.split()], [])
        self.assertEqual(self.tmp_left(), [])
        self.assertEqual(self.snap(path), before)

    def test_file_or_symlink_at_the_task_path_is_exit_2_and_left_intact(self):
        self.ok(self.task("eng-1", "origin/main"))
        before = self.snap(self.p("eng-1"))
        open(self.p("afile"), "w").write("content")
        os.symlink(self.p("eng-1"), self.p("alink"))
        for name in ("afile", "alink"):
            with self.subTest(path=name):
                self.log_git()
                self.assert_exit(self.task(name, "origin/main"), 2, self.p(name))
        self.assertEqual(open(self.p("afile")).read(), "content")
        self.assertEqual(os.readlink(self.p("alink")), self.p("eng-1"))
        self.assertEqual(self.snap(self.p("eng-1")), before)
        self.assertEqual(self.tmp_left(), [])

    def test_file_or_symlink_ancestor_is_exit_2_before_any_fetch_creating_nothing(self):
        target = os.path.join(self.s.root, "elsewhere")
        os.makedirs(target)
        os.makedirs(self.root, exist_ok=True)
        open(self.p("afile"), "w").write("content")
        os.symlink(target, self.p("alink"))
        for name in ("afile", "alink"):
            with self.subTest(ancestor=name):
                self.log_git()
                done = self.task(f"{name}/b", "origin/main")
                self.assert_exit(done, 2, self.p(name))
                self.assertEqual([c for c in self.git_calls() if "fetch" in c.split()], [])
        self.assertEqual(os.listdir(target), [])
        self.assertEqual(open(self.p("afile")).read(), "content")
        self.assertEqual(self.tmp_left(), [])

    def test_bad_branch_names_are_exit_2_changing_nothing(self):
        for name in ("a..b", "a b", "-x", ".tmp-x", "a.lock", "x/", "a@{u}", "a~1", "/abs"):
            with self.subTest(branch=name):
                self.assert_exit(self.task(name, "origin/main"), 2)
        self.assertFalse(os.path.exists(self.root) and os.listdir(self.root))

    def test_base_equal_to_branch_is_exit_2_creating_and_changing_nothing(self):
        self.assert_exit(self.task("eng-1", "eng-1"), 2)
        self.assertFalse(os.path.exists(self.p("eng-1")))
        self.ok(self.task("eng-1", "origin/main"))
        before = self.snap(self.p("eng-1"))
        self.assert_exit(self.task("eng-1", "eng-1"), 2)
        self.assertEqual(self.snap(self.p("eng-1")), before)

    def test_missing_repo_md_is_exit_2(self):
        os.rename(os.path.join(self.s.factory, "REPO.md"), os.path.join(self.s.root, "REPO.md.off"))
        self.assert_exit(self.task("eng-1", "origin/main"), 2, "REPO.md")

    def test_code_repo_without_origin_is_exit_1_naming_the_repo(self):
        self.s.git("remote", "remove", "origin")
        self.assert_exit(self.task("eng-1", "main"), 1, f"no origin remote in {self.s.code}")
        self.assertFalse(os.path.exists(self.p("eng-1")))

    def test_usage_errors_are_exit_2_with_prefixed_message(self):
        for args in ((), ("bogus",), ("task", self.s.project), ("fetch", self.s.project, "x"),
                     ("remove", self.s.project), ("remove", self.s.project, "a", "b"),
                     ("task", self.s.project, "a", "b", "c")):
            with self.subTest(args=args):
                done = self.co(*args)
                self.assertEqual(done.returncode, 2)
                self.assertTrue(done.stderr.startswith("checkout.sh: "), done.stderr)
                self.assertEqual(done.stdout, "")


class WorktreeRootTest(CheckoutCase):
    def test_worktree_root_setting_is_honored_with_a_trailing_comment(self):
        self.set_repo_md("worktreeRoot: other   # where checkouts go\n")
        self.ok(self.task("eng-1", "origin/main"))
        self.assertTrue(os.path.isdir(os.path.join(self.s.factory, "other", "eng-1", ".git")))
        self.assertFalse(os.path.exists(self.p("eng-1")))

    def test_empty_or_missing_worktree_root_means_worktrees(self):
        for line in ('worktreeRoot: ""   # comment\n', 'worktreeRoot: ""\n', ""):
            with self.subTest(line=line):
                self.set_repo_md(line)
                name = f"eng-{len(line)}"
                self.ok(self.task(name, "origin/main"))
                self.assertTrue(os.path.isdir(self.p(name, ".git")))
                self.assertFalse(os.path.exists(os.path.join(self.s.factory, '""')))


class RepeatTest(CheckoutCase):
    def setUp(self):
        super().setUp()
        self.push_branch("eng-1")
        self.ok(self.task("eng-1"))
        self.path = self.p("eng-1")
        self.created = self.head(self.path)

    def test_repeat_reuses_without_reclone_when_origin_is_equal(self):
        open(os.path.join(self.path, "marker"), "w").write("m")
        out = self.ok(self.task("eng-1"))
        self.assertEqual(out, f"reused {self.path} {self.created}")
        self.assertTrue(os.path.exists(os.path.join(self.path, "marker")))

    def test_reuse_when_origin_branch_is_absent_or_an_ancestor_of_local(self):
        mine = self.s.commit(self.path, "m.txt", "m\n", "mine")
        self.assertEqual(self.ok(self.task("eng-1")), f"reused {self.path} {mine}")
        self.s.git("update-ref", "-d", "refs/remotes/origin/eng-1", cwd=self.path)
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "no-such"), cwd=self.path)
        done = self.task("eng-1")
        self.assertEqual(self.ok(done), f"reused {self.path} {mine}")

    def test_fast_forward_when_local_is_an_ancestor_of_origin(self):
        new = self.advance_origin("eng-1")
        self.assertNotEqual(new, self.created)
        self.assertEqual(self.ok(self.task("eng-1")), f"updated {self.path} {new}")
        self.assertEqual(self.head(self.path), new)

    def test_rebased_origin_with_same_patches_resets_to_origin(self):
        new = self.rebase_origin("eng-1", self.created, "h.txt", "h\n")
        self.assertEqual(self.ok(self.task("eng-1")), f"updated {self.path} {new}")
        self.assertEqual(self.head(self.path), new)

    def test_diverged_with_local_only_commits_exits_4_untouched(self):
        self.advance_origin("eng-1")
        mine = self.s.commit(self.path, "l.txt", "l\n", "local")
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "1 local-only")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(self.head(self.path), mine)

    def test_cherry_is_consulted_so_a_rewritten_remote_with_new_patches_exits_4(self):
        other = self.origin_clone("eng-1")
        self.s.git("reset", "-q", "--hard", self.created + "~1", cwd=other)
        self.s.commit(other, "f.txt", "different patch\n", "other work")
        self.push_from(other, "eng-1", force=True)
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "1 local-only")
        self.assertEqual(self.snap(self.path), before)

    def test_move_needed_with_dirty_tree_exits_4_touching_nothing(self):
        self.advance_origin("eng-1")
        for how in ("modified", "staged"):
            with self.subTest(change=how):
                open(os.path.join(self.path, "f.txt"), "w").write(f"{how}\n")
                if how == "staged":
                    self.s.git("add", "f.txt", cwd=self.path)
                before = self.snap(self.path)
                self.assertNotEqual(self.s.git("status", "--porcelain", cwd=self.path), "")
                self.assert_exit(self.task("eng-1"), 4, "uncommitted changes")
                self.assertEqual(self.snap(self.path), before)
                self.s.git("checkout", "-q", "HEAD", "--", "f.txt", cwd=self.path)

    def test_no_move_with_dirty_tree_reuses_warns_and_keeps_changes(self):
        open(os.path.join(self.path, "f.txt"), "w").write("dirty\n")
        done = self.task("eng-1")
        self.assertEqual(self.ok(done), f"reused {self.path} {self.created}")
        self.assertIn(f"checkout.sh: warn: uncommitted changes in {self.path}", done.stderr)
        self.assertEqual(open(os.path.join(self.path, "f.txt")).read(), "dirty\n")

    def test_untracked_file_alone_neither_warns_nor_blocks_reuse(self):
        open(os.path.join(self.path, "u.txt"), "w").write("u")
        done = self.task("eng-1")
        self.assertEqual(self.ok(done), f"reused {self.path} {self.created}")
        self.assertNotIn("warn", done.stderr)

    def test_untracked_file_that_a_move_does_not_overwrite_survives_it(self):
        new = self.advance_origin("eng-1")
        open(os.path.join(self.path, "u.txt"), "w").write("u")
        done = self.task("eng-1")
        self.assertEqual(self.ok(done), f"updated {self.path} {new}")
        self.assertNotIn("warn", done.stderr)
        self.assertEqual(open(os.path.join(self.path, "u.txt")).read(), "u")

    def test_untracked_file_survives_a_reset_move(self):
        new = self.rebase_origin("eng-1", self.created, "h.txt", "h\n")
        open(os.path.join(self.path, "u.txt"), "w").write("u")
        self.assertEqual(self.ok(self.task("eng-1")), f"updated {self.path} {new}")
        self.assertEqual(open(os.path.join(self.path, "u.txt")).read(), "u")

    def test_fast_forward_over_an_untracked_file_exits_4_keeping_it(self):
        self.advance_origin("eng-1", "g.txt", "from origin\n")
        open(os.path.join(self.path, "g.txt"), "w").write("mine")
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "untracked g.txt")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(open(os.path.join(self.path, "g.txt")).read(), "mine")

    def test_reset_over_an_untracked_file_exits_4_keeping_it(self):
        self.rebase_origin("eng-1", self.created, "h.txt", "from origin\n")
        open(os.path.join(self.path, "h.txt"), "w").write("mine")
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "untracked h.txt")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(open(os.path.join(self.path, "h.txt")).read(), "mine")

    def untracked_dir(self):
        os.makedirs(os.path.join(self.path, "foo"))
        open(os.path.join(self.path, "foo", "x"), "w").write("precious")

    def assert_untracked_dir_kept(self):
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "untracked foo")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(open(os.path.join(self.path, "foo", "x")).read(), "precious")

    def test_fast_forward_over_an_untracked_directory_exits_4_keeping_it(self):
        self.advance_origin("eng-1", "foo", "file\n")
        self.untracked_dir()
        self.assert_untracked_dir_kept()

    def test_reset_over_an_untracked_directory_exits_4_keeping_it(self):
        self.rebase_origin("eng-1", self.created, "foo", "file\n")
        self.untracked_dir()
        self.assert_untracked_dir_kept()

    def test_head_on_another_branch_is_switched_when_clean(self):
        self.s.git("checkout", "-q", "-b", "side", cwd=self.path)
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.path), "side")
        self.ok(self.task("eng-1"))
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.path), "eng-1")

    def test_head_on_another_branch_with_dirty_tree_exits_4_unchanged(self):
        self.s.git("checkout", "-q", "-b", "side", cwd=self.path)
        open(os.path.join(self.path, "f.txt"), "w").write("dirty\n")
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "uncommitted changes")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.path), "side")

    def test_unresolved_base_on_repeat_exits_3_without_reconciling(self):
        new = self.advance_origin("eng-1")
        open(os.path.join(self.path, "u.txt"), "w").write("u")
        heads, index = self.heads(self.path), self.s.git("ls-files", "-s", cwd=self.path)
        self.assert_exit(self.task("eng-1", "nope"), 3)
        self.assertEqual(self.heads(self.path), heads)
        self.assertEqual(self.head(self.path), self.created)
        self.assertEqual(self.s.git("ls-files", "-s", cwd=self.path), index)
        self.assertEqual(self.head(self.path, "refs/remotes/origin/eng-1"), new)
        self.assertTrue(os.path.exists(os.path.join(self.path, "u.txt")))

    def test_bare_base_is_refetched_forced_on_every_call_without_rebasing_the_branch(self):
        self.ok(self.task("eng-2", "eng-1"))
        up = self.p("eng-2")
        stacked = self.head(up)
        self.s.git("commit", "-q", "--amend", "-m", "rewritten", cwd=self.path)
        rewritten = self.head(self.path)
        self.assertNotEqual(self.head(up, "refs/heads/eng-1"), rewritten)
        self.ok(self.task("eng-2", "eng-1"))
        self.assertEqual(self.head(up, "refs/heads/eng-1"), rewritten)
        self.assertEqual(self.head(up), stacked)
        self.assertEqual(self.s.git("merge-base", "eng-1", "HEAD", cwd=up), self.head(self.s.code))

    def test_bare_base_is_refetched_when_the_branch_comes_from_origin(self):
        self.push_branch("eng-3")
        self.ok(self.task("eng-3", "eng-1"))
        up = self.p("eng-3")
        self.s.git("commit", "-q", "--amend", "-m", "rewritten", cwd=self.path)
        rewritten = self.head(self.path)
        self.ok(self.task("eng-3", "eng-1"))
        self.assertEqual(self.head(up, "refs/heads/eng-1"), rewritten)

    def fail_check(self, pattern, message, expect_code):
        self.fail_git(pattern)
        done = self.task("eng-1")
        self.assert_exit(done, 1, message)
        self.assertEqual(self.head(self.path), expect_code)

    def test_failing_cherry_exits_1_keeping_local_commits(self):
        self.advance_origin("eng-1")
        mine = self.s.commit(self.path, "l.txt", "l\n", "local")
        self.assertEqual(self.task("eng-1").returncode, 4)
        self.fail_check(" cherry ", "git cherry failed", mine)
        self.assertTrue(os.path.exists(os.path.join(self.path, "l.txt")))

    def test_failing_status_exits_1_keeping_an_edit(self):
        self.rebase_origin("eng-1", self.created, "h.txt", "h\n")
        open(os.path.join(self.path, "f.txt"), "w").write("dirty edit\n")
        self.assertEqual(self.task("eng-1").returncode, 4)
        self.fail_check(" status ", "git status failed", self.created)
        self.assertEqual(open(os.path.join(self.path, "f.txt")).read(), "dirty edit\n")

    def test_failing_diff_exits_1_keeping_untracked_directory(self):
        self.advance_origin("eng-1", "foo", "file\n")
        self.untracked_dir()
        self.assertEqual(self.task("eng-1").returncode, 4)
        self.fail_check(" diff -z ", "git diff failed", self.created)
        self.assertEqual(open(os.path.join(self.path, "foo", "x")).read(), "precious")

    def test_failing_ls_files_exits_1_keeping_untracked_directory(self):
        self.rebase_origin("eng-1", self.created, "foo", "file\n")
        self.untracked_dir()
        self.assertEqual(self.task("eng-1").returncode, 4)
        self.fail_check(" ls-files --others ", "git ls-files failed", self.created)
        self.assertEqual(open(os.path.join(self.path, "foo", "x")).read(), "precious")


class FetchTest(CheckoutCase):
    def setUp(self):
        super().setUp()
        self.push_branch("eng-1")
        self.ok(self.task("eng-1"))
        self.ok(self.task("eng-2", "origin/main"))
        self.lower, self.target = self.p("eng-1"), self.p("eng-2")

    def test_fetch_takes_checkout_then_origin_in_argument_order_and_repeats_stably(self):
        mine = self.s.commit(self.lower, "n.txt", "n\n", "n")
        origin3 = self.push_branch("eng-3")
        self.assertNotEqual(mine, self.head(self.s.code, "origin/eng-1"))
        head, status = self.head(self.target), self.s.git("status", "--porcelain", cwd=self.target)
        out = self.ok(self.fetch(self.target, "eng-3", "eng-1"))
        self.assertEqual(out.splitlines(), [f"fetched eng-3 {origin3}", f"fetched eng-1 {mine}"])
        self.assertEqual(self.head(self.target, "refs/heads/eng-1"), mine)
        self.assertEqual(self.ok(self.fetch(self.target, "eng-3", "eng-1")), out)
        self.assertEqual(self.head(self.target), head)
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.target), "eng-2")
        self.assertEqual(self.s.git("status", "--porcelain", cwd=self.target), status)

    def test_fetch_replaces_a_stale_copy_after_the_source_is_rewritten(self):
        self.ok(self.fetch(self.target, "eng-1"))
        stale = self.head(self.target, "refs/heads/eng-1")
        self.s.git("commit", "-q", "--amend", "-m", "rewritten", cwd=self.lower)
        rewritten = self.head(self.lower)
        self.assertNotEqual(stale, rewritten)
        out = self.ok(self.fetch(self.target, "eng-1"))
        self.assertEqual(out, f"fetched eng-1 {rewritten}")
        self.assertEqual(self.head(self.target, "refs/heads/eng-1"), rewritten)

    def test_fetch_uses_origin_after_a_fresh_fetch_when_no_checkout_exists(self):
        self.push_branch("eng-3")
        new = self.advance_origin("eng-3")
        self.assertEqual(self.ok(self.fetch(self.target, "eng-3")), f"fetched eng-3 {new}")

    def test_fetch_into_a_checkout_whose_head_is_listed_is_exit_2_before_any_fetch(self):
        self.log_git()
        self.assert_exit(self.fetch(self.target, "eng-1", "eng-2"), 2, "eng-2")
        self.assertEqual([c for c in self.git_calls() if "fetch" in c.split()], [])
        self.assertNotIn("refs/heads/eng-1", self.heads(self.target))

    def test_fetch_target_without_a_checkout_tag_is_exit_2(self):
        plain = os.path.join(self.root, "plain")
        os.makedirs(plain)
        outside = os.path.join(self.s.root, "outside")
        self.s.git("clone", "-q", self.s.code, outside, cwd=self.s.root)
        self.s.git("config", "code-factory.checkout", "task", cwd=outside)
        for target in (plain, self.s.code, self.make_clone(self.p("untagged")), outside):
            with self.subTest(target=target):
                self.log_git()
                self.assert_exit(self.fetch(target, "eng-1"), 2)
                self.assertEqual([c for c in self.git_calls() if "fetch" in c.split()], [])
        self.assertNotIn("refs/heads/eng-1", self.heads(outside))

    def test_unresolved_branch_is_exit_3_keeping_earlier_branches_and_skipping_later(self):
        self.push_branch("eng-3")
        done = self.fetch(self.target, "eng-1", "nope", "eng-3")
        self.assert_exit(done, 3, "nope")
        self.assertEqual(done.stdout.splitlines()[0].split()[:2], ["fetched", "eng-1"])
        heads = self.heads(self.target)
        self.assertIn("refs/heads/eng-1", heads)
        self.assertNotIn("refs/heads/eng-3", heads)

    def test_legacy_worktree_source_is_exit_5_before_anything_is_fetched(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("eng-5")
        self.push_branch("eng-6")
        before = self.refs(self.target)
        self.assert_exit5(self.fetch(self.target, "eng-1", "eng-5", "eng-6"), path)
        self.assertEqual(self.refs(self.target), before)

    def test_task_with_a_legacy_worktree_base_is_exit_5_creating_nothing(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("eng-5")
        self.assert_exit5(self.task("eng-7", "eng-5"), path)
        self.assertFalse(os.path.exists(self.p("eng-7")))
        self.assertEqual(self.tmp_left(), [])

    def test_repeat_task_with_a_legacy_worktree_base_changes_nothing(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("eng-5")
        before = self.snap(self.target)
        self.assert_exit5(self.task("eng-2", "eng-5"), path)
        self.assertEqual(self.snap(self.target), before)

    def make_holder(self, branch):
        """A task checkout elsewhere whose refs/heads/<branch> differs from origin's."""
        if not os.path.isdir(self.p("holder")):
            self.ok(self.task("holder", "origin/main"))
        sha = self.s.commit(self.p("holder"), f"held-{branch}.txt", "held\n", "held")
        self.s.git("branch", "-f", branch, sha, cwd=self.p("holder"))
        return sha

    def source_kind(self, kind, branch):
        path = self.p(branch)
        if kind == "plain":
            os.makedirs(path)
            open(os.path.join(path, "keep"), "w").write("k")
        elif kind == "untagged":
            self.make_clone(path, branch=branch)
        elif kind == "scratch":
            self.make_scratch(path)
            self.s.git("branch", "-M", branch, cwd=path)
        elif kind == "file":
            open(path, "w").write("file")
        else:
            os.symlink(self.p("holder"), path)
        return path

    def test_only_a_task_tagged_clone_is_a_source_otherwise_origin_is_used(self):
        self.make_holder("zz")
        for n, kind in enumerate(("plain", "untagged", "scratch", "file", "symlink")):
            with self.subTest(kind=kind):
                b = f"src-{n}"
                held = self.make_holder(b)
                origin = self.push_branch(b, "q.txt", f"{n}\n")
                self.assertNotEqual(held, origin)
                path = self.source_kind(kind, b)
                before = self.snap(path) if os.path.isdir(path) and not os.path.islink(path) else None
                out = self.ok(self.fetch(self.target, b))
                self.assertEqual(out, f"fetched {b} {origin}")
                self.ok(self.task(f"x-{n}", b))
                self.assertEqual(self.head(self.p(f"x-{n}"), f"refs/heads/{b}"), origin)
                if before:
                    self.assertEqual(self.snap(path), before)
                if kind == "symlink":
                    self.assertEqual(os.readlink(path), self.p("holder"))

    def test_a_non_task_kind_at_the_source_path_with_no_origin_branch_is_exit_3(self):
        self.make_holder("zz")
        for n, kind in enumerate(("plain", "untagged", "scratch", "file", "symlink")):
            with self.subTest(kind=kind):
                b = f"gone-{n}"
                self.make_holder(b)
                path = self.source_kind(kind, b)
                self.assert_exit(self.fetch(self.target, b), 3)
                self.assert_exit(self.task(f"y-{n}", b), 3)
                self.assertFalse(os.path.exists(self.p(f"y-{n}")))
                self.assertTrue(os.path.lexists(path))


class RemoveTest(CheckoutCase):
    def test_remove_deletes_task_and_foreign_scratch_checkouts_even_when_dirty(self):
        self.ok(self.task("eng-1", "origin/main"))
        open(self.p("eng-1", "README.md"), "w").write("dirty\n")
        self.s.commit(self.p("eng-1"), "n.txt", "n\n", "unpushed")
        open(self.p("eng-1", "README.md"), "w").write("dirtier\n")
        self.assertNotEqual(self.s.git("status", "--porcelain", cwd=self.p("eng-1")), "")
        self.assertEqual(self.ok(self.remove("eng-1")), f"removed {self.p('eng-1')}")
        self.assertFalse(os.path.exists(self.p("eng-1")))
        scratch = self.make_scratch(self.p("scratch-a"), "some-other-project")
        open(os.path.join(scratch, "w.txt"), "w").write("dirty\n")
        self.assertEqual(self.ok(self.remove("scratch-a")), f"removed {scratch}")
        self.assertFalse(os.path.exists(scratch))

    def test_remove_of_an_absent_path_is_a_no_op_exit_0(self):
        self.ok(self.task("eng-1", "origin/main"))
        self.ok(self.remove("eng-1"))
        self.assertEqual(self.ok(self.remove("eng-1")), f"absent {self.p('eng-1')}")
        self.assertTrue(os.path.isdir(self.root))

    def test_failed_removal_is_exit_1_and_leaves_the_checkout(self):
        self.ok(self.task("eng-1", "origin/main"))
        rm = os.path.join(self.s.root, "bin", "rm")
        with open(rm, "w") as f:
            f.write("#!/usr/bin/env bash\nexit 1\n")
        os.chmod(rm, 0o755)
        self.assert_exit(self.remove("eng-1"), 1, "could not remove")
        os.remove(rm)
        self.assertTrue(os.path.isdir(self.p("eng-1", ".git")))

    def test_nested_branch_is_created_and_removed_at_its_path(self):
        self.ok(self.task("debug/e1", "origin/main"))
        self.assertEqual(self.ok(self.remove("debug/e1")), f"removed {self.p('debug', 'e1')}")
        self.assertFalse(os.path.exists(self.p("debug")))

    def test_parent_cleanup_removes_empty_parents_but_never_root(self):
        self.ok(self.task("a/b/c", "origin/main"))
        self.ok(self.remove("a/b/c"))
        self.assertFalse(os.path.exists(self.p("a")))
        self.assertTrue(os.path.isdir(self.root))
        self.assertEqual(os.listdir(self.root), [])

    def test_parent_cleanup_keeps_a_parent_that_still_holds_a_checkout(self):
        self.ok(self.task("a/b/c", "origin/main"))
        self.ok(self.task("a/x", "origin/main"))
        before = self.snap(self.p("a", "x"))
        self.ok(self.remove("a/b/c"))
        self.assertFalse(os.path.exists(self.p("a", "b")))
        self.assertTrue(os.path.isdir(self.p("a", "x", ".git")))
        self.assertEqual(self.snap(self.p("a", "x")), before)

    def test_parent_cleanup_keeps_a_parent_holding_a_loose_file(self):
        self.ok(self.task("a/b", "origin/main"))
        open(self.p("a", "notes"), "w").write("n")
        self.ok(self.remove("a/b"))
        self.assertTrue(os.path.exists(self.p("a", "notes")))

    def test_plain_dir_holding_a_checkout_at_any_depth_is_exit_2_intact(self):
        self.ok(self.task("debug/e1", "origin/main"))
        self.ok(self.task("p/q/r/s", "origin/main"))
        for name in ("debug", "p"):
            with self.subTest(dir=name):
                before = self.snap(self.p(name, "e1")) if name == "debug" else None
                self.assert_exit(self.remove(name), 2, f"{self.p(name)} holds checkouts")
                self.assertTrue(os.path.isdir(self.p("debug", "e1", ".git")))
                self.assertTrue(os.path.isdir(self.p("p", "q", "r", "s", ".git")))
                if before:
                    self.assertEqual(self.snap(self.p(name, "e1")), before)

    def test_plain_dir_with_no_checkout_is_removed(self):
        os.makedirs(self.p("empty"))
        os.makedirs(self.p("files", "sub"))
        open(self.p("files", "sub", "f"), "w").write("f")
        self.assertEqual(self.ok(self.remove("empty")), f"removed {self.p('empty')}")
        self.assertEqual(self.ok(self.remove("files")), f"removed {self.p('files')}")
        self.assertEqual(os.listdir(self.root), [])

    def test_walk_does_not_follow_symlinks(self):
        self.ok(self.task("eng-1", "origin/main"))
        os.makedirs(self.p("plain"))
        os.symlink(self.p("eng-1"), self.p("plain", "link"))
        self.assertEqual(self.ok(self.remove("plain")), f"removed {self.p('plain')}")
        self.assertTrue(os.path.isdir(self.p("eng-1", ".git")))

    def test_untagged_clone_is_exit_2_for_each_invalid_tag(self):
        cases = {"none": (None, None), "unknown": ("bogus", None), "scratch-no-project": ("scratch", None)}
        for name, (tag, project) in cases.items():
            with self.subTest(tag=name):
                path = self.make_clone(self.p(name), tag, project)
                before = self.snap(path)
                self.assert_exit(self.remove(name), 2, f"untagged clone {path}")
                self.assertEqual(self.snap(path), before)

    def test_global_config_tag_does_not_make_a_clone_tagged(self):
        self.s.git("config", "--file", self.s.env["GIT_CONFIG_GLOBAL"], "code-factory.checkout", "task")
        path = self.make_clone(self.p("loose"))
        self.assert_exit(self.remove("loose"), 2, f"untagged clone {path}")
        self.assertTrue(os.path.isdir(os.path.join(path, ".git")))

    def test_file_at_the_path_is_exit_2_and_left_intact(self):
        os.makedirs(self.root, exist_ok=True)
        open(self.p("afile"), "w").write("content")
        self.assert_exit(self.remove("afile"), 2, "not a directory")
        self.assertEqual(open(self.p("afile")).read(), "content")

    def test_symlink_at_the_path_is_exit_2_and_target_survives(self):
        self.ok(self.task("eng-1", "origin/main"))
        os.symlink(self.p("eng-1"), self.p("alink"))
        self.assert_exit(self.remove("alink"), 2, "not a directory")
        self.assertTrue(os.path.islink(self.p("alink")))
        self.assertTrue(os.path.isdir(self.p("eng-1", ".git")))

    def test_legacy_worktree_is_exit_5_and_left(self):
        self.uses_legacy = True
        path = self.s.legacy_worktree("eng-5")
        self.assert_exit5(self.remove("eng-5"), path)
        self.assertTrue(os.path.isfile(os.path.join(path, ".git")))

    def test_path_inside_a_checkout_is_exit_2_keeping_the_work_tree(self):
        self.ok(self.task("eng-1", "origin/main"))
        sub = self.p("eng-1", "sub")
        os.makedirs(sub)
        open(os.path.join(sub, "f.txt"), "w").write("keep")
        self.assert_exit(self.remove("eng-1/sub"), 2, f"inside checkout {self.p('eng-1')}")
        self.assertEqual(open(os.path.join(sub, "f.txt")).read(), "keep")

    def test_bad_names_are_exit_2_and_change_nothing(self):
        self.ok(self.task("eng-1", "origin/main"))
        listing = sorted(os.listdir(self.root))
        for name in ("..", "/x", "-x", ".tmp-x", "a/../b", "a b", "./x"):
            with self.subTest(name=name):
                self.assert_exit(self.remove(name), 2)
        self.assertEqual(sorted(os.listdir(self.root)), listing)
        self.assertTrue(os.path.exists(os.path.join(self.s.factory, "REPO.md")))

    def test_unlistable_subdirectory_keeps_everything_exit_1(self):
        self.ok(self.task("p/sub/eng-1", "origin/main"))
        sub, notes = self.p("p", "sub"), self.p("p", "notes.txt")
        open(notes, "w").write("n\n")
        os.chmod(sub, 0o000)
        self.addCleanup(os.chmod, sub, 0o755)
        self.assertFalse(os.access(sub, os.R_OK), "running as root")
        done = self.remove("p")
        self.assert_exit(done, 1, f"cannot list {sub}")
        self.assertTrue(os.path.exists(notes))
        os.chmod(sub, 0o755)
        self.assertTrue(os.path.isdir(os.path.join(sub, "eng-1", ".git")))


class InstallDocsTest(CheckoutCase):
    def test_allow_adds_a_checkout_rule_once(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        rule = "Bash(bash %s/scripts/checkout.sh *)" % os.path.realpath(PLUGIN_ROOT)
        first = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        self.assertIn(rule, first)
        self.assertIn(rule, open(settings).read())
        second = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        self.assertIn("added 0 rule(s)", second)
        self.assertEqual(open(settings).read().count("checkout.sh"), 1)

    def test_allow_header_names_checkout_among_always_allowed_scripts(self):
        header = open(os.path.join(PLUGIN_ROOT, "scripts", "allow.sh")).read().split("set -euo")[0]
        always = header.split("Always allowed:")[1].split("--with-run")[0]
        self.assertIn("checkout", always)

    def test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them(self):
        header = open(os.path.join(PLUGIN_ROOT, "scripts", "code-repo.sh")).read().split("set -euo")[0]
        self.assertRegex(header, r"task or scratch\s+checkout")
        self.ok(self.task("eng-1", "origin/main"))
        done = self.s.run("scripts/code-repo.sh", self.p("eng-1"), check=True)
        self.assertEqual(done.stdout.strip(), self.s.code)

    def test_changelog_unreleased_mentions_checkout_sh(self):
        text = open(os.path.join(PLUGIN_ROOT, "CHANGELOG.md")).read()
        unreleased = text.split("## Unreleased")[1].split("\n## ")[0]
        self.assertIn("scripts/checkout.sh", unreleased)


if __name__ == "__main__":
    unittest.main()
