import os
import shlex
import stat

from test_merge_message import REPO, MergeMessageCase

SHA = "c" * 40


class PrCase(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/pr.sh"

    def tickets(self, *specs):
        """specs: (id, Type, title), written in graph order."""
        rows = []
        for tid, kind, title in specs:
            rel = f"tickets/{tid}.md"
            with open(os.path.join(self.s.project, rel), "w") as f:
                f.write(f"# {tid}: {title}\n\n- **Type**: {kind}\n- **Milestone**: none\n")
            rows.append((tid, "none", "", rel))
        self.graph(rows)

    def gh(self, code=0, out="https://github.com/owner/repo/pull/57", err="boom"):
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    f"[ {code} = 0 ] && echo {shlex.quote(out)} || echo {shlex.quote(err)} >&2\n"
                    f"exit {code}\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def args(self):
        return [line[:-1].split("\x1f") for line in self.gh_calls()]


class TitleTest(PrCase):
    def title(self, *ids):
        done = self.s.run(self.script, "title", self.s.project, *ids)
        return done.returncode, done.stdout.strip()

    def test_badge_per_type(self):
        self.tickets(("ENG-1", "Feature", "Add a"), ("ENG-2", "Bug", "Fix b"),
                     ("ENG-3", "Chore", "Tidy c"), ("ENG-4", "Docs", "Doc d"))
        self.assertEqual([self.title(i)[1] for i in ("ENG-1", "ENG-2", "ENG-3", "ENG-4")],
                         ["feat: Add a", "fix: Fix b", "chore: Tidy c", "docs: Doc d"])

    def test_mixed_types_take_the_highest_and_graph_order_breaks_ties(self):
        self.tickets(("ENG-1", "Chore", "first chore"), ("ENG-2", "Bug", "first bug"),
                     ("ENG-3", "Bug", "second bug"))
        self.assertEqual(self.title("ENG-3", "ENG-1", "ENG-2"), (0, "fix: first bug"))

    def test_unreadable_ticket_fails_without_gh(self):
        self.tickets(("ENG-1", "Epic", "x"))
        code, out = self.title("ENG-1")
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith("failed:"), out)
        self.assertEqual(self.title("ENG-9")[0], 1)


class CreateTest(PrCase):
    def test_create_passes_title_as_one_argument(self):
        self.tickets(("ENG-1", "Bug", "Quote `x` $HOME \"y\" it's"))
        self.gh()
        done = self.s.run(self.script, "create", REPO, self.s.project, "main", "eng-1", "ENG-1")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), "created #57 https://github.com/owner/repo/pull/57")
        call = self.args()[0]
        self.assertEqual(call[call.index("--title") + 1], "fix: Quote `x` $HOME \"y\" it's")
        self.assertEqual(call[call.index("--body") + 1], "")
        self.assertIn("--draft", call)

    def test_create_failure(self):
        self.tickets(("ENG-1", "Bug", "x"))
        self.gh(code=1)
        done = self.s.run(self.script, "create", REPO, self.s.project, "main", "eng-1", "ENG-1")
        self.assertEqual((done.returncode, done.stdout.strip()), (1, "failed: gh pr create: boom"))


class BodyTest(PrCase):
    def setUp(self):
        super().setUp()
        self.tickets(("ENG-1", "Feature", "Add a"))
        self.body = os.path.join(self.s.root, "body.md")
        with open(self.body, "w") as f:
            f.write("## Summary\nhello\n")

    def run_body(self, *ids):
        return self.s.run(self.script, "body", REPO, self.s.project, "57", self.body, SHA, *ids)

    def test_update_patches_body_and_title(self):
        self.gh()
        done = self.run_body("ENG-1")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "body #57 rewritten"))
        call = self.args()[0]
        self.assertEqual(call[:6], ["api", "--hostname", "github.com", "-X", "PATCH",
                                    "repos/owner/repo/pulls/57"])
        self.assertIn("body=@" + self.body, call)
        self.assertIn("title=feat: Add a", call)

    def test_new_task_patch_sets_body_only(self):
        self.gh()
        self.assertEqual(self.run_body().returncode, 0)
        self.assertFalse(any(a.startswith("title=") for a in self.args()[0]))

    def test_failed_patch_saves_the_body_with_its_head(self):
        self.gh(code=1)
        done = self.run_body("ENG-1")
        self.assertEqual(done.returncode, 3)
        saved = self.bodies_saved()
        self.assertEqual(len(saved), 1)
        self.assertEqual(done.stdout.strip(), f"body #57 failed: boom; saved {saved[0]}")
        with open(saved[0]) as f:
            self.assertEqual(f.read(), f"<!-- stale-body head: {SHA} -->\n## Summary\nhello\n")

    def bodies_saved(self):
        return sorted(os.path.join(self.reports, f) for f in os.listdir(self.reports)
                      if f.startswith("pr-57-stale-body-"))

    def test_bad_sha_is_a_usage_error(self):
        done = self.s.run(self.script, "body", REPO, self.s.project, "57", self.body, "abc")
        self.assertEqual(done.returncode, 2)
        self.assertEqual(self.gh_calls(), [])
