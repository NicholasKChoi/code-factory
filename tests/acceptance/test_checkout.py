import ast
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = "scripts/checkout.py"
ACTION_LINE = re.compile(r"^(created|reused|updated) \S+ [0-9a-f]{40}$|^fetched \S+ [0-9a-f]{40}$"
                         r"|^(removed|absent) \S+$"
                         r"|^kept \S+ \((live row|debug branch|no graph row|legacy worktree"
                         r"|no checkout tag|remove failed)\)$"
                         r"|^cleanup: \d+ stale worktree admin dir\(s\) in \S+; from a normal shell run: "
                         r"git -C '\S+' worktree prune$")


SHELL_NAME = re.compile(r"\bbash\b|checkout\.sh")
RAW_GIT = "RAWGIT boom"
PREFIXED_RAW_GIT = f"checkout.py: {RAW_GIT}"


class CheckoutCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.s.factory, "worktrees")
        self.gh_log = os.path.join(self.s.root, "gh-calls")
        self.git_log = os.path.join(self.s.root, "git-calls")
        self.others = 0
        self.checkout_py = os.path.realpath(os.path.join(PLUGIN_ROOT, SCRIPT))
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
            self.assertEqual(open(self.gh_log).read(), "", "checkout.py called gh")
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
            self.assertTrue(line.startswith("checkout.py: "), f"unprefixed stderr line: {line!r}")
        self.assertNotRegex(done.stdout + done.stderr, SHELL_NAME)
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
        self.assertIn(f"python3 '{self.checkout_py}' convert '{self.s.factory}'", done.stderr)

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

    def git_wrapper(self, body):
        real = shutil.which("git", path=os.environ["PATH"])
        wrap = os.path.join(self.s.root, "bin", "git")
        with open(wrap, "w") as f:
            f.write("#!/usr/bin/env bash\n" + body + f'\nexec {real} "$@"\n')
        os.chmod(wrap, 0o755)

    def fail_git(self, pattern):
        self.git_wrapper(f'case " $* " in *"{pattern}"*) exit 1;; esac')

    def noisy_git(self, pattern, nth=None, code=1, earlier=None):
        """Matching git calls (all, or only the nth match) print RAW_GIT to stderr and exit `code`.
        With `nth`, matches before it exit `earlier` when set, else reach real git."""
        counter = os.path.join(self.s.root, "noisy-count")
        if os.path.exists(counter):
            os.remove(counter)
        want = "true" if nth is None else f'[ "$n" -eq {nth} ]'
        skip = "" if earlier is None or nth is None else f'; elif [ "$n" -lt {nth} ]; then exit {earlier}'
        self.git_wrapper(
            f'case " $* " in *"{pattern}"*) n=$(( $(cat "{counter}" 2>/dev/null || echo 0) + 1 )); '
            f'echo $n > "{counter}"; if {want}; then echo "{RAW_GIT}" >&2; exit {code}{skip}; fi;; esac')

    def log_git(self):
        self.git_wrapper(f'echo "$*" >> "{self.git_log}"')

    def git_calls(self):
        return open(self.git_log).read().splitlines() if os.path.exists(self.git_log) else []

    def snap(self, path):
        """Everything a refusal must leave alone: refs, HEAD, index, config, and the files."""
        files = self.files(path)
        if os.path.isdir(os.path.join(path, ".git")):
            git = (self.heads(path), self.s.git("symbolic-ref", "-q", "HEAD", cwd=path),
                   self.s.git("ls-files", "-s", cwd=path),
                   open(os.path.join(path, ".git", "config")).read())
        else:
            git = None
        return git, files

    def files(self, path):
        files = {}
        for dirpath, dirs, names in os.walk(path):
            dirs[:] = [d for d in dirs if d != ".git"]
            for n in names:
                full = os.path.join(dirpath, n)
                files[os.path.relpath(full, path)] = hashlib.sha1(open(full, "rb").read()).hexdigest()
        return files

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
        self.assertEqual(self.ok(self.s.run("scripts/locate.py", cwd=path)), self.s.factory)
        repo = os.path.join(self.s.factory, "REPO.md")
        text = re.sub(r'(?m)^(\s*shellSetup:\s*)""', r'\1"export CF_PROBE=1"', open(repo).read())
        self.assertIn("CF_PROBE", text)
        with open(repo, "w") as f:
            f.write(text)
        self.assertEqual(self.ok(self.s.run("scripts/run-command.py", path, "echo $CF_PROBE")), "1")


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
        self.assertIn("checkout.py: warn:", done.stderr)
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
        self.assert_exit(done, 1, "checkout.py: ")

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


class GitStderrTest(CheckoutCase):
    """A failing git prints only checkout.py:-prefixed lines (`co` checks every stderr line)."""

    def setUp(self):
        super().setUp()
        self.push_branch("eng-1")
        self.ok(self.task("eng-1"))
        self.path = self.p("eng-1")
        self.created = self.head(self.path)

    def assert_raw_prefixed(self, done):
        self.assertIn(PREFIXED_RAW_GIT, done.stderr.splitlines())

    def test_failed_git_q_names_the_git_call_in_one_failed_line(self):
        for pattern, name in ((" clone ", "clone"), (" config code-factory.repo ", "config code-factory.repo")):
            with self.subTest(call=name):
                self.noisy_git(pattern)
                done = self.task("eng-9", "origin/main")
                self.assert_exit(done, 1)
                self.assert_raw_prefixed(done)
                failed = [l for l in done.stderr.splitlines() if l.startswith("checkout.py: failed:")]
                self.assertEqual(len(failed), 1, done.stderr)
                self.assertIn(name, failed[0])
                self.assertNotIn("return 1", done.stderr)

    def test_failure_in_the_clone_ref_steps_fails_the_command(self):
        for pattern in (" update-ref --no-deref --stdin", " for-each-ref --format=delete ",
                        " for-each-ref --format=%(refname:short) refs/heads/"):
            with self.subTest(pattern=pattern):
                self.noisy_git(pattern)
                done = self.task("eng-9", "origin/main")
                self.assert_exit(done, 1)
                self.assert_raw_prefixed(done)
                self.assertEqual(self.tmp_left(), [])
                self.assertFalse(os.path.exists(self.p("eng-9")))

    def test_failing_reads_print_only_prefixed_lines(self):
        def dirty_status(b, path, created):
            self.rebase_origin(b, created, "h.txt", "h\n")
            open(os.path.join(path, "f.txt"), "w").write("dirty edit\n")

        def dir_in_the_way(b, path, created):
            self.advance_origin(b, "foo", "file\n")
            os.makedirs(os.path.join(path, "foo"))

        def tracked_file_clash(b, path, created):
            self.advance_origin(b, "g.txt", "from origin\n")
            open(os.path.join(path, "g.txt"), "w").write("mine")

        def untracked_dir_in_the_way(b, path, created):
            self.rebase_origin(b, created, "foo", "file\n")
            os.makedirs(os.path.join(path, "foo"))
            open(os.path.join(path, "foo", "x"), "w").write("precious")

        def local_commit(b, path, created):
            self.advance_origin(b)
            self.s.commit(path, "l.txt", "l\n", "local")

        rows = (
            ("status", dirty_status, " status ", 1),
            ("diff", dir_in_the_way, " diff -z ", 1),
            ("ls-files tracked", tracked_file_clash, " ls-files -- ", None),
            ("ls-files others", untracked_dir_in_the_way, " ls-files --others ", 1),
            ("cherry", local_commit, " cherry ", 1),
        )
        for n, (name, setup, pattern, code) in enumerate(rows):
            with self.subTest(call=name):
                branch = f"read-{n}"
                self.push_branch(branch)
                self.ok(self.task(branch))
                path = self.p(branch)
                setup(branch, path, self.head(path))
                self.noisy_git(pattern)
                done = self.task(branch)
                if code is not None:
                    self.assert_exit(done, code)
                self.assert_raw_prefixed(done)

    def test_failing_ancestor_probe_exits_1_before_any_move(self):
        self.rebase_origin("eng-1", self.created, "h.txt", "h\n")
        for nth in (1, 2):
            with self.subTest(failing_probe=nth):
                before = self.snap(self.path)
                self.noisy_git(" merge-base --is-ancestor ", nth=nth, code=128, earlier=1)
                done = self.task("eng-1")
                self.assert_exit(done, 1, "git merge-base failed")
                self.assert_raw_prefixed(done)
                self.assertEqual(self.snap(self.path), before)
                self.assertEqual(self.head(self.path), self.created)
                self.s.git("update-ref", "refs/remotes/origin/eng-1", self.created, cwd=self.path)

    def test_failing_symbolic_ref_read_is_treated_as_a_detached_head(self):
        self.noisy_git(" symbolic-ref -q HEAD")
        done = self.task("eng-1")
        self.assertEqual(self.ok(done), f"reused {self.path} {self.created}")
        self.assert_raw_prefixed(done)

    def test_failing_symbolic_ref_read_in_fetch_is_treated_as_a_detached_head(self):
        self.ok(self.task("eng-2", "origin/main"))
        self.noisy_git(" symbolic-ref -q --short HEAD")
        done = self.fetch(self.p("eng-2"), "eng-1")
        self.assertEqual(self.ok(done), f"fetched eng-1 {self.created}")
        self.assert_raw_prefixed(done)

    def test_failing_git_common_dir_read_in_convert_is_prefixed(self):
        self.s.legacy_worktree("eng-5")
        self.noisy_git(" rev-parse --path-format=absolute --git-common-dir")
        done = self.s.run(SCRIPT, "convert", self.s.factory)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assert_raw_prefixed(done)
        for line in done.stderr.splitlines():
            self.assertTrue(line.startswith("checkout.py: "), f"unprefixed stderr line: {line!r}")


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
                self.assertTrue(done.stderr.startswith("checkout.py: "), done.stderr)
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

    def own_commits(self, upstream="refs/remotes/origin/eng-1"):
        return self.s.git("log", "--format=%s", f"{upstream}..eng-1", cwd=self.path).splitlines()

    def assert_replayed(self, done, remote, messages):
        tip = self.head(self.path, "refs/heads/eng-1")
        self.assertEqual(self.ok(done), f"updated {self.path} {tip}")
        self.assertEqual(self.head(self.path, "refs/remotes/origin/eng-1"), remote)
        self.s.git("merge-base", "--is-ancestor", remote, tip, cwd=self.path)
        self.assertEqual(self.own_commits(), messages)
        self.assertEqual(self.s.git("symbolic-ref", "--short", "HEAD", cwd=self.path), "eng-1")
        self.assertEqual(self.s.git("status", "--porcelain", cwd=self.path), "")
        self.s.git("push", "-q", "--dry-run", "origin", "eng-1", cwd=self.path)

    def test_local_only_commit_is_replayed_onto_an_advanced_origin(self):
        remote = self.advance_origin("eng-1")
        mine = self.s.commit(self.path, "l.txt", "l\n", "local")
        self.assert_replayed(self.task("eng-1"), remote, ["local"])
        self.assertNotEqual(self.head(self.path), mine)
        self.assertEqual(open(os.path.join(self.path, "l.txt")).read(), "l\n")
        self.assertEqual(open(os.path.join(self.path, "g.txt")).read(), "g\n")

    def test_rework_on_a_rewritten_origin_is_replayed_without_duplicating_old_base_commits(self):
        remote = self.rebase_origin("eng-1", self.created, "h.txt", "h\n")
        self.s.commit(self.path, "r.txt", "r\n", "rework")
        self.assertEqual(self.own_commits("origin/main"), ["rework", "eng-1"])
        done = self.task("eng-1")
        self.assert_replayed(done, remote, ["rework"])
        self.assertEqual(self.s.git("log", "--format=%s", "origin/main..eng-1", cwd=self.path).splitlines(),
                         ["rework", "eng-1", "new base"])

    def commit_clashing_with_origin(self):
        self.advance_origin("eng-1", "f.txt", "from origin\n")
        return self.s.commit(self.path, "f.txt", "mine\n", "clash")

    def assert_replay_aborted(self, done, before, tip, take):
        self.assert_exit(done, 4, "local-only commit(s) of eng-1 onto origin/eng-1 conflicted")
        self.assertEqual(take(self.path), before)
        self.assertEqual(self.head(self.path, "refs/heads/eng-1"), tip)
        for state in ("rebase-merge", "rebase-apply"):
            self.assertFalse(os.path.exists(os.path.join(self.path, ".git", state)))

    def test_conflicting_replay_is_aborted_and_exits_4_leaving_everything_as_before(self):
        mine = self.commit_clashing_with_origin()
        before = self.snap(self.path)
        self.assert_replay_aborted(self.task("eng-1"), before, mine, self.snap)

    def test_conflicting_replay_from_another_head_restores_that_head(self):
        mine = self.commit_clashing_with_origin()
        for how in ("branch", "detached"):
            with self.subTest(head=how):
                if how == "branch":
                    self.s.git("checkout", "-q", "-b", "side", cwd=self.path)
                else:
                    self.s.git("checkout", "-q", "--detach", self.created + "~1", cwd=self.path)
                head = (self.head(self.path), self.s.git("rev-parse", "--symbolic-full-name", "HEAD",
                                                          cwd=self.path))
                before = self.snap_files(self.path)
                self.assert_replay_aborted(self.task("eng-1"), before, mine, self.snap_files)
                self.assertEqual((self.head(self.path), self.s.git(
                    "rev-parse", "--symbolic-full-name", "HEAD", cwd=self.path)), head)
                self.s.git("checkout", "-q", "eng-1", cwd=self.path)
                self.unfetch_origin()

    def unfetch_origin(self):
        """Puts origin/eng-1 back at the tip the checkout held before the call fetched the move."""
        self.s.git("update-ref", "refs/remotes/origin/eng-1", self.created, cwd=self.path)

    def snap_files(self, path):
        return self.heads(path), self.s.git("ls-files", "-s", cwd=path), self.files(path)

    def test_replay_ignores_signing_update_refs_and_hooks_from_git_config(self):
        remote = self.advance_origin("eng-1")
        lower = self.s.commit(self.path, "l.txt", "l\n", "lower")
        self.s.git("branch", "lower", lower, cwd=self.path)
        self.s.commit(self.path, "u.txt", "u\n", "upper")
        hooks = os.path.join(self.s.root, "hooks")
        os.makedirs(hooks)
        with open(os.path.join(hooks, "pre-rebase"), "w") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(os.path.join(hooks, "pre-rebase"), 0o755)
        for key, value in (("commit.gpgSign", "true"), ("gpg.program", "false"),
                           ("rebase.updateRefs", "true"), ("core.hooksPath", hooks)):
            self.s.git("config", key, value, cwd=self.path)
        self.assert_replayed(self.task("eng-1"), remote, ["upper", "lower"])
        self.assertEqual(self.head(self.path, "refs/heads/lower"), lower)

    def test_replay_needed_with_a_dirty_tree_or_an_overwritten_untracked_file_exits_4_unmoved(self):
        self.advance_origin("eng-1", "g.txt", "from origin\n")
        mine = self.s.commit(self.path, "l.txt", "l\n", "local")
        for name, text in (("dirty", "uncommitted changes"), ("untracked", "untracked g.txt")):
            with self.subTest(case=name):
                target = "f.txt" if name == "dirty" else "g.txt"
                open(os.path.join(self.path, target), "w").write("mine\n")
                before = self.snap(self.path)
                self.assert_exit(self.task("eng-1"), 4, text)
                self.assertEqual(self.snap(self.path), before)
                self.assertEqual(self.head(self.path), mine)
                if name == "dirty":
                    self.s.git("checkout", "-q", "HEAD", "--", "f.txt", cwd=self.path)
                else:
                    os.remove(os.path.join(self.path, "g.txt"))
                self.unfetch_origin()

    def test_failing_replay_steps_exit_non_zero_leaving_the_branch(self):
        mine = self.commit_clashing_with_origin()
        for pattern, code, text in ((" rebase -q ", 4, "conflicted or failed"),
                                    (" rebase --abort ", 1, "git rebase --abort failed")):
            with self.subTest(step=pattern):
                before = self.snap(self.path)
                self.fail_git(pattern)
                done = self.task("eng-1")
                self.assert_exit(done, code, text)
                self.assertEqual(self.head(self.path, "refs/heads/eng-1"), mine)
                if code == 4:
                    self.assertEqual(self.snap(self.path), before)
                else:
                    self.assertTrue(os.path.exists(os.path.join(self.path, ".git", "rebase-merge")))
                    self.assertNotIn("conflicted or failed", done.stderr)
                self.unfetch_origin()

    def assert_guard_stop(self, done, before, branch="eng-1"):
        self.assert_exit(done, 4, f"{branch} in {self.p(branch)}: its local-only commits are not all "
                                  "above the origin tip this checkout last fetched")
        self.assertEqual(self.snap(self.p(branch)), before)

    UNMOVED = "this call's fetch did not move origin/eng-1 and eng-1 does not descend from it"

    def assert_unmoved_stop(self, done, before):
        self.assert_guard_stop(done, before)
        for text in (self.UNMOVED, "rewritten locally", "rebase onto a new base",
                     "origin moved in an earlier call that fetched the move and stopped"):
            self.assertIn(text, done.stderr)

    def rewrite_tip_locally(self):
        self.s.git("reset", "-q", "--hard", "HEAD~1", cwd=self.path)
        self.s.commit(self.path, "rewritten.txt", "r\n", "rewritten")

    def test_local_rewrite_with_origin_unmoved_exits_4_naming_both_causes(self):
        self.rewrite_tip_locally()
        before = self.snap(self.path)
        self.assert_unmoved_stop(self.task("eng-1"), before)

    def test_local_rewrite_with_origin_moved_by_this_call_omits_the_unmoved_statement(self):
        self.advance_origin("eng-1")
        self.rewrite_tip_locally()
        before = self.snap(self.path)
        done = self.task("eng-1")
        self.assert_guard_stop(done, before)
        self.assertNotIn("did not move", done.stderr)

    def test_squash_merged_lower_commits_under_the_previous_origin_tip_exit_4_unreplayed(self):
        dev = self.origin_clone("main")
        self.s.commit(dev, "a.txt", "base\n", "a base")
        self.push_from(dev, "main")
        self.s.git("checkout", "-q", "-b", "eng-up", cwd=dev)
        self.s.commit(dev, "a.txt", "base\nX\n", "lower 1")
        self.s.commit(dev, "b.txt", "Y\n", "lower 2")
        self.s.commit(dev, "u.txt", "u\n", "upper")
        self.push_from(dev, "eng-up")
        self.ok(self.task("eng-up"))
        up = self.p("eng-up")
        self.s.commit(up, "r.txt", "r\n", "rework")
        self.s.git("checkout", "-q", "main", cwd=dev)
        self.s.git("merge", "-q", "--squash", "eng-up~1", cwd=dev)
        self.s.git("commit", "-q", "-m", "squash lower", cwd=dev)
        self.s.commit(dev, "a.txt", "base\n", "drop X")
        self.push_from(dev, "main")
        self.s.git("rebase", "-q", "--onto", "main", "eng-up~1", "eng-up", cwd=dev)
        self.push_from(dev, "eng-up", force=True)
        before = self.snap(up)
        done = self.task("eng-up")
        self.assert_guard_stop(done, before, "eng-up")
        self.assertNotIn("did not move", done.stderr)
        cherry = self.s.git("cherry", "-v", "refs/remotes/origin/eng-up", "eng-up", cwd=up).splitlines()
        self.assertEqual([(l[0], l.split(" ", 2)[2]) for l in cherry],
                         [("+", "lower 1"), ("+", "lower 2"), ("-", "upper"), ("+", "rework")])

    def rebase_origin_with_new_context(self):
        """Rewrites origin/eng-1 onto a base that adds f.txt, so its commit is not patch-identical."""
        other = self.origin_clone("eng-1")
        self.s.git("reset", "-q", "--hard", self.created + "~1", cwd=other)
        self.s.commit(other, "f.txt", "w\n", "new base")
        new = self.s.commit(other, "f.txt", "w\nx\n", "eng-1")
        self.push_from(other, "eng-1", force=True)
        cherry = self.s.git("cherry", new, self.created, cwd=self.s.origin)
        self.assertEqual(cherry, f"+ {self.created}")
        return new

    def test_origin_rewritten_with_no_commit_since_the_last_fetch_resets_to_it(self):
        new = self.rebase_origin_with_new_context()
        self.assertEqual(self.head(self.path, "refs/remotes/origin/eng-1"), self.created)
        self.assertEqual(self.ok(self.task("eng-1")), f"updated {self.path} {new}")
        self.assertEqual(open(os.path.join(self.path, "f.txt")).read(), "w\nx\n")

    def test_origin_rewritten_with_a_dirty_tree_exits_4_touching_nothing(self):
        self.rebase_origin_with_new_context()
        open(os.path.join(self.path, "f.txt"), "w").write("dirty\n")
        before = self.snap(self.path)
        self.assert_exit(self.task("eng-1"), 4, "uncommitted changes")
        self.assertEqual(self.snap(self.path), before)
        self.assertEqual(self.head(self.path), self.created)

    def test_origin_rewritten_twice_resets_to_the_latest_tip(self):
        self.rebase_origin_with_new_context()
        self.ok(self.task("eng-1"))
        other = self.origin_clone("eng-1")
        self.s.git("reset", "-q", "--hard", "HEAD~1", cwd=other)
        self.s.commit(other, "g.txt", "g\n", "newer base")
        newest = self.s.commit(other, "g.txt", "g\nh\n", "eng-1")
        self.push_from(other, "eng-1", force=True)
        self.assertEqual(self.ok(self.task("eng-1")), f"updated {self.path} {newest}")

    def test_origin_rewritten_under_a_local_commit_still_stops_at_the_guard(self):
        self.rebase_origin_with_new_context()
        self.s.commit(self.path, "l.txt", "l\n", "local")
        before = self.snap(self.path)
        self.assert_guard_stop(self.task("eng-1"), before)

    def test_no_previous_origin_tip_exits_4_unreplayed(self):
        self.advance_origin("eng-1")
        self.s.commit(self.path, "l.txt", "l\n", "local")
        self.s.git("update-ref", "-d", "refs/remotes/origin/eng-1", cwd=self.path)
        before = self.snap(self.path)
        done = self.task("eng-1")
        self.assert_guard_stop(done, before)
        self.assertNotIn("did not move", done.stderr)

    def test_repeat_call_after_a_stopped_call_fetched_the_move_exits_4_unreplayed(self):
        remote = self.advance_origin("eng-1")
        self.s.commit(self.path, "l.txt", "l\n", "local")
        open(os.path.join(self.path, "f.txt"), "w").write("dirty\n")
        self.assert_exit(self.task("eng-1"), 4, "uncommitted changes")
        self.assertEqual(self.head(self.path, "refs/remotes/origin/eng-1"), remote)
        self.s.git("checkout", "-q", "HEAD", "--", "f.txt", cwd=self.path)
        before = self.snap(self.path)
        self.assert_unmoved_stop(self.task("eng-1"), before)

    def test_failing_guard_reads_exit_1_leaving_the_branch(self):
        self.advance_origin("eng-1")
        mine = self.s.commit(self.path, "l.txt", "l\n", "local")
        for pattern, nth, message in ((" merge-base --is-ancestor ", 3, "git merge-base failed"),
                                      (" rev-list ", None, "git rev-list failed")):
            with self.subTest(read=pattern):
                before = self.snap(self.path)
                self.noisy_git(pattern, nth=nth, code=128)
                self.assert_exit(self.task("eng-1"), 1, message)
                self.assertEqual(self.snap(self.path), before)
                self.assertEqual(self.head(self.path), mine)
                self.unfetch_origin()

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
        self.assertIn(f"checkout.py: warn: uncommitted changes in {self.path}", done.stderr)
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


class SimplifyRebaseUpTest(CheckoutCase):
    def test_simplify_rebase_up_sequence_keeps_upper_commits(self):
        for retask in (False, True):
            with self.subTest(retask=retask):
                self.ok(self.remove("eng-2"))
                self.ok(self.remove("eng-1"))
                self.ok(self.task("eng-1", "origin/main"))
                lower, up = self.p("eng-1"), self.p("eng-2")
                self.s.commit(lower, "a.txt", "a\n", "lower")
                self.ok(self.task("eng-2", "eng-1"))
                self.s.commit(up, "b.txt", "b\n", "upper")
                fork = self.head(lower)
                self.s.commit(lower, "c.txt", "c\n", "simplify")
                if retask:
                    self.ok(self.task("eng-2", "eng-1"))
                    self.assertEqual(self.head(up, "refs/heads/eng-1"), self.head(lower))
                old = self.s.git("merge-base", "eng-1", "eng-2", cwd=up)
                self.assertEqual(old, fork)
                self.ok(self.fetch(up, "eng-1"))
                self.s.git("rebase", "-q", "--onto", "eng-1", old, "eng-2", cwd=up)
                log = self.s.git("log", "--format=%s", "eng-1..eng-2", cwd=up)
                self.assertEqual(log.splitlines(), ["upper"])
                self.assertEqual(self.s.git("merge-base", "eng-1", "eng-2", cwd=up), self.head(lower))


class SimplifyRebaseOnCopyOfLowerReworkTest(CheckoutCase):
    BASE = "".join(f"line{n}\n" for n in range(1, 9))

    def with_line(self, n, text):
        lines = self.BASE.splitlines(keepends=True)
        lines[n - 1] = text + "\n"
        return "".join(lines)

    def patch_ids(self, args, path):
        diff = subprocess.run(["git", *args], cwd=path, env=self.s.env, capture_output=True,
                              text=True, check=True).stdout
        out = subprocess.run(["git", "patch-id", "--stable"], input=diff, env=self.s.env,
                             capture_output=True, text=True, check=True).stdout
        return [line.split()[0] for line in out.splitlines()]

    def own_commits(self, path, branch):
        return self.patch_ids(["log", "-p", "--reverse", f"origin/{branch}..{branch}"], path)

    def commit_id(self, path, sha):
        return self.patch_ids(["show", sha], path)[0]

    def build_stack(self, own_path, own_text, amend):
        self.push_branch("eng-1", "a.txt", self.BASE)
        other = self.origin_clone("eng-1")
        self.s.git("checkout", "-q", "-b", "eng-2", cwd=other)
        self.s.commit(other, own_path, own_text, "upper")
        self.push_from(other, "eng-2")
        self.ok(self.task("eng-1"))
        self.ok(self.task("eng-2", "eng-1"))
        lower, up = self.p("eng-1"), self.p("eng-2")
        self.s.commit(lower, "a.txt", self.with_line(4, "lower-4"), "rework")
        self.ok(self.fetch(up, "eng-1"))
        self.s.git("cherry-pick", "eng-1", cwd=up)
        upper_own = self.s.git("rev-parse", "HEAD~1", cwd=up)
        if amend:
            with open(os.path.join(lower, "a.txt"), "w") as f:
                f.write(self.with_line(4, "amended-4"))
            self.s.git("commit", "-q", "--amend", "-a", "--no-edit", cwd=lower)
        return lower, up, other, upper_own

    def move_origin(self, other, upper_own):
        low = self.origin_clone("eng-1")
        self.s.commit(low, "c.txt", "c\n", "lower moved")
        self.push_from(low, "eng-1")
        self.s.git("fetch", "-q", "origin", cwd=other)
        self.s.git("reset", "-q", "--hard", "origin/eng-1", cwd=other)
        self.s.git("cherry-pick", upper_own, cwd=other)
        self.push_from(other, "eng-2", force=True)

    def run_case(self, name, own_path, own_text, amend, same_id):
        lower, up, other, upper_own = self.build_stack(own_path, own_text, amend)
        copy, rework = self.head(up), self.head(lower)
        if same_id:
            self.assertEqual(self.commit_id(up, copy), self.commit_id(lower, rework))
        else:
            self.assertNotEqual(self.commit_id(up, copy), self.commit_id(lower, rework))
        before = {b: self.own_commits(self.p(b), b) for b in ("eng-1", "eng-2")}
        self.assertEqual([len(v) for v in before.values()], [1, 1])
        self.move_origin(other, upper_own)
        for b in ("eng-1", "eng-2"):
            self.assertTrue(self.ok(self.task(b)).startswith("updated "))
            self.assertEqual(self.own_commits(self.p(b), b), before[b])
        cherry = self.s.git("cherry", "-v", "origin/eng-2", "eng-2", cwd=up).splitlines()
        self.assertEqual([line.split(" ", 2)[::2] for line in cherry if line[0] == "+"],
                         [["+", "rework"]])
        self.step_two(name, up)

    def test_identical_copy_is_dropped_by_the_step_two_rebase(self):
        self.run_case("identical", "b.txt", "b\n", False, True)

    def test_copy_with_different_context_is_dropped_by_the_step_two_rebase(self):
        self.run_case("context", "a.txt", self.with_line(6, "upper-6"), False, False)

    def test_conflicting_copy_fails_the_step_two_rebase_and_abort_restores_the_tip(self):
        self.run_case("conflict", "b.txt", "b\n", True, False)

    def step_two(self, name, up):
        fork = self.s.git("merge-base", "eng-1", "eng-2", cwd=up)
        pre = self.head(up, "refs/heads/eng-2")
        self.ok(self.fetch(up, "eng-1"))
        done = subprocess.run(["git", "rebase", "--onto", "eng-1", fork, "eng-2"], cwd=up,
                              env=self.s.env, capture_output=True, text=True)
        if name == "conflict":
            self.assertNotEqual(done.returncode, 0)
            self.assertNotEqual(self.head(up), pre)
            self.s.git("rebase", "--abort", cwd=up)
            self.assertEqual(self.head(up), pre)
            self.assertEqual(self.s.git("symbolic-ref", "HEAD", cwd=up), "refs/heads/eng-2")
            self.assertFalse(os.path.exists(self.s.git("rev-parse", "--path-format=absolute",
                                                       "--git-path", "rebase-merge", cwd=up)))
            return
        self.assertEqual(done.returncode, 0, done.stderr)
        log = self.s.git("log", "--format=%s", "eng-1..eng-2", cwd=up)
        self.assertEqual(log.splitlines(), ["upper"])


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


class ScratchBase(CheckoutCase):
    def setUp(self):
        super().setUp()
        self.rows = 0

    def scratch(self, name, ref, *branches):
        return self.co("scratch", self.s.project, name, ref, *branches)

    def clean(self, project=None):
        return self.co("clean", project or self.s.project)

    def project_dir(self, slug):
        return os.path.join(self.s.factory, "projects", slug)

    def make_project(self, slug, *rows):
        os.makedirs(self.project_dir(slug))
        shutil.copy(os.path.join(PLUGIN_ROOT, "templates", "TASK-GRAPH.md"), self.graph(slug))
        for cells in rows:
            self.s.run("scripts/graph.py", self.graph(slug), "add",
                       *[f"{k}={v}" for k, v in cells.items()], check=True)
        return slug

    def graph(self, slug):
        return os.path.join(self.project_dir(slug), "TASK-GRAPH.md")

    def row(self, branch, status):
        self.rows += 1
        self.s.add_row(id=f"T-{self.rows}", branch=branch, status=status)

    def tree(self, path=None):
        base = path or self.root
        found = []
        for dirpath, dirs, names in os.walk(base):
            found += [os.path.relpath(os.path.join(dirpath, n), base) for n in dirs + names]
        return sorted(found)

    def contents(self, path):
        found = {}
        for dirpath, _, names in os.walk(path):
            for n in names:
                full = os.path.join(dirpath, n)
                found[os.path.relpath(full, path)] = open(full, "rb").read()
        return found

    def detached(self, path):
        done = subprocess.run(["git", "symbolic-ref", "-q", "HEAD"], cwd=path, env=self.s.env,
                              capture_output=True)
        return done.returncode != 0

    def has_commit(self, repo, sha):
        done = subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=repo,
                              env=self.s.env, capture_output=True)
        return done.returncode == 0

    def lines(self, done):
        return sorted(self.ok(done).splitlines())


class ScratchTest(ScratchBase):
    def setUp(self):
        super().setUp()
        self.push_branch("eng-1")
        self.ok(self.task("eng-1"))
        self.mine = self.s.commit(self.p("eng-1"), "m.txt", "m\n", "mine")

    def test_each_ref_form_creates_a_detached_checkout_at_the_ref_sha(self):
        origin2 = self.push_branch("eng-2", "o.txt", "o\n")
        self.assertFalse(self.has_commit(self.s.code, self.mine))
        self.assertFalse(self.has_commit(self.s.origin, self.mine))
        self.assertNotEqual(origin2, self.mine)
        for n, (ref, sha) in enumerate((("origin/eng-2", origin2), ("eng-1", self.mine),
                                        (self.mine, self.mine))):
            with self.subTest(ref=ref):
                name, path = f"s{n}", self.p(f"s{n}")
                out = self.ok(self.scratch(name, ref, "eng-1"))
                self.assertEqual(out, f"created {path} {sha}")
                self.assertEqual(self.head(path), sha)
                self.assertTrue(self.detached(path))
                self.assertEqual(self.s.git("status", "--porcelain", cwd=path), "")
                self.assertEqual(self.tmp_left(), [])

    def test_clone_config_tags_scratch_and_has_no_alternates_or_local_only_origin_ref(self):
        self.s.git("branch", "local-only")
        self.assertIn("refs/heads/local-only", self.heads(self.s.code))
        self.ok(self.scratch("s", "origin/main"))
        path = self.p("s")
        self.assertEqual(self.cfg(path, "code-factory.checkout"), "scratch")
        self.assertEqual(self.cfg(path, "code-factory.project"), "test")
        self.assertEqual(self.cfg(path, "code-factory.repo"), self.s.code)
        self.assertEqual(self.cfg(path, "remote.origin.url"), self.s.origin)
        self.assertEqual(self.cfg(path, "remote.origin.fetch"), "+refs/heads/*:refs/remotes/origin/*")
        self.assertFalse(os.path.exists(os.path.join(path, ".git", "objects", "info", "alternates")))
        remotes = self.s.git("for-each-ref", "--format=%(refname)", "refs/remotes", cwd=path)
        self.assertIn("refs/remotes/origin/main", remotes)
        self.assertNotIn("local-only", remotes)
        self.assertIsNone(self.cfg(self.p("eng-1"), "code-factory.project"))

    def test_listed_branch_is_at_the_task_checkout_sha_and_a_rewrite_is_picked_up(self):
        origin = self.head(self.s.code, "refs/remotes/origin/eng-1")
        self.assertNotEqual(self.mine, origin)
        self.ok(self.scratch("s1", "origin/main", "eng-1"))
        self.assertEqual(self.heads(self.p("s1")), f"refs/heads/eng-1 {self.mine}")
        self.assertTrue(self.detached(self.p("s1")))
        self.s.git("commit", "-q", "--amend", "-m", "rewritten", cwd=self.p("eng-1"))
        rewritten = self.head(self.p("eng-1"))
        self.assertNotEqual(rewritten, self.mine)
        self.ok(self.scratch("s2", "origin/main", "eng-1"))
        self.assertEqual(self.heads(self.p("s2")), f"refs/heads/eng-1 {rewritten}")

    def test_only_a_task_tagged_clone_is_a_branch_source_otherwise_origin_is_used(self):
        self.make_holder("zz")
        for n, kind in enumerate(("plain", "untagged", "scratch", "file", "symlink")):
            with self.subTest(kind=kind):
                b = f"src-{n}"
                held = self.make_holder(b)
                origin = self.push_branch(b, "q.txt", f"{n}\n")
                self.assertNotEqual(held, origin)
                path = self.source_kind(kind, b)
                before = self.snap(path) if os.path.isdir(path) and not os.path.islink(path) else None
                self.ok(self.scratch(f"s{n}", "origin/main", b))
                self.assertEqual(self.head(self.p(f"s{n}"), f"refs/heads/{b}"), origin)
                if before:
                    self.assertEqual(self.snap(path), before)
                if kind == "symlink":
                    self.assertEqual(os.readlink(path), self.p("holder"))

    def test_a_non_task_kind_at_the_branch_path_with_no_origin_branch_is_exit_3(self):
        self.make_holder("zz")
        for n, kind in enumerate(("plain", "untagged", "scratch", "file", "symlink")):
            with self.subTest(kind=kind):
                b = f"gone-{n}"
                self.make_holder(b)
                path = self.source_kind(kind, b)
                self.assert_exit(self.scratch(f"s{n}", "origin/main", b), 3)
                self.assertFalse(os.path.exists(self.p(f"s{n}")))
                self.assertEqual(self.tmp_left(), [])
                self.assertTrue(os.path.lexists(path))

    def test_legacy_worktree_for_any_listed_branch_is_exit_5_before_the_leftover_is_removed(self):
        legacy = self.s.legacy_worktree("eng-5")
        self.ok(self.scratch("keep", "origin/main"))
        open(self.p("keep", "stray.txt"), "w").write("s")
        before, tree = self.contents(self.p("keep")), self.tree()
        self.log_git()
        self.assert_exit5(self.scratch("keep", "origin/main", "eng-1", "eng-5"), legacy)
        self.assertEqual(self.tree(), tree)
        self.assertEqual(self.contents(self.p("keep")), before)
        self.assertTrue(os.path.isfile(os.path.join(legacy, ".git")))
        self.assertEqual([c for c in self.git_calls() if c.split()[:1] == ["clone"]], [])

    def test_second_scratch_is_a_fresh_clone_without_files_added_to_the_first(self):
        self.ok(self.scratch("s", "origin/main"))
        open(self.p("s", "added.txt"), "w").write("a")
        self.assertTrue(os.path.exists(self.p("s", "added.txt")))
        self.assertTrue(self.ok(self.scratch("s", "origin/main")).startswith(f"created {self.p('s')} "))
        self.assertFalse(os.path.exists(self.p("s", "added.txt")))

    def test_interrupted_leftovers_are_replaced(self):
        def plain(path):
            os.makedirs(os.path.join(path, "deep", "er"))
            open(os.path.join(path, "deep", "er", "stray.txt"), "w").write("s")

        def own_scratch(path):
            self.make_scratch(path, "test")
            open(os.path.join(path, "stray.txt"), "w").write("s")

        for kind, build in (("plain dir", plain), ("own scratch", own_scratch)):
            with self.subTest(kind=kind):
                shutil.rmtree(self.p("s"), ignore_errors=True)
                build(self.p("s"))
                self.assertTrue(self.tree(self.p("s")))
                out = self.ok(self.scratch("s", "origin/main"))
                self.assertTrue(out.startswith(f"created {self.p('s')} "))
                self.assertEqual(self.cfg(self.p("s"), "code-factory.checkout"), "scratch")
                self.assertFalse(os.path.exists(self.p("s", "stray.txt")))
                self.assertFalse(os.path.exists(self.p("s", "deep")))

    def test_existing_path_scratch_does_not_own_is_refused_untouched(self):
        os.makedirs(self.root, exist_ok=True)

        def holder(*segs):
            def build(name):
                self.ok(self.task("/".join(segs), "origin/main"))
                return self.p(segs[0])
            return build

        def clone(tag, project):
            return lambda name: self.make_clone(self.p(name), tag, project)

        def file_(name):
            open(self.p(name), "w").write("content")
            return self.p(name)

        def link(name):
            os.symlink(self.s.root, self.p(name))
            return self.p(name)

        cases = [
            ("debug", holder("debug", "e1"), 2, "holds checkouts"),
            ("p", holder("p", "q", "r", "s"), 2, "holds checkouts"),
            ("tk", lambda name: (self.ok(self.task(name, "origin/main")), self.p(name))[1], 2, ""),
            ("u-none", clone(None, None), 2, ""),
            ("u-bogus", clone("bogus", None), 2, ""),
            ("u-noproj", clone("scratch", None), 2, ""),
            ("theirs", clone("scratch", "someone-else"), 2, ""),
            ("afile", file_, 2, "not a directory"),
            ("alink", link, 2, "not a directory"),
        ]
        for name, build, code, text in cases:
            with self.subTest(name=name):
                path = build(name)
                tree = self.tree()
                before = self.snap(path) if os.path.isdir(path) and not os.path.islink(path) else None
                self.assert_exit(self.scratch(name, "origin/main"), code, text)
                self.assertEqual(self.tree(), tree)
                if before:
                    self.assertEqual(self.snap(path), before)
        self.assertEqual(open(self.p("afile")).read(), "content")
        self.assertEqual(os.readlink(self.p("alink")), self.s.root)
        legacy = self.s.legacy_worktree("lg")
        tree = self.tree()
        self.assert_exit5(self.scratch("lg", "origin/main"), legacy)
        self.assertEqual(self.tree(), tree)

    def test_plain_dir_error_names_the_path(self):
        self.ok(self.task("debug/e1", "origin/main"))
        self.assert_exit(self.scratch("debug", "origin/main"), 2, f"{self.p('debug')} holds checkouts")

    def test_unresolved_ref_or_listed_branch_is_exit_3_leaving_nothing_even_after_a_leftover(self):
        sha = "0" * 40
        for ref, branches in (("nope", ()), (sha, ()), ("origin/nope", ()), ("origin/main", ("nope",))):
            with self.subTest(ref=ref, branches=branches):
                self.ok(self.scratch("s", "origin/main"))
                self.assertTrue(os.path.isdir(self.p("s", ".git")))
                self.assert_exit(self.scratch("s", ref, *branches), 3)
                self.assertFalse(os.path.lexists(self.p("s")))
                self.assertEqual(self.tmp_left(), [])

    def test_bad_names_are_exit_2_changing_nothing(self):
        tree = self.tree()
        for name in (".hidden", "-x", "/x", "a/b", "..", ""):
            with self.subTest(name=name):
                self.assert_exit(self.scratch(name, "origin/main"), 2)
                self.assertEqual(self.tree(), tree)

    def test_slug_with_at_is_exit_2_for_scratch_and_clean_changing_nothing(self):
        bad = os.path.join(self.s.factory, "projects", "a@b")
        os.makedirs(bad)
        tree = self.tree()
        for args in (("scratch", bad, "s", "origin/main"), ("clean", bad)):
            with self.subTest(sub=args[0]):
                self.assert_exit(self.co(*args), 2, "bad project slug")
                self.assertEqual(self.tree(), tree)

    def test_wrong_argument_count_is_exit_2_with_prefixed_message(self):
        for args in (("scratch", self.s.project, "s"), ("scratch", self.s.project),
                     ("clean",), ("clean", self.s.project, "extra")):
            with self.subTest(args=args[:1] + args[2:]):
                done = self.co(*args)
                self.assert_exit(done, 2, "checkout.py: usage")

    def test_clone_or_config_failure_removes_the_tmp_dir_exit_1_leaving_the_path_absent(self):
        for pattern in ("clone", "config code-factory.repo", "config code-factory.project"):
            with self.subTest(pattern=pattern):
                self.fail_git(pattern)
                self.assert_exit(self.scratch("s", "origin/main"), 1)
                self.assertFalse(os.path.lexists(self.p("s")))
                self.assertEqual(self.tmp_left(), [])

    def test_tmp_dir_is_directly_under_root_named_with_slug_at_and_name(self):
        log = os.path.join(self.s.root, "seen")
        self.git_wrapper(f'ls -a "{self.root}" >> "{log}" 2>/dev/null')
        self.ok(self.scratch("rev", "origin/main"))
        seen = open(log).read().splitlines()
        self.assertTrue(any(re.fullmatch(r"\.tmp-test@rev-\w{6}", line) for line in seen), seen)

    def test_origin_fetch_failure_warns_and_uses_the_code_repos_origin_refs(self):
        self.s.git("branch", "local-only")
        self.fail_git("--prune")
        done = self.scratch("s", "origin/eng-1")
        self.ok(done)
        self.assertIn("warn:", done.stderr)
        remotes = self.s.git("for-each-ref", "--format=%(refname)", "refs/remotes", cwd=self.p("s"))
        self.assertIn("refs/remotes/origin/eng-1", remotes)
        self.assertNotIn("local-only", remotes)

    def test_scratch_and_clean_leave_code_repo_refs_config_and_worktrees_alone(self):
        refs = self.refs(self.s.code)
        config = open(os.path.join(self.s.code, ".git", "config")).read()
        self.ok(self.scratch("s", "eng-1", "eng-1"))
        self.ok(self.scratch("s", "origin/main"))
        self.ok(self.clean())
        self.assertFalse(os.path.exists(os.path.join(self.s.code, ".git", "worktrees")))
        self.assertEqual(self.refs(self.s.code), refs)
        self.assertEqual(open(os.path.join(self.s.code, ".git", "config")).read(), config)

    def test_scratch_and_clean_leave_a_legacy_worktrees_admin_dir_alone(self):
        self.s.legacy_worktree("eng-5")
        admin = os.path.join(self.s.code, ".git", "worktrees")
        before = self.contents(admin)
        self.assertEqual(os.listdir(admin), ["eng-5"])
        self.ok(self.scratch("s", "origin/main"))
        self.assertIn("(legacy worktree)", self.ok(self.clean()))
        self.assertEqual(os.listdir(admin), ["eng-5"])
        self.assertEqual(self.contents(admin), before)


class CleanTest(ScratchBase):
    def test_clean_removes_this_projects_scratch_and_leaves_another_projects_silently(self):
        self.make_project("eng-x")
        mine = self.make_scratch(self.p("mine"), "test")
        theirs = self.make_scratch(self.p("theirs"), "eng-x")
        before = self.snap(theirs)
        self.ok(self.scratch("made", "origin/main"))
        self.assertEqual(self.lines(self.clean()), [f"removed {self.p('made')}", f"removed {mine}"])
        self.assertFalse(os.path.exists(mine))
        self.assertEqual(self.snap(theirs), before)

    def test_tmp_dirs_are_judged_by_the_slug_before_the_first_at(self):
        self.make_project("eng")
        self.make_project("eng-x")
        names = {"eng": ".tmp-eng@x-review-AbC123", "eng-x": ".tmp-eng-x@review-AbC123"}
        for slug, owned in names.items():
            with self.subTest(slug=slug):
                shutil.rmtree(self.root, ignore_errors=True)
                for name in (*names.values(), ".tmp-noat-AbC123"):
                    os.makedirs(self.p(name))
                self.assertEqual(self.ok(self.clean(self.project_dir(slug))), f"removed {self.p(owned)}")
                self.assertEqual(sorted(os.listdir(self.root)),
                                 sorted(set((*names.values(), ".tmp-noat-AbC123")) - {owned}))

    def test_task_checkouts_are_judged_by_path_and_graph_rows(self):
        self.row("debug/d1", "integrated")
        for b, status in (("eng-live", "in_progress"), ("eng-rework", "rework"), ("eng-draft", "draft"),
                          ("eng-head", "in_progress")):
            self.row(b, status)
        self.s.add_row(id="E-9", status="in_progress")
        for b in ("debug/d1", "eng-live", "eng-rework", "eng-draft", "eng-head", "in_progress", "no-row"):
            self.ok(self.task(b, "origin/main"))
        self.s.git("checkout", "-q", "-b", "elsewhere", cwd=self.p("eng-head"))
        want = [f"kept {self.p('debug', 'd1')} (debug branch)",
                f"kept {self.p('eng-draft')} (live row)", f"kept {self.p('eng-head')} (live row)",
                f"kept {self.p('eng-live')} (live row)", f"kept {self.p('eng-rework')} (live row)",
                f"kept {self.p('in_progress')} (no graph row)", f"kept {self.p('no-row')} (no graph row)"]
        self.assertEqual(self.lines(self.clean()), sorted(want))
        for b in ("debug/d1", "eng-live", "eng-head", "in_progress", "no-row"):
            self.assertTrue(os.path.isdir(self.p(b, ".git")))

    def test_walk_finds_deep_checkouts_and_cleans_parents_without_touching_siblings(self):
        for b, status in (("a/b/c", "integrated"), ("a/x", "in_progress"), ("d/e/f/g/h", "discarded"),
                          ("i/j/k", "in_progress")):
            self.row(b, status)
            self.ok(self.task(b, "origin/main"))
        before = self.snap(self.p("a", "x"))
        want = [f"kept {self.p('a', 'x')} (live row)", f"kept {self.p('i', 'j', 'k')} (live row)",
                f"removed {self.p('a', 'b', 'c')}", f"removed {self.p('d', 'e', 'f', 'g', 'h')}"]
        self.assertEqual(self.lines(self.clean()), sorted(want))
        self.assertFalse(os.path.exists(self.p("a", "b")))
        self.assertFalse(os.path.exists(self.p("d")))
        self.assertTrue(os.path.isdir(self.root))
        self.assertEqual(self.snap(self.p("a", "x")), before)

    def test_root_stays_when_the_last_checkout_under_it_is_removed(self):
        self.row("a/b/c", "integrated")
        self.ok(self.task("a/b/c", "origin/main"))
        self.assertEqual(self.ok(self.clean()), f"removed {self.p('a', 'b', 'c')}")
        self.assertTrue(os.path.isdir(self.root))
        self.assertEqual(os.listdir(self.root), [])

    def test_checkout_inside_another_checkouts_tree_is_not_judged(self):
        self.row("x", "in_progress")
        self.row("x/sub/inner", "integrated")
        self.ok(self.task("x", "origin/main"))
        inner = self.make_clone(self.p("x", "sub", "inner"), "task")
        self.assertEqual(self.ok(self.clean()), f"kept {self.p('x')} (live row)")
        self.assertTrue(os.path.isdir(os.path.join(inner, ".git")))

    def test_branch_on_retired_or_archived_rows_is_removed_and_another_projects_live_row_keeps_it(self):
        for b, status in (("r-int", "integrated"), ("r-sup", "superseded"), ("r-dis", "discarded"),
                          ("shared", "integrated")):
            self.row(b, status)
        self.make_project("other",
                          dict(id="O-1", branch="shared", status="in_progress"),
                          dict(id="O-2", branch="r-arch", status="in_progress"),
                          dict(id="O-3", branch="r-arch2", status="integrated"))
        for rid in ("O-2", "O-3"):
            self.s.run("scripts/graph.py", self.graph("other"), "archive", rid, check=True)
        self.assertTrue(os.path.exists(os.path.join(self.project_dir("other"), "ARCHIVE.md")))
        for b in ("r-int", "r-sup", "r-dis", "shared", "r-arch", "r-arch2"):
            self.ok(self.task(b, "origin/main"))
        want = [f"removed {self.p(b)}" for b in ("r-int", "r-sup", "r-dis", "r-arch", "r-arch2")]
        want.append(f"kept {self.p('shared')} (live row)")
        self.assertEqual(self.lines(self.clean()), sorted(want))
        self.assertTrue(os.path.isdir(self.p("shared", ".git")))

    def test_unreadable_graph_exits_1_before_removing_anything(self):
        self.row("gone", "integrated")
        self.ok(self.task("gone", "origin/main"))
        tmp = self.p(".tmp-test@x-AbC123")
        os.makedirs(tmp)
        os.makedirs(self.project_dir("broken"))
        with open(self.graph("broken"), "w") as f:
            f.write("no table here\n")
        done = self.clean()
        self.assert_exit(done, 1, "TASK-GRAPH.md")
        self.assertIn("broken", done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertTrue(os.path.isdir(self.p("gone", ".git")))
        self.assertTrue(os.path.isdir(tmp))
        os.remove(self.graph("broken"))
        self.assertEqual(self.lines(self.clean()), sorted([f"removed {tmp}", f"removed {self.p('gone')}"]))

    def test_untagged_clone_is_kept_with_no_checkout_tag_whatever_the_rows_say(self):
        cases = {"u-none": (None, None), "u-bogus": ("bogus", None), "u-noproj": ("scratch", None)}
        for name, (tag, project) in cases.items():
            self.row(name, "integrated")
            self.make_clone(self.p(name), tag, project)
        before = {n: self.snap(self.p(n)) for n in cases}
        self.assertEqual(self.lines(self.clean()),
                         sorted(f"kept {self.p(n)} (no checkout tag)" for n in cases))
        for n in cases:
            self.assertEqual(self.snap(self.p(n)), before[n])

    def test_legacy_worktree_is_kept_untouched(self):
        legacy = self.s.legacy_worktree("lg")
        before = self.snap(legacy)
        self.assertEqual(self.ok(self.clean()), f"kept {legacy} (legacy worktree)")
        self.assertTrue(os.path.isfile(os.path.join(legacy, ".git")))
        self.assertEqual(self.snap(legacy), before)

    def test_failed_removal_is_kept_with_remove_failed_and_clean_goes_on_exit_0(self):
        for b, status in (("r1", "integrated"), ("r2", "integrated"), ("z-live", "in_progress")):
            self.row(b, status)
            self.ok(self.task(b, "origin/main"))
        rm = os.path.join(self.s.root, "bin", "rm")
        with open(rm, "w") as f:
            f.write(f'#!/usr/bin/env bash\ncase " $* " in *" -rf "*) exit 1;; esac\n'
                    f'exec {shutil.which("rm")} "$@"\n')
        os.chmod(rm, 0o755)
        want = [f"kept {self.p('r1')} (remove failed)", f"kept {self.p('r2')} (remove failed)",
                f"kept {self.p('z-live')} (live row)"]
        self.assertEqual(self.lines(self.clean()), want)
        os.remove(rm)
        self.assertTrue(os.path.isdir(self.p("r1", ".git")))

    def test_nothing_to_do_or_missing_root_prints_nothing_exit_0(self):
        self.assertFalse(os.path.exists(self.root))
        self.assertEqual(self.ok(self.clean()), "")
        os.makedirs(self.root)
        self.assertEqual(self.ok(self.clean()), "")

    def test_second_clean_prints_only_the_same_kept_lines(self):
        self.row("debug/d1", "integrated")
        self.row("live", "in_progress")
        self.row("gone", "integrated")
        for b in ("debug/d1", "live", "gone"):
            self.ok(self.task(b, "origin/main"))
        self.make_clone(self.p("u"), None, None)
        self.ok(self.scratch("made", "origin/main"))
        first = self.lines(self.clean())
        kept = [line for line in first if line.startswith("kept ")]
        self.assertEqual(len(kept), 3)
        self.assertEqual(len(first), 5)
        self.assertEqual(self.lines(self.clean()), kept)


class StaleAdminDirTest(ScratchBase):
    def admin_dir(self, name, state):
        """An admin dir in the code repo's .git/worktrees in the given state."""
        wt = os.path.join(self.s.root, f"wt-{name}")
        self.s.git("worktree", "add", "-q", "--detach", wt)
        admin = os.path.join(self.s.code, ".git", "worktrees", f"wt-{name}")
        if state == "live":
            return admin
        if state in ("gone", "locked"):
            shutil.rmtree(wt)
        if state == "no-gitdir":
            os.remove(os.path.join(admin, "gitdir"))
        if state == "empty-gitdir":
            open(os.path.join(admin, "gitdir"), "w").close()
        if state == "relative":
            with open(os.path.join(admin, "gitdir"), "w") as f:
                f.write("../../../no-such/.git\n")
        if state == "relative-live":
            with open(os.path.join(admin, "gitdir"), "w") as f:
                f.write("../../../../wt-relative-live/.git\n")
        if state == "locked":
            with open(os.path.join(admin, "locked"), "w") as f:
                f.write("held\n")
        return admin

    def line(self, count):
        admin = os.path.join(self.s.code, ".git", "worktrees")
        return (f"cleanup: {count} stale worktree admin dir(s) in {admin}; from a normal shell run: "
                f"git -C '{self.s.code}' worktree prune")

    def test_stale_dirs_are_counted_and_live_locked_ones_are_not(self):
        self.assertFalse(os.path.exists(os.path.join(self.s.code, ".git", "worktrees")))
        self.assertEqual(self.ok(self.clean()), "")
        self.admin_dir("live", "live")
        self.assertEqual(self.ok(self.clean()), "")
        self.admin_dir("locked", "locked")
        self.assertEqual(self.ok(self.clean()), "")
        rel = self.admin_dir("relative-live", "relative-live")
        self.assertTrue(os.path.exists(os.path.join(rel, "..", "..", "..", "..", "wt-relative-live", ".git")))
        self.assertEqual(self.ok(self.clean()), "")
        counted = ("gone", "no-gitdir", "empty-gitdir", "relative")
        for n, state in enumerate(counted, 1):
            with self.subTest(state=state):
                self.admin_dir(state, state)
                self.assertEqual(self.ok(self.clean()), self.line(n))

    def test_line_prints_on_every_path_and_leaves_the_admin_dirs_alone(self):
        admin = self.admin_dir("gone", "gone")
        parent = os.path.dirname(admin)
        before = self.contents(parent)
        self.assertEqual(self.ok(self.clean()), self.line(1))
        os.makedirs(self.root)
        self.assertEqual(self.ok(self.clean()), self.line(1))
        self.row("retired", "integrated")
        self.ok(self.task("retired", "origin/main"))
        self.assertEqual(self.lines(self.clean()),
                         sorted([self.line(1), f"removed {self.p('retired')}"]))
        self.assertEqual(self.contents(parent), before)
        self.assertEqual(self.lines(self.clean()), [self.line(1)])


class ScratchDocsTest(CheckoutCase):
    def test_header_documents_scratch_and_clean_with_the_closed_reason_list(self):
        header = ast.get_docstring(ast.parse(open(self.checkout_py).read()))
        for text in ("checkout.py scratch <PROJECT_DIR> <name> <ref> [<task branch> ...]",
                     "checkout.py clean  <PROJECT_DIR>", "`created <path> <sha>`",
                     "`removed <path>`", "kept <path> (<reason>)"):
            self.assertIn(text, header)
        for reason in ("live row", "debug branch", "no graph row", "legacy worktree",
                       "no checkout tag", "remove failed"):
            self.assertIn(f"`{reason}`", header)


class InstallDocsTest(CheckoutCase):
    def test_allow_adds_a_checkout_rule_once(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        rule = "Bash(python3 %s/scripts/checkout.py *)" % os.path.realpath(PLUGIN_ROOT)
        first = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn(rule, first)
        self.assertIn(rule, open(settings).read())
        second = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn("added 0 rule(s)", second)
        self.assertEqual(open(settings).read().count("checkout.py"), 1)

    def test_allow_with_prs_and_merge_adds_gh_rules_once(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        gh_rules = ["Bash(python3 %s/scripts/pr.py *)" % os.path.realpath(PLUGIN_ROOT),
                    "Bash(python3 %s/scripts/merge.py *)" % os.path.realpath(PLUGIN_ROOT)]
        first = self.s.run("scripts/allow.py", "--with-merge", "--with-prs", self.s.code,
                           check=True).stdout
        for rule in gh_rules:
            self.assertIn(rule, first)
        second = self.s.run("scripts/allow.py", "--with-prs", "--with-merge", self.s.code,
                            check=True).stdout
        self.assertIn("added 0 rule(s)", second)
        allow = json.load(open(settings))["permissions"]["allow"]
        for rule in gh_rules:
            self.assertEqual(allow.count(rule), 1)

    def test_allow_without_merge_flags_adds_no_gh_rules(self):
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertNotIn("gh pr", out)
        self.assertNotIn("merge.sh", out)
        self.assertNotIn("merge.py", out)

    def test_allow_user_writes_home_settings_not_the_repo(self):
        home = os.path.join(self.s.root, "home")
        os.mkdir(home)
        self.s.run("scripts/allow.py", "--user", "--with-merge", self.s.code,
                   env={"HOME": home}, check=True)
        allow = json.load(open(os.path.join(home, ".claude", "settings.json")))["permissions"]["allow"]
        self.assertIn("Bash(python3 %s/scripts/merge.py *)" % os.path.realpath(PLUGIN_ROOT), allow)
        self.assertFalse(os.path.exists(os.path.join(self.s.code, ".claude", "settings.local.json")))

    def test_allow_rejects_an_unknown_flag(self):
        done = self.s.run("scripts/allow.py", "--with-everything", self.s.code)
        self.assertEqual(done.returncode, 2)
        self.assertIn("unknown flag --with-everything", done.stderr)

    def test_code_repo_header_names_task_and_scratch_checkouts_and_resolves_them(self):
        header = ast.get_docstring(ast.parse(open(os.path.join(PLUGIN_ROOT, "scripts", "code-repo.py")).read()))
        self.assertRegex(header, r"task or scratch\s+checkout")
        self.ok(self.task("eng-1", "origin/main"))
        done = self.s.run("scripts/code-repo.py", self.p("eng-1"), check=True)
        self.assertEqual(done.stdout.strip(), self.s.code)


SSH_ORIGIN = "git@example.test:owner/repo.git"
STALE_WARNING = "using the last-fetched refs"
FETCH_SHIM = """#!/usr/bin/env bash
dir=$(dirname "$0")
args=("$@")
case " $* " in *" fetch -q --prune origin "*)
  echo "PROMPT=${GIT_TERMINAL_PROMPT-unset} $*" >> "$dir/../fetch.log"
  retry=0
  for i in "${!args[@]}"; do
    case ${args[$i]} in url.*.insteadOf=*)
      retry=1
      if [ -e "$dir/retry-hangs" ]; then exec sleep 60; fi
      args[$i]="url.$(cat "$dir/land-target").insteadOf=${args[$i]#*.insteadOf=}";;
    esac
  done
  if [ $retry = 0 ] && [ -e "$dir/first-status" ]; then exit "$(cat "$dir/first-status")"; fi;;
esac
exec %s "${args[@]}"
"""
TIMEOUT_SHIM = """#!/usr/bin/env bash
printf '%%s\\n' "$*" >> "$(dirname "$0")/timeout.log"
exec %s "$@"
"""


class FetchBoundTest(CheckoutCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        self.fetch_log = os.path.join(self.s.root, "fetch.log")
        self.timeout_log = os.path.join(self.bin, "timeout.log")
        self.ssh_log = os.path.join(self.s.root, "ssh.log")
        self.write_exec("git", FETCH_SHIM % shutil.which("git", path=os.environ["PATH"]))
        self.write_exec("timeout", TIMEOUT_SHIM % shutil.which("timeout"))
        self.write_exec("ssh-unreachable", "#!/bin/sh\nexit 255\n")
        self.write_exec("ssh-hang", "#!/bin/sh\nexec sleep 60\n")
        self.write_exec("ssh-log", f'#!/bin/sh\necho "$@" >> {self.ssh_log}\nexit 255\n')
        self.write_flag("land-target", self.s.origin)
        self.s.env.pop("GIT_TERMINAL_PROMPT", None)
        self.topic = self.push_branch("topic")

    def write_exec(self, name, text):
        path = os.path.join(self.bin, name)
        with open(path, "w") as f:
            f.write(text)
        os.chmod(path, 0o755)

    def write_flag(self, name, text=""):
        with open(os.path.join(self.bin, name), "w") as f:
            f.write(text)

    def use_origin(self, url, ssh=None):
        self.s.git("remote", "set-url", "origin", url)
        if ssh:
            self.s.env["GIT_SSH_COMMAND"] = os.path.join(self.bin, ssh)

    def fetch_calls(self):
        return open(self.fetch_log).read().splitlines() if os.path.exists(self.fetch_log) else []

    def retries(self):
        return [c for c in self.fetch_calls() if "insteadOf" in c]

    def reset_log(self):
        if os.path.exists(self.fetch_log):
            os.remove(self.fetch_log)

    def new_target(self, name):
        self.ok(self.task(name, "origin/main"))
        self.reset_log()
        return self.p(name)

    def test_hanging_transport_is_killed_and_retried_then_falls_back_to_stale_refs(self):
        limit = 2
        self.use_origin(SSH_ORIGIN, "ssh-unreachable")
        target = self.new_target("made-for-fetch")
        self.use_origin(SSH_ORIGIN, "ssh-hang")
        self.write_flag("retry-hangs")
        for kind in ("task", "scratch", "fetch"):
            with self.subTest(kind):
                self.reset_log()
                if kind == "task":
                    args = ("task", self.s.project, "hung-task", "origin/main")
                elif kind == "scratch":
                    args = ("scratch", self.s.project, "hung-scratch", "origin/main")
                else:
                    args = ("fetch", self.s.project, target, "topic")
                started = time.monotonic()
                done = self.co(*args, env={"CODE_FACTORY_FETCH_TIMEOUT": str(limit)})
                elapsed = time.monotonic() - started
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(len(self.fetch_calls()), 2)
                self.assertEqual(len(self.retries()), 1)
                self.assertGreaterEqual(elapsed, 2 * limit - 0.5)
                self.assertLess(elapsed, 2 * (limit + 5) + 5)
                self.assertIn(STALE_WARNING, done.stderr)

    def test_failed_ssh_attempt_retries_over_https_and_gets_fresh_refs(self):
        fresh = self.advance_origin("main")
        rows = (("timeout", "ssh-hang"), ("exit 255", "ssh-unreachable"))
        for label, ssh in rows:
            with self.subTest(label):
                self.reset_log()
                self.use_origin(SSH_ORIGIN, ssh)
                name = "fresh-" + ssh
                done = self.task(name, "origin/main", env={"CODE_FACTORY_FETCH_TIMEOUT": "2"})
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertNotIn(STALE_WARNING, done.stderr)
                self.assertEqual(self.head(self.p(name), "refs/remotes/origin/main"), fresh)
                self.assertEqual(len(self.fetch_calls()), 2)
                retry = self.retries()
                self.assertEqual(len(retry), 1)
                self.assertIn(f"url.https://example.test/owner/repo.git.insteadOf={SSH_ORIGIN}",
                              retry[0])
                self.assertIn("credential.helper=!gh auth git-credential", retry[0])
                self.assertEqual(self.cfg(self.p(name), "remote.origin.url"), SSH_ORIGIN)
                self.assertEqual(self.s.git("remote", "get-url", "origin"), SSH_ORIGIN)

    def test_origin_without_https_form_is_fetched_once_and_falls_back(self):
        missing = os.path.join(self.s.root, "missing.git")
        for origin in ("https://127.0.0.1:1/owner/repo.git", f"file://{missing}", missing):
            with self.subTest(origin=origin):
                self.reset_log()
                self.use_origin(origin)
                name = "plain-" + str(abs(hash(origin)))
                done = self.task(name, "origin/main")
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(len(self.fetch_calls()), 1)
                self.assertEqual(self.retries(), [])
                self.assertIn(STALE_WARNING, done.stderr)

    def test_other_failure_statuses_are_not_retried(self):
        self.use_origin(SSH_ORIGIN, "ssh-unreachable")
        for status in (1, 2):
            with self.subTest(status=status):
                self.reset_log()
                self.write_flag("first-status", str(status))
                done = self.task(f"status-{status}", "origin/main")
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(len(self.fetch_calls()), 1)
                self.assertEqual(self.retries(), [])
                self.assertIn(STALE_WARNING, done.stderr)

    def test_both_attempts_run_with_prompts_disabled_by_the_script(self):
        self.assertNotIn("GIT_TERMINAL_PROMPT", self.s.env)
        self.use_origin(SSH_ORIGIN, "ssh-unreachable")
        self.ok(self.task("prompts", "origin/main"))
        calls = self.fetch_calls()
        self.assertEqual(len(calls), 2)
        for call in calls:
            self.assertTrue(call.startswith("PROMPT=0 "), call)

    def test_users_ssh_command_reaches_the_fetch(self):
        self.use_origin(SSH_ORIGIN, "ssh-log")
        self.ok(self.task("user-ssh", "origin/main"))
        self.assertTrue(os.path.exists(self.ssh_log))
        self.assertIn("example.test", open(self.ssh_log).read())

    def test_timeout_defaults_to_30_seconds_and_follows_the_variable(self):
        for env, want in (({}, "--kill-after=5 30 git "), ({"CODE_FACTORY_FETCH_TIMEOUT": "7"},
                                                           "--kill-after=5 7 git ")):
            with self.subTest(env=env):
                if os.path.exists(self.timeout_log):
                    os.remove(self.timeout_log)
                self.ok(self.task(f"limit-{len(env)}", "origin/main", env=env))
                first = open(self.timeout_log).read().splitlines()[0]
                self.assertIn(want, first + " ")

    def test_bad_timeout_exits_2_before_any_fetch_for_task_scratch_and_fetch(self):
        target = self.new_target("existing")
        before = self.tmp_left()
        for kind in ("task", "scratch", "fetch"):
            for bad in ("abc", "0", "-1"):
                with self.subTest(kind=kind, bad=bad):
                    env = {"CODE_FACTORY_FETCH_TIMEOUT": bad}
                    if kind == "task":
                        done = self.task("bad-task", "origin/main", env=env)
                    elif kind == "scratch":
                        done = self.co("scratch", self.s.project, "bad-scratch", "origin/main", env=env)
                    else:
                        done = self.co("fetch", self.s.project, target, "topic", env=env)
                    self.assert_exit(done, 2, "checkout.py: CODE_FACTORY_FETCH_TIMEOUT must be")
                    self.assertIn(f"got '{bad}'", done.stderr)
                    self.assertEqual(self.fetch_calls(), [])
                    self.assertFalse(os.path.exists(self.p("bad-task")))
                    self.assertFalse(os.path.exists(self.p("bad-scratch")))
                    self.assertEqual(self.tmp_left(), before)

    def test_remove_ignores_a_bad_timeout(self):
        self.new_target("doomed")
        done = self.co("remove", self.s.project, "doomed", env={"CODE_FACTORY_FETCH_TIMEOUT": "abc"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(os.path.exists(self.p("doomed")))


class RowsTest(ScratchBase):
    def test_a_live_row_here_keeps_a_branch_archived_in_a_project_read_later(self):
        self.row("shared", "in_progress")
        self.make_project("zz", dict(id="Z-1", branch="shared", status="integrated"))
        self.s.run("scripts/graph.py", self.graph("zz"), "archive", "Z-1", check=True)
        self.assertTrue(os.path.exists(os.path.join(self.project_dir("zz"), "ARCHIVE.md")))
        self.ok(self.task("shared", "origin/main"))
        self.assertEqual(self.ok(self.clean()), f"kept {self.p('shared')} (live row)")
        self.assertTrue(os.path.isdir(self.p("shared", ".git")))

    def test_another_projects_unreadable_archive_exits_1_removing_nothing(self):
        self.row("gone", "integrated")
        self.ok(self.task("gone", "origin/main"))
        self.make_project("other", dict(id="O-1", branch="x", status="integrated"))
        self.s.run("scripts/graph.py", self.graph("other"), "archive", "O-1", check=True)
        archive = os.path.join(self.project_dir("other"), "ARCHIVE.md")
        os.chmod(archive, 0)
        self.addCleanup(os.chmod, archive, 0o644)
        done = self.clean()
        self.assert_exit(done, 1, f"cannot read rows of {archive}")
        self.assertEqual(done.stdout, "")
        self.assertTrue(os.path.isdir(self.p("gone", ".git")))

    def test_a_clone_whose_git_is_a_symlink_is_kept_untagged_on_a_retired_row(self):
        real = self.make_clone(os.path.join(self.s.root, "real-clone"), "task")
        os.makedirs(self.p("u-link"))
        os.symlink(os.path.join(real, ".git"), self.p("u-link", ".git"))
        self.row("u-link", "integrated")
        self.assertEqual(self.ok(self.clean()), f"kept {self.p('u-link')} (no checkout tag)")
        self.assertTrue(os.path.islink(self.p("u-link", ".git")))

    def test_a_scratch_leftover_that_cannot_be_removed_exits_1(self):
        own = self.make_scratch(self.p("s"), "test")
        rm = os.path.join(self.s.root, "bin", "rm")
        with open(rm, "w") as f:
            f.write("#!/usr/bin/env bash\nexit 1\n")
        os.chmod(rm, 0o755)
        self.addCleanup(os.remove, rm)
        self.assert_exit(self.scratch("s", "origin/main"), 1, f"could not remove {own}")
        self.assertEqual(self.cfg(own, "code-factory.project"), "test")
        self.assertEqual(self.tmp_left(), [])


STUB_PY = """import os, sys
with open({log!r}, "a") as f:
    f.write("py {name} " + " ".join(sys.argv[1:]) + "\\n")
{body}
os.execv(sys.executable, [sys.executable, {real!r}, *sys.argv[1:]])
"""
STUB_SH = """#!/usr/bin/env bash
echo "sh {name} $*" >> {log!r}
exec python3 {real!r} "$@"
"""


class CalleeTest(ScratchBase):
    """checkout.py in a plugin copy whose code-repo and graph are stubs that log their form and args."""

    def setUp(self):
        super().setUp()
        self.log = os.path.join(self.s.root, "callee-log")
        self.row("gone", "integrated")
        self.ok(self.task("gone", "origin/main"))

    def copy(self, forms, body=""):
        """forms: callee name -> py, sh, both, or none; `body` runs in the .py stubs before the exec."""
        scripts = os.path.join(self.s.root, "plugin", "scripts")
        shutil.rmtree(os.path.dirname(scripts), ignore_errors=True)
        os.makedirs(scripts)
        for name in ("checkout.py", "plugin.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        for name, form in forms.items():
            real = os.path.join(PLUGIN_ROOT, "scripts", name + ".py")
            fields = dict(log=self.log, name=name, real=real, body=body)
            if form in ("py", "both"):
                with open(os.path.join(scripts, name + ".py"), "w") as f:
                    f.write(STUB_PY.format(**fields))
            if form in ("sh", "both"):
                with open(os.path.join(scripts, name + ".sh"), "w") as f:
                    f.write(STUB_SH.format(**fields))
        if os.path.exists(self.log):
            os.remove(self.log)
        return os.path.join(scripts, "checkout.py")

    def logged(self):
        return open(self.log).read().splitlines() if os.path.exists(self.log) else []

    def test_each_callee_runs_in_the_form_script_cmd_picks_with_the_same_arguments(self):
        graph = os.path.join(self.s.project, "TASK-GRAPH.md")
        for form, ran in (("py", "py"), ("sh", "sh"), ("both", "py")):
            with self.subTest(form=form):
                self.ok(self.task("gone", "origin/main"))
                done = self.s.run(self.copy({"code-repo": form, "graph": form}), "clean", self.s.project)
                self.assertEqual(self.ok(done), f"removed {self.p('gone')}")
                self.assertEqual(self.logged(), [f"{ran} code-repo {self.s.factory}",
                                                 f"{ran} graph {graph} list branch status"])

    def test_a_missing_or_failing_callee_exits_1_removing_nothing(self):
        cases = (("code-repo missing", {"graph": "py"}, ""),
                 ("graph missing", {"code-repo": "py"}, ""),
                 ("graph fails", {"code-repo": "py", "graph": "py"},
                  "if sys.argv[1:2] != [{factory!r}]:\n    sys.exit(3)".format(factory=self.s.factory)))
        for name, forms, body in cases:
            with self.subTest(name):
                done = self.s.run(self.copy(forms, body), "clean", self.s.project)
                self.assert_exit(done, 1)
                self.assertEqual(done.stdout, "")
                for line in done.stderr.splitlines():
                    self.assertTrue(line.startswith("checkout.py: "), line)
                self.assertTrue(os.path.isdir(self.p("gone", ".git")))

    def test_a_graph_line_with_fewer_than_three_fields_adds_nothing(self):
        script = self.copy({"code-repo": "py"})
        with open(os.path.join(os.path.dirname(script), "graph.py"), "w") as f:
            f.write("import sys\nsys.stdout.write('T-1\\tshort\\nT-2\\tgone\\tintegrated\\n')\n")
        self.ok(self.task("short", "origin/main"))
        done = self.s.run(script, "clean", self.s.project)
        self.assertEqual(sorted(self.ok(done).splitlines()),
                         [f"kept {self.p('short')} (no graph row)", f"removed {self.p('gone')}"])


class SignalTest(CheckoutCase):
    """A create whose process group gets SIGTERM while git runs into the .tmp-* dir."""

    def sleeper(self, pattern, n):
        """A git wrapper whose call matching `pattern` writes its pid to a flag file and sleeps."""
        flag = os.path.join(self.s.root, f"sleeping-{n}")
        self.git_wrapper(f'case " $* " in *"{pattern}"*) echo $$ > "{flag}"; exec sleep 30;; esac')
        return flag

    @staticmethod
    def running(pid):
        try:
            with open(f"/proc/{pid}/stat") as f:
                return f.read().rsplit(") ", 1)[1][0] != "Z"
        except OSError:
            return False

    def lingers(self, pid):
        deadline = time.monotonic() + 10
        while self.running(pid) and time.monotonic() < deadline:
            time.sleep(0.05)
        return self.running(pid)

    def stop(self, proc, flag):
        """Kills the script's group, then fails if the recorded sleeper (under `timeout`, in a group of
        its own) still runs, killing it first so it never leaks."""
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait(timeout=TIMEOUT)
        if not os.path.exists(flag):
            return
        pid = int(open(flag).read())
        survived = self.lingers(pid)
        if survived:
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        self.assertFalse(survived, f"git {pid} outlived the script")

    def test_sigterm_during_the_clone_or_fetch_stops_git_and_removes_the_tmp_dir_and_any_new_parent(self):
        cases = (("task clone", ["task", self.s.project, "a/b", "origin/main"], " clone -q ", "a/b"),
                 ("task fetch", ["task", self.s.project, "c/d", "origin/main"], " fetch -q --prune origin", "c/d"),
                 ("scratch clone", ["scratch", self.s.project, "s1", "origin/main"], " clone -q ", "s1"),
                 ("scratch fetch", ["scratch", self.s.project, "s2", "origin/main"], " fetch -q --prune origin",
                  "s2"))
        for n, (name, args, pattern, target) in enumerate(cases):
            with self.subTest(name):
                flag = self.sleeper(pattern, n)
                # Not pipes: a git left running would hold them open, and a read would wait for it.
                err_path = os.path.join(self.s.root, f"stderr-{n}")
                with open(err_path, "w") as err_file:
                    proc = subprocess.Popen([sys.executable, os.path.join(PLUGIN_ROOT, SCRIPT), *args],
                                            cwd=self.s.code, env=self.s.env, stdout=subprocess.DEVNULL,
                                            stderr=err_file, start_new_session=True)
                self.addCleanup(self.stop, proc, flag)
                deadline = time.monotonic() + TIMEOUT
                while not os.path.exists(flag) and proc.poll() is None and time.monotonic() < deadline:
                    time.sleep(0.05)
                self.assertTrue(os.path.exists(flag), f"git never reached {pattern!r}")
                self.assertNotEqual(self.tmp_left(), [], "no tmp dir while git runs")
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=TIMEOUT)
                self.assertEqual(proc.returncode, 128 + signal.SIGTERM, open(err_path).read())
                self.assertFalse(self.lingers(int(open(flag).read())), "git outlived the script")
                self.assertEqual(self.tmp_left(), [])
                self.assertFalse(os.path.lexists(self.p(target)))
                self.assertFalse(os.path.lexists(self.p(target.split("/")[0])))


class MoveTest(unittest.TestCase):
    """The move into place, loaded from checkout.py as a module."""

    def setUp(self):
        spec = importlib.util.spec_from_file_location("checkout_port", os.path.join(PLUGIN_ROOT, SCRIPT))
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.dir = os.path.join(os.environ.get("TMPDIR") or "/tmp", f"move-test-{os.getpid()}")
        os.makedirs(os.path.join(self.dir, "src"))
        self.addCleanup(shutil.rmtree, self.dir)
        with open(os.path.join(self.dir, "src", "f"), "w") as f:
            f.write("f")

    def test_the_move_never_replaces_an_empty_dir_that_appeared_at_the_target(self):
        src, dst = os.path.join(self.dir, "src"), os.path.join(self.dir, "dst")
        os.mkdir(dst)
        self.mod.rename_noreplace(src, dst)
        self.assertEqual(os.listdir(dst), [])
        self.assertEqual(os.listdir(src), ["f"])
        os.rmdir(dst)
        self.mod.rename_noreplace(src, dst)
        self.assertFalse(os.path.exists(src))
        self.assertEqual(os.listdir(dst), ["f"])


if __name__ == "__main__":
    unittest.main()
