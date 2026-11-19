# ENG-105 review 3

Verdict: APPROVE
Branch: eng-105-next-sh-unbulleted-items, tip 774588a75212adbc3b2b2b1f272ed1a40ee32017, diff `origin/main...HEAD` (one commit). Full review, not delta mode.

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. Marker before `(standalone bug)` picks `run`/`forced: yes`; `(debug)` after other text picks `debug item`: **pass**. `test_tag_after_other_text_in_first_line_counts` (two subTest rows) asserts `(pick, forced)`. At base the leading-only regex `^- \(([^)]*)\)` matches neither line, so both rows would get `continue` and fail on that assertion. The implementer did not run the test at the base. Their mutation 1 put the base's leading-only parse back in place of the new one, and the diff changes only that parse block, so that mutation is the base behavior. They recorded both rows and the lean test failing under it. I accept this as the base-failure record (see notes).
2. A tag only on a continuation line, or on a line with no `- ` bullet, does not pick: **pass**. `test_tag_off_the_first_line_or_bullet_is_not_an_item` has 4 rows, each with a tag that would pick (`standalone bug`, `debug`). The rows hold at the base too, which the criterion allows. They can fail: mutation 2 (drop the `startswith("- ")` filter) failed all 4.
3. Leading-tag and untagged bullets behave as before: **pass**. No pre-existing test is edited (the diff only adds lines to test_next.py). Downstream, rules 3 and 5 consume `items` unchanged. At the base, a leading unknown `(...)` became an item that no rule counted. Now it is skipped, so a known tag later on the line is read, as the ticket asks.
4. Lean treats a non-leading tag like a leading one: **pass**. `test_lean_reads_a_non_leading_tag` asserts `run` for a non-leading `(standalone bug)`, then `drained` plus "lean defers the (debug) item" for a non-leading `(debug)`. Both assertions fail at the base (`drained` and "lean: no low-risk work" respectively).
5. The comment matches the end state, and no other doc states leading-only: **pass**. The comment at scripts/next.sh:156-157 is true by the `TAG` regex (line 158) and the `l.startswith("- ")` filter (line 160). The header (lines 1-34) makes no tag-position claim. A grep of agents/, commands/, pipelines/, references/ and docs/ finds no leading-only statement. commands/manage.md:245-246 states the rule the code now follows, and its tag list matches `TAG` exactly.
6. `commands.lint` passes: **pass**. I ran it in the scratch: bash -n, py_compile and shellcheck -S warning over all scripts, rc=0, no output.
7. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. next.sh now reads tags the way manage.md Backlog intake states (tag at the start, or anywhere in the first line).
- No new gh pr create/ready/merge call (Paths scripts/**): holds. None was added.
- Migration/stateVersion: not applicable. The BACKLOG.md format is unchanged.

## Spec checklist

- Key surfaces/names: no new surface. Scope: the diff implements nothing out of scope (unbulleted lines are still not items, and manage.md and the bot are untouched). No invented constant. The tag list comes from manage.md:245-246.
- Engine invariants items: the rule statements agree (above). No template, state or bot paths are touched.

## Review checklist (REPO.md)

- Every diff: no REPO.md field change. No plugin path references. CHANGELOG `## Unreleased` has an entry, and its sentence is true by the code.
- Scripts: the usage header is unaffected, since the exit codes and arguments are unchanged. The change adds no git commands and no destructive steps.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- scripts/next.sh:159 is 107 characters, the longest line in the file (the previous longest is 103), and it nests a generator inside a filtered comprehension. A two-line loop would read more easily. This is style only.
- Bug base-failure record: the implementer ran the base logic as a mutation, not in a base checkout. This is equivalent here because the diff to next.sh is only the replaced parse block, but the record names the failing tests, not the failing assertion text. Each failing test has one assertion that the base logic can break, so the attribution is unambiguous.
- Matching a known tag anywhere on the first line also matches prose such as "fix the (docs) link" in an untagged bullet. This follows the documented rule, and the ticket accepts it.
- The ticket Context says Backlog intake prescribes "a marker before a later-written tag". manage.md:219 says "a tag written later goes before the marker". The code handles both orders, so the diff is unaffected. The ticket's wording is inaccurate (internal only).

## Coverage

Reviewed: scripts/next.sh (whole file), tests/acceptance/test_next.py (new tests plus the `pick`, `lean` and `backlog` helpers, and the sibling subTest style at lines 206 and 230), CHANGELOG.md, and commands/manage.md Backlog intake (213-250). I also grepped agents/, commands/, pipelines/, references/ and docs/ for other statements of the rule.
Following review instructions, I did not run the acceptance tests. I judged the tests by reading them and from the implementer's mutation record. LSP was not used (Python is embedded in a bash heredoc).
