# ENG-106: Run spec-gate on standard tickets again

- **Type**: Chore
- **Component**: commands
- **Milestone**: none
- **Priority**: medium
- **Risk**: low
- **Invariants**: Rules agree across agents
- **Unverified assumptions**: none
- **LOC estimate**: 0 (prompt prose and one CHANGELOG entry; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: GitHub issue #150

## Context

cfb8965 limited spec-gate to `high` tickets and let a `low` or `standard` ticket pass on its ticket agent's
self-check plus a clean `ticket-lint.py --spec`. Issue #150 reports that in one consuming project's M11
(three days), spec-gate bounced 8 of 14 `standard` tickets on gaps no lint can see (a test type that cannot
observe the rendered output, a unit test the runner cannot execute, a circular design argument, a shared
CSS class whose change breaks other tests, an undefined rule, docs and design conflicts). At `standard`,
review and tech-lead run on opus, so each such gap reaching the implementer costs a review round, against
a spec-gate run at a fraction of that. This ticket reverses that part of cfb8965: spec-gate runs on
`standard` and `high`, and only `low` keeps the lint-only spec check. This reverses a recent deliberate
decision, but the issue is the maintainer's own, with measured evidence and a stated edit, so no owner
confirmation is asked. Prompt prose and CHANGELOG only; no script changes. (The discovery report named in
the backlog item, `discovery/standalone-2026-11-18-9.md`, is not in the project dir; the issue body was
read instead.)

## Scope

Change every statement that spec-gate runs only on `high` tickets so it says `standard` and `high`, and
that the lint-only check covers `low` only. Places found by grep at `origin/main`:

- `commands/manage.md`: the Gate order table row for `draft` and re-specced `needs_spec` (the spec check
  cell); the **Spec check** paragraph below the table (which tickets spec-gate runs on, and which pass on
  lint alone); the Risk and model choice sentence that says spec-gate checks `high` ones; the Lean section
  bullet "Gates on a low row" (lint spec check) and any lean sentence that assumes a `standard` ticket
  skips spec-gate; the Re-spec route sentences that say "the spec check (Gate order)" stay valid but are
  re-read for any `high`-only assumption.
- `agents/spec-gate.md`: the front-matter `description` ("Use on every high-risk draft ticket...").
  Check item 16 stays `high` only.
- `agents/ticket.md`: the Lint section (`A low or standard ticket gets no spec-gate run; you are its spec
  check ...`, and `A high ticket skips this`): the self-check of items 1 to 15 applies to `low` only; a
  `standard` or `high` ticket skips it and spec-gate runs on it.
- `CHANGELOG.md` `## Unreleased`: add an entry for the reversal, and reword or supplement the existing
  entry that says "Spec-gate runs only on `high` tickets" so the two do not contradict.
- Re-grep `commands/`, `agents/`, `pipelines/`, `references/`, `templates/`, `README.md`, and `scripts/`
  comments for any other statement or code path that assumes spec-gate never runs on `standard` (examples
  to inspect: `pipelines/standalone.md`, `pipelines/docs.md`, `scripts/next.sh` re-spec-awaiting-spec-gate
  logic, `README.md` gate list). Fix each statement that is now untrue; `scripts/next.sh` and the other
  scripts are expected to need no change because they key on report files, not risk; confirm that by
  reading.
- The manager's logging line for a lint-only pass applies to `low` only.

**Out of scope:** changing `ticket-lint.py` or its checks; spec-gate's checklist items; the `low` path;
re-measuring the effect (the issue asks the next retro to do that: implementer `needs_spec`, review
NEEDS_SPEC, and review findings on Scope gaps per tier).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] After the change, no statement in `commands/`, `agents/`, `pipelines/`, `references/`, `templates/`,
      or `README.md` says spec-gate runs only on `high` tickets or that a `standard` ticket gets no
      spec-gate run; each says spec-gate runs on `standard` and `high` and the lint-only spec check is for
      `low`.
- [ ] The Gate order spec-check row, the Spec check paragraph, the Risk and model choice sentence, and the
      Lean section agree with each other on which tiers get spec-gate and which get lint only.
- [ ] `agents/spec-gate.md`'s `description` and `agents/ticket.md`'s Lint section agree with `manage.md` on
      the tiers; item 16 remains `high` only.
- [ ] `CHANGELOG.md` `## Unreleased` states that spec-gate runs on `standard` and `high` tickets and that
      this reverses the earlier `high`-only entry, and the older entry no longer contradicts it.
- [ ] Chore: no script, test assertion, or behavior of `ticket-lint.py` changes; pre-existing tests keep
      their assertions, and `commands.unit`, `commands.lint`, and `commands.acceptance` still pass. No new
      test asserts prompt wording.
- [ ] No INVARIANTS.md regressions

## Open questions

none
