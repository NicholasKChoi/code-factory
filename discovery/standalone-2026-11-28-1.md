# Discovery: standalone, 2026-11-28

Window: after base SHA 7bfd708; watermarks in: alerts=none, ci=45769594773, issue=220.

## Checked
- CI: last 30 base-branch runs on main; none failed (no non-success conclusion). Nothing to file.
- Issues: `discovery.sh uncovered` (exit 0) printed 234, 235, 236, 237. All read with `gh issue view`. Each is work; none is a question or duplicate.
- Dependencies: Dependabot alerts disabled (403), skipped. No outdated check run (no direct deps a major behind identified; plugin is shell/python).
- New debt: no TODO/FIXME/HACK/XXX added since last SHA.
- Lint drift: skipped (no cheap check run this pass).

## Items

1. GitHub issue #237: drive not resumed after an interactive manager releases the lock (answer during interactive session dropped).
   - Evidence: `scripts/drive-loop.sh` lines 124-128: with `--from-answer` and the lock held, it prints "routes the answer before it ends" and `exit 0`, leaving no deferred request. Issue gives log lines from game-mvp 2026-11-28 and the repro; `bot/run.py` `request_loop` sweeps `control.py` requests every REQUEST_CHECK=5s.
   - Pipeline: standalone bug, Priority medium. Confidence: high (code plainly matches an open bug-labelled issue with repro).
   - Why: answered work sits idle until the owner notices and restarts the drive by hand.

2. GitHub issue #236: auto-merge `requireChecks` must not count a configured workflow that never ran as passed.
   - Evidence: `scripts/ci-wait.sh` uses `gh pr checks --watch --fail-fast`; issue shows a Vercel-only "qualified" at a head where `ci` never started. Needs a new REPO.md field (`autoMerge.requiredChecks`), so a migration and a design call.
   - Pipeline: milestone, Priority medium. Confidence: standard.
   - Why: a PR can auto-merge with no CI run.

3. GitHub issue #235: ticket writer should require each test criterion to name a case the base gets wrong (spec-gate item 13 at write time).
   - Evidence: `agents/ticket.md` Write; four re-specs in game-mvp M3 cite it.
   - Pipeline: standalone chore, Priority medium. Confidence: standard (issue itself admits two of four cases would not be stopped).
   - Why: saves a re-spec cycle per occurrence.

4. GitHub issue #234: ticket doc search should name the code repo's source doc comments, not only the plugin's directories.
   - Evidence: `agents/ticket.md` Lint lists `agents/`, `commands/`, `pipelines/`, ... ; three game-mvp re-specs from missed doc comments; issue has a concrete diff.
   - Pipeline: standalone chore, Priority medium. Confidence: high (quoted lint text and three cited occurrences, one sensible pipeline).
   - Why: cuts re-spec cycles on widened types.

## Watermarks
alerts=none ci=46188134550 issue=237
