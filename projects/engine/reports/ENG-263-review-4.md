# ENG-263 review

- Ticket: ENG-263 (Docs). Branch: eng-263-guide-load-budget-caps. Tip reviewed: bb1619872b04cc0b5cd5cb6d64220627838222de. Base: origin/main.
- Full review (first review of this ticket; no delta tip passed).
- Diff: one commit, `docs/guide.md` only (+22/-12, `### Load budget`).

## Blocking findings

- docs/guide.md:491 - contract (text) - "Each cap is a round figure about 10% above its file's (or sum's) size when it was set" is false for the two sum caps. At the commit that set the caps (28531e01), and unchanged at the tip, the whole prompt is 122374 bytes against `TOTAL_LIMIT` 125000 (about 2% headroom) and the drive pass (manage.md + drive.md + prs.md + intake.md) is 95454 bytes against `DRIVE_PASS_LIMIT` 100000 (about 5%). The test's header comment gives the 10% figure only for the per-file caps. The two sum caps each have their own comment and no percentage. Why it matters: a reader who trusts the guide expects about 12 KB of headroom on the whole prompt when it has about 2.6 KB, so moving text into the core or a reference file can fail `TOTAL_LIMIT` without warning. Ticket scope item 3's parenthetical asked for the 10% rule on every cap, but criterion 2 only needs the set/lower/raise rules to apply to every cap, and the replacement below still meets it. Direction: replace the sentence "Each cap is a round figure about 10% above its file's (or sum's) size when it was set, not the exact size, so ordinary edits fit under it." with exactly:
  "Each cap is a round figure above its file's or sum's size when it was set, not the exact size, so ordinary edits fit under it: about 10% above for a file cap, and less for `TOTAL_LIMIT` and `DRIVE_PASS_LIMIT`."
  Facts the replacement must keep: each cap is a round figure; above the file's or sum's size when it was set; not the exact size; ordinary edits fit under it; a file cap is about 10% above. The fact it drops is the 10% figure for the sum caps, which is the defect.

## Acceptance criteria

1. pass: the section names `MANAGE_LIMIT` (commands/manage.md), `REFERENCE_LIMITS` (each references/manage/ file), `TOTAL_LIMIT` (manage.md plus every reference file) and `DRIVE_PASS_LIMIT` (manage.md plus `DRIVE_PASS` files). Each matches `tests/acceptance/test_load_budget.py` (constants at lines 12-26; `test_the_whole_manager_prompt_is_within_its_limit` and `test_a_drive_pass_load_is_within_its_limit` sum exactly those files). "caps sizes in bytes" matches `size()` and `budget_failure()`, which read in `rb` mode.
2. pass, with the blocking finding above: "A new reference file needs its own entry" matches `test_every_reference_file_has_its_own_cap`. The set, lower, and raise rules ("round figure ... when it was set", "lowering it after a substantial shrink to a round figure that again leaves headroom", "Raising any cap is an owner decision") follow the test's header comment and PROJECT.md Decisions 2026-12-21, and they apply to every cap. The 10% figure is wrong for the sum caps (finding above).
3. pass: the section's only digits are "10%", a percentage rather than a byte count or cap value.
4. pass: `git grep -n -i 'MANAGE_LIMIT\|load budget\|load_budget\|REFERENCE_LIMITS\|TOTAL_LIMIT'` over docs/, README.md, agents/, commands/, pipelines/, references/ finds only this section. No other doc under docs/ or README.md says only manage.md is capped.
5. pass: no INVARIANTS.md regressions (below).

## Invariants touched

The diff touches no path any invariant guards (docs/ only). I checked the three invariants the ticket lists anyway:
- Rules agree across agents: holds. No agent, command, pipeline, or reference states the load-budget rules (grep above). The guide's "raised only by an owner decision" matches PROJECT.md Decisions and the test header.
- Merging stays gated: holds; no prompt or script change.
- Plugin paths stay portable: holds; no command or agent change.

## Contract, scope, type checks

- Docs type: the diff changes only `docs/guide.md`; no code change.
- I read every changed sentence against the tip:
  - "read on demand (`commands/manage.md` Reference files)": manage.md:19 `## Reference files` holds the on-demand table.
  - "the heaviest pass has its own sum" and "the heaviest single pass": the test comment at line 24.
  - "one entry per file": the set-equality test.
  - "so moving text between files must not grow the whole": the comment at line 22.
  - "lowering it after a substantial shrink": the header comment.
  - The trimming paragraph's "a capped file": ticket scope item 4.
  - Only line 491 is false (finding above).
- Docs report Doc claims: each claim checks out against its cited source, except the "(or sum's)" extension, which the code contradicts.
- Out of scope: the test file, manage.md, and reference files are untouched.
- Open questions: none in the ticket or PROJECT.md. The diff invents no constant.
- spec-checklist: Contracts, Scope, and Naming have no `Paths:` and pass (no surface names change). Engine invariants items have `Paths:` the diff does not touch.
- Tests and mutation record: the diff adds or edits no test, and there is no implementer report (docs agent), so there are no items for `mutation-items.sh` and I did not run it.

## Lint

I ran `commands.lint` in the scratch, and it passed: bash -n, py_compile, shellcheck with no output, test_allow_coverage (19 OK), test_load_budget (8 OK), migration-check. No findings.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Conventions

The section keeps the guide's style: backticked paths and constants, and a short bullet list like other guide sections. No LESSONS.md entry's `Paths:` matches docs/. The style sources (CLAUDE.md, common.md) raise nothing for this prose.

## Non-blocking notes

- The per-file "about 10%" comes from the test header comment, but the real per-file headroom at setting ranges from about 7% (manage.md, 51522 to 55000) to about 21% (merge.md, 4133 to 5000). The guide mirrors the test's own comment, so this is not a guide defect. Tightening the header comment would be test-file work, which this ticket puts out of scope.
- The trimming paragraph covers "a capped file" going over, not a sum (`TOTAL_LIMIT`, `DRIVE_PASS_LIMIT`). Its last sentence ("move or split the content ... instead of raising the limit") does not help a `TOTAL_LIMIT` overrun, since moving text does not shrink the whole. The ticket's scope item 4 asked only for "any capped file", so this is a note.
- "Only a split or trim ticket changes a constant" next to "Raising any cap is an owner decision" carries the old text's slight tension (an owner-approved raise is neither). The previous MANAGE_LIMIT wording had the same pairing.

## Coverage

- Reviewed: docs/guide.md (the whole Load budget section and its context); tests/acceptance/test_load_budget.py; commands/manage.md Reference files; references/manage/ file sizes at the tip and at 28531e01.
- Review checklist: I applied Every diff (no REPO.md field change, no plugin path, and no cross-agent rule restated elsewhere). The Engine prompts, Scripts, Bot, Hook, and Shared code sections have `Paths:` the diff does not touch.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.
- LSP: not used (prose only).

## Required fixes

- [ ] docs/guide.md:491 - (text) Replace "Each cap is a round figure about 10% above its file's (or sum's) size when it was set, not the exact size, so ordinary edits fit under it." with exactly: "Each cap is a round figure above its file's or sum's size when it was set, not the exact size, so ordinary edits fit under it: about 10% above for a file cap, and less for `TOTAL_LIMIT` and `DRIVE_PASS_LIMIT`."

## Verdict
verdict: REQUEST_CHANGES
tip: bb1619872b04cc0b5cd5cb6d64220627838222de
text-only: yes
