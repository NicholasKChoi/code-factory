# PR 256 rebase

Branch eng-183-allow-rules-single-source rebased onto origin/main (691e430). New head 57c5a863c01704241efe5c8cca0533e151f1ba7e (was 671d64c), 2 own commits, base main, force-pushed with lease. Footer unchanged (standalone, no stack).

Conflicts in commands/init.md, commands/upgrade.md, scripts/allow.sh. Resolved by keeping the PR's version (allow.sh rules array as single list, `--print`), then re-adding main's new `decided.sh` rule to the array and its cost line to upgrade.md. Every other main-added script was already in the array.

Verified: bash -n and shellcheck -S warning on allow.sh clean. Acceptance tests test_allow, test_checkout, test_checks_evidence, test_merge_message, test_upgrade_plan all pass.
