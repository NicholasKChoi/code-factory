# ENG-213 review 4

- Branch: eng-213-mutation-record-one-break-per-claim, tip 4dfa812e65c031cf70876d949215e42acc213759
- Base: origin/main. ENG-212, the dependency, is already on origin/main as 055fdbd (squashed; the local
  `eng-212-resume-unparsed-report` tip 82b6dd1 is not an ancestor), so `origin/main..HEAD` is the single
  commit 4dfa812.
- Mode: full review. Type: Chore (prose only).

## Blocking findings

None.

## Acceptance criteria

1. PASS. `agents/implementer.md:76-83` has the implementer split each `test` item's name into claims
   (condition, value, order, or state) before building the table, each claim its own item and break, and
   says a claim no break can fail is removed from the name (rename) or gets an assertion that checks it.
   `agents/implementer.md:160-162` requires one claim row per claim, marked as a claim row, with the item
   `file:line`, the claim's words, its own break, and the `file:line` of an assertion that checks the claim.
   The existing never-empty failing-line rule (`:167-170`) still applies to every row.
2. PASS. `agents/review.md:95-99` makes a name claim with no claim row, or a claim row whose failing
   assertion does not check that claim, a blocking `test` finding, and says review runs no mutation for
   it. `agents/review.md:199-200` points the "name claims a check" bullet at the claim rows.
3. PASS. Both files define a claim the same way ("each condition, value, order, or state" the name
   states) and require the same row content (item `file:line`, claim's words, failing assertion that
   checks the claim). Neither contradicts `references/common.md:214-216` ("each case a test's name
   claims"; a claimed case no break can fail is rewritten or deleted): rename = delete the claim, add an
   assertion = rewrite. `agents/acceptance-test.md` keeps its own "claimed case" wording, out of scope by
   the ticket and not contradicted.
4. PASS. `git diff --stat origin/main...HEAD`: only `agents/implementer.md` and `agents/review.md`. No
   script, test, or `mutation-items.sh` change. `scripts/verdict.py` checks only the last cell of each
   Mutation checks row (`rule_implementer`); the claim-row prose puts the assertion `file:line` last, so
   the self-check accepts claim rows unchanged.
5. PASS. See invariants below.

## Invariants touched

- Rules agree across agents: holds. Grepped `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`,
  `README.md`, `scripts/`, `tests/` for "claimed case", "name claims", "Mutation checks", "claim row".
  Statements in common.md Tests, acceptance-test.md, and docs/guide.md:149 ("matches row for row") remain
  true with the added claim rows.
- Plugin paths stay portable: holds; no path added.
- Merging stays gated: holds; no PR step touched.
- State upgrades: not touched (no REPO.md field, state file, or layout change).

## Spec checklist

- Key surfaces: the implementer report's Mutation checks table gains claim rows; `verdict.py` still
  parses them (last cell). No other surface touched.
- Scope: no Out of scope item implemented (no `mutation-items.sh` change, no script split, acceptance-test
  untouched). No open question answered.
- Engine invariants items: covered above.

## Chore check

No pre-existing test assertion changes. The change alters what an implementer report holds and what
review checks, not what the owner sees, as the ticket's Context states.

## Mutation record

`mutation-items.sh <scratch> origin/main` prints only `at 4dfa812e65c031cf70876d949215e42acc213759
e3b0c44298fc1c14` (no items; no test file differs). No rows required; no claim rows required.

## Lint

`commands.lint`: exit 0, no output.

## Review bot

No `reviewBot` block in REPO.md; skipped. No bot findings to reconcile.

## UI inspection

Not run: `commands.preview` is empty and the diff changes no UI.

## Non-blocking notes

- `agents/review.md:95-99`: the claim-row check sits before the stale-record rule (`:108-117`), which says
  that on a hash mismatch "the rows are not checked line by line". The natural reading covers claim rows
  too, but a later edit could say so explicitly.
- `agents/implementer.md:78` and `agents/review.md:99` run well past the ~105-column wrap of the
  surrounding prose (the base already had long lines at both spots).
- The implementer report's Mutation checks section quotes no `at` line and its Doc claims section
  summarizes rather than quoting each changed sentence. With no test items the hash check is moot
  (the empty-range hash), and I checked each changed sentence against the code it cites myself.

## Coverage

Reviewed `agents/implementer.md` and `agents/review.md` in full around the edits, `references/common.md`
Tests, `agents/acceptance-test.md` mutation section, `scripts/mutation-items.sh` header,
`scripts/verdict.py` Mutation checks parsing, `docs/guide.md:149`. REPO.md Review checklist: Every diff
and Engine prompts applied (no new step needs an input its launch lacks; review already reads the
implementer reports it needs). Scripts, Bot, Hook sections not touched.

## Verdict
verdict: APPROVE
tip: 4dfa812e65c031cf70876d949215e42acc213759
