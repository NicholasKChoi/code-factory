import os
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/mutation-items.sh"

JS = """it('a', () => {
  expect(1).toBe(1);
});
test("b", () => {});
it.each([
  [1, 2],
  { a: 1 },
])('c', (x) => {
  const y = [
    [3],
  ];
});
test.each([[1]])('d', () => {});
"""

PY = """import pytest

class T(unittest.TestCase):
    def test_a(self):
        assert 1 == 1
        self.assertEqual(1, 1)
        with self.subTest(x=1):
            pass

@pytest.mark.parametrize("a,b", [
    (1, 2),
    pytest.param(3, 4, id="x"),
])
def test_b(a, b):
    x = [
        (1, 2),
    ]
"""

GO = """package a

func TestA(t *testing.T) {
	tests := []struct {
		name string
		want int
	}{
		{"one", 1},
		{name: "two", want: 2},
	}
	for _, tc := range tests {
		if got != tc.want { t.Errorf("x") }
		t.Fatal("y")
		require.Equal(t, 1, 1)
		assert.True(t, true)
	}
	m := map[string]tc{
		"a": {1},
	}
}
"""

BATS = """@test "a" {
  assert_equal 1 1
}
"""

RECOGNIZED = [
    ("js", "a.test.ts", JS, [
        (1, "test"), (2, "assertion"), (4, "test"), (5, "test"), (6, "row"), (7, "row"), (13, "test")]),
    ("python", "test_a.py", PY, [
        (4, "test"), (5, "assertion"), (6, "assertion"), (7, "row"), (10, "row"), (11, "row"),
        (12, "row"), (14, "test")]),
    ("go", "a_test.go", GO, [
        (3, "test"), (8, "row"), (9, "row"), (12, "assertion"), (13, "assertion"), (14, "assertion"),
        (15, "assertion"), (18, "row")]),
    ("shell test dir", "tests/a.bats", BATS, [(1, "test"), (2, "assertion")]),
    ("python double triple-quoted string", "tests/test_s.py", 'X = """\nassert 1\n"""\n', []),
    ("python single triple-quoted string", "tests/test_s.py", "X = '''\nassert 1\n'''\n", []),
    ("js template literal", "s.test.ts", "const s = `\nexpect(1);\n`;\n", []),
    ("js escaped backtick in template literal", "s.test.ts", "const s = `a \\` b\nexpect(1);\n`;\nexpect(2);\n",
     [(4, "assertion")]),
]

BASE_JS = """it('old', () => {
  expect(0).toBe(0);
});
"""

TWO_TESTS = """it('a', () => {
  expect(1).toBe(1);
});
it('b', () => {
  expect(2).toBe(2);
});
"""


class MutationItemsTest(ScratchCase):
    with_state = False

    def output(self, base="HEAD"):
        done = self.s.run(SCRIPT, self.s.code, base)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.splitlines()

    def items(self, base="HEAD"):
        return self.output(base)[1:]

    def stamp(self, base="HEAD"):
        first = self.output(base)[0].split(" ")
        self.assertEqual((len(first), first[0]), (3, "at"))
        return first[2]

    def write(self, path, text):
        full = os.path.join(self.s.code, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def committed(self, path, text):
        self.s.commit(self.s.code, path, text, "base")

    def test_every_recognition_pattern_in_a_new_untracked_file(self):
        for label, path, text, expected in RECOGNIZED:
            with self.subTest(language=label):
                self.write(path, text)
                lines = text.split("\n")
                want = ["%s:%d %s %s" % (path, n, kind, lines[n - 1].strip()) for n, kind in expected]
                try:
                    self.assertEqual(self.items(), want)
                finally:
                    os.remove(os.path.join(self.s.code, path))

    def test_committed_work_is_read_against_the_base(self):
        base = self.s.git("rev-parse", "HEAD")
        self.committed("a.test.ts", TWO_TESTS)
        self.assertEqual(self.items(base), ["a.test.ts:1 test it('a', () => {", "a.test.ts:2 assertion expect(1).toBe(1);", "a.test.ts:4 test it('b', () => {", "a.test.ts:5 assertion expect(2).toBe(2);"])
        self.assertEqual(self.items("HEAD"), [])

    def test_base_changes_after_the_fork_are_not_items(self):
        self.committed("a.test.ts", BASE_JS)
        self.s.git("branch", "feature")
        self.committed("a.test.ts", BASE_JS.replace("toBe(0)", "toBe(9)"))
        self.s.git("checkout", "-q", "feature")
        self.assertNotEqual(self.s.git("rev-parse", "main"), self.s.git("merge-base", "main", "HEAD"))
        self.assertEqual(self.items("main"), [])

    def test_lines_are_new_side_numbers_of_the_added_lines(self):
        self.committed("a.test.ts", BASE_JS)
        self.write("a.test.ts", "// one\n// two\n" + BASE_JS.replace(
            "});\n", "  expect(1).toBe(1);\n});\nit('new', () => {\n  expect(2).toBe(2);\n});\n"))
        self.assertEqual(self.items(), [
            "a.test.ts:5 assertion expect(1).toBe(1);",
            "a.test.ts:7 test it('new', () => {",
            "a.test.ts:8 assertion expect(2).toBe(2);",
        ])

    def test_changed_assertion_is_an_item(self):
        self.committed("a.test.ts", BASE_JS)
        self.write("a.test.ts", BASE_JS.replace("toBe(0)", "toBe(5)"))
        self.assertEqual(self.items(), ["a.test.ts:2 assertion expect(0).toBe(5);"])

    def test_moved_or_reindented_tests_are_not_items(self):
        self.committed("a.test.ts", TWO_TESTS)
        swapped = "it('b', () => {\n  expect(2).toBe(2);\n});\nit('a', () => {\n  expect(1).toBe(1);\n});\n"
        indented = "describe('x', () => {\n" + "".join(
            "  " + line + "\n" for line in TWO_TESTS.splitlines()) + "});\n"
        for label, text in (("swapped", swapped), ("re-indented", indented)):
            with self.subTest(change=label):
                self.write("a.test.ts", text)
                self.assertEqual(self.items(), [])

    def test_new_copy_of_a_removed_assertion_is_still_an_item(self):
        self.committed("a.test.ts", "it('a', () => {\n  expect(1).toBe(1);\n});\n"
                       "it('z', () => {\n  expect(3).toBe(3);\n});\n")
        self.write("a.test.ts", "it('a', () => {\n  expect(7).toBe(7);\n});\n"
                   "it('z', () => {\n  expect(3).toBe(3);\n  expect(1).toBe(1);\n  expect(1).toBe(1);\n});\n")
        self.assertEqual(self.items(), [
            "a.test.ts:2 assertion expect(7).toBe(7);",
            "a.test.ts:7 assertion expect(1).toBe(1);",
        ])

    def test_only_test_files_are_read(self):
        self.write("a.test.ts", "it('a', () => {});\n")
        self.write("src/a.ts", "it('not a test file', () => {});\n")
        self.assertEqual(self.items(), ["a.test.ts:1 test it('a', () => {});"])

    def test_unrecognized_test_file_is_named_on_stderr(self):
        self.write("tests/data.json", "{}\n")
        done = self.s.run(SCRIPT, self.s.code, "HEAD")
        self.assertEqual(done.returncode, 0)
        self.assertEqual(len(done.stdout.splitlines()), 1)
        self.assertIn("tests/data.json", done.stderr)

    def test_at_line_comes_first_with_head_and_also_without_items(self):
        head = self.s.git("rev-parse", "HEAD")
        self.assertRegex(self.output()[0], "^at %s [0-9a-f]{16}$" % head)
        self.assertEqual(len(self.output()), 1)
        self.write("a.test.ts", "it('a', () => {});\n")
        self.assertEqual(self.items(), ["a.test.ts:1 test it('a', () => {});"])

    def test_hash_is_the_same_once_the_test_file_state_is_committed(self):
        base = self.s.git("rev-parse", "HEAD")
        self.committed("a.test.ts", BASE_JS)
        head = self.s.git("rev-parse", "HEAD")
        edited = BASE_JS.replace("toBe(0)", "toBe(5)")
        cases = {
            "unstaged edit": lambda: self.write("a.test.ts", edited),
            "staged edit": lambda: (self.write("a.test.ts", edited), self.s.git("add", "a.test.ts")),
            "untracked file": lambda: self.write("b.test.ts", TWO_TESTS),
        }
        for label, make in cases.items():
            with self.subTest(state=label):
                self.s.git("reset", "-q", "--hard", head)
                self.s.git("clean", "-qfd")
                make()
                loose = self.stamp(base)
                self.s.git("add", "-A")
                self.s.git("commit", "-q", "-m", label)
                self.assertEqual(self.stamp(base), loose)

    def test_deleted_test_file_is_part_of_the_hash(self):
        self.committed("a.test.ts", BASE_JS)
        self.committed("b.test.ts", TWO_TESTS)
        base = self.s.git("rev-parse", "HEAD")
        before = self.stamp(base)
        self.s.git("rm", "-q", "a.test.ts")
        one = self.stamp(base)
        self.assertNotEqual(one, before)
        os.remove(os.path.join(self.s.code, "b.test.ts"))
        self.assertNotEqual(self.stamp(base), one)

    def test_hash_follows_the_test_file_state_only(self):
        base = self.s.git("rev-parse", "HEAD")
        self.committed("a.test.ts", BASE_JS)
        start = self.stamp(base)
        self.assertEqual(self.stamp(base), start)
        self.write("src/a.ts", "x\n")
        self.assertEqual(self.stamp(base), start)
        self.write("a.test.ts", BASE_JS.replace("toBe(0)", "toBe(5)"))
        edited = self.stamp(base)
        self.assertNotEqual(edited, start)
        self.s.git("commit", "-q", "-a", "--amend", "--no-edit")
        self.assertEqual(self.stamp(base), edited)
        self.write("b.test.ts", TWO_TESTS)
        self.assertNotEqual(self.stamp(base), edited)

    def test_submodule_under_a_test_dir_is_hashed_by_its_head(self):
        base = self.s.git("rev-parse", "HEAD")
        sub = os.path.join(self.s.code, "tests", "sub")
        os.makedirs(sub)
        self.s.git("init", "-q", cwd=sub)
        self.s.commit(sub, "x.txt", "x\n", "sub")
        loose = self.stamp(base)
        self.s.git("add", "tests/sub")
        self.s.git("commit", "-q", "-m", "add submodule")
        self.assertEqual(self.stamp(base), loose)
        self.s.commit(sub, "x.txt", "y\n", "sub moves")
        self.assertNotEqual(self.stamp(base), loose)

    def test_usage_errors(self):
        for args in ((), (self.s.code,), ("", "HEAD"), (self.s.code, ""), (self.s.code, "HEAD", "x")):
            with self.subTest(args=args):
                done = self.s.run(SCRIPT, *args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")

    def test_failures_exit_1_with_nothing_on_stdout(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        for target, base in ((plain, "HEAD"), (self.s.code, "no-such-ref"), (self.s.code, "--bogus")):
            with self.subTest(target=target, base=base):
                self.write("a.test.ts", "it('a', () => {});\n")
                done = self.s.run(SCRIPT, target, base)
                self.assertEqual(done.returncode, 1)
                self.assertEqual(done.stdout, "")


if __name__ == "__main__":
    unittest.main()
