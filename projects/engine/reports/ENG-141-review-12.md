# ENG-141 review 12

- Branch eng-141-merge-denial-handoff, tip eb0613be9149e4815aaabc504df474ee886e5582, base origin/main
  ecfbf536c0b0ae0e3010f4746d7227a86db9807f (current with `git ls-remote origin main`). Not stacked.
- Mode: full review after re-spec 3 (earlier review: ENG-141-review-8.md, NEEDS_SPEC; both of its spec
  gaps were settled by re-spec 3)
- Type: Bug (prose-only), risk standard
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None. Re-spec 3 settled review-8's two gaps. The ticket is now a prose-only Bug with regression
scenarios, and common.md carries the call-shape statement.

## Prose-only Bug regression record

The implementer report (ENG-141-implementer-11.md) holds both scenario records. I checked each against
`git show ecfbf53:<file>`:

- Scenario 1 (`merge.sh run` denied while the current rule is in settings.local.json): the base
  `commands/manage.md` Auto-merge paragraph (ecfbf53, lines 1507-1511) is quoted accurately. The
  elisions drop only the babysit parenthetical. The base prose gives the
  `allow.sh --with-merge [--user] <code repo>` handoff without checking for the rule, which is the
  wrong behavior. The changed Auto-merge text and the Denied call rule are quoted, and they produce
  the report-or-run-by-hand item with no `allow.sh` command.
- Scenario 2 (commit, then push with `push.sh`): the base common.md bullet (ecfbf53:61-62) is quoted
  exactly and allows the `&&` chain. The changed bullet makes `push.sh`, an allow-listed script, its
  own call. agents/babysitter.md:45-52 now shows that shape.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | (respec 3) merge.sh denied with current rule present: no `allow.sh`, rule exists, names call, report or run by hand; base vs changed quoted | pass | manage.md:50-53 (present branch), :1548-1553 Auto-merge points to it; record verified above |
| 2 | (respec 3) commit then push: push is its own call per common.md; base quoted | pass | references/common.md:63-65; babysitter.md:45-52; record verified above |
| 3 | No script, migration, or code changes; pre-existing tests unchanged | pass | `git diff --name-only` lists only `.md` files; no test touched |
| 4 | (respec 3) one denied-call rule: both files, missing/unreadable = no rule, present and absent handoffs, flag list with `--with-run` | pass | manage.md:38-53; the flags match scripts/allow.sh:5-17 and its rules array (none / `--with-run` run.sh, serve.sh start / `--with-prs` pr, push, rebase / `--with-merge` merge) |
| 5 | (respec 3) common.md states one-command-alone and points to manage.md "Plugin script calls"; the `&&` allowance no longer covers these calls | pass | references/common.md:63-65 |
| 6 | (respec 1) present only on the current-path rule | pass | manage.md:41-46 |
| 7 | (respec 1) every manage.md denied-call site points to the rule | pass | :73 Load state; :128-129 Fallback; :1008-1009 Reconcile pull-main; :1094 Handoffs; :1548-1553 Auto-merge plus pr/push/rebase sentence; :1634-1635 babysit CI wait. No site hands off `allow.sh` on its own |
| 8 | (respec 1) upgrade.md permissions check counts only the current rule | pass | commands/upgrade.md:33-38; the question-bot `start` case is kept |
| 9 | (respec 1) call-shape rule's banned and allowed forms | pass | manage.md:21-37, every listed form present |
| 10 | (respec 2) no shorthand, wrapped, substituted, or chained allow-listed call in commands/agents/pipelines/references | pass | I grepped every allow-listed script name (from allow.sh's rules array plus run/serve/pr/push/rebase/merge) for `$(`, `&&`, `\|\|`, pipes, `timeout`/env/`cd` prefixes, `L=`/`G=`/`D=` and `$L`/`$G`/`$D`. I also scanned every fenced block that holds more than one command with a script call. The only `$(` hits are the owner-run `allow.sh` commands, which are exempt. The two multi-command blocks are upgrade.md:25-28 ("each as its own call") and the babysitter git block, whose push is now separate |
| 11 | (respec 2) command-substitution ban; ticket-lint gets its path from a separate code-repo.sh call | pass | manage.md:26-28; spec-gate.md:38; ticket.md:238; manage.md:685-686 |
| 12 | (respec 2) init.md uses the argument, else `locate.sh` alone | pass | commands/init.md:12-23 |
| 13 | (respec 3) CHANGELOG entry: call-shape rule plus common.md pointer, rule check, current-path match | pass | CHANGELOG.md:5. I read every clause against the whole branch diff, and none claims more than the branch does (see the note below on the placement of one parenthetical) |
| 14 | No absolute plugin path | pass | the added lines have no `/home/`, `/Users/`, or `.claude/plugins` path |
| 15 | No INVARIANTS.md regressions | pass | see below |

## Invariants touched

- **Rules agree across agents**: holds.
  - common.md now carries the call-shape rule for agents and points to manage.md.
  - The denied-call handoff reads the same at every manage.md site.
  - upgrade.md's current-rule match agrees with manage.md's Denied call. Its "a gap of only
    `checks-evidence.sh`... prints plain `allow.sh`" (upgrade.md:49) agrees with the new base-group
    handoff for `checks-evidence.sh`.
  - retro.md:49 (no env, `timeout`, or variable prefix) agrees.
  - No agent hands off an `allow.sh` command itself.
  - docs/guide.md and README.md state no rule this diff changes.
- **Merging stays gated**: holds. There is no new `gh pr create/ready/merge` or `merge.sh` call; only
  the Auto-merge handoff text changed.
- **Plugin paths stay portable**: holds. Every changed call uses `${CLAUDE_PLUGIN_ROOT}`.
- **State upgrades are never skipped** and **No owner answer is lost**: not touched (no paths matched).

spec-checklist: the Engine invariants items for agents/commands/pipelines/references are covered
above. Contracts, Scope, and Naming hold: no Key surface changed, PROJECT.md has no open questions,
and the diff is within the ticket's Out of scope.

## Linter

I ran `commands.lint` in the scratch through run.sh: exit 0, no output. No script or Python file
changed.

## Review bot

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Conventions

- The new manage.md section and the changed blocks follow the surrounding prose style.
- The `bash "${CLAUDE_PLUGIN_ROOT}/scripts/<x>"` form matches the existing quoted examples, for
  example manage.md:1613 and :1624.
- LESSONS.md:
  - The CHANGELOG lesson was applied: I reread the whole entry against the whole diff.
  - The allow-group lesson applies to the new standalone `code-repo.sh` call. The ticket's Out of scope
    already states that the call is unallowed and may stop for approval, as the nested form could
    before.

## Non-blocking notes

- CHANGELOG.md:5: the parenthetical "(a missing or unreadable file counts as no rule)" sits inside
  the "with it present" clause, but it qualifies absence. A suggested reorder that keeps every fact:
  "with it absent (a missing or unreadable file counts as no rule) the handoff gives the `allow.sh`
  command, with it present the handoff says the rule exists, names the denied call, gives no
  `allow.sh` command, and asks the owner to report the call or run it by hand."
- references/common.md:63: "(one `scripts/allow.sh` writes a rule for)" drops manage.md's "under any
  flag". An agent could read it as the base group only and treat `push.sh` or `run.sh` as exempt.
  Adding "under any flag" would match manage.md:21-22 and the ticket's definition.
- commands/manage.md:685-686: `<code repo path>` has no "with the path it printed as" lead-in, unlike
  spec-gate.md and ticket.md. The meaning is clear (carried over from review 8).

## Coverage

- Files reviewed: every file in the diff (CHANGELOG.md, agents/babysitter.md, agents/spec-gate.md,
  agents/ticket.md, commands/drive.md, commands/file.md, commands/init.md, commands/manage.md,
  commands/upgrade.md, pipelines/debug.md, pipelines/discovery.md, references/common.md).
- Also read: scripts/allow.sh (header, rules array, how the path resolves), manage.md Handoffs and the
  babysit CI wait, retro.md:49, and the base prose at ecfbf53 for both regression records.
- REPO.md Review checklist:
  - Every diff: no REPO.md field or format changed, so no migration was needed. The CHANGELOG entry
    is present. The rules-agree grep found no contradiction.
  - Engine prompts: each step traces to the manager or the agent named. The `code-repo.sh` value
    passes as a literal argument.
- No tests were edited, and the Bug is prose-only, so there was no mutation record to check. No LSP
  was used (prose diff).
