# ENG-091 review 18

- Branch: eng-091-squash-commit-type-badge-and-body, tip 60816ca25a4e589ded3b8a9011be0750aa4f0e0b (three commits on origin/main 5a61016; one commit, 60816ca, over f6ed61f which review-16 bounced)
- Base: origin/main. Ticket Type Chore, risk high. Full review (not delta mode), as the manager asked.
- Implementer report: ENG-091-implementer-17.md (full `commands.acceptance` 421 OK, unit 83 OK, lint exit 0 on this tip; mutation record for each new row).

## Verdict: APPROVE

## Blocking findings

None.

## Rework 1 required fixes

- Single-quote sentence at all three sites: landed. tech-lead.md:131-132 (step 4, after the `gh pr create` line), tech-lead.md:142-144 (step 5, with the `-f title='<PR title>'` form), manage.md:1331-1332 (Auto-merge exit-0 bullet, after "taken from those lines."). The three command forms are unchanged, so the prose check's `--subject "<subject>" --body-file <path>` anchor still holds. Each sentence is true of bash: nothing expands inside single quotes, and `'\''` closes the quote, adds a literal `'`, and reopens it.
- (text) manage.md:387 now reads exactly "A `squash` or `merge` auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge)." Both facts survived (the message comes from `prepare`; the pointer to Auto-merge). It agrees with merge-message.sh:74 (rebase exits before any write).
- Prose-check rows: the manage.md sentence is a `PROSE` row (test_merge_message.py:362-364), so `test_each_dropped_phrase_is_missing` also covers it. `TECH_LEAD_PROSE` (lines 367-374) has one row per tech-lead site. Each row is anchored to its own site: the create row starts at `--body ""` bottom up.`, and the PATCH row holds `(-f title='<PR title>')`. So one sentence cannot satisfy both rows. `norm()` folds the line break after the step 4 code span, so the anchor matches the file. The implementer's mutation record shows each row failing alone when its sentence is removed.
- Non-blocking items taken: a `review` row in `test_source_kinds` (line 164; the record shows dropping `review|` at merge-message.sh:99 fails only that row). There is also a `partial write` row (lines 240-249, 264). A copy of the script runs beside a fake `next.sh` that prints a `pr-12-merge-body-1.md` symlink to `/dev/full`. Before the run, the test asserts that the file is present. I confirmed in this sandbox that `printf ... >/dev/full` exits 1. Removing `rm -f -- "$path"` at merge-message.sh:216 leaves the symlink, which fails `bodies() == []` (the record agrees). The diff from f6ed61f to HEAD touches only CHANGELOG.md, tech-lead.md, manage.md, and the test file. The script did not change.

## Spec gaps

None.

## Acceptance criteria

- rebase no-op; squash and merge print both lines and the file exists: pass (script:74; test_rebase_is_silent_and_squash_and_merge_print_both_lines).
- subject is the title exactly, with no ` (#n)`; a title without a badge passes through: pass (script:140,198,207,219; test_subject_is_the_title_exactly).
- Summary skip rules, the two-line limit, and no Summary or an all-skipped Summary giving exit 0 with no lines: pass (script:174-176; test_summary_skips_each_reference_line puts each skipped line ahead of two keepable lines; test_summary_keeps_two_lines_and_may_be_empty).
- Source kinds, whole-word and case-insensitive: pass (script:92-101,184 with `re.I` and `\b`; table rows cover both case directions, `reviewer`, `designer`, words inside longer words, and now `review`).
- Pipeline table: pass (script:185-190; test_pipeline).
- Merge risk tier, and no tier exits 1: pass (script:178-181; test_merge_risk_tier plus the `merge risk read` failure row). The regex matches tech-lead's template `**<low | medium | high>** - ...` (tech-lead.md:168-169).
- Line order and trailer: pass (script:192-197; test_line_order_and_trailer with trailer, none, and empty rows).
- No ids in the file or stdout: pass (test_no_ids_reach_the_file_or_stdout; `prepared` pins stdout to exactly two lines).
- CRLF body: pass (`splitlines()` at script:173 and `rstrip`; the test asserts its `\r\n` precondition first).
- Preparation-failure table, with no leftover file and a ticket-read line that holds no id or path: pass. There are now 9 rows, including the partial write that exercises the `rm -f`. Usage errors exit 2 with no gh call: pass.
- clean: pass (script:57-69; CleanTest).
- Header and the mutation record per case: pass (HeaderTest; implementer-15 holds the record for the earlier rows, implementer-17 for the new ones).
- Prose check (prepare call, prepare before ready, clean call): pass (prose_problems).
- Prose check anchored phrases (subject/body-file, clean after merge and each branch, a non-zero exit running neither call and logging merge-failed, the permission paragraph): pass, each with a named prose mutation.
- Auto-merge prose behavior on exit 0, on another non-zero exit, and on a denial: pass (manage.md:1322-1345).
- `--match-head-commit <pin>` and `--admin` unchanged; the only Decline line change is the `merge-failed` widening; a badge-less title still merges: pass (manage.md:1328-1329, 1386-1388, 1401-1405, 1347-1348, 1220-1221, 1458-1459).
- tech-lead step 4 `--title "<badge> <text>" --body ""` and the title rule: pass (tech-lead.md:129-132, 147-151). The quoting finding is resolved.
- An update's step 5 PATCH rewrites the title as raw `-f` in the same call; a new task's title is set only at create: pass (tech-lead.md:140-146).
- Stale-body saving only for step 3's rewrite, with the manager-supplied sentence verbatim: pass (tech-lead.md:152-153; step 3 at tech-lead.md:102-113 is the only save).
- manage.md Stale PR body names step 3: pass (manage.md:1236).
- allow.sh rule without a flag and named in the header; upgrade.md lookup with plain `allow.sh` for that gap alone; init.md base group: pass (allow.sh:7,45; upgrade.md:34-48; init.md:168).
- common.md no-PR-number rule unchanged; other statements agree: pass. I grepped agents/, commands/, pipelines/, references/, docs/, README.md, and templates/ for `gh pr create`, `gh pr merge`, `gh pr ready`, `merge-failed`, `checks-evidence`, "PR title", and "commit message". Only tech-lead and manage.md state them, and both agree. The manage.md:387 sentence is now correct.
- Pre-existing tests keep their assertions; lint and acceptance pass: pass. No pre-existing test file is in the diff. Lint ran here: exit 0, with shellcheck present at /usr/bin/shellcheck. I did not run `commands.acceptance` (review role); the implementer ran it on this tip: 421 OK.
- No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Merging stays gated: holds. merge-message.sh's only gh call is `gh pr view` (script:81). `gh pr ready` and `gh pr merge` stay in manage.md Auto-merge, and a non-zero prepare exit skips both.
- Rules agree across agents: holds. The quoting rule is stated at both callers. The title rule appears only in tech-lead.md. The merge line, `merge-failed`, and the allow rules agree across manage.md, upgrade.md, init.md, and allow.sh.
- Plugin paths stay portable: holds (both calls use `${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh`).
- State upgrades are never skipped: not touched. No REPO.md field or state format changed; `reports/pr-<n>-*` files already exist.
- spec-checklist: Key surfaces is empty, and nothing from the Out of scope sections (CONTEXT.md, PROJECT.md, ticket) is implemented. No constant was invented. No new `gh pr create`, `ready`, or `merge` call appears outside tech-lead and Auto-merge.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- Ticket Type: this is labeled Chore, but PR titles, auto-merge commit messages, and the `merge-failed` decline cases all change, and the owner sees each of them. Under the review's Chore rule that would be a Feature. The impact is small here: the ticket made the implementer write and mutation-check an acceptance spec covering every criterion, which is what the skipped acceptance-test gate would have supplied. Six spec-gate and ticket passes and review-16 accepted the label, so I leave it to the manager or retro rather than bouncing it now.
- manage.md:1323: `"<trailer>"` stays double-quoted. The manager's own attribution trailer has no backtick or `$` today, so this is safe. A trailer that held either would hit the same expansion the title fix addresses.
- manage.md:1330: `--body-file <path>` is unquoted. A factory dir path with a space would split it. This matches the repo's other `-F body=@<file>` uses.
- merge-message.sh:85: the `gh pr view` JSON is passed to python3 as one argv string. A body whose JSON form passes Linux's 128 KiB per-argument limit (GitHub bodies are capped at 65,536 chars, but escaping can expand them) would make python3 fail to start. That gives `body build failed` and a `merge-failed` decline, which fails closed. Passing it on stdin would avoid the limit.
- A merge-body file outlives its PR if the manager stops between `prepare` and `clean` (implementer's standing out-of-scope item).
- test_failures_exit_1_and_leave_no_body_file still calls `self.setUp()` per row (noted in review-16). It works because ScratchCase registers each cleanup.

## Coverage

- Files reviewed: scripts/merge-message.sh (whole), tests/acceptance/test_merge_message.py (whole), and the whole branch diff of CHANGELOG.md, agents/tech-lead.md (steps 3-6, PR body template, issue-line rule), commands/manage.md (Commits, Batch gate step 5, Stale PR body, Auto-merge, Decline line, babysit GREEN), commands/upgrade.md, commands/init.md, and scripts/allow.sh. Siblings and helpers checked: scripts/next.sh header (report form, absolute paths, counter scoping so `pr-123` files do not count for `pr-12`), tests/acceptance/fixture.py `run` (an absolute path passes through `os.path.join`, which the partial-write row relies on), and test_manage_next_calls.py `norm`, `sections`, and `tech_lead_sections`.
- CHANGELOG: I reread the whole entry against the whole branch diff, and it is accurate.
- Lint: `commands.lint` exit 0 in the scratch.
- REVIEW.md: none at the repo root. REPO.md Review checklist: applied Every diff, Engine prompts, and Scripts. Bot and Hook are not touched.
- UI inspection: not run. `commands.preview` is empty and the diff has no browser UI.
- Not run: acceptance and unit tests (review role). I relied on the implementer's run and mutation record on this tip.
