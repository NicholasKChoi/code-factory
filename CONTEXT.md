# Context

<!-- What is true of the code, whichever project touches it. Each project's purpose, decisions, and
     open questions live in its PROJECT.md. -->

## Component model

A Claude Code plugin; most of it is prompts, run by a model rather than executed.

- **Commands** (`commands/*.md`): user entry points; `manage.md` is the manager that drives everything.
- **Agents** (`agents/*.md`): subagents the manager launches, one gate or job each; they read
  `REPO.md` and state files and return a verdict or report.
- **Pipelines** (`pipelines/*.md`): stage sequences the manager follows per work type.
- **Scripts** (`scripts/*.sh`, `*.py`): deterministic bookkeeping called by commands and agents
  (locks, state location, discovery schedule, CI wait, drive loop).
- **Templates and migrations**: the state files a repo gets, and the upgrades between state versions.
- **Bot** (`bot/`, Python, discord.py): mirrors each project's QUESTIONS.md board to Discord, records
  answers, and starts drive loops; runs as the systemd user service `code-factory-bot`.
- **Hook** (`hooks/register.ts`): prompt-footer manager label and lock lease renewal.

Data flows through files in the per-repo state dir (a clone of the `code-factory-state` branch).

## Key surfaces

<!-- Schemas, APIs, metrics, config keys, and other contracts. Exact names. -->

- `REPO.md` frontmatter fields (templates/REPO.md) and `stateVersion`.
- `PROJECT.md` frontmatter fields (templates/PROJECT.md).
- QUESTIONS.md item format, edited only through `bot/board.py`.
- `scripts/batch-risk.sh` output (batch risk, tech-lead model, simplify run or none, per-member trim or skip), read by manage.md Batch gate.
- TASK-GRAPH.md row schema and statuses, edited only through `scripts/graph.py`.
- `checkpoint.json` (`openPRs`, with `openPRs.<PR>.headSha` and `rerunTally`; `retro`, `milestone`) and `discovery.json` (per scanner `at`, `sha`, `marks`).
- Manager lock files written by `scripts/lock.py`.
- State-machine model files `tests/acceptance/models/<name>.json`, read only by `tests/acceptance/modelcheck.py` `load_model`; optional `transitions[].impls` limits a transition's generated tests to the impls it names.
- Each gate agent's `## Verdict` block (rules in `references/common.md` Reports, self-check `scripts/verdict.py`, words and keys in each gate agent's Report section).

## Design docs

| Topic | Doc | Authoritative for |
|-------|-----|-------------------|
| Everything | `docs/guide.md` | Full reference: pipelines, gates, state files, the board |
| Overview | `README.md` | Pipeline summary |

## Out of scope

<!-- Non-goals for the whole repo, so reviewers can flag scope creep. A project's own non-goals go in
     its PROJECT.md. -->
