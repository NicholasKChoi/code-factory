# ENG-328 review report

- Branch: `eng-328-document-hubfiles-criticalpaths`, tip `136c4d74bd439665efe51ccef5633d09a4b95f08`
- Diff: `origin/main...HEAD`, one file, `docs/guide.md` (+39, nothing removed)
- Type Docs, Risk standard, first review (not delta)

## Blocking findings

None.

## Acceptance criteria

1. **pass** - `hubFiles` limited to the dependency step. `ticket-deps.py` `main` subtracts `hubs` from
   the ticket's Scope, the other row's Scope paths, and the PR files, and only ever appends to
   `Depends on` (`add_dependency`). Its callers are `pipelines/standalone.md` and `pipelines/docs.md`
   `## ticket`, and `run-pass.py` `on_new_ticket` for those same new tickets. `sibling_overlap` in
   `ticket-lint.py` reads no REPO.md. The guide states both limits.
2. **pass** - `criticalPaths` meaning, and entries with and without `symbols`, agree with the
   `templates/REPO.md` comment, `commands/manage.md` "Risk and model choice", and `agents/tech-lead.md`
   "Merge risk and review focus". The error/warning split matches `spec_checks` rule `critical-path`.
3. **pass** - every list form named was run through `read_critical_paths` at the tip with a probe
   script. The guide's YAML example parses for both fields with the expected symbols. Flat, block,
   `[]`, empty quoted, and empty-after-key forms are accepted. A scalar, a multi-line `[`, an unindented
   `-`, a multi-line `symbols:`, an inline map, `null`, `~`, and a path with a space are each rejected
   with a message naming the field. `ticket-deps.py` returns 1 before any write; `ticket-lint.py`
   `main` returns 2 before linting any ticket, only with `--spec`.
4. **pass** - the guide says neither script expands a glob and that comparison is by exact string;
   `spec_checks` uses `cp in paths` and `ticket-deps.py` uses set operations.
5. **pass** - `git diff --stat` lists only `docs/guide.md`.
6. **pass** - see Invariants.

## Invariants

- Rules agree across agents: holds; the new text agrees with the prompts and template that state the
  same rules, apart from the existing template wording under Non-blocking notes.
- State upgrades are never skipped: holds; no field, format, or layout changes.
- Merging stays gated; Plugin paths stay portable: hold; no agent, command, pipeline, or script changes.
- No owner answer is lost: not touched.

Spec checklist: the unscoped items (names, out of scope, open questions, naming) pass; the scoped ones
do not match the diff's path.

## Doc claims

Every row of the docs report's Doc claims list was read against the code it cites and is true. The list
leaves out no sentence of the diff. The `#delivery-rules` link resolves to `### Delivery rules`, which
holds the "Spend where the risk is" rule.

## Linter

`commands.lint`, run in the scratch checkout, passed. `shellcheck` is not installed here and was skipped
by the command, as REPO.md Tooling gaps describes; the diff has no shell file.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- `docs/guide.md` list forms: a bare path that starts with `[` or `{` is rejected and must be quoted
  (`BLOCK_ENTRY`, `LIST_ITEM`). The guide does not say so. The error is loud and names the line, so
  this is a rare inconvenience and not a wrong result.
- Outside the diff: the `templates/REPO.md` `criticalPaths` comment says "or a bare glob string", but the
  `critical-path` lint compares exact strings, so it never matches a glob entry. The ticket puts
  template changes out of scope; the docs report raised this too.

## Coverage

- Reviewed: the whole diff, `scripts/ticket-deps.py`, the relevant parts of `scripts/ticket-lint.py`
  and `scripts/run-pass.py`, `templates/REPO.md`, and the cited sections of `commands/manage.md`,
  `commands/init.md`, `agents/tech-lead.md`, `pipelines/standalone.md`, and `pipelines/docs.md`.
- REPO.md Review checklist: Every diff steps applied; no path-scoped section matches `docs/guide.md`.
- The diff has no tests, so there is no mutation record to check and `mutation-items.py` was not run.
- UI inspection: not applicable (`commands.preview` is empty and no UI changes).
- No REVIEW.md exists at the repo root.

## Verdict
verdict: APPROVE
tip: 136c4d74bd439665efe51ccef5633d09a4b95f08
