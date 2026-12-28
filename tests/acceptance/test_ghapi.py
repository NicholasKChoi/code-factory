import os
import sys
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
            "labels": [{"name": "x"}], "mergeStateStatus": "BEHIND"})
        self.assertEqual(ghstub.calls(self.bin), [["api", "--hostname", "github.com", "repos/owner/repo/pulls/7"]])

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


if __name__ == "__main__":
    unittest.main()
