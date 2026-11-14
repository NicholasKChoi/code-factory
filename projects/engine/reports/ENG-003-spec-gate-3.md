# ENG-003 spec-gate report 3

Verdict: NEEDS_SPEC

Read at `origin/main` (d0b15a2) and design/M1.md as it stands. ENG-001 is still `in_progress`, so there is no `tests/` yet, as the ticket says. All gaps from reports 1 and 2 are closed, and the respec 3 rules are consistent with the design. One small gap is left.

## Gaps

1. Acceptance criteria (clone git config, `user.name`/`user.email` "only when the code repo has them set (one case with, one without)") - the design says "the code repo's effective values, each only when set". The ticket says "has them set", which does not say which scope counts. The fixture's isolated `GIT_CONFIG_GLOBAL` (design "Isolated env") always sets `user.name` and `user.email`. With the effective reading, a "without" case needs the test to strip the global config. With a local-only reading, the default fixture is already the "without" case. An implementer and acceptance-test could pick opposite readings, and one of them would pass against the other's script. Fix: say the values are read as `git -C <code repo> config --get <key>` (any scope, so a global value counts). Say the "without" case removes both keys from the fixture's global gitconfig (and the code repo's local config) before the create. Say the "with" case checks the clone's local `.git/config` holds the same values.

## Notes (non-blocking)

- Invariants field: also name "State upgrades are never skipped" as adjacent. The change moves the checkout layout from worktrees to clones, but migration 005 (ENG-005) owns the upgrade. A one-clause pointer would show the adjacency was considered.
- Checked and fine:
  - Scope names that exist: `scripts/allow.sh` (header has "Always allowed", and the rules array takes one added line), `scripts/code-repo.sh` (reads `code-factory.repo`, so the header-only edit is true), and `discovery.sh`'s `baseBranch` sed. That sed returns `""` as two quote characters, which Scope already says to strip.
  - The `Scratch.root/bin/gh`, `stub_gh`, and `legacy_worktree` names match the design's fixture contract and ENG-001's ticket.
  - The existing-tests claim holds: no `bot/tests` file mentions `allow.sh`, `code-repo.sh`, or `checkout.sh`. The only docs mentioning these scripts are in `commands/init.md`, which does not enumerate rules and belongs to ENG-006.
  - Stderr and stdout strings (`bad project slug`, `inside checkout`, `not a checkout:`, `not a task checkout:`, `holds checkouts`, `untagged clone`, `no branch`, `warn: uncommitted changes in`) all come from the design tables. The count of local-only commits is stated as a rule, not a literal.
  - Exit-code, tag, walk, parent-cleanup, and source-order rules match design Contracts and Behavior rules. The three rules the design is silent on are stated in Scope item 4, as the caller said.
  - No stale-number pins. No search criteria over code. Lint is `commands.lint`.
  - Risk `high` is right (ordering and concurrency, invariant-adjacent, over 250 lines).
  - Diagrams are present. Input validation is a handful of CLI args, so no schema library is needed.
  - No overlap with ENG-004, ENG-005, or ENG-006. They extend or consume this script and do not rewrite it.
  - `On merge: none` is acceptable. Size is about 320 lines. No open questions.
  - Unverified assumptions cover the happy path: the clone, fetch, `mv -T`, `git cherry`, and untracked-overwrite behaviors.
