import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, ScratchCase
from test_state_clone_migration import FakePlugin

SCRIPT = "scripts/checkout.py"
MIGRATION = "migrations/005-task-clones.sh"
SCRIPTS_DIR = os.path.join(PLUGIN_ROOT, "scripts")
CONVERT_LINE = re.compile(
    r"^(converted \S+ \S+|removed \S+"
    r"|skipped .+ \((other repo|broken worktree link|operation in progress|branch differs from path)\)"
    r"|cleanup: .+|normal-shell: .+|  .+)$")
MARKERS = (("rebase-merge", True), ("rebase-apply", True), ("MERGE_HEAD", False),
           ("CHERRY_PICK_HEAD", False), ("REVERT_HEAD", False))
CLONE_FAIL = "echo 'fatal: stub refuses clone' >&2; exit 128"
IS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0


def slurp(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


class ConvertCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.root = os.path.join(self.s.factory, "worktrees")
        self.code = self.s.code
        self.checkout_py = os.path.realpath(os.path.join(PLUGIN_ROOT, SCRIPT))
        self.rerun = f"python3 '{self.checkout_py}' convert '{self.s.factory}'"
        self.gh_log = os.path.join(self.s.root, "gh-calls")
        self.others = 0
        with open(os.path.join(self.s.root, "bin", "gh"), "w") as f:
            f.write(f'#!/usr/bin/env bash\necho "$@" >> "{self.gh_log}"\nexit 1\n')
        os.chmod(os.path.join(self.s.root, "bin", "gh"), 0o755)
        self.origin_refs = self.refs(self.s.origin)
        self.addCleanup(self.assert_no_gh_call_and_origin_untouched)

    def assert_no_gh_call_and_origin_untouched(self):
        if os.path.exists(self.gh_log):
            self.assertEqual(slurp(self.gh_log), "", "a gh call was made")
        self.assertEqual(self.refs(self.s.origin), self.origin_refs, "origin refs changed")

    def refs(self, repo, *patterns):
        return self.s.git("for-each-ref", "--format=%(refname) %(objectname)", *patterns, cwd=repo)

    def ref_names(self, repo, pattern):
        return sorted(self.s.git("for-each-ref", "--format=%(refname)", pattern, cwd=repo).split())

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def convert(self, *, env=None, factory=None):
        done = self.s.run(SCRIPT, "convert", factory or self.s.factory, env=env)
        for line in done.stdout.splitlines():
            self.assertRegex(line, CONVERT_LINE)
        self.assert_stderr_prefixed(done)
        return done

    def assert_stderr_prefixed(self, done):
        for line in done.stderr.splitlines():
            self.assertTrue(line.startswith("checkout.py: "), f"unprefixed stderr: {line!r}")

    def ok(self, done):
        self.assertEqual(done.returncode, 0, done.stderr + done.stdout)
        return done.stdout.splitlines()

    def admin_of(self, path):
        with open(os.path.join(path, ".git")) as f:
            line = f.readline().strip()
        self.assertTrue(line.startswith("gitdir: "), line)
        return line[len("gitdir: "):]

    def assert_legacy(self, path):
        self.assertTrue(os.path.isfile(os.path.join(path, ".git")), f"{path}/.git is not a file")

    def assert_clone(self, path):
        self.assertTrue(os.path.isdir(os.path.join(path, ".git")), f"{path}/.git is not a dir")

    def snapshot(self, path):
        out = {}
        for dirpath, dirs, files in os.walk(path):
            for name in dirs + files:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, path)
                if os.path.islink(full):
                    out[rel] = ("link", os.readlink(full))
                elif os.path.isdir(full):
                    out[rel] = "dir"
                else:
                    with open(full, "rb") as f:
                        out[rel] = f.read()
        return out

    def dirty(self, path, tracked="changed\n", untracked="untracked.txt"):
        with open(os.path.join(path, "README.md"), "w") as f:
            f.write(tracked)
        full = os.path.join(path, untracked)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write("u\n")

    def cfg(self, path, key, all_values=False):
        done = subprocess.run(["git", "config", "--local", "--get-all" if all_values else "--get", key],
                              cwd=path, env=self.s.env, capture_output=True, text=True)
        if done.returncode:
            return None
        return done.stdout.split("\n")[:-1] if all_values else done.stdout.strip()

    def write_stub(self, name, body):
        path = os.path.join(self.s.root, "bin", name)
        with open(path, "w") as f:
            f.write(f"#!/usr/bin/env bash\nPATH=${{PATH#*:}}\n{body}\nexec {name} \"$@\"\n")
        os.chmod(path, 0o755)

    def drop_stub(self, name):
        os.remove(os.path.join(self.s.root, "bin", name))

    def stub_git_clone_fails(self, needle=""):
        self.write_stub("git", f'if [[ " $* " == *" clone "* && " $* " == *" {needle}"* ]]; then {CLONE_FAIL}; fi')

    def origin_other_clone(self, branch):
        self.others += 1
        other = os.path.join(self.s.root, f"other-{self.others}")
        self.s.git("clone", "-q", "-b", branch, self.s.origin, other, cwd=self.s.root)
        return other

    def cleanup_line_operation(self, path):
        return (f"cleanup: {path} has a git operation in progress; finish or abort it, "
                f"then run {self.rerun}")

    def cleanup_line_differs(self, path, got, want):
        return (f"cleanup: {path} is on branch {got}, not {want}; switch it to {want} or move its "
                f"work out and delete it, then run {self.rerun}")

    def write_mounts(self, *mount_points):
        path = os.path.join(self.s.root, "mountinfo")
        with open(path, "w") as f:
            f.write("20 1 0:5 / /proc rw - proc proc rw\n")
            for mp in mount_points:
                f.write(f"100 20 0:50 / {mp.replace(' ', chr(92) + '040')} rw,relatime - tmpfs tmpfs rw\n")
        return {"CODE_FACTORY_MOUNTINFO": path}


class ConvertBranchWorktree(ConvertCase):
    def test_conversion_keeps_committed_local_only_modified_and_untracked_work(self):
        p = self.s.legacy_worktree("eng-1")
        self.s.commit(p, "a.txt", "a\n", "c1")
        self.s.commit(p, "dir/b.txt", "b\n", "local-only")
        self.dirty(p, tracked="changed\n", untracked="u/deep.txt")
        log = self.s.git("log", "--format=%H", "eng-1", cwd=p)
        admin = self.admin_of(p)
        self.assertTrue(os.path.isdir(admin))
        self.assertNotIn("eng-1", self.ref_names(self.s.origin, "refs/heads"))

        done = self.convert()

        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, f"converted {p} eng-1\n")
        self.assert_clone(p)
        self.assertEqual(self.s.git("log", "--format=%H", "eng-1", cwd=p), log)
        for rel, text in (("a.txt", "a\n"), ("dir/b.txt", "b\n"), ("README.md", "changed\n"),
                          ("u/deep.txt", "u\n")):
            with open(os.path.join(p, rel)) as f:
                self.assertEqual(f.read(), text, rel)
        self.assertEqual(self.s.git("diff", "--name-only", cwd=p), "README.md")
        self.assertEqual(self.s.git("diff", "--cached", "--name-only", cwd=p), "")
        self.assertEqual(self.s.git("ls-files", "--others", "--exclude-standard", cwd=p), "u/deep.txt")
        common = self.s.git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=p)
        self.assertEqual(os.path.realpath(common), os.path.realpath(os.path.join(p, ".git")))
        self.assertFalse(os.path.exists(admin))

    def test_clone_has_only_its_branch_no_code_repo_remote_refs_no_alternates_no_upstream(self):
        p = self.s.legacy_worktree("eng-1")
        self.s.git("branch", "only-local", "main")
        self.assertIn("refs/heads/only-local", self.ref_names(self.code, "refs/heads"))

        self.ok(self.convert())

        self.assertEqual(self.s.git("symbolic-ref", "HEAD", cwd=p), "refs/heads/eng-1")
        self.assertEqual(self.ref_names(p, "refs/heads"), ["refs/heads/eng-1"])
        remotes = self.ref_names(p, "refs/remotes/origin")
        self.assertNotIn("refs/remotes/origin/only-local", remotes)
        self.assertNotIn("refs/remotes/origin/eng-1", remotes)
        self.assertFalse(os.path.exists(os.path.join(p, ".git", "objects", "info", "alternates")))
        self.assertIsNone(self.cfg(p, "branch.eng-1.remote"))
        self.assertIsNone(self.cfg(p, "branch.eng-1.merge"))

    def test_clone_config_has_repo_task_tag_origin_url_and_full_refspec(self):
        p = self.s.legacy_worktree("eng-1")
        self.s.git("config", "user.name", "Code Local")
        self.s.git("config", "user.email", "local@example.invalid")

        self.ok(self.convert())

        self.assertEqual(self.cfg(p, "code-factory.repo"), self.code)
        self.assertEqual(self.cfg(p, "code-factory.checkout"), "task")
        self.assertIsNone(self.cfg(p, "code-factory.project"))
        self.assertEqual(self.cfg(p, "remote.origin.url"), self.s.origin)
        self.assertEqual(self.cfg(p, "remote.origin.fetch", all_values=True),
                         ["+refs/heads/*:refs/remotes/origin/*"])
        self.assertEqual(self.cfg(p, "user.name"), "Code Local")
        self.assertEqual(self.cfg(p, "user.email"), "local@example.invalid")
        located = self.s.run("scripts/locate.py", cwd=p)
        self.assertEqual(located.stdout.strip(), self.s.factory, located.stderr)

    def test_clone_config_has_no_user_identity_when_the_code_repo_has_none(self):
        p = self.s.legacy_worktree("eng-1")
        no_global = {"GIT_CONFIG_GLOBAL": os.devnull}
        done = subprocess.run(["git", "config", "--get", "user.name"], cwd=self.code,
                              env={**self.s.env, **no_global}, capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)

        self.ok(self.convert(env=no_global))

        self.assertIsNone(self.cfg(p, "user.name"))
        self.assertIsNone(self.cfg(p, "user.email"))

    def test_origin_refs_come_from_origin_including_a_branch_pushed_after_the_worktree(self):
        p = self.s.legacy_worktree("eng-1")
        other = self.origin_other_clone("main")
        self.s.git("checkout", "-q", "-b", "late", cwd=other)
        self.s.commit(other, "late.txt", "l\n", "late")
        self.s.git("push", "-q", "origin", "late", cwd=other)
        self.origin_refs = self.refs(self.s.origin)
        self.assertNotIn("refs/remotes/origin/late", self.ref_names(self.code, "refs/remotes"))

        self.ok(self.convert())

        want = self.refs(self.s.origin, "refs/heads").replace("refs/heads/", "refs/remotes/origin/")
        # git 2.48+ fetch also creates the refs/remotes/origin/HEAD symref; it names no branch.
        got = "\n".join(line for line in self.refs(p, "refs/remotes/origin").splitlines()
                        if not line.startswith("refs/remotes/origin/HEAD "))
        self.assertEqual(got, want)
        self.assertIn("refs/remotes/origin/late", want)

    def test_unreachable_origin_falls_back_to_code_repo_origin_refs_without_local_branches(self):
        p = self.s.legacy_worktree("eng-1")
        self.s.git("branch", "only-local", "main")
        self.s.git("config", "remote.origin.url", os.path.join(self.s.root, "nowhere.git"))
        code_origin = [r for r in self.ref_names(self.code, "refs/remotes/origin")
                       if not r.endswith("/HEAD")]
        self.assertEqual(code_origin, ["refs/remotes/origin/main"])

        done = self.convert()

        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, f"converted {p} eng-1\n")
        got = [r for r in self.ref_names(p, "refs/remotes/origin") if not r.endswith("/HEAD")]
        self.assertEqual(got, code_origin)

    def test_branch_with_a_marker_in_its_admin_dir_is_skipped_not_converted(self):
        for marker, is_dir in MARKERS:
            with self.subTest(marker=marker):
                p = self.s.legacy_worktree("eng-" + marker.lower().replace("_", "-"))
                admin = self.admin_of(p)
                self.make_marker(admin, marker, is_dir)
                before = self.snapshot(p)

                lines = self.ok(self.convert())

                self.assertEqual(lines, [f"skipped {p} (operation in progress)",
                                         self.cleanup_line_operation(p)])
                self.assertEqual(self.snapshot(p), before)
                self.assertTrue(os.path.exists(admin))
                self.remove_worktree_for_next_case(p, admin)

    def make_marker(self, admin, marker, is_dir):
        full = os.path.join(admin, marker)
        if is_dir:
            os.mkdir(full)
        else:
            with open(full, "w") as f:
                f.write("0" * 40 + "\n")

    def remove_worktree_for_next_case(self, p, admin):
        shutil.rmtree(p)
        shutil.rmtree(admin)


class ConvertWalk(ConvertCase):
    def test_walk_finds_nested_and_deep_worktrees_ignores_symlinks_and_tmp_and_sorts(self):
        names = ["eng-b", "debug/x1", "a/b/c", "eng-a"]
        paths = {n: self.s.legacy_worktree(n) for n in names}
        outside = os.path.join(self.s.root, "outside", "ext")
        self.s.git("worktree", "add", "-q", "-b", "ext", outside)
        os.symlink(outside, self.p("linked"))
        tmp_entry = self.p(".tmp-x")
        os.mkdir(tmp_entry)
        with open(os.path.join(tmp_entry, ".git"), "w") as f:
            f.write("gitdir: /nonexistent\n")
        for path in list(paths.values()) + [outside, tmp_entry]:
            self.assert_legacy(path)

        done = self.convert()

        order = ["a/b/c", "debug/x1", "eng-a", "eng-b"]
        self.assertEqual(self.ok(done), [f"converted {paths[n]} {n}" for n in order])
        for path in paths.values():
            self.assert_clone(path)
        self.assert_legacy(outside)
        self.assertEqual(slurp(os.path.join(tmp_entry, ".git")), "gitdir: /nonexistent\n")


class ConvertClassification(ConvertCase):
    def test_detached_worktree_is_deleted_with_its_admin_dir_whatever_it_holds(self):
        p = self.s.legacy_worktree(None)
        self.dirty(p)
        admin = self.admin_of(p)
        self.assertTrue(os.path.isdir(admin))

        done = self.convert()

        self.assertEqual(done.stdout, f"removed {p}\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse(os.path.exists(p))
        self.assertFalse(os.path.exists(admin))

    def test_worktree_of_another_repo_is_skipped_and_untouched(self):
        other = os.path.join(self.s.root, "other-repo")
        os.mkdir(other)
        self.s.git("init", "-q", "-b", "main", cwd=other)
        self.s.commit(other, "o.txt", "o\n", "o")
        p = self.p("other-wt")
        self.s.git("worktree", "add", "-q", "-b", "other-wt", p, cwd=other)
        before = self.snapshot(p)

        lines = self.ok(self.convert())

        self.assertEqual(lines[0], f"skipped {p} (other repo)")
        self.assertEqual(self.snapshot(p), before)
        self.assertTrue(os.path.isdir(self.admin_of(p)))

    def test_broken_link_is_skipped_with_cleanup_and_untouched(self):
        missing = self.s.legacy_worktree("eng-missing")
        shutil.rmtree(self.admin_of(missing))
        garbage = self.s.legacy_worktree("eng-garbage")
        with open(os.path.join(garbage, ".git"), "w") as f:
            f.write("not a gitdir line\n")
        before = {p: self.snapshot(p) for p in (missing, garbage)}

        lines = self.ok(self.convert())

        self.assertEqual([l for l in lines if l.startswith("skipped")],
                         [f"skipped {garbage} (broken worktree link)",
                          f"skipped {missing} (broken worktree link)"])
        for i, p in enumerate((garbage, missing)):
            self.assertTrue(lines[i * 2 + 1].startswith("cleanup: "), lines)
            self.assertIn(p, lines[i * 2 + 1])
            self.assertEqual(self.snapshot(p), before[p])

    def test_branch_differs_from_path_is_skipped_with_the_design_cleanup_line(self):
        p = self.s.legacy_worktree("eng-a")
        self.s.git("switch", "-q", "-c", "eng-b", cwd=p)
        self.dirty(p)
        admin = self.admin_of(p)
        before = self.snapshot(p)

        lines = self.ok(self.convert())

        self.assertEqual(lines, [f"skipped {p} (branch differs from path)",
                                 self.cleanup_line_differs(p, "eng-b", "eng-a")])
        self.assert_legacy(p)
        self.assertEqual(self.snapshot(p), before)
        self.assertTrue(os.path.isdir(admin))
        self.assertIn("refs/heads/eng-b", self.ref_names(self.code, "refs/heads"))

    def test_path_that_is_not_a_valid_branch_name_is_skipped_as_branch_differs(self):
        p = self.s.legacy_worktree("eng-a")
        bad = self.p("bad.lock")
        self.s.git("worktree", "move", p, bad)
        self.assert_legacy(bad)

        lines = self.ok(self.convert())

        self.assertEqual(lines, [f"skipped {bad} (branch differs from path)",
                                 self.cleanup_line_differs(bad, "eng-a", "bad.lock")])
        self.assert_legacy(bad)

    def test_detached_worktree_with_an_operation_marker_is_skipped_not_removed(self):
        for marker, is_dir in MARKERS:
            with self.subTest(marker=marker):
                p = self.s.legacy_worktree(None)
                admin = self.admin_of(p)
                full = os.path.join(admin, marker)
                if is_dir:
                    os.mkdir(full)
                else:
                    with open(full, "w"):
                        pass
                before = self.snapshot(p)

                lines = self.ok(self.convert())

                self.assertEqual(lines, [f"skipped {p} (operation in progress)",
                                         self.cleanup_line_operation(p)])
                self.assertEqual(self.snapshot(p), before)
                self.assertTrue(os.path.exists(admin))
                shutil.rmtree(p)
                shutil.rmtree(admin)

    def test_a_skip_does_not_stop_the_run_repeats_and_a_rerun_converts_after_the_fix(self):
        skipped = self.s.legacy_worktree("eng-a")
        self.s.git("switch", "-q", "-c", "eng-b", cwd=skipped)
        good = self.s.legacy_worktree("eng-c")
        detached = self.s.legacy_worktree(None)
        admin = self.admin_of(detached)
        os.mkdir(os.path.join(admin, "rebase-merge"))
        skip_lines = [f"skipped {skipped} (branch differs from path)",
                      self.cleanup_line_differs(skipped, "eng-b", "eng-a"),
                      f"skipped {detached} (operation in progress)",
                      self.cleanup_line_operation(detached)]

        first = self.ok(self.convert())

        self.assertEqual(first, skip_lines[:2] + [f"converted {good} eng-c"] + skip_lines[2:])
        self.assert_clone(good)
        self.assertEqual(self.ok(self.convert()), skip_lines)

        self.s.git("switch", "-q", "eng-a", cwd=skipped)
        os.rmdir(os.path.join(admin, "rebase-merge"))
        fixed = self.ok(self.convert())

        self.assertEqual(fixed, [f"converted {skipped} eng-a", f"removed {detached}"])
        self.assert_clone(skipped)
        self.assertFalse(os.path.exists(detached))

    def test_task_at_a_skipped_worktree_is_exit_5_naming_upgrade_and_convert(self):
        p = self.s.legacy_worktree("eng-a")
        self.s.git("switch", "-q", "-c", "eng-b", cwd=p)
        self.ok(self.convert())
        self.assert_legacy(p)

        done = self.s.run(SCRIPT, "task", self.s.project, "eng-a")

        self.assertEqual(done.returncode, 5, done.stderr)
        self.assertIn("/code-factory:upgrade", done.stderr)
        self.assertIn(self.rerun, done.stderr)


class ConvertSafety(ConvertCase):
    def test_leftover_tmp_dir_is_removed_and_conversion_proceeds(self):
        p = self.s.legacy_worktree("eng-1")
        leftover = os.path.join(p, ".cf-convert.abc123")
        os.makedirs(os.path.join(leftover, "clone"))
        with open(os.path.join(leftover, "junk"), "w") as f:
            f.write("x\n")

        done = self.convert()

        self.assertEqual(done.stdout, f"converted {p} eng-1\n")
        self.assertEqual(glob.glob(os.path.join(p, ".cf-convert.*")), [])

    def mount_case(self, target_branch, target_move, mounted):
        early = self.s.legacy_worktree("a-early")
        target = self.s.legacy_worktree(target_branch)
        if target_move:
            self.s.git("worktree", "move", target, self.p(target_move))
            target = self.p(target_move)
        env = self.write_mounts(os.path.join(target, ".git") if mounted else "/mnt/other")
        before = {p: self.snapshot(p) for p in (early, target)}
        return early, target, env, before

    def assert_normal_shell(self, done):
        self.assertEqual(done.returncode, 3, done.stderr)
        lines = done.stdout.splitlines()
        self.assertTrue(lines[0].startswith("normal-shell:"), lines)
        self.assertIn(f"  {self.rerun}", lines)

    def test_mount_point_with_a_space_stops_the_run_before_any_change(self):
        early, target, env, before = self.mount_case("zz-spaced", "z dir", True)

        self.assert_normal_shell(self.convert(env=env))

        for p in (early, target):
            self.assert_legacy(p)
            self.assertEqual(self.snapshot(p), before[p])

    def test_nested_mount_point_stops_the_run_before_any_change(self):
        early, target, env, before = self.mount_case("debug/deep", None, True)

        self.assert_normal_shell(self.convert(env=env))

        for p in (early, target):
            self.assertEqual(self.snapshot(p), before[p])

    def test_mount_table_without_a_legacy_git_mount_lets_conversion_proceed(self):
        early, target, env, _ = self.mount_case("debug/deep", None, False)

        lines = self.ok(self.convert(env=env))

        self.assertEqual(lines, [f"converted {early} a-early", f"converted {target} debug/deep"])

    def test_failed_tmp_clone_leaves_worktree_unchanged_and_a_rerun_converts(self):
        p = self.s.legacy_worktree("eng-1")
        self.dirty(p)
        before = self.snapshot(p)
        self.stub_git_clone_fails()

        done = self.convert()

        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(self.snapshot(p), before)
        self.assertEqual(glob.glob(os.path.join(p, ".cf-convert.*")), [])
        self.drop_stub("git")
        self.assertEqual(self.ok(self.convert()), [f"converted {p} eng-1"])

    @unittest.skipIf(IS_ROOT, "root ignores directory permissions")
    def test_uncreatable_tmp_dir_leaves_worktree_unchanged_and_a_rerun_converts(self):
        p = self.s.legacy_worktree("eng-1")
        before = self.snapshot(p)
        os.chmod(p, 0o555)
        self.addCleanup(os.chmod, p, 0o755)

        done = self.convert()

        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(self.snapshot(p), before)
        os.chmod(p, 0o755)
        self.assertEqual(self.ok(self.convert()), [f"converted {p} eng-1"])

    def test_failed_move_of_the_new_git_restores_the_original_git_file(self):
        p = self.s.legacy_worktree("eng-1")
        self.dirty(p)
        before = self.snapshot(p)
        original = slurp(os.path.join(p, ".git"))
        self.write_stub("mv", 'for a in "$@"; do [[ $a == */.git ]] && { echo "mv: stub" >&2; exit 1; }; done')

        done = self.convert()

        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(slurp(os.path.join(p, ".git")), original)
        self.assertEqual(self.snapshot(p), before)
        self.assertEqual(done.stdout, "")

    def test_earlier_conversions_stay_and_the_run_stops_at_the_first_failure(self):
        a = self.s.legacy_worktree("eng-a")
        b = self.s.legacy_worktree("eng-b")
        c = self.s.legacy_worktree("eng-c")
        before_b, before_c = self.snapshot(b), self.snapshot(c)
        self.stub_git_clone_fails("eng-b")

        done = self.convert()

        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout, f"converted {a} eng-a\n")
        self.assert_clone(a)
        self.assertEqual(self.snapshot(b), before_b)
        self.assertEqual(self.snapshot(c), before_c)

    def test_failed_admin_dir_removal_prints_cleanup_and_still_converts(self):
        p = self.s.legacy_worktree("eng-1")
        admin = os.path.realpath(self.admin_of(p))
        self.write_stub("rm", 'for a in "$@"; do [[ $a == */.git/worktrees/* ]] && exit 1; done')

        done = self.convert()

        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(),
                         [f"cleanup: rm -rf '{admin}'", f"converted {p} eng-1"])
        self.assert_clone(p)
        self.assertTrue(os.path.isdir(admin))

    def test_no_origin_remote_is_exit_1_naming_the_code_repo_and_changes_nothing(self):
        p = self.s.legacy_worktree("eng-1")
        self.dirty(p)
        before = self.snapshot(p)
        self.s.git("remote", "remove", "origin")

        done = self.convert()

        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(self.code, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.snapshot(p), before)
        self.s.git("remote", "add", "origin", self.s.origin)


class ConvertQuiet(ConvertCase):
    def test_second_run_no_worktrees_and_missing_root_print_nothing(self):
        self.assertFalse(os.path.exists(self.root))
        missing = self.convert()
        self.assertEqual((missing.returncode, missing.stdout), (0, ""))

        p = self.s.legacy_worktree("eng-1")
        self.assertEqual(self.ok(self.convert()), [f"converted {p} eng-1"])

        again = self.convert()
        self.assertEqual((again.returncode, again.stdout), (0, ""))
        self.assertIn("refs/heads/eng-1", self.ref_names(self.code, "refs/heads"))

    def test_root_with_only_clones_prints_nothing(self):
        os.makedirs(self.root)
        done = self.convert()
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_no_repo_md_is_exit_2(self):
        os.remove(os.path.join(self.s.factory, "REPO.md"))
        done = self.convert()
        self.assertEqual(done.returncode, 2)
        self.assertEqual(done.stdout, "")
        self.assertIn("REPO.md", done.stderr)

    def test_wrong_argument_count_is_exit_2_with_a_prefixed_stderr_message(self):
        for args in ((), (self.s.factory, "extra")):
            with self.subTest(args=args):
                done = self.s.run(SCRIPT, "convert", *args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertTrue(done.stderr.startswith("checkout.py: "), done.stderr)
                self.assert_stderr_prefixed(done)

    def test_converted_checkout_is_usable_by_task_and_leaves_no_admin_entries(self):
        a = self.s.legacy_worktree("eng-1")
        b = self.s.legacy_worktree(None)
        self.ok(self.convert())
        self.assertFalse(os.path.exists(b))

        done = self.s.run(SCRIPT, "task", self.s.project, "eng-1")

        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, rf"^(reused|updated) {re.escape(a)} [0-9a-f]{{40}}\n$")
        admin_root = os.path.join(self.code, ".git", "worktrees")
        self.assertEqual(os.listdir(admin_root) if os.path.isdir(admin_root) else [], [])


class MigrationFiles(unittest.TestCase):
    def read(self, *parts):
        with open(os.path.join(PLUGIN_ROOT, *parts)) as f:
            return f.read()

    def test_migration_is_required_within_its_first_five_lines(self):
        head = self.read(MIGRATION).splitlines()[:5]
        self.assertIn("# required: yes", head)

    def test_template_version_is_the_highest_migration_and_state_version_agrees(self):
        numbers = [int(os.path.basename(f)[:3]) for f in glob.glob(os.path.join(PLUGIN_ROOT, "migrations", "[0-9][0-9][0-9]-*"))]
        template = self.read("templates", "REPO.md")
        self.assertEqual(int(re.search(r"(?m)^stateVersion:\s*(\d+)", template).group(1)), max(numbers))
        self.assertGreaterEqual(max(numbers), 5)
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "REPO.md"), "w") as f:
                f.write(template)
            current = subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, "state-version.py"), tmp],
                                     capture_output=True, text=True)
            self.assertEqual(current.returncode, 0, current.stdout)
            with open(os.path.join(tmp, "REPO.md"), "w") as f:
                f.write(re.sub(r"(?m)^stateVersion:.*$", "stateVersion: 4", template))
            behind = subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, "state-version.py"), tmp],
                                    capture_output=True, text=True)
        self.assertEqual(behind.returncode, 1)
        self.assertTrue(any(l.endswith("/005-task-clones.sh required") for l in behind.stdout.splitlines()),
                        behind.stdout)

    def test_template_worktree_root_comment_says_clones_and_field_keeps_its_name(self):
        line = re.search(r"(?m)^worktreeRoot:.*$", self.read("templates", "REPO.md"))
        self.assertIsNotNone(line)
        self.assertIn("task and scratch checkouts (clones)", line.group(0))


class Migration(ConvertCase):
    def migrate(self, env=None):
        done = self.s.run(MIGRATION, self.s.factory, env=env)
        self.assert_stderr_prefixed_or_tool(done)
        return done

    def assert_stderr_prefixed_or_tool(self, done):
        self.assertNotIn("Traceback", done.stderr)

    @property
    def settings(self):
        return os.path.join(self.code, ".claude", "settings.local.json")

    def rule(self, name, base=SCRIPTS_DIR):
        return f"Bash(bash {base}/{name} *)"

    def write_settings(self, rules):
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        with open(self.settings, "w") as f:
            json.dump({"permissions": {"allow": rules}}, f)

    def allowed(self):
        with open(self.settings) as f:
            return json.load(f)["permissions"]["allow"]

    def test_migration_passes_convert_exit_code_and_output_through(self):
        p = self.s.legacy_worktree("eng-1")
        done = self.migrate()
        self.assertEqual((done.returncode, done.stdout), (0, f"converted {p} eng-1\n"))

        q = self.s.legacy_worktree("eng-2")
        done = self.migrate(env=self.write_mounts(os.path.join(q, ".git")))
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertTrue(done.stdout.startswith("normal-shell:"), done.stdout)
        self.assertIn(self.rerun, done.stdout)

        self.stub_git_clone_fails()
        done = self.migrate()
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assert_legacy(q)

    def test_opt_in_detection_one_case_per_rule_shape(self):
        old = "/old/plugin/scripts"
        cases = [
            ("graph rule at an old path", [self.rule("graph.sh", old)], True, False),
            ("lock rule at an old path", [self.rule("lock.sh", old)], True, False),
            ("graph and run rules at old paths", [self.rule("graph.sh", old), self.rule("run.sh", old)],
             True, True),
            ("no graph, lock, or run rule", ["Bash(git status)"], False, False),
            ("graph rule without the trailing star", [f"Bash(bash {old}/graph.sh)"], False, False),
        ]
        for name, rules, expect_checkout, expect_run in cases:
            with self.subTest(name):
                self.write_settings(rules)
                before = slurp(self.settings, "rb")

                done = self.migrate()

                self.assertEqual(done.returncode, 0, done.stderr)
                if not expect_checkout:
                    self.assertEqual(slurp(self.settings, "rb"), before)
                    self.assertNotIn("rule(s)", done.stdout)
                    continue
                allow = self.allowed()
                self.assertIn(f"Bash(python3 {SCRIPTS_DIR}/checkout.py *)", allow)
                self.assertIn(self.rule("graph.sh") if os.path.isfile(os.path.join(SCRIPTS_DIR, "graph.sh"))
                              else f"Bash(python3 {SCRIPTS_DIR}/graph.py *)", allow)
                self.assertEqual(f"Bash(python3 {SCRIPTS_DIR}/run-command.py *)" in allow, expect_run)
                self.assertIn("rule(s)", done.stdout)

    def test_unparsable_and_absent_settings_are_left_alone_and_nothing_is_printed(self):
        os.makedirs(os.path.dirname(self.settings), exist_ok=True)
        self.assertFalse(os.path.exists(self.settings))
        done = self.migrate()
        self.assertEqual((done.returncode, done.stdout), (0, ""))
        self.assertFalse(os.path.exists(self.settings))

        with open(self.settings, "w") as f:
            f.write("{ not json")
        done = self.migrate()
        self.assertEqual((done.returncode, done.stdout), (0, ""))
        self.assertEqual(slurp(self.settings), "{ not json")

    def test_allow_output_comes_first_and_a_second_run_adds_nothing_and_converts_nothing(self):
        self.write_settings([self.rule("graph.sh", "/old/scripts")])
        p = self.s.legacy_worktree("eng-1")

        first = self.migrate()

        lines = first.stdout.splitlines()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertRegex(lines[0], r"settings\.local\.json: added [1-9]\d* rule\(s\)$")
        self.assertIn(f"  Bash(python3 {SCRIPTS_DIR}/checkout.py *)", lines)
        self.assertEqual(lines[-1], f"converted {p} eng-1")
        before = slurp(self.settings, "rb")

        second = self.migrate()

        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertRegex(second.stdout, r"^\S*settings\.local\.json: added 0 rule\(s\)\n$")
        self.assertEqual(slurp(self.settings, "rb"), before)

    def test_checkout_rule_is_already_added_when_convert_hands_off_with_exit_3(self):
        self.write_settings([self.rule("graph.sh", "/old/scripts")])
        p = self.s.legacy_worktree("eng-1")

        done = self.migrate(env=self.write_mounts(os.path.join(p, ".git")))

        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertIn(f"Bash(python3 {SCRIPTS_DIR}/checkout.py *)", self.allowed())
        self.assert_legacy(p)

    def test_allow_failure_prints_the_cleanup_command_and_still_converts(self):
        allow_py = os.path.join(SCRIPTS_DIR, "allow.py")
        for with_run in (False, True):
            with self.subTest(with_run=with_run):
                rules = [self.rule("graph.sh", "/old/scripts")]
                if with_run:
                    rules.append(self.rule("run.sh", "/old/scripts"))
                self.write_settings(rules)
                os.makedirs(self.settings + ".tmp", exist_ok=True)
                before = slurp(self.settings, "rb")
                p = self.s.legacy_worktree("eng-run" if with_run else "eng-plain")

                done = self.migrate()

                flag = "--with-run " if with_run else ""
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(),
                                 [f"cleanup: python3 '{allow_py}' {flag}'{self.code}'",
                                  f"converted {p} {os.path.basename(p)}"])
                self.assertEqual(slurp(self.settings, "rb"), before)


class MigrationResolverTest(unittest.TestCase):
    """005 in a fake plugin copy: each callee runs as `.py` when that file exists, else as `.sh`."""

    CALLEES = ("code-repo", "allow", "checkout")

    def setUp(self):
        self.p = FakePlugin(self, os.path.basename(MIGRATION))
        self.state = os.path.join(self.p.root, "state")
        self.code = os.path.join(self.p.root, "code")
        os.makedirs(self.state)
        os.makedirs(os.path.join(self.code, ".claude"))
        with open(os.path.join(self.code, ".claude", "settings.local.json"), "w") as f:
            json.dump({"permissions": {"allow": ["Bash(bash /old/scripts/lock.sh *)",
                                                 "Bash(bash /old/scripts/run.sh *)"]}}, f)

    def stubs(self, ext, allow_code=0):
        self.p.stub("code-repo", ext, stdout=self.code + "\n")
        self.p.stub("allow", ext, code=allow_code)
        self.p.stub("checkout", ext, code=3)

    def expected(self, ext):
        root = self.p.root
        return [f"{ext} code-repo {root} {self.state}", f"{ext} allow {root} --with-run {self.code}",
                f"{ext} checkout {root} convert {self.state}"]

    def test_each_call_runs_the_form_that_exists_and_the_py_wins(self):
        for name, exts, ran in (("py only", ("py",), "py"), ("sh only", ("sh",), "sh"),
                                ("both", ("sh", "py"), "py")):
            with self.subTest(name):
                for f in os.listdir(self.p.scripts):
                    os.remove(os.path.join(self.p.scripts, f))
                if os.path.exists(self.p.log):
                    os.remove(self.p.log)
                for ext in exts:
                    self.stubs(ext)
                done = self.p.run(self.state)
                self.assertEqual((done.returncode, done.stdout), (3, ""), done.stderr)
                self.assertEqual(self.p.calls(), self.expected(ran))

    def test_a_failing_allow_py_runs_no_sh_and_its_cleanup_names_the_py(self):
        self.stubs("sh")
        self.stubs("py", allow_code=1)
        done = self.p.run(self.state)
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertEqual(done.stdout.splitlines(),
                         [f"cleanup: python3 '{self.p.scripts}/allow.py' --with-run '{self.code}'"])
        self.assertEqual(self.p.calls(), self.expected("py"))
