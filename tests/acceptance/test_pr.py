import json
import os
import shlex
import shutil
import stat
import subprocess
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT
from modelcheck import require_history
from test_merge_message import GRAPH_HEADER, REPO, MergeMessageCase

SHA = "c" * 40


def gh_call_problem(argv):
    """Why `argv` (one recorded gh call) is not one the script may make, or None."""
    if argv[:2] == ["pr", "create"]:
        return None if "--draft" in argv else "pr create without --draft"
    if argv[:1] == ["api"]:
        if any(a.endswith("/merge") for a in argv):
            return "gh api merge"
        return "POST without draft=true" if "POST" in argv and "draft=true" not in argv else None
    if argv[:2] == ["pr", "view"]:
        return None
    return "gh " + " ".join(argv[:2])


class PrCase(MergeMessageCase):
    def setUp(self):
        super().setUp()
        self.script = "scripts/pr.py"
        self.addCleanup(self.check_gh_calls)

    def check_gh_calls(self):
        problems = [gh_call_problem(call) for call in self.args()]
        self.assertEqual([p for p in problems if p], [])

    def tickets(self, *specs):
        """specs: (id, Type, title), written in graph order."""
        rows = []
        for tid, kind, title in specs:
            rel = f"tickets/{tid}.md"
            with open(os.path.join(self.s.project, rel), "w") as f:
                f.write(f"# {tid}: {title}\n\n- **Type**: {kind}\n- **Milestone**: none\n")
            rows.append((tid, "none", "", rel))
        self.graph(rows)

    def gh(self, code=0, out='{"number": 57, "html_url": "https://github.com/owner/repo/pull/57"}', err="boom"):
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    f"echo {shlex.quote(out)}\n"
                    f"[ {code} = 0 ] || echo {shlex.quote(err)} >&2\n"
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
        self.assertEqual(call, ["api", "--hostname", "github.com", "-X", "POST", "repos/owner/repo/pulls",
                                "-F", "draft=true", "-f", "title=fix: Quote `x` $HOME \"y\" it's",
                                "-f", "head=eng-1", "-f", "base=main", "-f", "body="])

    def test_create_failure(self):
        self.tickets(("ENG-1", "Bug", "x"))
        exists = "A pull request already exists for owner:eng-1."
        no_pr = "the PR may be open, but the answer names no PR"
        for case, stub, why in (
                ("a refusal with GitHub's reason",
                 {"code": 1, "err": "gh: Validation Failed (HTTP 422)", "out": json.dumps(
                     {"message": "Validation Failed", "errors": [{"code": "custom", "message": exists}, {"code": "x"}]})},
                 "gh: Validation Failed (HTTP 422); " + exists),
                ("a refusal with none", {"code": 1, "out": ""}, "boom"),
                ("not JSON", {"out": "<html>"}, no_pr), ("no number", {"out": "{}"}, no_pr)):
            with self.subTest(case=case):
                self.gh(**stub)
                done = self.s.run(self.script, "create", REPO, self.s.project, "main", "eng-1", "ENG-1")
                self.assertEqual((done.returncode, done.stdout.strip()), (1, "failed: gh api: " + why))

    def rows(self, *specs):
        """specs: (id, milestone, branch); a ticket file per id, rows written in order."""
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "w") as f:
            f.write("# Task graph\n\n" + GRAPH_HEADER)
            for tid, milestone, branch in specs:
                rel = f"tickets/{tid}.md"
                with open(os.path.join(self.s.project, rel), "w") as t:
                    t.write(f"# {tid}: t\n\n- **Type**: Bug\n")
                f.write(f"| {tid} | x | {milestone} | | commands | standard | | | {branch} | | "
                        f"in_review | 0 | | {rel} |\n")

    def create(self, base, *ids):
        return self.s.run(self.script, "create", REPO, self.s.project, base, "eng-9", *ids)

    def test_standalone_pr_on_another_rows_branch_is_refused(self):
        self.rows(("ENG-1", "none", "eng-1"), ("ENG-2", "none", "eng-2"))
        self.gh()
        done = self.create("eng-1", "ENG-2")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("eng-1", done.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_batch_with_one_standalone_id_refuses_the_stacked_base(self):
        self.rows(("ENG-1", "M1", "eng-1"), ("ENG-2", "M1", "eng-2"), ("ENG-3", "none", "eng-3"))
        self.gh()
        done = self.create("eng-1", "ENG-2", "ENG-3")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("eng-1", done.stderr)
        self.assertEqual(self.gh_calls(), [])

    def test_base_branch_and_milestone_ids_still_open(self):
        self.rows(("ENG-1", "M1", "eng-1"), ("ENG-2", "M1", "eng-2"), ("ENG-3", "none", "eng-3"))
        self.gh()
        for case, base, ids in (("standalone on the base branch", "main", ("ENG-3",)),
                                ("milestone on a dependency branch", "eng-1", ("ENG-2",))):
            with self.subTest(case=case):
                done = self.create(base, *ids)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("base=" + base, self.args()[-1])
        self.assertEqual(len(self.args()), 2)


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

    def counter_copy(self, code, out):
        """Runs a copy of pr.py beside a recording `next.py` stub (no `next.sh`) that exits `code` and prints
        `out`; returns the file the stub appends its argv to, one JSON list per call."""
        scripts = os.path.join(self.s.root, "scripts-copy")
        os.makedirs(scripts, exist_ok=True)
        self.script = shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", "pr.py"), scripts)
        for name in ("mdtable.py", "plugin.py", "ghapi.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), scripts)
        record = os.path.join(self.s.root, "counter-calls")
        with open(os.path.join(scripts, "next.py"), "w") as f:
            f.write("import json, sys\n"
                    f"with open({record!r}, 'a') as f:\n"
                    "    f.write(json.dumps(sys.argv[1:]) + '\\n')\n"
                    f"if {out!r}:\n    print({out!r})\n"
                    f"sys.exit({code})\n")
        return record

    def test_the_stale_body_path_is_next_py_called_with_the_report_arguments(self):
        self.gh(code=1)
        path = os.path.join(self.reports, "pr-57-stale-body-1.md")
        record = self.counter_copy(0, path)
        done = self.run_body("ENG-1")
        self.assertEqual((done.returncode, done.stdout.strip()), (3, f"body #57 failed: boom; saved {path}"))
        with open(record) as f:
            self.assertEqual([json.loads(line) for line in f], [[self.s.project, "report", "pr-57", "stale-body"]])
        with open(path) as f:
            self.assertEqual(f.read(), f"<!-- stale-body head: {SHA} -->\n## Summary\nhello\n")

    def test_an_unsaved_body_names_next_py_and_its_exit(self):
        self.gh(code=1)
        for code, out in [(5, ""), (0, "")]:
            with self.subTest(code=code):
                self.counter_copy(code, out)
                done = self.run_body("ENG-1")
                self.assertEqual((done.returncode, done.stdout.strip()),
                                 (4, f"body #57 failed: boom; unsaved (next.py exit {code})"))
                self.assertEqual(self.bodies_saved(), [])

    def bodies_saved(self):
        return sorted(os.path.join(self.reports, f) for f in os.listdir(self.reports)
                      if f.startswith("pr-57-stale-body-"))

    def test_bad_sha_is_a_usage_error(self):
        done = self.s.run(self.script, "body", REPO, self.s.project, "57", self.body, "abc")
        self.assertEqual(done.returncode, 2)
        self.assertEqual(self.gh_calls(), [])


MARKER = "code-factory:stack"
FOOTER = f"<!-- {MARKER} -->\n---\nStack: #1, #2\n"
TEXT = "## Summary\nhello\n\n## Merge risk\nlow\n\n## Review focus\nthe splice\n\n"


class FooterTest(PrCase):
    def setUp(self):
        super().setUp()
        self.footer = os.path.join(self.s.root, "footer.md")
        self.write_footer(FOOTER)
        self.sent = os.path.join(self.s.root, "sent.md")

    def write_footer(self, text):
        with open(self.footer, "w") as f:
            f.write(text)

    def gh_pr(self, body, view_code=0, patch_code=0):
        """Fake gh: a read prints the PR with this body; a PATCH copies the -F body=@file it got."""
        bin_gh = os.path.join(self.s.root, "bin", "gh")
        stored = os.path.join(self.s.root, "stored.md")
        with open(stored, "w") as f:
            json.dump(ghstub.rest_pr(body=body, number=57), f)
        with open(bin_gh, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    "if [[ \"$*\" != *PATCH* ]]; then\n"
                    f"  [ {view_code} = 0 ] || {{ echo 'view boom' >&2; exit {view_code}; }}\n"
                    f"  cat {shlex.quote(stored)}; exit 0\n"
                    "fi\n"
                    "for a in \"$@\"; do case $a in body=@*) "
                    f"cp \"${{a#body=@}}\" {shlex.quote(self.sent)};; esac; done\n"
                    f"[ {patch_code} = 0 ] || {{ echo 'patch boom' >&2; exit {patch_code}; }}\n")
        os.chmod(bin_gh, os.stat(bin_gh).st_mode | stat.S_IXUSR)

    def footer_run(self, marker=MARKER):
        return self.s.run(self.script, "footer", REPO, "57", marker, self.footer)

    def sent_body(self):
        with open(self.sent) as f:
            return f.read()

    def patches(self):
        return [c for c in self.args() if "PATCH" in c]

    def test_keeps_the_text_above_the_marker_and_replaces_the_block(self):
        self.gh_pr(TEXT + f"<!-- {MARKER} -->\nStack: #9\n")
        done = self.footer_run()
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "footer #57 rewritten"))
        self.assertEqual(self.sent_body(), TEXT + FOOTER)
        call = self.patches()[0]
        self.assertEqual(call[:6], ["api", "--hostname", "github.com", "-X", "PATCH",
                                    "repos/owner/repo/pulls/57"])
        self.assertEqual(self.args()[0], ["api", "--hostname", "github.com", "repos/owner/repo/pulls/57"])

    def test_splice_cases(self):
        plain = "cf.*[stack]"
        rows = (
            ("no marker appends", MARKER, FOOTER, TEXT, TEXT + FOOTER),
            ("marker twice replaces from the first", MARKER, FOOTER,
             TEXT + f"<!-- {MARKER} -->\nold\n<!-- {MARKER} -->\nolder\n", TEXT + FOOTER),
            ("marker is plain text", plain, f"<!-- {plain} -->\nnew\n",
             f"keep\n<!-- cfX stack -->\nnot ours\n<!-- {plain} -->\nold\n",
             f"keep\n<!-- cfX stack -->\nnot ours\n<!-- {plain} -->\nnew\n"),
        )
        for case, marker, footer, body, expected in rows:
            with self.subTest(case=case):
                self.write_footer(footer)
                self.gh_pr(body)
                self.assertEqual(self.footer_run(marker).returncode, 0)
                self.assertEqual(self.sent_body(), expected)

    def test_failed_read_sends_no_patch(self):
        self.gh_pr(TEXT, view_code=1)
        done = self.footer_run()
        self.assertEqual(self.patches(), [])
        self.assertEqual((done.returncode, done.stdout.strip()), (1, "failed: gh api pulls/57: view boom"))

    def test_empty_body_read_sends_the_footer_alone(self):
        self.gh_pr("")
        done = self.footer_run()
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(len(self.patches()), 1)
        self.assertEqual(self.sent_body(), FOOTER)

    def test_failed_patch_is_reported(self):
        self.gh_pr(TEXT, patch_code=1)
        done = self.footer_run()
        self.assertEqual((done.returncode, done.stdout.strip()), (1, "failed: gh api: patch boom"))

    def test_bad_footer_file_is_a_usage_error_without_gh(self):
        self.gh_pr(TEXT)
        for text in ("", "no marker here\n", f"<!-- {MARKER}x -->\n"):
            with self.subTest(text=text):
                self.write_footer(text)
                self.assertEqual(self.footer_run().returncode, 2)
        os.remove(self.footer)
        self.assertEqual(self.footer_run().returncode, 2)
        self.assertEqual(self.gh_calls(), [])

    def test_argument_errors_are_usage_errors_without_gh(self):
        self.gh_pr(TEXT)
        self.write_footer(FOOTER + "<!--  -->\n")
        rows = (
            ("non-numeric pr", ("footer", REPO, "x7", MARKER, self.footer)),
            ("zero pr", ("footer", REPO, "0", MARKER, self.footer)),
            ("empty marker", ("footer", REPO, "57", "", self.footer)),
            ("missing footer argument", ("footer", REPO, "57", MARKER)),
        )
        for case, argv in rows:
            with self.subTest(case=case):
                self.assertEqual(self.s.run(self.script, *argv).returncode, 2)
        self.assertEqual(self.gh_calls(), [])

    def test_non_ascii_text_above_the_marker_is_kept_byte_for_byte(self):
        text = "## Résumé\n日本語 ☃ — ok\r\nline two\n\n"
        self.gh_pr(text + f"<!-- {MARKER} -->\nStack: #9\n")
        self.assertEqual(self.footer_run().returncode, 0)
        with open(self.sent, "rb") as f:
            self.assertEqual(f.read(), (text + FOOTER).encode())


class BaseTest(PrCase):
    def gh_base(self, current="eng-1-parent", view_code=0, patch_code=0):
        shown = json.dumps(dict(ghstub.rest_pr(number=57), base={"ref": current}))
        bin_gh = os.path.join(self.s.root, "bin", "gh")
        with open(bin_gh, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\x1f' \"$@\" >> {shlex.quote(self.calls)}; echo >> {shlex.quote(self.calls)}\n"
                    "if [[ \"$*\" != *PATCH* ]]; then\n"
                    f"  [ {view_code} = 0 ] || {{ echo 'view boom' >&2; exit {view_code}; }}\n"
                    f"  printf '%s' {shlex.quote(shown)}; exit 0\n"
                    "fi\n"
                    f"[ {patch_code} = 0 ] || {{ echo 'patch boom' >&2; exit {patch_code}; }}\n")
        os.chmod(bin_gh, os.stat(bin_gh).st_mode | stat.S_IXUSR)

    def base_run(self, *argv):
        done = self.s.run(self.script, "base", *argv)
        return done.returncode, done.stdout.strip()

    def patches(self):
        return [c for c in self.args() if "PATCH" in c]

    def test_retargets_a_pr_whose_base_is_the_merged_branch(self):
        self.gh_base()
        self.assertEqual(self.base_run(REPO, "57", "main"), (0, "base #57 set to main"))
        self.assertEqual(self.args()[0], ["api", "--hostname", "github.com", "repos/owner/repo/pulls/57"])
        self.assertEqual(self.patches(), [["api", "--hostname", "github.com", "-X", "PATCH",
                                           "repos/owner/repo/pulls/57", "-f", "base=main"]])

    def test_a_pr_already_on_the_target_sends_no_patch(self):
        self.gh_base(current="main")
        self.assertEqual(self.base_run(REPO, "57", "main"), (0, "base #57 unchanged"))
        self.assertEqual(self.patches(), [])

    def test_failed_read_sends_no_patch(self):
        self.gh_base(view_code=1)
        self.assertEqual(self.base_run(REPO, "57", "main"), (1, "failed: gh api pulls/57: view boom"))
        self.assertEqual(self.patches(), [])

    def test_failed_patch_is_reported(self):
        self.gh_base(patch_code=1)
        self.assertEqual(self.base_run(REPO, "57", "main"), (1, "failed: gh api: patch boom"))

    def test_usage_errors_make_no_gh_call(self):
        self.gh_base()
        rows = (
            ("non-numeric pr", (REPO, "x7", "main")),
            ("zero pr", (REPO, "0", "main")),
            ("branch starting with a dash", (REPO, "57", "-main")),
            ("branch git rejects", (REPO, "57", "a..b")),
            ("empty branch", (REPO, "57", "")),
            ("too few arguments", (REPO, "57")),
            ("too many arguments", (REPO, "57", "main", "extra")),
        )
        for case, argv in rows:
            with self.subTest(case=case):
                self.assertEqual(self.base_run(*argv)[0], 2)
        self.assertEqual(self.gh_calls(), [])

    def test_a_branch_with_shell_characters_is_one_argument(self):
        self.gh_base()
        branch = "feat/$(x);`y`&z'q'#1"
        self.assertEqual(self.base_run(REPO, "57", branch)[0], 0)
        self.assertEqual(self.patches()[0][-2:], ["-f", f"base={branch}"])


class GhCallRuleTest(unittest.TestCase):
    def test_only_draft_creates_views_and_api_calls_pass(self):
        rows = (
            (["pr", "create", "--repo", REPO, "--draft"], None),
            (["pr", "create", "--repo", REPO], "pr create without --draft"),
            (["pr", "view", "57"], None),
            (["api", "--hostname", "github.com"], None),
            (["api", "-X", "POST", "repos/owner/repo/pulls", "-F", "draft=true"], None),
            (["api", "-X", "POST", "repos/owner/repo/pulls"], "POST without draft=true"),
            (["api", "-X", "PUT", "repos/owner/repo/pulls/57/merge"], "gh api merge"),
            (["pr", "ready", "57"], "gh pr ready"),
            (["pr", "merge", "57"], "gh pr merge"),
            (["issue", "list"], "gh issue list"),
        )
        for argv, problem in rows:
            with self.subTest(argv=argv):
                self.assertEqual(gh_call_problem(argv), problem)


class PortTest(PrCase):
    def test_the_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "pr.sh")))

    def test_usage_errors_name_pr_py(self):
        done = self.s.run(self.script, "base", REPO, "x7", "main")
        self.assertEqual(done.returncode, 2)
        lines = done.stderr.splitlines()
        self.assertEqual(lines[0], "pr.py: pr is not a number: x7")
        self.assertEqual(lines[1], "usage: pr.py title <project-dir> <id>...")
        self.assertEqual(self.gh_calls(), [])

    def test_the_model_origin_has_the_sh_and_no_next_sh(self):
        with open(os.path.join(PLUGIN_ROOT, "tests", "acceptance", "models", "pr.json")) as f:
            commit = json.load(f)["origin"]["commit"]
        require_history(self, PLUGIN_ROOT, commit)

        def git(*args):
            return subprocess.run(["git", "-C", PLUGIN_ROOT, *args], capture_output=True, text=True,
                                  timeout=TIMEOUT)
        self.assertEqual(git("merge-base", "--is-ancestor", commit, "HEAD").returncode, 0,
                         "origin.commit is not an ancestor of HEAD")
        self.assertEqual(git("cat-file", "-e", commit + ":scripts/pr.sh").returncode, 0)
        self.assertNotEqual(git("cat-file", "-e", commit + ":scripts/next.sh").returncode, 0,
                            "origin.commit predates the next port")
