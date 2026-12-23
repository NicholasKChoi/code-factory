"""State-machine model of scripts/mutation-items (tests/acceptance/models/mutation-items.json).

A state is the work tree's change against HEAD, read from `git status --porcelain` and the one file it
names. The base is always HEAD, so the items are the added test line of the state. An input builds its own
argument (a plain directory, a commit with no shared history, report files beside the work tree), so the
same state serves listing and `check` calls. A report's hash comes from the live script's listing of
the state (the `.py` once it exists), as a recorded run would quote it, whichever impl runs the input, so a
`check` transition run on the archived `.sh` also fails when the two impls hash a state differently; its
item row names `a.test.ts:1`, the one item of every state that lists one.
"""
import os
import unittest

from fixture import PLUGIN_ROOT
from modelcheck import ModelCase

TEST_LINE = "it('a', () => {});\n"
STALE_HASH = "0" * 16
ITEM = "a.test.ts:1"


class MutationItemsModel(ModelCase):
    MODEL = "mutation-items"
    with_state = False

    def write(self, path, text):
        full = os.path.join(self.s.code, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def status(self):
        return self.s.git("status", "--porcelain", "-uall")

    def holds(self, porcelain, path=None, text=None):
        if self.status() != porcelain.strip():
            return False
        if path is None:
            return True
        with open(os.path.join(self.s.code, path)) as f:
            return f.read() == text

    def state_clean(self):
        pass

    def state_tracked_edit(self):
        self.s.commit(self.s.code, "a.test.ts", "// base\n", "base")
        self.write("a.test.ts", TEST_LINE)

    def state_staged_edit(self):
        self.state_tracked_edit()
        self.s.git("add", "a.test.ts")

    def state_untracked_test(self):
        self.write("a.test.ts", TEST_LINE)

    def state_deleted_test(self):
        self.s.commit(self.s.code, "a.test.ts", TEST_LINE, "base")
        os.remove(os.path.join(self.s.code, "a.test.ts"))

    def state_moved_line(self):
        self.s.commit(self.s.code, "m.test.ts", "it('a', () => {});\nit('b', () => {});\n", "base")
        self.write("m.test.ts", "it('b', () => {});\nit('a', () => {});\n")

    def state_non_test_change(self):
        self.write("src/a.ts", "x\n")

    def state_skipped_kind(self):
        self.write("tests/data.json", "{}\n")

    def is_clean(self):
        return self.holds("")

    def is_tracked_edit(self):
        return self.holds(" M a.test.ts", "a.test.ts", TEST_LINE)

    def is_staged_edit(self):
        return self.holds("M  a.test.ts", "a.test.ts", TEST_LINE)

    def is_untracked_test(self):
        return self.holds("?? a.test.ts", "a.test.ts", TEST_LINE)

    def is_deleted_test(self):
        return self.holds(" D a.test.ts")

    def is_moved_line(self):
        return self.holds(" M m.test.ts", "m.test.ts", "it('b', () => {});\nit('a', () => {});\n")

    def is_non_test_change(self):
        return self.holds("?? src/a.ts", "src/a.ts", "x\n")

    def is_skipped_kind(self):
        return self.holds("?? tests/data.json", "tests/data.json", "{}\n")

    def listed_hash(self):
        live = "mutation-items.py" if os.path.isfile(
            os.path.join(PLUGIN_ROOT, "scripts", "mutation-items.py")) else "mutation-items.sh"
        done = self.s.run(os.path.join("scripts", live), self.s.code, "HEAD", check=True)
        return done.stdout.split("\n")[0].split(" ")[2]

    def report(self, name, hash=None, rows=True, at=True, section=True):
        path = os.path.join(self.s.root, name)
        out = ["# report", "", "## Report"]
        if section:
            out += ["## Mutation checks", ""]
            if at:
                out += ["`at abcdef1 %s`" % (hash or self.listed_hash()), ""]
            out += ["| item | break | failing line |", "|---|---|---|"]
            if rows is True:
                out += ["| `%s` | flip | t.py:1 |" % ITEM]
            elif rows:
                out += rows
        out += ["", "## Verdict", "verdict: needs_review"]
        with open(path, "w") as f:
            f.write("\n".join(out) + "\n")
        return path

    def checked(self, *reports, flags=()):
        return ["check", *flags, self.s.code, "HEAD", *reports], {}

    def input_list(self):
        return [self.s.code, "HEAD"], {}

    def input_list_plain_dir(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        return [plain, "HEAD"], {}

    def input_list_bad_base(self):
        return [self.s.code, "no-such-ref"], {}

    def input_list_orphan_base(self):
        tree = self.s.git("hash-object", "-t", "tree", "-w", "/dev/null")
        return [self.s.code, self.s.git("commit-tree", "-m", "orphan", tree)], {}

    def input_usage_one_argument(self):
        return [self.s.code], {}

    def input_usage_empty_argument(self):
        return ["", "HEAD"], {}

    def input_check_as_checkout(self):
        return ["check", "HEAD"], {}

    def input_check_clean(self):
        return self.checked(self.report("impl-1.md"))

    def input_check_missing_row(self):
        return self.checked(self.report("impl-1.md", rows=False))

    def input_check_none_row(self):
        return self.checked(self.report("impl-1.md", rows=["| `%s` | flip | none |" % ITEM]))

    def input_check_stale(self):
        return self.checked(self.report("impl-1.md", hash=STALE_HASH))

    def input_check_skip_hash(self):
        return self.checked(self.report("impl-1.md", hash=STALE_HASH), flags=("--skip-hash",))

    def input_check_skip_item(self):
        return self.checked(self.report("impl-1.md", rows=False), flags=("--skip-item", ITEM))

    def input_check_no_section(self):
        return self.checked(self.report("impl-1.md", section=False))

    def input_check_no_at(self):
        return self.checked(self.report("impl-1.md", at=False))

    def input_check_unreadable(self):
        return self.checked(os.path.join(self.s.root, "impl-2.md"))

    def input_check_newest(self):
        return self.checked(self.report("impl-9.md"), self.report("impl-10.md", hash=STALE_HASH))

    def input_check_bad_base(self):
        return ["check", self.s.code, "no-such-ref", self.report("impl-1.md", hash=STALE_HASH)], {}

    def input_check_plain_dir(self):
        plain = os.path.join(self.s.root, "plain")
        os.mkdir(plain)
        return ["check", plain, "HEAD", self.report("impl-1.md", hash=STALE_HASH)], {}

    def input_check_usage_name(self):
        return self.checked(self.report("notes.md"))

    def input_check_usage_empty(self):
        return ["check", "", "HEAD", self.report("impl-1.md", hash=STALE_HASH)], {}

    def input_check_usage_skip_novalue(self):
        return self.checked(self.report("impl-1.md", hash=STALE_HASH), flags=("--skip-item", ""))


class ModelOriginTest(unittest.TestCase):
    def test_the_live_sh_is_gone_and_the_py_exists(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN_ROOT, "scripts", "mutation-items.sh")))
        self.assertTrue(os.path.isfile(os.path.join(PLUGIN_ROOT, "scripts", "mutation-items.py")))


if __name__ == "__main__":
    unittest.main()
