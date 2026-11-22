# Repo lessons

<!-- Rules learned from rework and post-PR review, written by retro. Each entry:
     - <the rule>
       Why: <the evidence>
       Paths: <globs it applies to; omit only for a repo-wide rule>
       Retire when: <the merge or change that makes it untrue or unneeded>
     The manager deletes an entry when a merge meets its Retire when. -->

- A check that guards a destructive step fails closed: every command whose output decides it must stop the step on failure.
  Why: ENG-003 Reworks 1-3 and ENG-004 Re-spec 2 each found a `|| true`, empty-output test, or unwaited process substitution letting a removal proceed.
  Paths: scripts/**, migrations/**
  Retire when: a lint or acceptance helper enforces it.

- A ticket that adds a script, or a prompt call to one, states the script's stdout line forms, every exit code and its meaning, what each caller does on each exit, and the `allow.sh` rule group a headless pass needs for the call (or that the call stays unallowed and what the pass does when denied).
  Why: ENG-051 Re-specs 5-7 and Q61, ENG-062, ENG-049 Reworks 3-4, and ENG-021 Rework 1 each found a script contract or permission rule left unstated.
  Paths: scripts/**, commands/**, agents/**, pipelines/**
  Retire when: tests/acceptance/test_allow_coverage.py lands (drop the allow clause; keep the rest).

- On every pass, rework and text rework included, reread the branch's whole `CHANGELOG.md` `## Unreleased` entry against the whole branch diff, not only this pass's change, and correct any clause the branch no longer does or does not state.
  Why: ENG-030, ENG-049, ENG-054 Rework 2 (entry stale after a rework changed the rule); ENG-032, ENG-042 Rework 1 (entry claimed more than the diff).
  Paths: CHANGELOG.md
  Retire when: the CHANGELOG is generated from per-change fragment files or PR titles.

- An acceptance test does not rest on git behavior that varies by version (auto-gc and maintenance thresholds, which refs a fetch or clone creates, default branch name, advice or error wording). Force the condition with config the test sets, or observe our own command (exit code, a trace2 event, the refs it is told to write), and assert the control condition before the case.
  Why: ENG-005 Rework 2 and ENG-050 Rework 2 each passed locally on git 2.43 and failed on the CI runner.
  Paths: tests/acceptance/**
  Retire when: CI and the sandbox run the same git version, or CI also runs the suite on git 2.43.

- State that two processes must agree on (a lock, a pid or signature file, a request or heartbeat file)
  lives under the per-user state dir (`${XDG_STATE_HOME:-$HOME/.local/state}/code-factory`, empty
  XDG_STATE_HOME treated as unset), never under TMPDIR, which differs between sandboxed sessions, the
  owner's shell, and the systemd bot. A test of it runs two processes with different TMPDIRs.
  Why: ENG-111 (board lock beside TMPDIR) and ENG-112 (serve.sh pid dir from TMPDIR) each let two sessions
  miss each other's state; ENG-114 followed.
  Paths: scripts/**, bot/**
  Retire when: an acceptance test fails on any `TMPDIR` or `gettempdir` use in scripts/ and bot/ outside a
  per-process `mktemp`.
