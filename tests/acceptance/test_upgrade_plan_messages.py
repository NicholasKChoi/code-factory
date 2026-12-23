import os
import unittest

from test_upgrade_plan import UpgradePlanCase


class UpgradePlanMessageTest(UpgradePlanCase):
    def test_a_wrong_argument_count_prints_the_usage_line_and_nothing_on_stdout(self):
        for args in ((), ("only-one",), ("a", "b", "c")):
            with self.subTest(len(args)):
                done = self.run_script("upgrade-plan.py", *args)
                self.assertEqual(done.returncode, 2)
                self.assertEqual(done.stdout, "")
                self.assertEqual(done.stderr, "usage: upgrade-plan.py <FACTORY_DIR> <PROJECT_DIR>\n")

    def test_a_factory_dir_without_repo_md_carries_the_callees_message(self):
        self.migration("001-a.md")
        empty = os.path.join(self.s.root, "no-state")
        os.mkdir(empty)
        done = self.plan(empty, self.s.project)
        self.assertEqual(done.returncode, 2)
        self.assertEqual(done.stdout, "")
        self.assertRegex(done.stderr, r"^upgrade-plan\.py: state-version\.py exited \d+: .*no REPO\.md in " + empty)


if __name__ == "__main__":
    unittest.main()
