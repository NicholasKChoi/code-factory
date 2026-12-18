import os
import unittest

from fixture import ScratchCase

SCRIPT = "scripts/mutation-items.sh"

A_TEST = "it('a', () => {});\n" + "// filler\n" * 10 + "it('b', () => {});\n"
B_TEST = "it('c', () => {});\n"
ITEMS = ["a.test.ts:1", "a.test.ts:12", "b.test.ts:1"]


class MutationItemsCheckTest(ScratchCase):
    with_state = False

    def setUp(self):
        super().setUp()
        for path, text in (("a.test.ts", A_TEST), ("b.test.ts", B_TEST)):
            with open(os.path.join(self.s.code, path), "w") as f:
                f.write(text)
        done = self.s.run(SCRIPT, self.s.code, "HEAD", check=True)
        lines = done.stdout.splitlines()
        self.hash = lines[0].split(" ")[2]
        self.assertEqual([line.split(" ")[0] for line in lines[1:]], ITEMS)

    def report(self, name, rows, at=True, hash=None, section=True):
        path = os.path.join(self.s.root, name)
        out = ["# report", "", "## Report"]
        if section:
            out += ["## Mutation checks", ""]
            if at:
                out += ["`at abcdef1 %s`" % (hash or self.hash), ""]
            out += ["| item | break | failing line |", "|---|---|---|"]
            out += rows
        out += ["", "## Verdict", "verdict: needs_review"]
        with open(path, "w") as f:
            f.write("\n".join(out) + "\n")
        return path

    def full(self, items=ITEMS):
        return ["| `%s` | flip | t.py:1 |" % item for item in items]

    def check(self, *reports, flags=()):
        return self.s.run(SCRIPT, "check", *flags, self.s.code, "HEAD", *reports)

    def test_complete_record_is_clean(self):
        done = self.check(self.report("impl-1.md", self.full()))
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_each_item_without_a_row_is_reported_by_its_file_line(self):
        for dropped in ITEMS:
            with self.subTest(dropped=dropped):
                done = self.check(self.report("impl-1.md", self.full([i for i in ITEMS if i != dropped])))
                self.assertEqual(done.returncode, 1)
                self.assertEqual(done.stdout.splitlines(), ["%s: missing item row" % dropped])

    def test_row_naming_two_items_is_a_row_for_neither(self):
        rows = ["| a.test.ts:1 a.test.ts:12 | flip | t.py:1 |", "| b.test.ts:1 | flip | t.py:1 |"]
        done = self.check(self.report("impl-1.md", rows))
        self.assertEqual(done.stdout.splitlines(), ["a.test.ts:1: missing item row", "a.test.ts:12: missing item row"])

    def test_claim_row_is_not_an_item_row(self):
        rows = self.full(["a.test.ts:12", "b.test.ts:1"]) + ["| claim a.test.ts:1 | the claim | flip | t.py:1 |"]
        done = self.check(self.report("impl-1.md", rows))
        self.assertEqual(done.stdout.splitlines(), ["a.test.ts:1: missing item row"])

    def test_item_cell_matches_the_whole_cell_not_a_prefix(self):
        for only, missing in (("a.test.ts:1", "a.test.ts:12"), ("a.test.ts:12", "a.test.ts:1")):
            with self.subTest(only=only):
                rows = self.full(["b.test.ts:1", only])
                done = self.check(self.report("impl-1.md", rows))
                self.assertEqual(done.stdout.splitlines(), ["%s: missing item row" % missing])

    def test_item_named_in_another_cell_does_not_cover_it(self):
        rows = self.full(["a.test.ts:1", "b.test.ts:1"])
        rows.append("| t.py:9 | break a.test.ts:12 | a.test.ts:12 |")
        done = self.check(self.report("impl-1.md", rows))
        self.assertEqual(done.stdout.splitlines(), ["a.test.ts:12: missing item row"])

    def test_item_row_without_a_real_failing_line_is_reported(self):
        for last in ("", "none", "None.", "GAP", " gap. "):
            with self.subTest(last=last):
                rows = self.full(["a.test.ts:1", "b.test.ts:1"])
                rows.append("| a.test.ts:12 | flip | %s |" % last)
                done = self.check(self.report("impl-1.md", rows))
                self.assertEqual(done.stdout.splitlines(), ["a.test.ts:12: bad failing line (empty, none, or gap)"])

    def test_claim_row_with_no_failing_line_is_not_reported(self):
        rows = self.full() + ["| claim a.test.ts:1 | the claim | flip | none |"]
        done = self.check(self.report("impl-1.md", rows))
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_rows_are_read_from_every_report(self):
        older = self.report("impl-1.md", self.full(["a.test.ts:1", "a.test.ts:12"]), hash="0" * 16)
        newer = self.report("impl-2.md", self.full(["b.test.ts:1"]))
        done = self.check(older, newer)
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_hash_comes_from_the_highest_numbered_report(self):
        stale = "0" * 16
        for low, high in ((9, 10), (1, 2)):
            old = self.report("impl-%d.md" % low, self.full(), hash=stale)
            new = self.report("impl-%d.md" % high, self.full())
            for order in ((old, new), (new, old)):
                with self.subTest(low=low, order=order[0]):
                    done = self.check(*order)
                    self.assertEqual((done.returncode, done.stdout), (0, ""))
            with self.subTest(low=low, stale_newest=True):
                old = self.report("impl-%d.md" % low, self.full())
                new = self.report("impl-%d.md" % high, self.full(), hash=stale)
                done = self.check(new, old)
                self.assertEqual(done.returncode, 1)
                self.assertIn("stale record", done.stdout)
                self.assertIn("impl-%d.md" % high, done.stdout)

    def test_stale_hash_fails_unless_skipped(self):
        report = self.report("impl-1.md", self.full(), hash="0" * 16)
        done = self.check(report)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout.splitlines(), [
            "stale record: %s quotes hash %s, the listing's is %s" % (report, "0" * 16, self.hash)])
        skipped = self.check(report, flags=("--skip-hash",))
        self.assertEqual((skipped.returncode, skipped.stdout), (0, ""))

    def test_newest_report_without_section_or_at_line_fails(self):
        cases = {"section": dict(section=False), "at line": dict(at=False)}
        for label, kwargs in cases.items():
            with self.subTest(missing=label):
                done = self.check(self.report("impl-1.md", self.full()), self.report("impl-2.md", self.full(), **kwargs))
                self.assertEqual(done.returncode, 1)
                self.assertIn("impl-2.md", done.stdout)

    def test_listing_without_items_needs_no_record(self):
        os.remove(os.path.join(self.s.code, "a.test.ts"))
        os.remove(os.path.join(self.s.code, "b.test.ts"))
        done = self.check(self.report("impl-1.md", [], section=False))
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_skip_item_drops_only_the_exact_item(self):
        rows = self.full(["b.test.ts:1"])
        done = self.check(self.report("impl-1.md", rows), flags=("--skip-item", "a.test.ts:1"))
        self.assertEqual(done.stdout.splitlines(), ["a.test.ts:12: missing item row"])
        both = self.check(self.report("impl-1.md", rows), flags=("--skip-item", "a.test.ts:1", "--skip-item", "a.test.ts:12"))
        self.assertEqual((both.returncode, both.stdout), (0, ""))
        unrelated = self.check(self.report("impl-1.md", rows), flags=("--skip-item", "a.test.ts:99"))
        self.assertEqual(unrelated.stdout.splitlines(), ["a.test.ts:1: missing item row", "a.test.ts:12: missing item row"])

    def test_usage_errors_exit_2(self):
        report = self.report("impl-1.md", self.full())
        plain = self.report("notes.md", self.full())
        cases = {
            "no report": ("check", self.s.code, "HEAD"),
            "empty report": ("check", self.s.code, "HEAD", ""),
            "empty checkout": ("check", "", "HEAD", report),
            "report without number": ("check", self.s.code, "HEAD", plain),
            "skip-item without value": ("check", self.s.code, "HEAD", report, "--skip-item"),
            "skip-item last": ("check", "--skip-item", self.s.code, "HEAD"),
        }
        for label, args in cases.items():
            with self.subTest(case=label):
                done = self.s.run(SCRIPT, *args)
                self.assertEqual((done.returncode, done.stdout), (2, ""))

    def test_two_argument_call_with_check_as_checkout_stays_listing_mode(self):
        done = self.s.run(SCRIPT, "check", "HEAD")
        self.assertEqual((done.returncode, done.stdout), (1, ""))
        self.assertIn("check is not a git work tree", done.stderr)

    def test_unreadable_report_and_listing_failure_exit_1(self):
        report = self.report("impl-1.md", self.full())
        missing = self.s.run(SCRIPT, "check", self.s.code, "HEAD", os.path.join(self.s.root, "impl-2.md"))
        self.assertEqual((missing.returncode, missing.stdout), (1, ""))
        self.assertIn("cannot read", missing.stderr)
        bad_base = self.s.run(SCRIPT, "check", self.s.code, "no-such-ref", report)
        self.assertEqual((bad_base.returncode, bad_base.stdout), (1, ""))


if __name__ == "__main__":
    unittest.main()
