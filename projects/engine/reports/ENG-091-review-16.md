# ENG-091 review 16

- Branch: eng-091-squash-commit-type-badge-and-body, tip f6ed61f6d2c42652a528881066b09e03d15f7bbc (two commits on origin/main 5a61016)
- Base: origin/main. Ticket Type Chore, risk high. Full review (not delta mode).
- Implementer report: ENG-091-implementer-15.md (records tip 89c7d98, before the manager's rebase; that object is not in the scratch, so the rebase was judged by reading the conflict files, see Coverage).

## Verdict: REQUEST CHANGES

## Blocking findings

1. `agents/tech-lead.md:130`, `agents/tech-lead.md:138`, `commands/manage.md:1330` - correctness - The new commands put a PR title inside shell double quotes: `--title "<PR title>"`, `-f title="<PR title>"`, `--subject "<subject>"`. Ticket titles in this repo often hold backticks (`# ENG-012: Stop the babysitter staging with `git add -A``, `# ENG-036: Make `checkout.sh task` replay ...`, ENG-007, ENG-020, ENG-050, ENG-054, ENG-056, ENG-061, ENG-083), and the title rule copies the ticket title into the PR title. Inside double quotes bash runs each backtick span as a command substitution. Filled in literally, the ENG-012 title's merge call runs `git add -A` in the manager's cwd and sends a mangled subject. Otherwise the permission check flags the substitution, and the pass either stalls for approval or, in a drive pass, treats it as a denial whose fix (`allow.sh --with-merge`) does not help. A `"` or `$` in a title, or in a title the owner edited, breaks the call the same way. None of these calls existed before this diff (no `--title`, no `--subject`). Direction: keep the three forms as they are (the prose check pins `--subject "<subject>" --body-file <path>`) and add one sentence at each site, for example in manage.md after the exit-0 bullet's flag sentence and in tech-lead.md after the PR title rule: "Pass the title to the shell single-quoted, writing each `'` in it as `'\''`, so backticks, `$`, and `"` in a title reach gh as text." The same rule could instead live once in tech-lead.md, with manage.md pointing to it. Either way, both callers must state it.

2. `commands/manage.md:387` - contract (text) - "An auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge)." is false when `autoMerge.method` is `rebase`. `prepare` then writes nothing and prints nothing (merge-message.sh:74), and Auto-merge (manage.md:1332-1333) says "each commit keeps its own message". Replace it with exactly: "A `squash` or `merge` auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge)." Facts kept: the message comes from `merge-message.sh prepare`; the pointer to Auto-merge.

## Spec gaps

None.

## Acceptance criteria

- rebase no-op; squash/merge print both lines and the file exists: pass. merge-message.sh:74 exits before the gh call; test_rebase_is_silent_and_squash_and_merge_print_both_lines checks stdout, listdir, gh calls, and both methods.
- subject equals the title, no ` (#n)`; a badge-less title passes through: pass (script:198,207,219; test_subject_is_the_title_exactly, two rows).
- Summary skip rules and the two-line cap; no Summary or all-skipped gives exit 0 and no lines: pass. `skip` regex at script:174 covers `#\d`, `<idPrefix>-\d+`, whole-word `[QM]\d+`, `.claude/code-factory`, and the state file names. Each row puts the skipped line ahead of two keepable lines, so a leak fails the equality.
- Source kinds; whole-word and case-insensitive table: pass. KINDS at script:92-101 with `re.I`. Rows exist for both case directions, `reviewer`, `designer`, and words inside longer words. Gap noted below (no positive `review` row).
- Pipeline table (milestone, docs, mixed gives standalone): pass (script:185-190; test_pipeline).
- Merge risk tier; no tier exits 1: pass (script:178-181; test_merge_risk_tier plus the "merge risk read" failure row). The regex matches tech-lead's template `**<low | medium | high>** - ...` (tech-lead.md:164-165).
- Line order and trailer: pass (script:192-197; test_line_order_and_trailer with trailer, none, and empty rows).
- No-id property over the file and stdout: pass (test_no_ids_reach_the_file_or_stdout; `prepared` asserts stdout is exactly two lines).
- CRLF body: pass (`splitlines()` at script:173, `rstrip`; the test asserts its `\r\n` precondition, then equality and no `\r`).
- Preparation failures table, no leftover file, ticket-read line holds no id or path: pass. Note below on the write row.
- Usage errors exit 2 with no gh call: pass.
- clean: removes only this PR's merge-body files, exits 0 when none, exits 1 naming the path: pass (script:57-69; CleanTest).
- Header names subcommands, line forms, and exit codes; mutation record per case: pass (HeaderTest; the implementer report lists 101 breaks, each failing as named, and states the gaps it left).
- Prose check: prepare call, prepare before ready, clean call: pass (prose_problems).
- Prose check anchored phrases (subject/body-file, clean after merge and each branch, neither call on a non-zero exit plus merge-failed, permission paragraph): pass. The implementer report names one prose mutation per assertion. The checker self-tests (test_each_dropped_phrase_is_missing, test_order_breaks_are_caught) show each phrase and order break is caught.
- Auto-merge prose behavior (exit 0, other non-zero, denial): pass (manage.md:1322-1342).
- `--match-head-commit <pin>` and `--admin` unchanged; only change to Decline line is the widened `merge-failed`; a badge-less title still merges: pass (manage.md:1328-1329, 1385-1386, 1399-1403, 1344-1345; Head pin and Failed merge text unchanged).
- tech-lead step 4 `--title "<badge> <text>" --body ""` and the title rule: pass on content; see blocking finding 1 on quoting.
- Update step 5 PATCH rewrites the title as raw `-f`; a new task's title is set only at create: pass (tech-lead.md:138-141).
- Stale-body saving only for step 3's rewrite; the manager-supplied sentence is verbatim: pass (tech-lead.md:148-149; no step 5 sentence applies the save).
- manage.md Stale PR body names step 3: pass (manage.md:1236).
- allow.sh rule without a flag and named in the header; upgrade.md lookup and plain `allow.sh` for that gap alone; init.md base group: pass.
- common.md no-PR-number rule unchanged; other statements agree: pass (grep of agents/, commands/, pipelines/, references/, README.md, docs/, templates/ for gh pr merge/create, merge-failed, merge-fails wording, commit-message rules). Fails only on the manage.md:387 sentence (finding 2).
- Pre-existing tests keep their assertions; lint and acceptance pass: lint pass (run here, exit 0, shellcheck present). No pre-existing test file edited. `commands.acceptance` unverified: review runs no acceptance tests. The implementer ran test_merge_message (19 OK) plus test_allow_coverage, test_manage_next_calls, and test_checks_evidence (46 OK) at the pre-rebase tip.
- No INVARIANTS.md regressions: pass (below).

## Invariants touched

- Merging stays gated: holds. merge-message.sh's only gh call is `gh pr view` (script:81). `gh pr ready` and `gh pr merge` stay in manage.md Auto-merge, and a non-zero prepare exit skips both.
- Rules agree across agents: holds apart from finding 2. Title rule only in tech-lead.md; merge line, `merge-failed`, and allow rules agree across manage.md, upgrade.md, init.md, and allow.sh. The open-PR pass step 5 (manage.md:1003) names no merge failure, so it needed no change.
- Plugin paths stay portable: holds (`${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh` in both calls).
- State upgrades are never skipped: not touched (no REPO.md field or state format change; `reports/pr-<n>-*` files already exist).
- spec-checklist: Key surfaces (empty), Out of scope (CONTEXT, PROJECT, ticket): nothing implemented from them. No invented constant. No new gh create/ready/merge call outside tech-lead and Auto-merge. Plugin paths OK.

## Bot reconciliation

REPO.md has no `reviewBot` block; skipped.

## Non-blocking notes

- tests/acceptance/test_merge_message.py:148-172: no row checks the word `review` itself. Dropping `review|` from the alternation at merge-message.sh:99 passes every row: tech-lead, implementer, and spec-gate each have their own row, and the `reviewer` row expects no match. A `Source` naming a `-review-<n>.md` report is the most common review follow-up. Suggest a row `("review", ["review note on the PR"], "Source: review follow-up")`.
- merge-message.sh:215-217: no test covers the `rm -f` after a failed write. In the "write" row `reports/` is unwritable, so no file is ever created, and removing the `rm` passes. Only a partial write would exercise it (for example a fake `next.sh` that prints a path on a full device).
- merge-message.sh:174: the state-file-name and id alternatives are case-sensitive, so a Summary line with `eng-091` or `task-graph.md` is kept. The ticket names the exact forms, so this matches the contract.
- test_failures_exit_1_and_leave_no_body_file calls `self.setUp()` per row. This works because ScratchCase registers each cleanup, but siblings (test_checks_evidence.py) make a fresh case per test or use subTest without re-running setUp.
- Agrees with the implementer's out-of-scope item: a merge-body file outlives its PR when the manager stops between `prepare` and `clean`, and nothing sweeps it.

## Coverage

- Files reviewed: scripts/merge-message.sh (whole), tests/acceptance/test_merge_message.py (whole), commands/manage.md (Commits, Batch gate step 5, Stale PR body, Auto-merge whole, Decline line, babysit GREEN, open-PR pass steps 3-5), agents/tech-lead.md steps 3-6 and the PR body template, commands/upgrade.md Permissions check, commands/init.md Permissions, scripts/allow.sh, CHANGELOG.md entry (checked against the whole branch diff), and siblings scripts/checks-evidence.sh, scripts/next.sh header, tests/acceptance/fixture.py, and test_manage_next_calls.py helpers.
- Rebase conflict resolution (allow.sh, init.md, upgrade.md): both `simplify-proof.sh` and `merge-message.sh` are present in each list and allow.sh's rules.
- Checked data formats against the live state: PROJECT.md `idPrefix: ENG`, TASK-GRAPH.md header and `pr` cells (plain numbers), `ticket` cells (relative `tickets/...`).
- Lint: `commands.lint` exit 0 in the scratch.
- REVIEW.md: none at the repo root. REPO.md Review checklist: applied Every diff, Engine prompts, and Scripts. Bot and Hook are not touched.
- UI inspection: not run; `commands.preview` is empty and the diff has no browser UI.
- Not reviewed: no acceptance or unit test was run (review role). The implementer's run and mutation record are from tip 89c7d98, before the rebase.
