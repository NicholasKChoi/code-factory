# Simplify pass: batch ENG-160 / ENG-173

Trimmed member: eng-167-rebased-pr-restarts-babysitting (scope: d5d9078 and dc19b2a on top of 0793c9f).

Read references/common.md, REPO.md styleSources (CLAUDE.md, references/common.md, commands/upgrade.md) and LESSONS.md. Invoked /simplify with 4 parallel review agents (reuse, simplification, efficiency, altitude).

Outcome: no edits applied, no commit. Every finding was either a nit or would change behavior or the script's contract:
- Header comment of scripts/babysit-start.sh: kept, because LESSONS.md requires a script ticket to state stdout forms, exit codes, and caller behavior.
- Fewer checkpoint shape checks, Python rewrite, dropping the sha argument or `--in-flight`: change behavior or the tested contract.
- manage.md prose merges: the sentences state rules, exceptions, or pointers, so they stay.
- Duplicate helpers (`field`, `valid_branch`, sha regex) exist in several scripts with no shared library; extraction is outside this diff.
- Efficiency nits are a few milliseconds per call.

simplify-proof: eng-167-rebased-pr-restarts-babysitting no-change /simplify reviewed the two commits and changed nothing, since every finding was a nit or a behavior or contract change.

Not trimmed (skipped, untouched): eng-160-run-pass-parallel-cap-test-deterministic, eng-173-document-acceptance-teardown-rule.

Final tips:
- eng-160-run-pass-parallel-cap-test-deterministic: 64e6712e6967264fab781d6429daabe66479899e
- eng-167-rebased-pr-restarts-babysitting: d5d9078dbecb1a56f77c7f930ebc6fe7404a5a5f
- eng-173-document-acceptance-teardown-rule: 818db06b9b8ac09d4759d7e898d8a919c6e0ff75

No tests run (no change). Nothing pushed.
