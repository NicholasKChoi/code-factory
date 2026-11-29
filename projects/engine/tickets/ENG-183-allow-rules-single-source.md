# ENG-183: Make allow.sh's rules array the single list of base-group scripts

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: none
- **LOC estimate**: 60 (scripts/allow.sh flag and print path about 20; commands/upgrade.md and commands/init.md prose rewrites about 40; tests excluded)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md "(standalone chore) Stop repeating allow.sh's base-group script list in prose"

## Context

Every new script appends its name to the same comma-separated lines in `scripts/allow.sh`'s header, `commands/init.md` Permissions (base group), and two lists in `commands/upgrade.md` Permissions check, so any two script PRs conflict there. `allow.sh`'s `rules=(...)` array already holds every rule; the prose copies add nothing the array does not say, and the factory's behavior for the owner does not change.

## Scope

This is a Chore: no rule `allow.sh` writes, no flag's meaning, and no message the owner sees from an existing command changes. Pre-existing tests keep their assertions, except the header-wording tests removed below.

- `scripts/allow.sh`: add a read-only `--print` flag. It takes the same group flags and `repo-dir` as a normal run, prints every rule the run would grant (base group plus each group flag given), one per line, in the exact `Bash(...)`/`Read(...)` form it would write, and writes no settings file, creates no directory, and prints no `added` line. It prints each rule whether or not a settings file already holds it. The usage header documents it. Replace the header's "Always allowed:" script enumeration with a statement that the base group is the `rules=(...)` array below it (and `--print` lists it); keep the descriptions of the `--with-*` groups.
- `commands/upgrade.md` Permissions check: replace the "Always look up ..." script list and the "none for ..." flag list with a lookup of every rule `allow.sh --print` prints for the groups the check needs (the base group always; the `--with-prs` and `--with-merge` groups as the existing conditions already say). Keep the existing conditional rules for the merge-related lookups and the `question-bot.sh start` current-rule note, naming a script only where a condition or note is about that script. State the flag mapping (which group a missing rule needs) by group, not by listing the base scripts. Convert the "without the X rule ..." cost sentence into one entry per line.
- `commands/init.md` Permissions: the "base, always" bullet refers to "the scripts `allow.sh`'s base group grants" and the state dir's files instead of naming them.
- Tests that read the `allow.sh` header to assert a script name appears in it pin the list this ticket removes: delete those header assertions (examples: `test_allow_header_names_checkout_among_always_allowed_scripts` in `tests/acceptance/test_checkout.py`, `test_allow_header_names_checks_evidence_among_always_allowed_scripts` in `tests/acceptance/test_checks_evidence.py`, `test_allow_header_names_them_among_always_allowed_scripts` in `tests/acceptance/test_upgrade_plan.py`, and the header assertion inside `test_plain_allow_adds_the_merge_message_rule` in `tests/acceptance/test_merge_message.py`). Their rule-presence assertions stay. Search `tests/` for any other test that splits the header on `Always allowed:`.
- Grep `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, and `README.md` for any other copy of the base-group script list and replace it by the same reference. Examples found at the base: none beyond `init.md`, `upgrade.md`, and the header (`docs/guide.md` pipeline tables list the scripts each pipeline calls, which is a different statement and stays).

**Out of scope:** a `.gitattributes` `merge=union` rule (the backlog item says "consider"; the CHANGELOG union rule was removed and nothing at the base carries one); changing which scripts each group grants; adding an allow rule for `allow.sh --print` (`allow.sh` is exempt from the coverage test by design and `/code-factory:upgrade` is owner-run).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] `allow.sh --print` (also with `--with-prs`, `--with-merge`, `--with-run`) prints exactly the rules a normal run on an empty settings file adds, one per line, and a test fails if the two sets differ.
- [ ] `allow.sh --print` writes nothing: a test runs it against a repo with no `.claude/settings.local.json` and asserts none appears, and against one with an existing file asserts the file is byte-identical, including when every printed rule is already present (the printed list is then not empty).
- [ ] `allow.sh --print` combined with `--user` leaves `~/.claude/settings.json` untouched; a test fails if `--print` writes either settings file.
- [ ] An unknown flag still exits 2 with the existing message; `--print` does not change existing flag handling.
- [ ] `commands/upgrade.md` Permissions check reads the rules to look up from `allow.sh --print` and names no base-group script in a "look up" or "needs no flag" list; review reads each statement against the script.
- [ ] `commands/init.md` and the `allow.sh` header name no base-group script by enumeration; a new script added only to the `rules=(...)` array needs no prose edit to stay consistent. Review reads every statement of the base group in `commands/`, `agents/`, `pipelines/`, `references/`, `docs/`, and `README.md` against `rules=(...)`.
- [ ] `commands/upgrade.md`'s per-script cost sentences are one entry per line.
- [ ] Pre-existing tests keep their assertions, except the removed header-wording assertions (the matching rule-presence assertions still pass); `commands.acceptance`, `commands.unit`, and `commands.lint` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-28 (review, text)

### Findings

See reports/ENG-183-review-4.md: commands/upgrade.md:71 list runs into the lock bullet.

Bounced at tip 65d0357; no other gate had passed it.

### Required fixes

- [ ] commands/upgrade.md:71 - (text) Between the `- `retro-gather.sh`: ...` line and the `- A live manager lock whose `repo` is this repo: ...` line, insert one blank line followed by this exact line: "From the `lock.sh status` output, which prints one JSON line per live lock:" Leave the lock bullet's text unchanged.
