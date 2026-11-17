# ENG-074 ticket report 2 (re-spec 1)

File: tickets/ENG-074-coverage-test-prefix-limit-note.md. Lint clean.

Both spec-gate fixes folded in:
1. The assignment form is undetected only when the value contains whitespace (`FOO="a b" bash`). "quotes" and "quoted" are dropped from Scope and criterion 1.
2. `timeout` is undetected with options or anything other than a single duration token (e.g. `timeout -k 5 60 bash`). Context, Scope, and criterion 1 say this.

Criterion 1 is tagged (respec 1). A Re-spec 1 section is appended. No diagram, no open questions, no ticket overlap.
