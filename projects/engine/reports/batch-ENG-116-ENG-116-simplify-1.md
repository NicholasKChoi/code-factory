# Simplify pass: ENG-116 (eng-116-bug-tickets-link-docs, tip 7c0bb709)

Ran /simplify (4 parallel cleanup agents: reuse, simplification, efficiency, altitude) over `HEAD~1..HEAD`. Style sources and LESSONS.md were loaded; no unit tests run because nothing changed. No commit.

Skipped findings (each changes behavior, reaches past the diff, or is a judgment call between near-equal prose):
- Reuse: the standalone/debug pipelines hand-write the `(docs)` BACKLOG bullet where `scripts/control.py file docs` exists. Adopting it adds a drive-request side effect and needs a manage.md match step, so it is a behavior change; belongs in a follow-up.
- Reuse: `spec_tokens` vs `scope_paths` near-duplicate tokenizers. Different filters, minor; skipped.
- Altitude: move docs-item filing into a script. Out of the diff's scope; follow-up candidate.
- Simplification: the Docs line format is stated in the template, agents/ticket.md, and the lint header; the docs search and the proposed-docs-item rule are repeated across agents/ticket.md and the pipelines. Each copy sits in a different reader's file; consolidating risks dropping a rule a reader needs. Skipped.
- Simplification: lint header lists `docs` rule in a paragraph beside the rule list; test helper `.replace` patching. Cosmetic; skipped.
- Efficiency: nothing real (a second in-memory `docs_line` call).

simplify-proof: eng-116-bug-tickets-link-docs no-change /simplify ran its four review angles on the branch diff and changed nothing.
