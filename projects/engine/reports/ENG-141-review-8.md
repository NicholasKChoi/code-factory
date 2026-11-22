# ENG-141 review 8

- Branch eng-141-merge-denial-handoff, tip a833c8a0fef4acd03f1f60d86324648e83ca4b2f, base origin/main (not stacked)
- Mode: full review (first review of this branch)
- Verdict: **NEEDS_SPEC**

## Blocking findings

None of category contract/correctness/convention/lint/bot against the code as specified. The verdict
comes from the spec gaps below.

## Spec gaps (NEEDS_SPEC)

1. **Type is Chore, but the change alters behavior the owner sees, and the ticket requires it.**
   The review rule for Chore: no behavior the owner sees changes; when the change cannot be made
   without that, it is NEEDS_SPEC, not a Chore. This ticket's purpose is owner-visible change:
   - the handoff item the owner gets on a denied allow-listed call changes (commands/manage.md:38-50,
     and every site that points to it: :71, :126-127, :1006-1007, :1092, :1546-1551, :1632-1633). With
     the rule present, the owner now gets "rule exists, call denied anyway, approve or report" and no
     `allow.sh` command. A denied `checks-evidence.sh` now gets plain `allow.sh` where Auto-merge gave
     `--with-merge` before;
   - `/code-factory:upgrade`'s permissions check now reports as missing a rule under an older path,
     and prints an `allow.sh` command for it (commands/upgrade.md:33-37).
   Ticket Context ("The change is prose only") does not record an owner approval for a Chore
   exception, unlike ENG-059's (Q62).
   - Decide (ticket agent, through the manager): retype it. The Source is a GitHub issue reporting a
     defect, so **Bug (prose-only)** fits. Then the criterion names the scenario (merge.sh denied with
     its current rule present in settings.local.json), and the implementer records the base prose
     (commands/manage.md Auto-merge paragraph at the base SHA, which hands off `allow.sh --with-merge`
     unconditionally) and the changed prose. That needs no owner question. The other option is to keep
     Chore with an explicit owner approval recorded in Context, which costs an owner question.
   - The implementation already on the branch can stand under either decision.

2. **Agents never see the call-shape rule, and common.md allows what the rule bans.**
   references/common.md:61 tells every agent "One plain command per call, or a short `&&` chain". The
   new rule (commands/manage.md:21-35) bans chaining an allow-listed script call, but only the manager
   reads manage.md. Agents make most allow-listed calls (`checkout.sh`, `push.sh`, `pr.sh`, `run.sh`),
   so an agent following common.md can still write `git commit ... && bash .../push.sh ...`, which is the
   shape this ticket removes from babysitter.md. This falls under the ticket's own invariant "Rules agree
   across agents". Scope says the rule is "stated once in manage.md and pointed to, not restated,
   elsewhere", but it names no pointer from common.md.
   - Decide (ticket agent): whether common.md Shell commands carries the call-shape rule, or a pointer
     to it, with the `&&`-chain allowance excepting allow-listed script calls. If not, record that
     decision and why. The same re-spec can settle both gaps.

## Acceptance criteria

| # | Criterion | Verdict | Evidence |
|---|-----------|---------|----------|
| 1 | Chore: no script, migration, or code changes; pre-existing tests unchanged | pass (letter) / see spec gap 1 | `git diff --name-only` lists only `.md` files; no test file touched |
| 2 | (respec 1) one denied-call rule; reads both settings files; present vs absent handoffs | pass | commands/manage.md:38-50 |
| 3 | (respec 1) present only on the current-path rule; another path gets `allow.sh` | pass | commands/manage.md:39-43 ("A rule for the same script under another path counts as absent") |
| 4 | (respec 1) every manage.md denied-call site points to the rule | pass | :71 Load state; :126-127 Fallback; :1006-1007 Reconcile pull-main; :1092 Handoffs; :1546-1551 Auto-merge plus pr/push/rebase sentence; :1632-1633 babysit CI wait. Grep for `plain \`allow.sh\`` finds only upgrade.md:49 (permissions check output, not a denied-call site) |
| 5 | (respec 1) upgrade.md permissions check counts only the current-path rule | pass | commands/upgrade.md:33-37; `question-bot.sh start` case kept at :38-39 |
| 6 | (respec 1) call-shape rule with banned and allowed forms | pass | commands/manage.md:21-35, every listed form present |
| 7 | (respec 2) no shorthand, wrapped, substituted, or chained allow-listed call in commands/agents/pipelines/references | pass | Searches over all four dirs: `$L`/`$G`/`$D` (none), `$(` with `scripts/` (only the owner-run `allow.sh` commands at init.md:191 and upgrade.md:45, which the rule exempts), env/`timeout`/`cd` prefixes (none), `&&`/`||`/`;`/pipe with a script call (only prose hits), extra shell variables in script arguments (none). Prose cannot carry a test (CLAUDE.md bans wording tests), so this rests on the searches plus reading each changed block |
| 8 | (respec 2) command-substitution ban plus separate `code-repo.sh` calls for ticket-lint | pass | manage.md:23-26; agents/spec-gate.md:38; agents/ticket.md:238; commands/manage.md:683-684 |
| 9 | (respec 2) init.md uses the argument, else calls `locate.sh` alone | pass | commands/init.md:12-23 |
| 10 | (respec 2) CHANGELOG Unreleased entry | pass | CHANGELOG.md:5; each clause checked against the diff, none claims more than the branch does |
| 11 | No absolute plugin path | pass | no `/home/`, `/Users/`, or plugin-cache path in added lines; the example uses `<plugin root>` |
| 12 | No INVARIANTS.md regressions | pass, with spec gap 2 | see below |

## Invariants touched

- **Rules agree across agents**: the denied-call handoff now reads the same at every manage.md site.
  upgrade.md's current-path match agrees with the denied-call rule. retro.md:49 (no prefix before
  `python3`) agrees. Open: common.md:61's `&&` allowance against the new ban (spec gap 2).
- **Merging stays gated**: holds. No new `gh pr create/ready/merge` and no new `merge.sh` call; the
  Auto-merge paragraph changes only its handoff.
- **Plugin paths stay portable**: holds. Every changed call uses `${CLAUDE_PLUGIN_ROOT}`.
- State upgrades / owner answers: not touched (no REPO.md field, template, state format, or bot change).

## Linter

`commands.lint` was run in the scratch: exit 0. No scripts changed.

## Review bot

REPO.md has no `reviewBot` block, so this was skipped.

## UI inspection

Not run: `commands.preview` is empty and the diff has no UI.

## Non-blocking notes

- commands/manage.md:45-47: the flag map lists none, `--with-prs`, and `--with-merge`, but has no
  `--with-run` for `run.sh` and `serve.sh start`. Those two are allow-listed (scripts/allow.sh:71)
  but not in the base group. The ticket's Scope has the same list. "The flag that adds that script"
  covers them, but the parenthetical reads as complete.
- commands/manage.md:45-47 vs base Auto-merge text: the base handoff said "to run in a normal shell"
  and carried `[--user]`. The rule's command carries neither. "Where to run it" is still covered by
  Handoffs (:1093-1094), and an owner with user-level rules gets repo-level ones added, which is
  harmless.
- commands/manage.md:48-50 (prescribed by the ticket): in a headless drive pass, "asks the owner to
  approve that call" has no approval channel. The owner can only report it or run it by hand. This is
  a candidate for the re-spec to word.
- commands/manage.md:683-684: `<code repo path>` is used without the "with the path it printed as
  `<code repo path>`" lead-in that spec-gate.md and ticket.md give. The meaning is clear from
  context.
- The denied-call rule does not say what to do when a settings file is unreadable. Treating it as
  "absent" (which hands off `allow.sh`) is the safe default; the re-spec could state it.
- The implementer's out-of-scope finding (unquoted `${CLAUDE_PLUGIN_ROOT}` in retro.md:49 and
  manage.md:798/842) is allowed by the rule's quoted-or-not assumption. Agreed.

## Coverage

- Files reviewed: every file in the diff (CHANGELOG.md, agents/babysitter.md, agents/spec-gate.md,
  agents/ticket.md, commands/drive.md, commands/file.md, commands/init.md, commands/manage.md,
  commands/upgrade.md, pipelines/debug.md, pipelines/discovery.md).
- Also read for context and consistency: scripts/allow.sh (rule list, flags), scripts/lock.sh header,
  agents/retro.md:40-58, commands/init.md Permissions, references/common.md, docs/guide.md mentions.
- REPO.md Review checklist: ran Every diff and Engine prompts. No REPO.md field or format changed. No
  migration was needed. The CHANGELOG entry is present. Each new step was traced to the manager.
- Pre-existing tests: none edited. No acceptance spec was added or run, so there was no mutation
  record to check.
- No LSP was used (prose diff).
