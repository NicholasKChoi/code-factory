# ENG-087 review 6

- Branch: eng-087-implementer-runs-own-acceptance-specs, tip 7a7a94b5f22f7da9d0e7d482d0afb2d0425a2ba4
- Base: origin/main (not stacked). Full review (no prior approved tip).
- Type: Chore (prompt and reference text only).

## Verdict: REQUEST CHANGES

All three blocking findings are text-only `(text)` fixes, apply verbatim.

## Blocking findings

1. `references/common.md:134-135` - invariant (Rules agree across agents) (text) - common.md narrows
   the new exception to a spec file the implementer added or edited "because a criterion names it",
   but `agents/implementer.md:77-78` applies the run and mutation rule to any acceptance spec file the
   implementer "added or edited". That includes a pre-existing spec it edits under the ticket's rule
   for existing tests (`agents/implementer.md:111-115`). So the implementer must run a spec that
   common.md says only acceptance-test may run. The ticket Scope says "spec files the implementer
   added or edited" with no criterion qualifier, and criterion 2 requires the two files to "state the
   same exception". Direction: replace
   "An acceptance spec file the implementer added\n  or edited because a criterion names it:"
   with
   "An acceptance spec file the implementer added\n  or edited:".
   Facts kept: the spec file, the implementer, added or edited. Dropped: "because a criterion names
   it" (the defect).

2. `commands/manage.md:603-605` - invariant (Rules agree across agents) (text) - the new never-skip
   reason says "the suite run belongs to acceptance-test, so a skipped one leaves the suite
   unverified". `agents/acceptance-test.md:63` lists "full-suite runs" as out of scope for
   acceptance-test, and its Run (`:69-70`) covers only the tests it wrote, the diff's spec files, and
   the touched component's existing tests. Criterion 5 requires manage.md and acceptance-test.md Out
   of scope to agree with the exception. The ticket's paraphrase of the reason is what does not hold,
   so the fix follows the ticket's own instruction to reword the reason to "what still holds".
   Direction: replace
   "the implementer runs only\nits own spec files, and the suite run belongs to acceptance-test, so a skipped one leaves the suite\nunverified."
   with
   "the implementer runs only\nits own spec files, and acceptance-test covers the criteria they leave uncovered and reruns them\nwith the touched component's existing specs, so a skipped one leaves those unverified."
   Facts kept: the implementer runs only its own spec files; a skipped run leaves something
   unverified; the never-skip rule and the "Launch it on those specs" sentence are unchanged.
   Dropped: "the suite run belongs to acceptance-test" (the defect). If the manager reads the ticket's
   paraphrase as binding, this becomes NEEDS_SPEC: the ticket's Scope wording contradicts its own
   criterion 5 against `agents/acceptance-test.md:63`.

3. `agents/acceptance-test.md:53` - contract (text) - Write still says "Cover exactly:" followed by
   "Each acceptance criterion observable through that boundary". That contradicts the new Load item 4
   (`:42-44`, "write tests only for what they leave uncovered"). The ticket Scope names this "exactly"
   in Write as the cause of the duplicate specs, and puts the change under "Load and Write". With both
   sentences in place, a model that follows Write still writes a second spec for a criterion the
   implementer covered. Direction: replace
   "Cover exactly:"
   with
   "Cover exactly, leaving out what the spec files in Load item 4 already cover:".
   Facts kept: "exactly", and both numbered coverage items unchanged (criterion 4: Write coverage for
   uncovered criteria unchanged).

## Spec gaps

None blocking. See finding 2 for the fallback.

## Acceptance criteria

1. implementer.md no longer forbids acceptance-harness tests and says to write one when a criterion
   names one - PASS (`agents/implementer.md:64-65`).
2. implementer.md and common.md Processes state the same exception - FAIL (finding 1). All other
   parts PASS: setup first (`implementer.md:78`, `common.md:135`), by file under `timeout` with a
   derived single-file invocation (`implementer.md:79-80`, `common.md:136-137`), the mutation check
   (`implementer.md:77`, which points to the per row, case, and assertion rule at `:70-75`;
   `common.md:137` "mutation-checks it", defined in common.md Tests), the Bug run at base
   (`implementer.md:77,84-89` scratch checkout; `common.md:137-138`), the rest of the suite with
   acceptance-test, and the harness-change exception kept (`common.md:133-134`).
3. Report back asks for the spec files run, the command, and the mutation and base-run records, and
   makes a spec it cannot run a blocker - PASS (`implementer.md:130-131,138-139,143-146,82`).
4. acceptance-test.md reads the diff's specs, does not duplicate, and runs them; post-review run and
   Write unchanged - PASS on the letter (`:42-44`, `:69-70`). Write now contradicts Load (finding 3).
5. Consistency read:
   - manage.md skip rules: never-skip rule unchanged and "no other gate runs" removed, but the new
     reason contradicts acceptance-test.md - FAIL (finding 2).
   - review.md: PASS (`:12-13`, `:43-45`; review still runs no tests).
   - acceptance-test.md Checkout: PASS.
   - acceptance-test.md Out of scope: conflicts with the new manage.md reason - FAIL (finding 2).
   - implementer.md Clean step 4: PASS (`:111-115`).
6. CHANGELOG Unreleased entry - PASS. I reread the whole entry against the whole diff; every clause
   holds. "the specs the diff already adds" is narrower than "adds or edits" but not false.
7. No absolute plugin paths, no script changed - PASS (grep of agents/commands/pipelines/references
   finds no `/home/`; the diff touches no script; `commands.lint` exits 0).
8. No INVARIANTS.md regressions - FAIL (Rules agree across agents, findings 1-2).

Chore check: no test files or test assertions changed. The change is prompt text only, which the
ticket classes as a Chore.

## Invariants touched

- Rules agree across agents: does NOT hold (findings 1 and 2).
- Merging stays gated: holds; no gh pr create, ready, or merge added, and no gate step added or
  skipped (the never-skip rule is unchanged).
- Plugin paths stay portable: holds.
- State upgrades are never skipped: not touched; no REPO.md field or state format change, so no
  migration is needed.
- No owner answer is lost: not touched.

## spec-checklist

- Contracts (Key surfaces): no surface renamed; the verdict and status words used (`blocked`,
  BLOCKER) are existing ones.
- Scope: nothing from the ticket's Out of scope is implemented. The implementer is told never to run
  the whole suite (`implementer.md:80-81`). No REPO.md field and no script change.
- Open questions: none answered with a constant.
- Naming: n/a.
- Engine invariants: one rule-agreement failure (findings 1-2). No gh PR calls. Plugin paths OK.

## Lint

`commands.lint` exit 0 (run through run.sh in the review scratch). No scripts changed.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- Line wrapping: several added lines break the files' ~100-column wrap, leaving ragged lines.
  `agents/acceptance-test.md:70` (about 190 cols), `agents/implementer.md:112` (about 108) with a
  short `:113`, `agents/implementer.md:144` (about 115), and the manage.md never-skip paragraph
  (`:605-606`, short line "unverified. Launch it on those specs with its frontmatter"). Rewrap them in
  the same pass.
- `agents/acceptance-test.md:41` adds a blank line between Load items 3 and 4. Other lists in the file
  have no blank line between items.
- `references/common.md:132` "runs `commands.acceptance` across the suite" uses the ticket's exact
  phrase, but it sits loosely beside `acceptance-test.md:63` ("full-suite runs" out of scope). It
  reads as "any spec in the suite" rather than "the whole suite". Not blocking because the ticket
  prescribed the words.
- `agents/acceptance-test.md:69-70` says to "judge whether they cover what they claim" but not what
  to do when a spec does not, since Load item 4 forbids rewriting it. Presumably a failure classified
  as impl-defect under Report back. A follow-up could say so.
- Pre-existing, not in the diff: manage.md skips acceptance-test on a Chore (`:594`) and
  `review.md:105` says "acceptance-test does not run on a Chore", while the never-skip rule (`:602`)
  overrides "at any risk" but not by Type. Precedence between a Chore that edits a spec and the
  never-skip rule is unstated.
- The implementer report (`ENG-087-implementer-5.md`) says lint was not run, although implementer.md
  Clean step 3 requires it. I ran it here and it is clean.

## Coverage

I reviewed every changed file in full context: `CHANGELOG.md`, `agents/acceptance-test.md`,
`agents/implementer.md`, `agents/review.md`, `commands/manage.md` (skip rules section),
`references/common.md` (Processes). For rule agreement I grepped `agents/`, `commands/`,
`pipelines/`, `references/`, `docs/guide.md`, and `README.md` for acceptance-spec authoring and run
statements, and read `agents/suite.md` Run. No REVIEW.md exists at the repo root. REPO.md Review
checklist "Every diff" and "Engine prompts" were applied; no script, bot, or hook paths were touched.
LSP was not used (prose only).
