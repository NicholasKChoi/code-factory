# ENG-262 review 5

- Branch eng-262-verdict-agent-list-stale, tip 2b40941318609cc169bd9d58806871f5eb0ca688, base origin/main (full review, not delta).
- Diff: `commands/manage.md` (routing sentence, missing-output bullet), `references/common.md` (Verdict block), `scripts/verdict.py` (docstring only).

## Blocking findings

None.

## Acceptance criteria

1. common.md Verdict block names babysitter and rebase, no count of eight for the list: **pass**. Line 287-288 names all ten agents, matching `scripts/verdict.py` WORDS (lines 89-100). "eight" survives only as "the first eight agents named above", which identifies a subset and is accurate.
2. The continuation bullet is true for babysitter and rebase: **pass**. `scripts/babysit.py` `cmd_verdict` (264-271): an unparsed report (missing file included, per verdict.py:71) logs an issue and calls `launch(ctx, retry=True)`; with `--retry` it calls `needs_you`. `scripts/rebases.py` `agent` (514-523): first unparse gives `continue rebase`, with `--retry` it calls `needs_you`. Neither one checks "block missing" or "launched by this session". `references/manage/prs.md:183` (`continue rebase`) agrees. The new sentence ("launched once more", "continued once", "a second failure goes under Needs you") matches the code.
3. manage.md no longer says "eight agents", both sites point at WORDS, size at or below base: **pass**. Line 202 routing sentence and line 742 missing-output bullet. The bullet's "except babysitter and rebase" is correct: the manager runs verdict.py on the other eight, and babysit.py/rebases.py import and parse the other two. Bytes: 51522 at base, 51456 at tip.
4. test_load_budget.py and test_allow_coverage.py pass, no test assertion edited: **pass**. I ran both through `commands.lint` (19 OK, 8 OK). The diff touches no test file.
5. No doc or prompt states the list as eight or leaves out the two: **pass**. I re-ran `grep -rniE "eight agents|eight gate|no other agent writes|gate agent"` over agents, commands, pipelines, references, docs, README.md, and scripts/verdict.py. It hits only common.md:288 (now the full list), common.md:296 ("first eight", correct), and commands/upgrade.md:70 (see notes). The implementer recorded the search.
6. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Rules agree across agents: holds. common.md, manage.md (both sites), prs.md:183, babysit.py, and rebases.py all agree on who writes a block and how an unparsed report is handled. agents/babysitter.md:73 and agents/rebase.md:131 end with `## Verdict`, as the new list says.
- Merging stays gated: holds. No gh pr create, ready, or merge was added.
- Plugin paths stay portable: holds. No absolute path. The bare `scripts/verdict.py` names in prose match existing manage.md usage (`scripts/batch-risk.sh` at 542, `scripts/next.py` at 567). The executable call keeps `${CLAUDE_PLUGIN_ROOT}`.

## Contract and type checks

- Chore: no behavior or pre-existing test assertion changes. The verdict.py edit is in the docstring only, and the ticket's scope lists it.
- Scope: docs/guide.md is untouched (out of scope). No change to which agents the manager runs verdict.py on.
- spec-checklist: all items that apply hold. No REPO.md field or state format changed, so no migration is needed.
- Mutation record: `mutation-items.sh check <task checkout> origin/main ENG-262-implementer-4.md` printed nothing. The diff adds no test items.
- Shipped-artifact hygiene: the commit message has no ticket id or PR number.

## Lint

`commands.lint` passed: bash -n, py_compile, shellcheck (present, no output), allow-coverage, load-budget, migration-check.

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section does not apply.

## UI inspection

None. `commands.preview` is empty, and the diff is prompt prose with no UI.

## Non-blocking notes

- `commands/upgrade.md:70` "every gate agent's verdict check is denied in a drive pass": manage.md used to define "gate agent" as the eight. After this diff nothing defines it. The sentence is still true, since only the manager's eight direct verdict.py calls go through the allow rule and babysit.py/rebases.py import the module. A later edit could say "every manager verdict.py check".
- `references/common.md:288`, `:296`, and `commands/manage.md:202` run past the roughly 105-column wrap of the lines around them (152 and 153 chars). This is cosmetic and leaves the load budget unchanged.
- The common.md Self-check now nominally covers babysitter and rebase, since it applies to the agents in the Verdict block list. agents/babysitter.md and agents/rebase.md do not ask for the self-check. Running it would be harmless, and the ticket leaves it out of scope.

## Coverage

Reviewed the full diff of all three files, plus `scripts/verdict.py` WORDS, `scripts/babysit.py` cmd_verdict/launch, `scripts/rebases.py` header and `agent`, `references/manage/prs.md` action table, `agents/babysitter.md`, `agents/rebase.md`, and `commands/upgrade.md:66-74`. REPO.md Review checklist: Every diff and Engine prompts applied. Scripts applied to verdict.py, docstring only. LSP not used (prose diff).

## Verdict
verdict: APPROVE
tip: 2b40941318609cc169bd9d58806871f5eb0ca688
