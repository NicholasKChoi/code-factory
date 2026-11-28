import datetime
import json
import os
import shlex
import shutil
import signal
import subprocess
import time
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase

GRAPH_HEAD = ("| id | title | pr | ticket |\n"
              "|----|-------|----|--------|\n")
T = "projects/test/tickets/ENG-1-a.md"
WINDOW_SOURCES = ("tickets", "gate-reports", "evidence", "graph-history")

FAKE_GH = r'''#!/usr/bin/env bash
d=$RG_TEST_DIR
printf '%s\x1f' "$@" >> "$d/gh-calls"; echo >> "$d/gh-calls"
if [ -f "$d/gh-hook.sh" ]; then . "$d/gh-hook.sh"; fi
if [ "$1 $2" = "pr list" ]; then cat "$d/merged" 2>/dev/null; exit 0; fi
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
        for name in ("retro-gather.sh", "pr-comments.sh"):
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
        return self.s.git("rev-parse", "HEAD", cwd=self.f)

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
        return subprocess.run(["bash", os.path.join(self.plugin, "retro-gather.sh"), *args],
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
                   'if [ "$1 $2" = "pr list" ]; then\n'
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
        self.write(os.path.join(self.d, "merged"), "12\n20\n")
        p, bundle = self.ok_gather("--since-date", "2026-11-02")
        self.assertEqual(sorted(self.comment_fetches()),
                         [f"repos/owner/name/pulls/{n}/comments" for n in (11, 12, 20)])
        listing = [c for c in self.gh_calls() if c[:2] == ["pr", "list"]]
        self.assertEqual(len(listing), 1)
        self.assertIn("merged:>=2026-11-02", listing[0])
        self.assertIn("--repo", listing[0])
        self.assertIn('{"endpoint": "repos/owner/name/pulls/20/comments"}',
                      self.source(bundle, "pr-comments"))

    def test_no_since_date_lists_every_merged_pr(self):
        p, bundle = self.ok_gather()
        listing = [c for c in self.gh_calls() if c[:2] == ["pr", "list"]]
        self.assertEqual(len(listing), 1)
        self.assertFalse([a for a in listing[0] if a.startswith("merged:")])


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
        self.assertEqual(m["source pr-comments"], "failed pr-comments.jsonl exit=3 stderr=gh: boom")
        self.assertIn("source pr-comments failed pr-comments.jsonl exit=3 stderr=gh: boom\n", p.stdout)
        self.assertEqual(self.source(bundle, "pr-comments"), "failed: exit 3\ngh: boom\n")
        for name in ("tickets", "gate-reports", "evidence", "graph-history", "priors", "cost"):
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
                self.assertIn("retro-gather.sh", p.stderr)
                self.assertEqual(p.stdout, "")
                self.assertIsNone(self.cost_argv())


class InterruptTest(RetroCase):
    def test_term_stops_every_collector_and_writes_no_manifest(self):
        self.write(os.path.join(self.d, "gh-hook.sh"), 'echo $$ > "$RG_TEST_DIR/gh-pid"\nexec sleep 60\n')
        self.write(os.path.join(self.d, "cost-hook.py"), "time.sleep(60)\n")
        bundle = os.path.join(self.s.root, "bundle-term")
        proc = subprocess.Popen(["bash", os.path.join(self.plugin, "retro-gather.sh"), "gather",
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
        self.assertEqual(len(forks), 7)
        self.assertEqual({pid for kind, pid in self.events() if kind == "kill"}, forks)
        self.assertEqual(self.kills_after_reap(), [])

    def test_term_kills_no_reaped_collector(self):
        self.write(os.path.join(self.d, "gh-hook.sh"), f"exec sleep {3 * TIMEOUT}\n")
        self.write(os.path.join(self.d, "cost-hook.py"), f"time.sleep({3 * TIMEOUT})\n")
        proc = subprocess.Popen(["bash", os.path.join(self.plugin, "retro-gather.sh"), "gather",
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


class AllowRuleTest(ScratchCase):
    def test_base_group_allows_retro_gather(self):
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        with open(os.path.join(self.s.code, ".claude", "settings.local.json")) as f:
            allow = json.load(f)["permissions"]["allow"]
        rule = f"Bash(bash {os.path.join(PLUGIN_ROOT, 'scripts')}/retro-gather.sh *)"
        self.assertIn("  " + rule + "\n", out)
        self.assertIn(rule, allow)


if __name__ == "__main__":
    unittest.main()
