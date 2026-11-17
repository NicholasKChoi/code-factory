# ENG-078 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main (5b13349). Scope files exist (push.sh, code-repo.sh, allow.sh, upgrade.md, fixture.py ScratchCase, manage.md step 0.2 "Merges" and the drive reconcile reference). The REPO.md Conventions bullet being rewritten exists. Risk standard is right (no criticalPaths hit). Invariants none, no open questions, no schema input, Unverified assumptions none is fine (tests run real git).

## Gaps

1. Docs (check 11) - Scope names only upgrade.md's "script lookup list and the allow.sh flag text". Adding a base-group rule also makes these untrue, and the ticket does not list them:
   - `scripts/allow.sh` header, "Always allowed:" list of scripts (`tests/acceptance/test_checks_evidence.py` asserts the header names checks-evidence, so the repo treats this list as maintained).
   - `commands/init.md` Permissions, "base, always:" bullet (names next.sh, fold-knowledge.sh, discovery.sh, question-bot.sh start).
   - `commands/upgrade.md` Permissions check: the sentence "the other five still run" (count goes stale once the lookup list grows; reword without a count), the "none for next.sh, ..." flag sentence, and the "What each missing rule costs" sentence (without the pull-main.sh rule the manager's pull call is denied).
   Fix: add these to Scope; state "no stale count of looked-up rules remains" instead of a number.

2. Testable criteria (check 2) - `tests/acceptance/test_allow_coverage.py` scans commands/agents/pipelines/references for `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` calls and fails when no allow.sh rule covers one. The new manage.md prose calls `pull-main.sh`, so the rule and the call form must match (`bash "${CLAUDE_PLUGIN_ROOT}/scripts/pull-main.sh" ...`, no `timeout`/`env`/VAR= prefix). Add a criterion: the allow-coverage test passes with manage.md calling pull-main.sh, and a plain allow.sh run prints the pull-main.sh rule.

3. Testable criteria (check 2) - "a skip naming the reason" and "a pulled result naming the old and new tip" have no pinned shape, so tests could only grep guesses. Acceptable if stated as a property: the line begins with a stable status word (pulled / current / skipped) and a skip line names the reason; the test asserts the status word plus the reason category, not full text. Add that sentence. Also the criterion should say which args manage passes as `<path in code repo>` (the project/state dir or code checkout; code-repo.sh accepts any) so manage.md prose is not guessed.

4. Criterion 6 (manage.md) - "the handoff names why" and the existing handoff rule currently live only in REPO.md Conventions (no pull handoff prose exists in commands/ or agents/; I grepped). So Scope's "look for other prose ... and fix it" finds none; the manage.md edit is new text. Say so, and say when the manager runs pull-main.sh relative to the "main checkout HEAD is not the new base tip" test in the Conventions bullet (run the script whenever a plugin dir changed; it reports already-current when nothing to do, with no handoff).

## Notes

- Guards: the criteria test only a merge in progress; rebase, cherry-pick and bisect states are in Scope but untested. "A test fails if any guard is removed" covers the listed cases; consider adding rebase/bisect rows to the table (one parametrized test).
- Local main checkout was 18 commits behind origin when I read; irrelevant to the ticket but shows the need.
- On merge field format is valid.
- Scratch checkout not needed; none created.
