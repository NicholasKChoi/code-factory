# ENG-138 spec gate (report 2)

Verdict: READY

Lint (`ticket-lint.py` against origin/main): no errors, no warnings.

## Checks
- Grounded scope: `scripts/allow.sh` (always-allowed header list and the `rules` array), `references/common.md` Tests steps 1 and 5, `agents/implementer.md` and `agents/acceptance-test.md` Mutation checks bullets, `scripts/simplify-proof.sh` and `scripts/discovery.sh` exemplars, `tests/acceptance/test_lock.py` and `fixture.py` `ScratchCase` all exist. The wording "status listing and tracked-diff hash" is present in both agent files at the base and on ENG-129's tip (ENG-129 does not touch it), so the edit is needed and correct.
- Docs: grep for `porcelain`, `tracked-diff`, `hash-object`, `status listing` across agents, commands, pipelines, references, docs and README finds only the three files Scope lists. `agents/suite.md`'s `git status` step is a different thing and is declared out of scope.
- Allow rule: `test_allow_coverage.py` collects every `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` call in prompt files and requires a matching rule, so the new call in `common.md` fails the test unless the rule is added. The criterion is real, and the implementer must call it as `bash ${CLAUDE_PLUGIN_ROOT}/scripts/tree-record.sh <dir>`.
- Invariants: the three listed are right. The "Rules agree across agents" paths are covered by the three doc files.
- Risk `standard`: `allow.sh` and `common.md` are not in `criticalPaths`, and no trigger applies. The script is read-only. Item 16 does not apply.
- Item 17: no exception clause is added.
- Open questions: none. Unverified assumptions `none` is right, since git is the only dependency and it runs for real in the tests.
- Dependency: ENG-129 reworks the same Mutation checks bullets. The ticket says "as ENG-129 leaves it", so it is handled.

## Notes (non-blocking)
- Scope says a failed script call is reported as `blocked`. The acceptance-test agent's verdict is BLOCKER (common.md step 3 says "the role's own blocked verdict"). Phrase step 1 the same way.
- Criterion 3's "failed `git diff` upstream of the hash" is only reachable in a valid work tree. A repo with no commits makes `git diff HEAD` fail while `git status` succeeds. The implementer should use that case. A non-repo directory fails at `git status` first and does not exercise `pipefail`.
- The hash should cover untracked paths and contents, and it should not modify the index (no `git add -N`). That keeps the script read-only, as the Merging-stays-gated invariant argument assumes.
- Criterion 5 is a doc-wording check. Keep it a reviewer check, not a unit test (CLAUDE.md forbids tests asserting wording in agent files).
