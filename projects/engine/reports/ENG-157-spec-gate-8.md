# ENG-157 spec gate 8 (re-spec 3)

Verdict: READY

Lint: `ticket-lint.py` printed no errors and no warnings (Open questions is now `none`).

## Checks done

- Gate 6's only gap was the undefined host set (Q155). Re-spec 3 closes it: Scope lists exactly 8 exact-name hosts as one constant (matches research 5 option C and the owner answer), criterion 1 pins the written set to that list literally and fails at the base, the Open question and the "does not guess" wording are gone, LOC estimate is 90.
- Egress cost (item 16 hotspot from gate 6) is now covered: criterion 1 pins the set, and the docs scope states the egress cost for `commands/init.md` and `docs/guide.md`.
- Grounded scope, read at `origin/main`: `scripts/allow.sh` has the flag loop, the single python block with `settings rules...` argv, and the atomic `.tmp` write. `scripts/drive-loop.sh` has `summarize` (keeps the last `result` event), `limit_reset` (whole-stream grep), and the failed-pass branch after the usage-limit wait. `commands/manage.md` line 1227 holds the "retried once" rule. `docs/guide.md` line 368 names `sandbox.network.allowedDomains`. `commands/init.md` lines 181-192 hold the flag bullets and the printed command. `tests/acceptance/test_allow_coverage.py` `parse_rules` and `test_checkout.py` unknown-flag test (line 2116) are unaffected by the kept forms.
- Docs: search for allow flag lists found init.md, manage.md (line 47, Denied call, unchanged by rule), upgrade.md (unchanged by rule), and the allow.sh header; no stale doc left out of Scope.
- Item 14: no open ticket removes or replaces this code. ENG-152 (in review) adds a `verdict.py` rule line and header word to `allow.sh` and `init.md` (a textual merge neighbor, not throwaway). ENG-154 (spec_ready) adds a driver branch to the pass loop but keeps the failed-pass rule for other exits.
- Item 17: the ticket adds no exception clause against an existing rule.
- Risk high: hotspots (stop on the first proxy-refused pass, `--user` settings rewrite, widened egress) each have a failing-test criterion (5, 3, 1).

## Notes

- After ENG-154 lands, a driver pass that fails on a refused proxy is a non-session exit and takes the ordinary retry path; this ticket's detection reads only a session's result event. Worth a line in ENG-154's or a follow-up ticket's scope; it does not block this one.
- Optional, from gate 3: assert `noplugin` keeps the ordinary pass-failed line when its stream also holds the proxy text.
- Research 5 left unknown whether the sandbox proxy matches entries exactly or by suffix; exact hostnames work either way, so no new assumption is needed.
