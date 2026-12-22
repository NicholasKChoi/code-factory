# ENG-279 ticket report 3 (re-spec 1)

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-279-port-pr.md`

## Summary

**ENG-279: Port pr.sh to pr.py behind a total state-machine model**

- Type Feature, Milestone M7, component scripts, Risk standard, about 230 LOC.
- Depends on: ENG-264, ENG-266, ENG-268, ENG-270, ENG-273, ENG-278. ENG-273 and ENG-278 are new in this re-spec.
- Criteria cover:
  - model totality on both impls, and subcommand and exit coverage;
  - patterns that hold on the `.py`, with the `unsaved` line pinned to `next.py`;
  - the stub-`next.py` exit 3 and exit 4 paths;
  - the `--draft`-only gh-log check, for the "Merging stays gated" invariant;
  - the existing `test_pr.py` cases kept, and `pr.sh` gone;
  - allow coverage, and a `pr.sh` search over the docs;
  - the docstring, and a new `origin.commit` check.
- Code was read at `origin/main` c4a1099. No scratch checkout was made.

Fixes for the spec-gate-2 findings:

- **ENG-270 base claim (untagged gap).** The cause was a Context line that described ENG-270's end state as if it were already on the base. At c4a1099, `scripts/pr.sh` runs `bash "$here/next.sh"` and prints `unsaved (next.sh exit <c>)`. ENG-270 Scope items 3 and 4 change that line to `python3 "<dir>/next.py"` and `next.py exit <c>`.
  - Context and Scope 2 now describe that end state, and ENG-279 waits on ENG-270 (it already depended on it).
  - With the base fixed, the hedge that accepted both spellings is gone. The `unsaved` pattern names `next.py` only, so an archived `pr.sh` from before ENG-270 fails its `sh` row. Criterion 3 (respec 1) was rewritten to match.
- **Criterion 11, reviewer-only (mechanical gap).** Replaced with a test in `test_pr.py` (Scope 4). It checks that `origin.commit` is an ancestor of `HEAD`, holds `scripts/pr.sh`, and holds no `scripts/next.sh`. It skips locally and fails under CI, following `modelcheck.require_history`.
  - The exact base tip stays a reviewer check. That is the design's rule (Behavior rules, "port of `<name>`"), and the criterion says so.
- **Sibling order (spec-gate note).**
  - ENG-278 edits the `stale-body` header, which becomes the `stale-body.py` docstring, and the stale-body paragraph of `references/manage/prs.md`. ENG-279 edits that same sentence and paragraph, so ENG-279 now depends on ENG-278.
  - ENG-273 edits the `scripts/rebases.py` module docstring, which also holds the `pr.sh base` mention. ENG-279 now depends on ENG-273, which is `ready`.
  - ENG-277 runs in parallel. ENG-279 does not edit `test_merge_message.py`. It only imports `MergeMessageCase`, `GRAPH_HEADER`, and `REPO`, and ENG-277's Scope keeps all three. Scope 4 records this.

Also changed:

- The `allow.*` header example is dropped: `allow.py` names the bare `pr`, and no `pr.sh` appears there at the base.
- `test_python_allow_rules_migration.py` is left alone, and Scope now says so. Its `pr.sh` strings are input to the frozen migration.

## Searches (items 2, 11, 17)

A `git grep pr.sh origin/main` outside `migrations/` finds these sites, and Scope 3 covers each one:

- `agents/rebase.md`, `agents/tech-lead.md`
- `commands/init.md`, `commands/manage.md`, `commands/upgrade.md`
- `references/manage/prs.md`
- `scripts/rebases.py` (module docstring), `scripts/stale-body.sh` (header), `scripts/pr.sh` itself
- `test_allow.py`, `test_checkout.py`, `test_pr.py`
- `test_python_allow_rules_migration.py`, which is excluded on purpose

There were no hits in `docs/`, `README.md`, `templates/`, `bot/`, or `hooks/`.

## Diagrams

None. It is a single-component change outside the core control loop.

## Open questions

none

## Overlap and lint

ticket-lint (`--graph --spec /home/choin/git/code-factory origin/main`) exits 0. The three path errors (`stale-body.py`, `pr.py`, `pr.json`) were fixed by marking each file as new. The remaining `sibling-overlap` warnings are left standing, for these reasons:

- **Shared prompt and test files.** These are `commands/manage.md`, `commands/upgrade.md`, `commands/init.md`, `references/manage/prs.md`, `agents/tech-lead.md`, `agents/rebase.md`, `test_checkout.py`, and `scripts/rebases.py`. They are shared with ENG-269, ENG-271, ENG-272, ENG-276, ENG-277, ENG-280, ENG-281, ENG-283 to ENG-287, ENG-299, and ENG-302 to ENG-306. Each M7 port renames only its own script's mentions, on separate lines, so a conflict is a one-line rename the rebase agent resolves.
  - One place is closest: the `prs.md` and `rebase.md` sentences that name both `pr.sh` and `push.sh` (ENG-281). ENG-284 also renames in these sentences. Even there the conflict is a token swap within one line.
- **Files named but not edited.** `allow.py`, `plugin.py`, `mdtable.py`, and `next.py` appear in Scope as files that need no edit, or as files copied into a test dir.
- **The frozen-migration test.** `test_python_allow_rules_migration.py` is named only to say it stays untouched.
- **ENG-277.** It touches `test_merge_message.py`, which ENG-279 only imports from; see above.

## Self-check

Risk is standard, so I skipped the self-check of spec-gate items 1 to 15 and 17; spec-gate runs it. The searches behind items 2, 11, and 17 were run, as listed above.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-279-port-pr.md
risk: standard
questions: 0
