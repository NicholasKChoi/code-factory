"""scripts/start-pass.py: state is fetched and checked, then one run-pass.py pass runs."""
import json
import os
import shutil

import ghstub
import test_run_pass
from fixture import PLUGIN_ROOT

SCRIPT = os.path.join(PLUGIN_ROOT, "scripts", "start-pass.py")
BRANCH = "code-factory-state"


class StartPassTest(test_run_pass.RunPassCase):
    def setUp(self):
        super().setUp()
        self.repo_md(push="true")
        self.set_version(max(int(n[:3]) for n in os.listdir(os.path.join(PLUGIN_ROOT, "migrations")) if n[:3].isdigit()))
        self.commit_state()
        self.s.git("push", "-q", "origin", BRANCH, cwd=self.s.factory)

    def set_version(self, n):
        path = os.path.join(self.s.factory, "REPO.md")
        lines = [line for line in self.read(path).splitlines() if not line.startswith("stateVersion:")]
        self.write(path, "\n".join([lines[0], f"stateVersion: {n}", *lines[1:]]) + "\n")

    def start(self, *args, remote="", code=0):
        with open(os.path.join(self.stub_dir, "table.json"), "w") as f:
            json.dump(self.table, f)
        p = self.s.run("scripts/start-pass.py", *args, cwd=self.s.code,
                       env={"STUB_DIR": self.stub_dir, "CLAUDE_CODE_REMOTE": remote})
        self.out, self.err = p.stdout, p.stderr
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)

    def assert_stopped(self, why, *args):
        self.start(*args, code=3)
        self.assertRegex(self.out, rf"(?m)^stopped: .*{why}")
        self.assertNotIn("result:", self.out)

    def ready_row(self):
        self.row(status="draft")
        self.reply("spec-gate", test_run_pass.READY)
        self.reply("implementer", test_run_pass.BLOCKED)
        self.commit_state()

    def test_a_new_machine_fetches_the_state_and_runs(self):
        shutil.rmtree(self.s.factory)
        self.s.git("worktree", "prune")
        self.start()
        self.assertIn("cloned: ", self.out)
        self.assertEqual(self.field("result"), "ok")
        self.assertTrue(os.path.isfile(os.path.join(self.s.factory, "REPO.md")))

    def test_state_another_machine_pushed_is_pulled_first(self):
        other = os.path.join(self.s.root, "other")
        self.s.git("clone", "-q", "-b", BRANCH, self.s.origin, other, cwd=self.s.root)
        new = self.s.commit(other, "note.md", "x\n", "from the other machine")
        self.s.git("push", "-q", "origin", BRANCH, cwd=other)
        self.start("test")
        self.assertRegex(self.out, rf"(?m)^state: updated \w+ {new}$")

    def test_diverged_state_stops(self):
        self.test_state_another_machine_pushed_is_pulled_first()
        self.s.git("reset", "-q", "--hard", "HEAD~1", cwd=self.s.factory)
        self.s.commit(self.s.factory, "mine.md", "x\n", "mine")
        self.assert_stopped("each have commits the other lacks")

    def test_agents_get_auto_mode_in_a_cloud_session_only(self):
        for remote, want in (("true", ["auto"]), ("", [])):
            with self.subTest(remote):
                self.ready_row()
                self.start(remote=remote, code=10)
                for c in self.calls():
                    argv = c["argv"]
                    got = [argv[i + 1] for i, a in enumerate(argv) if a == "--permission-mode"]
                    self.assertEqual(got, want)
                self.assertTrue(self.calls())
                os.remove(os.path.join(self.stub_dir, "log.jsonl"))
                self.clear_handoff()
                self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "set", "ENG-7",
                           "status=superseded", check=True)
                shutil.rmtree(os.path.join(self.s.project, "tickets"))
                self.s.run("scripts/graph.py", os.path.join(self.s.project, "TASK-GRAPH.md"), "archive", "ENG-7",
                           check=True)

    def test_dry_run_plans_and_pulls_nothing(self):
        self.ready_row()
        self.start("--dry-run")
        self.assertIn("plan: spec spec-gate ENG-7", self.out)
        self.assertNotIn("state:", self.out)
        self.assertEqual(self.calls(), [])

    def test_a_required_migration_stops(self):
        self.set_version(0)
        self.commit_state()
        self.assert_stopped("/code-factory:upgrade")

    def test_which_project(self):
        self.assert_stopped("no project nope; projects: test", "nope")
        shutil.copytree(self.s.project, os.path.join(self.s.factory, "projects", "two"))
        self.assert_stopped("name a project; projects: test, two")

    def test_a_running_manager_stops(self):
        env = {"CODE_FACTORY_LOCK_OWNER": "someone"}
        self.s.run("scripts/lock.py", "acquire", self.s.project, "run", env=env, check=True)
        try:
            self.assert_stopped("a manager is running this project")
        finally:
            self.s.run("scripts/lock.py", "release", self.s.project, env=env)

    def test_a_milestone_is_planned_and_then_its_tickets_are_listed(self):
        def put(name, text):
            self.write(os.path.join(self.s.project, name), text)

        put("MILESTONES.md", "## M2: G\n\n| id | criterion | kind | covered by | status |\n|---|---|---|---|---|\n| M2.1 | a | code |  | open |\n")
        put("design-ahead.json", '{"id": "M2", "step": "2 plan"}')
        self.commit_state()
        self.assert_stopped("design/M2.md is missing", "--milestone", "M2")
        put("design/M2.md", "# D\n")
        plan = ("## Outlines\n\n| key | title | criteria | dependsOn | risk |\n|---|---|---|---|---|\n| A | One | M2.1 | none | low |\n"
                "| B | Two | M2.1 | A | low |\n\n## Spec gaps\n\n- which?\n")
        source = os.path.join(self.stub_dir, "plan.md")
        self.write(source, plan)
        self.reply("planner", {"run": f"cp {source} {self.s.project}/plans/M2-$(date +%Y%m%d).md", "report": None})
        self.commit_state()
        self.start("--milestone", "M2")
        self.assertRegex(self.out, r"(?m)^plan: .*/plans/M2-\d{8}\.md\nquestion: spec gap: which\?$")
        self.assert_stopped("the plan waits for the owner's approval", "--milestone", "M2")
        put("design-ahead.json", '{"id": "M2", "step": "3 tickets"}')
        ticket = os.path.join(self.stub_dir, "ticket.md")
        self.write(ticket, test_run_pass.ticket_text("ENG-001", risk="low", milestone="M2").replace(
            "## Open questions\n\nnone", "## Open questions\n\n- owner: A or\n  B?"))
        self.reply("ticket ENG-001", {"run": f"cp {ticket} {self.s.project}/tickets/ENG-001-x.md",
                                      "report": "## Verdict\nverdict: WRITTEN\nticket: t\nrisk: low\nquestions: 1\n"})
        self.commit_state()
        self.start("--milestone", "M2", code=10)
        self.assertTrue(self.out.endswith("ticket: A ENG-001 draft Add widget\nunwritten: B Two\n"
                                          "question: ENG-001 owner: A or B?\n"), self.out)
        self.start("--milestone", "M2", "--dry-run", code=2)

    def gh_issue(self, login="owner", permission=None, **kw):
        issue = {k: v for k, v in ghstub.rest_issue(5, login, title="It breaks", **kw).items() if v is not None}
        ghstub.stub_trust(os.path.join(self.s.root, "bin"), views={5: issue},
                          permissions={login: permission} if permission else None)

    def backlog(self):
        path = os.path.join(self.s.factory, "BACKLOG.md")
        return [x for x in self.read(path).splitlines() if x.startswith("- ")] if os.path.exists(path) else []

    def test_new_files_the_item_and_only_writes_its_ticket(self):
        self.row(status="ready")
        self.commit_state()
        self.gh_issue()
        self.reply("ticket", "# T\n\n## Verdict\nverdict: NEEDS_DESIGN\n")
        self.start("test", "--new", "bug", "--issue", "5", code=10)
        self.assertRegex(self.out, r"(?m)^item: - \(standalone bug\) GitHub issue #5: It breaks \(owner via session")
        self.assertEqual([c["agent"] for c in self.calls()], ["ticket"])

    def test_an_issue_by_a_member_who_can_write_is_filed(self):
        self.gh_issue(login="m", association="MEMBER", permission="write")
        self.reply("ticket", {"report": None})
        self.start("--new", "bug", "--issue", "5", code=10)
        self.assertRegex(self.out, r"(?m)^item: - \(standalone bug\) GitHub issue #5: It breaks")

    def test_a_waiting_item_is_not_added_twice(self):
        path = os.path.join(self.s.factory, "BACKLOG.md")
        self.write(path, "# Backlog\n- (docs) GitHub issue #5: It breaks\n")
        self.commit_state()
        self.gh_issue()
        self.reply("ticket", {"report": None})
        self.start("--new", "bug", "--issue", "5", code=10)
        self.assertIn("item: already in the backlog", self.out)
        self.assertEqual(self.backlog(), ["- (docs) GitHub issue #5: It breaks"])

    def test_issues_that_stop(self):
        for why, kw in (("write access", {"association": "NONE"}), ("write access", {"author_association": None}),
                        ("write access", {"association": "MEMBER", "permission": "read"}),
                        ("write access", {"association": "MEMBER"}),
                        ("not an open issue", {"state": "closed"}), ("not an open issue", {"pull_request": {}})):
            with self.subTest(kw):
                self.gh_issue(**kw)
                self.assert_stopped(why, "--new", "bug", "--issue", "5")
        self.gh_issue()
        self.write(os.path.join(self.s.factory, "BACKLOG.md"), "# Backlog\n- (milestone) GitHub issue #5: later\n")
        self.commit_state()
        self.assert_stopped("backlog already holds #5", "--new", "bug", "--issue", "5")
        self.assertEqual((len(self.backlog()), self.calls()), (1, []))

    def test_an_issue_an_open_ticket_covers_stops(self):
        rel = self.row(status="ready")
        path = os.path.join(self.s.project, rel)
        self.write(path, self.read(path).replace("**Source**: test", "**Source**: GitHub issue #5"))
        self.commit_state()
        self.gh_issue()
        self.assert_stopped("#5 is already covered by ticket ENG-7", "--new", "bug", "--issue", "5")

    def test_an_item_in_the_users_words(self):
        self.reply("ticket", {"report": None})
        self.start("--new", "docs", "--item", "README's `x` is wrong; $(no)", code=10)
        self.assertIn("- (docs) README's `x` is wrong; $(no) (owner via session", self.backlog()[0])

    def test_usage(self):
        for args in (["a", "b"], ["--bogus"], ["--new", "bug"], ["--new", "feature", "--item", "x"], ["--issue", "5"],
                     ["--new", "bug", "--item", " "], ["--new", "bug", "--issue", "5", "--item", "x"],
                     ["--new", "bug", "--item", "x", "--dry-run"]):
            with self.subTest(args):
                self.start(*args, code=2)
                self.assertEqual(self.out, "")
