import json
import os
import re
import sys
import time
import unittest
from unittest import mock

import ghstub
from fixture import PLUGIN_ROOT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import ghapi  # noqa: E402
import trust  # noqa: E402

REPO = "github.com/owner/name"
PERMISSION = "repos/owner/name/collaborators/%s/permission"


class TrustCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.bin = os.path.join(self.s.root, "bin")
        patch = mock.patch.dict(os.environ, {"PATH": self.bin + os.pathsep + os.environ["PATH"]})
        patch.start()
        self.addCleanup(patch.stop)

    def stub(self, **answers):
        ghstub.stub_trust(self.bin, **answers)
        calls = os.path.join(self.bin, "gh-calls")
        if os.path.exists(calls):
            os.remove(calls)

    def paths(self):
        return [c[-1] for c in ghstub.calls(self.bin)]


class TrustedTest(TrustCase):
    def test_each_rule_decides_and_only_members_and_collaborators_are_looked_up(self):
        issue, comment = ghstub.rest_issue, ghstub.rest_comment
        no_user = {k: v for k, v in issue(1).items() if k != "user"}
        no_tag = {k: v for k, v in issue(1, "m").items() if k != "author_association"}
        rows = (
            ("no user", no_user, False, []),
            ("empty login", issue(1, "", "OWNER"), False, []),
            ("a bot", comment(1, "app[bot]", "NONE", "Bot"), True, []),
            ("the owner", issue(1, "m", "OWNER"), True, []),
            ("a member who can write", issue(1, "m", "MEMBER"), True, [PERMISSION % "m"]),
            ("a collaborator who is admin", comment(1, "a", "COLLABORATOR"), True, [PERMISSION % "a"]),
            ("a member who can read", issue(1, "r", "MEMBER"), False, [PERMISSION % "r"]),
            ("a collaborator with none", comment(1, "n", "COLLABORATOR"), False, [PERMISSION % "n"]),
            ("a contributor", issue(1, "m", "CONTRIBUTOR"), False, []),
            ("a first-time contributor", issue(1, "m", "FIRST_TIME_CONTRIBUTOR"), False, []),
            ("no association", issue(1, "m", "NONE"), False, []),
            ("a missing association", no_tag, False, []),
            ("an unknown association", comment(1, "m", "WRITER"), False, []),
        )
        for name, obj, want, calls in rows:
            with self.subTest(name):
                self.stub(permissions={"m": "write", "a": "admin", "r": "read", "n": "none", "app[bot]": "write",
                                       "": "write"})
                self.assertEqual(trust.Trust(REPO).trusted(obj), want)
                self.assertEqual(self.paths(), calls)

    def test_a_failed_or_formless_lookup_is_untrusted_counted_and_never_retried(self):
        for name, answer in (("gh fails", [1, "HTTP 403: Forbidden"]), ("no permission", [0, {"role_name": "write"}]),
                             ("not a string", [0, {"permission": ["write"]}]), ("not an object", [0, ["write"]])):
            with self.subTest(name):
                self.stub(permissions={"m": answer})
                gate = trust.Trust(REPO)
                self.assertEqual(gate.failed, 0)
                self.assertFalse(gate.trusted(ghstub.rest_issue(1, "m", "MEMBER")))
                self.assertEqual(gate.failed, 1)
                self.assertFalse(gate.trusted(ghstub.rest_issue(2, "m", "COLLABORATOR")))
                self.assertEqual((gate.failed, self.paths()), (1, [PERMISSION % "m"]))

    def test_a_passed_deadline_is_untrusted_and_not_an_exception(self):
        self.stub(permissions={"m": "write"})
        self.assertTrue(trust.Trust(REPO, time.monotonic() + 60).trusted(ghstub.rest_issue(1, "m", "MEMBER")))
        gate = trust.Trust(REPO, time.monotonic() - 1)
        self.assertFalse(gate.trusted(ghstub.rest_issue(1, "m", "MEMBER")))
        self.assertEqual(gate.failed, 1)

    def test_one_lookup_per_login_per_object(self):
        self.stub(permissions={"m": "write", "k": "read"})
        gate = trust.Trust(REPO)
        for n, login, want in ((1, "m", True), (2, "m", True), (3, "k", False), (4, "m", True)):
            self.assertEqual(gate.trusted(ghstub.rest_issue(n, login, "MEMBER")), want)
        self.assertEqual(self.paths(), [PERMISSION % "m", PERMISSION % "k"])
        trust.Trust(REPO).trusted(ghstub.rest_issue(5, "m", "MEMBER"))
        self.assertEqual(self.paths(), [PERMISSION % "m", PERMISSION % "k", PERMISSION % "m"])

    def test_a_malformed_repo_is_refused(self):
        for repo in ("owner/name", "github.com/owner/", "a/b/c/d"):
            with self.subTest(repo), self.assertRaises(ValueError):
                trust.Trust(repo)


class OpenTrustedIssuesTest(TrustCase):
    def test_trusted_issues_keep_the_listing_order_and_the_rest_are_counted(self):
        listed = [ghstub.rest_issue(9), ghstub.rest_issue(8, "x", "NONE"), ghstub.rest_issue(7, "r", "MEMBER"),
                  ghstub.rest_issue(6, "m", "MEMBER"), ghstub.rest_issue(5, "app[bot]", "NONE", "Bot"),
                  {"number": 4, "pull_request": {}, **ghstub.author()}]
        self.stub(issues=listed, permissions={"m": "write", "r": "read"})
        kept, left_out = trust.open_trusted_issues(REPO)
        self.assertEqual(([i["number"] for i in kept], left_out), ([9, 6, 5], 2))
        self.assertEqual(kept[0], listed[0])

    def test_a_failing_listing_raises(self):
        self.stub(issues=[ghstub.rest_issue(9)], code=1)
        with self.assertRaises(ghapi.GhError):
            trust.open_trusted_issues(REPO)


class CommandTest(TrustCase):
    def trust(self, *args):
        done = self.s.run("scripts/trust.py", *args)
        return done.returncode, done.stdout.strip(), done.stderr

    def test_issue_prints_an_open_issue_by_a_trusted_author(self):
        self.stub(views={5: ghstub.rest_issue(5, "m", "MEMBER", title="It breaks", body=None,
                                              labels=[{"name": "bug"}, {"name": "ui"}])},
                  permissions={"m": "write"})
        code, out, _ = self.trust("issue", self.s.factory, "5")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"number": 5, "title": "It breaks", "labels": ["bug", "ui"], "body": "",
                                           "state": "open"})

    def test_issue_refuses_an_untrusted_author_and_what_is_not_open(self):
        untrusted = "untrusted: #5 opened by someone without write access"
        for name, issue, want in (("no write access", ghstub.rest_issue(5, "x", "NONE"), untrusted),
                                  ("a member who can read", ghstub.rest_issue(5, "r", "MEMBER"), untrusted),
                                  ("a pull request", ghstub.rest_issue(5, pull_request={}), "not open: #5"),
                                  ("a closed issue", ghstub.rest_issue(5, state="closed"), "not open: #5")):
            with self.subTest(name):
                self.stub(views={5: issue}, permissions={"r": "read"})
                self.assertEqual(self.trust("issue", self.s.factory, "5")[:2], (3, want))

    def test_issue_exits_1_when_gh_or_repo_md_fails(self):
        self.stub(views={5: [1, "HTTP 404: Not Found"]})
        code, out, err = self.trust("issue", self.s.factory, "5")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("HTTP 404", err)
        self.stub(views={5: ghstub.rest_issue(5)})
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^repo:.*$", 'repo: ""', text))
        code, out, err = self.trust("issue", self.s.factory, "5")
        self.assertEqual((code, out, self.paths()), (1, "", []))
        self.assertIn("REPO.md", err)

    def test_check_applies_the_rules(self):
        self.stub(permissions={"m": "write", "r": "read", "f": [1, "HTTP 502"]})
        for args, want in ((("owner", "OWNER"), (0, "trusted")), (("x", "NONE"), (3, "untrusted")),
                           (("m", "MEMBER"), (0, "trusted")), (("r", "COLLABORATOR"), (3, "untrusted")),
                           (("f", "MEMBER"), (3, "untrusted")), (("app", "NONE", "Bot"), (0, "trusted")),
                           (("m", "MEMBER", "User"), (0, "trusted"))):
            with self.subTest(args):
                self.assertEqual(self.trust("check", REPO, *args)[:2], want)

    def test_usage(self):
        for args in ((), ("issue", self.s.factory), ("issue", self.s.factory, "0"), ("issue", self.s.factory, "x"),
                     ("bogus", self.s.factory, "5"), ("check", REPO, "m"), ("check", "owner/name", "m", "MEMBER"),
                     ("check", REPO, "m", "MEMBER", "User", "more")):
            with self.subTest(args):
                self.stub(views={5: ghstub.rest_issue(5)})
                code, out, err = self.trust(*args)
                self.assertEqual((code, out, self.paths()), (2, "", []))
                self.assertIn("usage:", err)


if __name__ == "__main__":
    unittest.main()
