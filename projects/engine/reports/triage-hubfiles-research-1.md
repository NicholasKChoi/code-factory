# Research: triage of BACKLOG line 23 (hubFiles block list), depth frame

## Question
Should the untagged backlog item "rewrite `hubFiles: [docs/guide.md, commands/manage.md]` in REPO.md line 77 as a block list" become a ticket, and of what kind, or be handled another way?
What changes: whether a ticket and PR is spent on it, or the manager applies a one-line state-file edit directly.

## Facts (from the source, nothing new gathered)
- REPO.md line 77 holds the inline form; the field's only reader is `ticket-deps.py:97`, which reads the inline form as empty (issue #322) and handles the block form (retro 20261217 Pattern 1, lines 88-95).
- 4 spurious Depends in the window (ENG-233 R1, ENG-237 R2, ENG-239 R2, ENG-243 R1); ENG-243 cost a spec-gate bounce.
- REPO.md lives in the state dir, not in the code repo, so a ticket branch and PR cannot carry the edit.
- #322 (the reader bug) was filed but never reached the backlog or graph (retro line 90-91). The block-list edit is only a stopgap; the bug stays.
- Triage rule: chore only when nothing the owner sees changes and no test assertion changes. This is not repo code, so A/B/C/D/E do not fit cleanly.

## Options
- A) Apply the edit directly now, no ticket - manager edits REPO.md line 77 to the block form (keeping comment lines) and commits to state; zero PRs - the reader bug #322 still needs its own ticket - no conflicts.
- B) Standalone chore ticket - a ticket and PR for a file outside the repo - cannot be built as a normal PR, wasted cost - conflicts with the chore rule's scope (not repo code).
- C) Standalone bug for #322 instead - fix ticket-deps.py to read the inline form - fixes the cause, costs one small PR; stopgap still useful meanwhile.
- D) Drop - leaves 4 spurious Depends per window recurring - no.

## Recommendation
A, plus tag #322 as a standalone bug separately: the edit is one line in a file no PR can touch, and it stops the repeats today. (Bundling A and C is two decisions; this item decides A only, #322 is triaged on its own.)

## Unknowns
Whether #322 is still open and wanted as a bug ticket (unverified; owner or next triage decides).

## Sources
- `.claude/code-factory/BACKLOG.md:23`
- `.claude/code-factory/REPO.md:77`
- `projects/engine/retros/20261217.md` lines 86-100, 196 (Pattern 1)
- decided.sh for `backlog`: exit 0, one project line about stdlib-only scripts; not relevant, omitted.
- link.py state: exit 0.

## Board item

    ## Q<n>: Fix the repeated false "Depends on" now by editing one config line, no ticket?
    kind: confirmation
    blocks: backlog
    options: A) Edit the line directly now: no PR, stops the repeats today | B) Make it a chore ticket: a PR cannot touch this file, so it cannot ship | C) Drop it: the false dependencies keep coming
    recommendation: A: it is one line in a file outside the repo, and it stopped none of 4 repeats so far only because nobody applied it
    research: reports/triage-hubfiles-research-1.md
    links: https://github.com/NicholasKChoi/code-factory/blob/c9f08a21c828faf028d3ef0c88a8e89b059cb55f/projects/engine/retros/20261217.md

    You decide whether to spend a ticket on this or have the edit applied directly; the next tickets' dependency checks wait on it.
    - The setting that lists files many tickets edit is read as empty, so tickets get false "Depends on" links. 4 happened in the last window.
    - One of them (ENG-243) cost a spec-gate bounce.
    - Rewriting the setting as a bulleted list is already shown to read correctly. The underlying reader bug (issue 322) stays open and is triaged separately.
