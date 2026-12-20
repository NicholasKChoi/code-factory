# ENG-252 spec-gate report 2

Read at origin/main. ENG-246 (`state.py`) is a draft with no branch tip, so its names were checked against
its ticket: `graph`, `deps`, `checkpoint`, `recorded_head`, `StateError` match this ticket's use.
`ticket-lint.py` printed only sibling-overlap warnings (all `commands/manage.md`, a hubFile, or
`test_allow_coverage.py`, plus the ENG-250 Head pin overlap judged below) and one path warning for
`automerge.py`, which the ticket says is new.

## Notes

- Sibling overlaps on `merge.sh` (ENG-257 names it only to cite its header) and `declines.py` (ENG-250, 253, 254, 255 name it) are mechanical or read-only. They are fine in parallel unless gap 2 below has this ticket edit `declines.py`.
- `merge.sh run`, `decline`, `refresh` and the other design Contracts rows match `design/M6.md` (qualify/open Contracts, Behavior rules table).
- `next.max_merge_risk` exists at base and raises `Failure` on a bad value; the exit 2 mapping is stated.
- A checks-evidence line for a non-qualifying outcome reads `not qualified at <head>`, which contains `qualified at`. Scope reads the pin only from an exit 0 line, so this is safe; a test row with exit 124 and such a line under `open-pr` would pin it.
- `--with-merge` gates `merge.sh`, so `qualify` and `open` are denied without it, as `decline` already is. `commands/init.md:186`, `commands/upgrade.md:54`, and the `allow.sh` header describe it as readying and merging; they stay true. ENG-256's Final summary `merge.sh open` call is new for projects without `--with-merge`, which its ticket should confirm.
- `stale-body.sh check` stdout (`open #<n> stale-body`) must not reach `qualify` stdout, which is one `qualified` line or the decline line. The ticket implies it; worth one test assertion.
- Risk `high` is right (merge gate). Hotspots (class order, lazy `stale-body.sh check`, pin source, repeat check on the recorded head, never `gh pr ready` or `gh pr merge`, risk read from the body not the tier) each have a failing-test criterion.

## Spec gaps

- Scope `merge.sh open` and `declines.py` - `<decline line>` must be "that latest line as logged, without its time prefix", but `declines.latest` returns only `Decline(cls, head)`, not the line, and the time-prefix form is not stated. `declines.py` is not in Scope, and other open tickets (ENG-250, 253, 254, 255) name it. An implementer guesses between extending the shared `Decline` tuple and re-scanning the logs in `automerge.py`, and guesses how the prefix is stripped. Fix: Scope says `automerge.py` re-reads the log lines itself (or names the `declines.py` change and its tests), and states the prefix rule (the leading `HH:MM ` token, absent prefix left as is). Add a criterion that a log line with a prefix prints without it.
- Scope class 3 and Acceptance 4 - "any other non-zero exit, or a call that cannot run, is class `gate` with the script's message as detail": the message is not defined (stderr or stdout, first line or whole, what when both are empty). The decline detail must be one line. An implementer guesses. Fix: state the source (for example the first non-empty stderr line, else the first non-empty stdout line, else a fixed text naming the exit code) and that line breaks are collapsed, and make the criterion test that rule.
- Scope REPO.md reads and Acceptance 1 - the order of exit 4 and exit 2 is unstated when `maxMergeRisk` is empty and the `<checks>` form disagrees with `requireChecks` (callers may pass anything when nothing qualifies). The value of `requireChecks` that is neither true nor false is also unstated. Fix: state which exit wins for each case and add a criterion row for each.
- Scope manage.md and dangling names - the retained Auto-merge text drops the bullet list that names the "checks condition" and the "stale-body condition", but `commands/manage.md` cites them at the Stale PR body Auto-merge bullet (about line 1837: "the checks condition", "the `stale-body` condition") and Mode `babysit` On GREEN (about lines 2258 and 2270), and `scripts/checks-evidence.sh` line 2 says "meets Auto-merge's checks condition". Fix: Scope requires the `qualify` exit table in Auto-merge to name the checks rows as the checks condition (so the citations resolve), or adds `scripts/checks-evidence.sh` line 2 and these citations to Scope. Add a criterion that every phrase an unedited section cites still resolves. [mechanical]
- Scope Tests, usage example - "the `usage:` assertion in `test_merge.py`" is not an example of a test that pins the subcommand list: it is `assertIn("usage:", done.stderr)` (about line 568) and passes unchanged. No existing test pins the usage text or subcommand list. Fix: drop the example, keep the rule that any such test takes the new value, and have Acceptance 11 say no existing assertion is edited unless one is found to pin that list. [mechanical]
- Acceptance 12 byte target - "at least 5,000 bytes smaller" is probably unreachable with what Scope keeps. The section is 10,381 bytes. The removable passages are the qualification list (1,470), Head pin (1,005), and Decline line through the class list and repeat rule (4,215), about 6,690 together. Scope keeps the never-open rule (about 900) and `merge.sh run` routing, Failed merge, the title-badge sentence, the "keeps its state" paragraph, and the denial paragraph, and adds the new call and exit table (about 1,200). That nets about 4,600. The design's own target for the section is 4.5 KB. Fix: either state which kept passages shrink to reach 5,000, or set the bound from the design target (for example at least 4,000 bytes smaller and the section at most 6,000 bytes).
- Dependencies and overlap with ENG-250 - ENG-250 (depends only on ENG-246) lists `commands/manage.md` Auto-merge **Head pin** among the statements it edits, and this ticket replaces the Head pin sources with a pointer to `qualify`. ENG-250 would rewrite text this ticket removes. Fix: ENG-250 depends on ENG-252, or ENG-250's Scope drops the Head pin site and the "Recorded PR head, Batch gate" cross-reference check moves here (this ticket keeps the **Head pin** label and checks the reference still resolves).

## Verdict

verdict: NEEDS_SPEC
gaps: 7 owner=0 mechanical=2
