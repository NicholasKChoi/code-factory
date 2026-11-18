# ENG-091 spec gate (report 2)

Read at origin/main: commands/manage.md (Auto-merge, ~1258-1300; Commits, 386), agents/tech-lead.md (step 4-5, PR body rules), references/common.md (Shipped-artifact hygiene), INVARIANTS.md, REPO.md.

**Verdict: NEEDS_SPEC**

## Gaps

1. **Open question Q104 (owner)** - Open questions - the ticket keeps ticket ids out of the body by default, and Q104 asks whether `Source:` may carry the id. The ticket works under the default, so this does not block the main path. It is still open and owned by the owner. Fix: owner answers Q104. Until then the default in the ticket stands. When answered, remove it from Open questions.

2. **Subject `(#<n>)` contradicts existing rules (owner)** - Scope, Acceptance criteria 1 and 5 - references/common.md says "Never put a PR number like `#123` in a commit message; GitHub back-links it into that PR's timeline", and manage.md line 386 says the same for state commits. The ticket adds `(#<n>)` to every squash subject. The ticket does not say whether common.md gets an exception, whether the rule is narrowed to PR numbers other than the PR being merged, or whether the suffix is dropped. The grep item says "keep consistent" but cannot decide which rule wins. An implementer would guess. Fix: the owner decides one of (a) keep `(#<n>)` and edit the common.md bullet to carve out the merge subject, or (b) drop `(#<n>)`. Then say so in Scope and in criterion 5.

3. **`Source:` line contradicts the body-file criteria** - Scope bullet 2, criteria 1 and 5 - the scenario's `Source` is `GitHub issue #86`, and the body file must contain "no PR number other than the subject's" and "not `Fixes #86`". Copying `GitHub issue #86` into `Source:` puts a bare `#86` in the commit body. GitHub back-links that exactly as the hygiene rule fears, and it is the issue reference the ticket says never goes in a commit message. Real sources also carry ticket ids and file paths (this ticket's own Source names `.claude/code-factory/discovery/...`). "With no ticket ids and no PR numbers" gives no transformation: strip the id, omit the line, or rewrite. Fix: define the rule. For example, "`Source:` states the origin kind without ids or numbers (`GitHub issue`, `discovery report`, `retro`), and the line is omitted when the Source has no kind that survives". Change the scenario so its expected body contains exactly that line.

4. **Update-task title is left open** - Scope bullet 1 - "state whether the title is rewritten on update when the type changes" hands a behavior decision to the implementer. tech-lead step 5 only PATCHes `body`, so rewriting the title needs `-F title=...` added to that call, or no rewrite. Fix: decide. Suggested: an update rewrites the title with the body, because the body is regenerated whole (add `-F title=` in step 5), and add a criterion saying so. Or state that the title is set only at `gh pr create`.

5. **Criterion 1 hard-codes its numbers and reads like a hand-simulated example** - criterion 1 - it quotes `gh pr merge 12 --squash ...` as "the base prose", but the base prose has the placeholders `<n>` and `<method>`. Scenario values (12, `chore: trim drive log`) are fine as inputs. The criterion should state the rule ("subject is the PR title read at merge time plus ` (#<n>)`; body file holds ...") so a reviewer confirms behavior and not the exact sample. Also it requires the implementer's report to carry the quotes. Fix: restate as the rule, keep the scenario as an example.

6. **`Pipeline:` line has no source** - Scope bullet 2 - "milestone, standalone, or docs" is named, but the ticket does not say how the manager decides it (graph row's Milestone/Type? the project's pipeline?). A docs PR may also be Milestone `none`. Fix: name the source field, for example the TASK-GRAPH row's pipeline column, or the ticket's Milestone (`none` gives standalone, a Docs-type ticket gives docs).

7. **Body-file location and mixed-ticket handling unspecified** - Scope bullet 2 - the ticket says "say where the body file lives" but does not give a rule. Under Shell commands in common.md, Write the file with the Write tool in the scratchpad or `$FACTORY_DIR`. Deleting after the call needs an `rm` of one named file only. Fix: name the path (for example `$PROJECT_DIR/tmp/merge-<n>.md`, or the scratchpad), and say a PR with several tickets takes the highest-priority `Source` or lists each. Same for "Summary lines": say how the manager picks the "one or two lines" (first two non-issue lines of `## Summary`).

8. **Criterion 6 (grep) and the `Merge risk:` line** - criterion 6 is a doc-wording check, which is fine. `Merge risk:` in the squash body repeats a factory process term the hygiene rule discourages ("process history"). Not blocking, but confirm it is wanted.

## Checks that passed
- Grounded scope: manage.md Auto-merge and tech-lead step 4 exist at base; the merge line is as the ticket quotes (`gh pr merge <n> --<method> --match-head-commit <pin>`, `--admin` when `admin` is true).
- Invariants named match (Rules agree across agents; Merging stays gated). No contradiction beyond gap 2.
- Dependencies: none. Size: about 30 LOC of prose. On merge `none`: correct. No migration needed (no REPO.md field change).
- Risk `standard`: acceptable. The change adds arguments to the existing merge call and does not change who merges or when. No criticalPaths entry applies. Borderline for the "behavior an invariant guards" trigger; if the owner reads Merging stays gated as covering the merge command, it becomes `high`, and then a code-level test would be needed for Review focus (none is possible in prose-only form).
- Diagrams: none needed. Input validation: not applicable. No throwaway work (no overlapping open ticket checked in TASK-GRAPH beyond the grep).
- Unverified assumptions: lists `--subject`/`--body-file` flags with `--squash`/`--merge`/`--rebase` and `--match-head-commit`/`--admin`. Also unlisted: `--subject` and `--body-file` combine with `--body-file`'s own co-author trailer handling, which is minor.

## Notes
- The default `gh pr merge --squash` subject already ends in ` (#<n>)`, so gap 2 touches what GitHub does anyway; the owner may want to simply narrow the common.md rule.
- Criterion 2/3 are checkable by reading prose; fine for a prose-only ticket.
