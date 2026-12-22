# ENG-295 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-295-port-init-state.md`

Summary: "Port init-state.sh to init-state.py", component scripts, Feature, Milestone M7, risk standard, LOC about 50. Depends on ENG-264, ENG-266, ENG-268 and ENG-269.

- Criteria cover the model (written on the live `.sh`), the three clone paths, `.gitignore` bytes, exclude-entry idempotence, rerun and legacy-worktree cases, and the exit 1 (no argument) and exit 128 (not a git repo) quirks. They also cover the `fixture.py` switch, the `EXEMPT` key in `test_allow_coverage.py`, and the init.md call line.
- Diagram: none (single component, no core loop).
- Open questions: 0.

## Decisions and flags

- **Added ENG-269 to Depends on.** ENG-269 edits the `init-state.sh` header comment, and it creates `code-repo.py`. The `.py` docstring and `code-repo.py`'s mention of `init-state.sh` depend on it.
- **`migrate-state` header and message.**
  - The `migrate-state.sh` header comment ("older init-state.sh") is left to the migrate-state port (AF, ENG-297). `migrate-state.sh` is a `criticalPaths` entry, and ticket-lint forces `high` risk if I touch it. AF replaces the file whole.
  - The `worktree:` message names `migrate-state.sh` while that file exists at the base, and `migrate-state.py` if AF landed first. The model pattern and a test pin whichever the base calls for.
  - AF's ticket (being written in parallel) should change `init-state.py`'s `worktree:` line and its model pattern if it lands second. I added no edge to AF.
- **Q1 (owner answer).** A message naming this script changes to the `.py` name, and any reader accepts both forms. I found no parser of an `init-state.sh` message. The only reader is `commands/init.md`, which reads the `worktree:` prefix only.
- **Risk.** Kept `standard`. The planner's risk was confirmed: the script is not in `criticalPaths`, and I found no `strongModelTriggers` in REPO.md. The "State upgrades are never skipped" invariant is satisfied because the port changes no state layout, so no migration or stateVersion bump is due.
- **Chore/Type.** Feature, as launched; no Type change.

## Lint

I ran `ticket-lint.py --graph ... --spec`. There are no errors. The warnings and notes left standing:

- **`path ... does not exist at origin/main`.** These are `init-state.py` and `migrate-state.py` (new or later-port files) and `scripts/code-repo.py` (created by ENG-269, a declared dependency).
- **`sibling-overlap`.** This fires against ENG-270 to ENG-289 (and probably later ones) for `commands/upgrade.md`, `commands/init.md`, `README.md`, `tests/acceptance/fixture.py` and `tests/acceptance/test_allow_coverage.py`.
  - `commands/upgrade.md`, `fixture.py` and `test_allow_coverage.py` are hub files by the plan's hub-conflicts rule. The rebase agent resolves them, and my edits there are one-line renames.
  - `commands/init.md` and `README.md` are probably also hub-like, with a one-line rename here. Each of those tickets edits a different line (its own script's allow or call mention).
  - I added no edges, per the plan.

## Overlaps with other tickets

- ENG-269 changes the `init-state.sh` header comment. This ticket depends on it, so the order is fixed.
- AF (migrate-state port) and this ticket share the `worktree:` message text, as described above.
- ENG-267's criterion says `EXEMPT` is keyed `init-state.sh`. This ticket changes that key to `init-state.py`. They are sequenced by the dependency chain (ENG-267 is below ENG-268, which I depend on).

## Self-check

The ticket is standard risk, so spec-gate runs. The searches for tests, docs and statements that the change touches were done over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `templates/`, `README.md`, `bot/`, `hooks/`, `scripts/` and `tests/`. The only hits were `commands/init.md` (three lines), the headers of `code-repo` and `migrate-state`, `fixture.py`, `test_init_state.py` and `test_allow_coverage.py`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-295-port-init-state.md
risk: standard
questions: 0
