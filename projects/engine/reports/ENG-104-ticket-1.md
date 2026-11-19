# ENG-104 ticket report 1

Verdict: NEEDS_SPEC (owner question). No ticket file written.

## Finding

GitHub issue #151 contradicts the documented contract, so this is a design change, not a bug fix.

- `scripts/checks-evidence.sh` header: "Exit 3: not qualified; babysit false, so no CI was watched." Its code (the `$babysit == false` branch) implements exactly that, and `tests/acceptance/test_checks_evidence.py` (`test_decisions`, `test_header_lists_arguments_and_exit_codes`) pins it.
- `commands/manage.md` Open-PR pass step 3 (checks): "runs `ci-wait.sh` only when `babysit` is true", "With `babysit` false the pass watches no CI, so a candidate with no logged GREEN at its current head does not qualify". Auto-merge decline class `no-green` (exit 3) matches.
- `commands/manage.md` Mode `babysit`: "When `REPO.md` `babysit` is false, the factory never watches CI on its own". `templates/REPO.md` `babysit` is "watch CI on opened PRs".
- CHANGELOG records the no-CI-wait-in-the-pass behavior as deliberate.

The issue's premise is that `babysit: false` means only "no babysitter agent". The docs define it as "the factory never watches CI". The WOTR cases (SGS-188 #197, SGS-201 #210) are this contract working as written, and they show a gap: with `babysit: false` and `requireChecks: true`, a PR from an earlier pass can never auto-merge unless a GREEN is logged by hand.

## Owner question (owner)

Which side is wrong?

A. Keep the contract. Fix the gap elsewhere: document in REPO.md/manage.md that `babysit: false` with `requireChecks: true` needs a manual `babysit <PR>` (which logs the GREEN), or reject that combination at init/upgrade.
B. Change the contract. `babysit` only gates the babysitter agent and the post-push watch. Auto-merge's checks step always runs `ci-wait.sh` under the bound. Then drop exit 3 or keep it only for a repo with no checks. Touches `scripts/checks-evidence.sh` (branch, header, exit list), `commands/manage.md` (open-PR pass step 3 and step 5 text, Auto-merge `no-green` class, Mode `babysit` intro), the `babysit` comment in `templates/REPO.md`, `tests/acceptance/test_checks_evidence.py`, and CHANGELOG. If the `checks-evidence.sh` argument or exit set changes, check `commands/upgrade.md`/`scripts/allow.sh` readers (the allow rule is `checks-evidence.sh *`, so arguments are unaffected). Roughly under 100 business-logic lines.

With B, a pass with `babysit: false` blocks up to 5 minutes per candidate on CI. The owner should accept that cost, since the docs say `babysit: false` exists to keep CI watching off.

Once answered, B is a standalone Bug ticket (medium); A is a Docs/Chore ticket. Either can be written directly.

## Other notes

- `$PROJECT_DIR/discovery/standalone-2026-11-18-9.md` does not exist at this path (no `discovery/` dir in the project). I used the issue body (`gh issue view 151`) and BACKLOG.md line instead.
- The ticket-lint was not run because no ticket file was written.
