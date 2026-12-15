"""bot/discord_transport.py render() keeps links, options, and the footer whole and cuts only whole body lines.

render() runs in a subprocess with a stand-in for the discord package, so the cases run without
discord.py.
"""
import json
import os
import subprocess
import sys
import unittest

from fixture import PLUGIN_ROOT, TIMEOUT

BOT = os.path.join(PLUGIN_ROOT, "bot")
MARKER = "… (cut; see research)"
FOOTER = "Tap an option or reply in this thread."

# stdin: a JSON list of {fields, body}; stdout: a JSON list of render() results and TEXT_MAX.
DRIVER = r"""
import json, os, sys
from unittest import mock
sys.modules["discord"] = mock.MagicMock()
sys.path.insert(0, os.environ["CF_BOT"])
import board
import discord_transport as t
out = []
for case in json.load(sys.stdin):
    item = board.Item("Q9", "Pick one?", case["fields"], case["body"])
    out.append(t.render(item, "eng"))
json.dump({"max": t.TEXT_MAX, "texts": out}, sys.stdout)
"""

OPTIONS = "A) first choice | B) second choice"


def url(n):
    return f"https://github.com/o/r/blob/{n:040x}/path/to/file.md"


def item(links=0, body="", **extra):
    fields = {"kind": "decision", "blocks": "M5", "options": OPTIONS, "recommendation": "A: why",
              "research": "reports/r.md", **extra}
    if links:
        fields["links"] = " ".join(url(n) for n in range(links))
    return {"fields": fields, "body": body}


def body_lines(count, width=100):
    return "\n".join(f"line {n:03d} " + "x" * width for n in range(count))


class RenderLinks(unittest.TestCase):
    def render(self, *items):
        done = subprocess.run([sys.executable, "-I", "-c", DRIVER], input=json.dumps(list(items)),
                              env=dict(os.environ, CF_BOT=BOT), capture_output=True, text=True,
                              timeout=TIMEOUT)
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)
        self.text_max = out["max"]
        return out["texts"]

    def test_short_item_shows_links_after_research_one_url_per_line_and_cuts_nothing(self):
        [text] = self.render(item(links=3, body="Short body."))
        lines = text.splitlines()
        at = lines.index("research: reports/r.md")
        self.assertEqual(lines[at + 1:at + 5], ["links:", url(0), url(1), url(2)])
        self.assertIn("Short body.", lines)
        self.assertNotIn(MARKER, text)

    def test_long_body_drops_whole_lines_from_the_end_and_keeps_links_options_and_footer(self):
        body = body_lines(40)
        [text] = self.render(item(links=5, body=body))
        self.assertGreater(len(body), self.text_max)
        self.assertLessEqual(len(text), self.text_max)
        lines = text.splitlines()
        for n in range(5):
            self.assertIn(url(n), lines)
        for want in ("A) first choice", "B) second choice", FOOTER, MARKER):
            self.assertIn(want, lines)
        kept = [l for l in lines if l.startswith("line ")]
        self.assertTrue(0 < len(kept) < 40, kept)
        self.assertEqual(kept, body.splitlines()[:len(kept)])
        self.assertEqual(lines.index(MARKER), lines.index(kept[-1]) + 1)

    def test_no_links_and_a_long_body_still_cuts_whole_lines_only(self):
        body = body_lines(40)
        [text] = self.render(item(body=body))
        lines = text.splitlines()
        self.assertLessEqual(len(text), self.text_max)
        kept = [l for l in lines if l.startswith("line ")]
        self.assertTrue(0 < len(kept) < 40, kept)
        self.assertEqual(kept, body.splitlines()[:len(kept)])
        self.assertNotIn("links:", lines)
        for want in ("B) second choice", FOOTER, MARKER):
            self.assertIn(want, lines)
        self.assertNotIn("…", "".join(l for l in lines if l != MARKER))

    def test_links_are_dropped_whole_from_the_end_when_the_rest_alone_is_too_long(self):
        wide = {"options": " | ".join(f"{c}) " + "o" * 280 for c in "ABCDE")}
        [none, some] = self.render(item(links=0, body="b", **wide), item(links=5, body="b", **wide))
        room = self.text_max - len(none)
        self.assertGreater(len(url(0)) * 5, room)
        self.assertGreater(room, len(url(0)) + len("links:") + 2)
        lines = some.splitlines()
        self.assertLessEqual(len(some), self.text_max)
        shown = [l for l in lines if l.startswith("https://")]
        self.assertTrue(0 < len(shown) < 5, shown)
        self.assertEqual(shown, [url(n) for n in range(len(shown))])
        self.assertTrue(lines[0].startswith("**eng Q9: Pick one?"))
        for c in "ABCDE":
            self.assertIn(f"{c}) " + "o" * 280, lines)
        self.assertIn(FOOTER, lines)

    def test_all_links_go_when_not_even_one_fits(self):
        wide = {"options": " | ".join(f"{c}) " + "o" * 340 for c in "ABCDE")}
        [text] = self.render(item(links=5, body="b", **wide))
        self.assertNotIn("https://", text)
        self.assertNotIn("links:", text)
        self.assertIn(FOOTER, text.splitlines())


if __name__ == "__main__":
    unittest.main()
