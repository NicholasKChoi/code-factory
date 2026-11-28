# ENG-171 review 8

- Branch `eng-171-merge-pass-retries-open-prs`, tip `28a648591c811f61d7c5add495cdcf3c414196d7`, base `origin/main` 0793c9f. Full review (no delta). Type Bug, risk high.
- Scratch: `worktrees/review-eng-171-merge-pass-retries-open-prs` (removed after this report).
- The CHANGELOG entry is missing, as expected: main deleted `CHANGELOG.md` (285e2d2).

## Blocking findings

All three are text-only. The scripts, the tests, and the mutation records pass.

1. `commands/manage.md:1021-1023` - contract (text) - Mode `next` step 2, the "Otherwise: `run`" bullet, now says "every `run` or open-PR pass Auto-merge considers a PR again". A `run` pass has no Auto-merge consideration of an already-open PR. Auto-merge's three callers (`manage.md:1600`) are Batch gate step 5 (only the PRs that batch opened), babysit GREEN, and the open-PR pass (plus Mode `merge` through its steps). So the sentence tells the reader that a `run` retries declined PRs. That is the wrong belief this ticket fixes. Direction: use the replacement below. It keeps three facts: the reconcile records merges and rebases standalone PRs behind the base; the `merge` rule retries a declined PR; the drained report names what waits on a human. It drops one fact, the defect: "every `run` ... considers a PR again".
2. `commands/manage.md:932-936` - contract (text) - Lean, Picks: "prints `pick: drained` only when ... and no merge candidate fires; otherwise it prints `pick: run`". Take the case where a candidate fires and nothing else remains. The "otherwise" branch then promises `pick: run`, but `next.sh` prints `pick: merge` with `then: drained` (`next.sh` `rest("drained", ...)`). The next sentence contradicts this one. Direction: use the replacement below. It keeps these facts: the drained conditions (answered item, `openPRs`, untagged item with a free slot); `run` otherwise, with `why:` naming what remains, so reconcile, answer routing, and triage run; lean takes the merge rule because reconcile and Auto-merge launch no model agent (Rows); `pick: merge` with `then: run` or `then: drained`; never `pick: drained` while a candidate fires.
3. `scripts/next.sh:43-47` - contract (text) - The lean header paragraph has the same contradiction. It lists "no firing merge candidate" among the drained conditions, then says "when one of those holds it prints `pick: run`". With `openPRs` set and a candidate firing, the code prints `pick: merge` with `then: run`, not `pick: run`. Direction: use the replacement below. It keeps these facts: `drained` (forced: no) in place of `continue`; its three conditions; `pick: run`, `forced: no`, with the exact `why:` form; `merge` with `then: drained`. It adds the `then: run` case.

## Acceptance criteria

1. Firing cases pick `merge`: **pass**. `test_next.py:541` table, 10 rows: checks-pending, merge-failed, stack, awaiting_merge, risk/gate/stale-body at a new head, three malformed `openPRs` forms. The regression record shows each failing at the base with `('continue','no') != ('merge','no')`.
2. Non-firing cases keep the base pick: **pass**. `test_next.py:563`, 23 rows, which cover every case the criterion names, plus an upper-case and a too-short `headSha` and another PR's decline.
3. `maxMergeRisk` reader: **pass**. `test_next.py:601`: missing file, no block, indented block, no key, key under another block, past the frontmatter, empty / `""` / empty with a comment, low / medium / high, quoted, single-quoted, with a comment. Unknown `hgh` gives exit 1, an empty stdout, and the value on stderr. With no candidate it gives the base pick and exit 0.
4. Ordering and `then:`: **pass**. `test_next.py:653`: a tagged item, a gate row, a due scanner, and a live milestone each beat `merge`, with no `then:`. `test_next.py:681`: six states, each re-run with the rule off and `then:` compared to that pick. A blocked milestone with nothing else picks `merge`, and the rule-off run gives `wait`.
5. Lean `merge` with `then: drained`: **pass**. The `test_next.py:681` row "lean with nothing else" checks it. The rule-off run gives `drained`.
6. `merge.sh decline` head, dropped detail, repeat rule: **pass**. `test_merge.py:176-235`. No pre-existing `MergeDeclineTest` case changed.
7. Convergence: **pass** (`test_next.py:731`).
8. Shared parsing: **pass** (`test_next.py:741`). The `head moved` row fails both scripts under a parser that takes the last hex.
9. Drive loop with an unforced `merge` pick: **pass** (`test_drive_loop.py:420`). It asserts the pick first.
10. Behind PRs under Mode `merge`: **pass**. Mode `merge` step 1 adds no selection, and `test_rebase.py` is unchanged. The implementer's run shows `ForkTest` passing.
11. Mode `merge` prose (DIRTY at an unmoved base, UNKNOWN, `awaiting_merge`, `then:` with no second reconcile or intake): **pass**. Step 1 always makes the batched read and runs 0.5 with its own selection; UNKNOWN is not rebased and 0.4 leaves `lastBaseSha`; step 4 names no second reconcile or intake. The implementer's report quotes the base prose.
12. Log and close prose, scenarios (a) to (f): **pass**.
   - (a) to (c): the Log and close paragraph (`manage.md:1108-1120`).
   - (d): its drive-pass sentence.
   - (e): Open-PR pass step 2 (`manage.md:1259-1263`).
   - (f): Decline line (`manage.md:1673-1678`).
   - The base and changed statements are quoted in the implementer's report.
13. Every Scope statement agrees with the new pick: **fail**. See blocking findings 1 and 2: one sentence still implies a retry path (`run`) that does not exist, and the Lean sentence contradicts the lean pick. The lock-name list, the intake placement and exception sentences, and the six mode-set statements all name `merge`.
14. Lint, unit, acceptance, allow coverage: **pass** for lint, which I ran (clean, shellcheck included). Unit, acceptance, and `test_allow_coverage`: **unverified** by me, since review runs no tests. The implementer's run shows 155 OK across test_next, test_merge, test_drive_loop, test_allow_coverage, and test_rebase, and unit OK.
15. No INVARIANTS.md regressions: **pass**. See below.

### Invariants touched

- **Merging stays gated: holds.** `next.sh` and `declines.py` make no gh call. Mode `merge` merges only through Open-PR pass steps 2 to 5 under the unchanged Auto-merge conditions.
- **Rules agree across agents: does not hold until findings 1 to 3 are fixed.** Everything else agrees:
  - the decline caller form at `manage.md:1670` is the only caller statement;
  - the pick list matches the `drive-loop.sh` header, which still holds;
  - the merge row is in the drive pick table;
  - `docs/guide.md` and `pipelines/retro.md` agree.
- **Plugin paths stay portable: holds.** No absolute paths were added.
- **State upgrades are never skipped: not touched.** No REPO.md field or checkpoint format changed. Decline lines gain an optional trailing ` head <hex>`, and older lines still parse (no carried head).

### Bug record

The regression record is in `ENG-171-implementer-7.md`, Bug regression at base. The tests fail at base 0793c9f on the assertions that name the bug: `test_next.py:561`, `:714`, and `:733`, and `test_drive_loop.py:435`. The fix is at the cause the ticket names: `next.sh` gains the rule, and `merge.sh` gains the shared parser and the head check.

### Mutation records

I ran `mutation-items.sh` on `origin/main`. Every item it prints, 68 in all (from `test_drive_loop.py:420` to `test_next.py:769`), has a row in the implementer-7 table. Each failing `file:line` is the item's own, or the helper's own check called from that item (`:166` and `:33`). No row is empty. Mutations ran at e5a5112, before the rebase; scripts and tests are byte-identical to the tip.

### Pre-existing tests edited

`NextTest.setUp`: its scanner-off code moved into `scanners_off` with no assertion changed, which the ticket's rule for existing tests allows.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so there was no bot run.

## Non-blocking notes

- `commands/manage.md:1131-1134` (Mode `next` step 2, merge bullet): "carrying a head that is not the recorded `openPRs.<PR>.headSha`" leaves out two things: the prefix same-commit rule, and the fact that a final class with no recorded head never fires. It points at the `next.sh` header, which states both exactly.
- `next.sh` `max_merge_risk`: a tab before ` #` (`high\t# c`) is not dropped as a comment, so the value reads as unknown and the script exits 1. That fails safe, and the ticket specifies only ` #`.
- A PR closed unmerged with no `resolved: ... (closed)` line keeps a retryable decline firing. Its row stays `in_review`, because `run` step 0.2 marks only merges. Each pass start picks `merge`, and step 3 then skips the PR as not open. The cost is bounded by `forced: no`, the same as the Accepted cost, but the Accepted cost list does not name this case.
- `test_next.py:483-498`: `MergePickTest` borrows `NextTest` methods by class-attribute assignment (`pick = NextTest.pick`, ...). That works, but a shared mixin would read more like the rest of the file. Not a test-validity issue.
- `declines.latest` re-reads every run log once per candidate. That is fine at today's scale.
- Implementer out-of-scope item, confirmed by reading: a `checkpoint.json` whose top level is a JSON list makes `checkpoint.get` raise in `next.sh` (pre-existing).

## Coverage

- Reviewed in full: `scripts/declines.py`, `scripts/merge.sh`, `scripts/next.sh`, the `commands/manage.md` diff (with the surrounding Mode `run` step 0, the Open-PR pass, Rebases, and Final summary), `docs/guide.md`, `pipelines/retro.md`, and the three test files. Also checked: callers of `next.sh` (`drive-loop.sh`, `merge-message.sh`, `pr.sh`; the `report` subcommand path is unaffected) and the `checks-evidence.sh` and `merge.sh run` detail forms (none ends in ` head <hex>`, so normal details are not dropped).
- Lint: ran `commands.lint`; it was clean.
- UI inspection: not run, because `commands.preview` is empty (no browser UI).
- Review checklist: I applied Every diff, Engine prompts, and Scripts. There are no destructive steps in the diff, and the git commands and staging are unchanged.

## Required fixes

- [ ] commands/manage.md:1021 - (text) Replace the bullet's opening through "board items)." with:
  "   - Otherwise: `run` (its reconcile records merges and rebases standalone PRs behind the base; a
       declined PR whose decline can change on a retry is retried by the `merge` rule above; the drained report names what waits on a human: open PRs, `ops`/`evidence` criteria, board items)."
- [ ] commands/manage.md:932 - (text) Replace from "Where the plain form prints `continue`, it" through "never `pick: drained`." with:
  "Where the plain form prints `continue`, it prints `pick: drained` only when no answered board item, no open PR (`checkpoint.json` `openPRs`), and no untagged backlog item while the board has a free slot remains; otherwise it prints `pick: run` (`why:` names what remains), so reconcile, answer routing, and triage still run. Lean takes the merge rule too, since reconcile and Auto-merge launch no model agent (Rows): while a candidate fires it prints `pick: merge` (Mode: `merge`) in place of either, with `then: run` or `then: drained`, so it never prints `pick: drained` then."
- [ ] scripts/next.sh:43 - (text) Replace the header lines from "# these it prints `pick: drained`" through "naming each that holds." with:
  "# these it prints `pick: drained` (forced: no) in place of `continue`, but only when there is no
  # answered board item, no `openPRs`, and no untagged item while the board has a free slot; when one
  # of those holds it prints `pick: run`, `forced: no`, with `why: lean: no low-risk work; pass for
  # <answered Q<n>, ...; open PRs; untagged backlog items>` naming each that holds. A firing merge
  # candidate prints `pick: merge` in place of either, with that pick (`drained` or `run`) on `then:`."

## Verdict
verdict: REQUEST_CHANGES
tip: 28a648591c811f61d7c5add495cdcf3c414196d7
text-only: yes
