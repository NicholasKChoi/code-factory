# ENG-134 review 4

Verdict: **APPROVE**
Branch: eng-134-drive-cost-and-retro-metrics, tip cb575c12ab2967cd58ed70a68bd293334d750715. Full review against origin/main (31547f6).

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

- Two-model cost-state: agent rows sum to the per-model total; total = all rows incl. unattributed: **pass**. test_full_fixture_pins_attribution pins every row. I recomputed them by hand: opus 2.1 split 135/200/75 = 0.6915/1.0244/0.3841; sonnet 0.3 split 50/50; manager 1.8415; total 5.75; logged 5.85. A dropped or double-counted model moves the pinned rows.
- W split per model only, each weight and the legacy fallback: **pass**. Each term moves the split: manager input 10 and c5 100; impl c1 50 and cr 1000; lead out 13 and legacy 8 with no cache_creation. Sonnet usage in the manager (m2) would change the opus split if the two models were pooled. Implementer mutation record: each weight, the fallback, and pooling killed.
- Repeated message.id counts once: **pass** (test_repeated_message_id_counts_once; also impl i1/i2 in the main fixture with the last record winning).
- Zero-W model goes to manager: **pass** (s3 opus 0.4 lands in manager $1.8415; dropping it or dividing by zero fails).
- No cost-state: logged cost split by W; with `cost=-`, $0 and missing: **pass** (s4 0.3/0.9 split; test_found_transcript_without_cost_state_and_without_logged_cost_adds_zero).
- No transcript goes to unattributed and counts missing; `session=None` counts in passes, not sessions; lines without `session=` are ignored: **pass** (main fixture: passes 7, sessions 7, missing 2, unattributed 0.95; the `not run`, `issue: session=ghost cost=99`, `total cost:`, and `stopped:` lines change nothing).
- Agent types: **pass** (implementer, tech-lead, simplify with any case, general-purpose kept, missing and bad meta both `unknown` and both still get ENG-202).
- Tickets: **pass**. Even split ENG-102/103 at 0.1921. The duplicate `ENG-103, ENG-103` would skew the split without dedup. ENG-12a, AENG-9, and ABC-5 are not attributed. `-` is excluded from the count. Manager cost goes to no ticket. per ticket 5.75/6 = 0.9583; `-` when no prefix.
- Window edges, default until, no since: **pass** (table test_window_edges_are_inclusive; test_default_until_is_today).
- Sorted-first transcript dir and its agents; CLAUDE_CONFIG_DIR default: **pass**.
- Zero-log report exits 0; exits 2 and 1 print one stderr line and no stdout: **pass** (input table plus the file-as-project and unlistable-reports tests).
- At most 4 decimals; C5 header, count lines, and both tables: **pass** (output matches the design/M3.md C5 block).
- test_allow_coverage passes with the retro call: **pass** by the implementer's record (32 pass). I did not run it (acceptance). The call is unprefixed and in the repo's quoted `"${CLAUDE_PLUGIN_ROOT}/..."` form, which the test's CALL regex accepts. allow.sh:65 base rule `Bash(python3 $scripts/drive-cost.py *)`.
- agents/retro.md step 6, Previous rule, failure rows, four Metrics rows: **pass**. pipelines/retro.md only says "present the metrics" (agrees). docs/guide.md:137 RETRO row names `drive-cost.py`. With this project's state (lastRun 2026-11-21, retros/retro-2026-11-16.md newest before it), the rule gives 2026-11-16..2026-11-21, as design C7 states.
- commands/upgrade.md costs clause and guide RETRO row: **pass** (upgrade.md:56-57; the claim is true, since the retro is interactive only).
- Real-log run, 2026-11-16..21, exit 0: **pass**. I reran it in the scratch and got the implementer's numbers: passes 114, sessions 114, missing 0, total $327.1462 (logged $327.1462), manager 25.3%, tickets 102, per ticket $3.2073. The gap from the ~$276 / ~$5 / 22% baseline is explained in the implementer report and was not tuned.
- CHANGELOG entry: **pass**. I reread it against the whole diff; every clause holds.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. The retro Metrics rows, pipelines/retro.md, the upgrade.md lookup, no-flag, and costs lists, the init.md:170 base-group list, and the guide RETRO row all agree.
- Merging stays gated: holds (no gh pr create, ready, or merge in the diff).
- Plugin paths stay portable: holds (retro.md names `${CLAUDE_PLUGIN_ROOT}/scripts/drive-cost.py` only).
- State upgrades: not triggered (no REPO.md field, state format, or layout change; no migration needed).

## Lint

`commands.lint` through run.sh in the scratch: exit 0 (bash -n, py_compile, shellcheck present and clean). No linter covers Python style beyond py_compile.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no browser UI.

## Non-blocking notes

1. tests/acceptance/test_drive_cost.py:40 `Project` builds its own temp world with mkdtemp. Every sibling acceptance test uses `ScratchCase` (test_control.py:27, test_batch_risk.py:13, exemplar test_lock.py). The ticket allowed "the fixture's temp-dir helpers", the script needs no git repo, and the test strips CLAUDE_CONFIG_DIR and passes `--transcripts` everywhere. The departure has little impact, so this is not blocking.
2. Per-ticket dilution, as specified: on real logs, `\bENG-\d+\b` attributes stray ids that prompts mention (`ENG-1`, `ENG-07`). That gives 102 tickets against 138 ticket files and lowers per-ticket cost. A possible follow-up for the owner or backlog: count only ids that have a ticket file.
3. scripts/drive-cost.py:118 adds a second exit-1 cause, an unreadable window log. The ticket names only an unlistable `reports`. The docstring states it, and the retro treats any non-zero exit the same.
4. scripts/drive-cost.py:322: a non-UTF-8 PROJECT.md would raise UnicodeDecodeError and print a traceback (exit 1, several stderr lines) instead of one line. This is unlikely in practice.
5. The duplicate id in the implementer prompt (`ENG-101 ... ENG-101`) alone cannot catch a missing dedup, because the two halves sum back to the same row. The tech-lead prompt's `ENG-103, ENG-103` does catch it, so the criterion is covered.

## Coverage

Reviewed: scripts/drive-cost.py (whole), tests/acceptance/test_drive_cost.py (whole), agents/retro.md, commands/upgrade.md, docs/guide.md, and CHANGELOG.md diffs. Also checked against design/M3.md C5 and C7, scripts/allow.sh, test_allow_coverage.py's call regex, the drive-loop.sh summarize format, pipelines/retro.md, commands/init.md, and checkpoint.json `retro.lastRun`. No acceptance tests were run (role rule). The REPO.md Review checklist sections Every diff, Engine prompts, and Scripts were applied; the Bot and Hook sections do not apply.
