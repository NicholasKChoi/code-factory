# ENG-194 review 6

- Branch eng-194-lint-sibling-overlap-warning, tip a62bdfaf6af7047e80ddde71d003487c0ebac28e, base origin/main.
- Full review (first review of this ticket). Scratch: worktrees/review-eng-194-lint-sibling-overlap-warning.

## Blocking findings

- scripts/ticket-lint.py:45 - contract (text) - The header says "Each pair is reported once per run." The code dedupes on `(frozenset((mine, sib)), shared)` (ticket-lint.py:183-184), so a pair that shares several files gets one warning per file. A run over the engine tickets dir prints 6 warnings for ENG-171 and ENG-175 (`README.md`, `allow.sh`, `docs/guide.md`, `scripts/allow.sh`, `sys.path`, `tests/acceptance/test_allow_coverage.py`). The implementer report also says the set is keyed on the pair and the file. A reader would expect one line per pair. Direction: replace the sentence with "Each pair is reported once per shared file per run." Facts kept: the unit is the pair, it is reported once, and the dedupe is per run. Only the per-pair count was wrong.

## Acceptance criteria

1. pass. `test_open_siblings_sharing_a_file_warn_once_naming_both_ids_and_the_file` asserts exit 0, one warning, and the ids and file in the line. The implementer's Bug regression record shows it failing at base 87de979 on :47 (`0 != 1`), which is the assertion that names the bug.
2. pass. The `test_dependency_in_either_direction_silences_the_warning` table has a direct row and an indirect row in each direction. It lints both ends of each row, and a control removes the deps and expects a warning.
3. pass. `test_done_or_missing_sibling_is_ignored_and_an_open_one_warns` covers integrated, superseded and discarded, then `in_progress` (one warning), then no row (no warning).
4. pass. `test_different_files_and_out_of_scope_paths_do_not_count` covers different files, plus an out-of-scope path on the sibling and on the linted ticket.
5. pass. `test_without_graph_the_rule_does_not_run`. In the code, `sibling_overlap` is gated on `graph is not None` (ticket-lint.py:511).
6. pass. `test_single_ticket_path_warns_against_an_open_sibling` lints a single path. A baseline with no overlap gives no warning; after the shared file is added it warns, naming the file.
7. pass. agents/ticket.md:22-26 says the same file counts as the same section, that a re-spec adding an overlap sets `Depends on`, and that the lint warns. A grep of agents/, commands/, pipelines/, references/ and docs/guide.md finds no other statement of the rule. commands/manage.md:919 and :987 pass `--graph "$PROJECT_DIR/TASK-GRAPH.md"`. I read both against the script, and they match apart from the header sentence above.
8. pass. The diff touches no pre-existing test file; the only test change is the new tests/acceptance/test_ticket_lint_siblings.py. The implementer recorded the ticket-lint test files passing (35 OK). I did not run them.
9. pass. See Invariants.

## Invariants touched

- Rules agree across agents: holds. The sibling rule is stated once in agents/ticket.md. Its "explain a warning left standing" agrees with ticket.md:285 ("Fix each warning or say in your report why it stands") and with spec-gate.md:38.
- Merging stays gated: holds. No gh calls were added.
- Plugin paths stay portable: holds. Both manage.md calls use `${CLAUDE_PLUGIN_ROOT}`.

## Spec checklist

- Key surfaces: the TASK-GRAPH row schema is only read, through the existing `read_graph`. No surface changed.
- Scope: nothing out of scope is implemented. The warning is not an error, no branch diffs are read, and the graph's `Depends on` column is not used.
- No invented constants. Names state intent.
- No REPO.md field, state format, or migration is involved.

## Contract: tests and mutation record

- `mutation-items.sh <task checkout> origin/main` lists 6 tests, 3 row sites and 19 assertions. Every assertion and row has a row in implementer-5's Mutation checks whose failing line is the item's own: :46, :47, :49, :67 (4 rows), :71, :78 (3 rows), :80, :82, :87, :89, :92, :97, :102, :105, :106, :107. Each test is covered through its assertions.
- The stated choices both have realistic rejected alternatives run as breaks: direct-only `reaches`, and each one-sided `reaches`.
- Bug regression: the failure is recorded at base on :47. The fix lands where the Context's Cause names it: ticket-lint.py, manage.md's two calls, and ticket.md Explore.

## Linter

`commands.lint` exit 0. bash -n, py_compile and shellcheck all ran clean; no "skipped" note was printed.

## Bot reconciliation

No `reviewBot` block in REPO.md; skipped.

## UI inspection

None: no browser UI, and `commands.preview` is empty.

## Non-blocking notes

- tests/acceptance/test_ticket_lint_siblings.py:48-49: the "T-001" token is also in the line's path prefix (`.../T-001-title.md:1:`). A break that drops `{mine}` from the message would still pass. The printed line does name both ids, so the test's claim holds. Asserting on the text after `sibling-overlap:` would pin the message itself.
- The warning volume is high on the real engine dir: `--graph` over projects/engine/tickets prints about 600 `sibling-overlap` lines. `scope_paths`' existing heuristic counts non-file tokens (`sys.path`) and bare names (`allow.sh` next to `scripts/allow.sh`), and broad shared docs like `docs/guide.md` and `README.md` pair nearly every open ticket. This is as specified (Scope paths, warning only), but each ticket agent run will see many warnings to explain. The owner may want a follow-up to normalize bare names or skip non-path tokens.
- scripts/run-pass.py:912 and :1139 (the script driver's post-ticket and post-Rework lint calls) still run without `--graph`. They mirror the manage.md calls this diff changed. run-pass.py reads only the exit code and the first line on an error, so adding `--graph` there would surface no warning. The ticket agent's own lint (ticket.md:279) already passes `--graph` in both modes, so the re-spec warning still reaches the writer. The ticket did not name run-pass.py; this is a candidate backlog item if the driver should mirror manage.md exactly.
- ticket-lint.py:147-154: `depends_on` repeats the prefix-and-findall parse from `spec_checks` (ticket-lint.py:313-316). That is minor duplication; `spec_checks` could reuse it.

## Coverage

- Reviewed: scripts/ticket-lint.py (diff, plus the surrounding `read_graph`, `scope_paths`, `lint`, `main`), commands/manage.md (both changed calls in context), agents/ticket.md (Explore and the lint step), tests/acceptance/test_ticket_lint_siblings.py, and the implementer-5 report.
- Siblings compared: tests/acceptance/test_ticket_lint_spec.py:8-52 (the same `SCRIPT`/`TICKET` import and a `lint` helper running a subprocess with a timeout) and ticket-lint.py `read_invariants`/`spec_checks` (the same `open().read()` and `blank_comments` style). No departures found.
- Checked against the REPO.md review checklist: Every diff (no REPO.md field change, plugin paths, rule consistency), Engine prompts (the manage.md calls use `$PROJECT_DIR`, which the manager has; the call matches the allow rule `python3 $scripts/ticket-lint.py *`), and Scripts (usage header updated; no git commands and no destructive steps added).
- Ran the branch script read-only over the engine tickets dir to confirm the dedupe behavior. I ran no tests, per role.
- Out of scope, as the implementer noted: `ticket-lint.py` raises a traceback on a missing path argument. This predates the change.

## Required fixes

- [ ] scripts/ticket-lint.py:45 - (text) replace "Each pair is reported once per run." with "Each pair is reported once per shared file per run."

## Verdict
verdict: REQUEST_CHANGES
tip: a62bdfaf6af7047e80ddde71d003487c0ebac28e
text-only: yes
