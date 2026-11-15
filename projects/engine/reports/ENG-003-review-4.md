# ENG-003 review 4

- Branch: eng-003-checkout-sh-task-fetch-remove, tip e8d0e4d6cd9e2729426d02f7d442b8e557506388
- Base: main 118c181. Full review after Rework 3 (previous tip e0b5570).
- Verdict: **APPROVE**

Rework 3's fix for the walk landed exactly as review 3 wrote it, and it fails closed in every mode I
tried, including modes review 3 did not try. The delta `e0b5570..e8d0e4d` changes only
`walk_checkouts` (`scripts/checkout.sh:143-144`) and the plain-dir branch of `cmd_remove` (`:463`,
`:476-477`). Nothing else changed since review 3, which found every other read before a destructive
step fail-safe.

## Blocking findings

None.

## Rework 3 fixes

| required fix | verdict | evidence |
|---|---|---|
| walk reads with `mapfile ... 2>/dev/null \| LC_ALL=C sort -z` then `wait $! \|\| die 1 "cannot list $dir"` | landed verbatim | `:143-144` |
| `found=$(walk_checkouts "$path") \|\| exit 1; [[ -z $found ]] \|\| die 2 ...`, `found` in `local` | landed verbatim | `:463`, `:476-477` |
| verification case, mutation check, lint/unit/acceptance re-run | landed, per implementer report 4 | 2 mutations each failed the case. I re-ran lint and unit. Acceptance results (27 OK) come from the implementer's report |

### Probe (scratch `probe.py` on the ENG-001 fixture; no test file or `commands.acceptance` run)

Layout: a task checkout at `p/sub/eng-1` and a file at `p/notes.txt`. Precondition: with all modes
at 755, `remove p` exits 2 in every case.

| unreadable dir and mode | exit | stderr | notes.txt | checkout `.git` |
|---|---|---|---|---|
| `p/sub` 000 | 1 | `checkout.sh: cannot list <root>/p/sub` only | kept | kept |
| `p/sub` 300 | 1 | same | kept | kept |
| `p/sub` 600 (read without search; new) | 1 | same | kept | kept |
| `p/sub` 400 (new) | 1 | same | kept | kept |
| `p/sub/eng-1` 600 (the checkout itself has no search bit; new) | 1 | `cannot list <root>/p/sub/eng-1` | kept | kept |
| `p/sub` 500 (control) | 2 | `<root>/p holds checkouts` | kept | kept |

Regression checks:
- A plain dir holding only a file and an empty subdir is removed: `removed`, exit 0.
- `remove d` with a task checkout at `d/e1` exits 2 `holds checkouts`.
- An empty `entries` array under `set -u` is safe on bash 5.2.21.
- A `die` in a nested walk exits the `$(...)` subshell, and `|| exit 1` stops before `rm -rf`.
- The recursive call takes its own `$!`, after the parent's `wait`.

## Spec gaps

None new. Carried from reviews 1 to 3: design/M1.md's `remove` table has no row for a path inside a
checkout. The script exits 2 `inside checkout <ancestor>`; the design owner should add the row.

## Acceptance criteria

At e0b5570, review 3 passed every criterion except the walk's failure path. That path now passes, as
the probe above shows. The other criteria are unchanged, because their code did not change. I judged
the criteria by reading the code and running probes. `tests/acceptance/test_checkout.py` does not
exist yet (acceptance-test writes it), so the "a test fails if" clauses stay unverified until it
lands.

| criterion | verdict |
|---|---|
| create from both base forms, `created`, no tmp, no upstream, `a/b/c` | pass |
| tmp name `.tmp-<slug>@<leaf>-`; slug with `@` exits 2 | pass |
| clone config table, no alternates, local branches, origin refs | pass |
| no `.git/worktrees`; code repo refs and config unchanged | pass |
| source order | pass |
| exit 3 with no base or an unresolved base; a repeat is unchanged | pass |
| repeat `reused`; branch switch; exit 4 when dirty | pass |
| reconcile: ff, cherry-gated reset, exit 4 with count | pass |
| dirty and untracked rules | pass |
| bare-name base fetched (forced) on every call | pass |
| origin fetch fails: `warn:`, fallback, exit 0 | pass |
| mid-create failure and the race | pass |
| `task` refusals at an existing path | pass |
| `task debug/x` inside a checkout exits 2 | pass |
| names, base equals branch, nested, missing REPO.md, no origin | pass |
| `worktreeRoot` honored, `""`, trailing comment | pass |
| `fetch` writes, order, repeat, rewritten source, HEAD and tree kept | pass |
| `fetch` exit 2, and exit 3 partway | pass |
| `remove` task, another project's scratch, absent, failed `rm` | pass |
| parent cleanup | pass |
| `remove` refusals and the walk (including the failure path) | **pass** (fixed at this tip; probe above) |
| `locate.sh` and `run.sh` from a clone | pass |
| usage errors and the stderr prefix | pass (the raw `find:` line is gone) |
| `allow.sh` rule and header; `code-repo.sh` header only | pass |
| no `gh` call, no push | pass |
| CHANGELOG; lint, unit, acceptance | pass (I ran lint and unit) |
| non-directory at the task path or an ancestor | pass |
| source checkout kinds fall through to origin | pass |
| legacy worktree as a source exits 5 before any change | pass |
| exit 5 message names both remedies | pass |
| `task <x> main` as a bare-name base | pass |
| an `origin/<y>` base is never looked up as a task branch | pass |
| No INVARIANTS.md regressions | pass |

## Invariants touched

- Merging stays gated: holds. The script makes no `gh` call and no push.
- Rules agree across agents: holds. No prompt changed. The header's exit-1 line, "git or filesystem
  failure", covers `cannot list`.
- State upgrades are never skipped: holds. No REPO.md field, template, or state format changed.
- No owner answer is lost, and Plugin paths stay portable: their paths are not touched.

## Contract, scope, checklist

- Key surfaces are unchanged, and the out-of-scope lists are respected. No open question was answered
  with an invented constant.
- The diff edits no pre-existing tests and adds no test files.
- REPO.md "Every diff": no field changed, and `## Unreleased` has the entry.
- REPO.md "Scripts": the header matches the dispatch, the exit codes are unchanged, the script stages
  nothing, and nothing depends on the login shell.

## Doc claims

None were added in the delta. The commit message says the walk "exits 1 with "cannot list <dir>" and
remove stops before deleting anything". The probe confirms this is true.

## Linter

`commands.lint` passes at the tip. shellcheck is not installed.

## Review bot

Skipped: REPO.md has no `reviewBot` block.

## Bot reconciliation

Not applicable.

## Conventions

The delta reuses the script's own `mapfile` + `wait $!` pattern (`:263-264`) and its `die` helper. No
findings.

## Non-blocking notes

Review 3's notes 1 to 4 still stand:
- A failing HEAD read exits 1 instead of 4.
- A failing task-source read falls through to origin.
- The script needs bash 5.1 or newer.
- Items carried from earlier reviews: raw git stderr, the `on_exit` rmdir, ignored files counted as
  hits, `baseBranch` not parsed, and an absolute `worktreeRoot`.

## UI inspection

Not applicable: there is no UI, and `commands.preview` is empty.

## Coverage

- Reviewed:
  - `scripts/checkout.sh` in full at the tip.
  - The delta `e0b5570..e8d0e4d`.
  - The whole-branch diff of `CHANGELOG.md`, `scripts/allow.sh`, and `scripts/code-repo.sh`.
  - The ticket, review 3, implementer report 4, REPO.md, INVARIANTS.md, spec-checklist.md, LESSONS.md
    (empty), and the fixture.
- Ran:
  - `commands.lint`: pass.
  - `commands.unit`: 67 OK, 18 skipped.
  - The fixture probe above.
- Not reviewed:
  - SIGINT or SIGTERM during a create.
  - A clone across mounts.
  - A run as root, where mode bits do not block reads.
  - The implementer's `.verify` tests, which I did not run.
