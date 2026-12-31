"""Acceptance cases for scripts/model.py, run as a subprocess on a scratch state dir."""
import os
import re
import subprocess
import sys
from unittest import mock

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "model.py")
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "scripts"))
import model  # noqa: E402


def frontmatter_of(agent):
    with open(os.path.join(PLUGIN_ROOT, "agents", agent + ".md")) as f:
        return re.search(r"(?m)^model: *(\S+)", f.read()).group(1)


class ModelCase(ScratchCase):
    def model(self, *args, project=None):
        return subprocess.run([sys.executable, SCRIPT, project or self.s.project, *args], env=self.s.env,
                              capture_output=True, text=True, timeout=TIMEOUT)

    def assert_prints(self, args, line):
        p = self.model(*args)
        self.assertEqual((p.returncode, p.stdout), (0, line + "\n"), p.stderr)

    def assert_usage(self, args, project=None):
        p = self.model(*args, project=project)
        self.assertEqual((p.returncode, p.stdout), (2, ""))
        self.assertTrue(p.stderr.strip())

    def set_models(self, text):
        path = os.path.join(self.s.factory, "REPO.md")
        with open(path) as f:
            repo = f.read()
        self.assertRegex(repo, r"(?m)^models:")
        with open(path, "w") as f:
            f.write(re.sub(r"(?m)^models:.*$", text, repo))


class TableTest(ModelCase):
    CELLS = [
        ("implementer", "low", (), "sonnet"),
        ("implementer", "standard", (), "sonnet"),
        ("implementer", "high", (), "opus"),
        ("docs", "low", (), "sonnet"),
        ("docs", "standard", (), "sonnet"),
        ("docs", "high", (), "opus"),
        ("review", "low", (), "sonnet"),
        ("review", "standard", (), "opus"),
        ("review", "high", (), "opus"),
        ("tech-lead", "low", (), "sonnet"),
        ("tech-lead", "standard", (), "sonnet"),
        ("tech-lead", "high", (), "opus"),
        ("ticket", "low", (), "sonnet"),
        ("ticket", "standard", (), "sonnet"),
        ("ticket", "high", (), "sonnet"),
        ("ticket", "low", ("--respec", "mechanical"), "sonnet"),
        ("ticket", "high", ("--respec", "mechanical"), "sonnet"),
        ("ticket", "low", ("--respec", "gaps"), "sonnet"),
        ("ticket", "standard", ("--respec", "gaps"), "sonnet"),
        ("ticket", "high", ("--respec", "gaps"), "opus"),
        ("ticket", "low", ("--respec", "other"), "opus"),
        ("ticket", "standard", ("--respec", "other"), "opus"),
        ("ticket", "high", ("--respec", "other"), "opus"),
        ("implementer", "bogus", (), "opus"),
        ("review", "", (), "opus"),
        ("tech-lead", "LOW", (), "opus"),
    ]

    def test_each_table_cell_and_an_unknown_risk_reads_as_high(self):
        for agent, risk, flags, want in self.CELLS:
            with self.subTest(agent=agent, risk=risk, flags=flags):
                self.assert_prints((agent, risk, *flags), f"model: {want} (table)")

    def test_other_agents_take_their_frontmatter_model(self):
        for agent in ("suite", "babysitter", "spec-gate", "debugger"):
            with self.subTest(agent):
                self.assert_prints((agent, "high"), f"model: {frontmatter_of(agent)} (frontmatter)")
        self.assertNotEqual(frontmatter_of("suite"), "sonnet")

    def test_an_agent_without_a_file_or_a_model_line_is_sonnet(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "agents", "no-such-agent.md")))
        self.assert_prints(("no-such-agent", "high"), "model: sonnet (frontmatter)")
        root = os.path.join(self.s.root, "plugin")
        os.makedirs(os.path.join(root, "agents"))
        with open(os.path.join(root, "agents", "plain.md"), "w") as f:
            f.write("---\nname: plain\n---\n\nmodel: opus\n")
        with open(os.path.join(root, "agents", "set.md"), "w") as f:
            f.write("---\nname: set\nmodel: haiku\n---\n")
        with mock.patch.object(model, "PLUGIN_ROOT", root):
            model.frontmatter_model.cache_clear()
            self.addCleanup(model.frontmatter_model.cache_clear)
            self.assertEqual(model.choose("set", "low"), ("haiku", "frontmatter"))
            self.assertEqual(model.choose("plain", "low"), ("sonnet", "frontmatter"))


class FlagTest(ModelCase):
    def test_text_delta_makes_review_sonnet_at_every_risk(self):
        for risk in ("low", "standard", "high"):
            with self.subTest(risk):
                self.assert_prints(("review", risk, "--text-delta"), "model: sonnet (table)")

    def test_bounce_correctness_raises_sonnet_cells_and_keeps_opus_cells(self):
        cases = [("implementer", "low"), ("implementer", "standard"), ("implementer", "high"),
                 ("docs", "low"), ("docs", "standard"), ("docs", "high")]
        for agent, risk in cases:
            with self.subTest(agent=agent, risk=risk):
                self.assert_prints((agent, risk, "--bounce", "correctness"), "model: opus (table)")

    def test_a_flag_for_an_agent_it_does_not_apply_to_is_usage(self):
        cases = [("implementer", "--respec", "other"), ("review", "--respec", "mechanical"),
                 ("implementer", "--text-delta"), ("ticket", "--text-delta"), ("review", "--bounce", "correctness"),
                 ("tech-lead", "--bounce", "correctness"), ("suite", "--text-delta")]
        for agent, *flags in cases:
            with self.subTest(agent=agent, flags=flags):
                self.assert_usage((agent, "standard", *flags))

    def test_bad_arguments_are_usage(self):
        cases = [("ticket", "low", "--respec"), ("ticket", "low", "--respec", "new"),
                 ("implementer", "low", "--bounce", "style"), ("review", "low", "--text-delta", "--text-delta"),
                 ("review", "low", "--fast"), ("review",), ("../agents/review", "low"), ("Review", "low")]
        for args in cases:
            with self.subTest(args=args):
                self.assert_usage(args)
        self.assert_usage(("review", "low"), project=os.path.relpath(self.s.project))


class OverrideTest(ModelCase):
    FORMS = {
        "flow map": "models: {review: haiku, implementer: {high: haiku}, ticket: haiku}",
        "block form": "models:\n  review: haiku  # comment\n\n  implementer: {high: haiku}\n  ticket: haiku\n",
    }

    def test_each_form_wins_over_table_and_flags_for_what_it_lists(self):
        cases = [
            (("review", "standard"), "haiku (REPO.md models)"),
            (("review", "low", "--text-delta"), "haiku (REPO.md models)"),
            (("implementer", "high"), "haiku (REPO.md models)"),
            (("implementer", "high", "--bounce", "correctness"), "haiku (REPO.md models)"),
            (("implementer", "standard", "--bounce", "correctness"), "opus (table)"),
            (("implementer", "low"), "sonnet (table)"),
            (("ticket", "low", "--respec", "other"), "haiku (REPO.md models)"),
            (("docs", "high"), "opus (table)"),
        ]
        for name, text in self.FORMS.items():
            self.set_models(text)
            for args, want in cases:
                with self.subTest(form=name, args=args):
                    self.assert_prints(args, "model: " + want)

    def test_an_override_beats_the_frontmatter(self):
        self.set_models("models: {suite: opus, spec-gate: {low: haiku}}")
        self.assert_prints(("suite", "standard"), "model: opus (REPO.md models)")
        self.assert_prints(("spec-gate", "low"), "model: haiku (REPO.md models)")
        self.assert_prints(("spec-gate", "high"), f"model: {frontmatter_of('spec-gate')} (frontmatter)")

    def test_a_models_value_in_no_form_is_exit_2(self):
        for text in ("models: {review: {high: {x: y}}}", "models:\n    review: sonnet\n", "models: review",
                     "models: {review: {top: opus}}", "models: {review: so net}", "models: {review: a, review: b}"):
            with self.subTest(text):
                self.set_models(text)
                self.assert_usage(("review", "high"))

    def test_a_missing_repo_md_is_exit_2(self):
        os.remove(os.path.join(self.s.factory, "REPO.md"))
        self.assert_usage(("review", "high"))
