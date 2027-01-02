import ast
import json
import os
import re
import shutil
import subprocess
import unittest

import ghstub
from fixture import PLUGIN_ROOT, ScratchCase

SCANNERS = ("docs", "standalone", "milestone")


class DiscoveryTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.state_file = os.path.join(self.s.factory, "discovery.json")

    def set_interval(self, **intervals):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        for scanner, value in intervals.items():
            text, n = re.subn(rf'(?m)^(  {scanner}:)\s*\S+', rf'\1 "{value}"', text, count=1)
            self.assertEqual(n, 1, scanner)
        with open(path, "w") as f:
            f.write(text)

    def only(self, *scanners):
        self.set_interval(**{name: "" for name in SCANNERS if name not in scanners})

    def due(self):
        done = self.s.run("scripts/discovery.py", "due", self.s.factory)
        return done.returncode, done.stdout.split()

    def record(self, *args):
        return self.s.run("scripts/discovery.py", "record", self.s.factory, *args)

    def read_state(self):
        with open(self.state_file) as f:
            return json.load(f)

    def backdate(self, scanner, seconds=2 * 86400):
        state = self.read_state()
        state[scanner]["at"] -= seconds
        with open(self.state_file, "w") as f:
            json.dump(state, f)

    def test_every_scanner_is_due_without_state(self):
        self.assertFalse(os.path.exists(self.state_file))
        self.assertEqual(self.due(), (0, list(SCANNERS)))

    def test_empty_interval_is_never_due(self):
        for scanner in SCANNERS:
            with self.subTest(scanner):
                self.set_interval(**{name: "" if name == scanner else "24h" for name in SCANNERS})
                code, printed = self.due()
                self.assertEqual(code, 0)
                self.assertEqual(printed, [o for o in SCANNERS if o != scanner])

    def test_all_intervals_empty_exits_1(self):
        self.only()
        self.assertEqual(self.due(), (1, []))

    def test_interval_not_yet_passed_is_not_due_until_backdated(self):
        self.only("milestone")
        self.assertEqual(self.due(), (0, ["milestone"]))
        self.assertEqual(self.record("milestone").returncode, 0)
        self.assertEqual(self.due(), (1, []))
        self.backdate("milestone", 8 * 86400)
        self.assertEqual(self.due(), (0, ["milestone"]))

    def test_docs_waits_for_the_base_to_advance(self):
        self.only("docs")
        self.assertEqual(self.record("docs").returncode, 0)
        recorded = self.read_state()["docs"]["sha"]
        self.assertEqual(recorded, self.s.git("rev-parse", "origin/main"))
        self.backdate("docs")
        self.assertEqual(self.due(), (1, []))

        pusher = os.path.join(self.s.root, "pusher")
        self.s.git("clone", "-q", self.s.origin, pusher, cwd=self.s.root)
        advanced = self.s.commit(pusher, "docs.txt", "more\n", "advance")
        self.s.git("push", "-q", "origin", "main", cwd=pusher)
        self.assertNotEqual(advanced, recorded)
        self.assertEqual(self.due(), (0, ["docs"]))

    def advance_origin(self, name):
        pusher = os.path.join(self.s.root, "pusher")
        if not os.path.isdir(pusher):
            self.s.git("clone", "-q", self.s.origin, pusher, cwd=self.s.root)
        sha = self.s.commit(pusher, f"{name}.txt", f"{name}\n", name)
        self.s.git("push", "-q", "origin", "main", cwd=pusher)
        return sha

    def maintenance_children(self, trace):
        with open(trace) as f:
            events = [json.loads(line) for line in f if line.strip()]
        return [e["argv"] for e in events
                if e.get("event") == "child_start" and "maintenance" in e.get("argv", [])]

    def test_due_fetches_without_starting_auto_maintenance(self):
        trace = os.path.join(self.s.root, "trace2.json")
        env = {"GIT_TRACE2_EVENT": trace}

        first = self.advance_origin("first")
        done = self.s.run("scripts/discovery.py", "due", self.s.factory, env=env)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(self.s.git("rev-parse", "origin/main"), first)
        self.assertTrue(os.path.exists(trace), "trace2 recorded nothing, so the check observes nothing")
        self.assertEqual(self.maintenance_children(trace), [])

        os.remove(trace)
        second = self.advance_origin("second")
        self.assertNotEqual(second, first)
        merged = dict(self.s.env, **env)
        subprocess.run(["git", "fetch", "-q", "origin", "main"], cwd=self.s.code, env=merged,
                       check=True, capture_output=True)
        self.assertEqual(self.s.git("rev-parse", "origin/main"), second)
        self.assertNotEqual(self.maintenance_children(trace), [],
                            "a plain fetch must start auto maintenance for this test to mean anything")

    def test_standalone_is_due_early_for_a_newer_issue(self):
        self.only("standalone")
        self.assertEqual(self.record("standalone", "issue=5").returncode, 0)
        self.assertEqual(self.due(), (1, []))
        ghstub.stub_issues(self.s, 7)
        self.assertEqual(self.due(), (0, ["standalone"]))

    def test_only_standalone_is_due_early_for_a_newer_issue(self):
        ghstub.stub_issues(self.s, 7)
        pusher = os.path.join(self.s.root, "pusher")
        self.s.git("clone", "-q", self.s.origin, pusher, cwd=self.s.root)
        for scanner, early in (("milestone", False), ("docs", False), ("standalone", True)):
            with self.subTest(scanner):
                self.set_interval(**{name: "24h" if name == scanner else "" for name in SCANNERS})
                self.assertEqual(self.record(scanner, "issue=5").returncode, 0)
                if scanner == "docs":
                    recorded = self.read_state()["docs"]["sha"]
                    advanced = self.s.commit(pusher, "docs.txt", "more\n", "advance")
                    self.s.git("push", "-q", "origin", "main", cwd=pusher)
                    self.assertNotEqual(advanced, recorded)
                self.assertEqual(self.due(), (0, [scanner]) if early else (1, []))

    def test_standalone_not_early_for_an_older_issue_or_failing_gh(self):
        self.only("standalone")
        self.assertEqual(self.record("standalone", "issue=5").returncode, 0)
        ghstub.stub_issues(self.s, 7)
        self.assertEqual(self.due(), (0, ["standalone"]))
        for name, stub in (("only a newer PR", {"numbers": [3], "prs": [9]}),
                           ("older issue", {"numbers": [3]}),
                           ("issue at the mark", {"numbers": [5]}),
                           ("gh fails", {"numbers": [7], "code": 1})):
            with self.subTest(name):
                ghstub.stub_issues(self.s, *stub.pop("numbers"), **stub)
                self.assertEqual(self.due(), (1, []))

    def stub_authors(self, **numbers):
        """Lists open issue n as opened by `numbers[n]`: the owner, a member who can `write` or `read`, or
        `NONE`."""
        rows = [ghstub.rest_issue(int(n[1:]), who, "NONE" if who == "NONE" else "MEMBER" if who in ("write", "read")
                                  else "OWNER") for n, who in numbers.items()]
        ghstub.stub_trust(os.path.join(self.s.root, "bin"), issues=rows, permissions={"write": "write", "read": "read"})

    def test_standalone_is_due_early_only_for_a_trusted_newer_issue(self):
        self.only("standalone")
        self.assertEqual(self.record("standalone", "issue=5").returncode, 0)
        for name, numbers, early in (("no write access", {"n7": "NONE", "n3": "owner"}, False),
                                     ("a member who can read", {"n8": "read"}, False),
                                     ("a member who can write", {"n8": "write", "n9": "NONE"}, True),
                                     ("the owner", {"n6": "owner"}, True)):
            with self.subTest(name):
                self.stub_authors(**numbers)
                self.assertEqual(self.due(), (0, ["standalone"]) if early else (1, []))

    def test_uncovered_lists_only_trusted_issues_and_counts_the_others_on_stderr(self):
        line = "discovery.py uncovered: 3 issues by authors without write access left out"
        self.stub_authors(n12="owner", n13="NONE", n14="read", n15="write", n2="NONE")
        self.write_state_file("BACKLOG.md", "- see #13\n")
        done = self.uncovered("3")
        self.assertEqual((done.returncode, done.stdout.split()), (0, ["12", "15"]))
        self.assertEqual(done.stderr.splitlines(), [line])
        self.stub_authors(n12="owner", n15="write")
        done = self.uncovered("3")
        self.assertEqual((done.returncode, done.stdout.split(), done.stderr), (0, ["12", "15"], ""))

    def uncovered(self, *args):
        return self.s.run("scripts/discovery.py", "uncovered", self.s.factory, *args)

    def write_state_file(self, rel, text):
        path = os.path.join(self.s.factory, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def test_uncovered_lists_open_issues_no_state_file_names(self):
        ghstub.stub_issues(self.s, 12, 3, 7, 40, 41, 5)
        self.write_state_file("BACKLOG.md", "# Backlog\n\n- (standalone chore) fix it (GitHub issue #3)\n")
        self.write_state_file("projects/p/tickets/P-001-x.md", "Source: GitHub issue #7\n")
        self.write_state_file("projects/p/QUESTIONS.md", "Q1 asks about #40.\n")
        done = self.uncovered()
        self.assertEqual((done.returncode, done.stdout.split()), (0, ["5", "12", "41"]))

    def test_uncovered_leaves_out_pull_requests(self):
        ghstub.stub_issues(self.s, 4, prs=(5, 6))
        self.assertEqual(self.uncovered().stdout.split(), ["4"])

    def test_uncovered_without_a_repo_in_repo_md_fails(self):
        ghstub.stub_issues(self.s, 4)
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^repo:.*$", 'repo: ""', text))
        done = self.uncovered()
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("REPO.md has no host or repo", done.stderr)

    def test_uncovered_does_not_match_longer_numbers_or_ids(self):
        ghstub.stub_issues(self.s, 4, 41, 9)
        self.write_state_file("BACKLOG.md", "- see #410 and ENG#41, Q#9, issue4\n")
        done = self.uncovered()
        self.assertEqual(done.stdout.split(), ["4", "9", "41"])

    def test_uncovered_respects_the_above_argument(self):
        ghstub.stub_issues(self.s, 2, 5, 9)
        done = self.uncovered("5")
        self.assertEqual((done.returncode, done.stdout.split()), (0, ["9"]))

    def test_uncovered_ignores_reports_and_other_files(self):
        ghstub.stub_issues(self.s, 6)
        self.write_state_file("discovery/standalone-2026-01-01-1.md", "Issue #6 reported\n")
        self.write_state_file("projects/p/reports/run-1.md", "#6\n")
        self.assertEqual(self.uncovered().stdout.split(), ["6"])

    def test_uncovered_fails_when_gh_fails(self):
        ghstub.stub_issues(self.s, 6, code=1)
        done = self.uncovered()
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("gh failed", done.stderr)

    def test_uncovered_rejects_a_bad_above(self):
        ghstub.stub_issues(self.s, 6)
        self.assertNotEqual(self.uncovered("x").returncode, 0)

    def test_record_stamps_at_and_sha_and_merges_marks(self):
        self.assertEqual(self.record("standalone", "issue=5", "note=a=b").returncode, 0)
        entry = self.read_state()["standalone"]
        self.assertEqual(entry["sha"], self.s.git("rev-parse", "origin/main"))
        self.assertGreater(entry["at"], 0)
        self.assertEqual(entry["marks"], {"issue": "5", "note": "a=b"})
        self.assertEqual(self.record("standalone", "issue=9").returncode, 0)
        self.assertEqual(self.read_state()["standalone"]["marks"], {"issue": "9", "note": "a=b"})
        self.assertNotIn("docs", self.read_state())

    def fetch_origin(self):
        self.s.git("fetch", "-q", "origin", "main")

    def test_docs_recorded_at_a_scanned_sha_is_due_once_the_base_moved_past_it(self):
        self.only("docs")
        scanned = self.s.git("rev-parse", "origin/main")
        self.advance_origin("during-scan")
        self.fetch_origin()
        self.assertNotEqual(self.s.git("rev-parse", "origin/main"), scanned)
        self.assertEqual(self.record("docs", "--sha", scanned).returncode, 0)
        self.assertEqual(self.read_state()["docs"]["sha"], scanned)
        self.backdate("docs")
        self.assertEqual(self.due(), (0, ["docs"]))

    def test_record_sha_stores_the_full_commit_sha_of_an_abbreviation_or_ref_name(self):
        head = self.s.git("rev-parse", "origin/main")
        for name, rev in (("abbreviation", head[:10]), ("ref name", "origin/main")):
            with self.subTest(name):
                self.assertEqual(self.record("standalone", "--sha", rev).returncode, 0)
                self.assertEqual(self.read_state()["standalone"]["sha"], head)

    def test_record_sha_with_marks_stores_both(self):
        head = self.s.git("rev-parse", "origin/main")
        self.advance_origin("later")
        self.fetch_origin()
        self.assertEqual(self.record("standalone", "--sha", head, "issue=5").returncode, 0)
        entry = self.read_state()["standalone"]
        self.assertEqual(entry["sha"], head)
        self.assertEqual(entry["marks"], {"issue": "5"})

    def test_record_sha_that_is_no_commit_changes_nothing(self):
        self.assertEqual(self.record("docs", "issue=1").returncode, 0)
        before = self.read_state()
        tree = self.s.git("rev-parse", "origin/main^{tree}")
        for name, args in (("unknown name", ("--sha", "no-such-ref", "issue=2")),
                           ("a tree", ("--sha", tree, "issue=2"))):
            with self.subTest(name):
                self.assertNotEqual(self.record("docs", *args).returncode, 0)
                self.assertEqual(self.read_state(), before)

    def test_base_prints_the_unfetched_local_ref_that_record_stamps(self):
        local = self.s.git("rev-parse", "origin/main")
        self.advance_origin("unfetched")
        done = self.s.run("scripts/discovery.py", "base", self.s.factory)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, local))
        self.assertEqual(self.s.git("rev-parse", "origin/main"), local)
        self.assertEqual(self.record("docs").returncode, 0)
        self.assertEqual(self.read_state()["docs"]["sha"], local)

    def test_record_rejects_bad_input_without_writing_state(self):
        for name, args in (("unknown scanner", ("bogus",)),
                           ("mark without =", ("docs", "issue"))):
            with self.subTest(name):
                self.assertNotEqual(self.record(*args).returncode, 0)
                self.assertFalse(os.path.exists(self.state_file))

    def plugin_dir(self, *names):
        scripts = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(scripts)
        for name in names:
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        return os.path.join(scripts, "discovery.py")

    def test_it_runs_without_the_exec_bit_from_a_plugin_dir_holding_code_repo_through_the_resolver(self):
        script = self.plugin_dir("discovery.py", "ghapi.py", "plugin.py", "code-repo.py", "trust.py", "link.py")
        self.assertFalse(os.access(script, os.X_OK))
        done = self.s.run(script, "due", self.s.factory)
        self.assertEqual((done.returncode, done.stdout.split()), (0, list(SCANNERS)))

    def test_it_exits_2_naming_code_repo_when_the_plugin_dir_lacks_it(self):
        script = self.plugin_dir("discovery.py", "ghapi.py", "plugin.py", "trust.py", "link.py")
        done = self.s.run(script, "due", self.s.factory)
        self.assertEqual((done.returncode, done.stdout), (2, ""))
        self.assertIn("code-repo", done.stderr)

    def test_it_exits_with_the_code_repo_exit_code_when_that_fails(self):
        outside = os.path.join(self.s.root, "outside")
        os.mkdir(outside)
        done = self.s.run("scripts/discovery.py", "base", outside, env={"GIT_CEILING_DIRECTORIES": self.s.root})
        self.assertEqual((done.returncode, done.stdout), (128, ""))
        self.assertIn("fatal:", done.stderr)

    def test_the_script_starts_with_a_python_shebang_and_a_docstring_that_names_only_the_py(self):
        with open(os.path.join(PLUGIN_ROOT, "scripts", "discovery.py")) as f:
            text = f.read()
        self.assertEqual(text.splitlines()[0], "#!/usr/bin/env python3")
        doc = ast.get_docstring(ast.parse(text))
        self.assertIn("discovery.py due <state dir>", doc)
        self.assertNotIn(".sh", doc)


if __name__ == "__main__":
    unittest.main()
