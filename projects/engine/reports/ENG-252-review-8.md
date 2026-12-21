# ENG-252 review 8

- Ticket: ENG-252 (Feature, risk high), full review (no prior review; not delta mode).
- Branch `eng-252-merge-qualify-open-automerge-py`, tip `c007227dc49ea9dc36132b6137556cb812d594ab`, base `origin/main` (3ddccee).
- Scratch: `review-eng-252-merge-qualify-open-automerge-py` (created by `checkout.sh scratch`, removed after this report).
- Diff: `scripts/automerge.py` (new), `scripts/merge.sh`, `commands/manage.md`, `docs/guide.md`, `tests/acceptance/test_automerge.py` (new).

## Blocking findings

1. `commands/manage.md:1790` - contract (text) - The rewrite of **Head pin** drops a manager-side rule. At the base, Head pin's open-PR bullet read: "open-PR pass with `requireChecks` false: the recorded `openPRs.<PR>.headSha`, filled per Recorded PR head when absent, read before the conditions are judged." The new paragraph keeps the fill for babysit only ("which babysit fills per Recorded PR head when absent, before its first CI wait"). **Recorded PR head** fills only "before step 1 decides", which is Batch gate. The ticket's Context says "the rules did not change", and Re-spec 1 makes this ticket the owner of the Head pin text.
   - Trace: an open-PR pass (or Mode `merge`) with `requireChecks` false reaches a candidate whose `openPRs` entry has no `headSha`. This state is reachable: Open-PR pass step 3 already passes `""` to `checks-evidence.sh` "when none". Following the new prose, the manager calls `qualify` without filling the head. `automerge.py:187` then returns `no-head`. `no-head` is neither HEADED nor RETRYABLE, so the repeat rule holds every later decline back and `declines.fires` never retries it. The PR is never auto-merged. At the base, the manager filled the head from `gh pr view` and the PR qualified.
   - Direction: replace lines 1790-1792, from "recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate), which babysit fills per Recorded PR" through "GitHub then refuses the merge (a failed merge).", with the text below.
   - Measured with that replacement applied, the section from `### Auto-merge` to `### Rebases` is 5,999 bytes, within the criterion's 6,000.
   - Facts the replacement keeps: the pin is the recorded `openPRs.<PR>.headSha`; the "(Recorded PR head, Batch gate)" cross-reference; babysit fills it when absent, before its first CI wait; it stays the pin when a wait passed on a newer head; GitHub then refuses the merge (a failed merge).
   - The only wording change besides the added fill is that "even" is dropped. The meaning is unchanged.

   Replacement text:

   ```
   recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate; filled when absent by babysit before
   its first CI wait and by the open-PR pass before `qualify`). It stays the pin when a wait passed on
   a newer head; GitHub then refuses the merge (a failed merge).
   ```

## Acceptance criteria

1. Exit order: **pass**.
   - `settings` raises `Off` before `require_checks` and the `<checks>` match (`automerge.py:98-107`).
   - `read_state` runs only after that (`:236`), and the `merge.sh` argument checks run before any of it.
   - The table at `test_automerge.py:125-152` covers each named row, including the rows "none with requireChecks true, maxMergeRisk empty" (4) and "none with requireChecks absent" (2), and asserts empty stdout and no gh call.
2. Qualify, and the risk read: **pass**.
   - `merge_risk` reads only the first non-empty line under `## Merge risk`, with the `**word**` match limited to LEVELS.
   - The test at `:163` puts `**low**` in other sections and in the ticket tier, and the risk under the heading is high.
   - The unreadable cases are at `:171-186`.
3. Class order: **pass**. `first_unmet` evaluates the classes in order and returns early. Every adjacent pair, and each no-head/checks case the criterion names, is in the table at `:190-200`; each class alone is at `:210-218`.
4. stale-body: **pass**.
   - The check runs only after risk and gate (`:206`).
   - Exit 3 with an unsaved line is `gate`, also when both lines are printed; the other exit 3 case is `stale-body`.
   - Any other exit is `gate`, with the first stripped stderr line, else the first stdout line, else the exit text.
   - Its stdout is never copied out. Tests at `:228-276`.
5. stack: **pass** (`blocking_dependency`; table at `:282-290`).
6. Pin: **pass**. `pin_or_no_head` matches Scope class 5 for each caller. For `open-pr` with checks and a non-zero exit, it returns before the recorded head is consulted. Table at `:308-324`.
7. Checks classes: **pass** (`checks_class`; `:334-349`, including the `not qualified at` rows with and without a head).
8. Exit 3 equals `merge.sh decline`, and the repeat rule: **pass**.
   - `decline_lines` mirrors the decline heredoc in `merge.sh` line for line, and receives the recorded head, never the pin.
   - Tests at `:353-389` compare the output with `merge.sh decline` and cover the open-PR pin case.
9. A detail-carried head is dropped: **pass** (`:391-401`).
10. No `gh pr ready` or `gh pr merge`, no file writes, and a repeat call gives the same output: **pass** (`:403-413`, with a snapshot of the state dir).
11. `open` listing rule: **pass** (`open_declines`; `:429-449`, `:460-467`).
12. `open` prints from `needs-you:` on, and prints the later line: **pass** (`:451-458`; the time prefix is dropped at `:441-443`).
13. `run`, `decline`, and `refresh` are unchanged: **pass**. Their `merge.sh` code paths are unchanged apart from the `$1 == open` short-circuit on the pr check. `test_merge.py` is not in the diff. The implementer's record shows 53/53 passing.
14. Auto-merge is one `qualify` call plus an exit table: **pass**.
   - The section is 10,381 bytes at the base and 5,987 at the tip; I measured both. `test_load_budget.py` and `test_allow_coverage.py` pass under lint.
   - The conditions list, the Head pin sources, and the repeat-rule sentence remain as descriptions attributed to the script headers and `declines.py`, not as the manager's own rule.
   - The finding above adds 12 bytes, which keeps the section within budget.
15. Cited phrases resolve: **pass**. **Head pin**, **Decline line**, **Failed merge**, "repeat rule" (line 1269), "Its conditions", the `stale-body` and `stack` conditions, the checks condition (2109, 2121, and `checks-evidence.sh:2`), "the Decline line class for that exit" (Decline line points to the mapping in the `automerge.py` header), and "(Recorded PR head, Batch gate)" all resolve.
16. Stale PR body bullet and guide row: **pass**.
17. `merge.sh` header and `usage()`: **pass**. Both list `qualify` and `open`. The header states each argument, the check order, and the exits 0, 3, and 4, and the Exit 2 paragraph covers both subcommands.
18. No INVARIANTS.md regressions: **pass**, except the Rules-agree note under the blocking finding.

## Invariants touched

- **Merging stays gated**: holds. `automerge.py` has no `gh pr ready`, `merge`, or `create` call. Its only gh calls are `pr view --json body` and, through `stale-body.sh check`, its existing reads and PATCH. `merge.sh run` is still the only merge.
- **Rules agree across agents**: holds apart from finding 1, a rule lost rather than restated differently.
  - The stale-body/unsaved mapping now lives only in `automerge.py`, and the Stale PR body bullet points to it.
  - The babysit On GREEN text (lines 2121-2122, "log its decline under the Decline line class") still describes the manager logging declines itself. The ticket assigns that text to ENG-256, and its statements still resolve.
- **Plugin paths stay portable**: holds. The new calls use `${CLAUDE_PLUGIN_ROOT}/scripts/merge.sh`.
- **State upgrades are never skipped**: not touched. No REPO.md field or state format changes.

## Spec checklist

- Key surfaces: `openPRs.<PR>.headSha` and the `autoMerge.*` key names match CONTEXT.md.
- Out of scope: `declines.py`, `stale-body.sh`, `checks-evidence.sh`, and the ENG-256 and ENG-250 prose are not edited.
- Open questions: none are answered with an invented constant. `GH_TIMEOUT = 120` matches `refresh.py` and `ticket-deps.py`.
- No new gh create, ready, or merge call. `${CLAUDE_PLUGIN_ROOT}` is used.

## Tests and mutation record

- `mutation-items.sh check <task checkout> origin/main ENG-252-implementer-7.md` printed nothing and exited 0. Every item has a row with a failing line, and the hash is current.
- No acceptance-test report exists, so I passed no `--skip-hash` or `--skip-item`.
- Claim rows: I read each of the 20 test names against the claim rows. Every claim the names make has a row whose failing assertion checks it.
- The failing lines I spot-checked are each item's own assertion, or the `declined` helper at `:118` that the item calls.
- The breaks were run at ece389d. c007227 changes only a docstring.
- No pre-existing test is edited.
- The table and helper style follows `test_lock.py` and `test_merge.py`: `ScratchCase`, table rows with `subTest`, and `GRAPH_HEADER`, `REPO`, and `pr_body` imported from `test_merge_message.py`.

## Lint

`commands.lint` passed (exit 0) in the scratch: `bash -n`, `py_compile`, shellcheck, `test_allow_coverage.py` (19 OK), `test_load_budget.py` (4 OK), and `migration-check.sh`.

## Bot reconciliation

`REPO.md` has no `reviewBot` block, so this section was skipped.

## Non-blocking notes

- `automerge.py:75-91`: `require_checks` copies the frontmatter-block walk of `next.max_merge_risk` (`scripts/next.py:201-218`) line for line. A shared `automerge_value(factory, key)` in `next.py` would keep the two from drifting. I did not block on it, because the ticket does not list `next.py` among the files it changes.
- `automerge.py:140`: the `stale-body.sh check` subprocess has no timeout, while `merge_risk` has one (120 s). The gh calls inside `stale-body.sh` have no timeout either. That gap predates this diff, and the manager's Bash timeout bounds the call.
- `qualify` can exit 1 with a traceback when a run log is unreadable (`declines.latest` raises OSError after the state read). The manage.md exit table has no row for that exit; `merge.sh run`'s routing has an "any other exit" row. This only happens on a filesystem error.
- Auto-merge prose: two consequences in **Failed merge** and the title-badge sentence were shortened. Gone are "a later merge of the PR needs fresh qualifying evidence" and "the subject is then the title as it is". Both still follow from the remaining text (never a pin or `headSha`; `merge-message.sh` builds the subject), so the substance is unchanged.
- Out of scope (carried from the implementer): `checks-evidence.sh:47` accepts heads of 7 to 64 hex digits, while `declines.HEX` and `merge.sh run` accept 7 to 40. A 64-digit `qualified at` head gives `no-head`. That is fail-safe, but the scripts disagree.

## Coverage

- I read all of `scripts/automerge.py`, the `merge.sh` diff and its decline arm, `declines.py`, the `state.py` API, `next.max_merge_risk` and `unquote`, the `stale-body.sh` header, the tech-lead `## Merge risk` template, the Auto-merge section, the Stale PR body and Recorded PR head paragraphs, Open-PR pass step 3, babysit On GREEN, and the Rebases citation.
- I read all of `tests/acceptance/test_automerge.py`, the `docs/guide.md` row, and the M6 design Contracts entry.
- I ran no acceptance tests (per the rules). I did not use the LSP tool.
- UI inspection: not run, because `commands.preview` is empty and the diff has no browser UI.
- REPO.md Review checklist: I applied Every diff, Engine prompts, and Scripts. No REPO.md field changes, there are no destructive steps, and nothing runs under systemd.

## Required fixes

- [ ] commands/manage.md:1790 - (text) Replace the three lines from "recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate), which babysit fills per Recorded PR" through "GitHub then refuses the merge (a failed merge)." with:
  recorded `openPRs.<PR>.headSha` (Recorded PR head, Batch gate; filled when absent by babysit before
  its first CI wait and by the open-PR pass before `qualify`). It stays the pin when a wait passed on
  a newer head; GitHub then refuses the merge (a failed merge).

## Verdict
verdict: REQUEST_CHANGES
tip: c007227dc49ea9dc36132b6137556cb812d594ab
text-only: yes
