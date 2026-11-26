# ENG-151: Add verdict.py to parse a gate report's verdict block and sections

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M4
- **Priority**: high
- **Risk**: standard
- **Invariants**: Merging stays gated (`scripts/**` matches `scripts/verdict.py`; the parser opens, un-drafts, and merges nothing, and decides no merge); Rules agree across agents (adjacent: the word sets and keys in `verdict.py` must match the agents' Report sections that ENG-150 writes and design/M4.md Contracts "Verdict block"); Plugin paths stay portable (`commands/upgrade.md` and `commands/init.md` name the rule by script, never by absolute path)
- **Unverified assumptions**: none
- **LOC estimate**: 240 (`scripts/verdict.py`: header contract, the per-agent word table, block parse, section parse, cross-field rules, CLI ~225; allow-rule lines in `scripts/allow.sh`, `commands/upgrade.md`, `commands/init.md` ~15; tests and CHANGELOG excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: MILESTONES.md M4.2; design/M4.md Modules (`scripts/verdict.py`), Contracts "Verdict block" and "Required fixes and Spec gaps"; design/M4.md Owner decisions (g) and (h); plans/M4.md outline B, design question 1

## Context

The M4 driver (`run-pass.py`, ENG-152) routes each gate agent's return with no model call, so it needs
a strict, testable reader for the fixed verdict block that every gate report ends with (ENG-150) and
for the Required-fixes and Spec-gaps sections it copies into tickets. A report the reader cannot parse
must be told apart from a parsed one, because the driver reruns the agent once and then hands off.

## Scope

New file `scripts/verdict.py` (stdlib only, `#!/usr/bin/env python3`, a module docstring that states
the whole contract below, exemplar `scripts/drive-cost.py`). Importable by the new `scripts/run-pass.py` (ENG-152) from the same
directory (the file name has no hyphen).

1. **Word table** `WORDS`, keyed by agent name, exactly design/M4.md "Verdict block":
   - `spec-gate`: `READY`, `NEEDS_SPEC`
   - `ticket`: `WRITTEN`, `NEEDS_DESIGN`
   - `implementer` and `docs`: `needs_review`, `bounced`, `needs_spec`, `blocked`
   - `review`: `APPROVE`, `REQUEST_CHANGES`, `NEEDS_SPEC`, `BLOCKER`
   - `acceptance-test`: `PASS`, `IMPL_DEFECT`, `SPEC_GAP`, `BLOCKER`, `SKIPPED`
   - `suite`: `PASS`, `FAIL`, `BLOCKER`
   - `tech-lead`: `OPENED`, `NEEDS_HUMAN_REVIEW`, `NEEDS_SPEC`, `NOT_LINEAR`, `EMPTY`
   Words match case-sensitively. `REPEATABLE = {"pr", "fail"}`.
2. **`parse(path, agent) -> Verdict`**. `Verdict` is a dataclass (or NamedTuple) with `word: str`,
   `keys: dict[str, str]` (non-repeatable keys), `lists: dict[str, list[str]]` (each repeatable key's
   values in report order, absent key = empty list), `fixes: list[Fix]`, `gaps: list[Gap]`.
   On any rule below failing it raises `Unparsed(reason)`, whose message names the rule.
   - **Fences**: a fence opens at a line whose text after up to three leading spaces starts with
     three or more backticks or tildes, and closes at the next such line of the same character
     (an unclosed fence runs to the end of the file). Fence lines and the lines between them are never
     a heading, so a `## Verdict` or `## Required fixes` inside a fence is not one. Inside a Required
     fixes or Spec gaps item, a fence indented by at least two spaces is part of the item's continuation
     and kept verbatim in `text`; a fence line at column 0 inside either section is a stray line
     (unparsed).
   - **Block**: exactly one line `## Verdict` (outside fences). Every non-blank line after it is a
     `<key>: <value>` line (`key` matching `[a-z][a-z-]*`, one space after the colon, value non-empty
     with surrounding whitespace stripped); the first is `verdict: <WORD>`. No heading or other line
     follows. The file may end with or without a newline, and blank lines after the block are allowed.
   - `WORD` in `WORDS[agent]`; `verdict` appears once.
   - A non-repeatable key appears at most once; `pr` and `fail` may repeat. Other key names are kept as
     they are (no closed key list), so an agent may add a key without a parser change.
   - Values are not otherwise validated beyond the cross-field rules (item 2a); the driver checks
     `tip:` and `sha:` with git.
   - **Required fixes**: when a `## Required fixes` heading exists (at most one, else unparsed) it
     must be the last `##` heading before `## Verdict`. Its body holds only blank lines, `### <task id>`
     headings, and items. An item starts at a line `- [ ] ` or `- [x] ` and takes every following line
     indented by at least two spaces as continuation. `Fix` has `task: str | None` (the nearest
     `### ` heading above it in the section, else `None`), `done: bool`, and `text: str` (the item's
     lines verbatim, joined with `\n`, no trailing newline). Any other non-blank line in the section is
     unparsed.
   - **Spec gaps**: when a `## Spec gaps` heading exists (at most one, else unparsed), its body up to the next `##`
     heading holds blank lines and items: a line `- ` plus indented continuation lines as above. `Gap`
     has `text` (verbatim, as for `Fix`) and `tag`: `owner` when the item's last line ends with
     `[owner]`, `mechanical` when it ends with `[mechanical]`, else `None`. Any other non-blank line in
     the section is unparsed.
   - **Criterion lines** (decision (h)): inside a Required-fixes item, a continuation line whose text
     after its indent starts with `criterion: ` must continue as `<n>: <text>` (n a positive integer,
     the 1-based Acceptance criteria item) or `new: <text>`, with non-empty text; anything else is
     unparsed. `Fix` gains `criteria: list[tuple[int | None, str]]` (None for `new`), in item order,
     with the text stripped. The criterion lines stay in `text` too.
   - A missing or unreadable file raises `Unparsed` (the driver treats it like a missing report).
2a. **Cross-field rules** (decision (g)), checked after the block and sections parse, in a
   `RULES` table keyed by agent so one place states them. Any failure raises `Unparsed` naming the
   rule. "fixes" means a `## Required fixes` section with at least one item; "gaps" a `## Spec gaps`
   section with at least one item.
   - `spec-gate`: NEEDS_SPEC requires gaps and key `gaps`, whose value equals `<n> owner=<k>
     mechanical=<m>` computed from the section. READY has no `## Spec gaps` section.
   - `ticket`: WRITTEN requires keys `ticket`, `risk` (`low`, `standard` or `high`) and `questions`
     (a non-negative integer).
   - `implementer`, `docs`: `needs_review` requires `tip`; every other word requires `reason`.
   - `review`: APPROVE, REQUEST_CHANGES and NEEDS_SPEC require `tip` (a BLOCKER may have none). REQUEST_CHANGES requires fixes and `text-only` (`yes` or
     `no`); with `text-only: yes`, every not-done fix's text contains `(text)`, and with `no` at least
     one does not. NEEDS_SPEC requires gaps. `text-only` appears only with REQUEST_CHANGES.
   - `acceptance-test`: PASS and IMPL_DEFECT require `tip`. IMPL_DEFECT requires fixes; SPEC_GAP
     requires gaps.
   - `suite`: PASS and FAIL require `sha` and `environment` (`ok` or `mismatch`); BLOCKER may omit
     both, and an `environment` present on BLOCKER is still `ok` or `mismatch`.
     FAIL requires at least one `fail:`; PASS and BLOCKER have none. Each `fail:` value is `<task
     id> <class>` with class one of `stale-test`, `impl-defect`, `spec-gap`, `environmental`, and a
     task id appears in at most one `fail:`. The set of `### <task id>` groups in Required fixes
     equals the set of task ids whose class is `stale-test` or `impl-defect` (so fixes exist exactly
     when such a line does), every fix sits under a group, and no group is empty.
   - `tech-lead`: OPENED requires at least one `pr:`; other words may carry `pr:` lines (heads it
     pushed before stopping, ENG-150). Each `pr:` value, on any word, is
     `<task id> <number> <sha> <new|update>` (number a positive integer, sha 7 to 40 lowercase hex,
     the range `git rev-parse --short` and full shas fall in).
     NEEDS_SPEC requires gaps.
   - Every agent: a `## Spec gaps` section appears only with NEEDS_SPEC or SPEC_GAP (this pins word
     precedence: an acceptance-test with a spec-gap failure is SPEC_GAP, never IMPL_DEFECT; a
     tech-lead with spec gaps is NEEDS_SPEC).
   - A word not named above has no extra rule.
   - An agent not in `WORDS` raises `ValueError`.
3. **CLI** `verdict.py <agent> <report>`:
   - Parsed: exit 0; stdout is `verdict=<WORD>`, then each key in block order as `<key>=<value>`
     (a repeatable key once per value), then `section.fixes=<n>` and `section.gaps=<n> owner=<k>
     mechanical=<m>` (a `.` cannot occur in a block key, so these never collide with one; spec-gate's
     own `gaps:` key prints as `gaps=` unchanged).
   - Unparsed: exit 3, nothing on stdout, one line `verdict.py: unparsed: <reason>` on stderr.
   - Wrong argument count or an unknown agent: exit 2 with a usage line on stderr.
3a. **Allow rule** (decision (g): every gate agent runs the new `scripts/verdict.py` on its own report, so a
   headless drive pass must not stop on it): `scripts/allow.sh` adds `"Bash(python3
   $scripts/verdict.py *)"` (the new script) to the always-allowed rules beside the `drive-cost.py` one and names
   `verdict` in its header's "Always allowed" list. `commands/upgrade.md` Permissions check adds
   the new `scripts/verdict.py` to the always-looked-up list and to the no-flag list, and its cost sentence gains
   "without the `verdict.py` rule every gate agent's verdict check is denied in a drive pass" (new text).
   `commands/init.md` adds the new `scripts/verdict.py` to the base rule group.
4. **Tests** `tests/acceptance/test_verdict.py` (new, `unittest`, fixture reports written to a
   temp dir, the CLI run through `subprocess` and `parse` imported by path with `importlib`):
   one parsed fixture per agent covering every word in its set (each satisfying its cross-field rules);
   the cases in the criteria below; and a case in the style of `test_upgrade_plan.py`
   `UpgradePlanAllowTest` that plain `allow.sh` writes the new `verdict.py` rule.
5. **CHANGELOG.md** `## Unreleased`: one entry.

**Out of scope:** writing the block in the agents (ENG-150); calling the parser from the driver or the
manager (ENG-152, ENG-155); the agents' prompt lines that run it (ENG-150); a closed key list per
agent; validating values beyond item 2a.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] For every agent in the word table and every word in its set, a report ending in a valid block
  parses to that word (CLI exit 0, `verdict=<WORD>` first); a word from another agent's set (for
  example `APPROVE` for `spec-gate`) and a lowercased `ready` for `spec-gate` exit 3.
- [ ] Each of these exits 3 with stdout empty and an `unparsed:` stderr line: no `## Verdict`; two
  `## Verdict` headings; a non-blank non-key line or a heading after the block; `verdict:` not the
  block's first line; a non-repeatable key twice; two `## Required fixes` sections; two `## Spec gaps`
  sections; a Required-fixes
  section that is not the last `##` section before the block; a stray line in Required fixes or Spec
  gaps; a missing file. A `## Verdict` and a `## Required fixes` inside a fenced code block earlier in
  the report are ignored (the report still parses on its real block).
- [ ] A suite report with two `fail:` lines and two `### <task id>` groups of fixes, and a tech-lead
  report with two `pr:` lines, keep every value in report order (`lists`, and the CLI prints each
  `fail=`/`pr=` line); an unknown key (`extra: x`) is kept and printed.
- [ ] Required-fixes items keep their verbatim text, including an indented `criterion:` continuation
  line, their `done` state, and their task group; Spec-gaps items get tag `owner`, `mechanical`, or
  `None` from their last line, and the CLI prints `section.fixes=` and `section.gaps=<n> owner=<k>
  mechanical=<m>` with the right counts. A spec-gate report with block key `gaps: 2 owner=1
  mechanical=1` prints that key as its own `gaps=` line and the section counts on `section.gaps=`.
- [ ] (respec 1) A Required-fixes item with an indented fenced block keeps the fence lines in its
  `text`; a column-0 fence inside Required fixes exits 3; an unclosed fence before the block exits 3
  (no `## Verdict` outside a fence).
- [ ] (respec 2) A Required-fixes item with continuation lines `criterion: 2: new text` and
  `criterion: new: added` parses with `criteria == [(2, "new text"), (None, "added")]`;
  `criterion: two: x`, `criterion: 0: x` and `criterion: 2:` (empty text) each exit 3.
- [ ] (respec 2) Each cross-field rule in Scope 2a has a failing fixture that exits 3 with the rule
  named on stderr, at least: spec-gate NEEDS_SPEC whose `gaps:` value disagrees with the section;
  ticket WRITTEN with no `risk`; implementer `bounced` with no `reason`; review APPROVE with no `tip`;
  suite PASS with no `sha`;
  review REQUEST_CHANGES with no `text-only`, with `text-only: yes` and a fix lacking `(text)`, and
  with no Required fixes; review APPROVE with `text-only`; acceptance-test IMPL_DEFECT with no
  Required fixes; suite FAIL with no `fail:`; suite FAIL with `fail: ENG-1 impl-defect` and no
  `### ENG-1` group; suite with a `### ENG-2` group and no matching `fail:`; suite `fail: ENG-1
  flaky`; suite PASS with a `fail:`; tech-lead OPENED with no `pr:`; tech-lead `pr: ENG-1 12 xyz
  new`; NEEDS_SPEC (review, tech-lead) and SPEC_GAP with
  no Spec gaps; acceptance-test IMPL_DEFECT, and tech-lead NEEDS_HUMAN_REVIEW, with a Spec gaps
  section. These pass: review BLOCKER with no `tip`; suite BLOCKER with no `sha` or
  `environment`; tech-lead NEEDS_HUMAN_REVIEW with one well-formed `pr:` line.
- [ ] (respec 2) Plain `allow.sh <repo>` writes `Bash(python3 <scripts>/verdict.py *)` to
  `.claude/settings.local.json`; the existing `test_upgrade_plan.py` and every other acceptance test
  still pass.
- [ ] `verdict.py` with one argument, and with agent `simplify`, exits 2.
- [ ] `bash -n` does not apply; `python3 -m py_compile scripts/verdict.py` passes and the acceptance
  suite (`python3 -m unittest discover -s tests/acceptance`) passes.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the CLI's derived section counts could collide with spec-gate's `gaps:` key; fence handling inside items and at column 0 was open; two Spec-gaps sections had no stated failure.
- Changed: derived lines are `section.fixes=` and `section.gaps=`; the fence rule is stated; two Spec-gaps sections are unparsed; criteria added.
- No branch work exists yet.

## Re-spec 2 - 2026-11-23

- Owner decision (g): `verdict.py` also enforces each agent's cross-field rules (Scope 2a), and every
  gate agent runs it before returning (ENG-150), so this ticket adds the `verdict.py` allow rule
  (Scope 3a) instead of leaving it out of scope.
- Owner decision (h): Required-fixes `criterion:` lines take the form `criterion: <n>: <text>` or
  `criterion: new: <text>`; the parser validates and exposes them as `Fix.criteria`.
- Gate 3: BLOCKER words need not carry `tip`/`sha`/`environment`, and tech-lead `pr:` lines may ride on any word, to match ENG-150. Changed: Scope 2 (criterion lines), new 2a and 3a, Out of scope, LOC, Source; three criteria added; no branch work exists yet.

## Rework 1 - 2026-11-24 (review)

Gate bounced: review (REQUEST CHANGES, tip 980135cb77f3d1092f6657a9fe1b6e0db80d04c3). No earlier gate had passed this tip beyond the implementer. Full findings and the line list: `reports/ENG-151-review-5.md`.

### Findings

- `tests/acceptance/test_verdict.py:220-243` lacks a failing fixture for many cross-field rules (criterion 7); deleting the check at `verdict.py` lines 325, 331, 333, 334, 339, 345, 352, 358, 365, 373-375, 385, 389, 390, 392, 398 and the `docs` rules leaves the suite green.
- The implementer's mutation record lists nine aggregate breaks; most added tests have no recorded failing break.
- `CHANGELOG.md:5` overstates what init does with `verdict.py`.

### Required fixes

- [ ] `tests/acceptance/test_verdict.py`: add a failing fixture for every cross-field rule the review report lists as uncovered (ticket `risk` and `questions` values; `tip` on review REQUEST_CHANGES/NEEDS_SPEC and acceptance-test PASS; suite `environment` values, duplicate `fail:` task id, fix under no group, empty group; `pr:` number 0 and malformed `pr:` on a word other than OPENED; `text-only: no` when every fix is `(text)`; the `docs` rules), each asserting the rule's own message.
- [ ] Rerun the mutation check with one break per added test or rule (delete each check), and record in the implementer report each item against the break that fails it, naming the failing tests (replace the aggregate "Fence off (2 fail)" style lines).
- [ ] `CHANGELOG.md:5` (text): replace "`allow.sh` always allows it, and init and upgrade look up its rule." with "`allow.sh` always allows it, init lists it in the base rule group, and upgrade looks up its rule."

## Rework 2 - 2026-11-25 (review)

Gate bounced: review (REQUEST CHANGES, tip 2e836a03dcc45c205748a5f404585380bf7af859). Rework 1's three fixes landed. Full findings: `reports/ENG-151-review-7.md`.

### Findings

- `tests/acceptance/test_verdict.py:224-275`: the spec-gate rule "NEEDS_SPEC requires gaps" (`scripts/verdict.py:324`) has no failing case; both spec-gate rows include a Spec gaps section, so deleting that line leaves the suite green (criterion 7).

### Required fixes

- [ ] `tests/acceptance/test_verdict.py`: add the row `("spec-gate", "## Verdict\nverdict: NEEDS_SPEC\ngaps: 0 owner=0 mechanical=0\n", "requires a ## Spec gaps item")` and record in the implementer report the break (delete `verdict.py:324`) that fails it.
