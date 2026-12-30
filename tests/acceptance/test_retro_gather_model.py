"""State-machine model of scripts/retro-gather (tests/acceptance/models/retro-gather.json).

A state is whether a finished bundle exists at `done/`: `fresh` has none, `gathered` has a manifest
naming the state repo's HEAD. Every input builds the checkpoint, graph, milestones, or board it runs
on, so one input is one argument shape plus its own fixture. A fake `gh` first on PATH answers
`pr list` from the files in the work dir (see FAKE_GH in test_retro_gather.py). Each input also queues
checks on the files the run must (or must not) write; every state predicate evaluates them, so a
wrong file effect fails the transition's `is_*` assertion.
"""
import datetime
import json
import os
import shlex
import shutil
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase
from test_retro_gather import (BOARD_HEAD, BOOM, FAKE_GH, GIT_SHIM, GRAPH_HEAD, T, answered, board_item, graph_text,
                               milestones_text, section)

LATE_ANSWER = '''import os, sys
if sys.argv and os.path.basename(sys.argv[0]) == "board.py" and sys.argv[2:3] == ["delete"]:
    sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
    import board
    board.update(sys.argv[1], lambda b: board.set_answer(b, sys.argv[3], "Hold the retro", "late"))
'''
INTERRUPT_GH = 'kill -TERM "$(awk \'{print $4}\' /proc/$PPID/stat)"\nexec sleep 600\n'
UNREAD = "0badc0de"


def read(path):
    with open(path) as f:
        return f.read()


def write(path, text, mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    if mode:
        os.chmod(path, mode)


def snapshot(root):
    return {os.path.join(d, n): read(os.path.join(d, n)) for d, _, names in os.walk(root) for n in names}


class RetroGatherModel(ModelCase):
    MODEL = "retro-gather"

    def _sh_path(self):
        path = super()._sh_path()
        root = os.path.dirname(os.path.dirname(path))
        if not os.path.exists(os.path.join(root, "bot")):
            os.symlink(os.path.join(PLUGIN_ROOT, "bot"), os.path.join(root, "bot"))
        return path

    # World -------------------------------------------------------------------------------------

    def _world(self):
        s = self.s
        self.f, self.checks = s.factory, []
        self.d = os.path.join(s.root, "work")
        self.out, self.done = os.path.join(self.d, "out"), os.path.join(self.d, "done")
        self.checkpoint_path = os.path.join(s.project, "checkpoint.json")
        self.board = os.path.join(s.project, "QUESTIONS.md")
        write(os.path.join(s.root, "bin", "gh"), FAKE_GH, 0o755)
        s.env["RG_TEST_DIR"] = self.d
        write(os.path.join(self.d, "merged"), "")
        os.makedirs(os.path.join(s.project, "reports"))
        write(os.path.join(s.project, "TASK-GRAPH.md"), GRAPH_HEAD)
        s.git("add", "REPO.md", ".gitignore", "projects/test/TASK-GRAPH.md", cwd=self.f)
        s.git("commit", "-q", "-m", "init state", cwd=self.f)
        self.base = self.head()

    def head(self):
        return self.s.git("rev-parse", "HEAD", cwd=self.f)

    def state_fresh(self):
        self._world()

    def state_gathered(self):
        self._world()
        write(os.path.join(self.done, "manifest.txt"), "pin %s\n" % self.head())

    def _world_ok(self):
        return all(check() for check in self.checks)

    def is_fresh(self):
        return not os.path.exists(os.path.join(self.done, "manifest.txt")) and self._world_ok()

    def is_gathered(self):
        return os.path.exists(os.path.join(self.done, "manifest.txt")) and self._world_ok()

    # Fixtures ----------------------------------------------------------------------------------

    def commit(self, message, files=None):
        for rel, text in (files or {}).items():
            os.makedirs(os.path.dirname(os.path.join(self.f, rel)), exist_ok=True)
            with open(os.path.join(self.f, rel), "a") as f:
                f.write(text)
            self.s.git("add", rel, cwd=self.f)
        self.s.git("commit", "-q", "--allow-empty", "-m", message, cwd=self.f)
        return self.head()

    def history(self):
        self.shas = [self.commit(m, {T: section(n, m.upper())}) for n, m in enumerate(("first", "second", "third"), 1)]
        return self.shas

    def checkpoint(self, data):
        write(self.checkpoint_path, data if isinstance(data, str) else json.dumps(data, indent=2) + "\n")

    def retro_at(self, sha, **extra):
        self.checkpoint({"retro": dict({"lastRun": "2026-11-01", "sha": sha}, **extra)})

    def put_graph(self, rows, message="graph", **fmt):
        graph = "projects/test/TASK-GRAPH.md"
        write(os.path.join(self.f, graph), graph_text(rows, **fmt))
        self.s.git("add", graph, cwd=self.f)
        self.s.git("commit", "-q", "-m", message, cwd=self.f)
        return self.head()

    def milestones(self, *sections):
        write(os.path.join(self.s.project, "MILESTONES.md"), milestones_text(*sections))

    def project_unchanged(self):
        before = snapshot(self.s.project)
        self.checks.append(lambda: snapshot(self.s.project) == before)

    def file_unchanged(self, path):
        before = read(path) if os.path.exists(path) else None
        self.checks.append(lambda: (read(path) if os.path.exists(path) else None) == before)

    # Gather ------------------------------------------------------------------------------------

    def gather(self, *flags, factory=None, project=None, bundle=None):
        return ["gather", factory or self.f, project or self.s.project, bundle or self.out, *flags], {}

    def gather_ok(self, present=(), absent=(), failed=()):
        """Queues the manifest and file checks of a gather that wrote its bundle at the current HEAD."""
        pin = self.head()

        def check():
            lines = read(os.path.join(self.out, "manifest.txt")).splitlines()
            files = {}
            for line in lines[3:]:
                parts = line.split()
                files[parts[1]] = (parts[2], os.path.join(self.out, parts[3]))
            body = read(files["tickets"][1])
            return (lines[0] == "pin " + pin and len(files) == 8
                    and all(ok == "ok" or read(path).startswith("failed: exit ") for ok, path in files.values())
                    and sorted(n for n, (ok, _) in files.items() if ok != "ok") == sorted(failed)
                    and all(m in body for m in present) and not any(m in body for m in absent))
        self.checks.append(check)

    def gather_none(self, bundle=None):
        """Queues the checks of a gather that stopped before any collector: no manifest, no gh call."""
        bundle = bundle or self.out
        self.checks.append(lambda: not os.path.exists(os.path.join(bundle, "manifest.txt"))
                           and not os.path.exists(os.path.join(self.d, "gh-calls")))

    def window(self, checkpoint, flags, present, absent):
        self.history()
        if checkpoint is not None:
            self.checkpoint(checkpoint)
        self.gather_ok(present, absent)
        return self.gather(*flags)

    def input_gather_no_checkpoint(self):
        return self.window(None, (), ("FIRST", "SECOND", "THIRD"), ())

    def input_gather_checkpoint_without_retro(self):
        return self.window({"openPRs": {}}, (), ("FIRST", "SECOND", "THIRD"), ())

    def input_gather_checkpoint_empty_retro(self):
        return self.window({"retro": {}}, (), ("FIRST", "SECOND", "THIRD"), ())

    def input_gather_checkpoint_window(self):
        self.history()
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "sha": self.shas[0][:7]}})
        self.gather_ok(("SECOND", "THIRD"), ("FIRST",))
        return self.gather()

    def input_gather_state_sha_alias(self):
        self.history()
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "stateSha": self.shas[0]}})
        self.gather_ok(("SECOND", "THIRD"), ("FIRST",))
        return self.gather()

    def input_gather_sha_wins_over_state_sha(self):
        self.history()
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "stateSha": UNREAD, "sha": self.shas[0]}})
        self.gather_ok(("SECOND", "THIRD"), ("FIRST",))
        return self.gather()

    def input_gather_since_sha_flag(self):
        self.history()
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "sha": UNREAD}})
        self.gather_ok(("THIRD",), ("FIRST", "SECOND"))
        return self.gather("--since-sha", self.shas[1][:9])

    def input_gather_since_date_flag(self):
        self.history()
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "sha": self.shas[0]}})
        self.gather_ok(("SECOND", "THIRD"), ("FIRST",))
        return self.gather("--since-date", "2026-11-05")

    def input_gather_both_flags_skip_checkpoint(self):
        self.history()
        self.checkpoint("{not json")
        self.gather_ok(("THIRD",), ("FIRST", "SECOND"))
        return self.gather("--since-sha", self.shas[1], "--since-date", "2026-11-06")

    def input_gather_since_sha_is_pin(self):
        self.history()
        self.gather_ok((), ("FIRST", "SECOND", "THIRD"))
        return self.gather("--since-sha", self.head())

    def input_gather_pin_taken_once(self):
        self.history()
        real = shutil.which("git")
        write(os.path.join(self.s.root, "bin", "git"),
              GIT_SHIM.replace("REAL", shlex.quote(real)).replace("FACTORY", shlex.quote(self.f)), 0o755)
        write(os.path.join(self.d, "log-wait"), "")
        ticket = os.path.join(self.f, T)
        write(os.path.join(self.d, "gh-hook.sh"),
              'if [ -n "$LIST" ]; then\n'
              f'  printf "%s" {shlex.quote(section(9, "LATE-gh"))} >> {shlex.quote(ticket)}\n'
              f'  git -C {shlex.quote(self.f)} commit -qam late-gh\n'
              '  : > "$RG_TEST_DIR/committed"\nfi\n')
        pre = self.head()
        self.gather_ok(("THIRD",), ("LATE-gh",))
        self.checks.append(lambda: self.head() != pre)
        return self.gather()

    def reject(self, data):
        self.history()
        self.checkpoint(data)
        self.gather_none()
        return self.gather()

    def input_gather_reject_last_run_only(self):
        return self.reject({"retro": {"lastRun": "2026-11-02"}})

    def input_gather_reject_sha_only(self):
        return self.reject({"retro": {"sha": self.base}})

    def input_gather_reject_last_run_format(self):
        return self.reject({"retro": {"lastRun": "2026/11/02", "sha": self.base}})

    def input_gather_reject_sha_type(self):
        return self.reject({"retro": {"lastRun": "2026-11-02", "sha": 1234567}})

    def input_gather_reject_retro_key(self):
        return self.reject({"retro": {"lastRun": "2026-11-02", "sha": self.base, "at": 1}})

    def input_gather_reject_retro_type(self):
        return self.reject({"retro": "2026-11-02"})

    def input_gather_reject_json(self):
        return self.reject("{not json")

    def input_gather_reject_since_date(self):
        self.gather_none()
        return self.gather("--since-date", "11/02/2026")

    def input_gather_reject_since_sha_unresolved(self):
        self.gather_none()
        return self.gather("--since-sha", UNREAD)

    def input_gather_reject_since_sha_not_ancestor(self):
        side = self.s.git("commit-tree", "-m", "side", self.s.git("rev-parse", "HEAD^{tree}", cwd=self.f), cwd=self.f)
        self.history()
        self.gather_none()
        return self.gather("--since-sha", side)

    def input_gather_failed_gh(self):
        self.history()
        write(os.path.join(self.d, "gh-hook.sh"), 'echo "gh: boom" >&2\nexit 3\n')
        self.gather_ok(("THIRD",), (), failed=("pr-comments",))
        self.checks.append(lambda: read(os.path.join(self.out, "pr-comments.jsonl")) in (
            "failed: exit 3\ngh: boom\n", "failed: exit 1\n%s\n" % BOOM))
        return self.gather()

    def input_gather_failed_cost(self):
        self.history()
        self.gather_ok(("THIRD",), (), failed=("cost",))
        return self.gather("--since-date", "2999-01-01")

    def input_gather_unknown_flag(self):
        self.gather_none()
        return self.gather("--since", "x")

    def input_gather_flag_without_value(self):
        self.gather_none()
        return self.gather("--since-sha")

    def input_gather_missing_argument(self):
        self.gather_none()
        return ["gather", self.f, self.s.project], {}

    def input_gather_factory_not_directory(self):
        self.gather_none()
        return self.gather(factory=os.path.join(self.d, "missing"))

    def input_gather_project_not_directory(self):
        self.gather_none()
        return self.gather(project=os.path.join(self.d, "missing"))

    def input_gather_bundle_not_empty(self):
        full = os.path.join(self.d, "full")
        write(os.path.join(full, "x"), "")
        self.gather_none(full)
        return self.gather(bundle=full)

    def input_gather_bundle_uncreatable(self):
        blocker = os.path.join(self.d, "blocker")
        write(blocker, "")
        self.gather_none()
        return self.gather(bundle=os.path.join(blocker, "b"))

    def input_gather_factory_not_repo_root(self):
        self.gather_none()
        return self.gather(factory=os.path.join(self.f, "projects"))

    def input_gather_factory_no_head(self):
        empty = os.path.join(self.d, "empty-repo")
        self.s.git("init", "-q", empty)
        self.gather_none()
        return self.gather(factory=empty)

    def input_gather_interrupted(self):
        self.history()
        write(os.path.join(self.d, "gh-hook.sh"), INTERRUPT_GH)
        self.checks.append(lambda: not os.path.exists(os.path.join(self.out, "manifest.txt")))
        return self.gather()

    def input_unknown_subcommand(self):
        return ["collect", self.f], {}

    # Record ------------------------------------------------------------------------------------

    def bundle(self, manifest=None):
        path = os.path.join(self.d, "rb")
        write(os.path.join(path, "manifest.txt"), manifest or "pin %s\n" % self.head())
        return path

    def recorded(self, expected):
        pin, today = self.head(), datetime.date.today().isoformat()
        self.checks.append(lambda: json.loads(read(self.checkpoint_path)) == expected(today, pin))

    def input_record_done_bundle(self):
        written = os.path.exists(os.path.join(self.done, "manifest.txt"))
        self.checks.append(lambda: os.path.exists(self.checkpoint_path) == written)
        return ["record", self.s.project, self.done], {}

    def input_record_keeps_other_keys(self):
        self.checkpoint({"openPRs": {"7": {"headSha": "abc"}}, "retro": {"lastRun": "2026-11-01", "stateSha": self.base}})
        self.recorded(lambda today, pin: {"openPRs": {"7": {"headSha": "abc"}}, "retro": {"lastRun": today, "sha": pin}})
        return ["record", self.s.project, self.bundle()], {}

    def input_record_without_checkpoint(self):
        self.recorded(lambda today, pin: {"retro": {"lastRun": today, "sha": pin}})
        return ["record", self.s.project, self.bundle()], {}

    def input_record_bad_pin(self):
        self.checkpoint({"openPRs": {}})
        self.file_unchanged(self.checkpoint_path)
        return ["record", self.s.project, self.bundle("pin abc1234\n")], {}

    def refuse_record(self, text):
        self.checkpoint(text)
        self.file_unchanged(self.checkpoint_path)
        return ["record", self.s.project, self.bundle()], {}

    def input_record_checkpoint_list(self):
        return self.refuse_record("[1, 2]\n")

    def input_record_checkpoint_json(self):
        return self.refuse_record('{"retro": \n')

    def input_record_retro_type(self):
        return self.refuse_record('{"retro": "x"}\n')

    def input_record_usage(self):
        return ["record", self.s.project], {}

    # Due ---------------------------------------------------------------------------------------

    def integrated(self, status="integrated", milestone="M1"):
        return [("ENG-1", "a", milestone, status)]

    def due(self, milestone="M1"):
        return ["due", self.s.project, milestone], {}

    def input_due_uncovered(self):
        self.retro_at(self.put_graph(self.integrated("in_review")))
        self.put_graph(self.integrated())
        return self.due()

    def input_due_reintegrated(self):
        first = self.put_graph(self.integrated())
        self.put_graph(self.integrated("rework"))
        self.put_graph(self.integrated())
        self.retro_at(first)
        return self.due()

    def input_due_archived_history(self):
        self.put_graph(self.integrated() + [("ENG-2", "b", "M3", "in_progress")])
        self.put_graph([("ENG-2", "b", "M3", "in_progress")], "archive ENG-1")
        self.retro_at(self.s.git("rev-list", "--max-parents=0", "HEAD", cwd=self.f))
        return self.due()

    def input_due_working_tree(self):
        self.retro_at(self.put_graph(self.integrated("in_review")))
        write(os.path.join(self.f, "projects/test/TASK-GRAPH.md"), graph_text(self.integrated()))
        return self.due()

    def input_due_unrecorded(self):
        self.put_graph(self.integrated())
        return self.due()

    def input_due_covered(self):
        self.retro_at(self.put_graph(self.integrated()))
        return self.due()

    def input_due_reformatted(self):
        rows = [("ENG-1", "t1", "M1", "integrated"), ("ENG-2", "t2", "M2", "ready")]
        self.retro_at(self.put_graph(rows))
        self.put_graph(rows[::-1], "reformat", cols=("title", "id", "milestone", "status"), pad=12)
        return self.due()

    def input_due_no_transition(self):
        self.retro_at(self.put_graph(self.integrated()))
        return self.due("M2")

    def input_due_no_transition_unrecorded(self):
        self.put_graph(self.integrated())
        return self.due("M2")

    def input_due_reject_retro(self):
        self.put_graph(self.integrated())
        self.checkpoint({"retro": {"lastRun": "2026-11-01"}})
        return self.due()

    def input_due_sha_unresolved(self):
        self.put_graph(self.integrated())
        self.retro_at(UNREAD)
        return self.due()

    def input_due_repo_unreadable(self):
        solo = os.path.join(self.s.root, "solo", "test")
        os.makedirs(solo)
        return ["due", solo, "M1"], {}

    def input_due_usage(self):
        return ["due", self.s.project], {}

    def input_due_project_not_directory(self):
        return ["due", os.path.join(self.d, "missing"), "M1"], {}

    # Trigger -----------------------------------------------------------------------------------

    def trigger(self):
        self.project_unchanged()
        return ["trigger", self.s.project], {}

    def closing(self, first_criterion=None):
        self.milestones(("M1", ["done"]), ("M2", ["done"]))
        if first_criterion:
            path = os.path.join(self.s.project, "MILESTONES.md")
            write(path, read(path).replace("| M1.1 | c |", first_criterion))
        self.retro_at(self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "ready")]))

    def input_trigger_closing(self):
        self.closing()
        self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "integrated")])
        return self.trigger()

    def input_trigger_closing_escaped_pipe(self):
        self.closing("| M1.1 | `a \\| b` |")
        self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "integrated")])
        return self.trigger()

    def input_trigger_checkpoint_milestone(self):
        self.milestones(("M1", ["open"]), ("M2", ["done"]))
        self.put_graph([("ENG-2", "b", "M2", "integrated")])
        self.checkpoint({"milestone": {"id": "M2", "stage": "3 tickets"},
                         "retro": {"lastRun": "2026-11-01", "sha": self.base}})
        return self.trigger()

    def input_trigger_opening(self):
        self.milestones(("M1", ["done", "done"]), ("M2", ["open"]), ("M3", ["done"]))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.retro_at(self.base)
        return self.trigger()

    def input_trigger_closing_covered(self):
        self.milestones(("M1", ["done"]))
        self.retro_at(self.put_graph([("ENG-1", "a", "M1", "integrated")]))
        return self.trigger()

    def input_trigger_no_sections(self):
        return self.trigger()

    def input_trigger_graph_rows(self):
        self.milestones(("M1", ["open"]))
        self.put_graph([("ENG-1", "a", "M1", "in_progress")])
        return self.trigger()

    def input_trigger_opening_first_section(self):
        self.milestones(("M2", ["open"]), ("M1", ["done"]))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.checkpoint({"milestone": {"id": "M2"}, "retro": {"lastRun": "2026-11-01", "sha": self.base}})
        return self.trigger()

    def input_trigger_previous_not_done(self):
        self.milestones(("M1", ["done", "open"]), ("M2", []))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.checkpoint({"milestone": {"id": "M2"}, "retro": {"lastRun": "2026-11-01", "sha": self.base}})
        return self.trigger()

    def input_trigger_reject_row(self):
        self.closing("| M1.1 | `a | b` |")
        return self.trigger()

    def input_trigger_unknown_milestone(self):
        self.milestones(("M1", ["done"]))
        self.checkpoint({"milestone": {"id": "M9"}})
        return self.trigger()

    def input_trigger_due_undecided(self):
        self.milestones(("M1", ["done"]))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.retro_at(UNREAD)
        return self.trigger()

    def input_trigger_usage(self):
        return ["trigger"], {}

    # Handoff -----------------------------------------------------------------------------------

    def other_item(self):
        return board_item("Q1", kind="decision", blocks="ENG-1")

    def board_with(self, *items, covered=True):
        """Writes the board, leaves the graph integrated for M1, and returns its text. The retro
        is recorded at the integration when covered, else before it."""
        merged = self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.retro_at(merged if covered else self.base)
        text = (BOARD_HEAD + self.other_item() + "".join(items)).rstrip("\n") + "\n"
        write(self.board, text)
        return text

    def retro_item(self, **fields):
        return board_item("Q5", **dict({"kind": "handoff", "blocks": "M1", "retro": "M1"}, **fields))

    def keep(self, item, covered=True, qid="Q5"):
        self.board_with(item, covered=covered)
        self.file_unchanged(self.board)
        return ["handoff", self.s.project, qid], {}

    def input_handoff_clear(self):
        item = self.retro_item()
        before = self.board_with(item, board_item("Q7", kind="handoff", blocks="M2"))
        self.checks.append(lambda: read(self.board) == before.replace(item, ""))
        return ["handoff", self.s.project, "Q5"], {}

    def input_handoff_keep_answered(self):
        return self.keep(answered(self.retro_item()))

    def input_handoff_keep_answered_late(self):
        write(os.path.join(self.d, "late", "sitecustomize.py"), LATE_ANSWER)
        self.s.env["PYTHONPATH"] = os.pathsep.join(filter(None, (os.path.join(self.d, "late"),
                                                                 self.s.env.get("PYTHONPATH"))))
        self.board_with(self.retro_item())
        self.checks.append(lambda: {i.id: i.answer for i in self.parse_board().items}.get("Q5") == "Hold the retro")
        return ["handoff", self.s.project, "Q5"], {}

    def parse_board(self):
        import board
        return board.parse(read(self.board))

    def input_handoff_keep_kind(self):
        return self.keep(self.retro_item(kind="decision"))

    def input_handoff_keep_no_retro(self):
        return self.keep(board_item("Q5", kind="handoff", blocks="M1"))

    def input_handoff_keep_retro_not_id(self):
        return self.keep(self.retro_item(retro="M1, M2"))

    def input_handoff_keep_due(self):
        return self.keep(self.retro_item(), covered=False)

    def input_handoff_keep_no_transition(self):
        return self.keep(self.retro_item(blocks="M3", retro="M3"))

    def input_handoff_keep_undecided(self):
        self.board_with(self.retro_item())
        self.retro_at(UNREAD)
        self.file_unchanged(self.board)
        return ["handoff", self.s.project, "Q5"], {}

    def input_handoff_all(self):
        item, plain = self.retro_item(), board_item("Q7", kind="handoff", blocks="M2")
        before = self.board_with(item, plain)
        self.checks.append(lambda: read(self.board) == before.replace(item, ""))
        return ["handoff", self.s.project], {}

    def input_handoff_none(self):
        self.board_with()
        self.file_unchanged(self.board)
        return ["handoff", self.s.project], {}

    def block_delete(self):
        blocker = os.path.join(self.d, "not-a-dir")
        write(blocker, "")
        self.s.env["XDG_STATE_HOME"] = blocker

    def input_handoff_all_stops(self):
        self.board_with(board_item("Q3", kind="handoff", blocks="M2"), self.retro_item())
        self.block_delete()
        self.file_unchanged(self.board)
        return ["handoff", self.s.project], {}

    def input_handoff_board_unreadable(self):
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        os.mkdir(self.board)
        return ["handoff", self.s.project, "Q5"], {}

    def input_handoff_missing_item(self):
        return self.keep(self.retro_item(), qid="Q6")

    def input_handoff_delete_fails(self):
        self.board_with(self.retro_item())
        self.block_delete()
        self.file_unchanged(self.board)
        return ["handoff", self.s.project, "Q5"], {}

    def input_handoff_usage(self):
        return ["handoff", self.s.project, "Q1", "x"], {}

    def input_handoff_project_not_directory(self):
        return ["handoff", os.path.join(self.d, "missing")], {}


if __name__ == "__main__":
    unittest.main()
