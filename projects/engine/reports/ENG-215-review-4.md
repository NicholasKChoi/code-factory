# ENG-215 review 4

- Ticket: ENG-215 (Docs)
- Branch: eng-215-document-state-dir-gitignore
- Range: `origin/main...4d6d6a4e` (one commit, `docs/guide.md` only, +9 -1)
- Mode: full review (first review of this ticket)

## Blocking findings

1. `docs/guide.md:198-199` - contract (text) - The sentence "it uses its scratchpad, or a temp directory when it has none" says an agent with no scratchpad uses a temp directory. `references/common.md:69-71` (Shell commands, the source the ticket names for this claim) says otherwise: with no scratchpad an agent uses a dir in its own checkout, and uses a dir under `$TMPDIR` only when it has no checkout either. The doc skips the checkout step, so the guide contradicts the shared rule it summarizes (criterion 3, and the Rules agree across agents invariant in spirit). Direction: replace the sentence with exactly:
   "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad; with none, a dir in its own checkout, or a temp directory when it has no checkout either, so the state commit does not pick them up."
   Facts kept: the agent never writes scratch files under the state dir outside `worktreeRoot`; it uses its scratchpad first; it falls back to a temp directory; so the state commit does not pick them up. The fact that changes (the defect): a temp directory is the fallback only when there is also no checkout.

## Acceptance criteria

1. Tracks every non-ignored file; `.gitignore` ignores `worktreeRoot` and `scratch`/`scratch-*`: **pass**. `scripts/init-state.sh:47` writes `worktrees/\nscratch/\nscratch-*/` in the new-orphan branch. The two scratch patterns have no inner or leading slash, so they match at any depth (gitignore semantics), as the doc says. State commits stage what is not ignored: `commands/upgrade.md:100` and `commands/init.md:219` use `add -A`, and `scripts/run-pass.py:1403-1408` adds touched paths plus new porcelain paths.
2. Never under the state dir outside `worktreeRoot`; existing state dir gets the rules by upgrade: **fail**. The upgrade half passes: `migrations/017-state-scratch-ignore.sh` adds both rules and runs `git rm -r --cached` on every tracked path the rules now match, and `templates/REPO.md` stateVersion is 17. The scratch-location half misstates the fallback order of `references/common.md:69-71` (finding 1).
3. Every changed sentence is true at the tip: **fail**, finding 1. Every other changed sentence checks out, including "gitignored, as above" for the default `worktrees/`.
4. No INVARIANTS.md regressions: **pass**.

## Invariants touched

- State upgrades are never skipped: holds. The diff changes no code, template, or layout.
- Merging stays gated: holds. No code was changed.
- Rules agree across agents: `docs/guide.md` is outside its Paths, but the guide's restatement of the common.md scratch rule disagrees with that rule (finding 1).
- Others (No owner answer is lost, Plugin paths stay portable): not touched.

## Contract checks

- Docs type: the diff changes only `docs/guide.md`. No code change.
- Every claim in the Doc claims list was checked against the cited code. All hold except the scratchpad fallback (finding 1).
- spec-checklist: Contracts, Scope, and Naming hold. No Engine-invariant item's Paths match.
- No scope creep against Out of scope (CONTEXT.md is empty, PROJECT.md, ticket). No open questions.
- Mutation records: `mutation-items.sh` prints no items (`at 4d6d6a4e e3b0c44298fc1c14`). This is a docs-only diff with no tests, so there is nothing to check.

## Lint

`commands.lint` passed (exit 0, no output). The diff touches no file the linter checks.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- "(`worktrees/` by default, gitignored, as above)": `init-state.sh` and migration 017 ignore only the literal `worktrees/`, so a custom `worktreeRoot` gets no ignore rule. The sentence ties "gitignored" to the default, so it reads as true. The underlying gap is the out-of-scope finding the docs report already raised. Consider a BACKLOG item if custom roots matter.
- "tracks every file ... the `.gitignore` does not ignore" also leaves out `.git/info/exclude` and global excludes. These are immaterial in practice.
- The state dir this review runs from holds `scratch/` and `scratch-implementer-ENG-200/` at its root. They are now ignored, which is the case the doc describes.

## Coverage

- Reviewed: `docs/guide.md` (the whole Layers section), `scripts/init-state.sh`, `migrations/017-state-scratch-ignore.sh`, `references/common.md` Shell commands, `commands/manage.md` Commits, `commands/upgrade.md:100`, `commands/init.md:219`, `scripts/run-pass.py` commit, and `templates/REPO.md` stateVersion.
- REPO.md Review checklist: the Every diff steps were applied (no REPO.md field, format, or layout change). The Engine prompts, Scripts, Bot, and Hook sections do not apply, since `docs/**` matches none of them.
- No LSP is needed for a docs-only diff.

## Required fixes

- [ ] docs/guide.md:198 - (text) Replace "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad, or a temp directory when it has none, so the state commit does not pick them up." with exactly: "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad; with none, a dir in its own checkout, or a temp directory when it has no checkout either, so the state commit does not pick them up."

## Verdict

verdict: REQUEST_CHANGES
tip: 4d6d6a4e3a030e83162c1ca705e9be265b40b282
text-only: yes
