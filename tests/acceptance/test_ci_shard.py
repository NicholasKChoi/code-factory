import contextlib
import glob
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "ci-shard.py")
WORKFLOW = os.path.join(PLUGIN_ROOT, ".github", "workflows", "ci.yml")
ACCEPTANCE = os.path.join(PLUGIN_ROOT, "tests", "acceptance")


def shard(index, count, script=SCRIPT):
    return subprocess.run([sys.executable, script, str(index), str(count)],
                          capture_output=True, text=True, timeout=TIMEOUT)


def names(index, count, script=SCRIPT):
    result = shard(index, count, script)
    assert result.returncode == 0, result.stderr
    return result.stdout.split()


def in_process_names(index, count):
    spec = importlib.util.spec_from_file_location("ci_shard", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main([str(index), str(count)])
    assert code == 0, code
    return out.getvalue().split()


def modules(directory):
    return sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(directory, "test_*.py")))


def block(text, header):
    """The indented lines under a column-0 `header:` line."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.rstrip() == header + ":":
            out = []
            for rest in lines[i + 1:]:
                if rest.strip() and not rest.startswith(" "):
                    break
                out.append(rest)
            return "\n".join(out)
    return None


def shard_call_problem(text):
    """Why the workflow does not call the shard script with matrix-derived arguments, or None."""
    jobs = block(text, "jobs") or ""
    for job in re.split(r"\n  (?=\S[^\n]*:\s*\n)", jobs):
        if "ci-shard.py" not in job:
            continue
        if not re.search(r"^\s+matrix:", job, re.M):
            return "the job that calls ci-shard.py has no matrix"
        calls = re.findall(r"ci-shard\.py([^\n)]*)", job)
        index, count = r"\$\{\{\s*strategy\.job-index\s*\}\}", r"\$\{\{\s*strategy\.job-total\s*\}\}"
        if all(re.fullmatch(r"\s+" + index + r"\s+" + count + r"\s*", c) for c in calls):
            return None
        return "ci-shard.py arguments are not strategy.job-index and strategy.job-total: %r" % calls
    return "no job calls ci-shard.py"


def requirements_problem(text):
    """Why the job that calls ci-shard.py does not install tests/acceptance/requirements.txt ahead of
    that call, or None."""
    jobs = block(text, "jobs") or ""
    for job in re.split(r"\n  (?=\S[^\n]*:\s*\n)", jobs):
        if "ci-shard.py" not in job:
            continue
        install = re.search(r"pip install -r tests/acceptance/requirements\.txt\b", job)
        if not install:
            return "no step installs tests/acceptance/requirements.txt"
        if install.start() > job.index("ci-shard.py"):
            return "tests/acceptance/requirements.txt is installed after the shard step"
        return None
    return "no job calls ci-shard.py"


def concurrency_problem(text):
    """Why the workflow-level concurrency block does not cancel only superseded PR runs, or None."""
    conc = block(text, "concurrency")
    if conc is None:
        return "no workflow-level concurrency block"
    group = re.search(r"^\s+group:(.*)$", conc, re.M)
    cancel = re.search(r"^\s+cancel-in-progress:(.*)$", conc, re.M)
    if not group or not re.search(r"github\.event\.pull_request\.number|github\.head_ref", group.group(1)):
        return "group has no per-PR term"
    if not re.search(r"github\.run_id", group.group(1)):
        return "group's non-PR term is not github.run_id"
    if not cancel or not re.search(r"github\.event_name\s*==\s*'pull_request'", cancel.group(1)):
        return "cancel-in-progress is not conditioned on a pull_request event"
    return None


class ShardScript(unittest.TestCase):
    def test_shards_cover_every_module_once_for_every_count(self):
        every = modules(ACCEPTANCE)
        self.assertGreater(len(every), 10)
        for count in range(1, len(every) + 3):
            with self.subTest(count=count):
                listed = [n for i in range(count) for n in in_process_names(i, count)]
                self.assertEqual(sorted(listed), every)

    def test_added_file_lands_in_exactly_one_shard(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "scripts"))
            os.makedirs(os.path.join(root, "tests", "acceptance"))
            script = os.path.join(root, "scripts", "ci-shard.py")
            shutil.copy(SCRIPT, script)
            for name in ("test_a.py", "test_b.py", "test_c.py", "fixture.py"):
                open(os.path.join(root, "tests", "acceptance", name), "w").close()
            count = 2
            before = [n for i in range(count) for n in names(i, count, script)]
            self.assertEqual(sorted(before), ["test_a", "test_b", "test_c"])
            open(os.path.join(root, "tests", "acceptance", "test_new.py"), "w").close()
            after = [n for i in range(count) for n in names(i, count, script)]
            self.assertEqual(sorted(after), ["test_a", "test_b", "test_c", "test_new"])

    def test_invalid_arguments_exit_nonzero_with_empty_stdout(self):
        cases = {
            "non-integer index": ["x", "2"],
            "non-integer count": ["0", "y"],
            "negative index": ["-1", "2"],
            "zero count": ["0", "0"],
            "index equals count": ["2", "2"],
            "index above count": ["5", "2"],
            "missing count": ["0"],
            "no arguments": [],
            "extra argument": ["0", "2", "1"],
        }
        for label, args in cases.items():
            with self.subTest(label):
                result = subprocess.run([sys.executable, SCRIPT, *args],
                                        capture_output=True, text=True, timeout=TIMEOUT)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("ci-shard.py:", result.stderr)

    def test_listed_module_runs_under_the_workflow_invocation(self):
        listed = names(0, 1)
        self.assertIn("test_verdict", listed)
        env = dict(os.environ, PYTHONPATH=ACCEPTANCE)
        result = subprocess.run([sys.executable, "-m", "unittest", "test_verdict"], cwd=PLUGIN_ROOT,
                                env=env, capture_output=True, text=True, timeout=TIMEOUT * 5)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])


class Workflow(unittest.TestCase):
    def setUp(self):
        with open(WORKFLOW) as f:
            self.text = f.read()

    def test_shard_call_reads_index_and_count_from_the_matrix(self):
        self.assertIsNone(shard_call_problem(self.text))
        literal_count = self.text.replace("${{ strategy.job-total }}", "6")
        literal_index = self.text.replace("${{ strategy.job-index }}", "0")
        no_call = self.text.replace("ci-shard.py", "other.py")
        no_matrix = self.text.replace("matrix:", "other:")
        for label, text in (("literal count", literal_count), ("literal index", literal_index),
                            ("no call", no_call), ("no matrix", no_matrix)):
            with self.subTest(label):
                self.assertIsNotNone(shard_call_problem(text))

    def test_acceptance_job_installs_the_test_requirements_before_the_shard_step(self):
        self.assertIsNone(requirements_problem(self.text))
        step = ("      - name: Install acceptance test dependencies\n"
                "        run: python3 -m pip install -r tests/acceptance/requirements.txt\n")
        self.assertIn(step, self.text)
        without = self.text.replace(step, "")
        after = without + step
        in_other_job = without.replace("\n  acceptance:\n", "\n" + step + "\n  acceptance:\n")
        for label, text in (("no step", without), ("step after the shard call", after),
                            ("step only in another job", in_other_job)):
            with self.subTest(label):
                self.assertIsNotNone(requirements_problem(text))

    def test_requirements_pin_hypothesis_exactly(self):
        with open(os.path.join(ACCEPTANCE, "requirements.txt")) as f:
            pins = [line.split("#")[0].strip() for line in f]
        self.assertTrue(any(re.fullmatch(r"hypothesis==\d+(\.\d+)*", p) for p in pins), pins)

    def test_concurrency_cancels_only_superseded_pull_requests(self):
        self.assertIsNone(concurrency_problem(self.text))
        unconditional = self.text.replace("${{ github.event_name == 'pull_request' }}", "true")
        no_pr_term = self.text.replace("github.event.pull_request.number || ", "")
        ref_term = self.text.replace("|| github.run_id", "|| github.ref")
        no_block = self.text.replace("concurrency:", "other:")
        for label, text in (("unconditional", unconditional), ("no per-PR term", no_pr_term),
                            ("ref as non-PR term", ref_term), ("no block", no_block)):
            with self.subTest(label):
                self.assertIsNotNone(concurrency_problem(text))


if __name__ == "__main__":
    unittest.main()
