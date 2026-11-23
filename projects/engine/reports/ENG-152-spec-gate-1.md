# ENG-152 spec-gate report 1

Verdict: NEEDS_SPEC

Read at origin/main 6cc78f0 (fetched). Lint: `ticket-lint.py --graph ... --spec` exit 0, one warning (LOC 500 above ~400). The
estimate gives its one-unit reason (shared state machine, launch layer, handoff) and the sum of its parts
(~510) is under 800, so the warning is accepted. Dependencies read: ENG-151 ticket (`parse(path, agent)`,
`Unparsed`, `Verdict.word/keys/lists/fixes/gaps`, tags `owner`/`mechanical`) matches the names ENG-152 uses.
Siblings read: ENG-153 (extends this file, removes the `tested awaiting Batch gate` line; planned, not throwaway).
No scratch checkout was made; everything was judged from file reads.

## Gaps

1. **Statuses no stage handles (items 2/13: unknown state)** - unmarked. Scope 7-9 pick up `draft`, `needs_spec`,
   `ready`, `rework`, `needs_review`, and the prescan stops only on `blocked`, `bounced`, `in_progress`, and
   unrouted `needs_spec`. A `reviewed` row (left by an earlier pass that ended in exit 1 or on a usage limit
   after `set reviewed`, or a pass cut off before acceptance-test) is in no group and not in the prescan: it sits
   forever and the pass reports `drained`. A `spec_ready` row whose dependency was integrated later is never moved
   to `ready` (Scope 7 only promotes rows that passed in this pass). design "Unknown state: goes to the handoff.
   It never guesses." Fix: stage 3 also takes `reviewed` rows (acceptance-test step, same skips), and stage 1
   promotes `spec_ready` rows whose `dependsOn` are all `integrated` (manage.md Graph rule), or the prescan exits 10
   on any live status outside the fast-path set; add a criterion for `reviewed` and for a `spec_ready` row.

2. **Re-spec of a row that already has a branch (item 13, manage.md Re-spec route)** - unmarked. Scope 7 ends every
   passing spec check with `spec_ready`, then `ready`. manage.md Re-spec route: after a re-spec, a task with an
   existing branch goes to `rework` (the `## Re-spec N` section satisfies `graph.sh`), only a branchless one to
   `spec_ready`. Stage 3 NEEDS_SPEC/SPEC_GAP and implementer `needs_spec` leave rows with a branch, so the
   implementer would restart from `ready`, with no `rework` input in its prompt. Fix: in Scope 7 "Pass", a row with a
   `branch` goes to `rework`, else the `spec_ready`/`ready` rule; add a criterion.

3. **Delta review tip source and empty `passed tips:` (item 2, design contract)** - unmarked. Scope 9 says a
   text-only rework reviews "in delta from the tip that bounced", but the Source line (Scope 10, design Contracts)
   records only tips of gates that passed, and `branchTip` is overwritten when the implementer returns. The bounced
   tip is not stored anywhere the next pass can read. The format of `passed tips:` when no gate has passed yet
   (every first review bounce) is also unstated. An implementer would guess both. Fix: state where the bounced tip
   is kept (for example the Source line lists the bounced review tip as `review=<sha>` for a text-only rework, a
   design addition ENG-155 and review.md readers must know) and the exact empty form of the line.

4. **Model for a stage-3 re-spec (item 13, manage.md Risk and model choice)** - unmarked. Scope 7 gives the ticket
   agent sonnet "when every gap is `mechanical`", and Scope 9 sends review NEEDS_SPEC and acceptance SPEC_GAP
   "as in Scope 7". manage.md allows sonnet only when every finding is a decided answer, a design change, a tech-lead
   test case, or a spec-gate gap marked `mechanical`; any other gate finding is opus. Fix: state that a re-spec
   from review or acceptance-test runs on opus, and add the case to the model-table criterion.

5. **Risk after a re-spec (items 10, 13)** - unmarked. The driver uses the graph's `risk`, and the ticket agent's
   WRITTEN block carries `risk:` (design Contracts). After a re-spec the ticket's risk can change while the row's
   stays, so a re-specced ticket that becomes `high` runs sonnet and skips spec-gate. Fix: on WRITTEN, compare the
   block's `risk:` to the row; update the row (graph.sh `risk=`) or hand off when it differs; add a criterion.

6. **Config read list is incomplete (items 1, 13)** - split:
   - mechanical: Scope 3 omits fields the Scope uses: `worktreeRoot` (Scope 8 branch checkouts and the cwd in
     Scope 5), `host` and `repo` (common.md: every `gh` call takes `--repo <host>/<repo>`; Scope 4 `gh pr view`),
     and `questionBoard` from `PROJECT.md` (Scope 12 first lines). Add them to Scope 3.
   - unmarked: the parser reads "top-level `key: value` lines" with inline `{}`/`{a: b}` maps, but the model
     criterion needs `{review: {high: sonnet}}` (a nested inline map), and REPO.md's own comments show the block
     form (`models:` with indented `review: sonnet` lines) as valid. State which forms the parser accepts and that
     any other form is exit 10 `config models`, and add a criterion for the nested inline map and for a form it
     rejects.

7. **Input validation (item 12)** - `owner`. The driver parses REPO.md (7 fields, one a nested map),
   PROJECT.md, and `checkpoint.json` (`openPRs.<n>`) by hand, over common.md's threshold (more than 5 fields or any
   nesting), and `REPO.md` `schemaLibrary` is empty. Scope says "stdlib only" without addressing the rule. Needs
   an owner decision (one PROJECT.md Decisions line, also covering `verdict.py`): plugin scripts stay stdlib-only
   and a hand reader is accepted, or pydantic is added. The ticket then cites it.

8. **Untested hotspots (item 16, risk `high`)** - Review-focus items with no criterion that fails when the logic
   breaks:
   - mechanical (cases Scope already states; add a criterion for each):
     a. APPROVE with a `tip:` different from `branchTip`, and an acceptance `PASS` with no `tip:`, go to the
        handoff and the row keeps its status (Scope 9). A wrong `reviewed` lets unreviewed code through.
     b. An exception after the first change (a stub that makes `graph.sh` or `claude` fail mid-pass): `result:
        error`, exit 1, run log `issue: driver error at <step>`, a handoff line for work in flight, the state
        committed, the lock free (Scope 14; only the lock part is a criterion today).
     c. The state push: pushed when `pushState` is true (assert on the bare origin's state branch), not pushed when
        false, and a failed push is an `issue:` line with exit 0 (a push is not undone by a revert).
     d. The usage-limit case also asserts the handoff lines for the work not done and that no launch starts
        after the limit session returns (Scope 11).
     e. The `in_progress` ordering: the criterion says "`in_progress`, then `needs_review`", which only a stub
        that records the row's status at launch can observe. Say the stub records it.
   - unmarked (Scope must change first):
     f. Lock renewal. Scope 2 hard-codes "every 20 seconds"; no test can wait that long, so a driver that never
        renews lets the 60 s lease expire mid-pass and a second manager takes the project (lock.sh is a
        criticalPath). Derive the interval from `CODE_FACTORY_LOCK_LEASE` (a third of it, 20 s at the default 60)
        and add a criterion: with a small lease and a stub session longer than it, `lock.sh status` still shows the
        driver's lock during the session.
     g. Concurrent graph writes. Launches run in a pool; `graph.sh set` is a read-modify-write of one file, so
        workers setting rows at once can lose an update. Scope does not say who writes. State that workers only run
        the `claude` session and all graph, ticket, run-log, and handoff writes happen on the main thread (or under
        one lock), and make the four-row `--max-parallel` criterion use stubs that return at the same instant
        (barrier) and assert every row's final status.

9. **`rework` row that already has a PR (item 13, manage.md Rework in place)** - unmarked. Stage 2 takes every
   `rework` row. A row with a `pr` (or an `openPRs` entry) needs its implementer to commit on top of
   `origin/<branch>`, which is the manager's Sync step, and `checkout.sh task` on it can replay local commits
   (common.md Own-commit check, which the driver does not do). Fix: a `rework` row with a PR goes to the handoff,
   no launch, plus a criterion.

10. **Claude binary (item 13)** - mechanical. `drive-loop.sh` runs `${CLAUDE_BIN:-claude}`. Scope 5 says `claude`.
    Fix: the command is `${CLAUDE_BIN:-claude}` in Scope 5 (the tests still put the stub on PATH).

11. **Unverified assumptions (item 15)** - mechanical (add to the field): the usage-limit text appears in the
    `--output-format json` `result` (Scope 11 matches drive-loop's pattern, which was written against stream-json;
    the tests only fake it); `gh pr view --json isDraft,state` returns `isDraft` and `state` `OPEN`/`MERGED`/`CLOSED`
    (the tests fake `gh`); a headless `--agent` session may run the tools its prompt needs (checkout creation, Write
    to `reports/`) under the loop's permission setup.

## Notes (non-blocking)

- Scope 8 chore budget: "with `autoMerge.maxMergeRisk` set, the driver counts every such row" reads as a condition
  but the driver counts every row in both cases; say it plainly and drop the clause (conservative versus manage.md,
  which excludes auto-mergeable PRs).
- Exit 10 after work has no `reason:` text specified ("needs-manager only" lines); give it, for example,
  `handoff: <n> items`.
- Scope 9 does not say whether acceptance-test runs after a text-only rework (manage.md skips it; the design's
  default (c) runs it in every other case). Say it runs.
- Scope 6: rework on opus at any risk unless `(…, text)` is deliberately above manage.md's "correctness bounce"
  rule; ENG-155's manage.md note should say so.
- No per-session timeout: a hung `claude` holds the lock while the renewal thread keeps it alive. Consider a
  generous timeout that counts as an error result.
- Design-level: the prescan does not look for open-PR comments or failing CI on `in_review` rows, so a pass with
  such rows reports `drained`; ENG-154/155 or the design should say who runs the Open-PR pass under
  `passDriver: script`.
- Item 14: the `tested awaiting Batch gate` handoff line is removed by ENG-153; accepted as sequenced.
- Item 17: no exception clauses against rules stated elsewhere (the driver runs more gates than manage.md, never fewer).
