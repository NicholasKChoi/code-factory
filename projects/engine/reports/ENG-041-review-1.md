# ENG-041 review 1

- Branch: eng-041-stale-body-retry-failed-log-once, tip d28c18bd1af6e6f57c56f0f1ba1f8f424dc9ed5a
- Diff: `git diff origin/main...HEAD` (commands/manage.md, CHANGELOG.md), full mode
- Type: Bug, prose-only (no test possible; ticket rules out tests)

## Verdict: REQUEST CHANGES

## Blocking findings

1. commands/manage.md:958-960 - contract (text) - The new sentence "A `resolved:` line closes only
   the line it follows" contradicts the Open rule (manage.md:950-954). The Open rule says a stale-body
   `needs-you:` line is open until a later `resolved: PR #<n> <file>` line for the same PR and file
   exists, so one `resolved:` line closes every earlier line for that PR and file, in any run log.
   "Only the line it follows" says it closes one line, and "follows" reads as the line just above it
   in the same log. Why it matters: run logs written before this change can hold several retry-failed
   lines for one file, because the base text logged one at every check point, and the `resolved:`
   line often lands in a later run log. A manager that applies "closes only the line it follows"
   leaves the earlier duplicates open. Each open line goes under Needs you and blocks Auto-merge on
   that PR forever, which breaks "Rules agree across agents" inside one section. Direction: replace
   the sentence "A `resolved:` line closes only the line it follows: a failure after it (a new file,
   or a new failure of a file after a closure) logs a new line." with, verbatim:
   "A `resolved:` line closes every earlier line for its PR and file (open rule above), never a later
   one: a failure after it (a new file, or a new failure of a file after a closure) logs a new line."
   Facts that must survive: a failure after a `resolved:` line logs a new line; this covers a new
   file; it covers a new failure of a file after a closure (a reused path is possible, since
   tech-lead.md:95 takes `<k>` as the next free number after deletions). The fact removed as the
   defect: "closes only the line it follows".

## Spec gaps

None.

## Acceptance criteria

- AC1 (failed retry logs only when no open retry-failed line; otherwise logs nothing and leaves the
  file): pass. manage.md:926-928 ("keeps the file, so the next check point retries it ... logs
  nothing when that rule says a line is already open") and manage.md:956-958.
- AC2 (one stated once-per-file condition; both bullets agree; Open rule still names both kinds):
  pass. The condition is stated once at :956; the Equal bullet (:928) and the Different bullet
  (:933) both refer to it, and the Open rule (:950) still says "retry failed or head moved".
- AC3 (a failure after `resolved:` logs a new line; no text makes a resolved line suppress later
  lines): pass on intent (:958-960). Blocking finding 1 is about the same sentence, but it concerns
  which earlier lines a `resolved:` line closes, not later ones.
- AC4 (file kept, Auto-merge still blocked): pass. The Equal bullet keeps the file (:926). The
  Different bullet keeps "leave the file in place ... Auto-merge does not merge the PR" (:929-930).
  The Auto-merge conditions at :970-972 are unchanged and still true: the open line still exists
  after the first failure, and the file still exists.
- AC5 (no other statement says the line is logged at every failed attempt): pass. I grepped
  `stale-body|retry failed|body retry|head moved|open rule|once-per-file` across agents/,
  commands/, pipelines/, references/, and docs/guide.md. The only other hits are manage.md:230-231
  (Final summary, cites the open rule), manage.md:740-741 (file list), manage.md:970-972
  (Auto-merge), and agents/tech-lead.md:95-97 (the save). None states how often the line is logged.
- AC6 (CHANGELOG Unreleased entry): pass. CHANGELOG.md:5-7 is accurate against the text.
- AC7 (no INVARIANTS regressions): pass, apart from finding 1, which falls under "Rules agree".

Bug record: the implementer quotes the base prose (the unconditioned "A failed retry logs ...; the
file stays.") and a scenario in which base logs a second line and the new text logs none. For a
prose-only change, that is acceptable as the regression record. The fix lands at the cause the
ticket names (the Equal bullet).

## Invariants touched

- Rules agree across agents (agents/**, commands/**): broken by finding 1 (the new sentence vs the
  Open rule). Otherwise holds: the condition is stated once and both bullets point at it.
- Merging stays gated (commands/manage.md): holds. No new gh pr create, ready, or merge call. The
  stale-body item still blocks Auto-merge through the file and the open line.
- Plugin paths stay portable: holds. No paths were added.

## spec-checklist

- Contracts/Key surfaces: no names changed. The `needs-you:` and `resolved:` line formats are
  unchanged.
- Scope: within the ticket. The head-moved behavior is unchanged: only its condition text moved
  into the shared rule, with the same meaning. The owner-deleted `resolved:` BACKLOG item is
  untouched.
- No invented constants.
- Engine invariants: covered above. No REPO.md, template, or state format change, so no migration
  is needed.

## Lint

`commands.lint` ran through run.sh and exited 0. The diff touches no scripts.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- commands/manage.md:926-928: "A failed retry keeps the file, so the next check point retries it,
  and logs `needs-you: ...`" has an ambiguous subject for "logs": it can read as "the next check
  point ... logs". Suggested wording: "A failed retry keeps the file, so the next check point retries
  it; the failure logs `needs-you: PR #<n> body retry failed for <file>: <that command>` under the
  once-per-file rule below (nothing when that rule says a line is already open)."

## Coverage

- Reviewed: commands/manage.md Stale PR body (:903-960) and the Auto-merge conditions (:962-984),
  manage.md:225-231, agents/tech-lead.md:88-103, and CHANGELOG.md.
- REVIEW.md: absent. LESSONS.md: the only entry is scripts/migrations, which does not apply.
- REPO.md Review checklist: Every diff and Engine prompts applied. Each step is the manager's, it
  reads run logs it writes itself, and nothing needs a dialog.
- No UI, so no inspection. `commands.preview` is empty.
- No tests were added or edited, as the ticket requires.
