import glob
import os
import re
import unittest

from fixture import PLUGIN_ROOT

WORKFLOW = os.path.join(PLUGIN_ROOT, ".github", "workflows", "ci.yml")
LINT_WORDS = ("py_compile", "bash -n", "shellcheck", "unittest discover", "migration-check.py")


def check_job(text):
    """The lines of the `check` job, or None when the workflow has none."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.rstrip() == "  check:":
            out = []
            for rest in lines[i + 1:]:
                if rest.strip() and not rest.startswith("   "):
                    break
                out.append(rest)
            return out
    return None


def lint_lines(job):
    return [line.strip() for line in job if any(word in line for word in LINT_WORDS)]


def path_globs(lines):
    """Every `dir/.../*.ext` argument in the lines."""
    return sorted({tok.rstrip(";") for line in lines for tok in line.split() if "*" in tok and "/" in tok})


def unmatched(globs, root=PLUGIN_ROOT):
    return [g for g in globs if not glob.glob(os.path.join(root, g))]


def lines_running(lint, command, target):
    return [line for line in lint if command in line and re.search(r"(?<![\w/])" + re.escape(target), line)]


def load():
    with open(WORKFLOW) as f:
        job = check_job(f.read())
    assert job is not None, "ci.yml has no check job"
    return lint_lines(job)


class ShellScriptsAreGone(unittest.TestCase):
    def test_no_command_names_a_scripts_sh_path(self):
        with open(WORKFLOW) as f:
            job = check_job(f.read())
        self.assertIsNotNone(job, "ci.yml has no check job")
        self.assertIn("migrations/*.sh", "\n".join(job))
        self.assertEqual([line for line in job if re.search(r"scripts/\S*\.sh", line)], [])

    def test_bash_n_and_shellcheck_each_run_over_migrations_sh(self):
        lint = load()
        for command in ("bash -n", "shellcheck -S warning"):
            with self.subTest(command=command):
                self.assertTrue(lines_running(lint, command, "migrations/*.sh"), lint)


class EveryCommandRuns(unittest.TestCase):
    def test_py_compile_covers_each_python_directory(self):
        lint = load()
        for target in ("bot/*.py", "scripts/*.py", "tests/acceptance/*.py", "migrations/*.py"):
            with self.subTest(target=target):
                self.assertTrue(lines_running(lint, "python3 -m py_compile", target), lint)

    def test_each_prompt_test_runs_through_unittest_discover(self):
        lint = load()
        for name in ("test_allow_coverage.py", "test_load_budget.py"):
            with self.subTest(test=name):
                self.assertTrue(
                    lines_running(lint, "python3 -m unittest discover -s tests/acceptance -p", name), lint)

    def test_migration_check_runs_once_in_the_job(self):
        with open(WORKFLOW) as f:
            job = "\n".join(check_job(f.read()))
        self.assertEqual(job.count("python3 scripts/migration-check.py"), 1)


class GlobsMatchFiles(unittest.TestCase):
    def test_every_glob_in_the_job_matches_a_file(self):
        with open(WORKFLOW) as f:
            job = check_job(f.read())
        self.assertIsNotNone(job, "ci.yml has no check job")
        globs = path_globs(job)
        self.assertIn("migrations/*.sh", globs)
        self.assertIn("migrations/*.py", globs)
        self.assertEqual(unmatched(globs), [])

    def test_a_glob_with_no_file_is_reported(self):
        globs = path_globs(["python3 -m py_compile bot/*.py nothing-here/*.py"])
        self.assertEqual(globs, ["bot/*.py", "nothing-here/*.py"])
        self.assertEqual(unmatched(globs), ["nothing-here/*.py"])


class JobParsing(unittest.TestCase):
    def test_only_the_check_job_is_read(self):
        text = "jobs:\n  check:\n    steps:\n      - run: py_compile a/*.py\n  other:\n    steps:\n      - run: py_compile b/*.py\n"
        self.assertEqual(lint_lines(check_job(text)), ["- run: py_compile a/*.py"])


if __name__ == "__main__":
    unittest.main()
