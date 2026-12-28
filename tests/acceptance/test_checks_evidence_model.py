"""State-machine model of scripts/checks-evidence (tests/acceptance/models/checks-evidence.json).

A state is the factory's `requiredChecks` setting, the fake `gh`'s scenario file, and the run log;
a builder writes all three and a predicate reads them back, so a run that touched any would leave its
state. The recorded head and the arguments are inputs.
"""
import json
import os
import unittest

import ghstub
from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

A, B, C = "a" * 40, "b" * 40, "c" * 40
REPO = "github.com/owner/repo"
PENDING_CI = [{"name": "ci", "workflow": "", "bucket": "pending"}]
PASSING_CI = [{"name": "ci", "workflow": "", "bucket": "pass"}]

GH_STUB = r'''#!/usr/bin/env python3
import json, os, sys
d = os.environ["GH_STUB_DIR"]
with open(os.path.join(d, "calls"), "a") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
cfg = json.load(open(os.path.join(d, "gh.json")))
if sys.argv[1:3] == ["pr", "view"]:
    print(cfg["view"])
    sys.exit(cfg.get("view_code", 0))
if sys.argv[1] == "api" and "/pulls/" in sys.argv[-1]:
    print(open(os.path.join(d, "rest.json")).read() if not cfg.get("view_code") else "")
    sys.exit(cfg.get("view_code", 0))
if sys.argv[1] == "api":
    if "err" in cfg:
        sys.stderr.write(cfg["err"])
        sys.exit(1)
    for part, body in json.load(open(os.path.join(d, "checks.json"))).items():
        if part in sys.argv[-1]:
            print(json.dumps(body))
            sys.exit(0)
if sys.argv[1:3] == ["pr", "checks"]:
    if "--watch" in sys.argv:
        sys.stderr.write(cfg.get("err", "X  ci  1m  https://example.invalid\n" if cfg.get("watch") == 1 else ""))
        sys.exit(cfg.get("watch", 0))
    print(json.dumps(cfg.get("json", [])))
    sys.exit(cfg.get("json_code", 0))
sys.exit(99)
'''

# state id: (requiredChecks value, fake gh scenario, run-log line or None)
SCENARIOS = {
    "required-unreadable": ("ci", {"view": A}, None),
    "view-fails": ("[]", {"view": "", "view_code": 1}, None),
    "view-empty": ("[]", {"view": ""}, None),
    "view-short": ("[]", {"view": "abc12"}, None),
    "logged-green": ("[]", {"view": A, "watch": 1}, f"#12 babysit: GREEN at {A}"),
    "logged-green-trailing-text": ("[]", {"view": A, "watch": 1}, f"#12 babysit: GREEN at {A} (3 checks)"),
    "logged-green-extended": ("[]", {"view": A, "watch": 1}, f"#12 babysit: GREEN at {A}b"),
    "logged-green-other-head": ("[]", {"view": A, "watch": 1}, f"#12 babysit: GREEN at {C}"),
    "logged-green-required": ("[ci]", {"view": A, "json": PENDING_CI, "json_code": 8}, f"#12 babysit: GREEN at {A}"),
    "no-log-passes": ("[]", {"view": A}, None),
    "no-log-fails": ("[]", {"view": A, "watch": 1}, None),
    "no-log-errors": ("[]", {"view": A, "watch": 1, "err": "gh: network down\n"}, None),
    "no-log-bound": ("[]", {"view": A, "watch": 124}, None),
    "required-absent": ("[ci, e2e]", {"view": A, "json": PASSING_CI, "json_code": 8}, None),
}


def repo_md(value):
    return f"---\nautoMerge:\n  maxMergeRisk: high\n  requiredChecks: {value}\n---\n"


def run_log(line):
    return f"# Run\n\n10:00:00 started\n10:05:00 {line}\n"


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return None


def scenario_methods():
    """`state_<id>` and `is_<id>` for each scenario, since ModelCase wants one pair of methods per state."""
    methods = {}
    for ident, (value, cfg, line) in SCENARIOS.items():
        def build(self, value=value, cfg=cfg, line=line):
            os.makedirs(self.s.factory, exist_ok=True)
            with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
                f.write(repo_md(value))
            os.makedirs(self.stub_dir)
            with open(os.path.join(self.stub_dir, "gh.json"), "w") as f:
                json.dump(cfg, f)
            with open(os.path.join(self.stub_dir, "rest.json"), "w") as f:
                json.dump(ghstub.rest_pr(sha=cfg["view"]), f)
            bucket = {0: "pass", 1: "fail", 124: "pending"}[cfg.get("watch", 0)]
            with open(os.path.join(self.stub_dir, "checks.json"), "w") as f:
                json.dump(ghstub.rest_checks(cfg.get("json") or [{"name": "ci", "workflow": "", "bucket": bucket}]), f)
            with open(os.path.join(self.s.root, "bin", "gh"), "w") as f:
                f.write(GH_STUB)
            os.chmod(os.path.join(self.s.root, "bin", "gh"), 0o755)
            if line is not None:
                os.makedirs(os.path.dirname(self.log_path))
                with open(self.log_path, "w") as f:
                    f.write(run_log(line))

        def holds(self, value=value, cfg=cfg, line=line):
            scenario = read(os.path.join(self.stub_dir, "gh.json"))
            return (read(os.path.join(self.s.factory, "REPO.md")) == repo_md(value)
                    and scenario is not None and json.loads(scenario) == cfg
                    and read(self.log_path) == (None if line is None else run_log(line)))

        key = ident.replace("-", "_")
        methods["state_" + key] = build
        methods["is_" + key] = holds
    return methods


class ChecksEvidenceModel(ModelCase):
    MODEL = "checks-evidence"
    with_state = False
    locals().update(scenario_methods())

    @property
    def stub_dir(self):
        return os.path.join(self.s.root, "stub")

    @property
    def log_path(self):
        return os.path.join(self.s.project, "reports", "run-2026-11-15-1000.md")

    def argv(self, repo=REPO, pr="12", recorded=A, project=None, bound="1"):
        project = self.s.project if project is None else project
        return [repo, pr, recorded, project, bound], {"env": {"GH_STUB_DIR": self.stub_dir}}

    def input_recorded_same(self):
        return self.argv()

    def input_recorded_other(self):
        return self.argv(recorded=B)

    def input_missing_project(self):
        return [REPO, "12", A], {"env": {"GH_STUB_DIR": self.stub_dir}}

    def input_six_args(self):
        return [REPO, "12", A, self.s.project, "1", "extra"], {"env": {"GH_STUB_DIR": self.stub_dir}}

    def input_trailing_true(self):
        return self.argv(bound="true")

    def input_trailing_false(self):
        return self.argv(bound="false")

    def input_empty_repo(self):
        return self.argv(repo="")

    def input_empty_project(self):
        return self.argv(project="")

    def input_non_numeric_pr(self):
        return self.argv(pr="x12")

    def input_zero_pr(self):
        return self.argv(pr="0")

    def input_arabic_pr(self):
        return self.argv(pr="١٢")

    def input_zero_bound(self):
        return self.argv(bound="0")

    def input_non_numeric_bound(self):
        return self.argv(bound="1m")

    def input_arabic_bound(self):
        return self.argv(bound="١")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_checks_evidence_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "checks-evidence.sh")))


if __name__ == "__main__":
    unittest.main()
