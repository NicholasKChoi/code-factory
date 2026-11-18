# ENG-091 implementer report 15 (Re-spec 5 pass)

- Ticket: ENG-091 squash and merge commits carry a type badge and a context body
- Branch: eng-091-squash-commit-type-badge-and-body
- Tip: 89c7d982ec49c09a3694dec26866ba441ba9c198 (new commit on top of 3c189a9; 3c189a9 not rewritten)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-091-squash-commit-type-badge-and-body
- Base: origin/main (aa5e663)
- checkout.sh task: exit 0, "reused ... 3c189a9". Own-commit check skipped: the checkout had no `origin/<branch>` ref before the call (common.md Skips), and the tip did not change.

## Files touched

- `scripts/merge-message.sh` (new): `prepare` / `clean`, usage header with stdout forms, Source word rule, exit codes.
- `tests/acceptance/test_merge_message.py` (new): script cases, header check, Auto-merge prose check, allow.sh rule check.
- `commands/manage.md`: Auto-merge merge paragraph replaced by the prepare/ready/merge/clean sequence; "Commit message" subsection removed; badge-less title sentence; ready-state sentence; Decline line class preamble and `merge-failed` bullet widened; Batch gate step 5 and babysit GREEN wording; permission paragraph names `merge-message.sh` and fixes the stale `--with-merge` clause (spec-gate note a); Stale PR body step 4 -> step 3; Commits line points at `merge-message.sh prepare`.
- `agents/tech-lead.md`: step 4 `--title "<PR title>" --body ""`; step 5 title as `-f title=`; manager-supplied failure sentence; removed the sentence that applied step 3's stale-body handling to every step 5 PATCH.
- `scripts/allow.sh`: `Bash(bash $scripts/merge-message.sh *)` in the base rules; `merge-message` in the header's Always allowed list.
- `commands/upgrade.md`: Permissions check looks up `merge-message.sh` with `maxMergeRisk` set, no flag, plain `allow.sh` for a gap of only it, cost sentence.
- `commands/init.md`: base group names `merge-message.sh`.
- `CHANGELOG.md`: the branch entry rewritten for the whole branch.

## Tests run

- `python3 -m unittest test_merge_message` (in tests/acceptance): 19 tests, all pass.
- Also by file: `test_allow_coverage`, `test_manage_next_calls`, `test_checks_evidence` with the new file: 46 tests, all pass (test_allow_coverage covers the new prompt calls and rule without edits).
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 83 run, OK (21 skipped, discord.py absent locally).
- Full `commands.acceptance` not run (acceptance-test's).

Acceptance spec added: `tests/acceptance/test_merge_message.py`. `commands.acceptanceSetup` is empty. Command: `cd tests/acceptance && timeout 500 python3 -m unittest test_merge_message` (single-file form of `python3 -m unittest discover -s tests/acceptance`). Result: 19 tests OK.

Invariants the cases encode: rebase is a no-op (no gh call, no file, no output); squash/merge print exactly `subject:` and an absolute `body-file:` path named `pr-<pr>-merge-body-<k>.md`; subject is the title as read; summary skip rule per kind and the two-line cap; Source kinds whole-word and case-insensitive, deduped, fixed order, nothing copied; Pipeline milestone/docs/standalone; tier from the bold token; line order and trailer (given, absent, empty); no-id property over the file; CRLF body equal to its LF form and no `\r`; each preparation failure exits 1 with its `#12: <step> failed:` line, one line, no merge-body file; the ticket-read line holds no id or path; usage errors exit 2 with stderr, no stdout, no gh call, no file; clean removes only that PR's merge-body files, exits 0 when none, exits 1 naming the path; header names subcommands, line forms, Source rule, Exit 0/1/2; Auto-merge prose anchored phrases and order; plain allow.sh writes the rule.

Precondition asserts: the counter-failure and write-failure rows assert `reports/` is unreadable / unwritable before running; the CRLF case asserts the faked body holds `\r\n`.

## Pre-existing tests edited

None.

## Doc claims

- merge-message.sh header: "Reads only: it never creates, readies, merges, or edits a PR." — the only gh call is `gh pr view` (merge-message.sh `view=$(gh pr view ...)`).
- Header: "prepare with rebase: no gh call, no file, no output" — `[[ $method == rebase ]] && exit 0` precedes the gh call.
- Header: body order and omission rules — python block `out = summary + [""] if summary else []` ... `out += ["", trailer]`.
- Header: "The PR body is read with \r\n or \n line ends; no \r reaches the file." — `pr_body.splitlines()`; title via `splitlines()`; trailer with `\r`/`\n` is a usage error.
- Header Summary/Source/Merge risk/Pipeline rules — `skip`, `KINDS`, `re.I`, `section(lines, "Merge risk")`, pipeline block. "an `-rca.md` path, or RCA": the code uses `\bRCA\b` case-insensitively, which matches `-rca.md` since `-` and `.` are word boundaries (test row "rca path").
- Header: "clean: removes every reports/pr-<pr>-merge-body-<k>.md and no other file." — glob plus `^pr-$pr-merge-body-[0-9]+\.md$` filter.
- Header exit codes — `fail()` exit 1, python `fail` exit 1 relayed, `usage()` exit 2, clean `exit "$code"`.
- allow.sh header: "Always allowed: ... merge-message, ..." — `rules=(... "Bash(bash $scripts/merge-message.sh *)" ...)`.
- manage.md: "The script's header defines what it reads and the body file it writes." — header above.
- manage.md: "With `squash` or `merge` it prints both, and no merge with those methods runs without them; with `rebase` it prints neither" — script final `printf` / rebase exit; the "no merge ... without them" half is a manager instruction.
- manage.md: "plain `allow.sh` grants the `merge-message.sh` and `checks-evidence.sh` rules; `--with-merge` adds `gh pr ready` and `gh pr merge`" — allow.sh `rules=(...)` and `if $with_merge`.
- manage.md: "An auto-merge's commit message is the one `merge-message.sh prepare` writes (Auto-merge)." — Auto-merge exit-0 bullet.
- manage.md Stale PR body "(step 3)" — tech-lead.md step 3 holds the non-fast-forward rewrite and save.
- tech-lead.md: "a raw string field so gh does not read a title starting with `@` as a file" — gh `-f` vs `-F` semantics (ticket's Unverified assumptions cover the PATCH accepting `-f title=`).
- tech-lead.md: "(with `--body \"\"`, since gh run without a terminal needs both flags)" — ticket Unverified assumptions entry.
- tech-lead.md: "When step 3's rewrite PATCH fails, the stale-body file it saves holds the body only; the title needs no separate save." — manager-supplied text, verbatim.
- upgrade.md: "without the `merge-message.sh` rule the auto-merge's preparation call is denied" — manage.md Auto-merge prepare call.
- CHANGELOG entry: each clause maps to the diff above.

## Pinned outputs

None (no engine-returned values pinned).

## Bug ticket

Not a Bug (Chore). No regression-at-base run.

## Mutation checks

Runner: `/tmp/eng091-mut/mut.py` (outside the checkout; applies one break, runs the named test, checks the named rows or assertion messages fail with FAIL not ERROR, restores the file in `finally`). Final run: 101 breaks, 101 fail as named, 0 bad (`/tmp/eng091-mut/final.txt`). `git status` after the run showed only the intended changes, and the suites passed again afterwards, so every break was undone.

Script breaks (file `scripts/merge-message.sh` unless named) -> failing test [row]:
- rebase `exit 0` removed -> method test (rebase stdout); rebase writes a file -> rebase listdir; rebase calls gh -> rebase gh_calls; `merge` treated as rebase -> [merge]; body-file line dropped -> [squash]; relative path -> [squash] isabs; file not written -> [squash],[merge] isfile (in `prepared`); `merge-text` agent -> [squash],[merge] basename; `title:` label -> [squash],[merge] startswith; `--json body,title` -> gh call line.
- subject ` (#12)` suffix -> subject [both rows]; badge stripped -> [chore: ...]; badge added -> [no-badge title].
- Summary: drop `#\d` -> [pr reference],[issue line]; drop id prefix -> [ticket id]; `[QM]`->`[M]` -> [Q-number]; `[QM]`->`[Q]` -> [milestone id]; drop `.claude/code-factory` -> [factory path]; drop TASK-GRAPH.md -> [state file name]; `[:3]` -> [three keepable lines]; leading blank always -> [no summary section],[every line skipped].
- Source: drop GitHub issue -> [issue and discovery path],[shared kind listed once]; no dedupe -> [shared kind]; line always -> [no kind]; `design` without `\b` -> [designer],[inside a longer word]; drop design -> [design],[upper case word]; drop RCA -> [rca path],[lower case rca]; RCA without `\b` -> [inside a longer word]; drop discovery -> [issue and discovery path]; drop retro -> [retro]; retro without `\b` -> [inside a longer word]; review without end `\b` -> [reviewer]; drop tech-lead / implementer / spec-gate -> [tech-lead] / [implementer] / [every kind in list order]; drop owner / Q -> [owner] / [q-number]; owner without `\b` -> [inside a longer word]; no `re.I` -> [upper case word],[lower case rca]; KINDS reversed -> [every kind in list order].
- Pipeline: milestone branch off -> [milestone]; empty cell counted as milestone -> [docs]; `"Doc"` -> [docs]; `all`->`any` -> [mixed docs and chore].
- Merge risk hard-coded `low` -> test_merge_risk_tier.
- Trailer: never written -> [trailer]; `${6:-x}` -> [none],[empty]; `${6-x}` -> [none]; risk/pipeline swapped -> [trailer],[none].
- No-id: skip off -> summary assertion; Source text copied -> per-line forbidden assertion; ` ENG-091` in subject -> subject assertion.
- CRLF: `split("\n")` plus no `rstrip` -> test_crlf equality; test data `"\n".join` -> the `\r\n` precondition assert.
- Failures: PR read ignored -> [PR read]; empty title passes -> [title check]; profile not read -> [project profile read]; no-row check off -> [graph row lookup]; unreadable read returns "" -> [ticket read]; ticket path in detail -> [ticket read] no-path assertion; tier check off -> [merge risk read]; counter checks off -> [counter call]; write failure ignored -> [write]; bash `fail()` leaves a file -> [PR read],[counter call] no-file assertion; two-line fail output -> one-line assertion.
- Usage: `*)` falls through -> [no subcommand],[unknown subcommand]; `prepare:*` -> [missing method]; pr check off -> [non-numeric pr]; method check off -> [unknown method]; dir check off -> [missing project dir]; trailer check off -> [trailer with a line break]; `clean:*` -> [clean without pr]; usage on stdout -> stdout assertion; file written before arg checks -> [non-numeric pr] listdir assertion.
- Clean: glob widened, filter dropped -> only-this-PR test; rm skipped -> same; initial code 1 -> same; exit 1 only when none existed -> second-call assertion; failure `code=1` dropped -> failed-removal rc; path omitted -> failed-removal path.
- Header: `Exit 2:` reworded -> header test (one text of the header loop broken; the other texts share that one assertIn loop).
- allow.sh: rule removed -> allow test stdout; rule not written to settings -> settings assertion; header name removed -> header assertion.
- Test helper (checker self-tests): order append dropped (x2) -> test_order_breaks_are_caught; phrase check emptied -> test_each_dropped_phrase_is_missing.

Prose breaks (file `commands/manage.md`) -> failing reason in `test_auto_merge_states_the_merge_message_calls`:
- `prepare` renamed -> "the prepare call"; `gh pr ready <n>` inserted before prepare -> "prepare comes before gh pr ready"; clean call removed -> "the clean call"; `--subject` dropped from the merge flags -> "exactly when printed"; "exactly when" -> "whenever" -> "exactly when printed" (spec-gate note b); "whether it succeeded or failed" -> "when it succeeded" -> "clean runs after ..."; failed/denied-ready clause dropped -> "clean runs after ..."; clean call placed before the merge line -> "clean follows gh pr merge"; "a preparation failure" -> "retry" -> "a non-zero prepare exit is a preparation failure"; "runs neither ... nor" -> "runs `gh pr ready` but not" -> "a preparation failure runs neither call"; `merge-failed` -> `gate` -> "a preparation failure logs merge-failed"; `merge-message.sh` dropped from the permission paragraph -> "the permission paragraph names merge-message.sh".

Gaps stated plainly: the no-file assertion of the python-side failure rows (title, profile, row, ticket, tier) has no break of its own beyond the bash `fail()` break, which fails the bash-side rows; only one of the header test's listed texts was broken individually.

## Codegen, build, lint

- codegen: empty in REPO.md, not run. build: empty, not run.
- lint (`commands.lint` via run.sh): exit 0, shellcheck present (`/usr/bin/shellcheck`), no findings.
- `git diff --stat origin/main`: only the eight files above; no tool-made changes to revert.

## Invariant check

- Merging stays gated: upheld. `merge-message.sh` calls only `gh pr view`; `gh pr ready` and `gh pr merge` stay in manage.md Auto-merge prose; the prepare call runs before them and a failure skips both.
- Rules agree across agents: upheld. PR title in tech-lead.md only; merge line, `merge-failed`, and allow rules agree across manage.md, tech-lead.md, upgrade.md, init.md, and allow.sh. The open-PR pass step 5 ("Not qualified") names no merge failure, so it was left as is per Scope. common.md's no-PR-number rule untouched.
- Plugin paths stay portable: upheld; the new calls are `bash "${CLAUDE_PLUGIN_ROOT}/scripts/merge-message.sh" ...`.
- State upgrades are never skipped: not touched (no REPO.md field or state format change; reports/ already holds pr-<n> files).

## Unverified assumptions added

None. The script relies on `gh pr view --json title,body` output and CRLF bodies, both already in the ticket's list; the tests fake `gh`.

## Out-of-scope findings

- A merge-body file outlives its PR if the manager stops between `prepare` and `clean` (crash, session end): nothing sweeps `reports/pr-<n>-merge-body-*.md` later. Harmless to merging (it is not a stale-body pattern), but it accumulates. A follow-up could run `clean` in the merged/closed reconcile.
- manage.md open-PR pass step 5 ("Not qualified") never mentions a failed merge or preparation, though Auto-merge logs both under it; a wording follow-up could name them for symmetry with Batch gate step 5 and babysit GREEN.

## Status

`needs_review`.
