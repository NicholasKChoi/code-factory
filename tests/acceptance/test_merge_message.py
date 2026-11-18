import glob
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT, ScratchCase
from test_manage_next_calls import manage_sections, norm, tech_lead_sections

REPO = "github.com/owner/repo"
TITLE = "chore: squash commits carry a context body"
TRAILER = "Co-Authored-By: Example Bot <bot@example.invalid>"
SUMMARY = ["Merge commits now explain why the change landed.", "Rebase merges are unchanged."]
GRAPH_HEADER = ("| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch "
                "| branchTip | status | reworkCount | pr | ticket |\n"
                "|----|-------|-----------|----------|-----------|------|-----------|-----------|--------"
                "|-----------|--------|-------------|----|--------|\n")


def pr_body(summary=SUMMARY, risk="**low** - prompt prose only", newline="\n"):
    lines = ["## Summary", *summary, "Fixes #86", "", "## Merge risk", risk, "",
             "## Review focus", "No hotspots: prose", ""]
    return newline.join(lines)


class MergeMessageCase(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        self.calls = os.path.join(self.s.root, "gh-calls")
        self.view = os.path.join(self.s.root, "gh-view.json")
        self.reports = os.path.join(self.s.project, "reports")
        self.script = "scripts/merge-message.sh"
        os.makedirs(self.reports)
        os.makedirs(os.path.join(self.s.project, "tickets"))
        with open(os.path.join(self.s.project, "PROJECT.md"), "w") as f:
            f.write("---\nslug: test\nidPrefix: ENG                     # ticket ids\n---\n")
        self.stub_gh()
        self.graph([("ENG-091", "none", "12", self.ticket("ENG-091", "Chore", "GitHub issue #86"))])

    def stub_gh(self, title=TITLE, body=None, code=0, raw=None, utf8=False):
        """raw: bytes the stub prints instead of JSON; utf8: JSON with raw UTF-8, not \\uXXXX escapes."""
        if raw is not None:
            with open(self.view, "wb") as f:
                f.write(raw)
        else:
            with open(self.view, "w", encoding="utf-8") as f:
                json.dump({"title": title, "body": pr_body() if body is None else body}, f,
                          ensure_ascii=not utf8)
        path = os.path.join(self.s.root, "bin", "gh")
        with open(path, "w") as f:
            f.write("#!/usr/bin/env bash\n"
                    f"printf '%s\\n' \"$*\" >> {shlex.quote(self.calls)}\n"
                    f"cat {shlex.quote(self.view)}\n"
                    f"exit {code}\n")
        os.chmod(path, os.stat(path).st_mode | stat.S_IXUSR)

    def ticket(self, tid, kind, source):
        rel = f"tickets/{tid}-x.md"
        with open(os.path.join(self.s.project, rel), "w") as f:
            f.write(f"# {tid}: x\n\n- **Type**: {kind}\n- **Milestone**: none\n"
                    f"- **Source**: {source}\n\n## Context\n\nbody\n")
        return rel

    def graph(self, rows):
        """rows: (id, milestone, pr, ticket path)."""
        with open(os.path.join(self.s.project, "TASK-GRAPH.md"), "w") as f:
            f.write("# Task graph\n\n" + GRAPH_HEADER)
            for tid, milestone, pr, ticket in rows:
                f.write(f"| {tid} | x | {milestone} | | commands | standard | | | b | | in_review "
                        f"| 0 | {pr} | {ticket} |\n")

    def gh_calls(self):
        return open(self.calls).read().splitlines() if os.path.exists(self.calls) else []

    def bodies(self, pr="12"):
        return sorted(glob.glob(os.path.join(self.reports, f"pr-{pr}-merge-body-*.md")))

    def prepare(self, method="squash", *trailer, pr="12"):
        return self.s.run(self.script, "prepare", REPO, pr, self.s.project, method, *trailer)

    def prepared(self, *trailer, method="squash"):
        """Runs a prepare expected to pass; returns (stdout lines, body file lines)."""
        done = self.prepare(method, *trailer)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        out = done.stdout.splitlines()
        self.assertEqual(len(out), 2, done.stdout)
        self.assertTrue(out[1].startswith("body-file: "), done.stdout)
        self.assertTrue(os.path.isfile(out[1][len("body-file: "):]), done.stdout)
        with open(out[1][len("body-file: "):], newline="") as f:
            return out, f.read().split("\n")[:-1]

    def summary_of(self, lines):
        return lines[:lines.index("")] if "" in lines else []


class PrepareMethodTest(MergeMessageCase):
    def test_rebase_is_silent_and_squash_and_merge_print_both_lines(self):
        done = self.prepare("rebase")
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.assertEqual(os.listdir(self.reports), [])
        self.assertEqual(self.gh_calls(), [])
        for method in ("squash", "merge"):
            with self.subTest(method):
                out, _ = self.prepared(method=method)
                self.assertTrue(out[0].startswith("subject: "), out)
                path = out[1][len("body-file: "):]
                self.assertTrue(os.path.isabs(path), path)
                self.assertRegex(os.path.basename(path), r"^pr-12-merge-body-\d+\.md$")
        self.assertEqual(self.gh_calls()[0], f"pr view 12 --repo {REPO} --json title,body")

    def test_subject_is_the_title_exactly(self):
        for title in (TITLE, "squash commits carry a context body"):
            with self.subTest(title):
                self.stub_gh(title=title)
                out, _ = self.prepared()
                self.assertEqual(out[0], "subject: " + title)


class BodyContentTest(MergeMessageCase):
    def test_summary_skips_each_reference_line(self):
        cases = [
            ("pr reference", "Follows up on #45."),
            ("ticket id", "Same fix as ENG-012 applied here."),
            ("Q-number", "As the owner chose in Q108."),
            ("milestone id", "Part of the M3 work."),
            ("factory path", "See .claude/code-factory/discovery/x.md for evidence."),
            ("state file name", "The TASK-GRAPH.md rows decide the pipeline."),
            ("issue line", "Refs #7"),
        ]
        for name, line in cases:
            with self.subTest(name):
                self.stub_gh(body=pr_body([line, *SUMMARY]))
                _, lines = self.prepared()
                self.assertEqual(self.summary_of(lines), SUMMARY)

    def test_summary_keeps_two_lines_and_may_be_empty(self):
        cases = [
            ("three keepable lines", pr_body(["one", "", "two", "three"]), ["one", "two"]),
            ("no summary section", "## Merge risk\n**low** - x\n", []),
            ("every line skipped", pr_body(["#3 only", "ENG-1 only"]), []),
        ]
        for name, body, expected in cases:
            with self.subTest(name):
                self.stub_gh(body=body)
                _, lines = self.prepared()
                self.assertEqual(self.summary_of(lines), expected)
                if not expected:
                    self.assertTrue(lines[0].startswith("Source: "), lines)

    def test_source_kinds(self):
        cases = [
            ("issue and discovery path",
             ["GitHub issue #86; discovery report `.claude/code-factory/discovery/s-5.md`"],
             "Source: GitHub issue, discovery report"),
            ("shared kind listed once", ["GitHub issue #3", "GitHub issue #4"], "Source: GitHub issue"),
            ("no kind", ["Something said in passing, item 42"], None),
            ("design", ["M2 design, section 3"], "Source: design"),
            ("rca path", ["reports/ENG-7-rca.md"], "Source: RCA"),
            ("retro", ["retro of M3"], "Source: retro"),
            ("backlog", ["BACKLOG.md item"], "Source: backlog item"),
            ("tech-lead", ["tech-lead follow-up on PR #30"], "Source: review follow-up"),
            ("q-number", ["Q108"], "Source: owner answer"),
            ("owner", ["owner said so"], "Source: owner answer"),
            ("implementer", ["implementer report"], "Source: review follow-up"),
            ("review", ["review note on the PR"], "Source: review follow-up"),
            ("upper case word", ["DESIGN doc"], "Source: design"),
            ("lower case rca", ["the rca found it"], "Source: RCA"),
            ("reviewer", ["a reviewer comment"], None),
            ("designer", ["the designer noted it"], None),
            ("inside a longer word", ["a redesigned rcaflow ownership retrofit"], None),
            ("every kind in list order",
             ["Q1 owner backlog retro discovery RCA design GitHub issue #2", "spec-gate"],
             "Source: GitHub issue, design, RCA, discovery report, retro, backlog item, "
             "review follow-up, owner answer"),
        ]
        for name, sources, expected in cases:
            with self.subTest(name):
                rows = [(f"ENG-{i}", "none", "12", self.ticket(f"ENG-{i}", "Chore", src))
                        for i, src in enumerate(sources)]
                self.graph(rows)
                _, lines = self.prepared()
                found = [l for l in lines if l.startswith("Source:")]
                self.assertEqual(found, [expected] if expected else [])

    def test_pipeline(self):
        cases = [
            ("milestone", [("M3", "Chore"), ("none", "Docs")], "milestone"),
            ("docs", [("none", "Docs"), ("", "Docs")], "docs"),
            ("mixed docs and chore", [("none", "Docs"), ("none", "Chore")], "standalone"),
        ]
        for name, rows, expected in cases:
            with self.subTest(name):
                self.graph([(f"ENG-{i}", ms, "12", self.ticket(f"ENG-{i}", kind, "owner"))
                            for i, (ms, kind) in enumerate(rows)])
                _, lines = self.prepared()
                self.assertIn("Pipeline: " + expected, lines)

    def test_merge_risk_tier(self):
        self.stub_gh(body=pr_body(risk="**medium** - a script on the merge path"))
        _, lines = self.prepared()
        self.assertIn("Merge risk: medium", lines)

    def test_line_order_and_trailer(self):
        expected = [*SUMMARY, "", "Source: GitHub issue", "Merge risk: low", "Pipeline: standalone"]
        for name, trailer, tail in [("trailer", (TRAILER,), ["", TRAILER]), ("none", (), []),
                                    ("empty", ("",), [])]:
            with self.subTest(name):
                _, lines = self.prepared(*trailer)
                self.assertEqual(lines, expected + tail)

    def test_no_ids_reach_the_file_or_stdout(self):
        noisy = ["Fixes ENG-091 and ENG-12 for M3 per Q108.", "See #86 and .claude/code-factory/x.",
                 "INVARIANTS.md said so.", *SUMMARY]
        self.stub_gh(body=pr_body(noisy))
        self.graph([("ENG-091", "M3", "12", self.ticket(
            "ENG-091", "Feature", "GitHub issue #86; Q108; ENG-090 review; M3 design; "
            "`.claude/code-factory/discovery/s-5.md`; LESSONS.md"))])
        out, lines = self.prepared(TRAILER)
        self.assertEqual(self.summary_of(lines), SUMMARY)
        self.assertEqual(out[0], "subject: " + TITLE)
        forbidden = re.compile(r"ENG-\d|\bM\d|\bQ\d|#\d|\.claude|\.md\b")
        for line in lines:
            self.assertIsNone(forbidden.search(line), line)

    def test_crlf_body_matches_its_lf_form(self):
        self.stub_gh(body=pr_body(risk="**high** - x"))
        _, lf = self.prepared()
        self.stub_gh(body=pr_body(risk="**high** - x", newline="\r\n"))
        self.assertIn("\r\n", json.load(open(self.view))["body"])
        out, crlf = self.prepared()
        self.assertEqual(crlf, lf)
        self.assertNotIn("\r", "".join(crlf) + "".join(out))


class PrepareStdinTest(MergeMessageCase):
    def scratch_paths(self):
        found = set()
        for here, dirs, files in os.walk(self.s.root):
            found.update(os.path.join(here, name) for name in dirs + files)
        return found - {self.calls}

    def prepare_utf8(self, env=None):
        """Runs prepare and returns its stdout and stderr as bytes, so no locale decodes them."""
        return subprocess.run(
            ["bash", os.path.join(PLUGIN_ROOT, self.script), "prepare", REPO, "12", self.s.project,
             "squash"], cwd=self.s.code, env={**self.s.env, **(env or {})}, capture_output=True,
            timeout=TIMEOUT)

    def test_body_over_128_kib_gives_the_same_message_as_a_small_one(self):
        _, small = self.prepared()
        padding = "".join("filler line %05d %s\n" % (i, "x" * 60) for i in range(2000))
        body = pr_body([*SUMMARY, padding.rstrip("\n")])
        self.stub_gh(body=body)
        self.assertGreater(body.index("## Merge risk"), 128 * 1024)
        self.assertGreater(os.path.getsize(self.view), 128 * 1024)
        _, large = self.prepared()
        self.assertEqual(large, small)

    def test_raw_utf8_json_survives_a_non_utf8_stdio_encoding(self):
        title, line = "fix: caf\u00e9 \u2014 na\u00efve", "Handles \u65e5\u672c\u8a9e and \u00fcber titles."
        self.stub_gh(title=title, body=pr_body([line, "Second line."]), utf8=True)
        with open(self.view, "rb") as f:
            self.assertIn("\u00e9".encode("utf-8"), f.read())
        env = {"PYTHONIOENCODING": "ascii"}
        probe = subprocess.run(
            ["python3", "-c", "import sys; print(sys.stdin.encoding)"], env={**self.s.env, **env},
            capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=TIMEOUT)
        self.assertNotEqual(probe.stdout.strip().lower().replace("_", "-"), "utf-8")
        done = self.prepare_utf8(env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        out = done.stdout.decode("utf-8").splitlines()
        self.assertEqual(out[0], "subject: " + title)
        with open(out[1][len("body-file: "):], encoding="utf-8", newline="") as f:
            self.assertEqual(f.read().split("\n")[0], line)

    def test_a_run_writes_only_the_body_file_and_a_failed_read_writes_nothing(self):
        before = self.scratch_paths()
        done = self.prepare()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.scratch_paths() - before, set(self.bodies()))
        self.assertEqual(len(self.bodies()), 1)

    def test_an_unreadable_pr_ends_in_pr_read_failed_and_writes_nothing(self):
        cases = [
            ("failing gh", dict(code=1)),
            ("invalid JSON", dict(raw=b"{not json")),
            ("empty output", dict(raw=b"")),
            ("bytes that are not UTF-8", dict(raw=b'{"title": "caf\xe9", "body": ""}')),
        ]
        for name, stub in cases:
            with self.subTest(name):
                self.stub_gh(**stub)
                before = self.scratch_paths()
                done = self.prepare()
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
                self.assertTrue(done.stdout.startswith("#12: PR read failed: "), done.stdout)
                self.assertEqual(self.scratch_paths(), before)


class PrepareFailureTest(MergeMessageCase):
    def chmod_reports(self, mode, access):
        os.chmod(self.reports, mode)
        self.addCleanup(os.chmod, self.reports, 0o755)
        self.assertFalse(os.access(self.reports, access))

    def full_device_body(self):
        """Runs a copy of the script whose next.sh names a body file that opens but cannot be written."""
        scripts = os.path.join(self.s.root, "scripts-copy")
        os.makedirs(scripts)
        self.script = shutil.copy(os.path.join(PLUGIN_ROOT, self.script), scripts)
        body = os.path.join(self.reports, "pr-12-merge-body-1.md")
        os.symlink("/dev/full", body)
        with open(os.path.join(scripts, "next.sh"), "w") as f:
            f.write("echo %s\n" % shlex.quote(body))
        self.assertEqual(self.bodies(), [body])

    def test_failures_exit_1_and_leave_no_body_file(self):
        cases = [
            ("PR read", "PR read", lambda: self.stub_gh(code=1)),
            ("title check", "title check", lambda: self.stub_gh(title="")),
            ("project profile read", "project profile read",
             lambda: os.remove(os.path.join(self.s.project, "PROJECT.md"))),
            ("graph row lookup", "graph row lookup",
             lambda: self.graph([("ENG-091", "none", "13", "tickets/x.md")])),
            ("ticket read", "ticket read",
             lambda: self.graph([("ENG-091", "none", "12", "tickets/ENG-091-gone.md")])),
            ("merge risk read", "merge risk read", lambda: self.stub_gh(body=pr_body(risk="low risk"))),
            ("counter call", "counter call", lambda: self.chmod_reports(0o300, os.R_OK)),
            ("unwritable reports", "write", lambda: self.chmod_reports(0o500, os.W_OK)),
            ("partial write", "write", self.full_device_body),
        ]
        for name, step, breaks in cases:
            with self.subTest(name):
                self.setUp()
                breaks()
                done = self.prepare()
                os.chmod(self.reports, 0o755)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
                self.assertTrue(done.stdout.startswith(f"#12: {step} failed: "), done.stdout)
                self.assertEqual(self.bodies(), [])
                if step == "ticket read":
                    self.assertNotIn("ENG-", done.stdout)
                    self.assertNotIn("tickets/", done.stdout)

    def test_usage_errors_exit_2_without_calling_gh(self):
        project = self.s.project
        cases = [
            ("no subcommand", ()),
            ("unknown subcommand", ("show", REPO, "12", project, "squash")),
            ("missing method", ("prepare", REPO, "12", project)),
            ("non-numeric pr", ("prepare", REPO, "x12", project, "squash")),
            ("unknown method", ("prepare", REPO, "12", project, "fast-forward")),
            ("missing project dir", ("prepare", REPO, "12", project + "-gone", "squash")),
            ("trailer with a line break", ("prepare", REPO, "12", project, "squash", "a\nb")),
            ("clean without pr", ("clean", project)),
        ]
        for name, args in cases:
            with self.subTest(name):
                done = self.s.run("scripts/merge-message.sh", *args)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("usage:", done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertEqual(self.gh_calls(), [])
                self.assertEqual(os.listdir(self.reports), [])


class CleanTest(MergeMessageCase):
    def touch(self, *names):
        for name in names:
            open(os.path.join(self.reports, name), "w").close()

    def clean(self):
        return self.s.run("scripts/merge-message.sh", "clean", self.s.project, "12")

    def test_clean_removes_only_this_prs_merge_bodies(self):
        kept = ["pr-12-stale-body-4.md", "pr-123-merge-body-1.md", "pr-1-merge-body-2.md"]
        self.touch("pr-12-merge-body-3.md", "pr-12-merge-body-5.md", *kept)
        self.assertEqual(len(self.bodies()), 2)
        done = self.clean()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.assertEqual(sorted(os.listdir(self.reports)), sorted(kept))
        self.assertEqual(self.clean().returncode, 0)

    def test_a_failed_removal_exits_1_naming_the_path(self):
        self.touch("pr-12-merge-body-3.md")
        os.chmod(self.reports, 0o500)
        self.addCleanup(os.chmod, self.reports, 0o755)
        self.assertFalse(os.access(self.reports, os.W_OK))
        done = self.clean()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(os.path.join(self.reports, "pr-12-merge-body-3.md"), done.stdout)


class HeaderTest(unittest.TestCase):
    def test_header_lists_subcommands_lines_and_exit_codes(self):
        header = open(os.path.join(PLUGIN_ROOT, "scripts", "merge-message.sh")).read()
        header = header.split("set -uo")[0]
        for text in ("prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]",
                     "clean <project-dir> <pr>", "subject: <", "body-file: <",
                     "`#<pr>: <step> failed: <detail>`", "whole word, case-insensitively",
                     "Exit 0:", "Exit 1:", "Exit 2:"):
            self.assertIn(text, header)


AUTO_MERGE = "### Auto-merge"
PREPARE = 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" prepare <host>/<repo> <n> "$PROJECT_DIR" <method> \'<trailer>\''
CLEAN = 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" clean "$PROJECT_DIR" <n>'
READY = "`gh pr ready <n>`"
MERGE = "`gh pr merge <n> --<method> --match-head-commit <pin>`"
# (phrase the Auto-merge section must hold, what breaks without it)
PROSE = [
    (PREPARE, "the prepare call"),
    (CLEAN, "the clean call"),
    ("`--subject '<subject>' --body-file '<path>'` exactly when the script printed",
     "the merge line passes --subject and --body-file exactly when printed"),
    ("After the merge call, whether it succeeded or failed, and also when the script printed a body "
     "file but no merge call ran (a failed or denied `gh pr ready`), run `" + CLEAN,
     "clean runs after a merge, a failed merge, and a failed or denied ready"),
    ("any other exit except a permission denial: a preparation failure",
     "a non-zero prepare exit is a preparation failure"),
    ("The PR runs neither `gh pr ready` nor `gh pr merge` this call",
     "a preparation failure runs neither call"),
    ("is logged under Decline line with the `merge-failed` class, the script's output line as the "
     "detail", "a preparation failure logs merge-failed"),
    ("When the permission check denies `merge-message.sh`, `gh pr ready`, `gh pr merge`",
     "the permission paragraph names merge-message.sh"),
    ("taken from those lines. Pass the subject and the body file path to the shell single-quoted, "
     "writing each `'` in either as `'\\''`, so backticks, `$`, and `\"` in a title reach gh as text",
     "the merge subject and body file path are passed single-quoted"),
    ("and a path with a space or a shell metacharacter reaches gh as one argument",
     "a body file path with a space reaches gh as one argument"),
    ("passed to the shell single-quoted, writing each `'` in it as `'\\''` (an empty single-quoted "
     "argument, `''`, when it gives none)",
     "the co-author trailer is passed single-quoted, empty as ''"),
]
RUN = "## Mode: `run`"
STEP_ONE = "1. spec-gate on"
# (phrase step 0 of Mode: run must hold, what breaks without it)
RECONCILE_CLEAN = [
    ("For each PR the read reports merged, also run `" + CLEAN + "`",
     "reconcile runs clean for each merged PR"),
    ("A non-zero `clean` exit logs an `issue:` line naming the path it printed and changes no "
     "reconcile outcome", "a failed clean logs an issue and changes no outcome"),
]


def reconcile_problems(section):
    step_one = section.find(STEP_ONE)
    step_zero = section[:step_one] if step_one >= 0 else ""
    return [why for text, why in RECONCILE_CLEAN if norm(text) not in step_zero]


class ReconcileCleanProseTest(unittest.TestCase):
    def test_run_step_zero_cleans_each_merged_pr(self):
        self.assertEqual(reconcile_problems(manage_sections()[RUN]), [])

    def test_each_dropped_phrase_is_missing(self):
        section = manage_sections()[RUN]
        for text, why in RECONCILE_CLEAN:
            with self.subTest(why):
                self.assertIn(norm(text), section)
                self.assertEqual(reconcile_problems(section.replace(norm(text), "")), [why])

    def test_an_instruction_after_step_one_is_not_in_step_zero(self):
        section = manage_sections()[RUN]
        for text, why in RECONCILE_CLEAN:
            with self.subTest(why):
                moved = section.replace(norm(text), "") + " " + norm(text)
                self.assertEqual(reconcile_problems(moved), [why])


TECH_LEAD = "## No blockers or untested hotspots: open the stacked drafts"
TECH_LEAD_PROSE = [
    ("--title \"<PR title>\" --body \"\"` bottom up. Pass the title to the shell single-quoted, "
     "writing each `'` in it as `'\\''`, so backticks, `$`, and `\"` in a title reach gh as text.",
     "the gh pr create title is passed single-quoted"),
    ("Pass the title to the shell single-quoted (`-f title='<PR title>'`), writing each `'` in it as "
     "`'\\''`, so backticks, `$`, and `\"` in a title reach gh as text.",
     "the PATCH title is passed single-quoted"),
]


def prose_problems(section):
    found = [why for text, why in PROSE if norm(text) not in section]
    at = {name: section.find(norm(text)) for name, text in
          (("prepare", PREPARE), ("ready", READY), ("merge", MERGE), ("clean", CLEAN))}
    if min(at.values()) >= 0:
        if not at["prepare"] < at["ready"]:
            found.append("prepare comes before gh pr ready")
        if not at["merge"] < at["clean"]:
            found.append("clean follows gh pr merge")
    return found


class AutoMergeProseTest(unittest.TestCase):
    def test_auto_merge_states_the_merge_message_calls(self):
        self.assertEqual(prose_problems(manage_sections()[AUTO_MERGE]), [])

    def test_each_dropped_phrase_is_missing(self):
        section = manage_sections()[AUTO_MERGE]
        for text, why in PROSE:
            with self.subTest(why):
                self.assertIn(norm(text), section)
                self.assertIn(why, prose_problems(section.replace(norm(text), "")))

    def test_order_breaks_are_caught(self):
        section = manage_sections()[AUTO_MERGE]
        ready_first = section.replace(norm(PREPARE), "@@").replace(READY, norm(PREPARE), 1) \
            .replace("@@", READY, 1)
        self.assertIn("prepare comes before gh pr ready", prose_problems(ready_first))
        clean_first = norm(CLEAN) + " " + section.replace(norm(CLEAN), "")
        self.assertIn("clean follows gh pr merge", prose_problems(clean_first))


class TechLeadTitleQuotingTest(unittest.TestCase):
    def test_each_title_call_states_single_quoting(self):
        section = tech_lead_sections()[TECH_LEAD]
        missing = [why for text, why in TECH_LEAD_PROSE if norm(text) not in section]
        self.assertEqual(missing, [])


class MergeMessageAllowTest(ScratchCase):
    def test_plain_allow_adds_the_merge_message_rule(self):
        settings = os.path.join(self.s.code, ".claude", "settings.local.json")
        rule = "Bash(bash %s/scripts/merge-message.sh *)" % os.path.realpath(PLUGIN_ROOT)
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        self.assertIn(rule, out)
        self.assertIn(rule, json.load(open(settings))["permissions"]["allow"])
        header = open(os.path.join(PLUGIN_ROOT, "scripts", "allow.sh")).read().split("set -euo")[0]
        self.assertIn("merge-message", header.split("Always allowed:")[1].split("--with-run")[0])


if __name__ == "__main__":
    unittest.main()
