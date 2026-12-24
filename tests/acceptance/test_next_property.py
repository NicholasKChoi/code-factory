"""Properties of next.py's pick in a drive pass (plain form) over generated state dirs. The oracle
reads the generated model, never next.py: a forced pick wins when no earlier rule fires, and `wait`
is printed exactly when the milestone record is blocked and nothing can move."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

try:
    from hypothesis import HealthCheck, given, settings, strategies as st
except ImportError:
    given = None

MISSING = ("the property tests need the hypothesis package: "
           "python3 -m pip install -r tests/acceptance/requirements.txt")
NEXT = os.path.join(PLUGIN_ROOT, "scripts", "next.py")
MID = "M5"
DESIGN = ["0 criteria", "1 design", "1b design approval", "2 plan", "2b design questions"]
STAGES = DESIGN + ["3 tickets", "4 questions"]
ELIGIBLE = ["draft", "spec_ready", "ready", "rework", "needs_review", "reviewed", "tested"]
BACKLOG = ["(standalone bug) x", "(standalone chore) x", "(docs) x", "(milestone) x", "(debug) x",
           "untagged idea"]
COLUMNS = ["id", "title", "milestone", "criteria", "component", "risk", "dependsOn", "relatesTo",
           "branch", "branchTip", "status", "reworkCount", "pr", "ticket"]
# Report names per row: none; a needs_spec row the owner must answer; one re-specced since its gate.
REPORTS = {"none": [], "gated": ["ticket-1", "spec-gate-2"],
           "respecced": ["ticket-1", "spec-gate-2", "ticket-3"]}


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def write_state(root, m):
    """Writes model m as a factory dir with REPO.md and BACKLOG.md and a project dir beside it;
    returns the project dir."""
    factory = os.path.join(root, "factory")
    project = os.path.join(factory, "projects", "slug")
    write(os.path.join(factory, "REPO.md"), "---\nautoMerge:\n  maxMergeRisk: %s\n---\n" % m["risk"])
    write(os.path.join(factory, "BACKLOG.md"), "# Backlog\n\n" + "".join("- %s\n" % i for i in m["backlog"]))
    front = "---\nslug: slug\n"
    if m["design"] is not None:
        front += "designQuestions: %s\n" % m["design"]
    if m["cap"] is not None:
        front += "maxOpenQuestions: %d\n" % m["cap"]
    write(os.path.join(project, "PROJECT.md"), front + "---\n")
    board = "\n\nnext: Q%d\n" % (len(m["items"]) + 1)
    for n, (kind, blocks, state) in enumerate(m["items"], 1):
        board += "\n## Q%d: q\nkind: %s\nblocks: %s\n" % (n, kind, blocks)
        board += {"open": "\n### Answer\n", "queued": "queued: yes\n\n### Answer\n",
                  "answered": "answered: 2026-12-12T00:00Z test\n\n### Answer\nyes\n"}[state]
    write(os.path.join(project, "QUESTIONS.md"), board)
    checkpoint = {}
    if m["step"] is not None:
        checkpoint["milestone"] = {"id": MID, "step": m["step"], "waiting": m["waiting"]}
    if m["open_prs"]:
        checkpoint["openPRs"] = {"12": {}}
    write(os.path.join(project, "checkpoint.json"), json.dumps(checkpoint))
    graph = "| %s |\n|%s\n" % (" | ".join(COLUMNS), "---|" * len(COLUMNS))
    for n, (milestone, status, reports) in enumerate(m["rows"], 1):
        cells = dict.fromkeys(COLUMNS, "")
        cells.update(id="ENG-%03d" % n, title="t", milestone=milestone, risk="standard", status=status,
                     pr=str(200 + n) if status in ("in_review", "awaiting_merge") else "")
        graph += "| %s |\n" % " | ".join(cells[c] for c in COLUMNS)
        for name in REPORTS[reports]:
            write(os.path.join(project, "reports", "ENG-%03d-%s.md" % (n, name)), "x\n")
    write(os.path.join(project, "TASK-GRAPH.md"), graph)
    return project


def oracle(m):
    """(forced pick exists, the pick of an earlier rule that fires or None, record blocked,
    something can move, an answered board item exists) from m."""
    states = {"Q%d" % n: state for n, (_, _, state) in enumerate(m["items"], 1)}
    live = m["step"] in STAGES
    handoff = any(kind == "handoff" and state != "answered" and blocks.replace(",", " ").split()[0] == MID
                  for kind, blocks, state in m["items"])
    blocked = live and (
        (m["waiting"] and all(states[q] != "answered" for q in m["waiting"]))
        or (m["design"] == "chat" and m["step"] in DESIGN and handoff))
    tagged = any(i.split(")")[0] in ("(standalone bug", "(standalone chore", "(docs") for i in m["backlog"])
    respecced = any(ms == "none" and st_ == "needs_spec" and rep == "respecced" for ms, st_, rep in m["rows"])
    forced = tagged or respecced
    debug = "(debug) x" in m["backlog"]
    earlier = "milestone %s" % MID if live and not blocked else "debug item" if debug else None
    open_count = sum(1 for _, _, state in m["items"] if state == "open")
    slot = not m["cap"] or m["cap"] - open_count > 0
    firing = m["risk"] == "high" and any(st_ in ("in_review", "awaiting_merge") for _, st_, _ in m["rows"])
    moves = (forced or debug or firing or m["open_prs"]
             or any(st_ in ELIGIBLE for _, st_, _ in m["rows"])
             or "answered" in states.values()
             or ("untagged idea" in m["backlog"] and slot))
    return forced, earlier, blocked, bool(moves), "answered" in states.values()


def pick(m):
    with tempfile.TemporaryDirectory() as root:
        project = write_state(root, m)
        env = dict(os.environ, CODE_FACTORY_DRIVE_PASS="1")
        done = subprocess.run([sys.executable, NEXT, project], env=env, capture_output=True, text=True,
                              timeout=TIMEOUT)
    assert done.returncode == 0, done.stderr
    return dict(line.split(": ", 1) for line in done.stdout.splitlines())


def check_forced(test, m):
    """The forced-pick property for one model: the pick, and `forced` unless an earlier rule fires
    or an answered board item exists."""
    forced, earlier, _, _, answered = oracle(m)
    if forced or answered:
        got = pick(m)
        if forced:
            test.assertEqual(got["pick"], earlier or "run", (m, got))
        unforced = earlier is not None and earlier != "debug item"
        test.assertEqual(got["forced"], "no" if unforced and not answered else "yes", (m, got))


class NextModelExampleTest(unittest.TestCase):
    """A fixed model the property test may not draw, run without hypothesis."""

    def test_a_milestone_pr_row_fires_and_so_moves_a_blocked_record(self):
        m = {"step": "2 plan", "waiting": ["Q1"], "design": None, "items": [("decision", "M7 (other)", "open")],
             "cap": None, "backlog": [], "rows": [("M1", "in_review", "none")], "open_prs": False,
             "risk": "high"}
        _, _, blocked, moves, _ = oracle(m)
        self.assertTrue(blocked, m)
        self.assertTrue(moves, "the model fires the milestone row")
        self.assertEqual(pick(m)["pick"], "merge")

    def test_an_answered_item_forces_a_gate_status_run_that_is_otherwise_unforced(self):
        m = {"step": None, "waiting": [], "design": None, "items": [("decision", "M7 (other)", "answered")],
             "cap": None, "backlog": [], "rows": [("none", "spec_ready", "none")], "open_prs": False,
             "risk": '""'}
        forced, _, _, _, answered = oracle(m)
        self.assertEqual((forced, answered), (False, True))
        self.assertEqual({k: pick(m)[k] for k in ("pick", "forced")}, {"pick": "run", "forced": "yes"})
        check_forced(self, m)
        self.assertEqual(oracle({**m, "items": []})[4], False)
        self.assertEqual(pick({**m, "items": []})["forced"], "no")
        check_forced(self, {**m, "items": [], "backlog": ["(standalone bug) x"], "step": "2 plan", "waiting": []})


if given is not None:
    @st.composite
    def models(draw):
        # A quiet model draws only what cannot move a pass, so blocked-and-idle states (the `wait`
        # cases) are common instead of rare.
        quiet = draw(st.booleans())
        items = draw(st.lists(st.tuples(
            st.sampled_from(["handoff", "decision", "repro"]),
            st.sampled_from(["%s (title)" % MID, "M7 (other)", "M50 (longer)", "%s, M7" % MID, "M7, %s" % MID]),
            st.sampled_from(["open", "queued"] if quiet else ["open", "queued", "answered"])), max_size=4))
        ids = ["Q%d" % n for n in range(1, len(items) + 1)]
        open_count = sum(1 for _, _, state in items if state == "open")
        statuses = ["needs_spec", "integrated"] if quiet else \
            ["ready", "tested", "needs_spec", "in_review", "awaiting_merge", "integrated"]
        return {
            "step": draw(st.sampled_from(DESIGN + [None, "delivery", "3 tickets", "4 questions"])),
            "waiting": draw(st.lists(st.sampled_from(ids), unique=True)) if ids and draw(st.booleans()) else [],
            "design": draw(st.sampled_from(["chat", "board", None])),
            "items": items,
            "cap": draw(st.sampled_from([None, open_count, open_count + 1])),
            "backlog": draw(st.lists(st.sampled_from(["(milestone) x", "untagged idea"] if quiet else BACKLOG),
                                     max_size=2)),
            "rows": draw(st.lists(st.tuples(
                st.sampled_from(["none", "M1"]),
                st.sampled_from(statuses),
                st.sampled_from(["none", "gated"] if quiet else sorted(REPORTS))), max_size=2)),
            "open_prs": draw(st.booleans()) and not quiet,
            "risk": draw(st.sampled_from(["high", '""'])),
        }

    PROPERTY = settings(max_examples=100, derandomize=True, database=None, deadline=None,
                        suppress_health_check=[HealthCheck.too_slow, HealthCheck.data_too_large])

    class NextPropertyTest(unittest.TestCase):
        @PROPERTY
        @given(models())
        def test_forced_pick_runs_unless_an_earlier_rule_fires(self, m):
            check_forced(self, m)

        @PROPERTY
        @given(models())
        def test_wait_exactly_when_blocked_and_nothing_moves(self, m):
            _, _, blocked, moves, _ = oracle(m)
            got = pick(m)
            self.assertEqual(got["pick"] == "wait", bool(blocked) and not moves, (m, got))
else:
    class NextPropertyTest(unittest.TestCase):
        def setUp(self):
            if os.environ.get("CI") == "true":
                self.fail(MISSING + " (CI=true, so a missing package fails instead of skipping)")
            self.skipTest(MISSING)

        def test_forced_pick_runs_unless_an_earlier_rule_fires(self):
            self.fail("setUp skips or fails before a test body runs")

        def test_wait_exactly_when_blocked_and_nothing_moves(self):
            self.fail("setUp skips or fails before a test body runs")


if __name__ == "__main__":
    unittest.main()
