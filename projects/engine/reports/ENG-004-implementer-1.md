# ENG-004 implementer report 1

- Ticket: ENG-004 (checkout.sh scratch and clean)
- Branch: eng-004-checkout-sh-scratch-and-clean, base origin/main 6420584 (ENG-003 merged as 7505dae)
- Tip: e2f8056da62bde178fe813773954ba81a286155b
- Worktree: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-004-checkout-sh-scratch-and-clean

## Files touched

- scripts/checkout.sh: header, usage text, and dispatch gain `scratch` and `clean`; new `cmd_scratch`, `clear_scratch_path`, `resolve_ref`, `cmd_clean`, `read_rows`, `judge_checkout`, `clean_remove`; shared helpers factored in place: `project_of` (tag read, now used by `kind_of`), `refuse_holding_checkouts` and `remove_path` (out of `cmd_remove`).
- CHANGELOG.md: one `## Unreleased` entry for `scratch` and `clean`.

## Implementation notes

- scratch order: validate args (name rule, ref not empty or `-`-leading, each listed branch valid), legacy check of `<root>/<b>` for every listed branch, then judge and maybe remove `<root>/<name>`, then `make_tmp <name>` (`.tmp-<slug>@<name>-XXXXXX`), `clone_into_tmp` (ENG-003's clone, config, origin fetch and fallback), fetch each listed branch with ENG-003's `branch_source` + `fetch_branch`, resolve `<ref>` (origin/<x> -> refs/remotes; listed branch -> refs/heads; else rev-parse of the commit), `update-ref --no-deref HEAD <sha>` + `reset --hard` (same as `task`, not `checkout --detach`), tag `scratch` + project, `move_into_place`, print `created`.
- clean: `read_rows` lists every `projects/*/TASK-GRAPH.md` and `ARCHIVE.md` with `graph.sh list branch status`, splitting on tabs with parameter expansion so empty cells stay in place; any graph.sh failure is `die 1` before anything else. Then `.tmp-*` under `<root>` judged by the text before the first `@`; then `walk_checkouts <root>` (ENG-003's walk) and `judge_checkout` in design table order. Removals use `remove_path` (the same rm + check + `cleanup_parents` as `remove`). A failed removal prints `kept <path> (remove failed)`.
- `<root>` missing or a symlink: clean prints nothing, exit 0 (after the rows are read).
- clean's tmp step uses `rm -rf` on whatever matches, so a `.tmp-<slug>@*` symlink would be unlinked (not followed).

## Tests

No unit tests committed: the repo has no unit-test layer for scripts (`commands.unit` is bot/tests only) and the ticket assigns every `test_checkout.py` row to acceptance-test. I verified behavior with an uncommitted driver on `tests/acceptance/fixture.py` (deleted before commit) covering: scratch on `origin/main`, on a SHA only in a listed task branch, on a listed branch; config tags, detached HEAD, no alternates, no local-only origin ref; repeat yields fresh clone; fall-through source for plain dir, untagged clone, scratch clone, file, symlink at `<root>/<branch>`; exit 3 for unresolved ref and listed branch with a removable leftover (no dir, no tmp left); refusals (plain dir holding a checkout one and two levels down, task checkout, other-project scratch, untagged scratch, file, symlink); bad names; arg count; `@` slug for scratch and clean; legacy listed second branch exits 5 with own leftover intact; own leftover replaced. clean: no root; tmp owner rule with `eng`/`eng-x` and a no-`@` dir; full judgment list (three-segment branch removed with parents, archived row removed even with a live status in the archive, debug, live row in another project wins, empty-branch row with path equal to its status -> no graph row, HEAD on another branch judged by path, nested checkout not judged, untagged x3, legacy, own and foreign scratch); idempotent second run; remove failed (root chmod 555) exit 0; unreadable graph exits 1 with checkout and tmp dir intact. All passed.

Mutation checks against that driver (each undone, final run all ok):
- scripts/checkout.sh `read_rows`: replaced the tab split with `IFS=$'\t' read -r` -> "clean judgments" and "idempotent" failed (empty branch shifted status into branch). Undone.
- scripts/checkout.sh `cmd_scratch`: moved the listed-branch legacy check after `clear_scratch_path` -> "legacy listed exit5" failed (leftover removed). Undone.
- scripts/checkout.sh `read_rows`: `|| die 1` -> `|| continue` -> "graph fail" failed (exit 0). Undone.

Pre-existing tests edited: none. `test_usage_errors_are_exit_2_with_prefixed_message` uses `bogus` as its unknown subcommand, so it needed no change.

## Doc claims

- Header `scratch` block: "always a fresh clone, HEAD detached at <ref>" (`cmd_scratch`: `clear_scratch_path`, `make_tmp`, `clone_into_tmp`, `update-ref --no-deref HEAD`); "Each listed task branch is fetched (forced) into refs/heads/<task branch> first, from the same source fetch uses" (`branch_source` + `fetch_branch` before `resolve_ref`); "<ref> is origin/<x>, a listed task branch, or any other commit the new clone resolves" (`resolve_ref`); "An existing <root>/<name> is removed first only when it is this project's scratch checkout or a plain dir holding no checkout; anything else there is refused." (`clear_scratch_path`).
- Header `clean` block: each clause maps to `read_rows` (empty branch `continue`, ARCHIVE.md -> retired), the `.tmp-*` loop in `cmd_clean`, and `judge_checkout` cases.
- Header stdout and exit-code additions: `cmd_scratch` printf, `clean_remove`/`judge_checkout` printfs; exit 0 after remove failed (`clean_remove` does not exit); exit 1 for unreadable graph (`read_rows` die 1); exit 2 refusals (`clear_scratch_path`); exit 3 for `<ref>` and listed branch (`cmd_scratch` die 3).
- CHANGELOG entry: same sources as above.

## Stages

- codegen, build: not set in REPO.md.
- lint (`commands.lint`): pass.
- unit (`commands.unit`): 71 run, OK, 18 skipped (discord.py absent, known gap).
- acceptance (`commands.acceptance`, run as a regression check of ENG-003 behavior): 158 run, OK, 1 expected failure (pre-existing).
- `git diff --stat origin/main`: only scripts/checkout.sh and CHANGELOG.md.

## Invariants

- Merging stays gated: no `gh` call anywhere in checkout.sh; no push.
- Rules agree across agents: no prompt names `scratch`/`clean` yet (the prompt ticket ENG-006 owns that); header, usage text, and design contract agree on signatures, lines, exit codes, and the closed reason list. `convert` is not documented as implemented (it is still only named in the existing exit-5 message, as in ENG-003).

## Unverified assumptions added

None added. I used `update-ref --no-deref HEAD <sha>` + `reset --hard` rather than `git checkout --detach <sha>`, so that listed assumption is no longer relied on.

## Out-of-scope findings

- `load_context` requires an origin remote, so `clean` exits 1 in a code repo with no origin even though it needs no origin; consistent with the design's general "no origin means exit 1".

## Status

needs_review
