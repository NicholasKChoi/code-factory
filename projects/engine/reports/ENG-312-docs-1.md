# ENG-312 docs report 1

- Ticket: ENG-312
- Branch: eng-312-document-code-repo-resolution
- Tip: 7bb3533a4ecbf4cb9b2dea4503c067a639ae53f7
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-312-document-code-repo-resolution

## Docs touched

- `docs/guide.md`: a paragraph under the "Where state lives" table describing the code-repo lookup.

## Doc claims

All checked against `scripts/code-repo.sh` at base.

- "prints the code repo's main checkout for a path (the current directory by default), and nothing else on stdout": `path=${1:-$PWD}`, `printf '%s\n' "$repo"`.
- "reads the `code-factory.repo` value from the path's git config first": `git -C "$path" config --get code-factory.repo`.
- "tag them with that key" (`init-state.sh`, `checkout.sh`): stated in the script header, lines 4-5. I did not re-read those two scripts.
- "When the key is unset or empty, it prints the parent of `git rev-parse --git-common-dir`": `if [[ -z $repo ]]`, then `rev-parse --path-format=absolute --git-common-dir` and `dirname`.
- "nothing on stdout, writes git's fatal message on stderr, and exits non-zero": `set -e` with the failing `rev-parse` (exit 128 per the header, not quoted). The `config` read is guarded by `|| true`, so only `rev-parse` can fail.

## Removed claims

None.

## CONTEXT.md Design docs rows

None.

## Checks

- Lint: `commands.lint` does not check Markdown, so I did not run it.
- Codegen: none generated.
- Links: I added no links.
- `grep -rn "code-repo.repo" docs README.md` found nothing.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 7bb3533a4ecbf4cb9b2dea4503c067a639ae53f7
