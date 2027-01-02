import json
import os
import sys
import time
import unittest
from unittest import mock

from fixture import PLUGIN_ROOT, ScratchCase
import ghstub

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import ghapi  # noqa: E402

REPO = "github.com/owner/repo"


def pr(n, state="OPEN", merge="CLEAN", **extra):
    return dict(number=n, state=state, isDraft=True, mergedAt="2026-12-20T00:00:00Z" if state == "MERGED" else None,
                headRefName="b%d" % n, baseRefName="main", mergeStateStatus=merge, **extra)


class GhapiTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        ghstub.install(self.bin)
        patch = mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"]})
        patch.start()
        self.addCleanup(patch.stop)

    def paths(self):
        return [c[-1] for c in ghstub.calls(self.bin)]

    def test_view_maps_every_field(self):
        ghstub.answer(self.bin, [pr(7, merge="BEHIND", headRefOid="a" * 40, title="T", labels=[{"name": "x"}])])
        self.assertEqual(ghapi.view_pr(REPO, "7"), {
            "number": 7, "state": "OPEN", "isDraft": True, "mergedAt": None, "headRefName": "b7",
            "headRefOid": "a" * 40, "baseRefName": "main", "title": "T", "body": "",
            "labels": [{"name": "x"}], "author": {"login": ""}, "mergeStateStatus": "BEHIND"})
        self.assertEqual(ghstub.calls(self.bin), [["api", "--hostname", "github.com", "repos/owner/repo/pulls/7"]])

    def test_login_is_the_signed_in_user_of_the_repos_host(self):
        path = os.path.join(self.bin, "gh")
        for body, want in (('{"login": "octocat"}', "octocat"), ("[]", None), ("{}", None), ('{"login": ""}', None)):
            with self.subTest(body):
                with open(path, "w") as f:
                    f.write("#!/bin/sh\n[ \"$*\" = 'api --hostname github.com user' ] && echo '%s'\n" % body)
                if want:
                    self.assertEqual(ghapi.login(REPO), want)
                else:
                    with self.assertRaisesRegex(ghapi.GhError, "gh api user output has no login"):
                        ghapi.login(REPO)

    def test_open_issues_leave_out_pull_requests_and_read_every_page(self):
        path = os.path.join(self.bin, "gh")
        first = [{"number": n, **({"pull_request": {}} if n % 2 else {})} for n in range(200, 100, -1)]
        for page, rows in ((1, first), (2, [{"number": 9}])):
            with open(os.path.join(self.bin, "page%d" % page), "w") as f:
                json.dump(rows, f)
        with open(path, "w") as f:
            f.write('#!/bin/sh\nfor a; do :; done\ncat "%s/page${a##*=}"\n' % self.bin)
        self.assertEqual(ghapi.list_open_issues(REPO), [*range(200, 100, -2), 9])
        with open(os.path.join(self.bin, "page1"), "w") as f:
            f.write('[{"id": 1}]')
        with self.assertRaisesRegex(ghapi.GhError, "is not an issue list"):
            ghapi.list_open_issues(REPO)

    def test_state_is_the_same_in_a_view_and_a_list(self):
        ghstub.answer(self.bin, [pr(1), pr(2, "CLOSED"), pr(3, "MERGED")])
        want = ["OPEN", "CLOSED", "MERGED"]
        self.assertEqual([p["state"] for p in ghapi.list_prs(REPO, "all", 100)], want)
        self.assertEqual([ghapi.view_pr(REPO, n)["state"] for n in (1, 2, 3)], want)

    def test_an_uncomputed_merge_state_is_unknown_and_a_list_has_none(self):
        raw = {"number": 7, "state": "open", "draft": False, "merged_at": None, "head": {"ref": "b", "sha": "a"},
               "base": {"ref": "main"}, "title": "t", "body": None, "labels": [], "mergeable_state": None}
        with mock.patch.object(ghapi, "get", return_value=raw):
            self.assertEqual(ghapi.view_pr(REPO, 7)["mergeStateStatus"], "UNKNOWN")
        with mock.patch.object(ghapi, "get", return_value=[raw]):
            self.assertNotIn("mergeStateStatus", ghapi.list_prs(REPO, "open", 1)[0])

    def test_a_list_pages_until_a_short_page_or_the_limit(self):
        for total, limit, got, pages in ((250, 1000, 250, 3), (100, 1000, 100, 2), (250, 100, 100, 1),
                                         (250, 150, 150, 2), (0, 100, 0, 1)):
            with self.subTest(total=total, limit=limit):
                self.setUp()
                ghstub.answer(self.bin, [pr(n) for n in range(total, 0, -1)])
                listed = ghapi.list_prs(REPO, "open", limit)
                self.assertEqual([p["number"] for p in listed], list(range(total, total - got, -1)))
                self.assertEqual(len(self.paths()), pages)

    def test_a_base_keeps_only_prs_into_that_branch(self):
        listed = [pr(3), pr(2), pr(1)]
        listed[1]["baseRefName"] = "a/b&c"
        ghstub.answer(self.bin, listed)
        self.assertEqual([p["number"] for p in ghapi.list_prs(REPO, "open", 100, base="a/b&c")], [2])
        self.assertEqual(self.paths(), ["repos/owner/repo/pulls?state=open&base=a%2Fb%26c&per_page=100&page=1"])

    def test_no_host_uses_the_default_host(self):
        ghstub.answer(self.bin, [pr(7)])
        ghapi.view_pr("owner/repo", 7)
        self.assertEqual(ghstub.calls(self.bin), [["api", "repos/owner/repo/pulls/7"]])

    def test_unusable_answers_raise(self):
        cases = {
            "non-zero exit": ([], {7: [1, "boom"]}, 1),
            "not UTF-8": ("\udce9", {7: [0, "\udce9"]}, 0),
            "not JSON": ("<html>", {7: [0, "<html>"]}, 0),
            "wrong shape": ({"message": "x"}, {7: [0, {"message": "x"}]}, 0),
        }
        for name, (listed, views, code) in cases.items():
            with self.subTest(name):
                ghstub.answer(self.bin, listed, views, code)
                with self.assertRaises(ghapi.GhError):
                    ghapi.view_pr(REPO, 7)
                with self.assertRaises(ghapi.GhError):
                    ghapi.list_prs(REPO, "all", 100)
        with mock.patch.dict(os.environ, {"PATH": "/nonexistent"}), self.assertRaises(ghapi.GhError):
            ghapi.view_pr(REPO, 7)

    def test_bad_arguments_raise_before_any_call(self):
        for call in (lambda: ghapi.view_pr("repo", 7), lambda: ghapi.view_pr("a//b", 7),
                     lambda: ghapi.list_prs(REPO, "merged", 1)):
            with self.assertRaises(ValueError):
                call()
        self.assertEqual(ghstub.calls(self.bin), [])


class ListFilesTest(unittest.TestCase):
    def files(self, answer):
        self.paths = []

        def get(repo, path, deadline=None):
            self.paths.append(path)
            page = int(path.rsplit("page=", 1)[1])
            return answer[100 * (page - 1):100 * page] if isinstance(answer, list) else answer

        with mock.patch.object(ghapi, "get", get):
            return ghapi.list_files(REPO, 7)

    def test_every_page_is_read_and_a_rename_counts_by_its_new_path(self):
        names = ["f%d" % i for i in range(100)] + ["new"]
        self.assertEqual(self.files([{"filename": n, "previous_filename": "old"} for n in names]), names)
        self.assertEqual(self.paths, ["pulls/7/files?per_page=100&page=1", "pulls/7/files?per_page=100&page=2"])

    def test_an_answer_in_another_form_is_an_error(self):
        for answer in ({"message": "x"}, ["f"], [{"path": "f"}]):
            with self.subTest(answer), self.assertRaises(ghapi.GhError):
                self.files(answer)


class PagesTest(ScratchCase):
    def test_every_object_on_every_page_is_read(self):
        bin_dir = os.path.join(self.s.root, "bin")
        comments = [ghstub.rest_comment(i) for i in range(150)]
        ghstub.stub_trust(bin_dir, comments={5: comments})
        with mock.patch.dict(os.environ, {"PATH": bin_dir + os.pathsep + os.environ["PATH"]}):
            self.assertEqual(ghapi.pages(REPO, "issues/5/comments"), comments)
        self.assertEqual([c[-1] for c in ghstub.calls(bin_dir)],
                         ["repos/owner/repo/issues/5/comments?per_page=100&page=%d" % n for n in (1, 2)])

    def test_an_answer_that_is_not_a_list_of_objects_is_an_error(self):
        for answer in ({"comments": []}, [{"id": 1}, "two"], "x"):
            with self.subTest(answer), mock.patch.object(ghapi, "get", return_value=answer):
                with self.assertRaisesRegex(ghapi.GhError, "has no object list"):
                    ghapi.pages(REPO, "issues/5/comments")


class ListChecksTest(unittest.TestCase):
    """The answers are GitHub's own shapes; `get` is replaced, so the paths and the paging are seen."""
    SHA = "a" * 40

    def checks(self, runs=(), statuses=(), workflows=()):
        answers = {"check-runs": ("check_runs", list(runs)), "status": ("statuses", list(statuses)),
                   "runs": ("workflow_runs", list(workflows))}
        self.paths = []

        def get(repo, path, deadline=None):
            self.paths.append(path)
            key, items = answers[path.split("?")[0].rsplit("/", 1)[1]]
            page = int(path.rsplit("page=", 1)[1])
            return {key: items[100 * (page - 1):100 * page]}

        with mock.patch.object(ghapi, "get", get):
            return [(c["name"], c["workflow"], c["bucket"]) for c in ghapi.list_checks(REPO, self.SHA)]

    def run_of(self, name="ci", conclusion="success", started="2026-12-01T00:00:00Z", suite=1, app="github-actions",
               status="completed", ident=1):
        return {"id": ident, "name": name, "status": status, "conclusion": conclusion, "started_at": started,
                "check_suite": {"id": suite}, "app": {"slug": app}}

    def test_buckets(self):
        ends = {"success": "pass", "failure": "fail", "timed_out": "fail", "action_required": "fail",
                "cancelled": "cancel", "skipped": "skipping", "neutral": "skipping", "stale": "pending"}
        self.assertEqual(self.checks([self.run_of(e, e, app="x") for e in ends]), [(e, "", b) for e, b in ends.items()])
        for status in ("queued", "in_progress", "waiting", "requested", "pending"):
            self.assertEqual(self.checks([self.run_of(status=status, conclusion=None, app="x")]), [("ci", "", "pending")])

    def test_each_check_has_the_page_github_links_it_to(self):
        runs = {"check_runs": [dict(self.run_of(app="x"), details_url="https://x/1"), self.run_of("bare", app="x")]}
        statuses = {"statuses": [{"context": "s", "state": "success", "target_url": None}]}
        with mock.patch.object(ghapi, "get", lambda repo, path, deadline=None: runs if "check-runs" in path else statuses):
            self.assertEqual([c["url"] for c in ghapi.list_checks(REPO, self.SHA)], ["https://x/1", "", ""])

    def test_commit_statuses_count_as_checks(self):
        states = {"success": "pass", "failure": "fail", "error": "fail", "pending": "pending"}
        self.assertEqual(self.checks(statuses=[{"context": s, "state": s} for s in states]),
                         [(s, "", b) for s, b in states.items()])

    def test_only_the_newest_run_of_one_name_workflow_and_event_counts(self):
        flows = [{"check_suite_id": s, "name": "CI", "event": e} for s, e in ((1, "push"), (2, "push"), (3, "pull_request"))]
        old = self.run_of(conclusion="failure", suite=1)
        new = self.run_of(started="2026-12-01T01:00:00Z", suite=2, ident=2)
        queued = self.run_of(status="queued", conclusion=None, started=None, suite=2, ident=3)
        other = self.run_of(conclusion="cancelled", suite=3, ident=4)
        self.assertEqual(self.checks([new, old], workflows=flows), [("ci", "CI", "pass")])
        self.assertEqual(self.checks([queued, new], workflows=flows), [("ci", "CI", "pending")])
        self.assertEqual(sorted(self.checks([new, other], workflows=flows)), [("ci", "CI", "cancel"), ("ci", "CI", "pass")])

    def test_every_page_is_read_and_workflows_only_for_github_actions(self):
        runs = [self.run_of("r%d" % i, app="vercel") for i in range(100)] + [self.run_of("last", "failure", app="vercel")]
        self.assertEqual(self.checks(runs)[-1], ("last", "", "fail"))
        at = "commits/%s/" % self.SHA
        self.assertEqual(self.paths, [at + "check-runs?per_page=100&page=1", at + "check-runs?per_page=100&page=2",
                                      at + "status?per_page=100&page=1"])

    def test_an_answer_in_another_form_is_an_error(self):
        for name, runs in (("no name", [{"id": 1}]), ("not an object", ["ci"])):
            with self.subTest(name), self.assertRaises(ghapi.GhError):
                self.checks(runs)


class DeadlineTest(ScratchCase):
    def test_no_call_starts_after_the_deadline_and_none_runs_past_it(self):
        bin_dir = os.path.join(self.s.root, "bin")
        path = os.path.join(bin_dir, "gh")
        with open(path, "w") as f:
            f.write("#!/bin/sh\necho x >> \"$(dirname \"$0\")/calls\"\nexec sleep 30\n")
        os.chmod(path, 0o755)
        with mock.patch.dict(os.environ, {"PATH": bin_dir + os.pathsep + os.environ["PATH"]}):
            with self.assertRaisesRegex(ghapi.GhError, "deadline passed"):
                ghapi.get(REPO, "pulls/1", time.monotonic() - 1)
            self.assertFalse(os.path.exists(os.path.join(bin_dir, "calls")))
            start = time.monotonic()
            with self.assertRaises(ghapi.GhError):
                ghapi.get(REPO, "pulls/1", start + 1)
            self.assertLess(time.monotonic() - start, 5)
            self.assertTrue(os.path.exists(os.path.join(bin_dir, "calls")))


if __name__ == "__main__":
    unittest.main()
