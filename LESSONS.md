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
