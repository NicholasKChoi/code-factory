# ENG-328 docs report

- Ticket: ENG-328
- Branch: `eng-328-document-hubfiles-criticalpaths`
- Tip: `136c4d74bd439665efe51ccef5633d09a4b95f08` (one commit on `origin/main` 334396a)
- Checkout: `/home/user/code-factory/.claude/code-factory/worktrees/eng-328-document-hubfiles-criticalpaths`

`checkout.py task` reused an existing checkout. I took no pre-call record before the call. The
own-commit check is skipped in any case: the checkout has no
`origin/eng-328-document-hubfiles-criticalpaths` ref, and its tip after the call was `origin/main`.

## Docs touched

- `docs/guide.md`: new `### Hub files and critical paths` section after the Settings table (39 lines
  added, nothing removed). The LOC estimate was 20; the example and the list forms account for the rest.

## Doc claims

| Claim | Made true by |
| --- | --- |
| "Two `REPO.md` lists name files that need their own handling." | summary of the two bullets below |
| "**`hubFiles`** names files that many tickets edit, such as a doc index or a registry." | `templates/REPO.md` `hubFiles` comment |
| "When the standalone or docs ticket stage adds `Depends on` entries for shared files, a listed file adds none, whether the other ticket's Scope names it or its PR changes it." | `scripts/ticket-deps.py` `main` (`hubs` subtracted from `scope`, the row's Scope paths, and the PR files); callers `pipelines/standalone.md` `## ticket`, `pipelines/docs.md` `## ticket`, `scripts/run-pass.py` `on_new_ticket` |
| "Conflicts in it are left to the rebase agent." | `pipelines/standalone.md` and `pipelines/docs.md` `## ticket`; `scripts/ticket-deps.py` header |
| "Only that step reads the list: it removes no `Depends on` that the ticket agent set itself, and the ticket lint's `sibling-overlap` warning ignores the list." | `git grep hubFiles`: the only code reader is `ticket-deps.py` `main`, which only appends (`add_dependency`); `agents/ticket.md` never names it; `scripts/ticket-lint.py` `sibling_overlap` takes no `REPO.md` |
| "**`criticalPaths`** names code whose change makes a ticket high risk (see *Spend where the risk is* under Delivery rules) and its PR at least medium merge risk." | `templates/REPO.md` `criticalPaths` comment; `commands/manage.md` "Risk and model choice"; `agents/tech-lead.md` "Merge risk and review focus" |
| "An entry with `symbols` applies when the change alters what a listed symbol decides, or its signature." | `templates/REPO.md` comment; `commands/manage.md` "Risk and model choice" |
| "An entry without `symbols` applies to any non-test change in the file." | `templates/REPO.md` comment; `agents/tech-lead.md` ("an entry with no `symbols` covers its whole file") |
| "For a ticket below `high` whose Scope names a listed file, `ticket-lint.py --spec` reports an error when the entry has no `symbols`, and a warning when it has them." | `scripts/ticket-lint.py` `spec_checks`, rule `critical-path` |
| YAML example | run through `read_critical_paths`: both fields parse, `symbols` read as `[tick, schedule]` |
| "Both fields accept these forms, for paths without spaces:" | `scripts/ticket-lint.py` `QUOTED`, `LIST_ITEM`, `BLOCK_ENTRY` (no whitespace in an item) |
| "a one-line flat list of paths, bare or quoted, which carries no symbols;" | `read_critical_paths` (`ONE_LINE_LIST`; returns `[]` symbols per item) |
| "a block list of indented entries, each a bare path or `- path:`. An entry can take a one-line `symbols:` list, and other keys such as `why:` are ignored;" | `read_critical_paths` (`BLOCK_ENTRY`, `not indent` rejected, `symbols:` regex, `other_key`) |
| "an empty list: `[]`, an empty quoted string, or nothing after the key." | `read_critical_paths`; all four spellings returned `[]` when run |
| "The scripts reject any other form with an error that names the field, instead of reading it as empty." | `read_critical_paths` `reject`; run: a scalar, `[a b]`, `[a.py,]`, and an unindented `- a.py` were rejected naming `hubFiles` |
| "For `hubFiles`, the dependency step (`ticket-deps.py`) fails and leaves the ticket unchanged." | `scripts/ticket-deps.py` `main` (`ValueError` returns 1 before any write) |
| "For `criticalPaths`, the ticket lint's `--spec` run exits without linting." | `scripts/ticket-lint.py` `main` (returns 2 before the lint loop, only when `spec`) |
| "Neither script expands a glob." | `ticket-deps.py` `main` (set intersection and difference); `ticket-lint.py` `spec_checks` (`cp in paths`) |
| "Each compares a listed path with the path a ticket or PR names as an exact string, so list each file on its own, by its path from the repo root." | same, plus `scope_paths`; PR file paths are repo-root relative (`ghapi.list_files`) |

## Removed claims

None.

## CONTEXT.md Design docs rows

None to add or change.

## Checks

- Lint: `commands.lint` not run; it checks no Markdown docs.
- Codegen: none configured.
- Links: the one added link, `#delivery-rules`, matches the `### Delivery rules` heading.
- `git diff --check`: clean.

## Out-of-scope findings

- `templates/REPO.md`, `criticalPaths` comment: "No `symbols` (or a bare glob string) means any
  non-test change in the file" offers a glob entry, but `scripts/ticket-lint.py` `spec_checks`
  compares entries as exact strings, so the `critical-path` lint never matches one.

## Verdict
verdict: needs_review
tip: 136c4d74bd439665efe51ccef5633d09a4b95f08
