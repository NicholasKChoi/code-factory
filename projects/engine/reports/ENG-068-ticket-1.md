# ENG-068 ticket report 1

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-068-spec-gate-untested-hotspot-bar.md

Chore, component agents, Milestone none, standard priority, Risk standard, about 25 lines of prose, no dependencies, On merge none. Adds a `high`-risk-only Check item to `agents/spec-gate.md` (Review-focus-class decisions need a failing-if-broken test criterion; text-only logic gets "move into code with a test" or an `owner` waiver gap) and extends the `agents/ticket.md` Write by-eye-logic bullet to match. Also covers a docs re-check and a CHANGELOG entry. Tech-lead unchanged. Criteria are prose-scenario based (merge-decision ticket in manage.md) and the report must quote base and changed prose.

Diagrams: none (single-component, one-line sentence). Open questions: none. Overlap: none with ENG-067 (Out of scope names its files).

Notes: `git fetch origin` printed a lock error on `refs/remotes/origin/code-factory-state`; `origin/main` was still readable and used. The working-tree `agents/spec-gate.md` differs from origin/main (fetch wording), so Scope names items by position, not text. ticket-lint passed. No scratch checkout made.
