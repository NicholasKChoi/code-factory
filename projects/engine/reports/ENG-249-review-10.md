# ENG-249 review 10

- Branch `eng-249-manage-drive-next-checkouts-pointers`, tip `2ffa407b4f9a45beab06af6c49f0aab39ab354ba`. Base `origin/main` `2489f11`. Not stacked. Type Chore. This is a full review (Rework 2, after review 8 bounced `67e8e89`).
- Diff: `commands/manage.md` only, 53 insertions and 139 deletions. It was 178,617 B at the base and is 170,616 B at the tip: 8,001 B smaller, 1 B over the 8,000 B floor.

## Blocking findings

1. `commands/manage.md:914-915` (Checkouts, the `clean` paragraph; cut in rework commit `2ffa407`) - contract (text) - The rework cut "No step removes `.claude/worktrees` entries or runs `git worktree prune`." to offset the bytes. Implementer report 9 says the `checkout.sh` header holds it ("clean never prunes or writes the code repo"). That header line only says what `clean` does. The cut sentence is a rule on the manager: no manager step deletes `.claude/worktrees` entries or runs `git worktree prune`.
   - `grep` over `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, `README.md`, and `scripts/` finds `.claude/worktrees` nowhere at the tip.
   - `git worktree prune` appears only in `checkout.sh`'s header and in its printed `cleanup:` line.
   - The manager does not load common.md's Shell commands rule ("Never `rm` ... anything outside your own checkout").

   So this sentence was the manager's only statement of the rule. That fails criterion 5 and the Scope rule that "a sentence that is another reader's only statement of a rule stays".

   Trace: `clean` prints `cleanup: 2 stale worktree admin dir(s) in <repo>/.git/worktrees; from a normal shell run: git -C '<repo>' worktree prune`.
   - At the base, the manager logs it and leaves the prune to the owner, because no step runs `git worktree prune`.
   - At the tip, nothing the manager reads forbids it from running the printed command itself. In a drive pass, that is an unlisted Bash call that writes `.git/worktrees`: it is denied, or it waits for approval.
   - Nothing at the tip forbids deleting stale `.claude/worktrees` entries left by an earlier `isolation: worktree` launch either.

   Direction (text): restore the sentence verbatim, and offset its 74 B with two cuts. Each repeats, inside Checkouts, what the section's first paragraph already says.
   - (a) Restore `:914-915` to: "`remove failed` is deferred cleanup; `legacy worktree` is the legacy handoff below. No step removes `.claude/worktrees` entries or runs `git worktree prune`." (+74 B)
   - (b) `:901-902`: replace "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below; the header of `checkout.sh` states every exit." with "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below." (-47 B). Kept facts: exit 1 is deferred cleanup; exit 5 is the legacy handoff. The pointer to the header for every exit stays in `:872-873`.
   - (c) `:872-873`: replace "The header of `checkout.sh` is the contract for what `task`, `scratch`, `fetch`, `remove`, and `clean` do." with "`checkout.sh`'s header is the contract for each subcommand." (-47 B). Kept fact: the `checkout.sh` header is the contract for every subcommand, which also covers `convert`.

   Net: -20 B, so `commands/manage.md` ends at 170,596 B, 8,021 B under the base and within the 170,617 B limit. Add (a) to the report's kept list, and add (b) and (c) to the cut list as rules stated twice in `manage.md` (Checkouts' first paragraph holds both).

## Rework fixes (Rework 2)

- Design handoff sentence (`:1382-1384`): landed verbatim. "run it (reachable from a phone through Remote Control, docs/guide.md), and the milestone's design conversation, whose polls are answered in that session, as what waits on it" matches base `:1425-1426` byte for byte.
- Offsetting cut of at least 74 B of a passage a script header holds: the cut is 74 B, but the header does not hold the rule (finding 1).

## Acceptance criteria

1. pass: 8,001 B smaller than at `2489f11` (178,617 to 170,616; implementer report 9 records the SHA and both counts). `test_load_budget.py` ran 4 tests, OK. The finding 1 fix leaves the file at 170,596 B.
2. pass (allow-coverage): `test_allow_coverage.py` ran 19 tests, OK. No test file is in the diff, so no assertion was edited. The full suite is acceptance-test's to run; the Chore check below stands in for it.
3. pass. The Fresh-session loop points to the `drive-loop.sh` header, Mode `next` to `next.py`'s docstring, Checkouts to `checkout.sh`'s header, and the Pass driver to `run-pass.py`. Review 8 checked these against each header, and the rework does not change them.
4. pass: everything Scope keeps is present. That includes Handoffs with the design item restored, the pick-to-stage table, the terminal conditions, the retro handoff call, the `next.sh` call and `pick:` handling, the Retro trigger call, the scratch-name table, `clean` and `cleanup:` logging, the legacy handoff, and the `blocked` rules.
5. fail (finding 1): the rework's cut of the `.claude/worktrees` / `git worktree prune` rule is held by no header or other statement the manager reads. The other cuts are held as review 8 found.
6. pass: the `#` headings are identical at the base and the tip. The cited headings (Fresh-session loop, Mode: drive, Handoffs, Open-PR pass, Mode: next, Checkouts) all exist.
7. pass: `git diff --stat origin/main...HEAD -- scripts agents pipelines references bot tests` is empty.
8. fail on "Rules agree across agents" for finding 1. The other invariants hold.

## Invariants touched

- Rules agree across agents: does not hold, because of finding 1. With the cut, the manager's rule that the prune belongs to the owner, and that `.claude/worktrees` is left alone, is stated nowhere.
- Merging stays gated: holds. The diff adds no `gh pr create`, `ready`, or `merge` call.
- Plugin paths stay portable: holds. The only shown path is `${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`.
- State upgrades: not touched.

## Chore check

There is no script or test change. Finding 1 removes a manager prohibition, which can change what a manager does on a stale-admin-dir `cleanup:` line. The text fix restores it, and the ticket stays a Chore.

## Bot reconciliation

REPO.md has no `reviewBot` block, so I skipped this section.

## Lint

I ran `commands.lint` through `run.sh` in the review scratch: `bash -n`, py_compile, shellcheck, allow-coverage (19 OK), load-budget (4 OK), and migration-check. It exited 0 with no issues.

## Mutation record

`mutation-items.sh check <task checkout> origin/main ENG-249-implementer-5.md ENG-249-implementer-7.md ENG-249-implementer-9.md` exited 0 and printed nothing. The diff adds or changes no test item.

## UI inspection

Not run: `commands.preview` is empty, and the diff changes no browser UI.

## Non-blocking notes

These are carried over from review 8:
- The fingerprint list sits in `drive-loop.sh`'s `fingerprint()` comment, not in its header.
- The `/loop` advice is dropped.
- "or summary" is dropped at `:1122`.
- `:1335`: "its header says why" is one hop past `next.sh`.
- The commit subjects use `docs:`.

## Coverage

- Reviewed the whole `commands/manage.md` diff against the base, and the rework delta `67e8e89..2ffa407` line by line.
- Read the cut against:
  - the `checkout.sh` header (lines 1-104) and its stale-admin-dir printer (`:828-843`);
  - the history of the sentence (`9caa17e`, `b61eace`);
  - a grep for `.claude/worktrees` and `worktree prune` over the repo.
- Applied the REPO.md Review checklist sections Every diff and Engine prompts. Scripts, Bot, Hook, and Shared code are not touched. No LESSONS.md entry applies. No REVIEW.md exists.
- I relied on review 8's reading of design/M6.md and the script headers for the sections the rework did not change.
- Not run: the acceptance suite (acceptance-test's job).

## Required fixes

- [ ] commands/manage.md:914 - (text) Restore the sentence after "`legacy worktree` is the legacy handoff below." so it reads "`remove failed` is deferred cleanup; `legacy worktree` is the legacy handoff below. No step removes `.claude/worktrees` entries or runs `git worktree prune`." Offset its bytes with the next two items. List this sentence as kept in the report, and list those two cuts with "stated twice in manage.md; Checkouts' first paragraph holds it".
- [ ] commands/manage.md:901 - (text) Replace "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below; the header of `checkout.sh` states every exit." with "Exit 1 is deferred cleanup and exit 5 is the legacy handoff below." Keeps: exit 1 is deferred cleanup; exit 5 is the legacy handoff.
- [ ] commands/manage.md:872 - (text) Replace "The header of `checkout.sh` is the contract for what `task`, `scratch`, `fetch`, `remove`, and `clean` do." with "`checkout.sh`'s header is the contract for each subcommand." Keeps: the `checkout.sh` header is the contract for every subcommand. The file then ends at 170,596 B, at most 170,617 B.

## Verdict

verdict: REQUEST_CHANGES
tip: 2ffa407b4f9a45beab06af6c49f0aab39ab354ba
text-only: yes
