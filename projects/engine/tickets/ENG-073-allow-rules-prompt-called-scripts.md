# ENG-073: Add allow.sh rules for the scripts prompts call (next, fold-knowledge, discovery, question-bot start, push)

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: none
- **Unverified assumptions**: Claude Code matches a `Bash(bash <path> <sub> *)` allow rule against the command as the agent writes it (the existing `serve.sh stop *` rule already relies on this); the coverage test only checks rule text against prompt text, not the permission checker
- **LOC estimate**: 25 (allow.sh rules and header comment, the test's exempt table, two doc sentences)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "allow.sh has no rule for scripts that prompts call" (standalone chore); owner answered Q74 with option B (add the missing rules)

## Context

`tests/acceptance/test_allow_coverage.py` exempts five scripts that prompts call but `scripts/allow.sh`
has no rule for, each marked `gap:`. A headless drive pass is denied outright on an unallowed call
(`commands/init.md` Permissions), so each gap stalls or degrades a pass. The owner asked that the
decision be made per script from the code and docs; none of the docs or script headers says any of
the five is deliberately unallowed.

Per-script decision (evidence from `origin/main`):

| Script | Called by | What it does | Decision |
|--------|-----------|--------------|----------|
| `next.sh` | `commands/manage.md` Mode `next` step 2, every drive pass | read-only; prints `pick:`/`why:`/`forced:`; exit 0, or 2 on a usage or read error; shells out to `discovery.sh due` | base rule, any arguments |
| `discovery.sh` | `pipelines/discovery.md` (`due`, `record`); `next.sh` | `due` fetches the base branch and may run `gh issue list`; `record` writes `discovery.json` in the state dir, which base rules already grant Write on; exit 0 when any scanner is due, 1 when none (`due`) | base rule covering `due` and `record` |
| `fold-knowledge.sh` | `commands/manage.md` Files, when a project still holds per-project knowledge files | moves files inside the state dir, stages and commits nothing, idempotent; exit 1 when `projects/` is missing | base rule, any arguments |
| `question-bot.sh` | `commands/manage.md` Question board Bot step, `start` only | `start` registers the board, installs discord.py into a venv on first use, and starts a background network process; denial is handled today: manage logs an `issue:` and keeps filing on the board | base rule for the `start` subcommand only; `stop`, `status`, `forget`, `install-service`, `uninstall-service`, `run` are owner commands no prompt calls and stay unallowed. Not deliberate: it only runs when the owner has set up `discord.env` and `questionBoard`, and a headless pass otherwise never restarts the bot |
| `push.sh` | tech-lead, rebase, babysitter, debug (`agents/*.md`, `pipelines/debug.md`) | `git push origin <args>` with an HTTPS retry; passes arbitrary arguments, so it can force-push or delete a remote branch; exits with the last attempt's status (0 pushed, 1 remote rejected, 124/137 timeout, 128 transport, 2 bad `CODE_FACTORY_PUSH_TIMEOUT` or missing checkout, 1 no checkout dir) | opt-in group `--with-prs`, with `gh pr create`: the tech-lead's draft PR cannot exist without the push, the two form one "publish branches" permission, and a remote-mutating call must not be in the always-on base. Unlike the others, this is the one deliberate omission from base, now stated |

`init-state.sh` and `allow.sh` stay exempt with their existing reasons (interactive init only; edits
the owner's permissions).

## Scope

- `scripts/allow.sh`: add the base rules for `next.sh`, `fold-knowledge.sh`, `discovery.sh`
  (subcommands `due` and `record`, or one rule covering both), and `question-bot.sh start`; add a
  `push.sh` rule under the `--with-prs` group. Rule shape follows the existing ones (`bash $scripts/<name> *`,
  subcommand-scoped where above). Update the header comment's list of always-allowed scripts and the
  `--with-prs` line so they match.
- `tests/acceptance/test_allow_coverage.py`: remove the `EXEMPT` entries for the five scripts (the stale-entry
  test then keeps them out) and keep `init-state.sh` and `allow.sh`. Every remaining exempt reason stays
  accurate. Add a test that the base rules (no flags) include the four base-group scripts and not
  `push.sh`, and that `--with-prs` adds `push.sh`. The sibling item about the prefix check's limit is out of scope for this file.
- Docs the change makes incomplete: `commands/init.md` Permissions, the `--with-prs` bullet (names only
  `gh pr create`) and the base bullet; `commands/manage.md` Auto-merge denial paragraph (the one naming `gh pr ready`, `gh pr merge`, and `checks-evidence.sh`) that sends
  the owner to `--with-prs` only when `gh pr create` is denied (a denied `push.sh` call now leads to
  the same flag). Scope names the statements; the implementer writes the replacements. Grep the other
  prompts and `docs/guide.md` for the same permission lists; as of the base none besides these.
- Existing tests that pin allow.sh output: `tests/acceptance/test_checkout.py`, `test_task_clones_migration.py`
  (examples) assert "added 0 rule(s)" on a second run and rule presence; they must keep passing with
  their assertions unchanged.
- `CHANGELOG.md` `## Unreleased`: one entry.

**Out of scope:** the coverage test's prefix-check limit note (sibling item); a new flag or new rule group
beyond `--with-prs`; changing `run.sh`, `serve.sh start`, or `gh` rules; `commands/upgrade.md`'s
auto-detected missing-rule check; migrations (no `REPO.md` field or state format changes, and an
existing owner reruns `allow.sh`, which is idempotent); the `checks-evidence.sh` group wording in
`commands/manage.md` (already base in allow.sh).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Pre-existing tests keep their assertions (Chore: no behavior the owner sees changes beyond the allowed calls).
- [ ] With no flags, `allow.sh` prints rules covering a bare-argument `next.sh`, `fold-knowledge.sh`, `discovery.sh due` and `discovery.sh record`, and `question-bot.sh start`; a test fails if any of the four is missing.
- [ ] `question-bot.sh` is allowed for `start` only: a test shows a `question-bot.sh stop` or `install-service` call is not covered by the printed rules.
- [ ] `push.sh` is covered only when `--with-prs` is passed: a test fails if the no-flag output covers it, and fails if the `--with-prs` output does not.
- [ ] `EXEMPT` holds only scripts that no allow.sh rule covers and that prompts call, each with an accurate reason; `test_exempt_entries_are_not_stale` and `test_every_prompt_call_is_allowed_or_exempt` pass over the real prompts with all flags.
- [ ] Re-running `allow.sh` on a settings file that already holds the new rules adds none (`added 0 rule(s)`).
- [ ] `commands/init.md` Permissions and `commands/manage.md` denial paragraph state that `--with-prs` also allows branch pushes through `push.sh`; no doc claims `--with-prs` allows only `gh pr create`.
- [ ] A `CHANGELOG.md` `## Unreleased` entry states the new rules and that `push.sh` is under `--with-prs`.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-16 (review)

Findings (reports/ENG-073-review-1.md): (1) test_allow_coverage.py:141 test_question_bot_is_allowed_for_start_only never asserts `start` is allowed and only inspects the --with-prs output; (2) commands/manage.md:1261 contract wording names a nonexistent "debug" agent and misses the debug pipeline's own push.sh call.

Required fixes:
- [ ] Rework the test as the review's finding 1 states (compute the rules for all flags once; assert `question-bot.sh start x` has no problems; loop the other subcommands against those rules, each must be unallowed). The report has the exact assertion.
- [ ] (text) In commands/manage.md replace the sentence with exactly: "When the tech-lead, rebase, babysitter, or debugger agent reports `gh pr create` or `push.sh` denied, or the debug pipeline's own `push.sh` call is denied, do the same with `--with-prs`, which allows both."
- [ ] Reread the whole CHANGELOG Unreleased entry against the whole diff; fix "stays opt-in" to "is opt-in" for push.sh, and state that `push.sh` is picked up only with `--with-prs`.
