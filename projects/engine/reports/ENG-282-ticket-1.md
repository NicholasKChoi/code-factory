# ENG-282 ticket report 1

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-282-checkout-model.md`

Summary: "Add the total state-machine model and model test for checkout.sh" (Chore, M7, component scripts, test-only). It adds `tests/acceptance/models/checkout.json` and `tests/acceptance/test_checkout_model.py` (a `ModelCase` subclass, `from modelcheck import ModelCase`), run on the live `.sh` only. Business logic is 0 lines; the test and model are large. Depends on ENG-264 (sibling draft, read as its Scope end state). Criteria: the model loads and passes on the live `.sh`; all six subcommands and exits 0-5 are covered; a named case list (clean keeps and removes, scratch and remove refusals, task exits 4/5/1/3/2, fetch, convert incl. mount point exit 3, bad slug) has transitions whose `to` predicates read what is left on disk, with mutation records; no gh call and origin unchanged; patterns are impl-neutral (`{script}`, no `bash` or `.sh`) so ENG-283 can reuse the model; `test_checkout.py` and `checkout.sh` unchanged.

Risk: set `standard`. `REPO.md` criticalPaths names `scripts/checkout.sh` (symbols `read_rows`, `judge_checkout`, `clear_scratch_path`), but the ticket alters none of them. Lint's `critical-path` warning stands for that reason: Scope names the file only to say it is untouched.

Type: launch Chore, written Chore (no behavior change, no edit to pre-existing assertions).

Diagrams: none (single-component, test-only).

Open questions: none. Sibling overlap: ENG-264 owns `fixture.py` and `modelcheck.py`; this ticket depends on it and edits neither except a helper it cannot do without (to be named in the implementer's report). `ticket-lint --graph --spec` printed no `sibling-overlap` warning. ENG-283 must set `origin.commit` to its own base.

Lint: errors none (Invariants fixed to name "Merging stays gated"); one warning, explained above.

No scratch checkout was created. The repo was read through `git show origin/main` after `git fetch`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-282-checkout-model.md
risk: standard
questions: 0
