# ENG-004 review 1

- Branch: eng-004-checkout-sh-scratch-and-clean, tip e2f8056da62bde178fe813773954ba81a286155b
- Base: origin/main 6420584 (merge-base equals origin/main)
- Diff: scripts/checkout.sh (+183/-18), CHANGELOG.md (+6)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

The ticket assigns every `test_checkout.py` row to acceptance-test, so the diff adds no tests. I judged
each criterion against the code and checked the order-sensitive and parse-sensitive ones with a
throwaway driver on `tests/acceptance/fixture.py`. The driver ran the script only; it was not a test
file or `commands.acceptance`.

| criterion | verdict | evidence |
|---|---|---|
| scratch creates a detached checkout at `<ref>`, prints `created <path> <sha>`, no `.tmp-*`; ref forms origin/x, listed branch, SHA only on a listed branch | pass | `cmd_scratch` / `resolve_ref` (checkout.sh:550-577). Probe: a SHA that exists only in a task checkout, with that branch listed, gives exit 0 and `created` at that SHA |
| scratch config: scratch tag, project, repo, origin URL, full refspec; no alternates; no local-only origin refs; task has no project | pass | reuses `clone_into_tmp` (226-243), then `config code-factory.checkout scratch` and `code-factory.project "$slug"` (574-575). `cmd_task` is unchanged |
| (respec 3) listed branch is at the source sha (task-tagged clone, else origin); a rewritten branch is picked up; HEAD detached | pass | `branch_source` + `fetch_branch` with `+` refspec (249-273). HEAD is set by `update-ref --no-deref` (572). Probe: `refs/heads/eng-a` in the scratch equals the task checkout's new commit |
| (respec 3) a scratch clone, untagged clone, plain dir, file, or symlink at `<root>/<branch>` falls through to origin; exit 3 when origin is missing too | pass | `branch_source` takes the checkout only when `kind_of == task` and no ancestor is blocked; otherwise origin; otherwise `die 3` (567) |
| (respec 3) a legacy worktree at a listed branch path exits 5 before any change, for every listed branch, before the leftover at `<name>` is judged | pass | the `check_source_not_legacy` loop (564) runs before `clear_scratch_path` (565) and `make_tmp`. The message comes from `die_legacy` |
| scratch is never reused; a plain-dir leftover and an own-project scratch leftover are replaced | pass | `clear_scratch_path` (518-533): `scratch` with this slug, and `plain` that passes `refuse_holding_checkouts`, both reach `remove_path`. A new clone is always made |
| (respec 1) refusals before any change: plain dir holding checkouts (exit 2 `holds checkouts`, any depth), task, untagged, other project, file, symlink (2), legacy (5) | pass | `clear_scratch_path` cases. The walk is unbounded (`walk_checkouts`) |
| unresolved `<ref>` or listed branch exits 3 with no dir and no tmp left, even with a removable leftover; branches are fetched before `<ref>` resolves | pass | `die 3` (567, 570). The `on_exit` trap removes tmp. Resolution comes after the branch loop |
| (respec 1) names, `@` slug for scratch and clean, arg counts exit 2 with prefix | pass | `valid_scratch_name` (561), `load_context` slug check (91), `(( $# >= 3 ))` / `(( $# == 1 ))` -> `usage` -> `die 2` with the `checkout.sh: ` prefix |
| (respec 1) a mid-scratch failure removes tmp, exits 1, leaves no target; tmp is `.tmp-<slug>@<name>-`; a failed origin fetch warns and falls back | pass | the ERR trap exits 1 and `on_exit` removes `$tmp`. `make_tmp "$name"`. `fetch_origin "$tmp" yes` |
| (respec 2) writes only under `<root>`; no gh or push | pass | `git clone` reads the code repo, and every write goes to `-C "$tmp"` or a path under `<root>`. The diff has no `gh` or `push` |
| clean removes own-project scratch and silently leaves another's | pass | `judge_checkout` scratch case (623) |
| (respec 1) tmp owner rule by name (`eng` / `eng-x`), no-`@` untouched, no config read | pass | 643-646: `${name%%@*} == "$slug"`. Probe: own tmp removed, `.tmp-zzz@...` (sorted last, so the loop's final `&&` is false) kept, exit 0, and the walk still ran |
| task-checkout judging: debug, live row, no graph row; empty-branch row; path not HEAD | pass | `judge_checkout` follows the design table order (620-634). `read_rows` (581-606) splits with parameter expansion so empty cells keep their place. Probe: an empty-branch row with status `in_progress` plus a checkout at `<root>/in_progress` gives `kept (no graph row)`. The branch comes from `${path#"$root"/}` |
| (respec 1) unbounded walk, no descent into checkouts, plain dirs never printed, parent cleanup | pass | `walk_checkouts` unchanged. `remove_path` calls `cleanup_parents` |
| retired or archived rows removed; a live row in another project wins; an archive row's status is ignored | pass | `read_rows` globs `projects/*/` and treats ARCHIVE.md rows as always retired. The `live` check comes before `retired` |
| (respec 2) a failing graph read exits 1 before any removal | pass | `read_rows` runs first and `die 1 "cannot read rows of $f"` names the file. The tmp and walk steps come after it |
| (respec 1) untagged clone: `kept (no checkout tag)`, never removed | pass | `*)` case. `kind_of` maps no tag, an unknown tag, a scratch with no project, and a symlinked `.git` to `untagged` |
| legacy `kept (legacy worktree)`; remove failed -> kept, continue, exit 0; nothing / no root -> silent exit 0; closed reason list | pass | 622, `clean_remove`, 641. Every `kept` printf uses one of the six reasons |
| idempotent | pass | Probe: the second run printed only the same `kept` line |
| existing behavior unchanged; header and CHANGELOG; lint, unit, acceptance pass | pass (lint run by me; unit and acceptance per implementer report) | Only refactors in `task`/`fetch`/`remove`: `refuse_holding_checkouts` and `remove_path` match the old inline code, and `remove_path` adds a `! -L` check that `cmd_remove` cannot reach because it refuses links first. No test edited (`git diff --stat -- tests` is empty). The unknown-subcommand case uses `bogus` (test_checkout.py:516). The header does not name `convert` as implemented |
| No INVARIANTS.md regressions | pass | see below |

## Invariants touched

- Merging stays gated (`scripts/**`): holds. checkout.sh has no `gh` call and no push.
- Rules agree across agents: holds. `git grep checkout.sh` over agents, commands, pipelines,
  references, and docs finds nothing yet, since the prompt ticket owns those. The header, usage text,
  and design Contracts agree on signatures, stdout lines, exit codes, and the six-reason list.
- State upgrades are never skipped: not touched (no template, migration, or state-format change).

## Lint

`commands.lint`: pass (rc 0). No shellcheck in the sandbox.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

1. scripts/checkout.sh:557-559 (`resolve_ref` falls through to `sha_of "$ck" "$ref"`). The clone copies
   the code repo's whole object store, so a SHA that exists only on a local branch of the code repo
   resolves too. The probe got exit 0, not 3. `HEAD` also resolves, to the code repo's checked-out
   commit. The header's parenthetical "(a SHA reachable from a listed branch or origin)" is narrower
   than "any other commit the new clone resolves". It reads as a gloss, not a promise, and no caller
   in the names table passes such a ref, so it is not blocking. To tighten it, change
   "(a SHA reachable from a listed branch or origin)" to "(meant for a SHA reachable from a listed
   branch or origin; objects copied from the code repo also resolve)", or check the result with
   `merge-base --is-ancestor` against the listed heads and `refs/remotes/origin/*`.
2. scripts/checkout.sh:562: an empty `<ref>` or one that starts with `-` exits 2 (`bad ref`). Neither
   the design (which gives 3 for an unresolved ref) nor the header's exit-2 list names this case. It
   is a sensible guard against option injection. Consider adding "a bad <ref>" to the header's exit-2
   list.
3. As the implementer noted, `clean` inherits `load_context`'s origin requirement, so it exits 1 in a
   code repo with no origin even though it needs none. This matches the design's general
   no-origin-means-exit-1 rule.

## Coverage

- Reviewed: the full diff, all of scripts/checkout.sh (the helpers the new code calls), scripts/graph.sh
  `list` output, CHANGELOG entry, ticket, design/M1.md Contracts and Behavior rules (scratch, fetch,
  remove, clean), implementer report, test_checkout.py for pre-existing usage-case names.
- Probe: one throwaway driver on fixture.py (deleted with the review worktree). It covered the clean
  tmp-loop tail with another slug's dir sorted last, the empty-branch-row parse, a SHA reachable only
  from a listed task branch, a SHA only on a code-repo local branch, `HEAD`, a `-x` ref, idempotent
  clean, and retired-row removal.
- Review checklist, Scripts: the usage header matches the arg parsing. Every git call targets `$tmp`,
  a path under `<root>`, or reads `$code`. No PATH or environment reliance beyond the existing
  script. No staging. Every diff: no REPO.md field change, CHANGELOG entry present, and no prompt
  restates these rules yet.
- UI inspection: not applicable (no UI; `commands.preview` empty).
- Not run: `commands.unit` and `commands.acceptance` (acceptance is for acceptance-test only; I used
  the implementer's recorded results).
