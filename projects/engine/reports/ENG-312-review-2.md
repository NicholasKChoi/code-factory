# ENG-312 review 2

Docs ticket. Diff: `docs/guide.md` only, +9 lines (one paragraph under the Where state lives table). Tip 7bb3533.

## Blocking findings

none

## Acceptance criteria

1. Pass. The paragraph says the script prints the main checkout and nothing else on stdout. It reads `code-factory.repo` first, then falls back to the parent of `git rev-parse --git-common-dir`. This matches `scripts/code-repo.sh` (config read, `rev-parse --path-format=absolute --git-common-dir`, `dirname`).
2. Pass. The paragraph covers a nonexistent path and a path outside any git repo with no config. Stdout is empty, git's fatal message goes to stderr, and the exit is non-zero. It states no exit number. The script's `set -e` plus the `rev-parse` failure produces this.
3. Pass. `grep code-repo.repo docs README.md` finds nothing.
4. Pass. The diff touches no script. The Merging-gated invariant is unaffected.

The claim that `init-state.sh` and `checkout.sh` tag the clones holds. See `init-state.sh:27,51` and `checkout.sh:359`, which set `code-factory.repo`.

The doc says `code-repo` without the file extension, as the ticket asked. It quotes no measured output.

## Contract / Docs check

Every changed sentence is true against the code at the branch tip. The change touches no code, test, or script header.

## Linter, bot

No code changed, so I ran no lint. `REPO.md` has no review-bot rule that applies to a docs-only change. I did not check for a `reviewBot` block.

## Non-blocking notes

none

## Coverage

I reviewed `docs/guide.md` and `scripts/code-repo.sh`. I ran no UI inspection because there is no UI. I ran no mutation check because the ticket is Docs and has no tests.

## Verdict
verdict: APPROVE
tip: 7bb3533a4ecbf4cb9b2dea4503c067a639ae53f7
