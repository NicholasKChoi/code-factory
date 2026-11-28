# ENG-166 spec gate (report 2)

Verdict: READY

ticket-lint (graph + spec, origin/main): no errors, no warnings.

Checks run against origin/main: scripts/pr.sh (body subcommand, usage, exit codes), agents/rebase.md Bookkeeping step 2, tests/acceptance/test_pr.py (PrCase.gh fake), scripts/allow.sh, docs/guide.md, grep of footer/stackMarker/pr.sh across agents, commands, pipelines, references, docs, README, tests.

Findings by item:
- Scope is grounded. The quoted rebase.md text matches the base. `pr.sh body` is the style model. allow.sh already covers pr.sh under --with-prs.
- Criteria are observable. No search criteria over code and no stale counts. Existing tests that touch pr.sh usage: only a bad-sha usage test; allow tests are by script name, unaffected.
- Risk standard is right: pr.sh and rebase.md are not in criticalPaths or strongModelTriggers.
- Docs: docs/guide.md rebase row ("repairs PR bases, footers") and the PR row (lists pr.sh) are already true. No other statement of the footer-repair procedure outside rebase.md. tech-lead.md step 6 is a whole-body write and is unaffected.
- No rule exceptions added; no input-validation threshold issue (CLI args, 4 fields).

Notes (non-blocking):
- The `footer` case must skip or adapt the shared `[[ -d $project ]]` check and the `ids` handling in pr.sh. The subcommand takes no project dir.
- Read the body with `--repo`/`--hostname` from the `<host/owner/repo>` argument. The current rebase.md call omits both.
- The ticket does not say how the body and footer are joined when the body lacks a trailing newline and the marker is absent. The implementer should pick one rule and test it. Criterion 2 only requires the original text unchanged above the footer.
- The PrCase.gh fake returns one output for every call. The footer tests need a fake that returns a configurable body for `pr view` and records the PATCH body file contents. The ticket already anticipates this.
