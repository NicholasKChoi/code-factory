# ENG-094 review 6

- Branch: eng-094-simplify-proof-kinds-presence-only, tip 8e5a683813390661c1ebf905b32b42a9f4a1fb59
- Base: origin/main (0186748), one commit
- Mode: full review (first review of this branch)

## Verdict: APPROVE

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. (respec 1) Punctuation-only `skill` value reported `missing`, verdict follows existing rules: **pass**. `scripts/simplify-proof.sh:71-73` keeps a line only when `any(c.isalnum() for c in value)`. Test rows "skill punctuation only" (`...`) and "skill doubled backtick" (` `` `) in `test_content_free_value_is_no_proof_line` (tests/acceptance/test_simplify_proof.py:70-91) check both first-run (relaunch exit, `missing a`/`rerun a`/`verdict relaunch`) and relaunch-run (stop exit, `missing a`/`verdict stop`). I ran the base and branch scripts directly on these values. Base: `...` and ` `` ` give `verdict pass`. Branch: `missing a, rerun a, verdict relaunch`. So the rows fail at the base and fail again if the check is removed. The implementer's mutation record (`if value:` fails these 2 rows) agrees.
2. (respec 1) `no-change` punctuation values and empty, whitespace-only, and single-backtick values for both kinds: **pass**. These rows are in the table, and the empty, whitespace, and single-backtick rows are labelled "guard, already holds". The direct run confirms the base already gives `missing` for all of them, as the ticket says. The ticket names the no-change punctuation rows without a guard label, but they do hold at the base, which the ticket also says.
3. (respec 1) A non-ASCII-only `skill` value still passes: **pass**. `test_skill_value_with_only_non_ascii_letters_is_a_proof` (`簡素化`) expects `verdict pass`. If the check is narrowed to ASCII, the line is dropped and the result becomes `missing`, so the test fails (the implementer's mutation record agrees). Direct run: branch gives `verdict pass`.
4. A `skill` line and a `no-change` line naming `/simplify`, each with real text, still pass: **pass**. No pre-existing test was changed (the diff only adds lines to the test file), and the direct run with `ok` still gives `verdict pass` for `skill`.
5. A content-free line does not hide a valid `commit` line: **pass**. `test_content_free_line_does_not_hide_a_commit_proof` fails if a content-free line stops the parse (the implementer's `break` mutation). Reading the loop at :69-73, the dropped line does not affect later lines.
6. The usage header states that only `commit` is verified against git and that `skill`/`no-change` are presence-only: **pass** (header lines 12-18).
7. Pre-existing tests keep their assertions; `bash -n` and `shellcheck -S warning` pass: **pass**. The test diff only adds lines. I ran `commands.lint` (shellcheck at /usr/bin/shellcheck) and it exited 0.
8. CHANGELOG entry; no REPO.md field or state format change: **pass**. There is one Unreleased bullet, no REPO.md or template change, and no migration is needed.
9. No INVARIANTS.md regressions: **pass** (see below).

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The script still only reads the report and runs `git merge-base --is-ancestor`. It makes no gh call and no push.
- Rules agree across agents: the diff touches no prompt files. Rules agree: `commands/manage.md:1141-1144` describes `skill` as quoting a line of the skill's output and never claims the script verifies it. That matches the new header's "the manager's brief, not the script, is what asks for real output".
- Other invariants have no matching paths.

## Doc claims checked

- Header: "A line whose value has no alphanumeric character (empty, or only punctuation or backticks) counts as no proof line." True at :71-72. A whitespace-only value is stripped to empty, so it is covered by "empty".
- Header: "Only the `commit` kind is verified against git ... `skill` and `no-change` are checked for presence only (a `no-change` value must also contain `/simplify`)". True per `verified` at :75-85.
- Header facts that were already there (line forms, outputs, exits, the non-member line being ignored, "any verified line satisfies") are kept and still true.
- CHANGELOG bullet matches the behavior and the header change, and claims nothing beyond the diff.

## Linter

`commands.lint` exited 0, with no issues.

## Review bot

No `reviewBot` block in REPO.md, so this was skipped.

## Conventions

- The table test uses the `cases` list plus `subTest` shape of `test_sha_proof_cases` (test_simplify_proof.py:56-68) and reuses the file's `check` helper and `EXIT` map. The two single-case tests match `test_sha_on_another_branch_counts_as_missing` (:51-54).
- The parse edit is in place, with no new helper and no comments added.
- The commit message has no ticket ids or PR numbers.

## Correctness

`value = m.group(3).strip() if m else ""` never reaches `m.group(1)` when there is no match, because the empty value fails `any(...)`. `str.isalnum` is Unicode-aware, as the ticket specifies, and the underscore does not count (the row "skill underscores are not alphanumeric" checks this). I found no operator inversion. There are no resources, locks, or error paths in the change.

## Non-blocking notes

- Ticket Type is Chore, but the change alters the script's verdict for a content-free `skill` value (base: pass; branch: relaunch or stop). The Chore rule says no owner-visible behavior changes. I did not block on this, for three reasons:
  - The ticket explicitly scopes this change, and spec-gate passed it twice.
  - The input is an agent-written proof line that a normal run never produces.
  - The tests that acceptance-test would otherwise own are present, and I checked that they can fail.
  The manager may want future tickets of this kind typed as Feature or Bug so that acceptance-test runs.
- An em dash (`—`) or other symbol-only value is also now `missing` for `skill` (confirmed by the direct run). This is consistent with the header's "no alphanumeric character".

## Coverage

- Files reviewed: `scripts/simplify-proof.sh` (full), `tests/acceptance/test_simplify_proof.py` (diff and the first 100 lines), `CHANGELOG.md` (diff), and `commands/manage.md:1130-1160` (consistency of the proof rule).
- I did not run the acceptance suite (gate rule). Instead I ran a direct probe of the base and branch scripts on 10 values for each kind, in the scratch, and removed it afterwards.
- No UI changes and `commands.preview` is empty, so no UI inspection ran.
- REPO.md Review checklist: I applied Every diff and Scripts. The Scripts section has no destructive step, the usage header matches the parsing, and git runs only in the given checkout.
