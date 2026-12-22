import ast
import os
import unittest

from fixture import PLUGIN_ROOT, ScratchCase

SCRIPT = "scripts/batch-risk.py"


def expected(risk, model, simplify, *members):
    return [f"risk: {risk}", f"tech-lead: {model}", f"simplify: {simplify}",
            *(f"member: {m}" for m in members)]


class BatchRiskTest(ScratchCase):
    with_state = False

    def decide(self, *pairs):
        args = [word for pair in pairs for word in pair.split(":", 1)]
        return self.s.run(SCRIPT, *args)

    def test_decisions_over_member_risks(self):
        cases = [
            ("all low", ["a:low", "b:low"],
             expected("low", "sonnet", "none", "a skip", "b skip")),
            ("low and standard mix", ["a:low", "b:standard", "c:low"],
             expected("standard", "sonnet", "none", "a skip", "b skip", "c skip")),
            ("all standard", ["a:standard", "b:standard"],
             expected("standard", "sonnet", "none", "a skip", "b skip")),
            ("high at the bottom", ["a:high", "b:standard", "c:low"],
             expected("high", "opus", "run", "a trim", "b skip", "c skip")),
            ("high in the middle", ["a:low", "b:high", "c:standard"],
             expected("high", "opus", "run", "a skip", "b trim", "c skip")),
            ("high at the top", ["a:standard", "b:low", "c:high"],
             expected("high", "opus", "run", "a skip", "b skip", "c trim")),
        ]
        for name, pairs, want in cases:
            with self.subTest(name):
                done = self.decide(*pairs)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), want)
                self.assertEqual(done.stderr, "")

    def test_unknown_risk_word_counts_as_high(self):
        cases = [
            ("typo among non-high members", ["a:low", "b:hgih", "c:standard"], "b", "hgih",
             expected("high", "opus", "run", "a skip", "b trim", "c skip")),
            ("other case beside a high member", ["a:High", "b:high"], "a", "High",
             expected("high", "opus", "run", "a trim", "b trim")),
            ("empty word as the only member", ["a:"], "a", "",
             expected("high", "opus", "run", "a trim")),
        ]
        for name, pairs, branch, word, want in cases:
            with self.subTest(name):
                done = self.decide(*pairs)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), want)
                warnings = done.stderr.splitlines()
                self.assertEqual(len(warnings), 1, done.stderr)
                self.assertIn(f" for {branch};", warnings[0])
                self.assertIn(f"'{word}'", warnings[0])

    def test_malformed_call_exits_2_with_usage_only(self):
        cases = [
            ("no arguments", []),
            ("odd count", ["a", "low", "b"]),
        ]
        for name, args in cases:
            with self.subTest(name):
                done = self.s.run(SCRIPT, *args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertIn("usage: batch-risk.py", done.stderr)

    def test_script_is_a_python3_file_run_without_the_exec_bit(self):
        path = os.path.join(PLUGIN_ROOT, SCRIPT)
        with open(path) as f:
            text = f.read()
        doc = ast.get_docstring(ast.parse(text))
        self.assertTrue(text.startswith("#!/usr/bin/env python3\n"))
        self.assertIn("batch-risk.py", doc)
        self.assertNotIn(".sh", doc)
        self.assertFalse(os.stat(path).st_mode & 0o111, "scripts/batch-risk.py has an exec bit")
        done = self.s.run(SCRIPT, "a", "low")
        self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
