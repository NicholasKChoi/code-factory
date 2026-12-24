import ast
import json
import os
import re
import unittest

from fixture import PLUGIN_ROOT, Scratch, ScratchCase

SCRIPT = "scripts/simplify-proof.py"
ORIGIN = "f04bd5d8268c5ed5bad76cb76831b33077750831"


def header_exits():
    """Verdict -> exit code, from the script's docstring `Exits:` line."""
    with open(os.path.join(PLUGIN_ROOT, SCRIPT)) as f:
        header = ast.get_docstring(ast.parse(f.read()))
    exits = re.search(r"Exits: (.*)", header).group(1)
    return {verdict: int(code) for code, verdict in
            re.findall(r"(\d+) (pass|relaunch|stop|error)\b", exits)}


EXIT = header_exits()


class SimplifyProofTest(ScratchCase):
    def setUp(self):
        super().setUp()
        self.tips = {}
        base = "main"
        for name in ("a", "b", "c"):
            self.s.git("checkout", "-q", "-b", name, base)
            self.tips[name] = self.s.commit(self.s.code, f"{name}.txt", name, f"trim {name}")
            base = name
        self.s.git("checkout", "-q", "-b", "other", "main")
        self.tips["other"] = self.s.commit(self.s.code, "other.txt", "x", "other")
        self.s.git("checkout", "-q", "main")

    def check(self, run, report, *members):
        path = os.path.join(self.s.root, "tmp", "report.md")
        with open(path, "w") as f:
            f.write(report)
        args = []
        for m in members:
            branch, mark = m.split(":")
            args += [branch, self.s.code, mark]
        done = self.s.run(SCRIPT, run, path, *args)
        return done.returncode, done.stdout.splitlines()

    def test_range_starts_at_lowest_missing_trimmed_member_and_runs_to_the_top(self):
        report = "simplify-proof: a skill Simplified 2 files\nsimplify-proof: c skill Simplified 1 file\n"
        code, out = self.check("first", report, "main:skip", "a:trim", "b:trim", "other:skip", "c:trim")
        self.assertEqual(code, EXIT["relaunch"])
        self.assertEqual(out, ["missing b", "rerun b", "rebase other", "rebase c", "verdict relaunch"])

    def test_with_several_missing_members_the_range_starts_at_the_lowest_and_reruns_each_missing(self):
        report = "simplify-proof: b skill Simplified 2 files\n"
        code, out = self.check("first", report, "a:trim", "b:trim", "c:trim")
        self.assertEqual(code, EXIT["relaunch"])
        self.assertEqual(out, ["missing a", "missing c", "rerun a", "rebase b", "rerun c", "verdict relaunch"])

    def test_sha_on_another_branch_counts_as_missing(self):
        report = f"simplify-proof: a commit {self.tips['other']}\n"
        code, out = self.check("first", report, "a:trim")
        self.assertEqual((code, out), (EXIT["relaunch"], ["missing a", "rerun a", "verdict relaunch"]))

    def test_sha_proof_cases(self):
        cases = [
            ("the branch tip", "a", self.tips["a"], EXIT["pass"]),
            ("below the branch tip", "b", self.tips["a"], EXIT["pass"]),
            ("a ref name that is not a SHA", "a", "main", EXIT["relaunch"]),
            ("unknown", "a", "0123456789abcdef0123456789abcdef01234567", EXIT["relaunch"]),
        ]
        for name, branch, sha, want in cases:
            with self.subTest(name):
                code, _ = self.check("first", f"simplify-proof: {branch} commit {sha}\n", f"{branch}:trim")
                self.assertEqual(code, want)

    def test_content_free_value_is_no_proof_line(self):
        cases = [
            ("skill punctuation only", "skill", "..."),
            ("skill doubled backtick", "skill", "``"),
            ("skill underscores are not alphanumeric", "skill", "___"),
            ("no-change punctuation only", "no-change", "..."),
            ("no-change doubled backtick", "no-change", "``"),
            ("guard, already holds: skill empty", "skill", ""),
            ("guard, already holds: skill whitespace", "skill", "   "),
            ("guard, already holds: skill single backtick", "skill", "`"),
            ("guard, already holds: no-change empty", "no-change", ""),
            ("guard, already holds: no-change whitespace", "no-change", "   "),
            ("guard, already holds: no-change single backtick", "no-change", "`"),
        ]
        for name, kind, value in cases:
            with self.subTest(name):
                report = f"simplify-proof: a {kind} {value}\n"
                self.assertEqual(self.check("first", report, "a:trim"),
                                 (EXIT["relaunch"], ["missing a", "rerun a", "verdict relaunch"]))
                self.assertEqual(self.check("relaunch", report, "a:trim"),
                                 (EXIT["stop"], ["missing a", "verdict stop"]))

    def test_skill_value_with_only_non_ascii_letters_is_a_proof(self):
        report = "simplify-proof: a skill 簡素化\n"
        self.assertEqual(self.check("first", report, "a:trim"), (EXIT["pass"], ["verdict pass"]))

    def test_content_free_line_does_not_hide_a_commit_proof(self):
        report = f"simplify-proof: a skill ...\nsimplify-proof: a commit {self.tips['a']}\n"
        self.assertEqual(self.check("first", report, "a:trim"), (EXIT["pass"], ["verdict pass"]))

    def test_missing_proof_on_relaunch_is_stop(self):
        code, out = self.check("relaunch", "reviewed by hand\n", "b:trim", "c:skip")
        self.assertEqual((code, out), (EXIT["stop"], ["missing b", "verdict stop"]))

    def test_no_trimmed_member_passes_without_a_range(self):
        code, out = self.check("first", "", "a:skip", "b:skip")
        self.assertEqual((code, out), (EXIT["pass"], ["verdict pass"]))

    def test_each_proof_kind_alone_satisfies_a_trimmed_member(self):
        kinds = {
            "skill": "- simplify-proof: a skill Simplified 2 files\n",
            "commit": f"simplify-proof: a commit {self.tips['a']}\n",
            "no-change": "simplify-proof: a no-change /simplify found nothing to trim\n",
        }
        for kind, report in kinds.items():
            with self.subTest(kind):
                self.assertEqual(self.check("first", report, "a:trim"), (EXIT["pass"], ["verdict pass"]))

    def test_no_change_without_the_skill_name_is_missing(self):
        code, _ = self.check("first", "simplify-proof: a no-change reviewed the diff\n", "a:trim")
        self.assertEqual(code, EXIT["relaunch"])

    def test_report_without_a_line_for_a_trimmed_member_fails(self):
        report = "simplify-proof: b skill done\nsimplify-proof: other skill done\n"
        code, out = self.check("first", report, "a:trim", "b:trim")
        self.assertEqual(out, ["missing a", "rerun a", "rebase b", "verdict relaunch"])
        self.assertEqual(code, EXIT["relaunch"])

    def test_exit_codes_differ_and_an_unreadable_report_is_error(self):
        self.assertEqual(sorted(EXIT), ["error", "pass", "relaunch", "stop"])
        self.assertEqual(len(set(EXIT.values())), 4)
        gone = os.path.join(self.s.root, "tmp", "gone.md")
        done = self.s.run(SCRIPT, "first", gone, "a", self.s.code, "trim")
        self.assertEqual(done.returncode, EXIT["error"], done.stderr)
        self.assertIn("cannot read report", done.stderr)

    def test_bad_arguments_are_error(self):
        report = os.path.join(self.s.root, "tmp", "r.md")
        open(report, "w").close()
        for name, args in {
            "run marker": ("again", report, "a", self.s.code, "trim"),
            "partial member": ("first", report, "a", self.s.code),
            "trim mark": ("first", report, "a", self.s.code, "maybe"),
            "checkout": ("first", report, "a", os.path.join(self.s.root, "nope"), "trim"),
            "duplicate branch": ("first", report, "a", self.s.code, "skip", "a", self.s.code, "skip"),
        }.items():
            with self.subTest(name):
                done = self.s.run(SCRIPT, *args)
                self.assertEqual(done.returncode, EXIT["error"])
                self.assertEqual(done.stdout, "")
                self.assertIn("simplify-proof.py", done.stderr)
                self.assertNotIn("simplify-proof.sh", done.stderr)

    def test_usage_errors_print_the_usage_line_naming_the_py(self):
        cases = {
            "no arguments": (),
            "empty report": ("first", "", "a", self.s.code, "trim"),
            "no members": ("first", "r.md"),
        }
        for name, args in cases.items():
            with self.subTest(name):
                done = self.s.run(SCRIPT, *args)
                self.assertEqual(done.returncode, EXIT["error"])
                self.assertTrue(done.stderr.startswith("usage: simplify-proof.py first|relaunch "), done.stderr)


class HeaderTest(unittest.TestCase):
    def test_docstring_is_the_archived_sh_header_with_the_name_changed(self):
        old = os.path.join(Scratch.old_scripts(ORIGIN), "scripts", "simplify-proof.sh")
        with open(old) as f:
            head = f.read().split("set -euo")[0].splitlines()[1:]
        want = "\n".join(re.sub(r"^# ?", "", line) for line in head).strip()
        with open(os.path.join(PLUGIN_ROOT, SCRIPT)) as f:
            doc = ast.get_docstring(ast.parse(f.read()))
        want = want.replace("simplify-proof.sh", "simplify-proof.py")
        old_line = "only rebased onto the new tip below it"
        want = want.replace(old_line, "only rebased onto the new tip of the branch its brief line names")
        self.assertEqual(doc, want)




class SimplifyProofAllowTest(ScratchCase):
    def test_plain_allow_adds_the_simplify_proof_rule(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        rule = "Bash(python3 %s/scripts/simplify-proof.py *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        self.assertIn(rule, out)
        with open(settings) as f:
            allowed = json.load(f)["permissions"]["allow"]
        self.assertIn(rule, allowed)
        self.assertEqual([r for r in allowed if "simplify-proof.sh" in r], [])


if __name__ == "__main__":
    unittest.main()
