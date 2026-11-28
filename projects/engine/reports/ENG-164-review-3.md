# ENG-164 review 3

Verdict: APPROVE. Branch eng-164-scratch-subdir-per-agent, tip 34fcdb8.

## Blocking findings
None.

## Acceptance criteria
1. common.md states the subdirectory-per-agent-and-id rule: pass (references/common.md:69-73, `implementer-<id>`, mkdir -p, no root or bare relative path, fallback to a checkout dir when no scratchpad is set).
2. No contradicting statement: pass. A grep of agents/, commands/, pipelines/, references/, docs/, README.md for scratchpad and scratch file found only research.md:23 (now `research-<id>` subdirectory) and suite.md:24-27 (`<scratchpad>/suite-<batch>/unit.log`, subdirectory created first, fallback dir under $TMPDIR or /tmp). review.md "scratch dir" means the scratch checkout and stays as is.
3. CHANGELOG Unreleased entry: pass.
4. No test added or edited: pass (the diff is 4 prose files).
5. INVARIANTS: Rules agree across agents holds (all three statements agree). Merging stays gated and Plugin paths stay portable are untouched (no PR step, no absolute plugin path).

Chore check: no owner-visible behavior change and no test assertion changed. Mutation and Bug records do not apply.
Doc claims: the implementer's list matches the edited text. I read each sentence against the surrounding rules and found no contradiction.
Lint: `bash -n` on the scripts passes. The diff touches no script, so I did not run the full lint or shellcheck.
Review bot: REPO.md has no reviewBot block, so I skipped it.
UI inspection: not applicable.

## Non-blocking notes
- agents/suite.md:27: the line is much longer than its neighbours (about 140 characters, where the file wraps near 100). Rewrap it.
- CHANGELOG.md:5: a blank line separates the new entry from the entries below it, which are contiguous. Remove it.
- The common.md fallback, "a dir in your checkout", sits against suite.md's rule not to write logs inside the scratch checkout. That tension existed before this change, and suite.md carries its own fallback.

## Coverage
Reviewed all 4 changed files plus the grep above. Tests and acceptance were not run (prose only; the implementer's acceptance run timed out and records no result).
