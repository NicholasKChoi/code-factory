import datetime
import json
import os
import shlex
import shutil
import signal
import subprocess
import sys
import time
import unittest

import ghstub
from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

sys.path.insert(0, os.path.join(PLUGIN_ROOT, "bot"))
import board  # noqa: E402

GRAPH_HEAD = ("| id | title | pr | ticket |\n"
              "|----|-------|----|--------|\n")
T = "projects/test/tickets/ENG-1-a.md"
WINDOW_SOURCES = ("window-tickets", "tickets", "gate-reports", "evidence", "graph-history")

BOOM = "gh api pulls?state=closed&per_page=100&page=1: gh: boom"
FAKE_GH = r'''#!/usr/bin/env bash
d=$RG_TEST_DIR
printf '%s\x1f' "$@" >> "$d/gh-calls"; echo >> "$d/gh-calls"
case "$*" in "pr list"*|*"/pulls?"*) LIST=1 ;; *) LIST= ;; esac
if [ -f "$d/gh-hook.sh" ]; then . "$d/gh-hook.sh"; fi
if [ "$1 $2" = "pr list" ]; then cat "$d/merged" 2>/dev/null; exit 0; fi
if [ -n "$LIST" ]; then cat "$d/closed.json" 2>/dev/null || echo '[]'; exit 0; fi
for a in "$@"; do case $a in repos/*) printf '{"endpoint": "%s"}\n' "$a" ;; esac; done
'''

FAKE_COST = r'''import json, os, sys, time
d = os.environ["RG_TEST_DIR"]
json.dump(sys.argv[1:], open(os.path.join(d, "cost-argv.json"), "w"))
open(os.path.join(d, "cost-started"), "w").write(str(os.getpid()))
hook = os.path.join(d, "cost-hook.py")
if os.path.exists(hook):
    exec(open(hook).read())
print("COST-REPORT")
'''

# Passes every call to git, except two the tests use to order a state change against the run: the
# first `HEAD^{commit}` lookup (the pin) moves the state branch to `late-sha`, leaving the working
# tree alone; with `log-wait` present, `log -p` waits until `committed` exists.
GIT_SHIM = r'''#!/usr/bin/env bash
real=REAL
d=$RG_TEST_DIR
if [[ " $* " == *" HEAD^{commit} "* && ! -e "$d/pinned" ]]; then
  out=$("$real" "$@") || exit $?
  : > "$d/pinned"
  if [ -f "$d/late-sha" ]; then "$real" -C FACTORY update-ref HEAD "$(cat "$d/late-sha")"; fi
  printf '%s\n' "$out"
  exit 0
fi
if [[ -f "$d/log-wait" && " $* " == *" log -p "* ]]; then
  for _ in $(seq 200); do [ -e "$d/committed" ] && break; sleep 0.1; done
fi
exec "$real" "$@"
'''

# Loaded as sitecustomize into the script's python only (it pops its env var, so no process the
# script starts inherits it): logs each fork, killpg, and reap the script makes, in order.
REAP_LOG_HOOK = r'''import os
_log = os.environ.pop("RG_REAP_LOG", None)
if _log:
    _main = os.getpid()
    _fork, _killpg, _waitpid = os.fork, os.killpg, os.waitpid

    def _note(kind, pid):
        if os.getpid() == _main:
            with open(_log, "a") as f:
                f.write("%s %d\n" % (kind, pid))

    def fork():
        pid = _fork()
        if pid:
            _note("fork", pid)
        return pid

    def killpg(pid, sig):
        _note("kill", pid)
        return _killpg(pid, sig)

    def waitpid(pid, options):
        r = _waitpid(pid, options)
        if r[0]:
            _note("reap", r[0])
        return r

    os.fork, os.killpg, os.waitpid = fork, killpg, waitpid
'''


def section(n, marker):
    return f"\n## Rework {n} - 2026-11-01\n\n- {marker}\n"


def alive(pid):
    try:
        with open(f"/proc/{pid}/stat") as f:
            state = f.read().rsplit(")", 1)[1].split()[0]
    except (FileNotFoundError, ProcessLookupError):
        return False
    return state != "Z"


class RetroCase(ScratchCase):
    def setUp(self):
        super().setUp()
        self.d = os.path.join(self.s.root, "rg")
        os.mkdir(self.d)
        self.plugin = os.path.join(self.s.root, "plugin", "scripts")
        os.makedirs(self.plugin)
        for name in ("retro-gather.py", "pr-comments.py", "mdtable.py", "plugin.py", "ghapi.py"):
            shutil.copy(os.path.join(PLUGIN_ROOT, "scripts", name), self.plugin)
        self.write(os.path.join(self.plugin, "drive-cost.py"), FAKE_COST)
        self.write(os.path.join(self.s.root, "bin", "gh"), FAKE_GH, mode=0o755)
        self.s.env["RG_TEST_DIR"] = self.d
        self.f = self.s.factory
        self.write(os.path.join(self.f, "projects", "test", "TASK-GRAPH.md"), GRAPH_HEAD)
        self.s.git("add", "REPO.md", ".gitignore", "projects/test/TASK-GRAPH.md", cwd=self.f)
        self.s.git("commit", "-q", "-m", "init state", cwd=self.f)
        self.bundles = 0

    def write(self, path, text, mode=None):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        if mode:
            os.chmod(path, mode)

    def read(self, path):
        with open(path) as f:
            return f.read()

    def append(self, rel, text):
        with open(os.path.join(self.f, rel), "a") as f:
            f.write(text)

    def commit(self, message, files=None):
        """files: state-dir relative path -> text appended."""
        for rel, text in (files or {}).items():
            os.makedirs(os.path.dirname(os.path.join(self.f, rel)) or self.f, exist_ok=True)
            self.append(rel, text)
            self.s.git("add", rel, cwd=self.f)
        self.s.git("commit", "-q", "--allow-empty", "-m", message, cwd=self.f)
        return self.head()

    def head(self):
        return self.s.git("rev-parse", "HEAD", cwd=self.f)

    def shim_git(self, late_sha=None, log_wait=False):
        real = shutil.which("git")
        self.write(os.path.join(self.s.root, "bin", "git"),
                   GIT_SHIM.replace("REAL", shlex.quote(real)).replace("FACTORY", shlex.quote(self.f)),
                   mode=0o755)
        if late_sha:
            self.write(os.path.join(self.d, "late-sha"), late_sha)
        if log_wait:
            self.write(os.path.join(self.d, "log-wait"), "")

    def late(self, message, files):
        """Commits a state change, then puts HEAD and the working tree back, so the shim lands it
        right after the pin."""
        before = self.head()
        sha = self.commit(message, files)
        self.s.git("reset", "-q", "--hard", before, cwd=self.f)
        self.shim_git(late_sha=sha)
        return sha

    def checkpoint(self, data):
        self.write(os.path.join(self.s.project, "checkpoint.json"),
                   data if isinstance(data, str) else json.dumps(data, indent=2) + "\n")

    def gather(self, *flags, factory=None):
        self.bundles += 1
        bundle = os.path.join(self.s.root, f"bundle-{self.bundles}")
        p = self.cmd("gather", factory or self.f, self.s.project, bundle, *flags)
        return p, bundle

    def cmd(self, *args):
        for name in ("gh-calls", "cost-argv.json"):
            if os.path.exists(os.path.join(self.d, name)):
                os.remove(os.path.join(self.d, name))
        return subprocess.run([sys.executable, os.path.join(self.plugin, "retro-gather.py"), *args],
                              cwd=self.s.code, env=self.s.env, capture_output=True, text=True,
                              timeout=TIMEOUT)

    def ok_gather(self, *flags):
        p, bundle = self.gather(*flags)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p, bundle

    def manifest(self, bundle):
        out = {}
        for line in self.read(os.path.join(bundle, "manifest.txt")).splitlines():
            key, _, rest = line.partition(" ")
            if key == "source":
                name, _, rest = rest.partition(" ")
                out["source " + name] = rest
            else:
                out[key] = rest
        return out

    def source(self, bundle, name):
        status = self.manifest(bundle)["source " + name]
        return self.read(os.path.join(bundle, status.split()[1]))

    def gh_calls(self):
        path = os.path.join(self.d, "gh-calls")
        if not os.path.exists(path):
            return []
        return [line[:-1].split("\x1f") for line in self.read(path).splitlines()]

    def closed(self, *prs):
        """The repo's closed PRs: (number, when it was merged or None)."""
        self.write(os.path.join(self.d, "closed.json"), json.dumps(
            [dict(ghstub.rest_pr(number=n, state="CLOSED"), merged_at=at) for n, at in prs]))

    def comment_fetches(self):
        return [a for call in self.gh_calls() for a in call
                if a.startswith("repos/owner/name/pulls/") and a.endswith("/comments")]

    def cost_argv(self):
        path = os.path.join(self.d, "cost-argv.json")
        return json.loads(self.read(path)) if os.path.exists(path) else None

    def assert_no_collector_ran(self, bundle):
        self.assertEqual((os.path.exists(os.path.join(bundle, "manifest.txt")), self.cost_argv(),
                          self.gh_calls()), (False, None, []))


class RecordTest(RetroCase):
    def test_record_writes_the_gather_pin_after_a_later_state_commit(self):
        self.checkpoint({"openPRs": {"7": {"headSha": "abc", "rerunTally": 1}},
                         "retro": {"lastRun": "2026-11-01", "sha": self.head()[:7]}})
        self.commit("window work", {T: section(1, "x")})
        p, bundle = self.ok_gather()
        pin = self.manifest(bundle)["pin"]
        self.commit("apply edits")
        r = self.cmd("record", self.s.project, bundle)
        self.assertEqual(r.returncode, 0, r.stderr)
        today = datetime.date.today().isoformat()
        self.assertEqual(r.stdout, f"recorded lastRun={today} sha={pin}\n")
        data = json.loads(self.read(os.path.join(self.s.project, "checkpoint.json")))
        self.assertEqual(data, {"openPRs": {"7": {"headSha": "abc", "rerunTally": 1}},
                                "retro": {"lastRun": today, "sha": pin}})

    def test_record_refuses_and_leaves_checkpoint_byte_identical(self):
        p, finished = self.ok_gather()
        unfinished = os.path.join(self.s.root, "unfinished")
        os.mkdir(unfinished)
        self.write(os.path.join(unfinished, "tickets.md"), "")
        cases = (
            ("no manifest", '{"retro": {"lastRun": "2026-11-01", "sha": "abc1234"}}\n', unfinished),
            ("checkpoint is a list", '[1, 2]\n', finished),
            ("checkpoint is not JSON", '{"retro": \n', finished),
            ("retro is not an object", '{"retro": "x"}\n', finished),
        )
        for name, text, bundle in cases:
            with self.subTest(name):
                self.checkpoint(text)
                r = self.cmd("record", self.s.project, bundle)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("checkpoint.json unchanged", r.stderr)
                self.assertEqual(self.read(os.path.join(self.s.project, "checkpoint.json")), text)


class PinTest(RetroCase):
    def test_pin_is_head_before_a_collector_commits(self):
        rel = "projects/test/tickets/ENG-1-a.md"
        self.commit("pinned", {T: section(1, "PINNED")})
        pre = self.head()
        self.shim_git(log_wait=True)
        self.write(os.path.join(self.d, "gh-hook.sh"),
                   'if [ -n "$LIST" ]; then\n'
                   f'  printf "%s" {shlex.quote(section(2, "LATE-gh"))} >> {shlex.quote(os.path.join(self.f, rel))}\n'
                   f'  git -C {shlex.quote(self.f)} commit -qam late-gh\n'
                   '  : > "$RG_TEST_DIR/committed"\nfi\n')
        p, bundle = self.ok_gather()
        self.assertNotEqual(self.head(), pre)
        self.assertIn(f"pin {pre}\n", p.stdout)
        tickets = self.source(bundle, "tickets")
        self.assertIn("PINNED", tickets)
        self.assertNotIn("LATE-gh", tickets)


class PinReadsTest(RetroCase):
    def test_every_state_source_reads_at_the_pin(self):
        t, r = "projects/test/tickets/", "projects/test/reports/"
        pinned = {
            t + "ENG-1-a.md": "# ENG-1: a\n" + section(1, "PINNED-tickets"),
            r + "ENG-1-review-1.md": "PINNED-gate\n",
            r + "ENG-2-rca.md": "PINNED-rca\n",
            t + "ENG-3-b.md": "# ENG-3: b\n\n- **Type**: Bug\n\nPINNED-bug\n",
            r + "run-20261101-0101.md": "issue: PINNED-issue\n",
            "projects/test/retros/20261101.md": "PINNED-retro\n",
            "LESSONS.md": "- PINNED-lesson\n  Retire when: x.\n",
            "projects/test/TASK-GRAPH.md": "| ENG-1 | a | 11 | t |\n",
        }
        self.commit("PINNED-history", pinned)
        late = {k: v.replace("PINNED", "LATE") for k, v in pinned.items() if k != t + "ENG-1-a.md"}
        late[t + "ENG-1-a.md"] = section(2, "LATE-tickets")
        late["projects/test/TASK-GRAPH.md"] = "| ENG-4 | d | 12 | t |\n"
        self.late("LATE-history", late)
        dirty = {k: v.replace("PINNED", "DIRTY") for k, v in pinned.items() if k != t + "ENG-1-a.md"}
        dirty[t + "ENG-1-a.md"] = section(3, "DIRTY-tickets")
        dirty["projects/test/TASK-GRAPH.md"] = "| ENG-5 | e | 13 | t |\n"
        for key, text in dirty.items():
            self.append(key, text)
        p, bundle = self.ok_gather()
        self.assertEqual(self.manifest(bundle)["pin"], self.s.git("rev-parse", "HEAD~1", cwd=self.f))
        rows = (("tickets", "tickets"), ("gate-reports", "gate"), ("evidence", "rca"),
                ("evidence", "bug"), ("evidence", "issue"), ("graph-history", "history"),
                ("priors", "retro"), ("priors", "lesson"))
        for name, marker in rows:
            with self.subTest(marker):
                text = self.source(bundle, name)
                self.assertIn("PINNED-" + marker, text)
                self.assertNotIn("LATE-" + marker, text)
                self.assertNotIn("DIRTY-" + marker, text)
        with self.subTest("task-graph"):
            self.assertEqual(self.comment_fetches(), ["repos/owner/name/pulls/11/comments"])


class SinceShaTest(RetroCase):
    def test_ranges_start_at_the_since_sha_and_end_at_the_pin(self):
        rel = T
        self.commit("before-commit", {rel: section(1, "BEFORE")})
        since = self.commit("since-commit", {rel: section(2, "AT-SINCE")})
        self.commit("between-commit", {rel: section(3, "BETWEEN")})
        self.late("after-commit", {rel: section(4, "AFTER")})
        p, bundle = self.ok_gather("--since-sha", since[:8])
        tickets, history = self.source(bundle, "tickets"), self.source(bundle, "graph-history")
        self.assertIn("BETWEEN", tickets)
        for absent in ("BEFORE", "AT-SINCE", "AFTER"):
            self.assertNotIn(absent, tickets)
        self.assertEqual([ln.split(" ", 1)[1] for ln in history.splitlines()], ["between-commit"])
        self.assertIn(f"since-sha {since}\n", p.stdout)

    def test_since_sha_equal_to_the_pin_is_an_empty_window(self):
        self.commit("work", {T: section(1, "X"), "projects/test/reports/ENG-1-rca.md": "rca\n"})
        p, bundle = self.ok_gather("--since-sha", self.head())
        for name in WINDOW_SOURCES:
            with self.subTest(name):
                self.assertTrue(self.manifest(bundle)["source " + name].startswith("ok "))
                self.assertEqual(self.source(bundle, name), "")

    def test_bad_since_sha_exits_1_before_any_collector(self):
        tree = self.s.git("rev-parse", "HEAD^{tree}", cwd=self.f)
        side = self.s.git("commit-tree", "-m", "side", tree, cwd=self.f)
        self.commit("work", {T: section(1, "X")})
        for name, sha, reason in (("not an ancestor", side, "not an ancestor of the pin"),
                                  ("does not resolve", "0badc0de", "does not resolve")):
            with self.subTest(name):
                p, bundle = self.gather("--since-sha", sha)
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertIn(reason, p.stderr)
                self.assert_no_collector_ran(bundle)


class WindowStartTest(RetroCase):
    def setUp(self):
        super().setUp()
        rel = T
        self.first = self.commit("first", {rel: section(1, "FIRST")})
        self.second = self.commit("second", {rel: section(2, "SECOND")})
        self.commit("third", {rel: section(3, "THIRD")})

    def window(self, p, bundle):
        m = self.manifest(bundle)
        self.assertIn(f"since-date {m['since-date']}\nsince-sha {m['since-sha']}\n", p.stdout)
        return m["since-date"], m["since-sha"]

    def test_checkpoint_gives_the_since_date_and_the_range_start(self):
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "sha": self.first[:7]}})
        p, bundle = self.ok_gather()
        self.assertEqual(self.window(p, bundle), ("2026-11-02", self.first))
        self.assertEqual(self.cost_argv(), [self.s.project, "--since", "2026-11-02"])
        tickets = self.source(bundle, "tickets")
        self.assertNotIn("FIRST", tickets)
        self.assertIn("SECOND", tickets)

    def test_no_retro_window_is_the_whole_history_without_since(self):
        for name, data in (("no retro key", {"openPRs": {}}), ("empty retro", {"retro": {}}),
                           ("no checkpoint", None)):
            with self.subTest(name):
                if data is None:
                    os.remove(os.path.join(self.s.project, "checkpoint.json"))
                else:
                    self.checkpoint(data)
                p, bundle = self.ok_gather()
                self.assertEqual(self.window(p, bundle), ("none", "none"))
                self.assertEqual(self.cost_argv(), [self.s.project])
                self.assertIn("FIRST", self.source(bundle, "tickets"))

    def test_each_flag_overrides_its_checkpoint_value(self):
        self.checkpoint({"retro": {"lastRun": "2026-11-02", "sha": self.first}})
        for flags, want in ((("--since-date", "2026-11-05"), ("2026-11-05", self.first)),
                            (("--since-sha", self.second[:9]), ("2026-11-02", self.second)),
                            (("--since-sha", self.second, "--since-date", "2026-11-06"),
                             ("2026-11-06", self.second))):
            with self.subTest(flags):
                p, bundle = self.ok_gather(*flags)
                self.assertEqual(self.window(p, bundle), want)
                self.assertEqual(self.cost_argv(), [self.s.project, "--since", want[0]])

    def test_both_flags_skip_an_unreadable_checkpoint(self):
        self.checkpoint("{not json")
        p, bundle = self.ok_gather("--since-sha", self.second, "--since-date", "2026-11-06")
        self.assertEqual(self.window(p, bundle), ("2026-11-06", self.second))

    def test_rejected_forms_exit_1_naming_the_field(self):
        sha = self.first
        cases = (
            ("lastRun without sha", {"retro": {"lastRun": "2026-11-02"}}, "retro.sha"),
            ("sha without lastRun", {"retro": {"sha": sha}}, "retro.lastRun"),
            ("lastRun not a date", {"retro": {"lastRun": "2026/11/02", "sha": sha}}, "retro.lastRun"),
            ("lastRun not a real date", {"retro": {"lastRun": "2026-13-40", "sha": sha}}, "retro.lastRun"),
            ("lastRun a number", {"retro": {"lastRun": 20261102, "sha": sha}}, "retro.lastRun"),
            ("sha a number", {"retro": {"lastRun": "2026-11-02", "sha": 1234567}}, "retro.sha"),
            ("unknown key", {"retro": {"lastRun": "2026-11-02", "sha": sha, "at": 1}}, "retro.at"),
            ("retro not an object", {"retro": "2026-11-02"}, "retro is not an object"),
            ("unreadable JSON", "{not json", "unreadable JSON"),
        )
        for name, data, field in cases:
            with self.subTest(name):
                self.checkpoint(data)
                p, bundle = self.gather()
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertIn(field, p.stderr)
                self.assert_no_collector_ran(bundle)

    def test_bad_since_date_flag_exits_1(self):
        p, bundle = self.gather("--since-date", "11/02/2026")
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("--since-date", p.stderr)
        self.assert_no_collector_ran(bundle)


class PrCommentsTest(RetroCase):
    def test_union_of_graph_and_merged_prs_each_fetched_once(self):
        self.commit("graph", {"projects/test/TASK-GRAPH.md": "| ENG-1 | a | 11 | t |\n| ENG-2 | b | 12 | t |\n"
                                                            "| ENG-3 | c |  | t |\n"})
        self.closed((12, "2026-11-02T00:00:00Z"), (20, "2026-11-05T10:00:00Z"), (21, "2026-11-01T23:59:59Z"),
                    (22, None))
        p, bundle = self.ok_gather("--since-date", "2026-11-02")
        self.assertEqual(sorted(self.comment_fetches()),
                         [f"repos/owner/name/pulls/{n}/comments" for n in (11, 12, 20)])
        self.assertIn('{"endpoint": "repos/owner/name/pulls/20/comments"}',
                      self.source(bundle, "pr-comments"))

    def test_a_pr_comments_py_alone_runs_and_its_output_is_the_source(self):
        argv = os.path.join(self.d, "stub-argv")
        self.write(os.path.join(self.plugin, "pr-comments.py"),
                   "import json, sys\nopen(%r, 'w').write(json.dumps(sys.argv[1:]))\n"
                   "print('{\"stub\": 1}')\n" % argv)
        self.commit("graph", {"projects/test/TASK-GRAPH.md": "| ENG-1 | a | 11 | t |\n"})
        self.closed((20, "2026-11-05T10:00:00Z"))
        p, bundle = self.ok_gather()
        self.assertEqual(json.loads(self.read(argv)), ["github.com/owner/name", "11", "20"])
        self.assertEqual(self.source(bundle, "pr-comments"), '{"stub": 1}\n')

    def test_no_since_date_lists_every_merged_pr(self):
        self.closed((20, "2026-11-05T10:00:00Z"), (21, "2020-01-01T00:00:00Z"), (22, None))
        self.ok_gather()
        self.assertEqual(sorted(self.comment_fetches()),
                         [f"repos/owner/name/pulls/{n}/comments" for n in (20, 21)])


class ConcurrencyTest(RetroCase):
    def test_gh_waits_on_the_cost_source_and_the_run_finishes(self):
        self.write(os.path.join(self.d, "gh-hook.sh"),
                   'for _ in $(seq 150); do [ -e "$RG_TEST_DIR/cost-started" ] && break; sleep 0.1; done\n'
                   '[ -e "$RG_TEST_DIR/cost-started" ] || { echo "cost never started" >&2; exit 9; }\n')
        p, bundle = self.ok_gather()
        self.assertEqual(self.manifest(bundle)["source pr-comments"], "ok pr-comments.jsonl")


class FailureTest(RetroCase):
    def test_a_failed_source_leaves_the_others_complete(self):
        self.commit("work", {T: section(1, "PINNED")})
        self.write(os.path.join(self.d, "gh-hook.sh"), 'echo "gh: boom" >&2\nexit 3\n')
        p, bundle = self.ok_gather()
        m = self.manifest(bundle)
        self.assertEqual(m["source pr-comments"], "failed pr-comments.jsonl exit=1 stderr=" + BOOM)
        self.assertIn("source pr-comments failed pr-comments.jsonl exit=1 stderr=%s\n" % BOOM, p.stdout)
        self.assertEqual(self.source(bundle, "pr-comments"), "failed: exit 1\n%s\n" % BOOM)
        for name in ("window-tickets", "tickets", "gate-reports", "evidence", "graph-history",
                     "priors", "cost"):
            self.assertTrue(m["source " + name].startswith("ok "), name)
        self.assertIn("PINNED", self.source(bundle, "tickets"))
        self.assertEqual(self.source(bundle, "cost"), "COST-REPORT\n")

    def test_a_state_dir_that_is_not_a_git_repo_exits_3(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        self.write(os.path.join(plain, "REPO.md"), self.read(os.path.join(self.f, "REPO.md")))
        p, bundle = self.gather(factory=plain)
        self.assertEqual(p.returncode, 3, p.stdout + p.stderr)
        self.assertIn("cannot take the pin", p.stderr)
        self.assert_no_collector_ran(bundle)

    def test_a_process_a_failed_source_left_is_stopped(self):
        self.write(os.path.join(self.d, "cost-hook.py"),
                   'import subprocess\n'
                   'k = subprocess.Popen(["sleep", "60"], stdin=subprocess.DEVNULL, '
                   'stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n'
                   'open(os.path.join(d, "stray-pid"), "w").write(str(k.pid))\n'
                   'sys.stderr.write("cost failed\\n")\nsys.exit(5)\n')
        p, bundle = self.ok_gather()
        stray = int(self.read(os.path.join(self.d, "stray-pid")))
        self.addCleanup(lambda: alive(stray) and os.kill(stray, signal.SIGKILL))
        self.assertEqual(self.manifest(bundle)["source cost"], "failed cost.md exit=5 stderr=cost failed")
        self.assertFalse(alive(stray))


class UsageTest(RetroCase):
    def test_usage_errors_exit_2_without_a_manifest(self):
        full = os.path.join(self.s.root, "full")
        self.write(os.path.join(full, "x"), "")
        cases = (
            ("unknown flag", ["gather", self.f, self.s.project, os.path.join(self.s.root, "b1"), "--since", "x"]),
            ("missing argument", ["gather", self.f, self.s.project]),
            ("flag without value", ["gather", self.f, self.s.project, os.path.join(self.s.root, "b2"), "--since-sha"]),
            ("bundle dir not empty", ["gather", self.f, self.s.project, full]),
            ("unknown subcommand", ["collect", self.f]),
        )
        for name, args in cases:
            with self.subTest(name):
                p = self.cmd(*args)
                self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
                self.assertIn("retro-gather.py", p.stderr)
                self.assertEqual(p.stdout, "")
                self.assertIsNone(self.cost_argv())


class InterruptTest(RetroCase):
    def test_term_stops_every_collector_and_writes_no_manifest(self):
        self.write(os.path.join(self.d, "gh-hook.sh"), 'echo $$ > "$RG_TEST_DIR/gh-pid"\nexec sleep 60\n')
        self.write(os.path.join(self.d, "cost-hook.py"), "time.sleep(60)\n")
        bundle = os.path.join(self.s.root, "bundle-term")
        proc = subprocess.Popen([sys.executable, os.path.join(self.plugin, "retro-gather.py"), "gather",
                                 self.f, self.s.project, bundle], cwd=self.s.code, env=self.s.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
        self.addCleanup(lambda: proc.poll() is None and os.killpg(proc.pid, signal.SIGKILL))
        pids = []
        for name in ("gh-pid", "cost-started"):
            path = os.path.join(self.d, name)
            deadline = time.time() + TIMEOUT
            while not (os.path.exists(path) and self.read(path).strip()) and time.time() < deadline:
                time.sleep(0.05)
            pids.append(int(self.read(path)))
        for pid in pids:
            self.addCleanup(lambda pid=pid: alive(pid) and os.kill(pid, signal.SIGKILL))
        proc.send_signal(signal.SIGTERM)
        out, err = proc.communicate(timeout=TIMEOUT)
        self.assertEqual((proc.returncode, "interrupted" in err,
                          os.path.exists(os.path.join(bundle, "manifest.txt"))), (4, True, False), out + err)
        deadline = time.time() + 5
        while any(alive(p) for p in pids) and time.time() < deadline:
            time.sleep(0.05)
        self.assertEqual([p for p in pids if alive(p)], [])


class RunShapeTest(RetroCase):
    def test_an_open_stdin_pipe_that_never_ends_does_not_hang_the_run(self):
        self.write(os.path.join(self.d, "cost-hook.py"), "sys.stdin.read()\n")
        bundle = os.path.join(self.s.root, "bundle-stdin")
        proc = subprocess.Popen([sys.executable, os.path.join(self.plugin, "retro-gather.py"), "gather",
                                 self.f, self.s.project, bundle], cwd=self.s.code, env=self.s.env,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True)
        self.addCleanup(lambda: proc.poll() is None and os.killpg(proc.pid, signal.SIGKILL))
        self.addCleanup(proc.stdin.close)
        try:
            code = proc.wait(timeout=TIMEOUT // 2)
        except subprocess.TimeoutExpired:
            code = None
        self.assertEqual(code, 0, "gather did not finish with its stdin open")
        self.assertIn("source cost ok cost.md\n", proc.stdout.read())

    def test_the_working_directory_does_not_change_the_result(self):
        first, _ = self.ok_gather()
        bundle = os.path.join(self.s.root, "bundle-elsewhere")
        elsewhere = subprocess.run([sys.executable, os.path.join(self.plugin, "retro-gather.py"), "gather",
                                    self.f, self.s.project, bundle], cwd=self.s.root, env=self.s.env,
                                   capture_output=True, text=True, timeout=TIMEOUT)
        self.assertEqual(elsewhere.returncode, 0, elsewhere.stderr)
        self.assertEqual(elsewhere.stdout, first.stdout)


class ReapTest(RetroCase):
    """A reaped pid can be reused by an unrelated process, so no collector's group is killed after
    its reap."""

    def setUp(self):
        super().setUp()
        hook = os.path.join(self.s.root, "reap-hook")
        self.write(os.path.join(hook, "sitecustomize.py"), REAP_LOG_HOOK)
        self.log = os.path.join(self.d, "reap-log")
        self.s.env["PYTHONPATH"] = os.pathsep.join(filter(None, (hook, self.s.env.get("PYTHONPATH"))))
        self.s.env["RG_REAP_LOG"] = self.log

    def events(self):
        if not os.path.exists(self.log):
            return []
        return [(kind, int(pid)) for kind, pid in map(str.split, self.read(self.log).splitlines())]

    def kills_after_reap(self):
        reaped, late = set(), []
        for kind, pid in self.events():
            if kind == "reap":
                reaped.add(pid)
            elif kind == "kill" and pid in reaped:
                late.append(pid)
        return late

    def test_each_collector_group_is_killed_before_its_reap(self):
        self.ok_gather()
        forks = {pid for kind, pid in self.events() if kind == "fork"}
        self.assertEqual(len(forks), 8)
        self.assertEqual({pid for kind, pid in self.events() if kind == "kill"}, forks)
        self.assertEqual(self.kills_after_reap(), [])

    def test_term_kills_no_reaped_collector(self):
        self.write(os.path.join(self.d, "gh-hook.sh"), f"exec sleep {3 * TIMEOUT}\n")
        self.write(os.path.join(self.d, "cost-hook.py"), f"time.sleep({3 * TIMEOUT})\n")
        proc = subprocess.Popen([sys.executable, os.path.join(self.plugin, "retro-gather.py"), "gather",
                                 self.f, self.s.project, os.path.join(self.s.root, "bundle-reap")],
                                cwd=self.s.code, env=self.s.env, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, start_new_session=True)
        self.addCleanup(lambda: proc.poll() is None and os.killpg(proc.pid, signal.SIGKILL))

        def reaped_collectors():
            events = self.events()
            forks = {pid for kind, pid in events if kind == "fork"}
            return [pid for kind, pid in events if kind == "reap" and pid in forks]

        deadline = time.time() + TIMEOUT
        while not reaped_collectors() and time.time() < deadline:
            time.sleep(0.05)
        self.assertNotEqual(reaped_collectors(), [])
        proc.send_signal(signal.SIGTERM)
        out, err = proc.communicate(timeout=TIMEOUT)
        self.assertEqual(proc.returncode, 4, out + err)
        self.assertEqual(self.kills_after_reap(), [])


class LabelsTest(RetroCase):
    def test_lessons_with_retire_when_and_sections_from_every_project(self):
        lessons = ("<!-- Each entry:\n- <the rule>\n  Retire when: <the merge> -->\n\n"
                   "- RETIRING rule\n  Why: x\n  Retire when: y lands.\n\n"
                   "- KEPT rule\n  Why: x\n  Paths: scripts/**\n")
        self.commit("work", {"LESSONS.md": lessons, T: section(1, "IN-TEST"),
                             "projects/other/tickets/OTH-2-b.md": section(1, "IN-OTHER")})
        p, bundle = self.ok_gather()
        priors = self.source(bundle, "priors")
        self.assertIn("RETIRING rule", priors)
        self.assertNotIn("KEPT rule", priors)
        self.assertNotIn("<the rule>", priors)
        tickets = self.source(bundle, "tickets")
        for slug, path, marker in (("test", "projects/test/tickets/ENG-1-a.md", "IN-TEST"),
                                   ("other", "projects/other/tickets/OTH-2-b.md", "IN-OTHER")):
            with self.subTest(slug):
                headers = [ln for ln in tickets.splitlines() if ln.startswith(f"=== {slug} {path} ")]
                self.assertEqual(len(headers), 1, tickets)
                body = tickets.split(headers[0], 1)[1].split("\n=== ", 1)[0]
                self.assertIn(marker, body)


WT_HEAD = ("| id | title | status | reworkCount | pr | ticket |\n"
           "|----|-------|--------|-------------|----|--------|\n")


def wt_rows(*rows):
    return WT_HEAD + "".join("| %s |\n" % " | ".join(r) for r in rows)


class WindowTicketsTest(RetroCase):
    def put(self, message, files):
        """files: state-dir relative path -> full text (replacing the file)."""
        for rel, text in files.items():
            self.write(os.path.join(self.f, rel), text)
            self.s.git("add", rel, cwd=self.f)
        self.s.git("commit", "-q", "-m", message, cwd=self.f)
        return self.head()

    def test_every_ticket_the_window_touched_from_every_project(self):
        g, a = "projects/test/TASK-GRAPH.md", "projects/test/ARCHIVE.md"
        og, t, r = "projects/other/TASK-GRAPH.md", "projects/test/tickets/", "projects/test/reports/"
        since = self.put("before", {
            g: wt_rows(("ENG-1", "a", "in_progress", "", "", ""), ("ENG-2", "b", "integrated", "", "12", ""),
                       ("ENG-5", "e", "integrated", "", "15", "")),
            og: wt_rows(("OTH-1", "o", "integrated", "", "", "")),
            t + "ENG-1-a.md": "# ENG-1: a\n", t + "ENG-5-e.md": "# ENG-5: e\n",
            r + "ENG-5-review-1.md": "BEFORE-ENG-5-gate\n"})
        self.put("window", {
            g: wt_rows(("ENG-1", "a", "integrated", "1", "11", ""), ("ENG-3", "c", "ready", "", "", ""),
                       ("ENG-5", "e", "integrated", "", "15", "")),
            a: wt_rows(("ENG-2", "b", "integrated", "", "12", "")),
            t + "ENG-1-a.md": "# ENG-1: a\n" + section(1, "R") + "\n## Re-spec 1 - x\n\n- S\n",
            t + "ENG-4-d.md": "# ENG-4: d\n",
            r + "ENG-1-review-1.md": "ENG-1-gate\n", r + "ENG-4-review-1.md": "ENG-4-gate\n"})
        self.late("after", {og: "| OTH-2 | late | ready | | | |\n"})
        p, bundle = self.ok_gather("--since-sha", since)
        self.assertEqual(self.source(bundle, "window-tickets").splitlines(), [
            "test ENG-1 status=integrated pr=11 reworkCount=1 rework=1 respec=1 ticket=%sENG-1-a.md" % t,
            "test ENG-3 status=ready pr=- reworkCount=- rework=0 respec=0 ticket=none",
            "test ENG-4 status=none pr=- reworkCount=- rework=0 respec=0 ticket=%sENG-4-d.md" % t,
        ])
        gates = self.source(bundle, "gate-reports")
        self.assertIn("ENG-1-gate", gates)
        self.assertIn("ENG-4-gate", gates)
        self.assertNotIn("ENG-5-gate", gates)

    def test_no_since_sha_lists_every_row(self):
        self.put("work", {"projects/test/TASK-GRAPH.md": wt_rows(("ENG-1", "a", "integrated", "", "", "")),
                          "projects/other/ARCHIVE.md": wt_rows(("OTH-1", "o", "discarded", "", "", ""))})
        p, bundle = self.ok_gather()
        self.assertEqual([ln.split(" status=")[0] for ln in self.source(bundle, "window-tickets").splitlines()],
                         ["other OTH-1", "test ENG-1"])

    def test_a_malformed_row_at_the_pin_fails_the_source(self):
        self.put("work", {"projects/test/TASK-GRAPH.md": wt_rows(("ENG-1", "a|b", "integrated", "", "", ""))})
        p, bundle = self.ok_gather()
        self.assertTrue(self.manifest(bundle)["source window-tickets"].startswith("failed "))
        self.assertTrue(self.manifest(bundle)["source tickets"].startswith("ok "))


GRAPH_COLS = ("id", "title", "milestone", "status")


def graph_text(rows, cols=GRAPH_COLS, pad=0):
    """A TASK-GRAPH.md table; rows are (id, title, milestone, status) tuples, written in cols order."""
    def line(cells):
        return "| " + " | ".join(c.ljust(pad) for c in cells) + " |\n"
    order = [GRAPH_COLS.index(c) for c in cols]
    return ("# Graph\n\n" + line(cols) + "|" + "|".join("---" for _ in cols) + "|\n"
            + "".join(line([r[i] for i in order]) for r in rows))


class DueCase(RetroCase):
    GRAPH = "projects/test/TASK-GRAPH.md"

    def put_graph(self, rows, message="graph", date="2026-11-01T12:00:00", **fmt):
        """Overwrites the graph with rows and commits it at date; returns the commit."""
        self.write(os.path.join(self.f, self.GRAPH), graph_text(rows, **fmt))
        self.s.git("add", self.GRAPH, cwd=self.f)
        env = dict(self.s.env)
        self.s.env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        try:
            self.s.git("commit", "-q", "-m", message, cwd=self.f)
        finally:
            self.s.env = env
        return self.head()

    def retro_at(self, sha, **extra):
        self.checkpoint({"retro": dict({"lastRun": "2026-11-01", "sha": sha}, **extra)})

    def answer(self, *args):
        p = self.cmd(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(len(p.stdout.splitlines()), 1, p.stdout)
        return p.stdout

    def due(self, milestone="M1"):
        return self.answer("due", self.s.project, milestone)

    def assert_due(self, word, milestone="M1"):
        out = self.due(milestone)
        self.assertTrue(out.startswith("due: %s " % word), out)
        return out


class DueTest(DueCase):
    def test_integration_after_the_retro_on_the_same_day_is_due_until_record_covers_it(self):
        retro = self.put_graph([("ENG-1", "a", "M1", "in_review")], "retro pin", "2026-11-01T09:00:00")
        merged = self.put_graph([("ENG-1", "a", "M1", "integrated")], "merged", "2026-11-01T11:00:00")
        self.retro_at(retro)
        self.assert_due("yes")
        with self.subTest("retro.sha equal to the integration commit"):
            self.retro_at(merged)
            self.assert_due("no")
        with self.subTest("record pins a later commit"):
            self.retro_at(retro)
            self.commit("later work")
            p, bundle = self.ok_gather()
            r = self.cmd("record", self.s.project, bundle)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assert_due("no")

    def test_every_transition_must_be_covered(self):
        cases = (
            ("a later row integrated after retro.sha",
             [[("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M1", "ready")],
              [("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M1", "integrated")]]),
            ("a row reopened and integrated again after retro.sha",
             [[("ENG-1", "a", "M1", "integrated")], [("ENG-1", "a", "M1", "rework")],
              [("ENG-1", "a", "M1", "integrated")]]),
        )
        for name, versions in cases:
            with self.subTest(name):
                first = self.put_graph(versions[0], "first")
                self.retro_at(first)
                for rows in versions[1:]:
                    self.put_graph(rows, "later")
                self.assert_due("yes")
                self.retro_at(self.head())
                self.assert_due("no")
                self.put_graph([], "clear")

    def test_a_reformat_only_commit_is_not_a_transition(self):
        rows = [("ENG-1", "t1", "M1", "integrated"), ("ENG-2", "t2", "M2", "ready")]
        sha = self.put_graph(rows, "integrated")
        self.retro_at(sha)
        self.assert_due("no")
        self.put_graph(rows[::-1], "reformat", cols=("title", "id", "milestone", "status"), pad=12)
        self.assert_due("no")

    def test_a_row_integrated_only_in_the_working_tree_is_due_at_head(self):
        self.put_graph([("ENG-1", "a", "M1", "in_review")])
        self.retro_at(self.head())
        self.assert_due("no")
        self.write(os.path.join(self.f, self.GRAPH), graph_text([("ENG-1", "a", "M1", "integrated")]))
        self.assertIn("working tree", self.assert_due("yes"))

    def test_history_counts_archived_rows_and_a_never_integrated_milestone_is_not_due(self):
        self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M3", "in_progress")])
        self.put_graph([("ENG-2", "b", "M3", "in_progress")], "archive ENG-1")
        self.retro_at(self.s.git("rev-list", "--max-parents=0", "HEAD", cwd=self.f))
        self.assert_due("yes")
        self.assertIn("no integrated transition", self.assert_due("no", "M3"))

    def test_without_a_retro_sha_due_follows_whether_a_transition_exists(self):
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        for name, data in (("no checkpoint", None), ("empty retro", {"retro": {}})):
            for milestone, word in (("M1", "yes"), ("M2", "no")):
                with self.subTest(name, milestone=milestone):
                    path = os.path.join(self.s.project, "checkpoint.json")
                    if data is None:
                        if os.path.exists(path):
                            os.remove(path)
                    else:
                        self.checkpoint(data)
                    self.assertIn("no retro was recorded", self.assert_due(word, milestone))

    def test_undecided_exits_1_with_no_due_line(self):
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        for name, data, reason in (
                ("lastRun alone", {"retro": {"lastRun": "2026-11-01"}}, "retro.sha"),
                ("sha does not resolve", {"retro": {"lastRun": "2026-11-01", "sha": "0badc0de"}},
                 "does not resolve")):
            with self.subTest(name):
                self.checkpoint(data)
                p = self.cmd("due", self.s.project, "M1")
                self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
                self.assertIn(reason, p.stderr)
                self.assertNotIn("due:", p.stdout)


class StateShaAliasTest(DueCase):
    def setUp(self):
        super().setUp()
        self.first = self.put_graph([("ENG-1", "a", "M1", "integrated")], "first")
        self.second = self.put_graph([("ENG-1", "a", "M1", "integrated"),
                                      ("ENG-2", "b", "M1", "integrated")], "second")

    def test_state_sha_is_the_window_start_and_sha_wins_over_it(self):
        for name, retro, start in (
                ("stateSha alone", {"lastRun": "2026-11-01", "stateSha": self.first}, self.first),
                ("both", {"lastRun": "2026-11-01", "stateSha": self.first, "sha": self.second},
                 self.second)):
            with self.subTest(name):
                self.checkpoint({"retro": retro})
                p, bundle = self.ok_gather()
                self.assertEqual(self.manifest(bundle)["since-sha"], start)
                self.assert_due("yes" if start == self.first else "no")

    def test_record_replaces_state_sha_with_sha_and_keeps_other_keys(self):
        self.checkpoint({"openPRs": {"7": {"headSha": "abc"}},
                         "retro": {"lastRun": "2026-11-01", "stateSha": self.first}})
        p, bundle = self.ok_gather()
        r = self.cmd("record", self.s.project, bundle)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(self.read(os.path.join(self.s.project, "checkpoint.json")))
        self.assertEqual(data, {"openPRs": {"7": {"headSha": "abc"}},
                                "retro": {"lastRun": datetime.date.today().isoformat(),
                                          "sha": self.manifest(bundle)["pin"]}})


def milestones_text(*sections):
    """sections: (id, [criterion statuses]); an empty list writes a table with no filled row."""
    out = "# P: Milestones\n\n"
    for mid, statuses in sections:
        out += (f"## {mid}: outcome of {mid}\n\n### Exit criteria\n\n"
                "| id | criterion | kind | covered by | status |\n|----|----|----|----|----|\n")
        out += "".join(f"| {mid}.{n} | c | code | | {s} |\n" for n, s in enumerate(statuses, 1))
        out += "\n### Delivery sequence\n\n1.\n\n"
    return out


class TriggerTest(DueCase):
    def setUp(self):
        super().setUp()
        self.base = self.head()

    def milestones(self, *sections):
        self.write(os.path.join(self.s.project, "MILESTONES.md"), milestones_text(*sections))

    def trigger(self):
        return self.answer("trigger", self.s.project)

    def test_opening_checks_the_previous_milestone(self):
        self.milestones(("M1", ["done", "done"]), ("M2", ["open"]))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.retro_at(self.base)
        self.assertEqual(self.due("M2").split()[:2], ["due:", "no"])
        self.assertTrue(self.trigger().startswith("retro: yes M1 opening "))

    def test_closing_checks_the_active_milestone(self):
        self.milestones(("M1", ["done"]), ("M2", ["done"]))
        self.retro_at(self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "ready")]))
        self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "integrated")])
        self.assertEqual(self.due("M1").split()[:2], ["due:", "no"])
        self.assertTrue(self.trigger().startswith("retro: yes M2 closing "))

    def test_checkpoint_milestone_id_wins_over_the_first_section_not_done(self):
        self.milestones(("M1", ["open"]), ("M2", ["done"]))
        self.put_graph([("ENG-2", "b", "M2", "integrated")])
        self.retro_at(self.base)
        self.assertTrue(self.trigger().startswith("retro: no "))
        self.checkpoint({"milestone": {"id": "M2", "stage": "3 tickets"},
                         "retro": {"lastRun": "2026-11-01", "sha": self.base}})
        self.assertTrue(self.trigger().startswith("retro: yes M2 closing "))

    def test_opening_without_a_previous_milestone_with_every_criterion_done_is_no(self):
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        for name, sections, checked in (
                ("previous has a criterion not done", [("M1", ["done", "open"]), ("M2", [])], "M1"),
                ("no previous section", [("M2", ["open"]), ("M1", ["done"])], None)):
            with self.subTest(name):
                self.milestones(*sections)
                self.checkpoint({"milestone": {"id": "M2"},
                                 "retro": {"lastRun": "2026-11-01", "sha": self.base}})
                self.assertEqual(self.due("M1").split()[:2], ["due:", "yes"])
                out = self.trigger()
                self.assertTrue(out.startswith("retro: no "), out)
                self.assertIn("M2", out)
                if checked:
                    self.assertIn(checked, out)

    def test_an_escaped_pipe_in_a_criterion_does_not_shift_its_status(self):
        self.milestones(("M1", ["done"]), ("M2", ["done"]))
        path = os.path.join(self.s.project, "MILESTONES.md")
        with open(path) as f:
            text = f.read().replace("| M1.1 | c |", "| M1.1 | `a \\| b` |")
        self.write(path, text)
        self.retro_at(self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "ready")]))
        self.put_graph([("ENG-1", "a", "M1", "integrated"), ("ENG-2", "b", "M2", "integrated")])
        self.assertTrue(self.trigger().startswith("retro: yes M2 closing "))

    def test_an_unescaped_pipe_in_a_criterion_exits_1_naming_the_line(self):
        self.milestones(("M1", ["done"]), ("M2", ["done"]))
        path = os.path.join(self.s.project, "MILESTONES.md")
        with open(path) as f:
            text = f.read().replace("| M1.1 | c |", "| M1.1 | `a | b` |")
        self.write(path, text)
        self.put_graph([("ENG-2", "b", "M2", "integrated")])
        p = self.cmd("trigger", self.s.project)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("MILESTONES.md: line 9", p.stderr)
        self.assertNotIn("retro:", p.stdout)

    def test_undecided_trigger_exits_1_and_never_says_no(self):
        self.milestones(("M1", ["done"]))
        self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.retro_at("0badc0de")
        p = self.cmd("trigger", self.s.project)
        self.assertEqual(p.returncode, 1, p.stdout + p.stderr)
        self.assertIn("does not resolve", p.stderr)
        self.assertNotIn("retro:", p.stdout)


BOARD_HEAD = "# P: Questions\n\nnext: Q9\n\n"


def board_item(qid, **fields):
    return (f"## {qid}: Run the retro\n" + "".join(f"{k}: {v}\n" for k, v in fields.items())
            + "\nbody\n\n### Answer\n\n")


def answered(item, text="Not yet"):
    return item.replace("### Answer\n\n", "### Answer\n%s\n\n" % text)


# Stands in for the scratch plugin's board.py: importable as `board` (it re-exports the real module,
# board_real.py beside it), and run as a script it first records an answer on the item through the
# real locked write, then runs the real command, so the answer lands after handoff's own read.
LATE_ANSWER_BOARD = r'''import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_real
from board_real import *  # noqa: F401,F403

if __name__ == "__main__":
    path, qid = sys.argv[1], sys.argv[3]
    board_real.update(path, lambda b: board_real.set_answer(b, qid, "Hold the retro", "late"))
    sys.exit(board_real.main(sys.argv[1:]))
'''


class HandoffTest(DueCase):
    def setUp(self):
        super().setUp()
        bot = os.path.join(self.s.root, "plugin", "bot")
        os.makedirs(bot)
        shutil.copy(os.path.join(PLUGIN_ROOT, "bot", "board.py"), bot)
        self.base = self.head()
        self.merged = self.put_graph([("ENG-1", "a", "M1", "integrated")])
        self.board = os.path.join(self.s.project, "QUESTIONS.md")
        self.other = board_item("Q1", kind="decision", blocks="ENG-1")

    def handoff(self, item, qid="Q5"):
        """Writes a board with item between two others, runs handoff, returns (process, before)."""
        text = (BOARD_HEAD + self.other + item
                + board_item("Q7", kind="handoff", blocks="M2")).rstrip("\n") + "\n"
        self.write(self.board, text)
        return self.cmd("handoff", self.s.project, qid), text

    def assert_keep(self, item, qid="Q5"):
        p, before = self.handoff(item, qid)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(p.stdout.startswith("handoff: keep %s" % qid), p.stdout)
        self.assertEqual(self.read(self.board), before)
        return p.stdout

    def test_a_retro_handoff_is_kept_while_due_and_deleted_once_covered(self):
        retro = board_item("Q5", kind="handoff", blocks="M1 (Ship it, then rest)", retro="M1")
        self.retro_at(self.base)
        self.assert_keep(retro)
        self.retro_at(self.merged)
        for name, blocks in (("gloss with a comma", "M1 (Ship it, then rest)"),
                             ("gloss naming another id", "M1 (Ship M2 later)")):
            with self.subTest(name):
                p, before = self.handoff(board_item("Q5", kind="handoff", blocks=blocks, retro="M1"))
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                self.assertTrue(p.stdout.startswith("handoff: clear Q5"), p.stdout)
                self.assertTrue(p.stdout.rstrip().endswith("deleted"), p.stdout)
                after = self.read(self.board)
                self.assertNotIn("## Q5:", after)
                self.assertEqual(after, before.replace(board_item("Q5", kind="handoff", blocks=blocks,
                                                                  retro="M1"), ""))

    def test_every_other_case_keeps_the_board_byte_identical(self):
        self.retro_at(self.merged)
        cases = (
            ("no retro field, blocks naming the milestone", board_item("Q5", kind="handoff", blocks="M1")),
            ("kind other than handoff", board_item("Q5", kind="decision", blocks="M1", retro="M1")),
            ("retro value not one id", board_item("Q5", kind="handoff", blocks="M1", retro="M1, M2")),
            ("milestone with no transition", board_item("Q5", kind="handoff", blocks="M3", retro="M3")),
        )
        for name, item in cases:
            with self.subTest(name):
                self.assert_keep(item)
        with self.subTest("retro.sha does not resolve"):
            self.retro_at("0badc0de")
            self.assert_keep(board_item("Q5", kind="handoff", blocks="M1", retro="M1"))

    def test_an_answered_item_is_kept_with_the_answered_reason_whatever_else_holds(self):
        self.retro_at(self.merged)
        clear = board_item("Q5", kind="handoff", blocks="M1", retro="M1")
        p, _ = self.handoff(clear)
        self.assertTrue(p.stdout.startswith("handoff: clear Q5"), p.stdout)
        cases = (
            ("otherwise clear", clear),
            ("no retro field", board_item("Q5", kind="handoff", blocks="M1")),
            ("kind other than handoff", board_item("Q5", kind="decision", blocks="M1", retro="M1")),
            ("retro value not one id", board_item("Q5", kind="handoff", blocks="M1", retro="M1, M2")),
            ("milestone with no transition", board_item("Q5", kind="handoff", blocks="M3", retro="M3")),
        )
        for name, item in cases:
            with self.subTest(name):
                self.assertEqual(self.assert_keep(answered(item)),
                                 "handoff: keep Q5: answered; its answer routes first\n")

    def test_an_answer_landing_after_the_read_keeps_the_item(self):
        bot = os.path.join(self.s.root, "plugin", "bot")
        os.replace(os.path.join(bot, "board.py"), os.path.join(bot, "board_real.py"))
        self.write(os.path.join(bot, "board.py"), LATE_ANSWER_BOARD)
        self.retro_at(self.merged)
        p, _ = self.handoff(board_item("Q5", kind="handoff", blocks="M1", retro="M1"))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(p.stdout.startswith("handoff: keep Q5"), p.stdout)
        answers = {i.id: i.answer for i in board.parse(self.read(self.board)).items}
        self.assertEqual(answers.get("Q5"), "Hold the retro")

    def test_without_an_id_every_handoff_item_gets_a_line_in_board_order(self):
        self.retro_at(self.merged)
        retro = board_item("Q5", kind="handoff", blocks="M1", retro="M1")
        text = (BOARD_HEAD + self.other + retro
                + board_item("Q7", kind="handoff", blocks="M2")).rstrip("\n") + "\n"
        self.write(self.board, text)
        p = self.cmd("handoff", self.s.project)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        lines = p.stdout.splitlines()
        self.assertEqual([" ".join(line.split()[1:3]) for line in lines],
                         ["clear Q5:", "keep Q7:"])
        after = self.read(self.board)
        self.assertNotIn("## Q5:", after)
        self.assertIn("## Q1:", after)
        self.assertIn("## Q7:", after)

    def test_without_an_id_a_board_with_no_handoff_item_prints_nothing(self):
        self.write(self.board, (BOARD_HEAD + self.other).rstrip("\n") + "\n")
        p = self.cmd("handoff", self.s.project)
        self.assertEqual((p.returncode, p.stdout), (0, ""), p.stderr)

    def test_errors_exit_1_with_no_handoff_line_and_the_board_unchanged(self):
        self.retro_at(self.merged)
        retro = board_item("Q5", kind="handoff", blocks="M1", retro="M1")
        with self.subTest("item not on the board"):
            p, before = self.handoff(retro, "Q6")
            self.assertEqual((p.returncode, p.stdout), (1, ""), p.stderr)
            self.assertIn("Q6", p.stderr)
            self.assertEqual(self.read(self.board), before)
        with self.subTest("unreadable board"):
            os.remove(self.board)
            os.mkdir(self.board)
            try:
                p = self.cmd("handoff", self.s.project, "Q5")
            finally:
                os.rmdir(self.board)
            self.assertEqual((p.returncode, p.stdout), (1, ""), p.stderr)
            self.assertIn("cannot read the board", p.stderr)
        with self.subTest("board.py delete fails"):
            blocker = os.path.join(self.s.root, "not-a-dir")
            self.write(blocker, "")
            self.s.env["XDG_STATE_HOME"] = blocker
            p, before = self.handoff(retro)
            self.assertEqual((p.returncode, p.stdout), (1, ""), p.stderr)
            self.assertIn("board.py delete Q5 failed", p.stderr)
            self.assertEqual(self.read(self.board), before)


class SubcommandUsageTest(RetroCase):
    def test_usage_errors_exit_2(self):
        missing = os.path.join(self.s.root, "missing")
        for args in (["due", self.s.project], ["due", missing, "M1"], ["trigger"],
                     ["trigger", missing], ["handoff", self.s.project, "Q1", "x"], ["handoff", missing, "Q1"],
                     ["handoff", missing]):
            with self.subTest(args[0], n=len(args)):
                p = self.cmd(*args)
                self.assertEqual((p.returncode, p.stdout), (2, ""), p.stderr)
                self.assertIn("retro-gather.py", p.stderr)


class AllowRuleTest(ScratchCase):
    def test_base_group_allows_retro_gather(self):
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        with open(os.path.join(self.s.code, ".claude", "settings.local.json")) as f:
            allow = json.load(f)["permissions"]["allow"]
        rule = f"Bash(python3 {os.path.join(PLUGIN_ROOT, 'scripts')}/retro-gather.py *)"
        self.assertIn("  " + rule + "\n", out)
        self.assertIn(rule, allow)


if __name__ == "__main__":
    unittest.main()
