# ENG-130: Link repo code in research board items as GitHub permalinks

- **Type**: Chore
- **Component**: agents
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; State upgrades are never skipped; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 18 (prose in agents/research.md Board item section and the CHANGELOG entry; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: owner, 2026-11-21

## Context

A board item the owner reads in Discord on a phone cites repo code today only as plain `path:line` text, which cannot be opened there. Research's board item should link each cited line of the code repo as a GitHub permalink (`https://<host>/<repo>/blob/<sha>/<path>#L<line>`). Prose-only change: the board item text the research agent drafts changes, no script, migration, or code is touched.

## Scope

- `agents/research.md`, section `## Board item`: add the rule that when a drafted item (body, options, or recommendation) cites a line or line range of a file in the code repo, the citation is written as a bare URL the owner can tap (no Markdown link syntax, which the board text does not promise to render): `https://<REPO.md host>/<REPO.md repo>/blob/<full commit sha>/<path>#L<line>` (a range as `#L<a>-L<b>`). The URL carries the path and line, so no separate `path:line` text is needed beside it.
- The rule says how the link is built, since `agents/research.md` today has no fetch and no read ref (it may read the code repo's main checkout working tree, which can be stale): in the code repo (the path `scripts/code-repo.sh` prints for `$PROJECT_DIR`), fetch origin, take the SHA from `git rev-parse origin/<REPO.md baseBranch>`, and confirm the cited line at that SHA (`git show <sha>:<path>`). A permalink is built only for a line the agent saw at that ref; the rule names the ref so a reader can trace it.
- Every other citation stays plain `path:line`, and no link is invented for it: a line read only from a working tree, a line copied from the manager's source without being checked at that ref (the `frame` depth case, which gathers nothing new), code on a branch that is not `origin/<baseBranch>` (a dependency or task branch tip), and a state-dir file (PROJECT.md, design docs, reports).
- Length: each permalink costs about 100 characters of the board text's length cap (`templates/QUESTIONS.md` "Answerable as is"). The rule caps citations: an item links at most the one or two lines that decide the question.
- The research report's `Sources` and Work step citations (`agents/research.md`, the "Cite every external fact" paragraph and the report's `Sources` bullet) keep plain `path:line`: the report is for later reading in the repo, not for the phone. State that scope in the new rule.
- Reconcile with `templates/QUESTIONS.md` "Owner's terms" and "Answerable as is" (no file or function names the owner never sets; never open a file): the permalink is an optional pointer, never needed to answer, and the rule in `agents/research.md` says so. Do not edit `templates/QUESTIONS.md` (it is a state template; an edit needs a migration).
- `CHANGELOG.md` `## Unreleased`: one entry.
- Docs: grep `docs/guide.md` and `README.md` for a statement of how board items cite code; none found at the base for `path:line` or permalinks, so expect no doc edit. Fix any that the search does find.
- Behavior note for the Chore type: the owner-visible change is limited to link form in board items; no gate, verdict, file format, or state file changes.

**Out of scope:** the debugger's repro items; QUESTIONS.md template and `bot/` rendering; report citation format; a helper script to build the URL; suppressing Discord link previews of bare URLs (a `bot/` concern).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) `agents/research.md` Board item section states that a cited line or range of a code-repo file is written as a `blob/<full sha>/<path>#L<line>` permalink on the `REPO.md` host and repo, where the SHA is the fetched `origin/<baseBranch>` tip and the line was seen at that SHA; and that every other citation (working-tree read, source line not checked at that ref, other branch, state-dir file) stays plain `path:line`.
- [ ] The same section says the report's Sources keep plain `path:line`, and that a permalink is a pointer only: an item stays answerable without opening it.
- [ ] (respec 1) The same section caps permalinks per item to the line or lines that decide the question, and says why (the board text's length cap).
- [ ] (respec 1) A reviewer can follow the prose for two sample citations and records both traces: a repo line confirmed at the `origin/<baseBranch>` tip yields a correct permalink (right host, repo, full SHA of that tip, path, `#L` anchor); a line taken from the manager's source at `frame` depth, or read from a working tree, yields plain `path:line` and no URL.
- [ ] `templates/QUESTIONS.md` and `bot/` are unchanged; `scripts/` is unchanged except the one `scripts/allow.sh` rule for `code-repo.sh` and its row in `tests/acceptance/test_allow_coverage.py`; no test asserts the new wording.
- [ ] `CHANGELOG.md` `## Unreleased` has one entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-21

- Underspecified: the SHA source. Scope said "the commit the agent read the file at", but `agents/research.md` has no fetch or read ref, so the agent could link a stale working-tree line; the 100-character cost per link against the board length cap was not addressed.
- Changed: the rule now fetches and takes the `origin/<baseBranch>` tip, links only lines seen at that SHA, and keeps every other citation plain; added a per-item citation cap and a plain-fallback case to the trace criterion.
- No branch work exists yet; nothing to keep or discard.

## Rework 1 - 2026-11-22 (review, text)

Gate bounced: review (report reports/ENG-130-review-6.md, tip b079db77ceb7ee2d767911d01bae28c82ffadbb9). No earlier gate had passed it.

### Findings
- `agents/research.md:57` (text): the new step says "fetch origin"; every other fetch the factory runs in the code repo passes `--no-auto-maintenance`.

### Required fixes
- [x] (text) In `agents/research.md` line 57, replace `fetch origin,` with ``run `git fetch --no-auto-maintenance origin`,`` and leave the rest of the sentence as is.

## Rework 2 - 2026-11-22 (babysit)

Gate bounced: babysit on PR #192 (report reports/pr-192-babysitter-1.md). Earlier gates passed at tip fecb52ef115bed8923f3c1b6b27b2060b3c929e0: review (delta, APPROVE), suite, simplify; acceptance skipped.

### Findings
- CI `check` fails at `tests/acceptance/test_allow_coverage.py:199` (`test_every_prompt_call_is_allowed_or_exempt`): `bash code-repo.sh: no allow.sh rule matches and the script is not exempt`. The call is `agents/research.md:56` (`bash ${CLAUDE_PLUGIN_ROOT}/scripts/code-repo.sh "$PROJECT_DIR"`). The same call form is in `agents/spec-gate.md:38`, `agents/ticket.md:238`, `commands/manage.md:615`.

### Required fixes
- [ ] Make `python3 -m unittest discover -s tests/acceptance` pass again. First find why the coverage test flags research.md's call but not the other three (the call's exact form, or a rule or exemption that covers only them), then make research.md's call match the form that passes. Add an `scripts/allow.sh` rule for `code-repo.sh` only when the test shows none covers any caller; a new rule needs its acceptance row.
- [ ] Update the CHANGELOG entry only if the fix changes what it says.

## Rework 3 - 2026-11-22 (review, text)

Gate bounced: review (report reports/ENG-130-review-10.md, delta fecb52e..8514302). Criterion amended: `scripts/` is no longer unchanged; Rework 2 adds one `allow.sh` rule and its test row.

### Findings
- `commands/upgrade.md:31`, `:39`, `:51` (text): the Permissions check lists the base allow rules an existing install must hold and does not name `code-repo.sh`; commit 2e56153 set the precedent for `batch-risk.sh`.

### Required fixes
- [x] (text) Name `code-repo.sh` at the three places in `commands/upgrade.md`, using the replacement text in reports/ENG-130-review-10.md as written.
