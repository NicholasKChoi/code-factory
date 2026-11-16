# ENG-062 review 1

- Branch: eng-062-load-state-version-denied, tip 939304e, base origin/main a62eb1f (merge-base matches)
- Diff: commands/manage.md (Load state, Fallback denied-call bullet, New project, Mode: `drive` Handoffs), CHANGELOG.md
- Verdict: **APPROVE**

## Blocking findings

None.

## Spec gaps

None.

## Prose-only Bug record

Present and discriminating. Scenario given, base prose quoted with file and base SHA a62eb1f (verified
against `git show a62eb1f:commands/manage.md` lines 26-28 and 79-81), changed prose quoted. The base text
after the call starts at "When `state-version.sh` exits 1" and gives no instruction for a denied call, so the
base prose does not already give the right behavior.

## Acceptance criteria

1. Drive pass, `questionBoard` true, denied first call: **pass**. manage.md:26-30 (fails closed; "a denied call
   or an empty result never reads as current"; no auto-upgrade, no mode work, no lock), :32 (item is plain
   `allow.sh` via the Fallback bullet), :37-38 (handoff, then `blocked: state version check failed`, distinct
   from `blocked: state upgrade required`).
2. Same denial, `questionBoard` false: **pass**. manage.md:39-40 (file nothing, same line, item in final output).
3. Exit 2 with `$PROJECT_DIR` existing: **pass**. manage.md:33-34 defers to New project; :96-98 reworded to
   cover both cases ("whether or not `$PROJECT_DIR` exists"), one statement of the rule, `/code-factory:init`
   and its existing `blocked:` line.
4. Other nonzero exit: **pass**. manage.md:35 (item names the script's printed message), fail-closed from :26-30.
5. No lock held, nothing released: **pass**. manage.md:29-30 covers every first-call failure path.
6. `status` states an outcome for each: **pass**. manage.md:27-28; for exit 2 the outcome is the New project
   rule's `/code-factory:init` (see note 1).
7. Fallback bullet covers the first call, intro and lock-release sentence unchanged; Handoffs names the item:
   **pass**. manage.md:87-90 (command kept), :75-82 unchanged in diff, :848-852.
8. No INVARIANTS.md regressions: **pass** (below).

## Invariants

- Rules agree across agents (commands/**): holds. `git grep` for `blocked:`, `state-version`, and
  `state upgrade required` over the repo finds only manage.md statements (all updated consistently) and
  init.md:22-25, which covers only exit 1 in an interactive init and does not contradict. Manager lock
  ("at Load state when an auto-upgrade runs") still holds since the failure path runs no auto-upgrade.
  No script, bot, or docs file parses `blocked:` reasons (drive-loop.sh, bot/, docs/ have none).
- State upgrades are never skipped: not touched by path (no templates/migrations/state scripts); the change
  makes an unknown version stop rather than proceed.
- Merging stays gated, Plugin paths stay portable: no gh pr calls added; only `${CLAUDE_PLUGIN_ROOT}` paths.

## spec-checklist

All applicable items hold: no Key surface names changed; nothing out of scope (CONTEXT.md, PROJECT.md,
ticket) implemented; no invented constants; engine-invariant items as above.

## Doc claims checked

- "exit 2 (`no REPO.md in <dir>`)": scripts/state-version.sh:9 prints `no REPO.md in $dir`, exit 2. True.
- "takes no lock; no lock is held yet": the lock is taken at Auto-upgrade step 1 or in the mode, both skipped. True.
- CHANGELOG entry: each sentence matches manage.md at the tip ("any other nonzero exit but 2 names the
  script's message"; New project rule "now applies whether or not the project dir exists"). True.

## Linter

`commands.lint` run in the scratch: clean (no output).

## Review bot

No `reviewBot` block in REPO.md; skipped.

## Review checklist (REPO.md)

- Every diff: no REPO.md field or format change; no migration needed; `${CLAUDE_PLUGIN_ROOT}` used; rules
  grep done (above); CHANGELOG `## Unreleased` entry present.
- Engine prompts: the new step is run by the manager; it reads `questionBoard` (PROJECT.md) and files a
  board handoff before any lock, the same pattern the existing Fallback already uses for a required upgrade.
  Works headless: no dialog where the board is the channel; ends with a `blocked:` line.
- UI inspection: not applicable (no UI; `commands.preview` empty).

## Non-blocking notes

1. manage.md:96-99, New project: for `status` with REPO.md missing and no `$PROJECT_DIR`, the first sentence
   excludes `status`, and the next starts "Otherwise, when `$PROJECT_DIR` does not exist, ignore any mode
   word". A literal reader could take `status` into "Otherwise" and run the project stage. Load state:27-28
   ("goes on with the rest of its read-only report") makes the intent clear, and "Otherwise" most naturally
   means REPO.md present. A future edit could say "With `REPO.md` present and `$PROJECT_DIR` missing".
2. manage.md:848-852, Handoffs says "a failed first `state-version.sh` call" is filed before the pass stops;
   exit 2 is also a failed first call, but Load state routes it to New project's rule, which files nothing.
   The parenthetical ("plain `allow.sh` or the script's message") points at the two non-exit-2 items, so no
   contradiction; "other than exit 2" would remove the reading.
3. Handoffs' clear-on-condition rule gives examples ("the retro ran, `stateVersion` is current"); a
   first-call item clears once the call succeeds, which a reader can infer. Out of scope: state-version.sh
   under `set -e` would report an internal failure as exit 1 (indistinguishable from "behind").

## Coverage

Reviewed: full diff (commands/manage.md, CHANGELOG.md), manage.md Load state through Manager lock, Handoffs,
Mode: `status`; commands/init.md:18-30; scripts/state-version.sh; repo-wide grep for `blocked:`,
`state-version`, `allow.sh`, `upgrade.auto` across agents/commands/pipelines/references/scripts/bot/docs/README.
No tests to judge (prose-only Bug). Nothing left unreviewed.
