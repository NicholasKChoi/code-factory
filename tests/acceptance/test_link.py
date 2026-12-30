import json
import os
import re
import subprocess
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

LINK = os.path.join(PLUGIN_ROOT, "scripts", "link.py")
HEAD_SHA = "a" * 40
STATE_BRANCH = "code-factory-state"
GH_SHIM = """#!/usr/bin/env bash
DIR=%s
echo "$*" >> "$DIR/gh.log"
case "$*" in
  *"/pulls/9") f=$DIR/head.json ;;
  *"/statuses"*) args="$*"; id=${args##*deployments/}; id=${id%%%%/*}; f=$DIR/st-$id.json ;;
  *"/deployments?"*) f=$DIR/dep.json ;;
  *) exit 1 ;;
esac
[ -f "$f" ] && cat "$f" || exit 1
"""


class LinkCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.set_repo_md(host="github.com", repo="acme/widgets", stateBranch=STATE_BRANCH,
                         pushState="true")
        self.ghdir = os.path.join(self.s.root, "ghdata")
        os.mkdir(self.ghdir)
        with open(os.path.join(self.s.root, "bin", "gh"), "w") as f:
            f.write(GH_SHIM % self.ghdir)
        os.chmod(os.path.join(self.s.root, "bin", "gh"), 0o755)

    def set_repo_md(self, **values):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        for key, value in values.items():
            text, n = re.subn(rf"(?m)^{key}:.*$", f"{key}: {value}", text)
            self.assertEqual(n, 1, key)
        with open(path, "w") as f:
            f.write(text)

    def link(self, kind, arg, factory=None):
        done = subprocess.run(
            ["python3", LINK, kind, factory or self.s.factory, arg],
            env=self.s.env, capture_output=True, text=True, timeout=TIMEOUT,
        )
        return done

    def ok(self, kind, arg):
        done = self.link(kind, arg)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        self.assertRegex(done.stdout, r"\A[^\n]+\n\Z")
        return done.stdout[:-1]

    def no_url(self, kind, arg):
        done = self.link(kind, arg)
        self.assertEqual(done.returncode, 3, done.stdout)
        self.assertEqual(done.stdout, "")
        self.assertRegex(done.stderr, r"\Alink.py: [^\n]+\n\Z")

    def push_code(self, path, text):
        sha = self.s.commit(self.s.code, path, text, "add " + path)
        self.s.git("push", "-q", "origin", "main")
        return sha

    def push_state(self, path, text):
        sha = self.s.commit(self.s.factory, path, text, "state " + path)
        self.s.git("push", "-q", "-u", "origin", STATE_BRANCH, cwd=self.s.factory)
        return sha

    def break_origin(self, cwd):
        self.s.git("remote", "set-url", "origin", os.path.join(self.s.root, "gone.git"), cwd=cwd)


class UsageTest(LinkCase):
    def test_script_is_executable(self):
        self.assertTrue(os.access(LINK, os.X_OK))

    def test_usage_errors_exit_2(self):
        for args in ([], ["code"], ["code", self.s.factory], ["bogus", self.s.factory, "x"],
                     ["code", self.s.factory, "a", "b"],
                     ["code", os.path.join(self.s.root, "nodir"), "README.md"]):
            with self.subTest(args=args):
                done = subprocess.run(["python3", LINK, *args], env=self.s.env,
                                      capture_output=True, text=True, timeout=TIMEOUT)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertIn("usage:", done.stderr)


class PrTest(LinkCase):
    def test_pr_prints_the_pull_url_without_calling_gh(self):
        self.assertEqual(self.ok("pr", "42"), "https://github.com/acme/widgets/pull/42")
        self.assertFalse(os.path.exists(os.path.join(self.ghdir, "gh.log")))

    def test_pr_number_must_be_a_positive_integer(self):
        for bad in ("0", "-1", "abc", "1.5", "", "4 2"):
            with self.subTest(n=bad):
                self.assertEqual(self.link("pr", bad).returncode, 2)
                self.assertEqual(self.link("preview", bad).returncode, 2)


class RepoMdTest(LinkCase):
    def test_missing_or_unknown_repo_md_values_exit_3(self):
        self.push_state("notes/a.md", "a\n")
        self.push_code("README.md", "r\n")
        legs = (("pr", "7"), ("code", "README.md"), ("state", "notes/a.md"))
        for kind, arg in legs:
            self.ok(kind, arg)
        for key, value in (("host", '""'), ("repo", "''"), ("host", ""), ("host", '"github.com'),
                           ("repo", "'acme/widgets"), ("repo", "acme/widgets#x")):
            with self.subTest(key=key, value=value):
                self.set_repo_md(host="github.com", repo="acme/widgets")
                self.set_repo_md(**{key: value})
                for kind, arg in legs:
                    self.no_url(kind, arg)

    def test_missing_repo_md_and_missing_key_exit_3(self):
        os.remove(os.path.join(self.s.factory, "REPO.md"))
        self.no_url("pr", "7")
        with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
            f.write("---\nhost: github.com\n---\n")
        self.no_url("pr", "7")

    def test_quoted_and_commented_scalars_are_read(self):
        self.set_repo_md(host='"github.com"  # the host', repo="'acme/widgets' # slug")
        self.assertEqual(self.ok("pr", "7"), "https://github.com/acme/widgets/pull/7")
        self.set_repo_md(host="ghe.example.com:8443", repo="acme/widgets")
        self.assertEqual(self.ok("pr", "7"), "https://ghe.example.com:8443/acme/widgets/pull/7")


class CodeTest(LinkCase):
    def test_url_uses_the_origin_tip_not_head_or_the_branch_name(self):
        self.push_code("src/a.txt", "one\n")
        tip = self.s.git("rev-parse", "origin/main")
        self.s.commit(self.s.code, "src/local.txt", "x\n", "local only")
        self.assertNotEqual(self.s.git("rev-parse", "HEAD"), tip)
        self.assertEqual(self.ok("code", "src/a.txt"),
                         f"https://github.com/acme/widgets/blob/{tip}/src/a.txt")

    def test_fetch_brings_in_a_newer_origin_tip(self):
        self.push_code("a.txt", "one\n")
        other = os.path.join(self.s.root, "other")
        self.s.git("clone", "-q", self.s.origin, other, cwd=self.s.root)
        tip = self.s.commit(other, "b.txt", "two\n", "from another clone")
        self.s.git("push", "-q", "origin", "main", cwd=other)
        self.assertEqual(self.ok("code", "b.txt"), f"https://github.com/acme/widgets/blob/{tip}/b.txt")

    def test_paths_that_are_not_files_exit_3(self):
        self.push_code("src/a.txt", "one\n")
        self.push_code("x", "one\n")
        self.push_code("passwd", "one\n")
        for arg in ("src", "nope.txt", "src/nope.txt", "../x", "/etc/passwd"):
            with self.subTest(path=arg):
                self.no_url("code", arg)

    def test_lines_inside_the_file_print_the_suffix(self):
        self.push_code("f.txt", "a\nb\nc\n")
        for suffix in ("#L1", "#L3", "#L1-L3", "#L2-L2"):
            with self.subTest(suffix=suffix):
                self.assertTrue(self.ok("code", "f.txt" + suffix).endswith("/f.txt" + suffix))

    def test_lines_outside_the_file_exit_3(self):
        self.push_code("f.txt", "a\nb\nc\n")
        for suffix in ("#L4", "#L0", "#L1-L4", "#L3-L2", "#L0-L2", "#L99999999999999999999"):
            with self.subTest(suffix=suffix):
                self.no_url("code", "f.txt" + suffix)

    def test_line_count_follows_the_blob_views_numbering(self):
        cases = (
            ("final-newline.txt", "a\nb\n", ("#L2",), ("#L3", "#L1-L3")),
            ("no-final-newline.txt", "a\nb", ("#L2", "#L1-L2"), ("#L3",)),
            ("empty.txt", "", (), ("#L1", "#L0")),
            ("blank-line.txt", "\n", ("#L1",), ("#L2",)),
        )
        for name, text, inside, outside in cases:
            self.push_code(name, text)
        for name, text, inside, outside in cases:
            for suffix in inside:
                with self.subTest(name=name, inside=suffix):
                    self.ok("code", name + suffix)
            for suffix in outside:
                with self.subTest(name=name, outside=suffix):
                    self.no_url("code", name + suffix)

    def test_lines_come_from_the_blob_not_the_working_copy(self):
        self.push_code("f.txt", "a\n")
        with open(os.path.join(self.s.code, "f.txt"), "w") as f:
            f.write("a\nb\nc\n")
        self.no_url("code", "f.txt#L3")

    def test_space_and_hash_in_a_path_are_encoded_and_resolve(self):
        self.push_code("my dir/a#b.txt", "x\n")
        self.push_code("n#L1b.txt", "x\n")
        base = f"https://github.com/acme/widgets/blob/{self.s.git('rev-parse', 'origin/main')}/"
        self.assertEqual(self.ok("code", "my dir/a#b.txt"), base + "my%20dir/a%23b.txt")
        self.assertEqual(self.ok("code", "my dir/a#b.txt#L1"), base + "my%20dir/a%23b.txt#L1")
        self.assertEqual(self.ok("code", "n#L1b.txt"), base + "n%23L1b.txt")
        self.assertEqual(self.ok("code", "n#L1b.txt#L1"), base + "n%23L1b.txt#L1")

    def test_failed_fetch_uses_the_last_fetched_ref_or_exits_3(self):
        self.push_code("a.txt", "one\n")
        tip = self.s.git("rev-parse", "origin/main")
        self.break_origin(self.s.code)
        self.assertEqual(self.ok("code", "a.txt"), f"https://github.com/acme/widgets/blob/{tip}/a.txt")
        self.s.git("update-ref", "-d", "refs/remotes/origin/main")
        self.no_url("code", "a.txt")


class StateTest(LinkCase):
    def test_relative_and_absolute_paths_link_the_pushed_tip(self):
        tip = self.push_state("notes/a.md", "a\nb\n")
        want = f"https://github.com/acme/widgets/blob/{tip}/notes/a.md"
        self.assertEqual(self.ok("state", "notes/a.md"), want)
        self.assertEqual(self.ok("state", os.path.join(self.s.factory, "notes/a.md")), want)

    def test_absolute_path_through_a_symlink_to_the_state_dir_links(self):
        tip = self.push_state("notes/a.md", "a\n")
        link = os.path.join(self.s.root, "state-link")
        os.symlink(self.s.factory, link)
        self.assertEqual(self.ok("state", os.path.join(link, "notes/a.md")),
                         f"https://github.com/acme/widgets/blob/{tip}/notes/a.md")

    def test_state_applies_the_line_check(self):
        self.push_state("notes/a.md", "a\nb\n")
        self.ok("state", "notes/a.md#L2")
        self.ok("state", "notes/a.md#L1-L2")
        self.no_url("state", "notes/a.md#L3")
        self.no_url("state", "notes/a.md#L0")

    def test_state_exits_3_when_not_linkable(self):
        self.push_state("notes/a.md", "a\n")
        self.push_state("outside.md", "x\n")
        outside = os.path.join(os.path.dirname(self.s.factory), "outside.md")
        with open(outside, "w") as f:
            f.write("x\n")
        with open(os.path.join(self.s.factory, "notes", "local.md"), "w") as f:
            f.write("unpushed\n")
        for arg in ("notes/local.md", "notes/missing.md", "notes", "../outside.md", outside,
                    "notes/../../outside.md"):
            with self.subTest(path=arg):
                self.no_url("state", arg)

    def test_state_exits_3_for_an_unpushed_edit(self):
        self.push_state("notes/a.md", "a\n")
        self.ok("state", "notes/a.md")
        with open(os.path.join(self.s.factory, "notes", "a.md"), "w") as f:
            f.write("edited\n")
        self.no_url("state", "notes/a.md")

    def test_state_exits_3_for_a_deleted_working_copy(self):
        self.push_state("notes/a.md", "a\n")
        os.remove(os.path.join(self.s.factory, "notes", "a.md"))
        self.no_url("state", "notes/a.md")

    def test_state_exits_3_unless_push_state_is_true(self):
        self.push_state("notes/a.md", "a\n")
        for value in ("false", '""', "yes"):
            with self.subTest(pushState=value):
                self.set_repo_md(pushState=value)
                self.no_url("state", "notes/a.md")

    def test_failed_fetch_uses_the_last_fetched_state_ref_or_exits_3(self):
        tip = self.push_state("notes/a.md", "a\n")
        self.break_origin(self.s.factory)
        self.assertEqual(self.ok("state", "notes/a.md"),
                         f"https://github.com/acme/widgets/blob/{tip}/notes/a.md")
        self.s.git("update-ref", "-d", f"refs/remotes/origin/{STATE_BRANCH}", cwd=self.s.factory)
        self.no_url("state", "notes/a.md")


class PreviewTest(LinkCase):
    def stage(self, deployments, head=HEAD_SHA):
        """deployments: (id, created_at, environment, [(state, created_at, environment_url), ...])."""
        self.write("head.json", ghstub.rest_pr(sha=head, number=9))
        self.write("dep.json", [{"id": i, "created_at": at, "environment": env}
                                for i, at, env, _ in deployments])
        for i, _, _, statuses in deployments:
            self.write(f"st-{i}.json", [{"state": st, "created_at": at, "environment_url": url}
                                        for st, at, url in statuses])

    def write(self, name, data):
        with open(os.path.join(self.ghdir, name), "w") as f:
            json.dump(data, f)

    def test_newest_successful_deployment_wins_whatever_the_list_order(self):
        self.stage([
            (1, "2026-01-01T00:00:00Z", "staging", [("success", "2026-01-01T00:01:00Z", "https://old.example/")]),
            (2, "2026-01-02T00:00:00Z", "production", [("success", "2026-01-02T00:01:00Z", "https://new.example/")]),
        ])
        self.assertEqual(self.ok("preview", "9"), "https://new.example/")
        with open(os.path.join(self.ghdir, "gh.log")) as f:
            self.assertIn(f"sha={HEAD_SHA}", f.read())

    def test_preview_picks_the_newest_qualifying_deployment(self):
        old = (1, "2026-01-01T00:00:00Z", "preview", [("success", "2026-01-01T00:01:00Z", "https://old.example/")])
        rows = (
            ("a newest status that is not success skips the deployment",
             [old, (2, "2026-01-02T00:00:00Z", "preview", [
                 ("success", "2026-01-02T00:01:00Z", "https://new.example/"),
                 ("failure", "2026-01-02T00:05:00Z", ""),
             ])],
             "https://old.example/"),
            ("the newest status is chosen by time, not list position",
             [(1, "2026-01-02T00:00:00Z", "preview", [
                 ("pending", "2026-01-02T00:01:00Z", ""),
                 ("success", "2026-01-02T00:05:00Z", "https://new.example/"),
             ])],
             "https://new.example/"),
            ("the newest of three statuses wins wherever it sits in the list",
             [(1, "2026-01-02T00:00:00Z", "preview", [
                 ("pending", "2026-01-02T00:01:00Z", ""),
                 ("success", "2026-01-02T00:05:00Z", "https://new.example/"),
                 ("failure", "2026-01-02T00:03:00Z", ""),
             ])],
             "https://new.example/"),
            ("an older success with a url does not rescue a newer failure",
             [(1, "2026-01-02T00:00:00Z", "preview", [
                 ("failure", "2026-01-02T00:05:00Z", "https://failed.example/"),
                 ("success", "2026-01-02T00:01:00Z", "https://stale.example/"),
             ])],
             None),
            ("an empty environment_url skips the deployment",
             [old, (2, "2026-01-02T00:00:00Z", "preview", [("success", "2026-01-02T00:01:00Z", "")])],
             "https://old.example/"),
            ("the environment name never filters",
             [(1, "2026-01-01T00:00:00Z", "Preview", old[3]),
              (2, "2026-01-02T00:00:00Z", "production", [("success", "2026-01-02T00:01:00Z", "https://prod.example/")])],
             "https://prod.example/"),
        )
        for name, deployments, expected_url in rows:
            with self.subTest(name):
                self.stage(deployments)
                if expected_url is None:
                    self.no_url("preview", "9")
                else:
                    self.assertEqual(self.ok("preview", "9"), expected_url)

    def test_no_qualifying_deployment_exits_3(self):
        for statuses in ([("failure", "2026-01-01T00:01:00Z", "https://x.example/")],
                         [("success", "2026-01-01T00:01:00Z", "")],
                         []):
            with self.subTest(statuses=statuses):
                self.stage([(1, "2026-01-01T00:00:00Z", "preview", statuses)])
                self.no_url("preview", "9")
        self.stage([])
        self.no_url("preview", "9")

    def test_a_failed_gh_call_exits_3_even_when_an_older_deployment_qualifies(self):
        self.stage([
            (1, "2026-01-01T00:00:00Z", "preview", [("success", "2026-01-01T00:01:00Z", "https://old.example/")]),
            (2, "2026-01-02T00:00:00Z", "preview", [("success", "2026-01-02T00:01:00Z", "https://new.example/")]),
        ])
        os.remove(os.path.join(self.ghdir, "st-2.json"))
        self.no_url("preview", "9")

    def test_a_pr_that_cannot_be_read_exits_3(self):
        self.stage([(1, "2026-01-01T00:00:00Z", "preview", [("success", "2026-01-01T00:01:00Z", "https://x.example/")])])
        self.ok("preview", "9")
        os.remove(os.path.join(self.ghdir, "head.json"))
        self.no_url("preview", "9")


class AllowRuleTest(LinkCase):
    def test_allow_prints_a_rule_matching_a_link_call(self):
        done = self.s.run("scripts/allow.py", "--print", self.s.code, check=True)
        self.assertIn(f"Bash(python3 {PLUGIN_ROOT}/scripts/link.py *)", done.stdout.splitlines())


if __name__ == "__main__":
    unittest.main()
