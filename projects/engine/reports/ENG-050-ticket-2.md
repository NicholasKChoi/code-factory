# ENG-050 ticket re-spec 2

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-050-stale-worktree-admin-dirs-fetch-gc.md
ticket-lint: clean.

## Summary

ENG-050, "Stop stale `.git/worktrees` dirs from failing every code-repo fetch", is a Bug in the scripts component. It is standalone with no dependencies, about 40 business-logic lines, and Risk `standard`: `cmd_clean` is not a criticalPaths symbol, and `read_rows`, `judge_checkout`, and `clear_scratch_path` are left unchanged.

The ticket makes two changes:
- `checkout.sh clean` gains a stale-admin-dir check. It prints a new stdout `cleanup:` line naming the count and `git -C <code repo> worktree prune`.
- Every code-repo fetch passes `--no-auto-maintenance`: `discovery.sh due`, `agents/ticket.md`, `agents/spec-gate.md`, and the `commands/manage.md` Merges step.

The ticket has 9 criteria, covering:
- the new line;
- each non-dying path of `clean`;
- the stale-definition cases;
- a discovery fetch test that observes the auto-gc hook;
- a doc scan of instruction wording;
- the header and `manage.md` docs;
- the critical symbols being unchanged, and existing tests keeping their assertions;
- the CHANGELOG entry;
- invariants.

## Gaps folded in (spec-gate-1)

1. **`cleanup:` precedent.** Scope now says `clean` has no `cleanup:` line today and the new line borrows the prefix and stream (stdout) from `convert`. The header's `clean` paragraph, Stdout sentence, and exit-0 note are in Scope.
2. **Where the check runs.** It runs on every path of `clean` that does not die, including the no-`<root>` and empty-`<root>` early returns. A criterion has a row for each path.
3. **Fetch syntax.** I chose one exact form, `git fetch --no-auto-maintenance`, rather than the gate's suggested `git -c gc.auto=0 -c maintenance.auto=false fetch`. Reasons:
   - At git 2.43 a probe showed both forms stop `git maintenance run --auto` and the `pre-auto-gc` hook. A plain fetch fires both.
   - The option keeps the `git fetch` prefix that owner permission rules match.
   - It avoids a `git -c` form that a permission checker may flag.
   
   The option needs git 2.29 or newer, which is listed under Unverified assumptions.
4. **Criterion 3 could not fail.** It now observes whether auto maintenance or auto gc runs. At git 2.43, a fetch over the gc.auto threshold fires the repo's `pre-auto-gc` hook; I confirmed it fires without the option and not with it. The test must first show the plain fetch triggers it. The read-only variant is dropped.
5. **Criterion 4 mixed a code search with a doc check.** The `discovery.sh` part is gone, since criterion 4 now covers it by behavior. The rest is a scan of backticked `git ... fetch` commands in `agents/`, `commands/`, `pipelines/`, and `references/`. It excludes `checkout.sh fetch` and prose. At the base the scan finds the three lines that lack the option, so it can fail today.
6. **Stale definition.** A missing or empty `gitdir` file counts as stale, a `locked` dir is not counted, and a relative `gitdir` resolves against the admin dir. Each has a test case. At git 2.43, `git worktree prune -n -v` agreed: it removes missing, empty, and gone-target dirs and skips locked ones.
7. **Existing tests.** Scope states the keep-assertions rule. It names the two pin tests and `ScratchDocsTest` as examples that stay valid.

## Added beyond the gate

- `commands/manage.md` is now in Scope as a doc made incomplete. Its clean-output paragraph lists every `kept` reason and how `clean` output is logged, so it needs to cover the new prune line, which goes in the same `cleanup:` log line. A Needs-you board item for the line is out of scope.
- Unverified assumptions were rewritten:
  - git 2.29 or newer for the fetch option;
  - relative `gitdir` paths under `worktree.useRelativePaths` (git 2.48+), which 2.43 tests cannot produce;
  - `git worktree prune` matching the stale definition, which no test runs because `clean` never prunes.
  
  The old `-c` assumption is gone. The hook test now covers fetch behavior with real git.

## Diagrams

None: a single-component change outside the core control loop.

## Open questions

- owner (unchanged, board Q57): should the prune line print on every pass or once per state dir? The ticket's default is every pass.

## Overlap

None found. Scratch probes ran only under /tmp/claude-eng050 (git 2.43 temp repos, deleted). No scratch checkout was made.
