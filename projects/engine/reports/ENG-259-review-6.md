# ENG-259 review 6

Branch `eng-259-ticket-lint-skip-fenced-headings`, tip `e82b5c5080cefc741f463ab5d94376b25d92cbcd`, base `origin/main` 6e0c43c5 (not stacked; ENG-254 is integrated). Full review, scratch `review-eng-259-ticket-lint-skip-fenced-headings`. Diff: `scripts/ticket-lint.py`, `tests/acceptance/test_ticket_lint_args.py`.

## Blocking findings

None.

## Acceptance criteria

1. Fenced `## Rework 9` in Context, Scope, or after the real Reworks lints clean; fails at base: **pass**. `test_fenced_rework_heading_is_not_a_history_section` (test_ticket_lint_args.py:96-106) covers all three positions for both fence kinds and asserts `(0, "")`. The implementer's base run records the failure on :106 with "rework section numbered 9, expected 3" in the `after` rows. `TICKET`'s Context body is `c`, so the `.replace("\nc\n", ...)` in `ticket()` does reach the Context.
2. (respec 1) `scope_paths` and `section` skip a fenced start and a fenced end bound: **pass**. Test :122-132 puts a fenced `## Scope` in Context and a fenced `## Diagrams` inside the real Scope. :129 checks `scope_paths` (`a/one.py`, `a/two.py`, `a/three.py`; not `fake/only.py` or `a/four.py`). :131 and :132 check `section`'s start (9) and its body (7 lines up to the real `## Diagrams`). I traced it by hand: if either function goes back to scanning raw lines, it fails on its own assertion. At base, `section` returns 5 and `scope_paths` returns `['fake/only.py']`.
3. Both fence kinds: **pass**. `FENCES = ("```", "~~~")` drives tests :96 and :122. The record's claim rows break each kind separately, and :106 and :129 fail.
4. A fenced `## Context` or `## Open questions` does not trigger "appears N times", and a fenced `## ` line inside Scope does not end it for the spec checks: **pass**. Test :117 covers the first part and fails at base (recorded). For the second part, `spec_checks` reads Scope through `section` (ticket-lint.py:344) and `scope_paths` (:374), and test :122 covers both. No `--spec` end-to-end case exists (see Notes).
5. A wrong real numbering and a real section after a closed fence are still reported: **pass**. Tests :108 and :113. The "stays fenced after the first fence" break fails :111 and :115.
6. Existing lint tests unchanged: **pass**. The diff adds lines only; `LintArgsCase` is untouched. `bot/tests/test_ticket_lint.py` passes (4 tests, run here). `templates/ticket.md` still lints clean.

## Invariants touched

- Merging stays gated (`scripts/**`): **holds**. The diff adds no gh call, and the script stays read-only.
- No other entry's Paths match.

## Contract and tests

- Fence rule: the code imports `verdict.fence_map`, as Scope allows. `scripts/ticket-deps.py:32` loads ticket-lint by file location. The `sys.path.insert` at ticket-lint.py:71 runs under that load too, so `import verdict` resolves there. `verdict.py` has a `__main__` guard (:470), so importing it has no side effects.
- `lint`'s `h2` keeps 1-based numbers (`i + 1`). `section` keeps its `start + 2` first-line contract. The docstrings of `headings` and `section_body` are true against the code.
- Probe: I linted every ticket in `$PROJECT_DIR/tickets/` with the base script and with the tip script. The outputs are identical, so no real ticket changes result.
- Mutation record: `mutation-items.sh check` over the full range with `ENG-259-implementer-5.md` exits 0 with no lines, and the hash is current. By reading, each item's failing `file:line` is that item's own assertion. Each claim row's failing assertion checks its claim. No break ran against code that changed later, since the record is at the tip.
- Bug regression: recorded at base 6e0c43c5, failing on the assertion that names the bug (:106, the "numbered 9, expected 3" message). The fix is at the cause the Context names: the unfenced `## ` scans in `lint`, `section`, and `scope_paths`.
- Pre-existing tests: none edited.
- Scope and Out of scope: the change stays in the two files Scope names. No open question is involved.

## Linter

`commands.lint` passes: `bash -n`, `py_compile`, shellcheck, `test_allow_coverage`, `test_load_budget`, and `migration-check`. No issues.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Conventions

- `load_lint` follows the `importlib.util.spec_from_file_location` loaders in test_verdict.py:12 and test_drive_end.py:59.
- `FencedHeadingCase.ticket()` builds on the shared `TICKET` from test_ticket_lint_invariants.py, as test_ticket_lint_spec.py:33-38 does.
- Fence loops use `subTest`, matching `LintArgsCase.test_missing_flag_file` (:49-52).

## Non-blocking notes

- ticket-lint.py:160: the start lookup now finds only lines that begin with `## ` and are outside a fence. The old lookup, `l.strip() == "## Scope"`, also matched an indented `  ## Scope`. Such a ticket already failed `lint`'s section count, so the only visible change is in `ticket-deps.py` on a malformed ticket.
- tests/acceptance/test_ticket_lint_args.py:3: `import importlib.util` sits between `subprocess` and `sys`, out of alphabetical order. :115 is about 120 characters long. Neither is a lint issue.
- `FencedHeadingCase.lint` re-implements the subprocess call of `LintArgsCase.lint` (:36-38) with a different return shape. The overlap is small and the cases differ.
- The second half of criterion 4 ("for the spec checks") is proven through `section` and `scope_paths`, which `spec_checks` calls. No `--spec` run covers it end to end.
- `verdict.fence_map` closes a fence on any run of the same character, whatever its length. CommonMark requires the closing fence to be at least as long as the opening one. Scope prescribes this rule, so it is not a finding.

## Coverage

- Reviewed: `scripts/ticket-lint.py` (full diff, plus every `h2`, `section`, and `scope_paths` consumer), `tests/acceptance/test_ticket_lint_args.py`, `scripts/verdict.py` `fence_map`, `scripts/ticket-deps.py` (caller), and sibling tests in `test_ticket_lint_spec.py` and `bot/tests/test_ticket_lint.py`.
- REPO.md review checklist: I applied Every diff and Scripts. No REPO.md field or format changed, the usage header and exit codes are unchanged, and the diff adds no git command or destructive step.
- UI inspection: not applicable (no UI; `commands.preview` is empty).
- Not run: the acceptance tests, per the review rules.

## Verdict
verdict: APPROVE
tip: e82b5c5080cefc741f463ab5d94376b25d92cbcd
