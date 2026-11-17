# ENG-072 spec-gate 2

Verdict: NEEDS_SPEC

Read at origin/main (ENG-067 merged): scripts/next.sh, commands/manage.md (Files, Owner answers, Re-spec route, Mode next, simplify brief, research path), references/common.md Reports, tests/acceptance/test_next.py, test_allow_coverage.py, LESSONS.md. The ENG-068 bar (item 16) was read from branch eng-068-spec-gate-untested-hotspot-bar and applied. Ran `bash scripts/next.sh` with no argument.

## Previous gaps

- Gap 1 (recency signal): closed. One shared counter per id, chosen and read by `next.sh`, works on uncommitted files and after a clone.
- Gap 2 (existing tests, explicit order): closed. Order comes only from `n` in file names.
- Gap 3 (fold rule): closed. `gaps` states it and tests exist. Re-spec route points to Owner answers.
- Gap 4 (criterion 1 contradiction): closed. Split into criteria 1 and 2.

## Item 16 (untested hotspots, high risk)

The Context table maps each script decision (numbering, regate pick, `gaps`, pick/`gaps` agreement) to a test that fails when it breaks. The remaining prose-only row (Owner answers passes the gaps) is a recoverable loop, not an irreversible action: a forgotten fold re-bounces the gate, it does not merge, delete, or push. I treat it as acceptable and not a gap; the decision it consumes is in tested code. See Notes.

## Gaps

1. Acceptance criterion 5 and Context "Exit codes" - the ticket says a missing argument exits 2 and that the one-argument form "keeps its exit codes". Today `next.sh` with no argument exits 1, not 2 (`project=${1:?usage...}` aborts with 1; confirmed by running it). The header already claims 2. An implementer cannot satisfy both "keeps" and "missing argument exits 2" without guessing. Fix: say the missing PROJECT_DIR argument changes from 1 to 2 (drive-loop.sh treats any non-zero as no pick, so no caller changes), and the exit-2 test covers it; or drop "missing argument" for the project arg and test only the new subcommands' missing args.
2. Dependencies and allow.sh group (LESSONS: script contract) - `Depends on: none`, yet manage.md would now call `next.sh report` for every launch prompt of every agent. At origin/main `allow.sh` has no `next.sh` rule (test_allow_coverage.py EXEMPT lists it as a gap), so in a headless drive pass each `report` call is denied until ENG-073 (needs_review) merges. The ticket mentions ENG-073 only in Out of scope. It does not state the rule group the calls need, or what the pass does when denied. Fix: set `Depends on: ENG-073` (and state the group: `bash next.sh` with any arguments, covering the one-argument pick, `report`, `gaps`), so this cannot merge first and break every launch. If not a dependency, state the denied-call behavior.
3. Context "Callers" - what each caller does on each exit is stated for the pick (drive-loop) but not for `report` and `gaps`. For `report` exit 2 or empty output, the manager must not launch with an empty path: say it falls back to the shared rule by hand (`test -e`, one above the highest `n` of any `<id>-*-<n>.md`) or stops and logs an `issue:`. For `gaps` non-zero, treating it as "no gaps" silently drops gate gaps, the very defect being fixed: say the re-spec waits, or logs an `issue:`, rather than proceeding with the answer only.
4. Scope, manage.md - two other prompt-built report paths are not named: the simplify brief (`reports/batch-<first id>-<last id>-simplify-<n>.md`, around line 1052, a general-purpose agent that follows no common.md rule) and the research path (`<ticket id or milestone id>-research-<n>.md`, around line 367). Scope says only the Files paragraph changes, so an implementer leaves these with an undefined `n`, and criterion 7's "no text still says per-kind" can pass while they keep a path with no counter rule. Fix: add both to Scope (their `n` comes from `next.sh report`), or state they are covered by the Files paragraph's "every launch prompt" rule.

## Scope and size

- New `next.sh` code is two subcommands plus one shared order helper in the embedded Python, about 50-70 lines; LOC 60 is plausible. Prose edits are four small paragraphs plus common.md. Well under ~400 and one unit of work (one counter rule, its reader, its fold consumer).
- Dispatch must happen before the `discovery.sh due` and `board.py` calls at the top of the script (they are irrelevant to `report` and `gaps`); not required, but the implementer should pick it deliberately.
- Name counting: the `n` regex must require a `-<n>.md` tail, so `<id>-rca.md` and `drive-<time>.md` (no counter) never count. The ticket says "reports/<id>-<kind>-<n>.md", which implies it; fine.

## Checked, fine

Grounded files and functions (`last`, `regate`, the three existing cases, `reports` helper); testable criteria with table-driven rows and no stale counts; no open questions; Invariants named; Contracts (no CONTEXT.md names added); Diagrams present for both triggers; On merge `none`; Risk high matches (decision on a gate-eligibility route); no input validation; no overlap with open tickets (ENG-073, ENG-074 do not touch these lines); Unverified assumptions none is right (nothing external); docs sweep matches the grep (`tech-lead.md` stale-body `<k>` is a separate series).

## Notes

- Concurrency: `report` only reads, so two calls before either agent writes give the same `n`. Under the shared counter that now also ties two different kinds of one id launched together. Ticket and spec-gate for one id never run in parallel, so routing is unaffected; consider one sentence telling the manager to call `report` right before each launch.
- The prose-only Owner-answers row could be tightened by having `gaps` print the report path only (as specced) and the ticket agent's re-spec launch template quote it; no code change needed.
