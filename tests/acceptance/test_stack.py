import json
import os
import stat
import unittest

import ghstub
from fixture import ScratchCase

REPO, SHA, MARKER = "github.com/owner/repo", "c" * 40, "cf-stack"
STACK_GH = """#!/usr/bin/env python3
import json, sys
path = %r
argv = sys.argv[1:]
with open(path) as f:
    d = json.load(f)
d["calls"].append(argv)
n = next(a for a in argv if "/pulls/" in a).rsplit("/", 1)[1]
sets = dict(a.split("=", 1) for a in argv if a.startswith(("base=", "body=@")))
code = 0
if "PATCH" not in argv:
    code = n in d["unreadable"]
    print(json.dumps(d["prs"].get(n)))
elif n + " " + "".join(sets) in d["refused"]:
    code = 1
elif "base" in sets:
    d["prs"][n]["base"]["ref"] = sets["base"]
else:
    with open(sets["body"][1:]) as f:
        d["prs"][n]["body"] = f.read()
with open(path, "w") as f:
    json.dump(d, f)
if code:
    sys.exit("boom")
"""


class StackTest(ScratchCase):
    """#2 eng-2, #3 eng-3 and #4 eng-4, whose lowest is still based on the merged eng-1."""

    def setUp(self):
        super().setUp()
        self.github = os.path.join(self.s.root, "github.json")
        self.project_md(f"---\nslug: x\nstackMarker: {MARKER}   # a comment\n---\n")
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write(STACK_GH % self.github)
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)
        self.answers()

    def project_md(self, text):
        with open(os.path.join(self.s.project, "PROJECT.md"), "w") as f:
            f.write(text)

    def answers(self, unreadable=(), refused=(), **over):
        prs = {str(n): dict(ghstub.rest_pr(number=n, body=f"body {n}\n\n<!-- {MARKER} -->\nold\n"),
                            head={"ref": f"eng-{n}", "sha": SHA}, base={"ref": f"eng-{n - 1}"}, **over) for n in (2, 3, 4)}
        with open(self.github, "w") as f:
            json.dump({"prs": prs, "calls": [], "unreadable": list(unreadable), "refused": list(refused)}, f)

    def now(self):
        with open(self.github) as f:
            return json.load(f)

    def stack(self, *prs):
        done = self.s.run("scripts/stack.py", REPO, self.s.project, "main", *(prs or ("2", "3", "4")))
        return done.returncode, done.stdout.splitlines()

    def patches(self):
        return [c for c in self.now()["calls"] if "PATCH" in c]

    def test_every_base_and_footer_is_repaired(self):
        self.assertEqual(self.stack(), (0, ["base #2 set to main", "footer #2 rewritten", "base #3 unchanged",
                                           "footer #3 rewritten", "base #4 unchanged", "footer #4 rewritten"]))
        prs = self.now()["prs"]
        self.assertEqual([prs[n]["base"]["ref"] for n in "234"], ["main", "eng-2", "eng-3"])
        self.assertEqual(prs["3"]["body"], f"body 3\n\n<!-- {MARKER} -->\n### Stack\n\nMerge bottom-up (this PR marked "
                                           "`->`):\n\n- #2\n- -> #3\n- #4\n")
        self.assertIn("\n- -> #2\n- #3\n- #4\n", prs["2"]["body"])

    def test_a_failed_update_is_named_and_the_rest_go_on(self):
        self.answers(refused=("2 base", "3 body"))
        self.assertEqual(self.stack(), (1, ["failed: #2 base: gh api: boom", "footer #2 rewritten", "base #3 unchanged",
                                           "failed: #3 footer: gh api: boom", "base #4 unchanged", "footer #4 rewritten"]))

    def test_nothing_changes_unless_the_whole_stack_is_known(self):
        self.answers(unreadable=("4",))
        code, out = self.stack()
        self.assertEqual((code, len(out), self.patches()), (1, 1, []))
        self.assertTrue(out[0].startswith("failed: gh api pulls/4"))
        self.answers(state="closed")
        self.assertEqual((self.stack(), self.patches()), ((1, ["failed: #2 is CLOSED"]), []))
        self.answers()
        self.project_md("---\nslug: x\n---\n")
        self.assertEqual((self.stack(), self.patches()), ((1, ["failed: PROJECT.md has no stackMarker"]), []))
        os.remove(os.path.join(self.s.project, "PROJECT.md"))
        code, out = self.stack()
        self.assertEqual((code, self.now()["calls"]), (1, []))
        self.assertTrue(out[0].startswith("failed: cannot read PROJECT.md"))

    def test_usage_errors_make_no_gh_call(self):
        for args in ((REPO, self.s.project, "main"), (REPO, self.s.project, "main", "x"),
                     (REPO, self.s.project, "main", "2", "2"), (REPO, self.s.project, "-x", "2"),
                     (REPO, self.s.project + "-none", "main", "2")):
            with self.subTest(args=args):
                self.assertEqual(self.s.run("scripts/stack.py", *args).returncode, 2)
        self.assertEqual(self.now()["calls"], [])


if __name__ == "__main__":
    unittest.main()
