# ENG-215 docs report 3

- Ticket: ENG-215
- Branch: eng-215-document-state-dir-gitignore
- Tip: 4d6d6a4e3a030e83162c1ca705e9be265b40b282
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-215-document-state-dir-gitignore

## Docs touched

- `docs/guide.md` `### Layers`: new paragraph on what the state branch tracks and the `.gitignore`; `worktreeRoot` sentence now says "gitignored, as above".

## Doc claims

- "The state branch tracks every file under the state dir that the state dir's `.gitignore` does not ignore." Matches `references/common.md` Shell commands scratch bullet, which states it for the state commit.
- "`scripts/init-state.sh` writes that `.gitignore` for a new state dir with three rules: `worktrees/`, `scratch/`, and `scratch-*/`." `scripts/init-state.sh` line 47: `printf 'worktrees/\nscratch/\nscratch-*/\n'`.
- "match a directory named `scratch`, and one whose name starts with `scratch-`, at any depth." Patterns without a leading slash match at any depth (git gitignore semantics); the rules are `scratch/` and `scratch-*/`.
- "An existing state dir gets the two scratch rules from a state upgrade (`migrations/017-state-scratch-ignore.sh`), which also untracks any path they now match." Migration adds `scratch/` and `scratch-*/` and runs `git rm -r --cached` on ignored tracked paths.
- "An agent never writes scratch files under the state dir outside `worktreeRoot`: it uses its scratchpad, or a temp directory when it has none." `references/common.md` Shell commands scratch bullet (scratchpad, else a dir in the checkout, else `$TMPDIR`).
- "(`worktrees/` by default, gitignored, as above)": init-state.sh ignores the literal `worktrees/`.

## Removed claims

None.

## CONTEXT.md Design docs rows

None to add or change.

## Checks

- Lint (`commands.lint`) checks scripts only, not docs; not run. No codegen set.
- No links added.

## Out-of-scope findings

- `scripts/init-state.sh` and migration 017 ignore the literal `worktrees/`, not a custom `worktreeRoot`; the doc states only what the code does. A state dir with a non-default `worktreeRoot` gets no ignore rule for it.

## Verdict

verdict: needs_review
tip: 4d6d6a4e3a030e83162c1ca705e9be265b40b282
