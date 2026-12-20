# ENG-249: Point manage.md's Drive, next, and Checkouts sections at their script headers

- **Type**: Chore
- **Component**: commands
- **Milestone**: M6
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 0 (prose only; `commands/manage.md` shrinks by about 8.6 KB, no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: M6 plan outline I2; criterion M6.6 (design/M6.md, Behavior rules "manage.md shrink" rows and the byte target table)

## Context

`commands/manage.md` must shrink toward 120,000 B (M6.1) from its size at the base the implementer
branches from. Four sections it owns restate
what a script header already states as the contract: Fresh-session loop (nearly clause by clause from
`scripts/drive-loop.sh`), Mode `next` step 2's rules list (from `scripts/next.py`'s docstring), Checkouts
(from `scripts/checkout.sh`'s header), and the Mode `drive` text outside the Open-PR pass. Behavior is
unchanged: only where a rule is stated moves.

## Scope

This changes no behavior the owner or a user sees: no script, test assertion, or other file's meaning
changes, only `commands/manage.md` prose. Pre-existing tests keep their assertions.

Sections edited in `commands/manage.md` (by heading, at `origin/main`; leave every other heading and
section, including `### Open-PR pass`, `## Batch gate`, and the Handoffs paragraphs' behavior, as they are):

1. `## Mode: drive`, everything above `### Open-PR pass`: the passages that restate a script header become
   a pointer ("its header is the contract") plus the manager's action. The pick-to-stage table, terminal
   conditions, Handoffs, and the retro handoff call stay: they are the manager's rules and no script header
   states them. Examples of restatements to cut: the lists of what `drive-loop.sh` runs per pass and
   `next.sh`'s merge-candidate firing rule repeated inside the drive prose.
2. `### Fresh-session loop`: keep one statement per rule that is the manager's to know (a drive uses
   `drive-loop.sh`; `--lean`; use it with `questionBoard: true`; keep `interactive` stages out of a
   drive; do not put `model:` on the command). Replace the clause-by-clause restatement of the loop's
   stop conditions, logging, per-pass env and plugin isolation, retry and usage-limit handling,
   loop-start discovery, lock behavior, drive request, and pass-driver exits with a pointer to the
   `scripts/drive-loop.sh` header. Keep the **Pass driver** paragraph's manager-facing facts (a `run`
   pick under `passDriver: script` outside `--lean` runs `run-pass.py`; exit 10 starts a `drive once`
   session that routes the handoff at load, see Driver handoff).
3. `## Mode: next`: step 2's rules list restates `scripts/next.py`'s docstring (`RULES`). Keep the
   command call, the `pick:` handling (`continue`, never override another pick, the stale-milestone
   deletion, `pick: wait` as the Drained end, the log line), the Retro trigger call with its
   non-zero-exit stop, and every rule `next.py` does not decide (the "No active milestone" and
   milestone-from-stage-0 picks, the Next milestone rule, the retro picks, the final `run` fallback
   and its Needs you text). Replace the per-rule prose of the picks the script decides (milestone
   record, RCA, debug item, due discovery, standalone `run`, the merge rule with its decline classes)
   with a pointer to `next.py`'s docstring and one line per manager-side consequence.
4. `### Checkouts`: keep the one-clone rule, the `isolation: worktree` ban, the scratch-name table
   (name, ref, listed branches per agent: no script header holds it), the `remove` after each agent
   call with its exit-code handling, the `clean` call at the start of `run`, `drive`, `babysit`, and
   `merge`, the `cleanup:` logging rule, the legacy handoff, and the `blocked` return rules. Replace
   the restated `task`/`scratch`/`clean`/`remove` behavior (sources, reconcile, kept reasons beyond the
   `cleanup:` line rule, exit meanings) with a pointer to the `checkout.sh` header.

Rules for every cut:

- A rule stated twice in `manage.md` stays where it is acted on; the other place points to it.
- A sentence that is another reader's only statement of a rule stays. Before cutting, search `agents/`,
  `pipelines/`, `references/`, `docs/`, `README.md`, `commands/` other than `manage.md`, and the
  scripts' own headers for the rule. When the script header does not hold it (examples seen at the
  base: the scratch-name table; `drive-loop.sh`'s header does not state when a drive stops at a
  terminal pick), it stays.
- Keep every heading of these four sections: other files cite them by name (for example
  `manage.md Mode: drive, Handoffs`, `Open-PR pass`, `Fresh-session loop`, `Mode: next`, `Checkouts`,
  and docs/guide.md's reference to the Fresh-session loop). A cross-reference inside `manage.md` to a
  cut passage is repointed.
- Every `bash` fence in `manage.md` stays a call shape `test_allow_coverage.py` accepts.
- Write the pointers as `${CLAUDE_PLUGIN_ROOT}/scripts/...` forms when a path is shown, never absolute.

Docs the change could make untrue: the search over `README.md`, `docs/`, `agents/`, `pipelines/`, and
`references/` for these sections' names found only citations of the headings (kept), and `docs/guide.md`'s
sentence that a loop runs passes until one changes nothing (still true). The implementer repeats the
search and fixes any statement that cited a cut detail.

Byte baseline: the byte count of `commands/manage.md` at the base commit the implementer branches from
(it moves as other tickets land; do not use a figure from this ticket). Byte target for the sections this
ticket owns: about 8.6 KB less than that baseline (design/M6.md target table). Record the base SHA and the
before and after byte count of `commands/manage.md` in the report.

**Out of scope:** `### Open-PR pass`; Batch gate, Auto-merge, Rebases, babysit, Backlog intake, Files,
Load state, Driver handoff, Manager lock, Question board, Rework in place, and every section the plan's
ownership table gives another outline; any script or test edit; lowering `MANAGE_LIMIT`; moving prose
into another Markdown file.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `commands/manage.md` is at least 8,000 bytes smaller than at the base commit the branch starts from (the report records that SHA and both byte counts), and `python3 -m unittest discover -s tests/acceptance -p 'test_load_budget.py'` passes.
- [ ] `python3 -m unittest discover -s tests/acceptance -p 'test_allow_coverage.py'` passes, and the full acceptance suite (`commands.acceptance`) keeps passing with no test assertion edited.
- [ ] In Fresh-session loop, Mode `next` step 2, Mode `drive` outside the Open-PR pass, and Checkouts, no passage restates a rule a script header (`drive-loop.sh`, `next.py`, `checkout.sh`) already states as the contract without pointing to that header; each rule the manager acts on is stated once, where it is acted on (review reads the sections against the headers).
- [ ] Every rule listed in Scope as staying (the pick-to-stage table, terminal conditions, Handoffs, the retro handoff call, the `next.sh` call and `pick:` handling, the Retro trigger call, the scratch-name table, the `clean` call and `cleanup:` logging, the legacy handoff, the `blocked` return rules) is still present in its section, and each rule `next.py` does not decide is still in Mode `next` (review reads).
- [ ] No sentence that is another file's only statement of a rule is cut: for each cut passage the report names the script header or earlier statement that still holds the rule (review checks the report's list against `agents/`, `pipelines/`, `references/`, and `docs/`).
- [ ] Every heading in these four sections is unchanged, and every `manage.md X` citation of them found under `agents/`, `pipelines/`, `references/`, `docs/`, and `commands/` still names a heading that exists.
- [ ] No behavior change: `scripts/`, `agents/`, `pipelines/`, `references/`, `bot/`, and `tests/` have no diff.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-12-20

- Underspecified: the byte baseline was a fixed count at an old base commit, stale once the design-lane commit changed `commands/manage.md`.
- Changed: Context, Scope, and criterion 1 take the baseline as the byte count at the base the implementer branches from; the report records that SHA and both counts.
- Branch work: none exists yet; nothing to keep or discard.

## Rework 1 - 2026-12-20 (review)

Source: reports/ENG-249-review-6.md; passed tips: none; bounced tip: a8f79f5ce12098a69907d62cc92887e575943b9d

### Findings
- commands/manage.md:1252: the cut removed the only prose definition of a re-specced `needs_spec` row.
- commands/manage.md:1321, :1492: the pass-driver exception was dropped.

### Required fixes
- [x] commands/manage.md:1252 - State the re-specced rule where Mode `run` step 1 acts on it, for example "on `draft` and re-specced `needs_spec` tasks (latest `ticket` report newer than its latest `spec-gate` report, Files)". Then make another cut inside the four owned sections so `commands/manage.md` stays at least 8,000 B under the base `2489f11` count of 178,617 B, and add that cut to the report's cut list with the header that holds it.
- [x] commands/manage.md:1321 - Restore the pass-driver exception: "`drive-loop.sh` runs each pass that way except a pass-driver `run` pass (Fresh-session loop)." Keep `drive once` runs a single pass and returns, and the Fresh-session loop citation. Offset the bytes as in the first item.
- [x] commands/manage.md:1492 - Restore the exception: "instead runs each pass as a new headless `drive once` session, except under the pass driver below." Keep the `--lean` / Lean clause. Offset the bytes as in the first item.

## Rework 2 - 2026-12-20 (review)

Source: reports/ENG-249-review-8.md; bounced tip: 67e8e892c8ac060564e7fb2446e320dfc2ac9b9b

### Required fixes

- [x] commands/manage.md:1381 - Restore the design handoff sentence to the base wording: "an interactive session in the code repo as where to run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design conversation, whose polls are answered in that session, as what waits on it". Then make another cut of at least 74 B inside the four owned sections, outside Handoffs and every rule Scope keeps, of a passage a script header already holds. That keeps `commands/manage.md` at least 8,000 B under the base `2489f11` count of 178,617 B (at most 170,617 B). Add that cut to the report's cut list with the header that holds it.

## Rework 3 - 2026-12-20 (review, text)

Source: reports/ENG-249-review-10.md; bounced tip: 2ffa407b4f9a45beab06af6c49f0aab39ab354ba

### Required fixes

- [x] commands/manage.md:914 - (text) Restore the sentence after "`legacy worktree` is the legacy handoff below." so it reads "`remove failed` is deferred cleanup; `legacy worktree` is the legacy handoff below. No step removes `.claude/worktrees` entries or runs `git worktree prune`." Offset its bytes with the next two items. List this sentence as kept in the report, and list those two cuts with "stated twice in manage.md; Checkouts' first paragraph holds it".
- [x] commands/manage.md:901 - (text) Replace "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below; the header of `checkout.sh` states every exit." with "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below." Keeps: exit 1 is deferred cleanup; exit 5 is the legacy handoff.
- [x] commands/manage.md:872 - (text) Replace "The header of `checkout.sh` is the contract for what `task`, `scratch`, `fetch`, `remove`, and `clean` do." with "`checkout.sh`'s header is the contract for each subcommand." Keeps: the `checkout.sh` header is the contract for every subcommand. The file then ends at 170,596 B, at most 170,617 B.
