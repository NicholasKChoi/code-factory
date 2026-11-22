# ENG-130 review 6

Branch eng-130-board-questions-link-code-permalinks, tip b079db77ceb7ee2d767911d01bae28c82ffadbb9, base origin/main b39335838741864378344cbf670d7d52f82f0569. Type Chore, risk standard. Full review (first review).

**Verdict: REQUEST CHANGES** (one text-only finding)

## Blocking findings

1. `agents/research.md:57` - convention / invariant (Rules agree across agents) - (text) - The new step says "fetch origin" with no command, so the research agent will run a plain `git fetch origin` in the code repo's main checkout. Every other fetch the factory runs in the code repo passes `--no-auto-maintenance`: `agents/ticket.md:18`, `agents/spec-gate.md:17`, `commands/manage.md:915`, `scripts/discovery.sh:23`, `scripts/pull-main.sh:47`. CHANGELOG.md:471-476 states the rule: stale `.git/worktrees` admin dirs "make every `git fetch` report an auto-maintenance error in a read-only sandbox", and research runs inside headless drive passes. `tests/acceptance/test_fetch_wording.py` guards this rule, but it only scans backticked `git ... fetch` spans, so this prose slips past it. Direction: replace the text below verbatim.
   - Current: `prints), fetch origin, take the SHA from \`git rev-parse origin/<REPO.md baseBranch>\`, and confirm the`
   - Replacement: `prints), run \`git fetch --no-auto-maintenance origin\`, take the SHA from \`git rev-parse origin/<REPO.md baseBranch>\`, and confirm the`
   - Facts the replacement must keep: it runs in the code repo that code-repo.sh prints; it fetches origin; the SHA comes from `git rev-parse origin/<REPO.md baseBranch>`; the line is confirmed with `git show <sha>:<path>` (the next line, unchanged). The new inline span starts with `git fetch` and contains the flag, so it passes test_fetch_wording.py's existing assertions. Re-wrap the paragraph as needed. The CHANGELOG entry needs no change.

## Spec gaps

None.

## Acceptance criteria

- (respec 1) Permalink form, SHA source, and plain fallbacks: **pass**. research.md:52-60 states the bare URL `https://<REPO.md host>/<REPO.md repo>/blob/<full commit sha>/<path>#L<line>` with the range form `#L<a>-L<b>`, the SHA from the fetched `origin/<baseBranch>` tip, "Link only a line you saw at that ref", and plain `path:line` for a working-tree read, a manager-source line at `frame`, any other branch, and a state-dir file. (Finding 1 is about the fetch command's flags, not about this criterion.)
- Report Sources stay plain, and a permalink is a pointer only: **pass**. research.md:59-61.
- (respec 1) Cap with its reason: **pass**. research.md:58-59: "about 100 characters of the board text's length cap, so link at most the one or two lines that decide the question."
- (respec 1) Two sample traces: **pass**.
  - Trace A (low depth, a line confirmed at the tip): code-repo.sh prints the code repo. Fetch, then `git rev-parse origin/main` = b39335838741864378344cbf670d7d52f82f0569. `git show b393358...:scripts/code-repo.sh` line 9 is `repo=$(git -C "$path" config --get code-factory.repo ...)`, seen at that ref. With REPO.md host `github.com` and repo `NicholasKChoi/code-factory`, the prose gives `https://github.com/NicholasKChoi/code-factory/blob/b39335838741864378344cbf670d7d52f82f0569/scripts/code-repo.sh#L9` (112 characters, consistent with "about 100"): right host, repo, full SHA, path, and anchor, with no `path:line` beside it.
  - Trace B (frame depth): the manager's source cites `agents/research.md:39`. At `frame` the agent gathers nothing new, and the rule names "a line copied from the manager's source without that check (the `frame` depth)", so the citation stays `agents/research.md:39` with no URL. A line read only from the main checkout's working tree also stays plain ("a line read from a working tree (it can be stale)").
- `templates/QUESTIONS.md`, `bot/`, `scripts/` unchanged, and no wording test: **pass**. `git diff --stat` shows only CHANGELOG.md and agents/research.md.
- CHANGELOG one entry: **pass**. CHANGELOG.md:5-7. Read against the whole diff, it is accurate.
- No INVARIANTS.md regressions: **fail until finding 1 is fixed** (Rules agree across agents). See the invariants below.

Chore check: the only behavior the owner sees that changes is the link form in board items, which the ticket's Scope allows. The diff changes no test assertion.

## Invariants touched

- Rules agree across agents (agents/**): **does not hold** for the fetch rule (finding 1). Otherwise it holds. research.md:39 ("every repo fact with `path:line`") is scoped by the new paragraph to the report, and the template's "Answerable as is" and "never open a file" rules are kept by "pointer only". manage.md:503-504 files research's drafted items as written, so the manager files the links without rewriting them.
- State upgrades are never skipped: holds. There is no template, migration, or state format change.
- Merging stays gated: holds. The diff adds no gh pr call.
- Plugin paths stay portable: holds. The diff uses `${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh`.

The spec-checklist items for these paths were applied with the same results. Key surfaces: none changed. Scope: nothing out of scope. Open questions: none were answered.

## Lint

`commands.lint` exits 0, and shellcheck ran with no output. The diff changes no linted file.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped. The code repo has no REVIEW.md.

## UI inspection

Not run. `commands.preview` is empty and the diff changes no browser UI.

## Non-blocking notes

- research.md:56 calls `scripts/code-repo.sh`, and `scripts/allow.sh` has no rule for it. spec-gate, ticket, and manage.md make the same call (inside `$(...)`), so this is existing practice, not new. The LESSONS entry asks the ticket to name the allow rule group for a new prompt call, and this ticket does not. The call may stop for approval in a headless pass the way the spec-gate call can. This is a ticket/BACKLOG matter, not a code defect.
- docs/guide.md:147: the stage-to-scripts table lists `code-repo.sh` only for spec-gate. Research's board drafting has no row there, so no edit is required.
- Owner's terms (templates/QUESTIONS.md) bars names the owner never sets, and a permalink exposes a repo path in its URL. The ticket chose this explicitly as an optional pointer, so it is not a finding.

## Coverage

Reviewed: the full diff (agents/research.md, CHANGELOG.md), plus research.md in full, templates/QUESTIONS.md, scripts/code-repo.sh, scripts/allow.sh, tests/acceptance/test_fetch_wording.py, the fetch steps in ticket.md, spec-gate.md, and manage.md, the research launch and filing sections in manage.md, and docs/guide.md for code-citation statements (none found). REPO.md Review checklist: Every diff (no REPO.md field change, no migration needed, plugin paths, cross-agent consistency, CHANGELOG) and Engine prompts were applied. Scripts, Bot, and Hook were not touched. No tests were run (none apply, and acceptance runs are not this gate's).
