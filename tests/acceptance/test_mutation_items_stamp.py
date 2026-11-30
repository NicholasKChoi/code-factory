import os
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/mutation-items.sh"
BODY = "it('a', () => {\n  expect(1).toBe(1);\n});\n"


class StampTest(ScratchCase):
    with_state = False

    def stamp(self, base):
        done = self.s.run(SCRIPT, self.s.code, base)
        self.assertEqual(done.returncode, 0, done.stderr)
        first = done.stdout.splitlines()[0].split(" ")
        self.assertEqual((len(first), first[0]), (3, "at"))
        return first[2]

    def write(self, path, text):
        full = os.path.join(self.s.code, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def test_hash_covers_the_path_not_only_the_content(self):
        base = self.s.git("rev-parse", "HEAD")
        self.write("a.test.ts", BODY)
        first = self.stamp(base)
        os.remove(os.path.join(self.s.code, "a.test.ts"))
        self.write("b.test.ts", BODY)
        self.assertNotEqual(self.stamp(base), first)

    def test_untracked_non_test_file_leaves_the_hash_alone(self):
        base = self.s.git("rev-parse", "HEAD")
        self.write("a.test.ts", BODY)
        before = self.stamp(base)
        self.write("notes.txt", "x\n")
        self.write("src/b.ts", "x\n")
        self.assertEqual(self.stamp(base), before)

    def test_directory_symlink_under_a_test_dir_follows_its_target(self):
        base = self.s.git("rev-parse", "HEAD")
        os.makedirs(os.path.join(self.s.code, "tests"))
        link = os.path.join(self.s.code, "tests", "link")
        os.symlink("/tmp", link)
        first = self.stamp(base)
        os.remove(link)
        os.symlink("/var", link)
        self.assertNotEqual(self.stamp(base), first)

    def run_quiet(self, base):
        done = self.s.run(SCRIPT, self.s.code, base)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("unreadable", done.stderr)
        return done.stdout.splitlines()[0].split(" ")[2]

    def test_untracked_nested_repo_is_quiet_and_follows_its_head(self):
        base = self.s.git("rev-parse", "HEAD")
        sub = os.path.join(self.s.code, "tests", "sub")
        os.makedirs(sub)
        self.s.git("init", "-q", cwd=sub)
        self.s.commit(sub, "x.txt", "x\n", "sub")
        first = self.run_quiet(base)
        self.s.commit(sub, "x.txt", "y\n", "sub moves")
        self.assertNotEqual(self.run_quiet(base), first)

    def test_untracked_directory_symlink_is_quiet(self):
        base = self.s.git("rev-parse", "HEAD")
        os.makedirs(os.path.join(self.s.code, "tests"))
        os.symlink("/tmp", os.path.join(self.s.code, "tests", "link"))
        self.run_quiet(base)

    def test_uninitialized_submodule_dir_ignores_outer_commits(self):
        base = self.s.git("rev-parse", "HEAD")
        head = self.s.git("rev-parse", "HEAD")
        self.s.git("update-index", "--add", "--cacheinfo", "160000,%s,tests/sub" % head)
        self.s.git("commit", "-q", "-m", "add gitlink")
        os.makedirs(os.path.join(self.s.code, "tests", "sub"), exist_ok=True)
        first = self.run_quiet(base)
        self.write("src/other.txt", "x\n")
        self.s.git("add", "src/other.txt")
        self.s.git("commit", "-q", "-m", "outer moves")
        self.assertEqual(self.run_quiet(base), first)

    def test_unreadable_untracked_non_test_file_is_still_named(self):
        base = self.s.git("rev-parse", "HEAD")
        os.symlink("no-such-target", os.path.join(self.s.code, "notes.txt"))
        done = self.s.run(SCRIPT, self.s.code, base)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("skipped notes.txt: unreadable", done.stderr)


if __name__ == "__main__":
    unittest.main()
