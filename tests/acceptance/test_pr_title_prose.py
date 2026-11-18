import os
import unittest

from fixture import PLUGIN_ROOT
from test_manage_next_calls import norm, tech_lead_sections

TECH_LEAD = "## No blockers or untested hotspots: open the stacked drafts"

# (phrase tech-lead's open-the-drafts section must hold, the rule it states)
TITLE_RULES = [
    ("--title \"<PR title>\" --body \"\"", "step 4 passes a title and an empty body"),
    ("Feature `feat:`, Bug `fix:`, Chore `chore:`, Docs `docs:`", "badge per ticket type"),
    ("order feat > fix > chore > docs", "mixed-type order"),
    ("first in graph order on a tie", "tie-break by graph order"),
    ("The title carries no ticket id, milestone id, or `#<n>`", "title carries no ids"),
    ("An update's PATCH also carries `-f title=", "an update PATCH rewrites the title as a raw field"),
    ("in the same call as the body", "title and body share one PATCH"),
    ("A new task's PATCH sets the body only", "a new task's PATCH leaves the title"),
    ("When step 3's rewrite PATCH fails, the stale-body file it saves holds the body only; "
     "the title needs no separate save.", "stale-body saving is scoped to step 3"),
]


class PrTitleProseTest(unittest.TestCase):
    def test_tech_lead_states_each_title_rule(self):
        section = tech_lead_sections()[TECH_LEAD]
        self.assertEqual([why for text, why in TITLE_RULES if norm(text) not in section], [])

    def test_stale_body_saving_is_not_applied_to_step_5(self):
        section = tech_lead_sections()[TECH_LEAD]
        step5 = section[section.index("5. Set every body"):section.index("6. Write the stack footer")]
        self.assertNotIn("stale-body file", step5.replace(norm(TITLE_RULES[-1][0]), ""))

    def test_stale_pr_body_names_step_3_not_step_4(self):
        text = open(os.path.join(PLUGIN_ROOT, "commands", "manage.md")).read()
        start = text.index("**Stale PR body**")
        sentence = norm(text[start:start + 700])
        self.assertIn("non-fast-forward stop (step 3)", sentence)
        self.assertNotIn("(step 4)", sentence)


if __name__ == "__main__":
    unittest.main()
