# ENG-070: Append the CHANGELOG-reread lesson to LESSONS.md

- **Type**: Docs
- **Component**: templates
- **Milestone**: none
- **Priority**: standard
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 0 (one LESSONS.md entry of about six lines; no code)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item tagged (docs), from `projects/engine/retros/retro-2026-11-16.md` pattern 6

## Context

A branch's `CHANGELOG.md` `## Unreleased` entry was written in an earlier pass and went stale when a rework changed the rule, or claimed more than the diff did on the first pass. Each cost a review round and a text rework. The retro proposed a LESSONS.md entry so every implementer rereads the whole entry against the whole branch diff on every pass.

**State-dir edit.** `LESSONS.md` lives in the state dir (`$FACTORY_DIR/LESSONS.md`), not the code repo. The change has no code-repo diff, so there is no branch or PR; the manager may apply it directly. Same file and format as the sibling ENG-069, which also appends one entry and is append-only.

## Scope

- Append one entry to `$FACTORY_DIR/LESSONS.md`, after the existing entries (including any ENG-069 or git-version entry already there), in the file's header format (rule, `Why:`, `Paths:`, `Retire when:`). Use the retro's proposal text (retro-2026-11-16.md, pattern 6, "Proposal (repo)") as the content:
  - Rule: on every pass, rework and text rework included, reread the branch's whole `CHANGELOG.md` `## Unreleased` entry against the whole branch diff, not only this pass's change, and correct any clause the branch no longer does or does not state.
  - Why: ENG-030 Rework 2, ENG-049 Rework 2, ENG-054 Rework 2 (entry stale after a rework changed the rule); ENG-032 Rework 1, ENG-042 Rework 1 (entry claimed more than the diff).
  - Paths: `CHANGELOG.md`.
  - Retire when: the CHANGELOG is generated from per-change fragment files or PR titles.
- Append only this entry. Sibling items edit the same file and are ticketed separately; leave their entries and every existing entry untouched.

**Out of scope:** any other LESSONS.md entry, code, templates, agent prompts (`agents/implementer.md` Doc claims), or the spec-checklist.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `$FACTORY_DIR/LESSONS.md` has one new entry, appended after the existing entries, whose rule says to reread the whole `## Unreleased` entry against the whole branch diff on every pass including rework and text rework, and to correct clauses the branch no longer does or does not state.
- [ ] The entry carries `Why:` naming the five evidence ticket passes, `Paths:` with `CHANGELOG.md`, and `Retire when:` naming generation from fragment files or PR titles, matching the header format of the existing entries.
- [ ] All pre-existing entries are byte-identical to before the edit.
- [ ] No INVARIANTS.md regressions

## Open questions

none
