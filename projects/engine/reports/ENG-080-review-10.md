# ENG-080 review 10

Verdict: APPROVE. Branch eng-080-backlog-intake-dedupe, tip 55f7ce0fc65de125488111b3d89562bfed4594c5, base origin/main. Full review.

## Blocking findings
None.

## Acceptance criteria
1. (respec 2) manage.md Backlog intake match rule: pass. It names the candidates, the compared text (whole bullet; ticket title and Scope; board item title and body), says wording or title similarity alone is never a match, and compares board items only when `questionBoard` is true.
2. (respec 2) Case outcomes: pass. All 8 cases are in the commands/manage.md bullet list (same file plus shared symbol matches; same file with no shared symbol is filed; symbol against file-only is filed; file-only against file-plus-symbol is filed; both file-only matches; no shared file or identifier is filed; identifier case matches whatever files either names; no file and no identifier is always filed). Multi-file comparison is stated in the paragraph above the list. The match outcome is in the closing paragraph: no new bullet, evidence added only to a BACKLOG.md bullet, ticket and board item left unedited.
3. (respec 2) pipelines/discovery.md step 2 and agents/discovery.md: pass. Step 2 points at the manage.md Backlog intake match rule and keeps the low-confidence skip. The agent opening reads open tickets' title, Scope, and `Source` (rows not integrated, superseded, or discarded), keeps QUESTIONS.md as a skip source under the same rule, and points at `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`. The Issues bullet skips an issue only by the identifier case and keeps the "not itself a cover" clause. The watermark sentence now reads "reported, matched under that rule, or not work".
4. (respec 2) Agreement across agents/, commands/, pipelines/, references/: pass. I ran `git grep -n -i -w -E 'cover|covers|covered|covering'` plus a grep for "already filed/raised/duplicate" at the branch tip. The only remaining backlog or discovery cover-test hits are pointers (pipelines/discovery.md:51, pipelines/retro.md:33) or unrelated uses (tests, coverage, gates). The CI and Dependencies bullets state no test of their own.
5. CHANGELOG.md `## Unreleased` entry: pass. Its content matches the rule.
6. Pre-existing tests keep their assertions: pass. The diff touches only 4 markdown files. I ran no acceptance tests (review does not). The implementer reports 361 OK.
7. INVARIANTS: pass.
   - "Rules agree across agents" holds: three statements of the rule agree.
   - "Plugin paths stay portable" holds: the new path uses `${CLAUDE_PLUGIN_ROOT}`; pipelines use the existing "manage.md Backlog intake" style.
   - "Merging stays gated" and "State upgrades" are untouched.

Chore check: no owner-visible product behavior changes, no test assertions touched, no REPO.md or state format change (so no migration). Scope and out-of-scope respected: BACKLOG.md data is untouched and there are no new scripts.

## Lint
`bash -n` over scripts/*.sh and migrations/*.sh passed. `py_compile` passed. shellcheck was not run: there are no script changes. No LSP.

## Bot reconciliation
No `reviewBot` block in REPO.md; skipped.

## Doc claims
Each sentence the diff adds is the rule text in manage.md, or a pointer to it. I read them against the ticket Scope line by line; none says more than the Scope.

## Non-blocking notes
- agents/discovery.md Issues bullet (around lines 66-70): the paragraph wraps raggedly (`never "already` / `filed". Recommend a pipeline per` on short lines). Cosmetic only.
- commands/manage.md Backlog intake first sentence changed "no ticket covers" to "no ticket has taken up". It is harmless and keeps the word "cover" out of the paragraph.

## Coverage
Reviewed the full diff (CHANGELOG.md, agents/discovery.md, commands/manage.md, pipelines/discovery.md) and the grep hits across agents/, commands/, pipelines/, references/. No UI. Nothing I could not review.
