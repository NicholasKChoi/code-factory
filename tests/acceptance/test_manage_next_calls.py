import os
import re
import unittest

from fixture import PLUGIN_ROOT

CALL = 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/next.sh" "$PROJECT_DIR"'
PROOF = 'bash "${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.sh"'
EXIT_LINE = re.compile(r"- Exit (\d+)[^,:]*, (pass|relaunch|stop|error):")

# (section heading, text the section must hold, what breaks without it)
REQUIRED = [
    ("## Owner answers", CALL + " gaps <id>", "gaps call before a needs_spec owner-answer re-spec"),
    ("## Owner answers", "Pass those Gaps together with the answer in the one re-spec launch",
     "the re-spec carries the unfolded gate Gaps with the answer"),
    ("## Owner answers", "run no re-spec of that ticket on this pass",
     "a failed gaps call runs no re-spec"),
    ("### Files", CALL + " report <id> <agent>` prints", "report call for every launch prompt's path"),
    ("### Files", "If that path exists, use the n one above the highest n of any report of this id",
     "the launch-prompt fallback states the shared counter"),
    ("### Files", CALL + " report <id> <agent> <count>",
     "one count-form report call for a parallel set of one id and one agent"),
    ("### Files", "the k-th path goes to the k-th launch", "each launch of a parallel set gets its own path"),
    ("### Files", "do not launch those agents", "a failed report call launches nothing"),
    ("## Owner questions", CALL + " report <ticket id or milestone id> research <launches>",
     "count-form report call for the research paths"),
    ("## Owner questions", "give the k-th path to the k-th research launch",
     "each research launch gets its own path"),
    ("## Batch gate", CALL + " report batch-<first id>-<last id> simplify",
     "report call for the simplify brief's path"),
    ("## Batch gate", "`needs-you: PR #<n> body rewrite unsaved (next.sh exit <code>):",
     "an unsaved failed rewrite logs an open needs-you line"),
    ("## Batch gate",
     "`resolved: PR #<n> unsaved (<rewritten | superseded | merged | closed | replaced by owner>)`",
     "the unsaved line's closing line form"),
    ("## Batch gate", "the sweep skips `unsaved` lines",
     "the deleted-file sweep does not close an unsaved line"),
    ("## Batch gate", "read `gh pr view <n> --json state` for each PR with an open `unsaved` line",
     "each check point reads the PR state for an open unsaved line"),
    ("## Batch gate", "invoke the `/simplify` skill with the Skill tool in each task checkout it trims",
     "the simplify brief requires the skill"),
    ("## Batch gate", "reviewing the diff by hand is not a substitute",
     "the simplify brief forbids a hand review in the skill's place"),
    ("## Batch gate", "`simplify-proof: <branch> <kind> <value>`", "the brief gives the proof line form"),
    ("## Batch gate", "- First-run call: `" + PROOF + " first <report> <branch> <checkout> <trim|skip> ...` "
     "with every batch member.", "the first-run proof check call"),
    ("## Batch gate", "- Relaunch call: `" + PROOF + " relaunch <report> <branch> <checkout> <trim|skip> ...` "
     "with only the printed range's members, `trim` for each `rerun` line and `skip` for each `rebase` line.",
     "the relaunch proof check call"),
    ("## Batch gate", "- Exit 0, pass: continue to step 3 suite.", "the pass exit line"),
    ("## Batch gate", "- Exit 3, relaunch: run no suite, record the tips, log an `issue:`, and relaunch "
     "simplify once over the printed range with the relaunch call.", "the relaunch exit line"),
    ("## Batch gate", "- Exit 4, stop: record the tips and run no suite; every batch task stays `tested`, "
     "nothing is pushed, and the cause goes under Needs you naming each `missing` member.",
     "the stop exit line"),
    ("## Batch gate", "- Exit 2 or any other non-zero exit, error: do what stop does, with the script's "
     "message as the cause.", "the error exit line"),
]

TECH_LEAD_STEP = "## No blockers or untested hotspots: open the stacked drafts"
TECH_LEAD_REQUIRED = [
    (TECH_LEAD_STEP, CALL + " report pr-<PR number> stale-body`",
     "stale-body path comes from the report counter call"),
    (TECH_LEAD_STEP, "write no file and report the failed PATCH with the call's exit",
     "a failed counter call writes no file and reports the failed PATCH"),
    (TECH_LEAD_STEP, "The saved file's first line is `<!-- stale-body head: <SHA> -->`",
     "the stale-body head line belongs to the saved file"),
    (TECH_LEAD_STEP, "when no file was saved, that it was not saved and the `next.sh` exit",
     "the report covers a failed rewrite with no saved file"),
]
HEADING = re.compile(r"#{1,6} ")


def norm(text):
    return " ".join(text.split())


def sections(text):
    """Heading line -> whitespace-normalized body up to the next heading outside a code fence."""
    found, heading, body, fenced = {}, None, [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and HEADING.match(line):
            if heading:
                found[heading] = norm("\n".join(body))
            heading, body = line.strip(), []
            continue
        body.append(line)
    if heading:
        found[heading] = norm("\n".join(body))
    return found


def missing(found, required=REQUIRED):
    return [why for heading, text, why in required if norm(text) not in found.get(heading, "")]


def manage_sections():
    with open(os.path.join(PLUGIN_ROOT, "commands", "manage.md")) as f:
        return sections(f.read())


def manage_exit_codes(batch_gate):
    return {verdict: int(code) for code, verdict in EXIT_LINE.findall(batch_gate)}


def proof_header_exit_codes():
    with open(os.path.join(PLUGIN_ROOT, "scripts", "simplify-proof.sh")) as f:
        header = f.read().split("set -euo")[0]
    exits = re.search(r"# Exits: (.*)", header).group(1)
    return {verdict: int(code) for code, verdict in re.findall(r"(\d+) (pass|relaunch|stop|error)\b", exits)}


def tech_lead_sections():
    with open(os.path.join(PLUGIN_ROOT, "agents", "tech-lead.md")) as f:
        return sections(f.read())


class ManageNextCallsTest(unittest.TestCase):
    def test_manage_holds_every_required_call_and_rule_in_its_section(self):
        self.assertEqual(missing(manage_sections()), [])

    def test_an_item_moved_to_another_section_is_missing(self):
        for heading, text, why in REQUIRED:
            with self.subTest(why):
                found = manage_sections()
                self.assertIn(norm(text), found[heading])
                found[heading] = found[heading].replace(norm(text), "")
                other = next(h for h in ("## Graph", "### Files") if h != heading)
                found[other] += " " + norm(text)
                self.assertEqual(missing(found), [why])

    def test_proof_check_exit_lines_cite_the_script_header_codes(self):
        header = proof_header_exit_codes()
        self.assertEqual(sorted(header), ["error", "pass", "relaunch", "stop"])
        self.assertEqual(manage_exit_codes(manage_sections()["## Batch gate"]), header)

    def test_tech_lead_takes_the_stale_body_path_from_the_counter(self):
        found = tech_lead_sections()
        self.assertEqual(missing(found, TECH_LEAD_REQUIRED), [])
        self.assertNotIn("next free number", found[TECH_LEAD_STEP])
        self.assertNotIn("Its first line is", found[TECH_LEAD_STEP])

    def test_a_tech_lead_item_moved_to_another_section_is_missing(self):
        for heading, text, why in TECH_LEAD_REQUIRED:
            with self.subTest(why):
                found = tech_lead_sections()
                self.assertIn(norm(text), found[heading])
                found[heading] = found[heading].replace(norm(text), "")
                found["## Load"] += " " + norm(text)
                self.assertEqual(missing(found, TECH_LEAD_REQUIRED), [why])

    def test_a_fenced_comment_is_not_a_heading(self):
        found = sections("## A\n```bash\n# not a heading\nx\n```\nkept\n## B\n")
        self.assertEqual(sorted(found), ["## A", "## B"])
        self.assertIn("kept", found["## A"])


if __name__ == "__main__":
    unittest.main()
