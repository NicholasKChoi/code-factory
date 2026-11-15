# ENG-004 acceptance-test report 1

Verdict: PASS. Commit d2a294f23d88c40b160e74ec5e116c5ca5ececf0 on eng-004-checkout-sh-scratch-and-clean (impl tip e2f8056).
Harness: tests/acceptance/fixture.py via tests/acceptance/test_checkout.py. Full suite `python3 -m unittest discover -s tests/acceptance`: 192 run, OK, 1 expected failure (pre-existing). Lint passes. No failures, no impl-defects or spec-gaps found.

## Edits to existing test code (behavior unchanged)
- ACTION_LINE regex extended with the closed `kept <path> (<reason>)` list, so every stdout line of every case is checked against the reason list.
- `make_holder` and `source_kind` moved from FetchTest up to CheckoutCase to be shared with ScratchTest (no assertion changed).

## Tests written (ScratchTest, CleanTest, ScratchDocsTest, helper base ScratchBase)
ScratchTest:
- each_ref_form: `origin/<x>`, listed branch, SHA only in a listed task checkout (asserted absent from code repo and origin): created line, sha, detached, clean tree, no tmp.
- clone_config: scratch/project tag, repo, url, refspec, no alternates, no local-only origin ref; task checkout has no project.
- listed_branch: refs/heads at task-checkout sha; rewrite picked up by a new scratch; detached.
- non-task kinds at `<root>/<branch>` (plain, untagged, scratch, file, symlink): origin source, thing left intact; exit 3 when origin lacks it too.
- legacy on a second listed branch: exit 5, leftover and tree intact, no `clone` git call.
- second scratch fresh; interrupted leftovers (plain dir, own scratch) replaced.
- refusals table (plain dir holding checkout at 1 and 3 levels, task, 3 untagged kinds, other-project scratch, file, symlink; legacy exit 5): exit code and root tree unchanged; plus path-named "holds checkouts" message.
- exit 3 for unresolved ref (name, 40-zero sha, origin/nope) and listed branch, with a removable leftover: path and tmp absent.
- bad names; `@` slug for scratch and clean; wrong arg counts (prefixed stderr).
- forced clone / config (code-factory.repo, code-factory.project) failure: exit 1, tmp and path absent.
- tmp dir name `.tmp-test@<name>-XXXXXX` directly under root while running.
- origin fetch failure: `warn:`, exit 0, code repo's origin refs, local-only omitted.
- code repo refs/config unchanged, no `.git/worktrees`; legacy case admin dir unchanged and no extra entry. gh log empty and origin refs unchanged come from the CheckoutCase cleanup (stub gh logger) on every case.
CleanTest: own scratch removed / other project's silent; tmp owner rule (`eng` vs `eng-x`, no-`@`, empty dirs); judgments by path (debug, live statuses, no row, empty-branch row with path = status, HEAD elsewhere); unbounded walk, parent cleanup, sibling kept; root stays; nested checkout not judged; retired/archived/other-project-live (archive row with live status counts retired); unreadable graph exits 1 and removes nothing (then removable once fixed); untagged x3 kept; legacy kept; remove failed (continues, exit 0); nothing to do / root missing; idempotent second run.
ScratchDocsTest: header documents both subcommands, formats, closed reason list, no `convert`; CHANGELOG Unreleased mentions scratch and clean.

## Mutation checks (each undone with `git checkout -- scripts/checkout.sh`; `git diff --exit-code` on scripts and CHANGELOG clean afterward)
All in scripts/checkout.sh; every one failed the named behavior assertion. Mutation runner: /tmp/cf_mutate.py (not committed).
- resolve/HEAD update-ref (cmd_scratch ~568) -> each_ref_form sha mismatch.
- drop code-factory.project config (~571) -> config test None != 'test'.
- skip listed fetch (~565) -> listed_branch heads empty.
- branch_source task-kind check widened (~251) -> source-kind test sha mismatch (untagged).
- legacy check after clear (~558-559) -> legacy test tree differs; check only first branch -> legacy test fails.
- skip clear_scratch_path (reuse) -> second_scratch and leftover tests fail; leftover not removed -> leftover test fails.
- clear_scratch_path: task, untagged, plain, foreign-scratch refusals each removed -> refusals test fails on that row (0 != 2).
- die 3 -> die 1 for ref and for listed branch (~567, ~564) -> exit3 test.
- name rule removed (~555); `@` slug check removed (~91); arg count loosened (~551) -> respective tests.
- on_exit tmp rm removed (~192) and config failure swallowed (~571) -> failure test.
- tmp name format changed (~200) -> tmp name test.
- warn removed, origin fallback fetch removed (~218-220) -> origin-failure test.
- write to code config (cmd_scratch), mkdir under code `.git/worktrees` (cmd_clean) -> code-repo tests.
- clean: foreign scratch removed / own scratch kept (~616); tmp prefix match and no-`@` match (~639); debug rule dropped; IFS-read parse (~587-591); read HEAD (~618); live-row rule dropped; walk descends (~171); parent cleanup dropped and over-eager (~512, ~182); own-project graph only; no ARCHIVE.md; archive status honored; graph failure `continue` (~585); untagged removed; legacy silent; remove-failed prints removed or exits 1; missing root die; idempotency break; header reason list edit.
- Not mutated: CHANGELOG test, and the gh-call/origin-refs cleanup assertion (cannot be broken without adding a gh call to the script). Two first-attempt mutations survived because the mutation or the test was weak (reuse mutant was a no-op; root-stays check errored on a missing root): the mutation was fixed and the test gained an isdir assertion plus a dedicated root-stays test, then both fail properly.

## Not expressible
Nothing missed. The "gh call log" criterion is asserted by the shared cleanup on every case rather than one named test.
