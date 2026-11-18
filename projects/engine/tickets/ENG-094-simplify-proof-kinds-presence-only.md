# ENG-094: simplify-proof.sh: reject content-free skill and no-change proofs, state the presence-only limit

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: low
- **Risk**: standard
- **Invariants**: Merging stays gated (Paths match `scripts/**`; the script keeps reading the report and git refs only and never pushes, opens, or merges a PR)
- **Unverified assumptions**: none
- **LOC estimate**: 15 (a value check in `verified` or the proof parse in `scripts/simplify-proof.sh`, plus its usage header)
- **Depends on**: none
- **On merge**: none
- **Source**: ENG-088 batch simplify follow-up (`scripts/simplify-proof.sh`: only the `commit` kind is verified)

## Context

Decision: leave the `skill` and `no-change` kinds as presence checks, tighten only the content-free case. Reason: the script's inputs are the report text, the branch, and the checkout. Nothing there separates a real quote of the skill's output from a made-up line, and any text rule (minimum length, word count, a keyword) is satisfied by the same agent that skipped the skill, while a false "missing" costs a relaunch of the whole range. A real check on those kinds needs a new input (the tip each member had before simplify ran, so a `commit` SHA can be required to be newer than it), which means a new argument and a `commands/manage.md` Batch gate edit. That is a design choice outside this chore, and `commands/manage.md` is being edited by other in-flight tickets. ENG-088 already accepts this limit.

What the script does today (`scripts/simplify-proof.sh`, the proof-line parse and `verified`): `skill` is accepted when its value is non-empty, `no-change` when the value contains `/simplify`, `commit` only when the SHA is an ancestor of the branch. The parse (`PROOF` regex, then the `m.group(3).strip()` check) already drops a line whose value is empty or whitespace-only, and a lone backtick yields an empty value too: the lazy value group matches nothing and the optional trailing backtick of the wrapper takes the backtick, so that line is dropped and its member is `missing` today. The gap is a nonempty value with no alphanumeric character: `simplify-proof: a skill ...`, or a doubled backtick (the wrapper takes one, the value is the other), is accepted as a `skill` proof. For `no-change` such a value is already `missing` today, because it cannot contain `/simplify`; the new check changes no `no-change` outcome and only makes the rule uniform. No acceptance case in `tests/acceptance/test_simplify_proof.py` covers an empty or content-free value. The usage header says only "a line of the skill's output" and does not say that the `skill` and `no-change` kinds are not verified beyond presence.

## Scope

- `scripts/simplify-proof.sh`: a proof line whose value (after the existing strip and wrapper handling) has no alphanumeric character counts as no proof line, for every kind (so a `skill` or `no-change` line of only backticks or punctuation is missing). Alphanumeric means Python `str.isalnum` per character, so Unicode letters and digits count; the underscore does not. A line with real text keeps its current outcome. Look at the proof-line parse and `verified`.
- `scripts/simplify-proof.sh` usage header: say that only the `commit` kind is verified against git, that `skill` and `no-change` are checked for presence only (the script cannot tell real skill output from invented text), and that the manager's brief, not the script, is what asks for real output. Keep the existing header facts (line forms, outputs, exits) true.
- `tests/acceptance/test_simplify_proof.py`: cases for the content-free value, as rows of one table in the style of `test_sha_proof_cases`. The rows that prove the new check are nonempty punctuation-only values (examples: `...`, a doubled backtick) for `skill`; the same values for `no-change` are rows too, though they already hold at the base. Empty, whitespace-only, and single-backtick values for both kinds are guard rows that already hold at the base; label them so in the row name. A row with real text, including a value whose only alphanumerics are non-ASCII letters, still passes for `skill`.
- `CHANGELOG.md` `## Unreleased`: one bullet that the proof check now treats a content-free `skill` or `no-change` value as missing.

**Out of scope:** verifying `skill` output or `no-change` sentences beyond presence; requiring a `commit` SHA to be newer than the pre-simplify tip (needs a new script argument and a `commands/manage.md` change); any `commands/manage.md`, `commands/init.md`, or `commands/upgrade.md` edit; the exit codes, output lines, and relaunch range rules.

Existing tests: `tests/acceptance/test_simplify_proof.py` cases use real text in `skill` and `no-change` values, so they keep their assertions. Pre-existing tests keep their assertions.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] (respec 1) A trimmed member whose only proof line is a `skill` line with a nonempty punctuation-only value (for example `...` or a doubled backtick) is reported `missing`, and the verdict follows the existing rules (relaunch on the first run, stop on the relaunch run). The `skill` punctuation rows fail at the base and fail again if the alphanumeric check is removed.
- [ ] (respec 1) The same holds for `no-change` punctuation-only values and for empty, whitespace-only, and single-backtick values of both kinds; these rows are guards that already hold at the base.
- [ ] (respec 1) A `skill` value whose only letters are non-ASCII (Unicode letters count as alphanumeric) still satisfies a trimmed member; a test fails if the check is narrowed to ASCII.
- [ ] A `skill` line and a `no-change` line naming `/simplify`, each with real text, still satisfy a trimmed member (the existing per-kind test keeps its assertions).
- [ ] A content-free line for a member does not hide a verified line: a report with a content-free `skill` line and a valid `commit` line for the same branch passes.
- [ ] The usage header of `scripts/simplify-proof.sh` states that only `commit` is verified against git and that `skill` and `no-change` are presence-only.
- [ ] Pre-existing tests in `tests/acceptance/test_simplify_proof.py` keep their assertions; `bash -n` and `shellcheck -S warning` pass on the script.
- [ ] `CHANGELOG.md` `## Unreleased` has the entry; no `REPO.md` field or state format changes, so no migration.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: Should simplify-proof.sh verify more than presence for `skill` and `no-change` (for example a `commit` SHA must be newer than the tip before simplify ran)? It needs a new script input and a `commands/manage.md` Batch gate change, so it is a separate ticket if wanted. This ticket leaves the kinds presence-only.

## Re-spec 1 - 2026-11-17

- Underspecified: Context claimed a lone-backtick value is accepted today; it already parses to an empty value and is dropped, as are empty and whitespace-only values, so those rows could not fail. Unicode handling of "alphanumeric" was unstated.
- Changed: Context corrected; the failing rows are now nonempty punctuation-only `skill` values (`...`, doubled backtick); `no-change` punctuation rows and empty, whitespace-only, single-backtick rows are labelled guards; alphanumeric is `str.isalnum` (Unicode counts), with a non-ASCII row.
- Branch work: none known; any implementation of the alphanumeric check stands, its tests need the punctuation `skill` rows as the failing cases.
