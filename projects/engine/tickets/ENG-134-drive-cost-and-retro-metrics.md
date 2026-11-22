# ENG-134: Add drive-cost.py and the retro's drive cost metrics

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M3
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents (`agents/retro.md` gains the cost step and Metrics rows, `commands/upgrade.md` gains the `drive-cost.py` cost clause; the retro's Metrics, the retro pipeline's "present the metrics", and the base allow group's statements in `commands/upgrade.md` and `commands/init.md` must agree); Merging stays gated (`scripts/**` and `agents/**` match `scripts/drive-cost.py` and `agents/retro.md`; neither adds a PR open, un-draft, or merge step); Plugin paths stay portable (`agents/retro.md` names the script only as `${CLAUDE_PLUGIN_ROOT}/scripts/drive-cost.py`)
- **Unverified assumptions**: a session transcript `<projects dir>/<project>/<session id>.jsonl` holds records with `type` `cost-state` whose last one carries `modelUsage.<model id>.costUSD`, and that cost includes the session's sub-agents (seen in real transcripts under `~/.claude/projects/-home-choin-git-code-factory/`, e.g. session `08ca0b85...` with sonnet and haiku entries; all 111 sessions in the 2026-11-16..21 engine drive logs have a transcript with a `cost-state` record); sub-agent transcripts sit at `<project>/<session id>/subagents/agent-*.jsonl`, each with an `agent-*.meta.json` beside it holding `agentType` (`code-factory:<name>` or `general-purpose`) and `description` (seen in the same session); an assistant record carries `message.id`, `message.model` (the same model id `modelUsage` is keyed by), and `message.usage` with `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`, and a `cache_creation` object with `ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens`; one message is repeated over several records with the same `message.id` and usage; an agent transcript's first `type` `user` record is the launch prompt, as a string or a list of content blocks; Claude Code deletes transcripts after `cleanupPeriodDays` (default 30), so older sessions count as missing. The tests use fixture files in these shapes.
- **LOC estimate**: 220 (`scripts/drive-cost.py` about 200: argparse CLI, window and log parsing, transcript lookup, one record per session, attribution, markdown rendering; `agents/retro.md` about 15; `commands/upgrade.md` 2; `docs/guide.md` 1; tests and CHANGELOG excluded)
- **Depends on**: ENG-131
- **On merge**: none
- **Source**: MILESTONES.md M3.6; design/M3.md C5, C7, Behavior rules `drive-cost` rows, Defaults (cost); plan M3 outline F, design questions 11-14 (proposed answers adopted)

## Context

M3.6 asks for a cost baseline later milestones measure against: drive logs already hold `session=<id> cost=<usd>` per pass, but nothing turns them and the session transcripts into cost per agent type and per ticket, and the retro has no cost metric. This ticket adds `scripts/drive-cost.py` (design C5) and has the retro run it and report four cost rows with a previous-window column (design C7). The allow rule for the script lands in ENG-131, which this ticket depends on.

## Scope

1. **`scripts/drive-cost.py`** (new; python3, argparse, stdlib only; the module docstring states the contract below: CLI, inputs, stdout form, every exit code with its meaning, and what the retro does on each). Build one record per session (its costs per agent type and per ticket) before rendering, so another renderer can be added later without a rewrite (design Extension points).
   - **CLI**: `python3 drive-cost.py <PROJECT_DIR> [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--transcripts DIR]`.
   - **Window**: the drive logs `<PROJECT_DIR>/reports/drive-YYYYMMDD-HHMM.md` whose name date falls in `[since, until]`, both ends inclusive; other file names are ignored. Default `since`: none (the first log onward). Default `until`: today's local date.
   - **Lines read** in a window log (forms from `scripts/drive-loop.sh` `summarize` and design C2): `HH:MM pass <n>: ... session=<id> cost=<c> ...` and `HH:MM discovery: ... session=<id> cost=<c> ...`. A line with no `session=` (`pass <n> not run:`, `stopped:`, `ended`, `total cost:`, `issue:`, a usage-limit line) is ignored. `cost=-` is no logged cost. The `discovery:` line does not exist at the base (a later M3 ticket adds it); the parser takes it in the design C2 form.
   - **Counts** (design question 13): `passes` is the number of `pass <n>:` lines; `sessions` is the number of distinct session ids on `pass` and `discovery` lines. A line with `session=None` (a pass whose stream had no result) counts in `passes`, adds no session, and its logged cost, if any, goes to `unattributed`.
   - **Transcripts**: `--transcripts` defaults to `${CLAUDE_CONFIG_DIR:-~/.claude}/projects`. A session's transcript is the first match, in sorted order, of `<DIR>/*/<id>.jsonl`; its agents are `<same project dir>/<id>/subagents/agent-*.jsonl`, each with its `.meta.json` beside it.
   - **Attribution** (design C5 rules 1-7, with design questions 11 and 12):
     1. Session cost per model: the last `cost-state` record in the session transcript, per entry of `modelUsage.<model>.costUSD`.
     2. A model's cost is split across the session transcript and its agent transcripts by each transcript's weighted tokens for that model, `W = input + 1.25*cache_5m + 2*cache_1h + 0.1*cache_read + 5*output`, summed over its assistant records whose `message.model` is that model. `cache_5m`/`cache_1h` are `message.usage.cache_creation.ephemeral_5m_input_tokens`/`ephemeral_1h_input_tokens`; when the `cache_creation` object is absent, `1.25*cache_creation_input_tokens` stands in for both terms. An absent field counts as 0. Within one transcript each `message.id` counts once, with the usage of its last record (design question 11); a record with no `message.id` counts on its own.
     3. A model whose W is 0 in every transcript of the session: its cost goes to `manager` (design question 12).
     4. No `cost-state` record in a found transcript: the session's logged `cost=` is split by W across all models together (rule 3 applies when the total W is 0). With `cost=-` as well, the session adds $0 and counts in `transcripts missing`.
     5. Transcript not found: the logged `cost=` goes to `unattributed`, and the session counts in `transcripts missing`.
     6. Agent type: the session transcript is `manager`; an agent is its meta `agentType` without a `code-factory:` prefix; a `general-purpose` agent whose meta `description` matches `(?i)simplif` is `simplify`; a missing or unparseable `.meta.json` gives `unknown`.
     7. Ticket: the distinct `\b<idPrefix>-\d+\b` matches in the text of the agent's first user message (string content, or the text blocks of list content), with `idPrefix` from `<PROJECT_DIR>/PROJECT.md` frontmatter. The agent's cost splits evenly across them; an agent with no match goes to ticket `-`, as does every agent when PROJECT.md has no `idPrefix`. Manager and unattributed cost go to no ticket. `tickets` is the number of distinct ids attributed (`-` excluded); `per ticket` is `total / tickets`, `-` when 0.
   - **Output**, markdown on stdout, in the design C5 form: the `# Drive cost: <slug> <since|start>..<until>` header (`<slug>` the project dir's name), the `passes`, `total` (with `logged $<sum of cost= fields>`), `manager`, and `tickets` lines, then the agent table (`agent | runs | cost | share`, with `manager` and `unattributed` rows) and the ticket table (`ticket | cost`). Dollar amounts have at most 4 decimals. Column widths, row order, and the `runs` of the `unattributed` row are the implementer's, stated in the docstring.
   - **Exits**: 0 report printed, also when transcripts are missing or no log is in the window (the header and count lines with zeros); 1 `<PROJECT_DIR>/reports` cannot be listed; 2 a bad date, `since` after `until`, or a missing or non-directory `<PROJECT_DIR>`. Exits 1 and 2 print one stderr line naming the cause and nothing on stdout.
2. **`agents/retro.md`** (design C7, design question 14):
   - **Gather step 6, Cost**: run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/drive-cost.py" "$PROJECT_DIR" --since <window start date>`, the window start being the `retro.lastRun` date; with no `retro.lastRun`, run it without `--since`. Written with no env, `timeout`, or variable prefix in front of `python3`, so the base allow rule matches it. Cost is reported for this project only.
   - **Previous column** for the cost rows: from the previous retro's Metrics cost rows. When that retro has none, run the script with `--since <date of the newest retros/ file dated before retro.lastRun> --until <retro.lastRun date>`, where a file's date is the first `YYYY-MM-DD` or `YYYYMMDD` date in its name and names with neither are ignored (this project's files are `retro-YYYY-MM-DD.md` and `retro-YYYY-MM-DD-issue-*.md`, while Write names `retros/<YYYYMMDD>.md`). With no `retro.lastRun` or no such file, the previous cell is `-`.
   - **When the script fails** (non-zero exit or a denied call): the cost rows show `-` and the retro's report names the exit and the stderr line.
   - **Metrics** template: add the rows `drive cost total`, `drive cost per ticket`, `manager share`, and `top 3 agent types by cost` to the Write section's Metrics list.
3. **`commands/upgrade.md`** Permissions check, "What each missing rule costs": add the clause for the new `drive-cost.py`. The retro runs only interactively (`pipelines/retro.md`), so the clause states what an interactive retro hits without the rule (its cost call stops for the owner's approval), not a drive-pass denial. ENG-131 adds the script to the lookup and no-flag lists; this ticket edits only the costs sentence.
4. **`docs/guide.md`**: the flow table's `RETRO` row lists the scripts the retro calls (`pr-comments.sh`); it becomes incomplete; add the new `drive-cost.py`. Every other doc statement the search found about the retro or the drive log's cost stays true.
5. **Tests**: `tests/acceptance/test_drive_cost.py` (new; `ScratchCase` or the fixture's temp-dir helpers, exemplar `tests/acceptance/test_lock.py`), running the script as a subprocess with `--transcripts` pointing at a fixture dir (or `CLAUDE_CONFIG_DIR` set, for the default-dir case), so no test reads the real `~/.claude`. Fixture per design Criteria map M3.6: a project with `PROJECT.md` (`idPrefix`), drive logs inside and outside the window, and a transcripts dir with a session holding a two-model `cost-state` record (design Layouts sample), an implementer agent naming one id, a tech-lead agent naming two ids, a `general-purpose` simplify agent, and a session with no transcript; plus the rows the criteria below name. Cases that differ only in input and expected value are table rows. Existing tests: the search for `drive-cost`, the retro Metrics rows, and the base allow group found only `tests/acceptance/test_allow_coverage.py`, which checks every prompt call against `allow.sh`'s rules and must pass with the new `agents/retro.md` call; no test pins the retro's Metrics list.
6. **`CHANGELOG.md`** `## Unreleased`: one entry.

Overlap with tickets in flight (rebase onto whichever merges first; none changes what this ticket's lines decide):
- ENG-131 (`draft`, the dependency): `scripts/allow.sh` rule for the new `drive-cost.py`, `commands/upgrade.md` lookup and no-flag lists and the cost clause for its new `pass-context.sh` in the same sentence this ticket extends, `commands/init.md`, `docs/guide.md` `LOOP` row, `CHANGELOG.md`.
- ENG-123 (`in_progress`): `commands/upgrade.md` Permissions check (the same costs sentence), `scripts/allow.sh`, `docs/guide.md` flow table, `CHANGELOG.md`.
- ENG-128 (`in_progress`): `docs/guide.md`, `CHANGELOG.md`.
- ENG-132 (`draft`): `commands/upgrade.md`, `docs/guide.md`, `CHANGELOG.md`.
- ENG-129 (`in_progress`) and ENG-130 (`needs_spec`): `CHANGELOG.md` only (ENG-130 also `docs/guide.md`).
No open ticket deletes or replaces code this ticket adds.

**Out of scope:** the allow rule itself and `commands/init.md` (ENG-131); `scripts/drive-loop.sh` and the `discovery:` and `context=` log fields (later M3 tickets); a `--json` renderer; interactive (non-drive-loop) sessions; other projects' cost; the retro's output file naming; per-ticket budgets; a migration (no `REPO.md` field, state file format, or state dir layout changes).

## Diagrams

The change crosses components: a new script reads the drive loop's logs and Claude Code's transcripts, and the retro agent calls it.

```mermaid
flowchart LR
  LOOP[drive-loop.sh] -->|"writes pass / discovery lines: session=, cost="| LOG[(reports/drive-YYYYMMDD-HHMM.md)]
  CC[Claude Code] -->|"writes session and agent transcripts, cost-state, meta.json"| TR[(transcripts dir)]
  PROJ[(PROJECT.md idPrefix)] -->|ticket id prefix| COST[drive-cost.py]
  LOG -->|window logs| COST
  TR -->|per-model cost, W per transcript, agent type, first prompt| COST
  RETRO[retro agent] -->|"python3 drive-cost.py PROJECT_DIR --since / --until"| COST
  COST -->|markdown report on stdout, exit 0/1/2| RETRO
  RETRO -->|four cost rows, this window and previous| REP[(retros/ report Metrics)]
```

## Acceptance criteria

- [ ] For a session with a `cost-state` record for two models, the agent rows sum to that record's per-model cost total, and `total` equals the sum of every row including `unattributed`. A test fails if a model's cost is dropped or counted twice.
- [ ] A model's cost splits across the session and agent transcripts in proportion to W of that model only: a test fails if any W term's weight is dropped or swapped (the fixture's token mixes differ across transcripts so each weight changes the split), if usage of the other model is counted in this model's split, or if the `cache_creation_input_tokens` fallback is not used when the `cache_creation` object is absent. The test pins the values the script returns for the fixture.
- [ ] A transcript that repeats one `message.id` over several records gets the same share as one with that message once; a test fails if each record is counted.
- [ ] A `cost-state` model with zero W in every transcript of its session goes to `manager`; a test fails if that cost is dropped or the script divides by zero.
- [ ] A found transcript without a `cost-state` record splits the logged `cost=` by W across all models; with `cost=-` as well it adds $0 and counts in `transcripts missing`.
- [ ] A session with no transcript puts its logged cost in `unattributed` and counts in `transcripts missing`; a `session=None` pass line counts in `passes`, not in `sessions`, and its cost goes to `unattributed`; a `pass <n> not run:` line and other lines without `session=` change no count or cost.
- [ ] Agent types: `code-factory:implementer` and `code-factory:tech-lead` report as `implementer` and `tech-lead`; a `general-purpose` agent whose description matches `simplif` in any case is `simplify`, and one whose description does not stays `general-purpose`; an agent with a missing and one with an unparseable `.meta.json` are `unknown` and still get tickets from their prompt.
- [ ] Tickets: the tech-lead agent's cost splits evenly between its two ids; an id named twice in one prompt counts once; an id with another prefix, or one that only matches as part of a longer number, is not attributed; an agent with no id goes to `-`, which `tickets` does not count; manager cost goes to no ticket; `per ticket` is `total / tickets`, and `-` with no attributed ticket.
- [ ] Window: with `--since 2026-11-16 --until 2026-11-21`, logs `drive-20261116-0000.md` and `drive-20261121-2359.md` count and `drive-20261115-2359.md` and `drive-20261122-0000.md` do not (design C5); with no `--until`, a log dated today counts and one dated tomorrow does not; with no `--since`, the earliest log counts.
- [ ] A session id whose transcript exists under two project dirs uses the first in sorted order, and its agents come from that same dir; with no `--transcripts`, the script reads `$CLAUDE_CONFIG_DIR/projects`.
- [ ] No log in the window prints the header and count lines with zero totals and exits 0. A bad date, `since` after `until`, and a missing or non-directory `PROJECT_DIR` each exit 2; a `reports` that cannot be listed exits 1; each non-zero exit prints a stderr line and no stdout.
- [ ] Every dollar amount in the output has at most 4 decimals, and the output has the design C5 header and count lines and both tables.
- [ ] `tests/acceptance/test_allow_coverage.py` passes with the `agents/retro.md` call, which is unprefixed and covered by the base rule from ENG-131.
- [ ] `agents/retro.md` runs the script in Gather step 6 for the window (no `--since` when `retro.lastRun` is absent), states the Previous column rule including both retro file name date forms and the `-` cases, states what the retro does when the script fails, and lists the four cost rows in Metrics; review checks `pipelines/retro.md` and `docs/guide.md` agree with it.
- [ ] `commands/upgrade.md` "What each missing rule costs" names the `drive-cost.py` rule and what the interactive retro hits without it, and `docs/guide.md`'s `RETRO` row names `drive-cost.py`.
- [ ] Run on this project's real drive logs for 2026-11-16..2026-11-21, the script exits 0; the implementer records its header and count lines and the top rows of both tables in the report (the M3.6 baseline: about $276, about $5 per ticket, manager about 22%; a large gap is explained in the report, not tuned away).
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the change.
- [ ] No INVARIANTS.md regressions

## Open questions

none
