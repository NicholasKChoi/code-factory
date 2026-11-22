# ENG-133 spec gate (2)

Verdict: NEEDS_SPEC

ticket-lint: no errors, no warnings. Base read at origin/main (ENG-131 integrated: `scripts/pass-context.sh`, `REMOVED_VARS` cap vars, manage.md checkpoint rule present).

## Gaps

1. **Scope 2 (stub runs the check) - wrong command - an implementer would write a stub that never writes a marker.**
   Scope says the stub runs `bash <PLUGIN_ROOT>/scripts/pass-context.sh check`. The real script requires a unit (`[[ $# -ne 2 || $1 != check ]]` then usage, exit 2; units are gate, batch-gate, milestone-stage, ticket-stage, discovery, debug, babysit). Without a unit it prints usage and exits 2, so criterion 4 (end to end cap hit) can never pass as written, and the implementer must guess a unit. Fix: say the stub runs `pass-context.sh check gate` (any valid unit) and likewise in Unverified assumptions ("a `pass-context.sh check <unit>`").

2. **Acceptance criteria 7 vs Scope marker rules (high-risk hotspot: marker handling) - untested logic.**
   Scope specifies three behaviors with no criterion that fails when they break:
   - a marker that is a symlink (never followed, `-f` follows symlinks so a naive `[[ -f ]]` reads or deletes through it), and a FIFO (a naive read blocks the loop forever). Criterion 7 tests only a directory. Fix: extend criterion 7 to a symlink to a regular file holding `<tokens> <cap>` content (and a FIFO, run under a timeout): each gives the `issue: cap marker ... not a regular file` line, no `cap:` line, the path still present and, for the symlink, its target untouched.
   - a regular-file marker whose content is not two integers still counts as a hit and the `cap:` line shows the pass's `context=` peak and the loop's cap. No criterion. Fix: add one with a garbage marker (written by the stub, not the real check): `cap:` line with the peak and loop cap, `changed=yes`.

3. **Scope "capped" counter (hotspot) - ambiguity between fingerprint and `changed`.**
   `changed` is already forced to `yes` by the unfinished-agent rule before the cap rule. The ticket says `capped` increments "when the fingerprint did not move", so the implementer must keep the fingerprint result in its own variable. State this explicitly ("computed from the fingerprint comparison, before either override") and add to criterion 5 a case where a cap pass also has an unfinished agent and no fingerprint move: it still counts toward `capped`. Without it a `changed`-based implementation passes every listed test.

## Checked and fine
- Grounded scope: `drive-loop.sh` plugin parse, `summarize`, `unfinished_agents`, `fingerprint`, skip branch, `STUB`, `DriveLoopTest.drive` all exist as described; no existing test pins the pass line, header, or argv (searched `test_drive_loop.py`, CHANGELOG line 25 is the entry to rewrite).
- Contracts match design/M3.md C1, C2, C3 (marker `<tokens> <cap>`, context definition, line forms); `fixture.py` `REMOVED_VARS` already has the two new vars.
- Docs: only manage.md Fresh-session loop and guide.md drive-loop paragraph state the stop rule or session flags; both in Scope. No other doc says "until one changes nothing".
- No rule exception clauses added; no input-schema threshold issue (one env var); On merge `none` is valid; risk `high` correct (new control flow in the loop, cap stop).
- Unverified assumptions list covers the external CLI behaviors.

## Notes
- Ordering of the `cap:`, `issue: ... loaded more`, and `issue: ... background agent` lines relative to each other is unspecified; tests should assert presence, not order.
- Criterion 3 says "no `reports/drive-*.md` written" for a bad cap; the cap validation sits before `mkdir -p reports` and the log, so this holds as long as validation stays before the lock.
