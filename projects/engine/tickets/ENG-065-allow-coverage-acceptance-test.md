# ENG-065: Acceptance test that allow.sh covers every script the prompts call

- **Type**: Chore
- **Component**: scripts
- **Milestone**: none
- **Priority**: high
- **Risk**: low
- **Invariants**: none
- **Unverified assumptions**: none
- **LOC estimate**: 90 (one new test file, tests/acceptance/test_allow_coverage.py; no business logic)
- **Depends on**: none
- **On merge**: none
- **Source**: BACKLOG.md item "Add `tests/acceptance/test_allow_coverage.py`" (retro 2026-11-16, high); evidence ENG-049 Rework 3, ENG-051 Re-specs 5-7, ENG-057, ENG-062

## Context

Several tickets shipped a prompt that calls a script `allow.sh` does not allow, or calls an allowed
script in a form the rule's prefix does not match (a `timeout` or env prefix in front), so a headless
pass stopped on a permission prompt. Nothing checks the prompts against the rules. A Chore: no behavior
the owner sees changes, and no existing test changes its assertions.

## Scope

- Add `tests/acceptance/test_allow_coverage.py` on `tests/acceptance/fixture.py` (`ScratchCase`), run by
  `commands.acceptance`. Nearest siblings: the `allow.sh` cases in `tests/acceptance/test_checkout.py`
  (`InstallDocsTest`) and `tests/acceptance/test_checks_evidence.py`.
- Collect the call sites: every place under `commands/`, `agents/`, `pipelines/`, and `references/`
  that runs a plugin script, as `bash` or `python3` followed by `${CLAUDE_PLUGIN_ROOT}/scripts/<name>`.
  The path appears quoted (`"${CLAUDE_PLUGIN_ROOT}/scripts/x"`) and unquoted, inside inline code, in
  fenced blocks, and in shell variables such as `L="bash ${CLAUDE_PLUGIN_ROOT}/scripts/lock.sh"`
  (examples: commands/manage.md, pipelines/discovery.md, agents/tech-lead.md). A mention of a script
  with no `bash`/`python3` in front (agents/tech-lead.md has a wrapped line) is a call form to handle
  deliberately: either parsed or asserted absent, the implementer decides from what the prompts hold.
- Run `scripts/allow.sh` in a scratch repo with every flag (`--with-run --with-prs --with-merge`) and
  take the printed rules (`allow.sh` prints only rules it adds, so start from no settings file).
- Per script, the rule must name that script, and each call site's `bash`/`python3` token must be the
  start of the rule's prefix: nothing such as `timeout 60`, `VAR=1`, or `env` directly in front of it
  on the same command. A rule that allows only a subcommand (`serve.sh stop`/`status`, with `start`
  gated by `--with-run`) is matched on its subcommand.
- Scripts that must stay unallowed are an explicit table in the test, each with its reason (examples to
  check against the code: `state-version.sh`, `next.sh`, `push.sh`, `init-state.sh`, `allow.sh`
  itself, `question-bot.sh`, `fold-knowledge.sh`, `discovery.sh`; the implementer decides which belong
  from `allow.sh`'s header and the prompts). A call to a script that is neither allowed nor in the
  table fails the test. A script that should be allowed but is not (a gap the test finds) is not fixed
  here, since changing `allow.sh` changes what owners' repos permit: list it in the table with its
  reason and report it as an out-of-scope finding for a follow-up ticket.
- Update `CHANGELOG.md` only if the repo's rule for test-only changes asks for it (CLAUDE.md: each change
  goes in `## Unreleased`); add one line.

**Out of scope:** changing `scripts/allow.sh` or any prompt; allowing additional scripts; the `gh`
rules (`gh pr create/ready/merge`).

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] The test fails when a prompt under `commands/`, `agents/`, `pipelines/`, or `references/` calls a
      script that `allow.sh` (with every flag) has no rule for and the exemption table does not list
      (demonstrated by a case on a synthetic prompt text or by the implementer's recorded mutation).
- [ ] The test fails when a call site puts `timeout` or an env assignment in front of an allowed
      script's `bash`/`python3` token; a case covers each.
- [ ] Each exempt script in the table has a non-empty reason, and a test fails when a listed script is
      no longer called by any prompt or is in fact allowed (a stale entry).
- [ ] The call-site collection finds the quoted, unquoted, and shell-variable forms; a case asserts
      the collector returns a script that appears only in each form.
- [ ] The test passes on the base prompts and rules, with every script it finds either allowed or
      listed; the implementer's report lists each exempt script with its reason and names any gap as
      an out-of-scope finding.
- [ ] Pre-existing tests keep their assertions; `commands.lint` and `commands.acceptance` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none
