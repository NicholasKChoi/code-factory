# ENG-131 spec-gate 4

**Verdict: READY**

`ticket-lint.py --graph ... --spec <code repo> origin/main` on the ticket printed no errors or warnings.

I read at `origin/main`. The Depends-on is `none`, so there is no dependency tip. I checked these against the base:
- `scripts/allow.sh` has a base `rules` array and an "Always allowed" header list. `pass-context.sh` and `drive-cost.py` are absent, so both are new.
- `tests/acceptance/fixture.py` has `REMOVED_VARS` without the two new names.
- `test_allow_coverage.py` has the call collector, and it flags prefixed calls.
- `commands/upgrade.md` and `commands/init.md` list the base group's scripts by bare name.
- `docs/guide.md` line 140 has a `LOOP` row listing `lock.sh`, `next.sh`.
- `commands/manage.md` has Mode `drive` "Terminal conditions", Run log, Final summary, and the Files drive-pass paragraph.
- `test_lock.py` and `scripts/discovery.sh` exist as the named exemplars.
- No test pins the whole rule list. `test_simplify_proof.py` and `test_allow_coverage.py` each assert single rules.
- The design M3 C3 table and the "manager cap checkpoint" rows match the ticket, apart from the unit argument and the dropped Rebases checkpoint. Both changes are stated in the ticket.

Items 1 to 15 and 17 pass.
- Item 12 does not apply, because the inputs are two env variables.
- Item 17 passes: the ticket adds no exception clause against a rule stated elsewhere.
- The only other statement of how a drive pass ends is manage.md Terminal conditions; the ticket edits it.
- Item 16 passes. The decision whether the pass ends sits in the script, whose unit table, exit codes and marker are covered by criteria that fail when the logic breaks. The prompt-call test binds each manage.md call to a unit name the script accepts.

## Gaps

none

## Notes (non-blocking)

- **Test source of unit names.** The unit names are "the implementer's", yet the unit-rows test must run "every table unit". Say where the test gets the list: a hard-coded list in the test, or parsed from the script header. A hard-coded list would not notice a unit added to the script later. A cheap rule is to have the test also assert that every unit a manage.md call names is in its list.
- **Prompt-call test argument parsing.** `collect_calls` returns only `sub` and `noargs`, not the written arguments. The test must parse the tail of each call (strip backticks, quotes and `)`) to run it "as written". The implementer should extend the collector or parse `rest` carefully, and keep the collector's own tests passing.
- **Placement of each call.** Whether a call sits at the right point of manage.md is covered only by the unit name and by review reading placement (criterion 108). This is acceptable because the unit table stops a check at a rejected point from being written. Tech-lead's Review focus should still name the exit-3 path: the ended line, `cap:` log line, row statuses kept, and no launch after exit 3.
- **Design C3 and the "where" row.** Both still name the dropped Rebases checkpoint and take no unit argument. The designer follow-up in ticket report 3 stays open.
- **Overlap with ENG-133.** Its stub call must pass a unit name. This is already noted in the ticket.
