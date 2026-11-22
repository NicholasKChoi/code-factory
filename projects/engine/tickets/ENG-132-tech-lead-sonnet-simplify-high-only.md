# ENG-132: Run tech-lead on sonnet for standard batches and simplify only on high members

- **Type**: Feature
- **Component**: commands
- **Milestone**: M3
- **Priority**: medium
- **Risk**: high
- **Invariants**: Rules agree across agents (`commands/manage.md`, `commands/init.md`, `commands/upgrade.md` state tech-lead's model, simplify's risk skip, and the base allow group; every statement must read the same); Merging stays gated (`scripts/**` matches the new `scripts/batch-risk.sh` and `commands/manage.md` changes; the script only prints decisions and adds no PR open, un-draft, or merge step); Plugin paths stay portable (`commands/manage.md`, `commands/init.md`, `commands/upgrade.md` name the new script only as `${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh`)
- **Unverified assumptions**: the Agent tool's per-launch model (`sonnet`) overrides `agents/tech-lead.md` frontmatter `model: opus` for that launch (relied on today for all-`low` batches; no test launches an agent)
- **LOC estimate**: 90 (`scripts/batch-risk.sh` about 45 for argument parsing, the risk maximum, and the output lines; `scripts/allow.sh` 1 rule plus header; `commands/manage.md` Risk and model choice, Lean, Batch gate steps 2 and 4 about 30 lines of prose; `commands/init.md`, `commands/upgrade.md` list entries; doc lines in `docs/guide.md`, `README.md`, `scripts/simplify-proof.sh` header)
- **Depends on**: none
- **On merge**: CONTEXT.md Key surfaces: add "`scripts/batch-risk.sh` output (batch risk, tech-lead model, simplify run or none, per-member trim or skip), read by manage.md Batch gate"
- **Source**: MILESTONES.md M3.5; design/M3.md C6 and Behavior rules (tech-lead model, simplify rows); plans/M3.md outline E and design question 10

## Context

Today tech-lead runs on `opus` unless every batch member is `low`, and simplify trims every member that is not `low`; M3.5 makes both risk-keyed so only `high` work pays for the strong tech-lead model and the simplify pass (design C6). The decision is a fixed table over the batch members' risks that today lives only in `commands/manage.md` prose, where no test can catch a `high` batch launched on `sonnet` or a `high` member skipped by simplify; this ticket moves that table into a small tested script the Batch gate calls (CLAUDE.md: a fixed decision table moves into a script under `scripts/` with a test).

## Scope

- `scripts/batch-risk.sh` (new; exemplar shape `scripts/discovery.sh`: usage header, `set -euo pipefail`; a python heredoc or plain bash, implementer's choice). The header states this contract:
  - **Usage**: `batch-risk.sh <branch> <low|standard|high> [<branch> <risk> ...]`, one pair per Batch gate member, bottom-up. Members only: the manager never passes a base-only branch (manage.md Batch gate step 1 already excludes it from "the risk list").
  - **Stdout**, exit 0, in this order:
    - `risk: <low|standard|high>`: the batch risk, the highest risk among the given members (design C6).
    - `tech-lead: <sonnet|opus>`: `sonnet` when the batch risk is `low` or `standard`, `opus` when it is `high` (design Behavior rules, tech-lead model rows). It prints the table's model only; `REPO.md` `models` overrides stay with the manager, as for every agent.
    - `simplify: <run|none>`: `run` when any member is `high`, else `none`.
    - one `member: <branch> <trim|skip>` line per member, in input order: `trim` for a `high` member, `skip` for every other.
  - **Unknown risk word fails closed**: a risk word other than exactly `low`, `standard`, or `high` (a typo, an empty string, another case) counts as `high` for that member, so the batch lines are the `high` ones (`risk: high`, `tech-lead: opus`, `simplify: run`) and that member's line is `trim`; the other members keep their own `trim` or `skip`. The script still exits 0 and prints one warning line to stderr naming the branch and the word (matches manage.md Risk and model choice: "Unsure means the higher tier").
  - **Exit 2**, usage on stderr and nothing on stdout: no arguments or an odd argument count only.
  - No other exit; the script reads no file and calls nothing.
- `scripts/allow.sh`: add `Bash(bash $scripts/batch-risk.sh *)` to the always (base) group and name `batch-risk` in the header's "Always allowed" list. `commands/init.md` Permissions (the base, always bullet) and `commands/upgrade.md` Permissions check (the always-looked-up list, the "none for ..." no-flag list, and "What each missing rule costs") gain it the way they treat `simplify-proof.sh`; the cost text says the Batch gate's call is denied and the gate falls back as below.
- `commands/manage.md`:
  - **Risk and model choice**: add the row `| tech-lead | sonnet (reduced check) | sonnet | opus |` (design C6), and say under the table that tech-lead's column is the batch risk, the highest confirmed risk among batch members, base-only branches not counted, as `scripts/batch-risk.sh` prints it. The existing sentence that tech-lead takes its model from the manager stays; `REPO.md` `models` `tech-lead:` overrides it as for any agent.
  - **Lean, Gates on a low row**: the clause "acceptance-test and simplify already skip `low` risk" becomes "acceptance-test skips `low` risk and simplify runs only on `high`" (design question 10, adopted); the "tech-lead runs on `sonnet`" clause stays as is.
  - **Batch gate**: after step 1 settles the members, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/batch-risk.sh" <branch> <risk> ...` with every member bottom-up and its confirmed risk (the graph's `risk` column after the Risk and model choice check), and record its output for steps 2 and 4. The manager passes the script's `tech-lead:`, `simplify:`, and `member:` lines through unchanged; it makes no risk decision of its own beyond the fallback below, so the tested decision is the script's. Any stderr warning (an unknown risk word) is logged as one `issue:` line; the script's stdout is still used.
    - Step 2: on `simplify: none`, launch no simplify agent and run no proof check; go to step 3 (design C6, "No high member"). On `run`, the simplify brief trims only `trim` members; every `skip` member is treated as a `low` member is today (named in the brief as not trimmed, still rebased onto a moved trimmed member below it, passed as `skip` to both `simplify-proof.sh` calls). Every statement in step 2 that keys a skip on `low` risk changes to the script's `skip` (examples at the base: "Skip `low` risk tasks.", "`skip` for a skipped trim or a `low` risk member", "Skipped trims, `low` risk members, and base-only branches keep the rules above"). The update-task skipped-trim rule is unchanged and applies on top of the script's lines.
    - Step 4: the sentence that launches tech-lead on `sonnet` when every member is `low` changes to launching it on the `tech-lead:` model (after any `REPO.md` `models` override). The launch still lists each member's risk; `agents/tech-lead.md` keys its reduced check on "every batch member is `low`", so it needs no edit.
    - The manager's own fallback applies only to a non-zero exit (exit 2 from a malformed call) or a denied call: log one `issue:` line and treat every member as `high` (simplify `run` and every member `trim` apart from skipped trims, tech-lead on `opus`), so a failure never weakens a gate. A bad risk word is not a fallback case; the script handles it as above. A denied call cannot happen with the base rule installed, which `tests/acceptance/test_allow_coverage.py` checks.
- Docs made untrue (each statement, not replacement text): `docs/guide.md` "Spend where the risk is" bullet (low-risk work "skips acceptance tests and simplify when no public surface changes": simplify now skips every non-`high` member, and tech-lead's model follows batch risk); `docs/guide.md` flow table `BATCH` row's script list (add `batch-risk.sh`); `README.md` "simplify trims each batch before suite" (only `high` members); `scripts/simplify-proof.sh` header, the `skip` meaning that names "a `low` risk member".
- Tests: `tests/acceptance/test_batch_risk.py` (new) on `tests/acceptance/fixture.py` in the `ScratchCase` table style of `tests/acceptance/test_lock.py`, running the script as a subprocess. Search found no existing test that pins the base allow group as a whole: `tests/acceptance/test_allow_coverage.py` checks every prompt call against `allow.sh`'s printed rules, so it fails until the new call has its rule. Existing tests keep their assertions.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Overlap:** ENG-123 is integrated (cbfe2ff): its Batch gate step 4 Rebases wording ("rebase them (Rebases)") and its `rebase.sh` / `--with-prs` lines in `scripts/allow.sh`, `commands/init.md`, `commands/upgrade.md`, and `commands/manage.md` are already at `origin/main`; edit on top of them and leave them as they read. M3 outline A also adds base-group rules to `scripts/allow.sh` and `commands/upgrade.md`; whichever merges second rebases onto the other.

**Out of scope:** acceptance-test's risk skip; the reduced-check rule in `agents/tech-lead.md`; `simplify-proof.sh`'s contract (only its header comment changes); the simplify model (`sonnet`); the rework, delta-review, and lean model rules; a `REPO.md` field or migration (none changes).

## Diagrams

```mermaid
flowchart TD
  subgraph read
    A1[step 1: members settled] --> A2[batch-risk.sh member risks]
  end
  subgraph act
    A2 -->|"simplify: none"| S3[step 3 suite]
    A2 -->|"simplify: run"| B1[simplify trims trim members; skip members rebased only]
    B1 --> B2[simplify-proof.sh with trim/skip from member lines] --> S3
    S3 --> T1["step 4 tech-lead on tech-lead: model (REPO.md models override)"]
    A2 -->|"unknown risk word: member counted high, exit 0"| B1
    A2 -->|non-zero exit or denied| F[issue: line; treat every member as high]
    F --> B1
  end
  subgraph record
    T1 --> R1[headSha, in_review as today]
  end
```

## Acceptance criteria

- [ ] `tests/acceptance/test_batch_risk.py` covers, in one table over member lists: all `low`; a mix of `low` and `standard`; all `standard`; and batches holding one `high` member at the bottom, in the middle, and at the top. It asserts the batch risk, the tech-lead model, the simplify line, and each member's `trim` or `skip` in input order; a test fails if a `standard` batch gets `opus`, a batch with a `high` member anywhere gets `sonnet` or `simplify: none`, a batch with no `high` member gets `simplify: run`, a non-`high` member gets `trim`, or a `high` member gets `skip`.
- [ ] The batch risk is the maximum over every member, not the first or last member's risk; the middle-`high` row fails under an implementation that reads only the bottom or top member.
- [ ] (respec 1) An unknown risk word fails closed: the table has rows where one member's risk word is not `low`, `standard`, or `high` (among otherwise non-`high` members, and as the only member). Each exits 0 with `risk: high`, `tech-lead: opus`, `simplify: run`, `trim` for that member, the other members' own `trim` or `skip`, and a stderr warning naming the branch; a test fails if an unknown word exits non-zero, yields `sonnet` or `simplify: none`, or gives that member `skip`.
- [ ] (respec 1) No arguments and an odd argument count each exit 2 with usage on stderr and nothing on stdout; a test fails if either prints a decision line or exits 0.
- [ ] Plain `scripts/allow.sh` prints the `batch-risk.sh` rule, and `tests/acceptance/test_allow_coverage.py` passes with the new call in `commands/manage.md`; that test fails while the call has no rule, which is what keeps the denied-call fallback from being reached.
- [ ] (respec 1) `commands/manage.md` Batch gate calls the script once after step 1 with each member's confirmed risk and passes its `tech-lead:`, `simplify:`, and `member:` lines through unchanged to steps 2 and 4 (no simplify agent or proof check on `simplify: none`; `skip` exactly for the script's `skip` members apart from skipped trims). Its own all-`high` fallback with an `issue:` line is limited to a non-zero exit or a denied call. Risk and model choice carries the design C6 tech-lead row and the batch-risk definition. The risk decisions themselves are proven by the `test_batch_risk.py` criteria above; this prose is checked by reading.
- [ ] No statement in `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, or the `scripts/simplify-proof.sh` header says simplify skips only `low` risk members, or that tech-lead runs on `opus` for a batch with no `high` member.
- [ ] `commands/init.md` and `commands/upgrade.md` list `batch-risk.sh` with the base rules wherever they list `simplify-proof.sh` (checked by reading).
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2026-11-22

- Underspecified: the fail-closed decision (a bad risk word, a failed call) lived only in manage.md prose that no test runs, on a `high` ticket (spec-gate untested hotspot); the Overlap paragraph still called ENG-123 in progress.
- Changed: the script counts an unknown risk word as `high` and exits 0 with a stderr warning; exit 2 is only for no arguments or an odd count; manage.md passes the script's lines through and keeps its own all-`high` fallback only for a non-zero exit or denial; criteria for the unknown-word rows and the narrowed exit 2; Overlap says ENG-123 is integrated at the base.
- No branch work exists yet; nothing is discarded.
