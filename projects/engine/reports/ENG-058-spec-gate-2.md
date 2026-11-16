# ENG-058 spec gate 2

Verdict: READY

Base read: origin/main (918c29d) commands/manage.md. The Final summary has the seven steps the ticket names. Handoffs sits under Mode: drive. The commit-failure paragraph exists and amends the built message with a Needs you item and a Factory issues bullet. Both gaps from gate 1 are closed:

- A failed filing logs an `issue:` line before `ended`, with no exception, and the message is amended with the Factory issues bullet.
- The message is amended after filing to name each filed `Q<n>`, before `ended` and the commit.

Other mode-end statements that must agree are at manage.md lines ~64-66, ~358, ~741-742, ~826, and ~1050. The ticket covers them with "examples, not a closed list". Docs, risk, invariants, contracts, diagrams, and size are fine. This is prompt-only work with no test dependencies. The CHANGELOG `## Unreleased` section exists.

## Notes

- Scope says "Owner questions rule" for naming each `Q<n>`. The rule is the Filing bullet under Question board (manage.md ~345), not the Owner questions section. The implementer will find it either way.
- The Filing rule also logs `needs-you: Q<n> <question>`. The new step should log that line before `ended` for each filed handoff. The ticket does not say so. This is a minor point the implementer can resolve from the existing rule.
