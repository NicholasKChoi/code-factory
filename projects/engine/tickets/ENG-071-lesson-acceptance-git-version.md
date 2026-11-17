# ENG-071: Append the git-version acceptance-test lesson to LESSONS.md

- **Type**: Docs
- **Component**: templates
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one LESSONS.md entry of about six lines; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item tagged (docs), from `projects/engine/retros/retro-2026-11-16.md` pattern 7

## Context

Two acceptance tests (ENG-005 Rework 2, ENG-050 Rework 2) each passed locally on git 2.43 and failed on the CI runner, because they rested on git behavior that differs by version. Each cost a rework round. The retro proposed a LESSONS.md entry so every acceptance-test author applies the rule.

**State-dir edit.** `LESSONS.md` lives in the state dir (`$FACTORY_DIR/LESSONS.md`), not the code repo. The change has no code-repo diff, so there is no branch or PR; the manager may apply it directly. Same file and format as the siblings ENG-069 and ENG-070, which also append one entry each; all three are append-only.

## Scope

- Append one entry to `$FACTORY_DIR/LESSONS.md`, after the existing entries (including any ENG-069 or ENG-070 entry already there), in the file's header format (rule, `Why:`, `Paths:`, `Retire when:`). Use the retro's proposal text (retro-2026-11-16.md, pattern 7, "Proposal (repo)") as the content:
  - Rule: an acceptance test does not rest on git behavior that varies by version (auto-gc and maintenance thresholds, which refs a fetch or clone creates, default branch name, advice or error wording). Force the condition with config the test sets, or observe our own command (exit code, a trace2 event, the refs it is told to write), and assert the control condition before the case.
  - Why: ENG-005 Rework 2 and ENG-050 Rework 2 each passed locally on git 2.43 and failed on the CI runner.
  - Paths: `tests/acceptance/**`.
  - Retire when: CI and the sandbox run the same git version, or CI also runs the suite on git 2.43.
- Append only this entry. Sibling items edit the same file and are ticketed separately; leave their entries and every existing entry untouched.

**Out of scope:** any other LESSONS.md entry, code, tests, templates, or the spec-checklist.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `$FACTORY_DIR/LESSONS.md` has one new entry, appended after the existing entries, whose rule says an acceptance test does not rest on version-varying git behavior, to force the condition with test-set config or observe our own command, and to assert the control condition before the case.
- [ ] The entry carries `Why:` naming ENG-005 Rework 2 and ENG-050 Rework 2, `Paths:` with `tests/acceptance/**`, and `Retire when:` naming equal git versions in CI and the sandbox or CI also running git 2.43, matching the header format of the existing entries.
- [ ] All pre-existing entries are byte-identical to before the edit.
- [ ] No INVARIANTS.md regressions

## Open questions

none
