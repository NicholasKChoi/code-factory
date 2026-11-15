# ENG-006 review 1

- Branch: eng-006-rewrite-checkout-statements, tip 73ac991, base main (f3db81b). Type Chore, risk high.
- Reviewed in scratch `review-eng-006-rewrite-checkout-statements` (made with `checkout.sh scratch`).

## Verdict: REQUEST CHANGES

Three blocking findings, all text-only fixes. Two are steps that break in the clone model. One is an exit-code claim that `scripts/checkout.sh` contradicts.

## Blocking findings

1. `commands/manage.md:738-741` - correctness (text) - The Simplify brief tells the agent to record the old tip as a shell variable, `old=$(git -C <upper checkout> rev-parse <lower branch>)`, and then use `$old` in a later command after the `checkout.sh fetch` call. Shell state does not carry over between an agent's Bash calls, and common.md Shell commands asks for one plain command per call, so `$old` is empty when the rebase runs. Unquoted and empty, the command becomes `git -C <upper> rebase --onto <lower> <upper branch>`. With HEAD on the upper branch, that replays nothing and moves the upper branch to the lower tip, which silently drops the upper task's commits from its branch. Direction: replace
   "record the old tip with `old=$(git -C <upper checkout> rev-parse <lower branch>)` (before the fetch, which overwrites it), run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh fetch "$PROJECT_DIR" <upper checkout> <lower branch>`, then `git -C <upper checkout> rebase --onto <lower branch> $old <upper branch>`."
   with
   "record the old tip, the SHA that `git -C <upper checkout> rev-parse <lower branch>` prints (before the fetch, which overwrites it), run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh fetch "$PROJECT_DIR" <upper checkout> <lower branch>`, then `git -C <upper checkout> rebase --onto <lower branch> <old tip SHA> <upper branch>` with that SHA written out (a shell variable does not survive from one command to the next)."
   Facts kept: record before the fetch; the fetch overwrites the lower branch; the fetch command; the `rebase --onto <lower> <old> <upper>` order.

2. `agents/review.md:28` and `agents/tech-lead.md:25-26` - correctness (text) - A scratch clone has no local base branch. Its only local branches are the listed task branches, and I confirmed `git diff main...HEAD` fails in this review scratch with "unknown revision". The manager passes the base as `main` (manage.md:81-82; this launch did too), so review's `git diff <base>...HEAD` errors for every unstacked task. That covers the Diff line, the delta-mode test diff at review.md:36, and the bot's `{base}`. tech-lead's per-task `git diff <its base>...<branch> --stat` errors the same way for a root task. acceptance-test was given `origin/<baseBranch>` for this reason, so the gates now disagree. Direction:
   - review.md:28: replace "Work in that scratch. Diff: `git diff <base>...HEAD`." with "Work in that scratch. Diff: `git diff <base>...HEAD`, where `<base>` is the dependency branch when stacked, else `origin/<baseBranch>` (the scratch has no local base branch)." Facts kept: work in the scratch; the diff command.
   - tech-lead.md:26: replace "where a dependency base is its local branch name." with "where a dependency base is its local branch name and the base branch is `origin/<baseBranch>`." Fact kept: a dependency base is its local name.

3. `commands/manage.md:453-454` - contract (text) - "exit 2 is a refused target (a task checkout, an untagged clone, or a dir holding checkouts)" is false for `checkout.sh remove`. `cmd_remove` (scripts/checkout.sh:519-538) deletes a task checkout and exits 0. Its exit 2 cases are an untagged clone, a plain dir holding a checkout, a non-directory, and a path inside another checkout (usage header, exit 2). The sentence also contradicts the next one in the same paragraph ("Never remove a task's implementer checkout this way"), which only matters because `remove` does delete task checkouts. A manager that trusts the parenthetical could call `remove` on a task checkout and expect a refusal. This also fails the criterion that every `checkout.sh` exit-code statement matches the header. Direction: replace "exit 2 is a refused target (a task checkout, an untagged clone, or a dir holding checkouts)" with "exit 2 is a refused target (an untagged clone, a dir holding checkouts, a non-directory, or a path inside another checkout)". Facts kept: exit 2 means a refused target; untagged clone; dir holding checkouts.

## Spec gaps

None.

## Acceptance criteria

- (respec 1) grep for `git worktree (add|remove|prune)`: **pass**. Two matches, both prohibitions: common.md:78 "Never `git worktree add`" and manage.md:469 "No step ... runs `git worktree prune`". Every other `worktree` match is `worktreeRoot`, state-dir text, `isolation: worktree`, the legacy handoff, or the init/upgrade "any worktree" sentences.
- (respec 1) common.md Checkouts: **pass**. Every required statement is present, the `.git/worktrees` and EBUSY/EROFS rules are gone, the stash rule stays, and no `Worktree safety` reference remains (the CHANGELOG mention of it is historical).
- Names, refs, and listed branches: **pass**. The manage.md table matches review, suite, tech-lead, rebase, babysitter, ticket, spec-gate, debugger, implementer (`regress-<id>`), and discovery.
- implementer/docs `task` on every pass, checkout path reported: **pass**.
- acceptance-test: **pass**. It recreates with no base, fetches the dependency whether or not it recreated, diffs against the dependency branch or `origin/<baseBranch>`, and treats exit 3 as a BLOCKER.
- tech-lead: **pass on the push rules**. Local branch names, plain `git push origin <branch>` bottom up, no `-u`, no force, a rejected push stops the batch, rebase is the only force-pusher, and no rework-push step. The root-base diff defect is finding 2. No other agent is told to force-push; babysitter pushes plainly.
- Simplify rebase-up order and SHA check: **fail**, finding 1. The order and the `cat-file -e` command are right, but `$old` does not survive between commands.
- (respec 2) manage.md Checkouts: **pass**, except the exit-2 parenthetical (finding 3). `clean` at run/drive/babysit start, every `kept` reason in `cleanup:`, the legacy and `remove failed` routing, leftover remove with no manual delete, the implementer checkout kept, the debug checkout removed with `remove`, no `.claude/worktrees` or prune step, and a handoff naming both the upgrade and a `convert` rerun are all there.
- ticket/spec-gate dependency reads: **pass**.
- Scratch use per agent and removal after the report: **pass**. Research uses no scratch.
- guide.md/init.md wording: **pass**.
- `checkout.sh` forms match the usage header: **fail**, finding 3. Subcommands, argument order, and output lines all match; the remove exit-2 meaning does not.
- Plugin paths: **pass**. Every call uses `${CLAUDE_PLUGIN_ROOT}`, and no absolute path appears in the changed lines.
- Files and behavior: **pass**. 19 files, all under the allowed dirs or CHANGELOG.md. No test changed. Lint passes (I ran it). unit: I did not run it; the implementer reports 71 OK, and no code changed.
- CHANGELOG entry: **pass**.
- No INVARIANTS regressions: **fail until findings 1-3 are fixed**. See the invariants below.

### Invariants

- Rules agree across agents: **violated** by finding 2 (review and tech-lead diff a base that acceptance-test correctly names `origin/<baseBranch>`) and by finding 3 (the stated exit-2 meaning disagrees with the script). Everything else agrees.
- Merging stays gated: **holds**. No new `gh pr create`, ready, or merge. The only new pushes are tech-lead's, which existed before, and debug's, which also existed before.
- Plugin paths stay portable: **holds**.
- State upgrades and No owner answer lost: not touched.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section does not apply.

## Non-blocking notes

- `pipelines/debug.md:33` is about 140 characters wide, while its neighbors wrap near 100. Rewrap it.
- `docs/guide.md:139`: "a gate agent works in a throwaway scratch checkout it removes after its report" is broader than the code. acceptance-test works in the task checkout, and spec-gate makes a scratch only when file reads are not enough. Consider "the review, suite, and tech-lead gates work in throwaway scratch checkouts they remove after their reports".
- `pipelines/debug.md:31-32`: "removes its task checkout and with it the local branch" holds for clones. A `debug/<id>` branch converted by migration 005 also stays in the code repo's `refs/heads` (converted branches are kept by design), and the old `git branch -D` used to delete it. This is harmless leftover state.
- `agents/implementer.md:43`: on a rework of a stacked task whose dependency has since been integrated and deleted from origin, `task` with the bare dependency `<base>` exits 3. This assumes the manager passes the current base. That is design-level and not new to this diff.
- `discovery-lint` is not project-scoped. The implementer already flagged this, and the design names it this way.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Coverage

- Read the full diff of all 19 files, plus `scripts/checkout.sh`'s usage header and `cmd_remove`.
- Applied the design/M1.md "Prompt statements", "Checkout names", and Behavior rules, every INVARIANTS entry, and spec-checklist Contracts, Scope, Naming, and Engine invariants.
- Applied REPO.md's Review checklist: Every diff and Engine prompts.
- Grepped `agents/`, `commands/`, `pipelines/`, `references/`, and `docs/guide.md` for stale statements: worktree, stay local, local branch, git branch, push -u, force, detached, git checkout, rev-parse. None remain outside the findings.
- LESSONS.md is empty. No LSP (prose-only diff).
