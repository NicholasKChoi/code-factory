import json
import os
import shlex
import unittest

from fixture import PLUGIN_ROOT, ScratchCase
from test_allow_coverage import CALL, PROMPT_DIRS

SCRIPT = "scripts/pass-context.sh"
UNITS = ("gate", "batch-gate", "milestone-stage", "ticket-stage", "discovery", "debug", "babysit")
REJECTED = ("simplify", "suite", "tech-lead", "push", "auto-merge", "rebase", "rebases", "routing",
            "question", "GATE", "gate-x", "", "gate batch-gate", "check")
CAP = "120000"
OLD_MARKER = "old marker\n"


def event(parent=None, **usage):
    return json.dumps({"type": "assistant", "parent_tool_use_id": parent,
                       "message": {"usage": usage}})


def top(tokens):
    return event(input_tokens=2, cache_creation_input_tokens=1000,
                 cache_read_input_tokens=tokens - 1002, output_tokens=492)


def sub_agent(tokens):
    return event("toolu_01abc", input_tokens=tokens, output_tokens=10)


class PassContextCase(ScratchCase):
    with_state = False

    def stream(self, *lines, name="drive.out"):
        path = os.path.join(self.s.root, name)
        with open(path, "w") as f:
            f.write("".join(line + "\n" for line in lines))
        return path

    def marker(self, path, text=OLD_MARKER):
        with open(path + ".cap", "w") as f:
            f.write(text)

    def read_marker(self, path):
        with open(path + ".cap") as f:
            return f.read()

    def check(self, *args, stream=None, cap=None):
        env = {}
        if stream is not None:
            env["CODE_FACTORY_DRIVE_STREAM"] = stream
        if cap is not None:
            env["CODE_FACTORY_DRIVE_CONTEXT_CAP"] = cap
        return self.s.run(SCRIPT, *args, env=env)

    def over_stream(self):
        path = self.stream(top(130000))
        self.marker(path)
        return path


class UsageTest(PassContextCase):
    def test_argument_errors_exit_2_before_reading_env_or_stream(self):
        rows = {
            "no argument": (),
            "another subcommand": ("status", "gate"),
            "check with no unit": ("check",),
            "extra argument": ("check", "gate", "gate"),
        }
        for name, args in rows.items():
            with self.subTest(name):
                path = self.over_stream()
                done = self.check(*args, stream=path, cap=CAP)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn("usage", done.stderr)
                self.assertEqual(self.read_marker(path), OLD_MARKER)

    def test_every_table_unit_reaches_the_cap_check(self):
        for unit in UNITS:
            with self.subTest(unit):
                path = self.over_stream()
                done = self.check("check", unit, stream=path, cap=CAP)
                self.assertEqual((done.returncode, done.stdout), (3, "over 130000 120000\n"))

    def test_a_name_not_in_the_table_exits_2_and_never_reaches_the_cap_check(self):
        for unit in REJECTED:
            with self.subTest(unit):
                path = self.over_stream()
                done = self.check("check", unit, stream=path, cap=CAP)
                self.assertEqual((done.returncode, done.stdout), (2, ""))
                self.assertIn("usage", done.stderr)
                self.assertEqual(self.read_marker(path), OLD_MARKER)

    def test_invalid_cap_exits_2_whatever_the_stream_variable_holds(self):
        for cap in ("abc", "-1", "1.5", "12k", " 5"):
            for stream in (None, self.over_stream()):
                with self.subTest(cap=cap, stream=stream):
                    done = self.check("check", "gate", stream=stream, cap=cap)
                    self.assertEqual((done.returncode, done.stdout), (2, ""))
                    self.assertIn("usage", done.stderr)


class OffTest(PassContextCase):
    def test_off_without_reading_the_stream(self):
        live = self.over_stream()
        missing = os.path.join(self.s.root, "missing.out")
        rows = {
            "stream unset": (None, CAP),
            "stream empty": ("", CAP),
            "cap unset, stream missing": (missing, None),
            "cap empty, stream missing": (missing, ""),
            "cap 0, stream missing": (missing, "0"),
            "cap 00, stream missing": (missing, "00"),
            "cap 0, over-cap stream": (live, "0"),
        }
        for name, (stream, cap) in rows.items():
            with self.subTest(name):
                done = self.check("check", "gate", stream=stream, cap=cap)
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "off\n", ""))
        self.assertEqual(self.read_marker(live), OLD_MARKER)
        self.assertFalse(os.path.exists(missing + ".cap"))


class StreamTest(PassContextCase):
    def test_unreadable_stream_exits_1_with_no_stdout(self):
        directory = os.path.join(self.s.root, "dir.out")
        os.mkdir(directory)
        for path in (os.path.join(self.s.root, "missing.out"), directory):
            with self.subTest(path):
                done = self.check("check", "gate", stream=path, cap=CAP)
                self.assertEqual((done.returncode, done.stdout), (1, ""))
                self.assertIn(path, done.stderr)

    def test_the_comparison_is_inclusive_at_the_cap(self):
        rows = {119999: (0, "ok 119999 120000\n"), 120000: (3, "over 120000 120000\n")}
        for tokens, expected in rows.items():
            with self.subTest(tokens):
                done = self.check("check", "gate", stream=self.stream(top(tokens)), cap=CAP)
                self.assertEqual((done.returncode, done.stdout), expected)

    def test_only_the_last_top_level_event_counts(self):
        path = self.stream(top(200000), top(50000), sub_agent(300000))
        done = self.check("check", "gate", stream=path, cap=CAP)
        self.assertEqual((done.returncode, done.stdout), (0, "ok 50000 120000\n"))

    def test_context_sums_the_three_input_fields_with_an_absent_field_as_0(self):
        rows = {
            "no input_tokens": ({"cache_creation_input_tokens": 200, "cache_read_input_tokens": 3000},
                                3200),
            "no cache_creation": ({"input_tokens": 10, "cache_read_input_tokens": 1000}, 1010),
            "no cache_read": ({"input_tokens": 7, "cache_creation_input_tokens": 400}, 407),
        }
        for name, (usage, tokens) in rows.items():
            with self.subTest(name):
                path = self.stream(event(**usage, output_tokens=5000))
                done = self.check("check", "gate", stream=path, cap=CAP)
                self.assertEqual((done.returncode, done.stdout), (0, f"ok {tokens} 120000\n"))

    def test_no_top_level_assistant_event_is_0(self):
        path = self.stream(json.dumps({"type": "system", "subtype": "init"}),
                           json.dumps({"type": "user", "message": {"usage": {"input_tokens": 9}}}),
                           sub_agent(500000))
        done = self.check("check", "gate", stream=path, cap=CAP)
        self.assertEqual((done.returncode, done.stdout), (0, "ok 0 120000\n"))

    def test_a_line_that_is_not_a_json_object_is_skipped(self):
        bad_lines = {
            "cut-off object": '{"type":"assistant","parent_tool_use_id":null,"message":{"usage":{"inp',
            "array": '[{"type":"assistant"}]',
            "scalar": "42",
            "null": "null",
            "empty": "",
        }
        for name, bad in bad_lines.items():
            for tokens, code in ((100000, 0), (130000, 3)):
                with self.subTest(name, tokens=tokens):
                    path = self.stream(top(150000), bad, top(tokens), bad)
                    done = self.check("check", "gate", stream=path, cap=CAP)
                    self.assertEqual(done.returncode, code, done.stderr)
                    self.assertEqual(done.stdout.split()[1], str(tokens))


class MarkerTest(PassContextCase):
    def test_over_replaces_the_marker(self):
        path = self.over_stream()
        done = self.check("check", "gate", stream=path, cap=CAP)
        self.assertEqual(done.returncode, 3)
        self.assertEqual(self.read_marker(path), "130000 120000\n")

    def test_ok_leaves_the_marker(self):
        path = self.stream(top(100000))
        self.marker(path)
        done = self.check("check", "gate", stream=path, cap=CAP)
        self.assertEqual((done.returncode, done.stdout), (0, "ok 100000 120000\n"))
        self.assertEqual(self.read_marker(path), OLD_MARKER)

    def test_unwritable_marker_still_prints_over_and_exits_3(self):
        path = self.stream(top(130000))
        os.mkdir(path + ".cap")
        done = self.check("check", "gate", stream=path, cap=CAP)
        self.assertEqual((done.returncode, done.stdout), (3, "over 130000 120000\n"))
        self.assertIn(path + ".cap", done.stderr)


class PromptCallTest(PassContextCase):
    def prompt_calls(self):
        calls = []
        for d in PROMPT_DIRS:
            for dirpath, _, files in os.walk(os.path.join(PLUGIN_ROOT, d)):
                for f in sorted(files):
                    if f.endswith(".md"):
                        with open(os.path.join(dirpath, f)) as fh:
                            text = fh.read()
                        calls += [m.group("rest").split("`")[0] for m in CALL.finditer(text)
                                  if m.group("name") == "pass-context.sh"]
        return calls

    def test_every_prompt_call_is_one_the_script_accepts(self):
        calls = self.prompt_calls()
        self.assertGreater(len(calls), 0)
        for rest in calls:
            with self.subTest(rest):
                done = self.check(*shlex.split(rest, comments=True))
                self.assertEqual((done.returncode, done.stdout), (0, "off\n"), done.stderr)


class AllowRuleTest(ScratchCase):
    def test_base_group_allows_pass_context_and_drive_cost(self):
        out = self.s.run("scripts/allow.sh", self.s.code, check=True).stdout
        with open(os.path.join(self.s.code, ".claude", "settings.local.json")) as f:
            allow = json.load(f)["permissions"]["allow"]
        scripts = os.path.join(PLUGIN_ROOT, "scripts")
        for rule in (f"Bash(bash {scripts}/pass-context.sh *)",
                     f"Bash(python3 {scripts}/drive-cost.py *)"):
            with self.subTest(rule):
                self.assertIn("  " + rule + "\n", out)
                self.assertIn(rule, allow)


if __name__ == "__main__":
    unittest.main()
