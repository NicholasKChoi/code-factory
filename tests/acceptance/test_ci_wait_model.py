"""State-machine model of scripts/ci-wait (tests/acceptance/models/ci-wait.json).

A state is the factory's `requiredChecks` setting plus the fake `gh`'s scenario file (the stub of
test_ci_wait.py); a builder writes both and a predicate reads them back, so a run that touched either
would leave its state. `unreadable-config` writes no scenario, so a gh call there fails the run.
"""
import json
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_ci_wait import GH_STUB, NO_CHECKS, REPO, check

# `watch`, `watch_err`, `json`, and `json_code` script the `gh pr checks` calls of the shell version; the REST
# reads answer `rest` or `rest_err`, or without either the checks of `json`.
FAIL_ERR = "X  ci  1m  https://example.invalid\n"
BOOM = "gh: network down\n"
LOOKALIKES = [check("vercel", "pass"), check("ci-extra", "pass"), check("lint", "pass", "ci-x")]

SCENARIOS = {
    "idle-watch-passes": ("[]", {"watch": 0, "rest": [[check("vercel", "pass")]]}),
    "idle-watch-fails": ("[]", {"watch": 1, "watch_err": FAIL_ERR, "rest": [[check("ci", "fail")]]}),
    "idle-no-checks": ("[]", {"watch": 1, "watch_err": NO_CHECKS + "\n", "rest": [[]]}),
    "idle-watch-errors": ("[]", {"watch": 1, "watch_err": BOOM, "rest_err": BOOM}),
    "idle-watch-hangs": ("[]", {"hang": "watch"}),
    "idle-watch-exits-124": ("[]", {"watch": 124}),
    "req-watch-fails": ("[ci]", {"watch": 1, "watch_err": FAIL_ERR, "json": [check("ci", "pass")],
                              "rest": [[check("lint", "fail")]]}),
    "req-watch-errors": ("[ci]", {"watch": 1, "watch_err": BOOM, "rest_err": BOOM, "json": [check("ci", "pass")]}),
    "req-watch-hangs": ("[ci]", {"hang": "watch", "json": [check("ci", "pass")]}),
    "req-no-checks-yet": ("[ci]", {"watch": 1, "watch_err": NO_CHECKS + "\n", "json": [check("ci", "pass")]}),
    "req-no-checks-at-all": ("[ci]", {"watch": 1, "watch_err": NO_CHECKS + "\n", "json": None, "rest": [[]]}),
    "ci-passing": ("[ci]", {"json": [check("ci", "pass")]}),
    "ci-passing-by-workflow": ("[ci]", {"json": [check("build", "pass", "ci")]}),
    "ci-duplicates-passing": ("[ci]", {"json": [check("ci", "pass"), check("ci", "pass")]}),
    "ci-failing": ("[ci]", {"json": [check("ci", "fail")]}),
    "ci-cancelled": ("[ci]", {"json": [check("ci", "cancel")]}),
    "ci-skipped": ("[ci]", {"json": [check("ci", "skipping")]}),
    "ci-duplicates-failing": ("[ci]", {"json": [check("ci", "fail"), check("ci", "cancel"), check("ci", "pass")]}),
    "ci-duplicates-pending": ("[ci]", {"json": [check("ci", "pass"), check("ci", "pending")]}),
    "ci-pending": ("[ci]", {"json": [check("ci", "pending")], "json_code": 8}),
    "ci-absent": ("[ci]", {"json": LOOKALIKES, "json_code": 8}),
    "two-names-one-absent": ("[ci, e2e]", {"json": [check("ci", "pass")]}),
    "two-names-failing": ("[ci, e2e]", {"json": [check("ci", "fail"), check("e2e", "cancel")]}),
    "json-not-a-list": ("[ci]", {"json": {"ci": "pass"}}),
    "json-hangs": ("[ci]", {"hang": "json", "json": [check("ci", "pass")]}),
    "ci-json-exits-124": ("[ci]", {"json": [check("ci", "pass")], "json_code": 124}),
    "unreadable-config": ("ci", None),
}


def repo_md(value):
    return f"---\nautoMerge:\n  maxMergeRisk: high\n  requireChecks: true\n  requiredChecks: {value}\n  method: squash\n---\n"


def read(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return None


def scenario_methods():
    """`state_<id>` and `is_<id>` for each scenario, since ModelCase wants one pair of methods per state."""
    methods = {}
    for ident, (value, cfg) in SCENARIOS.items():
        def build(self, value=value, cfg=cfg):
            os.makedirs(self.s.factory, exist_ok=True)
            with open(os.path.join(self.s.factory, "REPO.md"), "w") as f:
                f.write(repo_md(value))
            os.makedirs(self.stub_dir, exist_ok=True)
            if cfg is not None:
                with open(os.path.join(self.stub_dir, "gh.json"), "w") as f:
                    json.dump(cfg, f)
            with open(os.path.join(self.s.root, "bin", "gh"), "w") as f:
                f.write(GH_STUB)
            os.chmod(os.path.join(self.s.root, "bin", "gh"), 0o755)

        def holds(self, value=value, cfg=cfg):
            scenario = read(os.path.join(self.stub_dir, "gh.json"))
            return (read(os.path.join(self.s.factory, "REPO.md")) == repo_md(value)
                    and (scenario is None if cfg is None else scenario is not None and json.loads(scenario) == cfg))

        key = ident.replace("-", "_")
        methods["state_" + key] = build
        methods["is_" + key] = holds
    return methods


class CiWaitModel(ModelCase):
    MODEL = "ci-wait"
    with_state = False
    locals().update(scenario_methods())

    @property
    def stub_dir(self):
        return os.path.join(self.s.root, "stub")

    def argv(self, *args):
        return [REPO, "12", *args], {"env": {"GH_STUB_DIR": self.stub_dir}}

    def input_bounded(self):
        return self.argv("1", "--factory", self.s.factory, "--bound", "2")

    def input_unbounded(self):
        return self.argv("1", "--factory", self.s.factory)

    def input_no_factory(self):
        return self.argv()

    def input_bad_interval(self):
        return self.argv("0", "--factory", self.s.factory)

    def input_bad_bound(self):
        return self.argv("--factory", self.s.factory, "--bound", "1m")

    def input_repeated_factory(self):
        return self.argv("--factory", self.s.factory, "--factory", self.s.factory)

    def input_too_many_positionals(self):
        return self.argv("30", "4", "--factory", self.s.factory)

    def input_empty_pr(self):
        return [REPO, "", "--factory", self.s.factory], {"env": {"GH_STUB_DIR": self.stub_dir}}

    def input_unknown_option(self):
        return self.argv("--factory", self.s.factory, "--watch", "1")


class ModelOriginTest(unittest.TestCase):
    def test_the_live_ci_wait_sh_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "ci-wait.sh")))


if __name__ == "__main__":
    unittest.main()
