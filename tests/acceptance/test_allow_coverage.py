import json
import os
import re
import unittest
from collections import namedtuple

from fixture import PLUGIN_ROOT, ScratchCase

PROMPT_DIRS = ("commands", "agents", "pipelines", "references")
ALL_FLAGS = ("--with-run", "--with-prs", "--with-merge")

MENTION = r"(?:\b(?:bash|python3)\s+)?[\"']?\$\{CLAUDE_PLUGIN_ROOT\}/scripts/"
# `rest` stops where the next mention on the line starts, so each call reads its own text only.
CALL = re.compile(
    r"(?:\b(?P<interp>bash|python3)\s+)?[\"']?\$\{CLAUDE_PLUGIN_ROOT\}/scripts/(?P<name>[\w.-]+)"
    r"[\"']?(?P<rest>(?:(?!" + MENTION + r")[^\n])*)")
# Recognizes only `timeout <one token>`, `env`, and a plain `VAR=token` assignment before the
# interpreter. It misses `timeout` with options or anything other than a single duration token
# (`timeout -k 5 60 bash`) and an assignment whose value contains whitespace (`FOO="a b" bash`).
# A prompt must not use those forms: the allow rule `Bash(bash <path> ...)` would not match them.
PREFIX_BREAKER = re.compile(r"(?:\btimeout[ \t]+\S+|\benv|\b[A-Za-z_]\w*=\S*)[ \t]+\Z")
RULE = re.compile(r"^\s*Bash\((bash|python3) \S+/scripts/([\w.-]+)(?: ([a-z]+))?( \*)?\)$")

Call = namedtuple("Call", "name interp sub noargs prefixed")
Rule = namedtuple("Rule", "interp sub wildcard")

EXEMPT = {
    "init-state.sh": "by design: creates the state dir; only the interactive init command runs it",
    "allow.py": "by design: edits the owner's permissions, so the owner approves each run",
}


def collect_calls(text):
    calls = []
    for m in CALL.finditer(text):
        rest = m.group("rest")
        first = re.match(r"\s+([a-z][\w-]*)", rest)
        prefixed = bool(m.group("interp")) and bool(
            PREFIX_BREAKER.search(text[max(0, m.start("interp") - 80):m.start("interp")]))
        calls.append(Call(m.group("name"), m.group("interp"), first and first.group(1),
                          re.fullmatch(r"[)}`\"'\s]*", rest) is not None, prefixed))
    return calls


def parse_rules(printed):
    rules = {}
    for line in printed.splitlines():
        m = RULE.match(line)
        if m:
            rules.setdefault(m.group(2), []).append(Rule(m.group(1), m.group(3), bool(m.group(4))))
    return rules


def covers(rules, call):
    return any(r.interp == call.interp and (r.sub is None or r.sub == call.sub)
               and (r.wildcard or call.noargs) for r in rules.get(call.name, []))


def problems(calls, rules, exempt):
    found = []
    for c in calls:
        label = f"{c.interp or 'no interpreter'} {c.name} {c.sub or ''}".rstrip()
        if not c.interp:
            if c.name not in exempt and c.name not in rules:
                found.append(f"{label}: mentioned with no rule and no exemption")
        elif c.prefixed:
            found.append(f"{label}: timeout, env, or a variable assignment in front of {c.interp}")
        elif c.name not in exempt and not covers(rules, c):
            found.append(f"{label}: no allow rule matches and the script is not exempt")
    return found


def stale_entries(exempt, rules, calls):
    called = {c.name for c in calls}
    return sorted(n for n in exempt if n in rules or n not in called)


def prompt_calls():
    calls = []
    for d in PROMPT_DIRS:
        for dirpath, _, files in os.walk(os.path.join(PLUGIN_ROOT, d)):
            for f in sorted(files):
                if f.endswith(".md"):
                    with open(os.path.join(dirpath, f)) as fh:
                        calls += collect_calls(fh.read())
    return calls


class CollectorTest(unittest.TestCase):
    def test_finds_each_call_form(self):
        forms = {
            "quoted.sh": 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/quoted.sh" arg',
            "unquoted.sh": "run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/unquoted.sh arg`",
            "var.sh": 'L="bash ${CLAUDE_PLUGIN_ROOT}/scripts/var.sh"',
            "wrapped.sh": "(`bash\n  ${CLAUDE_PLUGIN_ROOT}/scripts/wrapped.sh x`)",
            "tool.py": "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tool.py <file>",
        }
        for name, text in forms.items():
            with self.subTest(name):
                self.assertEqual([(c.name, c.interp, c.prefixed) for c in collect_calls(text)],
                                 [(name, "python3" if name.endswith(".py") else "bash", False)])

    def test_reads_the_subcommand_and_the_bare_form(self):
        serve, locate = collect_calls('bash ${CLAUDE_PLUGIN_ROOT}/scripts/serve.sh stop 80\n'
                                      '$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")')
        self.assertEqual((serve.sub, serve.noargs), ("stop", False))
        self.assertEqual((locate.sub, locate.noargs), (None, True))

    def test_collects_every_mention_on_a_line_with_its_own_fields(self):
        lint, repo = collect_calls('python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py --spec '
                                   '"$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh "$P")" t')
        self.assertEqual((lint.name, lint.interp, lint.sub, lint.noargs),
                         ("ticket-lint.py", "python3", None, False))
        self.assertEqual((repo.name, repo.interp, repo.sub, repo.noargs, repo.prefixed),
                         ("code-repo.sh", "bash", None, False, False))

    def test_each_call_reads_only_its_own_text(self):
        first, second = collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/a.sh "
                                      "bash ${CLAUDE_PLUGIN_ROOT}/scripts/b.sh stop")
        self.assertEqual((first.sub, second.sub), (None, "stop"))
        bare, args = collect_calls("$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/a.sh) "
                                   "bash ${CLAUDE_PLUGIN_ROOT}/scripts/b.sh x")
        self.assertEqual((bare.noargs, args.noargs), (True, False))

    def test_flags_a_prefix_in_front_of_the_interpreter(self):
        for text in ("timeout 60 bash ${CLAUDE_PLUGIN_ROOT}/scripts/x.sh",
                     "FOO=1 bash ${CLAUDE_PLUGIN_ROOT}/scripts/x.sh",
                     "env bash ${CLAUDE_PLUGIN_ROOT}/scripts/x.sh",
                     "timeout 60 python3 ${CLAUDE_PLUGIN_ROOT}/scripts/x.py"):
            with self.subTest(text):
                self.assertTrue(collect_calls(text)[0].prefixed)

    def test_a_path_with_no_interpreter_has_none(self):
        self.assertIsNone(collect_calls("see ${CLAUDE_PLUGIN_ROOT}/scripts/x.sh")[0].interp)

    def test_a_variable_assignment_on_the_previous_line_is_not_a_prefix(self):
        text = 'F=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/a.sh")\nbash ${CLAUDE_PLUGIN_ROOT}/scripts/b.sh'
        self.assertEqual([c.prefixed for c in collect_calls(text)], [False, False])


class AllowCoverageTest(ScratchCase):
    def rules(self):
        return self.printed(*ALL_FLAGS)

    def printed(self, *flags):
        return parse_rules(self.s.run("scripts/allow.py", *flags, self.s.code, check=True).stdout)

    def test_base_rules_cover_the_prompt_scripts_and_push_and_rebase_need_with_prs(self):
        base, prs = self.printed(), self.printed("--with-prs")
        calls = collect_calls(
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/next.sh\n"
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/next.sh $P\n"
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/fold-knowledge.sh\n"
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/discovery.sh due\n"
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/discovery.sh record x\n"
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start x\n"
            'bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" "$FACTORY_DIR" main')
        self.assertEqual(len(calls), 7)
        self.assertEqual(problems(calls, base, {}), [])
        push = collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/push.sh -u feature")
        self.assertEqual(len(problems(push, base, {})), 1)
        self.assertEqual(problems(push, prs, {}), [])
        rebase = collect_calls('bash "${CLAUDE_PLUGIN_ROOT}/scripts/rebase.sh" "$PROJECT_DIR" a 1234567 b')
        self.assertEqual(len(problems(rebase, base, {})), 1)
        self.assertEqual(problems(rebase, prs, {}), [])

    def test_a_nested_script_is_checked_against_the_rules(self):
        lint = collect_calls('python3 ${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py --spec '
                             '"$(bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh "$P")" t')
        self.assertEqual(len(lint), 2)
        covering = {"ticket-lint.py": [Rule("python3", None, True)]}
        self.assertEqual(len(problems(lint, covering, {})), 1)
        self.assertIn("code-repo.sh", problems(lint, covering, {})[0])
        self.assertEqual(problems(lint, self.rules(), {}), [])

    def test_code_repo_rule_is_in_the_base_group_and_written_to_settings(self):
        out = self.s.run("scripts/allow.py", self.s.code, check=True).stdout
        with open(os.path.join(self.s.code, ".claude", "settings.local.json")) as f:
            allow = json.load(f)["permissions"]["allow"]
        rule = f"Bash(bash {os.path.join(PLUGIN_ROOT, 'scripts')}/code-repo.sh *)"
        self.assertIn("  " + rule + "\n", out)
        self.assertIn(rule, allow)

    def test_question_bot_is_allowed_for_start_only(self):
        rules = self.rules()
        start = collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start x")
        self.assertEqual(problems(start, rules, {}), [])
        for sub in ("stop", "status", "forget", "install-service", "uninstall-service", "run"):
            with self.subTest(sub):
                call = collect_calls(f"bash ${{CLAUDE_PLUGIN_ROOT}}/scripts/question-bot.sh {sub} x")
                self.assertEqual(len(problems(call, rules, {})), 1)

    def test_rules_parse_for_every_bash_and_python_rule(self):
        rules = self.rules()
        self.assertIn(Rule("bash", "start", True), rules["serve.sh"])
        self.assertIn(Rule("bash", None, False), rules["locate.sh"])
        self.assertIn(Rule("python3", None, True), rules["ticket-lint.py"])
        self.assertIn(Rule("python3", None, True), rules["control.py"])

    def test_unlisted_script_is_a_problem(self):
        calls = collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/brand-new.sh x")
        self.assertEqual(len(problems(calls, self.rules(), EXEMPT)), 1)

    def test_prefix_in_front_of_an_allowed_script_is_a_problem(self):
        for text in ("timeout 60 bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh status",
                     "FOO=1 bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh status"):
            with self.subTest(text):
                self.assertEqual(len(problems(collect_calls(text), self.rules(), EXEMPT)), 1)

    def test_gated_subcommand_is_matched_on_its_subcommand(self):
        rules = self.rules()
        for sub in ("start", "stop", "status"):
            self.assertEqual(problems(collect_calls(
                f"bash ${{CLAUDE_PLUGIN_ROOT}}/scripts/serve.sh {sub} 80"), rules, {}), [])
        self.assertEqual(len(problems(collect_calls(
            "bash ${CLAUDE_PLUGIN_ROOT}/scripts/serve.sh restart 80"), rules, {})), 1)

    def test_pinned_shapes_hold_in_both_interpreters(self):
        base, run = self.printed("--print"), self.printed("--print", "--with-run")
        for interp, ext in (("python3", "py"), ("bash", "sh")):
            with self.subTest(interp):
                serve = f"serve.{ext}"
                self.assertEqual(sorted(r.sub for r in base[serve]), ["status", "stop"])
                self.assertEqual(sorted(r.sub for r in run[serve]), ["start", "status", "stop"])
                self.assertEqual(base[f"question-bot.{ext}"], [Rule(interp, "start", True)])
                self.assertEqual(base[f"locate.{ext}"], [Rule(interp, None, False)])
                for text, rules in ((f"serve.{ext} restart 80", run), (f"question-bot.{ext} stop x", base),
                                    (f"locate.{ext} x", base), (f"serve.{ext} start 80", base)):
                    call = collect_calls(f"{interp} ${{CLAUDE_PLUGIN_ROOT}}/scripts/{text}")
                    self.assertEqual(len(problems(call, rules, {})), 1, text)
                for text, rules in ((f"serve.{ext} start 80", run), (f"question-bot.{ext} start x", base),
                                    (f"locate.{ext}", base)):
                    call = collect_calls(f"{interp} ${{CLAUDE_PLUGIN_ROOT}}/scripts/{text}")
                    self.assertEqual(problems(call, rules, {}), [], text)

    def test_exempt_entries_have_a_reason(self):
        for name, reason in EXEMPT.items():
            with self.subTest(name):
                self.assertTrue(reason.strip())

    def test_exempt_entries_are_not_stale(self):
        self.assertEqual(stale_entries(EXEMPT, self.rules(), prompt_calls()), [])

    def test_allowed_or_uncalled_exempt_entry_is_stale(self):
        calls = collect_calls("bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh x\n"
                              "bash ${CLAUDE_PLUGIN_ROOT}/scripts/other.sh x")
        exempt = {"lock.sh": "r", "gone.sh": "r", "other.sh": "r"}
        self.assertEqual(stale_entries(exempt, self.rules(), calls), ["gone.sh", "lock.sh"])

    def test_every_prompt_call_is_allowed_or_exempt(self):
        calls = prompt_calls()
        self.assertGreater(len(calls), 40)
        self.assertEqual(problems(calls, self.rules(), EXEMPT), [])


if __name__ == "__main__":
    unittest.main()
