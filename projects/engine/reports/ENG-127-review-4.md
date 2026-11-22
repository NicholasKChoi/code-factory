# ENG-127 review 4

Branch eng-127-rule-exceptions-designed-out-or-scripted, tip f4d83629c3870224d34f13957ae2d18d7a050889, base origin/main (ENG-126 integrated). Full review (not delta mode). Type: Chore, prose only.

**Verdict: APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Acceptance criteria

1. ticket.md Write bullet: pass. agents/ticket.md:163-168 tells the author to remove the need first or move the decision into a script whose header states the contract and whose tests cover both branches. Only when neither works does Scope list and edit every statement, searching the five named directories. It ends "Never offer a waiver or exception a later gate cannot honor." It sits right after the "text no test can run" bullet (:150-162) and agrees with it. Prose-only scenario: the base ticket.md (origin/main) has no such bullet. Only the generic doc-grep bullet (:131) and the hotspot bullet apply, so a "except in a drive pass" exception would have been written as prose. The new bullet makes the author try to remove the need or script the decision first.
2. spec-gate item 17 and the Lint range: pass. agents/spec-gate.md:113-117 adds an every-risk item that makes an exception clause the ticket does not address a gap. agents/ticket.md:233-234 now reads "items 1 to 15 and 17 ... item 16 is `high` only". Base was "items 1 to 15" (:227). I read every statement about which spec-gate items run and none contradicts it:
   - spec-gate.md:3 (description: low tickets get the ticket agent's self-check)
   - spec-gate.md:112 (item 16 is high only)
   - ticket.md:57, templates/ticket.md:70, implementer.md:99 and review.md:101: these cite "Untested hotspots" by name only.
   - manage.md:605, :616 and :829 (spec check by risk)
   - docs/guide.md, which lists no item numbers.
3. manage.md simplify brief: pass. commands/manage.md:1187 adds "never deleting or merging a sentence in `agents/`, `commands/`, `pipelines/`, or `references/` that states a rule, an exception, or a pointer to one, since a copy in another reader's file is that reader's only statement of it". The relaunch brief (:1239, "one simplify agent as above") inherits it. Prose-only scenario: the base brief said only "never undoing a style-source or LESSONS rule", so it allowed deleting a second copy as a restatement. The changed brief forbids that.
4. CHANGELOG Unreleased entry: pass (CHANGELOG.md:5-9). I reread it against the whole diff and every clause is true of the branch.
5. Pre-existing tests keep their assertions and pass, and commands.lint passes: pass. The diff touches no file under tests/ or bot/tests. commands.lint passed with shellcheck present at /usr/bin/shellcheck. Unit: 114 tests OK, 37 skipped (discord.py not installed).
6. No INVARIANTS.md regressions: pass (see below).

Chore check: no behavior the owner sees changes, and no test assertion changes.

## Invariants touched

- **Rules agree across agents**: holds.
  - The ticket Write bullet, spec-gate item 17 and the simplify clause state the same rule. Write's "another section or file" matches spec-gate's "elsewhere". Write gives an order of preference; the gate accepts any of the three remedies; both name the same five directories.
  - "Never offer a waiver ..." agrees with spec-gate item 16 (:111) and tech-lead's no-waiver rule.
  - I grepped agents/, commands/, pipelines/, references/, docs/, templates/ and README for spec-gate item ranges, waivers and the simplify limits. Nothing contradicts the change.
- **Plugin paths stay portable**: holds. The only new plugin path is `${CLAUDE_PLUGIN_ROOT}/agents/spec-gate.md`.
- **Merging stays gated**: holds. No gh call added.
- **State upgrades are never skipped**: n/a. No REPO.md field, state format or layout change, so no migration is needed.

spec-checklist: all items applied. The Engine invariants item holds as above. Scope, naming and Key surfaces are untouched. No open question was answered with a constant (ticket and PROJECT.md have none).

## Bot reconciliation

REPO.md has no `reviewBot` block, so the bot was skipped.

## Linter

commands.lint: clean, shellcheck included.

## Conventions

- **Style sources**: CLAUDE.md, references/common.md and upgrade.md were checked; shipped text has no ticket ids or factory pointers.
- **Sibling items**: spec-gate item 17 follows the shape of items 15-16: a bold title with the risk tag in parentheses, like "(`high` risk only)" at :102.
- **Write bullet**: follows the neighbouring bullets' imperative form (ticket.md:150).
- **CHANGELOG entry**: in the same form as the neighbouring entries.

## Correctness / Review checklist

- **Every diff**: no REPO.md field change. `${CLAUDE_PLUGIN_ROOT}` is used. Rules are consistent, per the grep above. The CHANGELOG has an entry.
- **Engine prompts**: each new step has an owner who already holds the inputs it needs. A headless pass has no dialog and writes nothing outside the repo.
  - The ticket agent and spec-gate search the code repo they already read; spec-gate reads origin/<base> or a scratch checkout.
  - Simplify already loads the brief.
- **Scripts / Bot / Hook**: not touched.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- CHANGELOG.md:7-8: "flags an added exception clause that does neither nor edits every statement of the rule" reads awkwardly. It is accurate, but "that is neither designed out, scripted, nor followed by edits to every statement of the rule" would read more cleanly. Also, the entry says "a rule stated in other files" while the bullet says "another section or file". The entry says less than the code, not more, so it is not a defect.
- Lines over 100 columns: agents/ticket.md:233-234 (117) and spec-gate.md:113-117 (102). The files already have many such lines (ticket.md 41, spec-gate.md 22) and no style source sets a limit.

## Coverage

- **Files reviewed in full diff**: CHANGELOG.md, agents/spec-gate.md, agents/ticket.md, commands/manage.md.
- **Read for consistency**: spec-gate.md (whole file), ticket.md:130-175 and :225-240, manage.md:1176-1245, docs/guide.md, README.md, templates/ticket.md, and the grep hits in implementer.md, review.md and tech-lead.md.
- **Not available**: no REVIEW.md, no reviewBot, no LSP for prose. No LESSONS entry other than the CHANGELOG one applies, and that one was checked.
