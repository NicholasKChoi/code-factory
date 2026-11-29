"""Required checks through checks-evidence.sh and ci-wait.sh: the passing and failing outcomes, and a bound on a hung watch."""
import time
import unittest

from test_checks_evidence import A, HANG, ChecksEvidenceCase


def entry(name, bucket, workflow=""):
    return {"name": name, "workflow": workflow, "bucket": bucket}


class RequiredChecksEndToEndTest(ChecksEvidenceCase):
    def test_outcome_by_required_check_state(self):
        rows = [
            ("required check passes", [entry("vercel", "pass"), entry("build", "pass", "ci")], 0,
             f"#12: qualified at {A}"),
            ("required check fails", [entry("ci", "fail")], 1, f"#12: not qualified at {A} (ci-wait.sh exited 1)"),
            ("required check pending at the bound", [entry("ci", "pending")], 124,
             f"#12: not qualified at {A} (required checks absent or pending after 3s: ci)"),
        ]
        for name, entries, code, line in rows:
            with self.subTest(name):
                self.required("[ci]")
                self.write_run_log("#12 babysit: started")
                self.stub_gh(head=A, checks=0, entries=entries)
                done = self.evidence("12", A, "3")
                self.assertEqual(done.returncode, code, done.stdout + done.stderr)
                self.assertTrue(done.stdout.startswith(line), done.stdout)

    def test_bound_ends_a_hung_watch_naming_the_required_check(self):
        self.required("[ci]")
        self.stub_gh(head=A, checks=HANG, entries=[entry("ci", "pass")])
        start = time.monotonic()
        done = self.evidence("12", A, "2")
        self.assertEqual(done.returncode, 124, done.stdout + done.stderr)
        self.assertLess(time.monotonic() - start, 10)
        self.assertIn("required checks absent or pending: ci", done.stderr)
        self.assertIn("not qualified at", done.stdout)


if __name__ == "__main__":
    unittest.main()
