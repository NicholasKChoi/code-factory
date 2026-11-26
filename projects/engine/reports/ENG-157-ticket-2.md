# ENG-157 ticket re-spec 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-157-drive-pass-sandbox-network-allowlist.md

## Summary

"Let drive passes reach the model API from a sandboxed session" (Bug, scripts, high risk, about 85 LOC, no dependencies). `allow.sh --with-network` merges `api.anthropic.com` into `sandbox.network.allowedDomains`. `drive-loop.sh` stops after the first failed pass whose final result event reports `ERR_PROXY_TUNNEL`, and names the fix. The criteria cover the flag in the repo and `--user` files, merge rather than replace, idempotent reruns, malformed `sandbox` types, the no-flag shape, the proxy stop, the string outside the result event still being retried, the existing failure cases, docs, the changelog and shellcheck.

## Findings folded in

1. Detection: Scope now says the loop reads only the result text of the failed pass's last `result` event (the event `summarize` keeps). Tool, assistant, user and non-JSON lines do not count, and a pass with no result event takes the ordinary retry path. A new `(respec 1)` criterion covers a failed pass that carries the string only outside the result event: it is retried once, and the test fails if detection reads the whole stream. The `test_drive_loop.py` `STUB` gets a step key that sets the result text (default stays `headline N`). The existing `raw` agent event supplies the line outside the result event. I updated the Unverified assumptions to match.
2. Docs (mechanical): I narrowed the criterion to `commands/init.md` and `docs/guide.md`. Scope now says `commands/upgrade.md` Permissions and `commands/manage.md` Denied call stay unchanged, because they list only flags that add a `permissions.allow` rule. A wider search also turned up `commands/manage.md`, drive loop paragraph ("retried once, and a second failure, or a missing plugin, stops the loop"), which this change makes untrue. I added it to Scope, the criteria and the Docs line.

Notes:
- Unexpected type: a new criterion and Scope item. With the flag set, a null or string value for `sandbox`, `sandbox.network` or `allowedDomains` makes the run exit non-zero, leaves the file byte-identical with no temp file, and adds no rules. The check runs before any write.
- Argv: the python block keeps the `settings rules...` argv with or without the flag, and the domains arrive by another channel. `test_task_clones_migration.py` keeps its expected value, and a criterion says so.
- "Reports nothing added": the `added N rule(s)` line keeps its form and counts only rules. A separate domain count line is printed only with the flag, reports zero on a rerun, and is not in a form `parse_rules` reads. The implementer picks the wording.
- Also added: the header tests split the always-allowed list at `--with-run`, so the `--with-network` description must come after that list.

## Diagrams

None (single-component, outside the core control loop).

## Open questions

- owner: which extra hosts `--with-network` should allow. This is Q152 on the board, left open. Until it is answered, only `api.anthropic.com`.

## Overlap

None found.

## Lint

`ticket-lint.py --spec` passed with no errors and one warning: Open questions is not none. The warning stands because Q152 is about edge behavior and the main path is fixed to `api.anthropic.com`. Self-check skipped (high risk; spec-gate runs it).
