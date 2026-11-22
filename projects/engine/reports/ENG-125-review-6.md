# ENG-125 review 6

- Branch: eng-125-mutation-checks-in-scratch-checkout, tip d2cf731539146e28604989db321fe26968f3a859
- Base: origin/main (diff `git diff origin/main...HEAD`, one commit)
- Mode: full review (no prior review of this task)
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None blocking. The notes below list two gaps in the ticket's prescribed record that a follow-up could close.

## Acceptance criteria

1. common.md Tests states scratch of the task branch, never the task checkout, scratch removed afterward, non-zero `scratch` exit in each role's own blocked verdict with the script's message: **pass** (references/common.md:202-206).
2. Both agents run checks in `mutate-<id>`; neither still tells the agent to break and undo in the task checkout: **pass** (implementer.md:77-78, acceptance-test.md:77-78; "undo"/"Never commit a break" gone, grep finds no other "undo" of a break).
3. Scratch tree matches task checkout for every listed path, deletions and renames included, committed before the first break: **pass** (implementer.md:83-87, acceptance-test.md:83-88, which also names the uncommitted tests).
4. Provisioning (own install, codegen when set, acceptanceSetup when set for a spec, all via `run.sh <scratch>`), task-checkout deps forbidden, unprovisionable scratch a stop in own vocabulary, no `regress-<id>` citation as the model: **pass** (implementer.md:88-94 `blocked`; acceptance-test.md:89-95 BLOCKER; neither cites `regress-<id>`).
5. Reset each break before the next: **pass** (step 4 in both).
6. Status listing and tracked-diff hash before and after, Report back gives both and says they match; ENG-124 per-choice alternative naming present: **pass** (implementer.md:167-171, acceptance-test.md:113-117).
7. No agent, command, pipeline, reference, or doc made untrue: **pass**. Grepped agents/, commands/, pipelines/, references/, docs/, README.md for mutation/mutate/undo/break. review.md:44,175 and spec-gate.md:89 only consume the record. common.md Processes (line 137) still holds. ticket.md:182-184 runs its own check in a `ticket-<id>` scratch (see note 3).
8. `python3 -m unittest discover -s bot/tests`: **pass**. I ran it: 114 run, OK, 37 skipped (no discord.py). `tests/acceptance` was not run; acceptance-test owns that suite. The diff touches no test, script, or code file, so that suite's result cannot change. No test asserts prompt wording.
9. No INVARIANTS.md regressions: **pass** (below).

Chore check: prompt prose only. No pre-existing test assertion changes, and no behavior the factory's owner sees changes beyond agent procedure.

## Invariants touched

- Rules agree across agents (agents/**, references/**): **holds**. Each of these reads the same in common.md and both agents:
  - where the check runs;
  - the scratch argument shape, which matches review.md Setup line 21;
  - remove as deferred cleanup;
  - the failed-scratch verdict: `blocked` for the implementer and BLOCKER for acceptance-test, matching common.md Checkouts.

  The CHANGELOG entry matches the whole branch diff.
- Merging stays gated: **holds** (no gh calls added).
- Plugin paths stay portable: **holds**. The added calls use `${CLAUDE_PLUGIN_ROOT}/scripts/checkout.sh`. The short `checkout.sh remove` and `run.sh <scratch>` forms match ticket.md:184 and are not absolute paths.

## spec-checklist / REPO.md Review checklist

- Contracts: verdict words unchanged. Scope: no Out-of-scope work, no script, no wording test. Naming: OK.
- Every diff: no REPO.md field or state format change, so no migration is needed. CHANGELOG `## Unreleased` has the entry. The cross-agent rule grep is done (criterion 7).
- Engine prompts: each step has an owner: the implementer or acceptance-test runs `checkout.sh scratch/remove` and `run.sh`. Inputs: `$PROJECT_DIR`, `<branch>`, and `<id>` are in both agents' launch prompts. The scratch fetches the task branch from the task checkout, so a local-only branch resolves. allow.sh:51 already allows `checkout.sh *`, and `run.sh` falls under `--with-run` the same way as existing calls. Nothing writes `.git/worktrees`.

## Lint

`commands.lint` exit 0, no output, so shellcheck ran clean. No script changed.

## Review bot

REPO.md has no `reviewBot` block; skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

1. **The tracked-diff hash misses untracked file contents.** implementer.md:80-82 and acceptance-test.md:80-82 use `git diff --binary HEAD | git hash-object --stdin` plus `git status --porcelain`. Mutation runs before the implementer's commit (Unit tests comes before Clean before handoff and Commit), so a new production file is untracked (`??`) at record time, and its contents are in neither record. A break written by mistake into the task checkout's copy of a new file therefore leaves both records identical. That is the slip this guard exists to catch. The test runs in the task checkout catch it only when a test fails on that break. The ticket prescribes "a hash of its tracked diff", so the code matches the contract. This is a spec follow-up. Direction: add a content hash of untracked files, for example `git ls-files -o --exclude-standard -z | git hash-object --stdin-paths` (with `-z` handling), or hash through a temporary index.
2. **The pipe in the record fails open.** In a wrong directory, `git diff ... | git hash-object --stdin` hashes empty input and exits 0, so a failed before-record and a failed after-record match. common.md Checkouts' own-commit check uses `set -o pipefail &&` and says a failed command fails the check. Prefixing `set -o pipefail &&` and using `git -C <task checkout>` would match it.
3. **ticket.md and the new common.md sentence differ in scope.** common.md:202 says "A mutation check runs in a scratch checkout of the task branch", but ticket.md:182-184 runs a mutation check in `ticket-<id>` at a `<ref>` before any task branch exists. Both keep breaks out of any task checkout, and ticket.md is the more specific rule, so no agent should be misled. Wording such as "a mutation check on a task's tests" would remove the overlap.
4. **Steps 1-5 do not say what happens when the before and after records differ, or where a surviving test is rewritten.** Rewriting it in the task checkout between steps 1 and 5 makes the records differ by design. Reading steps 1-5 as one round, with rewrites made after step 5 and followed by a new round, works, but the prose leaves it implicit. The ticket does not decide it either.
5. Step 2 has no path for an empty status listing, where `git commit` reports nothing to commit. The agent can skip the commit, which is harmless.

## Coverage

- Files reviewed:
  - CHANGELOG.md
  - agents/implementer.md (whole Unit tests and Report back)
  - agents/acceptance-test.md (whole file)
  - references/common.md (Tests, Processes, Checkouts)
- Cross-read:
  - agents/review.md Setup
  - agents/ticket.md:170-185
  - agents/spec-gate.md:84-95
  - scripts/checkout.sh header (scratch semantics)
  - scripts/allow.sh rules
- Not run: the acceptance suite (owned by acceptance-test; no test, script, or code changed).
- REPO.md checklist: the Scripts, Bot, and Hook sections do not apply.
