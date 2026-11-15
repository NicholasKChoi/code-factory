# Backlog triage research 1

Depth: frame. Source: `$FACTORY_DIR/BACKLOG.md` (29 lines, 18 untagged bullets; lines 22-24 are tagged and skipped).
Template: `/home/choin/git/code-factory/templates/QUESTIONS.md`. No external facts used; every fact is quoted from the bullet.

Summary of recommendations (BACKLOG.md line -> pick):
- L3 shellcheck: B, Medium
- L6 rework push owner: D
- L9 babysitter `git add -A`: A, Low
- L11 graph list no columns (weaker): F, survivor L19
- L12 orphan sleep 20 (weaker): F, survivor L14
- L14 drive-loop sleep 20 (survivor): A, Medium
- L15 discovery early-due test: B, Low
- L16 design/M1.md remove table: E
- L17 checkout.sh git error prefix: A, Low
- L18 fetch prompt hang: F (Engine issue #44)
- L19 graph list no columns (survivor): A, Medium
- L20 gh pr edit fallback: F (Engine issue #43, also tagged bug at L23)
- L21 REPO.md CI behavior: B, Medium
- L25 common.md PROJECT_DIR exception: E
- L26 lines over 100 columns: F
- L27 REPO.md destructive-step checklist + LESSONS entry: B, Medium
- L28 REPO.md engine prompts trace item: B, Medium
- L29 .gitattributes union merge: B, Medium

Board items below are in filing order, written as the board script takes them. Numbers are placeholders `Q<n>`; the manager assigns real ones. Each has `research: reports/backlog-triage-research-1.md`. The six options are identical in every item, so they are written once here and repeated in full in each item:

`A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked`

---

## Q<n>: Backlog: add shellcheck to the lint step? Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Medium: tooling change with no visible behavior, and it already let a bad script slip through once
research: reports/backlog-triage-research-1.md

You decide whether this backlog note becomes work, and what kind; nothing else waits on it.
- Gist: lint is only `bash -n`, which misses unquoted variables and `cd` failures that cascade into later commands.
- Evidence: shellcheck is not installed; a stray empty commit (0f9ec67) came from a test whose `cd` failed, so the next `git commit` ran in this repo.

## Q<n>: Backlog: who pushes fixes to a branch whose PR is already open? Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: D: someone must choose which agent owns the push, which is a design choice, not a plain fix
research: reports/backlog-triage-research-1.md

You decide whether to design this now or leave it; nothing else waits on it.
- Gist: no agent prompt says who pushes rework commits once a PR is open.
- Evidence: the manager's babysit step can send a task back to rework, and its batch gate skips tasks that already have a PR; the tech-lead agent (agents/tech-lead.md:64) pushes only when opening PRs. Found in the first milestone's design pass on 2026-11-14.

## Q<n>: Backlog: babysitter agent uses `git add -A`, which this repo forbids. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: A, priority Low: the cause is plain (one line, agents/babysitter.md:43), and a planned ticket may fix it in passing, so Low avoids a duplicate
research: reports/backlog-triage-research-1.md

You decide whether to ticket it; nothing else waits on it.
- Gist: `agents/babysitter.md:43` stages with `git add -A`, which CLAUDE.md forbids because the sandbox's placeholder dotfiles make it fail.
- Evidence: noted in the first milestone's plan on 2026-11-14, which says one of its tickets may fix it in passing.

## Q<n>: Backlog: `graph.sh list` with no columns fails (duplicate, shorter note). Drop this one?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: F: duplicate; the fuller note (the one mentioning the expected-failure test) is kept and triaged in its own item
research: reports/backlog-triage-research-1.md

You decide whether to drop the weaker duplicate; nothing else waits on it.
- Gist: `graph.sh list` with no columns exits 1 ("unknown column:"); a harness test had to pass `id`. From the first implementer on the graph script.
- The kept note says the same and adds that the usage header calls columns optional and that a test for it is an expected failure.

## Q<n>: Backlog: orphaned `sleep 20` in the drive loop (shorter duplicate). Drop this one?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: F: duplicate; the note that names the exact lines (scripts/drive-loop.sh:69-72) is kept and triaged in its own item
research: reports/backlog-triage-research-1.md

You decide whether to drop the weaker duplicate; nothing else waits on it.
- Gist: the lock renewer's leftover `sleep 20` in scripts/drive-loop.sh keeps the loop's output pipe open after exit, so a caller capturing output waits up to 20 seconds.
- Source: the implementer of the drive-loop ticket. The kept note was filed by that ticket's review and says the same with line numbers.

## Q<n>: Backlog: drive loop's leftover `sleep 20` delays callers up to 20s. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: A, priority Medium: seen by both implementer and reviewer, cause is plain, and it stalls any caller that captures output
research: reports/backlog-triage-research-1.md

You decide whether to ticket this fix; nothing else waits on it. This is the surviving note of two duplicates.
- Gist: scripts/drive-loop.sh:69-72 kills the background lock renewer but not its `sleep 20` child, which keeps the loop's stdout and stderr open.
- Evidence: a caller reading the loop's output through pipes waits up to 20 seconds after the loop exits. Seen by the implementer and the reviewer.

## Q<n>: Backlog: add a test that only standalone projects can be due early. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Low: a missing test, no known wrong behavior
research: reports/backlog-triage-research-1.md

You decide whether the test is worth a ticket; nothing else waits on it.
- Gist: scripts/discovery.sh has no acceptance test for the rule that only a `standalone` scanner can be due early.
- Evidence: a `milestone` scanner with a new issue must not be due early, and nothing checks it. Found in the review of the discovery-script ticket.

## Q<n>: Backlog: add a missing row to the checkout design's `remove` table. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: E: only the design doc is wrong; the script already behaves as described
research: reports/backlog-triage-research-1.md

You decide whether to fix the doc; nothing else waits on it.
- Gist: design/M1.md's `remove` table has no row for a path inside a checkout, which the script now rejects with exit 2 `inside checkout <ancestor>`.
- Also add the exit-2 case for an absolute or `.`/`..` `worktreeRoot`, so `scratch` and `clean` describe it the same way. Found in the review of the checkout-script ticket.

## Q<n>: Backlog: checkout.sh prints raw git errors and `failed: return 1`. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: A, priority Low: the output message is visibly wrong and the cause is plain, but it only affects error text
research: reports/backlog-triage-research-1.md

You decide whether to ticket this fix; nothing else waits on it.
- Gist: in scripts/checkout.sh, git calls not wrapped in `git_q` (for example `update-ref --stdin`) print git's own unprefixed error before the prefixed `failed:` line.
- Evidence: after a `git_q` failure the trap prints `failed: return 1`, which names nothing useful. From the implementer's second pass on the checkout ticket.

## Q<n>: Backlog: checkout.sh fetch can hang on a credentials prompt. Drop it, already tracked in issue #44?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: F: engine issue #44 already tracks it, so a backlog copy would be a second ticket for the same work
research: reports/backlog-triage-research-1.md

You decide whether to drop the backlog copy; nothing else waits on it.
- Gist: `fetch_origin` in scripts/checkout.sh sets neither `GIT_TERMINAL_PROMPT=0` nor ssh `BatchMode`, so a credentials prompt can hang a headless agent.
- The note itself says "Engine issue: #44". It was to be done in the ticket that switches prompts to `checkout.sh`.

## Q<n>: Backlog: `graph.sh list` with no columns exits 1 (kept note). Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: A, priority Medium: the usage header promises optional columns and the command fails, and a test already marks it as an expected failure
research: reports/backlog-triage-research-1.md

You decide whether to ticket this fix; nothing else waits on it. This is the surviving note of two duplicates.
- Gist: scripts/graph.sh `list` with no columns exits 1 ("unknown column: ") though the usage header says columns are optional.
- Evidence: test_list_without_columns_prints_ids is recorded as an expected failure. Alternative fix if you prefer: change the header to make columns required.

## Q<n>: Backlog: document the `gh api` fallback for editing PR bodies. Drop it, already tracked in issue #43?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: F: engine issue #43 tracks it, and a separate backlog bullet already tags the same problem as a standalone bug
research: reports/backlog-triage-research-1.md

You decide whether to drop this untagged copy; nothing else waits on it.
- Gist: tech-lead and rebase agents call `gh pr edit`, which fails here on GitHub's "Projects (classic)" deprecation error; they fall back to `gh api -X PATCH repos/<repo>/pulls/<n> -F body=@file`. Make that the documented path.
- Seen by the tech-lead on three tickets. The note says "Engine issue: #43".

## Q<n>: Backlog: correct the CI description in the factory's repo notes. Approve the edit?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Medium: it is a state-file edit you approve here; agents read the wrong CI facts until it lands
research: reports/backlog-triage-research-1.md

You decide whether to apply this edit to the repo notes agents read; agents keep assuming there is no CI until it lands.
- Gist: the "CI behavior" section of REPO.md says there are no GitHub Actions workflows or required checks, but `.github/workflows/ci.yml` runs lint, unit, and acceptance tests on every PR (about 1 minute). Found by the suite agent.
- Replacement text is ready from the 2026-11-15 retro: it names the three commands, notes the CI runner's git is newer than the sandbox's 2.43 (since git 2.48 a fetch creates `refs/remotes/origin/HEAD`, so tests that list refs filter to the refs they pin), and says you still work directly on `main` while factory tickets go through PRs.

## Q<n>: Backlog: add one-line exception to the "stop if project folder is missing" rule. Fix the doc?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: E: only the shared rules doc contradicts the discovery agent
research: reports/backlog-triage-research-1.md

You decide whether to fix the doc; a discovery agent following the shared rule literally would stop where it should proceed.
- Gist: references/common.md:12 says to stop when the project folder path is missing, but agents/discovery.md now makes it optional (the first discovery run during init passes none).
- Fix: one line in common.md saying discovery is the exception. Found by the tech-lead on the discovery-agent ticket.

## Q<n>: Backlog: two prompt files have lines over 100 columns. Drop it?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: F: cosmetic only; fix when either line is next edited. If you want it done, pick B, priority Low
research: reports/backlog-triage-research-1.md

You decide whether a cosmetic fix is worth a ticket; nothing waits on it.
- Gist: commands/init.md:184 and commands/manage.md:755 exceed 100 columns.
- Evidence: reported by the tech-lead on the discovery-agent ticket as cosmetic.

## Q<n>: Backlog: add a destructive-step check to the review checklist and a new lesson. Approve the edit?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Medium: state-file edits you approve; they target the rework loop that hit three checkout tickets
research: reports/backlog-triage-research-1.md

You decide whether reviewers get this stricter rule; without it, the same missed-failure rework can recur.
- Gist: add to the Scripts review checklist in REPO.md: for each destructive step (`rm -rf`, `reset --hard`, forced fetch, checkout, move over files), list every command whose output decides it and check that its failure stops the step with a non-zero exit (no `|| true`, no `grep -c` standing in for an exit status, `wait $!` after a process substitution). Report every site in one round.
- Also append the lesson "A check that guards a destructive step fails closed" to LESSONS.md, applying to scripts and migrations.
- Evidence: three rework rounds on the checkout-script ticket and a re-spec on the clean-command ticket. From the 2026-11-15 retro (pattern 2).

## Q<n>: Backlog: extend the prompt-review checklist to cover inputs a launcher does not provide. Approve the edit?
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Medium: a state-file edit you approve; it targets prompt bugs found in review of the discovery agent
research: reports/backlog-triage-research-1.md

You decide whether reviewers get this extra check; without it, prompts can keep using inputs a fresh clone does not have.
- Gist: in REPO.md's "Engine prompts" section, extend the trace item: a step that uses an input its launch or checkout does not provide (project folder, a branch, a local ref, a shell variable from an earlier command) must be checked against every launcher of that agent (manage.md, init.md, pipelines/) and what a fresh clone or scratch holds.
- Evidence: discovery-agent ticket findings and one owner question. From the 2026-11-15 retro (pattern 4).

## Q<n>: Backlog: add a `.gitattributes` so CHANGELOG conflicts merge themselves. Pick how to handle it
kind: decision
blocks: backlog
options: A) Standalone bug ticket: visible behavior is wrong, cause is plain | B) Standalone chore ticket: no visible behavior changes | C) Debug first: cause unknown, investigate | D) Milestone: adds behavior or needs a design | E) Docs fix: only a document is wrong | F) Drop: stale, duplicate, or already tracked
recommendation: B, priority Medium: one small file removes a recurring rebase chore; risk is union merge can duplicate or misorder lines, which a reviewer sees in the diff
research: reports/backlog-triage-research-1.md

You decide whether to change merge behavior in the code repo; parallel PRs keep conflicting in `## Unreleased` until you do.
- Gist: add `.gitattributes` with `CHANGELOG.md merge=union`.
- Evidence: three rebases that only fixed CHANGELOG conflicts, plus one rework round on the PR-4 ticket. From the 2026-11-15 retro (pattern 5), which recommended a standalone chore.

---

Unknowns: none verified beyond the bullets themselves. The "git add -A" fix may already be done by an M1 ticket (bullet says "may"); not checked. Issue #43 and #44 state not checked (taken from the bullets).
