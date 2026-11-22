# ENG-141 ticket author (report 3, re-spec 1)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-141-merge-denial-handoff.md
Read at origin/main ecfbf536c0b0ae0e3010f4746d7227a86db9807f. ticket-lint (with --spec and --graph): clean, no errors or warnings.

## Summary

ENG-141, "Stop the merge-denial handoff from telling the owner to re-run allow.sh when the rule exists". Chore, component commands, Milestone none, Risk standard, no dependencies. The LOC estimate went from 25 to 80; the whole change is prose. Scope now covers four things. (1) The call-shape rule is stated once in manage.md, with its banned forms and its allowed forms listed separately. (2) Every example that breaks the rule is listed: the `$L`, `$G`, and `$D` shorthands in manage.md, debug.md, and discovery.md; the `FACTORY_DIR=$(... locate.sh)` blocks in manage, drive, file, and upgrade; and babysitter.md's `&& push.sh`. (3) The denied-call rule is stated once in manage.md, and all six denied-call sites point to it. (4) "Present" means the current-path rule, in both manage.md and upgrade.md's permissions check. The criteria cover the denied-call rule's two branches, the current-path definition with its other-path case, the site pointers, upgrade.md agreeing with manage.md, the call-shape statement, no shorthand or compound script calls in prompts, no absolute plugin path, and invariants.

## Gaps folded in

1. Call-shape rule contradicted examples: fixed. The rule now lists banned forms (variable as the command word, the call inside an assignment or command substitution, a cd/env/timeout prefix, ;/&&/||/pipe chaining, a trailing exit-code echo, dangerouslyDisableSandbox) and allowed forms (`${CLAUDE_PLUGIN_ROOT}` in the path; `$PROJECT_DIR`, `$FACTORY_DIR`, and placeholders as arguments, written as their values). Commands the owner runs in a normal shell are exempt. The unverified assumption was restated to match.
2. Rewrite sites unlisted: fixed. Every `$L`/`$G`/`$D` site, the four locate.sh blocks, and babysitter.md's push example are listed as examples, with a re-search rule. `$B` (board.py) is out of scope, because board.py is not an allow-listed script and its `answer` call reads stdin through a pipe. LOC raised to 80.
3. Rule exceptions: fixed. One denied-call rule in manage.md. These sites point to it instead of restating it: Load state's outcome, the Fallback bullet, Reconcile's pull-main call, the Handoffs mention, Auto-merge and its --with-prs sentence, and babysit's checks-evidence call. upgrade.md's permissions check uses the same definition of "present". A criterion covers every site.
4. Which rule is present: fixed. The current rule is the exact entry allow.sh would write now. A rule under another path counts as absent and gets the allow.sh handoff. This is a criterion, and it also applies to upgrade.md, which on origin/main matches by script name only.
5. Testable criteria: rewritten as outcomes, with no verification-step wording.

Spec-gate notes: the absolute-path criterion stays as a guard. A committed `.claude/settings.json` is not read on purpose (allow.sh writes only the two files, matching upgrade.md), and Scope says so.

## Diagrams

None (single component, outside the control loop).

## Open questions

none

## Overlap

None found. `tests/acceptance/test_allow_coverage.py` stays with its separate ticket, as before.

## Lint checklist

Skipped (Risk standard; spec-gate runs on it).
