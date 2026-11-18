# ENG-090 review 4

**Verdict: REQUEST CHANGES**

Branch `eng-090-designer-trace-caller-arguments` at 230563b, base `origin/main` (b52db7f, which already contains ENG-084 via #134). Full review, not delta mode. One commit, four files: `agents/designer.md`, `agents/planner.md`, `templates/DESIGN.md`, `CHANGELOG.md`.

## Blocking findings

1. `agents/designer.md:50-52` - contract (text) - The new Write bullet tells the designer to "grep the name and the launch sites in `commands/`, `agents/`, `pipelines/`, and `scripts/`". Those are this plugin's own directories. `designer.md` is a plugin prompt that runs against every repo the factory drives (PROJECT.md Out of scope names WOTR and others). In those repos the dirs usually do not exist, and a contract's callers live elsewhere (`src/`, `cmd/`, ...). This is the only plugin prompt that treats the plugin's dir layout as the target repo's layout: a grep of `agents/ commands/ pipelines/ references/` for those dir names finds only these lines. So in another repo the rule points the caller search at the wrong place, and the search misses exactly the callers the bullet is meant to catch. That fails criterion 4 ("generic to any contract"). The sentence also ends ungrammatically: "include first-run and error paths ..., not memory of how it is usually called" makes "memory" something to include. Ticket Scope lists those dirs, but the replacement below searches the whole repo, so it still covers them and stays within Scope.
   Direction: replace lines 50-52, from "Find" through "not memory of how it is usually called.", with exactly:
   "Find callers by reading the code, not from memory of how the contract is usually called: grep the name across the repo, including every launch site (a command, agent, pipeline, or script that invokes it), and include first-run and error paths that run before state exists."
   Facts kept: callers are found by reading the code; by grepping the name; launch sites included; the four kinds of launcher (command, agent, pipeline, script); first-run and error paths that run before state exists; not from memory. Fact dropped (it is the defect): the search is limited to the four plugin directories.
   The CHANGELOG entry still matches after this change; it needs no edit.

## Spec gaps

None.

## Acceptance criteria

1. Designer told to list callers and inputs, give a rule for each input a caller lacks, find callers in the code including pre-state paths: **pass**. See `agents/designer.md:45-52`.
2. Matching "Check before reporting" line: **pass**. It is at `agents/designer.md:100-101`, after the ENG-084 occupant check, and covers the same three parts (callers, inputs and their source, rule for each missing input).
3. Other restatements name the same cases: **pass**. `agents/planner.md:38-40` adds the caller case to the list ENG-084 extended. `templates/DESIGN.md:20-21` Contracts comment names it. I grepped `agents/ commands/ pipelines/ references/ templates/ docs/ README.md` for "name-addressed", "occupant", "no target", "pause/cancel", and "caller". There are no other restatements of the designer's checklist: `docs/guide.md:169` and `README.md:13` only summarize the designer's role.
4. Generic wording, no repo script or agent named as the rule: **fail**. It names no script or agent, but it ties the caller search to this repo's dir layout (finding 1).
5. ENG-084 text intact: **pass**. The diff only adds lines; `designer.md:38-44` and `:97-99` are unchanged from base.
6. Pre-existing tests keep their assertions; lint and unit pass: **pass**. No test files changed. I ran `commands.lint` (exit 0; shellcheck is installed at /usr/bin/shellcheck and ran) and `commands.unit` (83 run, OK, 21 skipped because discord.py is absent).
7. CHANGELOG entry: **pass**. The entry is accurate against the whole branch diff.
8. No INVARIANTS.md regressions: **pass** (below).

Chore check: prompt prose only; no behavior the owner sees changes and no test assertion changes.

## Invariants touched

- Rules agree across agents: **holds**. The designer Write rule, the designer Check line, the planner list, and the DESIGN.md comment all state the same case. Finding 1's text keeps them in agreement.
- Plugin paths stay portable: **holds**. No new plugin file references.
- Merging stays gated: **holds**. No gh calls added.
- State upgrades are never skipped (templates/**): **holds**. `templates/DESIGN.md` is read only from `${CLAUDE_PLUGIN_ROOT}` (`agents/designer.md:30`); no script, command, or migration copies it into the state dir. The change is to a comment and is not a state file format, so no migration is needed.

## Spec checklist

Contracts (Key surfaces): none touched. Scope: nothing out of scope is implemented; no open questions. Naming: n/a. Engine invariants: covered above.

## Bot reconciliation

REPO.md has no `reviewBot` block; this section was skipped.

## Non-blocking notes

- Implementer report 3 says shellcheck "was not seen to run". It is installed here and ran clean under `commands.lint`.

## Coverage

Reviewed the full diff and the changed sections of all four files at the tip. Grepped for restatements across `agents/`, `commands/`, `pipelines/`, `references/`, `templates/`, `docs/guide.md`, and `README.md`. Commit message has no ticket ids or factory pointers.

REPO.md Review checklist:
- Every diff: no REPO.md field changed; CHANGELOG has an entry; no plugin paths added; the cross-agent consistency grep was done.
- Engine prompts: no new step that reads an input no one provides.
- Scripts, Bot, and Hook sections: not touched.

UI inspection: not applicable (no UI; `commands.preview` is empty). No REVIEW.md in the repo. LSP was not used (prose only).
