# ENG-252 review 16

- Ticket: ENG-252 (Feature, risk high). This is a full review of the whole diff against the ticket, Re-spec 3 included.
- Branch `eng-252-merge-qualify-open-automerge-py`, tip `3b45cd9db0b0ed87f48111c37b590cfd27414b4a`. Base `origin/main` (6e0c43c5). Not stacked.
- Scratch: `review-eng-252-merge-qualify-open-automerge-py`. It was created by `checkout.sh scratch` and removed after this report.
- Diff files: `commands/manage.md`, `docs/guide.md`, `scripts/automerge.py` (new), `scripts/declines.py`, `scripts/merge.sh`, `tests/acceptance/test_automerge.py` (new).
- Earlier reviews: review-8 (full, at c007227) and review-10 (text delta, at 7f468ac). Since 7f468ac the branch has gained:
  - the simplify extraction (724780b);
  - a merge of `origin/main` (7fe8b1b);
  - the Re-spec 3 commits (a32fdf6, afdfedf, 3b45cd9).

  I reviewed the whole diff and read those later changes in full.

## Blocking findings

None.

## Acceptance criteria

1. Exit order: **pass**.
   - `settings` raises `Off` before `require_checks` and the `<checks>` match (`automerge.py:98-110`).
   - `read_state` runs after that, and the `merge.sh` argument checks (`merge.sh:129-136`) run before Python starts.
   - Covered by the table at `test_automerge.py:123-152`.
2. Qualify and the risk read: **pass**.
   - `merge_risk` reads only the first non-empty line under `## Merge risk`, limited to LEVELS.
   - Tests are at `:156-186`.
3. Class order: **pass**. `first_unmet` evaluates the classes in Decline line order and returns early. The pair table and the single-class table are at `:188-224`.
4. stale-body: **pass**.
   - The check runs only after risk and gate.
   - Exit 3 with `unsaved` gives `gate`, also when a stale-body line is printed too.
   - Any other exit gives `gate`, with the first-line fallback.
   - Its stdout is never passed on (`automerge.py:140-156`, tests `:228-276`).
5. stack: **pass** (`blocking_dependency`, table `:280-299`).
6. Pin: **pass**. `pin_or_no_head` matches Scope class 5. For `open-pr` with checks, a non-zero exit returns before the recorded head is read. Tests are at `:303-332`.
7. Checks classes: **pass** (`checks_class`, `:334-349`, `not qualified at` rows included).
8. Exit 3 equals `merge.sh decline`, and the repeat rule: **pass**.
   - Both paths now call the one `declines.decline_lines`.
   - qualify passes the recorded head, never the pin (`automerge.py:234`).
   - Tests at `:353-389` compare the two outputs.
9. A detail-carried head is dropped: **pass**.
   - Tests are at `:391-401`.
   - Probe: `merge.sh decline <tmp> 12 checks-failed "x head abcdef1" aaaaaaa` printed the decline line with only `head aaaaaaa` and printed the `issue:` line.
10. Never ready or merge, no writes, and a repeat call gives the same output: **pass** (`:403-413`).
11. `open` listing: **pass** (`open_declines`; `:429-449`, `:460-467`).
12. (respec 3) `open` counts archived rows: **pass**.
    - `archived_rows` (`automerge.py:239-247`) reads `<project>/ARCHIVE.md` with `state.graph`'s table and row rule (`state.py:55-64`). A missing file gives `[]`. `TableError` and other `OSError`s reach the `except` at `:262` and exit 2 with the file named.
    - Only `status == "integrated"` rows join `merged` (`:265`). `stack` still reads `TASK-GRAPH.md` only (`read_state`).
    - `test_automerge.py:469-492` covers the integrated, not-integrated, missing, malformed, and directory cases. The integrated row fails an `open` that reads only `TASK-GRAPH.md`, and the not-integrated row fails an `open` that counts any archived row.
    - Probe: `merge.sh open` on the real engine state dir, whose `ARCHIVE.md` is in the `graph.sh archive` layout, exited 0 and printed no line. Tech-lead had seen about 25 stale lines before this fix.
13. `open` prints from `needs-you:` on, and prints the later line: **pass** (`:451-457`).
14. `run`, `decline`, and `refresh` are unchanged: **pass**.
    - `run` and `refresh` paths are untouched apart from the `$1 == open` short-circuit on the pr check.
    - `decline` now calls `declines.decline_lines`, which holds the base heredoc's logic line for line, `head or None` included.
    - `test_merge.py` is not in the diff. The implementer recorded 33/33 passing.
15. Auto-merge section: **pass**.
    - One `qualify` call plus an exit table. `merge.sh run` routing, **Failed merge**, and the denial paragraph (naming `qualify` and `open`) are kept.
    - I measured 5,999 bytes from `### Auto-merge` to the next `###` at the tip, and 10,381 at the base.
    - `test_load_budget.py` and `test_allow_coverage.py` pass under lint.
16. Cited phrases resolve: **pass**. I re-grepped after the main merge:
    - "repeat rule" at manage.md:1208;
    - Head pin at :1370, :1373, :1573, :1873, :1963;
    - "Its checks condition" and "the checks condition" at :1965 and :1977, and `checks-evidence.sh:2`;
    - "the Decline line class for that exit" at :1978, which resolves to Decline line's `<checks>` mapping;
    - the `stack` condition at :1984;
    - "under its conditions and Head pin" at :1873.

    "(Recorded PR head, Batch gate)" resolves to :1579.
17. Stale PR body bullet and guide row: **pass**.
    - manage.md:1597-1598.
    - In the guide `PR` row, the `merge.sh` entry names `qualify` and `open` through `automerge.py`. The merge kept main's `BATCH` row with `batch.py`.
18. `merge.sh` header and `usage()`: **pass**.
    - Both list `qualify` and `open`, with arguments, check order, and exits.
    - The `open` entry and the Exit 2 list state the archive rule (`merge.sh:33-37`, `:105-111`).
19. No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- **Merging stays gated**: holds.
  - `automerge.py` makes only `gh pr view --json body`, plus `stale-body.sh check`'s existing calls.
  - `open` makes no gh call.
  - `merge.sh run` is still the only merge.
- **Rules agree across agents**: holds.
  - The archive rule is stated only in the `automerge.py` docstring and the `merge.sh` header.
  - The Final summary prose (manage.md:512-518, which ENG-256 owns) says "its task row is `integrated`". That still agrees, since an archived row is a task row.
- **Plugin paths stay portable**: holds (`${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`).
- **State upgrades are never skipped**: not touched. `ARCHIVE.md` is read only, and no format changes.

## Spec checklist

- Key surfaces: the `openPRs.<PR>.headSha`, `autoMerge.maxMergeRisk`, and `requireChecks` names match CONTEXT.md.
- Out of scope: see the first non-blocking note (`declines.py`). Nothing from ENG-256 or ENG-250 prose is edited.
- No open question is answered with an invented constant. `GH_TIMEOUT = 120` matches its siblings.
- There is no new gh create, ready, or merge call. `${CLAUDE_PLUGIN_ROOT}` is used.

## Tests and mutation record

- I ran `mutation-items.sh check --skip-hash <task checkout> origin/main` over implementer reports 7, 9, and 15. It printed nothing and exited 0.
  - `--skip-hash` was set because acceptance-test-11 exists.
  - There was no `--skip-item`, since that report wrote no tests of its own.
  - The plain listing's hash, `at 3b45cd9 422dbd850270b14e`, equals report 15's recorded line anyway.
- Claim rows: I read all 21 test names against report 15's rebuilt table.
  - The new test's two claims ("an archived row counts", "only when integrated") each have a claim row failing at `:490`.
  - Its table row item `:480` has a break per row.
  - Assertion `:492` fails on the `where=path` drop.
- The breaks ran at the tip 3b45cd9, so no code changed after the record.
- No pre-existing test is edited. The `graph` helper gained a `name` argument with the old default.
- Layout follows `test_lock.py` and `test_merge.py` (`ScratchCase`, `subTest` tables).

## Lint

I ran `commands.lint` in the scratch: `bash -n`, `py_compile`, shellcheck (present, clean), `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh`. All passed.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped. There is no REVIEW.md.

## Non-blocking notes

- `scripts/declines.py:70-82` is out of scope. The simplify pass added `decline_lines`, but the ticket says "`scripts/declines.py` is not changed" and lists it under Out of scope.
  - The change is a pure extraction: the base heredoc's logic moved over line for line, and `test_merge.py` passes unedited.
  - It makes "qualify prints exactly what `merge.sh decline` prints" true by construction.
  - Tech-lead-3 already noted it. Reverting it would only bring back the duplicated rule, so I did not block on it.
- `scripts/declines.py:1-3`: the module docstring says the module "makes the two decisions" and is "Imported by merge.sh decline and next.py". It does not list `decline_lines`.
  - The import list was already incomplete at the base (`state.py` and `refresh.py` import it).
  - A follow-up could add `decline_lines` to the function list and name `automerge.py`.
- `automerge.py:239-247`: `archived_rows` repeats the body of `state.graph` for another file name. The ticket keeps `state.py` unchanged, so I did not block; a `state.table(project, name)` helper would remove the copy.
- `archived_rows` and `state.graph` open their files without `errors="replace"`. Non-UTF-8 bytes in either file raise `UnicodeDecodeError` (a ValueError), which exits 1 with a traceback, not 2. The ticket's "unreadable" covers only TableError and OSError, so this is outside the contract.
- Carried from review-8:
  - `stale-body.sh check` runs with no subprocess timeout (`automerge.py:142`).
  - `qualify` can exit 1 if a run log becomes unreadable after the state read.
  - `checks-evidence.sh` accepts 64-digit heads (ENG-260 is filed).
- manage.md:1579-1584 (ENG-250's Recorded PR head text) lists its fillers as `batch.py order` and babysit. Head pin (:1646-1647) adds the open-PR pass before `qualify`. That is additive, not contradictory, and it is the text review-8 dictated.

## Coverage

- Files I read in full:
  - `scripts/automerge.py`;
  - the `merge.sh` diff and its decline arm;
  - the `declines.py` diff and module;
  - `state.py` `graph`, `checkpoint`, `recorded_head`, and `run_logs`;
  - the `next.py` change from the main merge (it adds a `backlog` import, and `automerge.py`'s uses are unaffected);
  - the `graph.sh` archive arm;
  - the Auto-merge section diff and the citing sites;
  - Open-PR pass steps 1-3, Recorded PR head, and the Final summary decline rule;
  - `tests/acceptance/test_automerge.py` setup, OpenTest, and the new case;
  - the guide row;
  - the M6 design Contracts for `qualify` and `open`.
- I read `qualify`'s class logic against review-8's findings. It is unchanged since then apart from the `decline_lines` move.
- Commit messages and shipped files carry no ticket ids or process history. The `ENG-n` ids in the tests are fixture data.
- I ran no acceptance tests. My probes were `merge.sh decline` in a tmp dir and `merge.sh open` on the real state, both read-only.
- I did not use LSP.
- UI inspection did not run: `commands.preview` is empty and the diff has no browser UI.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. No REPO.md field changes, there are no destructive steps, and nothing runs under systemd.

## Verdict
verdict: APPROVE
tip: 3b45cd9db0b0ed87f48111c37b590cfd27414b4a
