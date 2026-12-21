import os
import subprocess
import importlib.util
import sys

from fixture import PLUGIN_ROOT, ScratchCase
from test_ticket_lint_invariants import TICKET

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ticket-lint.py")
FLAGS = ["--graph", "--invariants", "--repo-md"]
FENCES = ("```", "~~~")
RW = "## Rework {n} - 2026-01-0{n} (review)\n\n- [ ] a.py:1 - fix\n"


def load_lint():
    spec = importlib.util.spec_from_file_location("ticket_lint", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class LintArgsCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets)
        self.ok = self.write("T-001-title.md", TICKET.format(inv="none", scope="- `x.py`: edit"))
        self.missing = os.path.join(self.tickets, "absent.md")

    def write(self, name, text, mode="w"):
        path = os.path.join(self.tickets, name)
        with open(path, mode) as f:
            f.write(text)
        return path

    def lint(self, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.s.root,
                              capture_output=True, text=True, timeout=60)

    def assert_rejected(self, done, name):
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(len(done.stderr.strip().splitlines()), 1, done.stderr)
        self.assertIn(name, done.stderr)

    def test_missing_ticket_path(self):
        self.assert_rejected(self.lint(self.missing), self.missing)

    def test_missing_flag_file(self):
        for flag in FLAGS:
            with self.subTest(flag=flag):
                self.assert_rejected(self.lint(flag, self.missing, self.ok), self.missing)

    def test_flag_without_value(self):
        for flag in FLAGS + ["--spec"]:
            with self.subTest(flag=flag):
                self.assert_rejected(self.lint(self.ok, flag), flag)
        self.assert_rejected(self.lint(self.ok, "--spec", "repo"), "--spec")

    def test_one_bad_argument_lints_nothing(self):
        bad = self.write("T-002-bad.md", "no sections\n")
        self.assert_rejected(self.lint(bad, self.missing), self.missing)

    def test_non_utf8_ticket(self):
        bad = self.write("T-003-bin.md", b"\xff\xfe\x00bad", mode="wb")
        self.assert_rejected(self.lint(bad), bad)

    def test_valid_inputs_keep_their_results(self):
        self.assertEqual(self.lint(self.ok).returncode, 0)
        self.assertEqual(self.lint(self.tickets).returncode, 0)
        plain = self.write("notes.md", "just text\n")
        done = self.lint(plain)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn(": section:", done.stdout)


class FencedHeadingCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.lint_mod = load_lint()
        self.tickets = os.path.join(self.s.project, "tickets")
        os.makedirs(self.tickets)

    def lint(self, text):
        path = os.path.join(self.tickets, "T-001-title.md")
        with open(path, "w") as f:
            f.write(text)
        done = subprocess.run([sys.executable, SCRIPT, path], cwd=self.s.root,
                              capture_output=True, text=True, timeout=60)
        return done.returncode, done.stdout

    def ticket(self, scope="- `x.py`: edit", context="c", tail=""):
        return (TICKET.format(inv="none", scope=scope).replace("\nc\n", f"\n{context}\n", 1)
                + "\n" + tail)

    def test_fenced_rework_heading_is_not_a_history_section(self):
        for fence in FENCES:
            quoted = f"{fence}\n## Rework 9 - 2026-01-09 (review)\n{fence}\n"
            real = RW.format(n=1) + "\n" + RW.format(n=2)
            for where, text in (
                    ("context", self.ticket(context=quoted, tail=real)),
                    ("scope", self.ticket(scope=f"- `x.py`: edit\n{quoted}", tail=real)),
                    ("after", self.ticket(tail=real + "\n" + quoted))):
                with self.subTest(fence=fence, where=where):
                    code, out = self.lint(text)
                    self.assertEqual((code, out), (0, ""))

    def test_wrong_rework_numbering_after_a_closed_fence_is_reported(self):
        quoted = "```\n## Rework 9 - 2026-01-09 (review)\n```\n"
        bad = self.ticket(context=quoted, tail=RW.format(n=1) + "\n" + RW.format(n=3))
        self.assertIn("rework section numbered 3, expected 2", self.lint(bad)[1])

    def test_stray_heading_after_a_closed_fence_is_reported(self):
        quoted = "```\n## Rework 9 - 2026-01-09 (review)\n```\n"
        self.assertIn("'## Stray' is not a template section", self.lint(self.ticket(tail=quoted + "\n## Stray\n"))[1])

    def test_fenced_core_headings_do_not_duplicate_sections(self):
        quoted = "```\n## Context\n## Open questions\n```\n"
        code, out = self.lint(self.ticket(context=quoted))
        self.assertEqual((code, out), (0, ""))

    def test_scope_paths_and_section_skip_fenced_headings(self):
        for fence in FENCES:
            with self.subTest(fence=fence):
                fenced_scope = [f"{fence}", "## Scope", "- `fake/only.py`: x", f"{fence}"]
                lines = (["## Context", ""] + fenced_scope + ["", "## Scope", "- `a/one.py`: x",
                         fence, "## Diagrams", "- `a/two.py`: y", fence, "- `a/three.py`: z",
                         "", "## Diagrams", "- `a/four.py`: w"])
                self.assertEqual(self.lint_mod.scope_paths(lines), ["a/one.py", "a/two.py", "a/three.py"])
                first, body = self.lint_mod.section(lines, "Scope")
                self.assertEqual(first, 2 + len(fenced_scope) + 3)
                self.assertEqual(body, lines[first - 1:first - 1 + 7])
