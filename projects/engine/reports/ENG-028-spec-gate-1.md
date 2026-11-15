# ENG-028 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Scope vs criterion 4 (contradiction on the CI-detection rule) - Scope says init checks "Actions workflows, plus the CI configs it read for `commands`". Criterion 4 says the rule "matches the one the `babysit` default uses". At origin/main, `commands/init.md` line 75-76 defines babysit as "Default true when CI runs GitHub Actions, false when there are no Actions workflows", which is Actions only. A repo with only CircleCI or Jenkins configs has CI, so the warning would not fire under Scope, yet babysit would default false there. An implementer must guess which rule wins. Proposed fix: pick one. Either (a) define "repo has CI" once in init.md as "Actions workflows or another CI config found while drafting `commands`" and use it for both `babysit` and this warning, which changes the babysit default and needs a CHANGELOG line, or (b) keep Actions-only for both and drop "plus the CI configs" from Scope. The criterion should then read "the `babysit` default and the warning read the same stated CI-detection sentence in init.md".

## Notes

- Source cites BACKLOG.md line 19 (GitHub #45); no "#45" or "no CI checks" text exists in the engine BACKLOG.md now. The line has likely moved or been consumed. Cite the GitHub issue only.
- Scope should say what REPO.md holds until the owner answers (`requireChecks` stays true, the template default). The warning and question live in the Confirm reply, so the owner's answer arrives after the write.
- Docs check: `requireChecks` appears only in `templates/REPO.md:77` and `commands/manage.md:797`; `docs/guide.md` and `README.md` say nothing about init's autoMerge prompt. Criterion 5 is therefore satisfied already; it is fine as a doc-wording search.
- Invariant "Rules agree across agents" is named and relevant (`commands/**`). Risk low is correct: no critical path or strong-model trigger. Other checks (open questions, contracts, size, diagrams, On merge, input validation, unverified assumptions: `gh pr checks` exiting non-zero with no checks is stated in `scripts/ci-wait.sh` header, so no extra assumption) pass.
