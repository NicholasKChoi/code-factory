# ENG-276 ticket 7 (re-spec 2)

Ticket: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md`

## Summary

ENG-276, "Port checks-evidence.sh to checks-evidence.py" (scripts, Feature, M7, standard risk, about 80 LOC). Depends on ENG-264, ENG-266, ENG-268, ENG-274, ENG-275, all now on `main`. I folded in the spec gap from review 6 (finding 1). The old wording, "`origin.commit` set to this PR's base tip", pinned the tip of the dependency branch (`196bb49f`). That commit is not on `main`, and once the squash merge deleted the branch, no fetched ref held it. The M7 design asks for "a commit on `main`". ENG-275 is merged now (squash `f4324ca`). The ticket says this:
- The branch is rebased onto `origin/main`.
- `origin.commit` is the full SHA of the branch's merge-base with `origin/main`. A dependency branch tip is never pinned.
- The implementer does the re-pin, in the rework that rebases the branch.
- A later rebase onto a newer `main` needs no re-pin. The old pin stays on `main`. If a `main` commit edits `scripts/checks-evidence.sh`, the rebase hits a conflict with this PR's deletion and stops, so a new pin gets chosen.

Criterion 2 is now `(respec 2)` and is checked by commands: `git merge-base --is-ancestor <origin.commit> origin/main`, plus a `git diff --quiet` of `scripts/checks-evidence.sh` between the pin and the merge-base. Under `CI=true` the `sh` model cases must run. The rest of Scope keeps its behavior.

To clear lint path errors against the new base, I made three small updates:
- `scripts/merge.py` replaces the gone `scripts/merge.sh` in the Scope 4 docstring sites.
- The stale `ci-wait.sh` / `required-checks.sh` notes in Scope 2 and 3 are gone. The base header and `test_plugin_callers.py` already use the `.py` names.
- New files are marked as new.

Evidence: at `origin/main` (`5351180`), `scripts/checks-evidence.sh`, `ci-wait.py`, `required-checks.py` and `plugin.py` are identical to `196bb49f` (`git diff --stat` is empty). So the model's states and transitions stand, and only the pin moves.

Branch work at `5fa384c` stands except the pin. The branch needs a rebase onto `origin/main` and a new `origin.commit`. Review findings 2 (missing mutation claim rows) and 3 (docstring text) are implementation rework, not spec. The ticket does not change for them.

Diagrams: none (single component; "no diagram required" line kept).

Open questions: none.

## Overlap and lint

`ticket-lint.py --graph ... --spec` prints no errors. The `sibling-overlap` warnings stand, for these reasons:
- Shared doc sites (`commands/upgrade.md`, `references/manage/*.md`) get a one-line name swap from each port, in different lines.
- `scripts/allow.py`, `scripts/plugin.py`, `scripts/gate.py` and `tests/acceptance/modelcheck.py` are named only as pointers. This ticket does not edit them. `test_gate.py` and `test_plugin_callers.py` get only this script's rows.
- `origin/main` is a git ref, not a file.

All but the `origin/main` and `modelcheck.py` pointers were there before this re-spec.

Out of scope, for the designer: review 6 notes that every stacked M7 port has the same problem. The design line "The port ticket sets it to its base tip" should say "the merge-base with `main` after the dependency merges, re-pinned by the implementer on rebase".

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-276-port-checks-evidence.md
risk: standard
questions: 0
