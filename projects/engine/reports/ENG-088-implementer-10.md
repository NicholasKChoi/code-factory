# ENG-088 implementer (report 10)

Status: **needs_review**

- Ticket: ENG-088 (batch gate simplify agent must run /simplify and prove it), first pass after Re-spec 3
- Branch: `eng-088-simplify-must-run-skill`, tip `9fa15660c40dbed0916de20b7df3584a70369f82`, base `origin/main` `aa5e663f3da15734ac36c22cbf09572279a7b463`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-088-simplify-must-run-skill` (new, so no pre-call record and no own-commit check were needed)

## Files touched

- `scripts/simplify-proof.sh` (new, 95 lines): the proof decision. Usage `simplify-proof.sh first|relaunch <report> <branch> <checkout> trim|skip ...`. Proof line `simplify-proof: <branch> skill|commit|no-change <value>`. Output lines `missing <branch>`, `rerun <branch>`, `rebase <branch>`, and `verdict pass|relaunch|stop`. Exits: 0 pass, 3 relaunch, 4 stop, 2 error.
- `scripts/allow.sh`: adds the plain-group rule `Bash(bash $scripts/simplify-proof.sh *)` and names `simplify-proof` in the header's "Always allowed" list.
- `commands/manage.md` Batch gate step 2: the brief requires the Skill tool and forbids a hand review; it adds the proof line form, a **Proof check** paragraph (tips recorded after each run, two call lines, four exit lines), and the relaunch paragraph. Step 3 now begins "(after the proof check passes)".
- `commands/init.md` Permissions: the "base, always" group names `simplify-proof.sh`.
- `commands/upgrade.md` Permissions check: `simplify-proof.sh` is added to the always-look-up list, to the no-flag list, and to the missing-rule cost sentence.
- `tests/acceptance/test_simplify_proof.py` (new): script cases plus `SimplifyProofAllowTest`.
- `tests/acceptance/test_manage_next_calls.py`: 9 `REQUIRED` rows for `## Batch gate` (3 brief rows, 2 call rows, 4 exit rows) and `test_proof_check_exit_lines_cite_the_script_header_codes`.
- `CHANGELOG.md` `## Unreleased`: one entry.

## Tests

Each acceptance spec file was run on its own with `cd tests/acceptance && timeout 300 python3 -m unittest <module>`, which is the single-file form of `commands.acceptance`. `commands.acceptanceSetup` is empty.

- `test_simplify_proof`: 12 tests pass.
- `test_manage_next_calls`: 6 tests pass.
- `test_allow_coverage`: 11 tests pass (the new manage.md call is covered by the new rule).
- `test_checks_evidence` and `test_upgrade_plan`: pass. Together with the three above, 50 tests ran OK.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 83 ran, OK, 21 skipped (discord.py is absent locally).
- The full `commands.acceptance` suite was not run; acceptance-test runs it.

Invariants the tests encode:
- The relaunch range starts at the lowest trimmed member that lacks proof and runs through the top. Inside the range, a member with proof and a member that was not trimmed are both marked `rebase`.
- A SHA counts only when it is an ancestor of the member's own branch.
- The relaunch run never yields a second relaunch.
- With no trimmed member the verdict is pass and no range is printed.
- Each proof kind is sufficient on its own. A `no-change` proof must name `/simplify`.
- A line for another branch does not satisfy a member.
- The four exit codes are distinct, and the expected codes are read from the usage header.
- Bad arguments exit with the error code.
- The always-allowed lists in allow.sh, init.md, and upgrade.md (3 parts) each name the script.
- The exit codes cited in manage.md equal the codes in the script header.

Pre-existing tests edited: `tests/acceptance/test_manage_next_calls.py`. I only added `REQUIRED` rows and one new test, which the ticket's Scope explicitly asks for. No existing assertion changed.

## Mutation checks

All were run with a throwaway runner. Each one applied one break, ran the module, required a non-zero exit with the named failure, and restored the file. The runner was deleted, `git status` was clean apart from the intended changes, and all specs pass afterwards.

Script (`scripts/simplify-proof.sh`), test `test_simplify_proof`:
- Range starts at index 0 (`range(missing[0], …)` changed to `range(0, …)`): `test_range_starts_at_lowest_missing_trimmed_member_and_runs_to_the_top` fails.
- Range starts at the first trimmed member: same test fails.
- `rerun` marks trimmed members instead of missing ones: the same test fails.
- Ancestry check replaced by `cat-file -e <sha>^{commit}`: `test_sha_on_another_branch_counts_as_missing` fails.
- Hex guard returns True: `test_sha_proof_cases [malformed]` fails.
- `returncode in (0, 128)`: `[unknown]` fails.
- SHA never verifies: `[the branch tip]`, `[below the branch tip]`, and `test_each_proof_kind… [commit]` fail.
- Tip equality instead of ancestry: only `[below the branch tip]` fails.
- `if run == "relaunch"` changed to `if False`: `test_missing_proof_on_relaunch_is_stop` fails.
- `trimmed and` dropped: `test_no_trimmed_member_passes_without_a_range` fails.
- Skill kind returns False: `test_each_proof_kind… [skill]` fails.
- No-change kind returns False: `[no-change]` fails.
- No-change returns True: `test_no_change_without_the_skill_name_is_missing` fails.
- Any branch's line counts: `test_report_without_a_line_for_a_trimmed_member_fails` fails.
- Header changed to "3 stop": `test_exit_codes_differ_and_an_unreadable_report_is_error` fails on its distinct-codes assertion.
- `fail()` exits 1: the unreadable-report assertion and the bad-argument rows fail.
- Unreadable message text changed: the `assertIn("cannot read report")` fails.
- Bad-argument rows, each with its own check removed: `[run marker]`, `[partial member]`, `[trim mark]`, `[checkout]`, and `[duplicate branch]` each fail alone.

Allow and docs, test `test_simplify_proof`:
- allow.sh rule removed: `test_plain_allow_adds_the_simplify_proof_rule` fails.
- Name removed from each part: the subtest for that part fails alone: `[allow.sh header]`, `[init.md base, always]`, `[upgrade.md always look up]`, `[upgrade.md no-flag list]`, and `[upgrade.md missing-rule cost]`.
- Cost sentence changed to "rule nothing happens": the exact-sentence assertion fails.

manage.md, test `test_manage_next_calls`. Each break failed `test_manage_holds_every_required_call_and_rule_in_its_section` with `Lists differ: ['<that row>'] != []`:
- Stop line without "nothing is pushed": "the stop exit line".
- Stop line saying "continue to step 3 suite": "the stop exit line".
- Relaunch call passing the `first` marker: "the relaunch proof check call".
- First-run call line renamed: "the first-run proof check call".
- Pass line: "the pass exit line".
- Relaunch line without "log an `issue:`": "the relaunch exit line".
- Error line: "the error exit line".
- Brief changed back to "run `/simplify`": "the simplify brief requires the skill".
- Hand-review clause removed: "the simplify brief forbids a hand review in the skill's place".
- Proof line form removed: "the brief gives the proof line form".

Exit-code equality, test `test_proof_check_exit_lines_cite_the_script_header_codes`:
- manage.md "Exit 4, stop" changed to "Exit 5": fails with `'stop': 5`.
- Header changed to "5 stop": fails.
- Header "2 error" changed to "2 failure": fails on the sorted-verdicts assertion.

Every break was undone, and no break was committed.

## Scenario record (criterion 2)

Base prose, `commands/manage.md` at `aa5e663` (Batch gate step 2):

> then run `/simplify` in each task checkout in order (quality only, never undoing a style-source or LESSONS rule, plus the comment bar from common.md), run only unit tests, … Record the new tips. The brief names the report, …

The base step 2 has no proof requirement and does not check the report. Step 3 Suite follows directly, so a report that quotes `/simplify` for A and describes a hand review of B and C lets the gate continue to suite.

Changed prose: see the `## Batch gate` diff. The key lines are:

> then invoke the `/simplify` skill with the Skill tool in each task checkout it trims, in order (reviewing the diff by hand is not a substitute; …
> - Exit 3, relaunch: run no suite, record the tips, log an `issue:`, and relaunch simplify once over the printed range with the relaunch call.
> - Exit 4, stop: record the tips and run no suite; every batch task stays `tested`, nothing is pushed, and the cause goes under Needs you naming each `missing` member.
> … Every other member in the range (the `rebase` lines) is only rebased onto the new tip below it, bottom-up, with the fork point and rebase steps above; members below the range are not touched.

Script output for the scenario. It ran in a scratch git repo with branches A to B to C stacked. The first report held `- simplify-proof: A skill Simplified 3 files: …` plus "Reviewed B and C by hand". The relaunch report held a proof for C only.

```
== first run   (first <r> A <d> trim B <d> trim C <d> trim)
missing B
missing C
rerun B
rerun C
verdict relaunch
exit 3
== relaunch run   (relaunch <r> B <d> trim C <d> trim)
missing B
verdict stop
exit 4
```

The range is B and C; A is untouched. Under the relaunch exit line the manager relaunches once. Under the stop exit line the batch stops with every task `tested` and nothing pushed. In this scenario both B and C still lack proof, so both rerun rather than C being rebase-only. C gets rebased onto B's new tip by the step 2 rebase order that the relaunch paragraph keeps.

## Doc claims

- allow.sh header: "Always allowed: … discovery, simplify-proof, question-bot start …". Backed by the `scripts/allow.sh` `rules` array entry `Bash(bash $scripts/simplify-proof.sh *)` and by `test_plain_allow_adds_the_simplify_proof_rule`.
- init.md: "base, always: … `discovery.sh`, `simplify-proof.sh`, …". Backed by the same rules entry, which needs no flag.
- upgrade.md:
  - "Always look up … `simplify-proof.sh` …" is an instruction to the agent.
  - "none for … `simplify-proof.sh` … (`allow.sh` grants these without a flag)" is backed by the allow.sh rules array.
  - "without the `simplify-proof.sh` rule the batch gate's proof-check call is denied" is backed by the manage.md call and the headless deny behavior that upgrade.md already states.
- manage.md, all backed by the `scripts/simplify-proof.sh` header and code:
  - The proof line form and kinds match the header and the `PROOF` regex.
  - `trim|skip` matches the `mark` check.
  - The `rerun`/`rebase` lines match the final loop.
  - The exit codes 0/3/4/2 match `sys.exit` and `fail()`. Any other non-zero exit can come from a python exception or a git timeout.
  - "The script returns pass or stop on the relaunch run, never a second relaunch" matches the `if run == "relaunch": … exit(4)` branch.
- Script header:
  - "A `commit` proof verifies only when `git -C <checkout> merge-base --is-ancestor <SHA> <branch>` exits 0" matches `verified()`. That function also requires 7 to 40 hex characters first; a SHA failing that check counts as missing, which is consistent with "only when".
  - "A `no-change` proof must contain `/simplify`" matches `verified()`.
  - "A line for a branch that is not a trimmed member is ignored" matches `proofs.get(branch)`, which is used only for trimmed members.
- CHANGELOG entry: each clause maps to the diff above. The `/code-factory:allow` command named in the ticket does not exist, so the entry says "rerun `scripts/allow.sh`".

## Codegen, build, lint

- codegen and build are not set.
- `commands.lint` passes: `bash -n`, `py_compile`, and `shellcheck -S warning` (shellcheck is installed, so it really ran).
- `git diff --stat origin/main` touches only the 8 files above, with no tool noise.

## Invariant check

- Rules agree across agents: the simplify brief, the always-allowed set, and the exit mapping are stated consistently in allow.sh, init.md, upgrade.md, and manage.md. I grepped commands/, agents/, pipelines/, references/, README.md, and docs/guide.md for other statements of the brief, the report contract, or what follows it. The Gate order row, "Record the new tips", and Recorded PR head's `branchTip` note all still agree. No other statement of the brief exists.
- Merging stays gated: the script reads the report and runs only `git merge-base --is-ancestor`. It makes no gh call, no push, and no PR action.
- Plugin paths stay portable: both new calls use `bash "${CLAUDE_PLUGIN_ROOT}/scripts/simplify-proof.sh"`.
- Step 2's fork point, rebase command, abort and failure handling, and skipped-trim text are unchanged. Only the brief's opening clause changed, and the new text is appended.

## Unverified assumptions added

None. The script runs real git in its tests, and the Skill-tool assumption was already listed in the ticket.

## Out-of-scope findings

- `commands/upgrade.md` lines 31 and 39 were already over 100 columns before this change, and adding a name made them longer. This is cosmetic.
- The ticket and the CHANGELOG convention mention `/code-factory:allow`, but no such command exists in `commands/`.
