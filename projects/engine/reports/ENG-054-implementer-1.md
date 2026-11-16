# ENG-054 implementer 1

- Ticket: ENG-054 (Bug, prose only)
- Branch: eng-054-auto-merge-callers-not-auto-merged-line
- Tip: df1eec093fa576c44a871f112a656c4d28e8b86f
- Base: origin/main b1028c1fa4b39c45562680d8235078b3ca7abf09 (ENG-053, ENG-055, ENG-058 integrated)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-054-auto-merge-callers-not-auto-merged-line
- Status: needs_review

## Files touched

- `commands/manage.md`: new Auto-merge "Decline line" paragraph block (form, never-open, classes, repeat rule); Auto-merge gate bullet notes decline lines are never open; Batch gate step 5 and babysit On GREEN point at it; open-PR pass steps 3 and 5 drop the restated form and never-open rule; Handoffs files a decline only in the pass that logs its line; Final summary Needs you states the decline listing rule and the "still open" records.
- `CHANGELOG.md`: Unreleased entry.

## Tests

Prose-only change; no unit tests written. Lint (`commands.lint`) passed; `commands.unit` ran 71 tests, OK (18 skipped, discord.py absent). Codegen and build are unset in REPO.md. No pre-existing test edited. No mutation checks (no test written). No scratch `regress-` checkout (prose-only Bug).

## Prose-only Bug record (base b1028c1, commands/manage.md)

Base prose for the three callers:
- Batch gate step 5: "5. **Auto-merge**: when `REPO.md` `autoMerge.maxMergeRisk` is set, merge the opened PRs that qualify." (no decline line form)
- Babysit: "On GREEN, merge the PR if it qualifies under Auto-merge. Otherwise never merge or un-draft." (no decline line form)
- Auto-merge: "A PR that does not qualify keeps its current state (a draft stays a draft, a PR already ready for review stays ready); list it under Needs you with the reason." (no form)
- Auto-merge qualification: "and no human-stop or `needs-you:` line is open on it (a stale-body `needs-you:` line is open per the open rule in Stale PR body, Batch gate);"
- Open-PR pass step 3, the only never-open statement: "A `needs-you: #<n> not auto-merged: <reason>` line (step 5) is never open: this step re-checks the conditions instead of reading it as a stop;"
- Final summary: "A stale-body `needs-you:` line is listed only while open per the open rule in Stale PR body (Batch gate), after that sweep." (no rule for decline lines)
- Handoffs: "So in a drive pass with `questionBoard` true, everything under Needs you that the board does not already carry is filed as a `kind=handoff` item"

Changed prose (Auto-merge, new):
> **Decline line**: every caller logs a PR that does not qualify as `needs-you: #<n> not auto-merged: <reason>`. Such a line is never open: it records the decision at that moment, no caller reads it as a human-stop or an open `needs-you:` line, and every later Auto-merge consideration of the PR re-checks the conditions. Any other `needs-you:` line on the PR (a human-stop, an open stale-body line, an owner decision) still blocks it.
>
> `<reason>` starts with one class label, then any detail (for the open-PR pass, the `checks-evidence.sh` output line). When several conditions fail, the class is the first that applies in this order, which follows the conditions above: `risk` ...; `gate` ...; `stale-body` ...; `stack` ...; `no-head` ...; `no-green` ...; `checks-pending`: checks still pending at the bound (`ci-wait.sh` or `checks-evidence.sh` exit 124); `checks-failed`: a check failed or is missing, or the check call errored (any other non-zero `ci-wait.sh` exit, whatever the code).
>
> Repeat rule: two reasons are the same when their class is the same; the head SHA, a duration or bound, an exit code, and the detail's wording are ignored, so a push alone is not a new reason. Log a decline line for a PR only when the latest decline line for that PR in any run log of the project (`$PROJECT_DIR/reports/run-*.md`, "later" as in the open rule, Stale PR body) has a different class, or none exists; a decline line whose class cannot be read counts as a different class. Whether a decline becomes a handoff item is decided by Handoffs (Mode: `drive`).

Gate bullet now ends: "a `not auto-merged:` decline line, below, is never open);"
Batch gate step 5: "merge the opened PRs that qualify, and log each one that does not per Auto-merge (Decline line)."
Babysit: "On GREEN, merge the PR if it qualifies under Auto-merge, or log its decline per Auto-merge (Decline line) if it does not. Never merge or un-draft outside Auto-merge."
Handoffs adds: "An Auto-merge decline is filed only in the pass that logs its `not auto-merged:` line (Auto-merge, Decline line); a decline listed again under Needs you from a line an earlier log holds is not part of "everything under Needs you" here."
Final summary Needs you adds: "For Auto-merge decline lines (`not auto-merged:`), each PR's latest one across every run log of the project is listed, once, and only while the PR is open, judged after the session's last reconcile with no new `gh` call: - not open: its task row is `integrated`, whatever any run log says; or a run log holds, later than that decline line ("later" as in the open rule), a `resolved: PR #<n> <file> (merged)` or `resolved: PR #<n> <file> (closed)` line for the PR. No other log line counts as a merge or close record. - open: any other case, including a row still `in_review` or `awaiting_merge`, a PR reopened and declined after its `(closed)` line, and a PR closed unmerged with no such line. `checkpoint.json` `openPRs` decides neither way. A PR with an open stale-body line and a listed decline line gets two items, one for each."

### Scenario 1 (Batch gate, requireChecks, pending)
Base: Batch gate step 5 and Auto-merge give no line form, so the manager logs free-form (e.g. `needs-you: #69 ... not merged (requireChecks)`); the gate bullet treats any open `needs-you:` line as blocking and the only close rule (open rule) covers stale-body lines; step 3's never-open sentence names only the `not auto-merged:` form. So a later open-PR pass reads the free-form line as open and never merges. Changed: step 5 logs `needs-you: #<n> not auto-merged: checks-pending ...` per Decline line, which is never open; the later pass re-checks and merges once checks pass.

### Scenario 2 (babysit risk decline, push, same class)
Base: babysit gives no line form, no repeat rule, no class comparison. Changed: babysit logs `not auto-merged: risk ...`; the later open-PR pass re-checks (never open), finds class `risk` again, and per the repeat rule (head SHA ignored) logs no line; per Handoffs, it files no handoff item since it logged no line.

### Scenario 3 (pending -> failed -> pending)
Base: no class comparison, no decline listing rule. Changed: pass 2 class `checks-failed` differs from `checks-pending`: new line; pass 3 class `checks-pending` differs from latest (`checks-failed`): new line; bound and head ignored. Final summary lists only the latest decline line for the PR, once: the pending one.

### Scenario 4 (still blocks)
Base and changed both: an open stale-body line or a human-stop fails the gate bullet. Changed adds: "Any other `needs-you:` line on the PR (a human-stop, an open stale-body line, an owner decision) still blocks it." Only the decline form is exempt.

### Scenario 5 (still open)
Base names no record. Changed: `integrated` row -> not listed regardless of logs; decline later than `(closed)` with row `in_review` -> listed; `(closed)` later than decline -> not listed; no `openPRs` entry with row `in_review` -> listed (`openPRs` decides neither way).

### Scenario 6 (handoffs)
Base Handoffs files "everything under Needs you that the board does not already carry", so a re-listed decline would be filed. Changed: a same-class repeat logs no line, so the re-listed decline is excluded; a later pass with a changed class logs a new line and files one handoff, subject to the existing `$B list` skip.

## Doc search (commands, pipelines, agents, references, templates; also docs/)

Searched "does not qualify", "stays draft", `needs-you:`, "not auto-merged". Hits related to Auto-merge or Needs you, all in `commands/manage.md`: Final summary Needs you (updated), open-PR pass maxMergeRisk-empty paragraph "no `needs-you: #<n> not auto-merged` line or handoff item" (true, unchanged), open-PR pass steps 3 and 5 (updated), Graph rules chore budget "does not qualify for Auto-merge" (describes a waiting PR; unchanged per ticket), Auto-merge (updated), Stale PR body `needs-you:` lines (stale-body, unchanged), Rules "Never merge or un-draft except under Auto-merge" (unchanged). Outside manage.md: `templates/REPO.md` choreBudget comment "(not auto-merged)" describes waiting PRs, no change. No doc describes a decline line as an open stop or a free-form decline line after the change.

## Doc claims

- Class labels for checks map to `scripts/checks-evidence.sh`: exit 1 with "no current head" lines (lines 33-38), exit 3 "no logged babysit GREEN" (51-52), 124 "checks still pending" (59), other "ci-wait.sh exited $code" (60).
- CHANGELOG entry: restates manage.md Auto-merge Decline line, Handoffs, and Final summary edits; "free-form lines that read as open stops which nothing closed" follows from the base gate bullet and open rule quoted above.

## Spec-gate notes

Note 1 followed: stated once that a PR with both an open stale-body line and a listed decline gets two items (no behavior change). Note 2 respected: a decline logged by a non-drive session is not filed later; not "fixed".

## Invariant check

- Merging stays gated: no new merge or un-draft path; decline lines only stop being blockers, and every consideration still re-checks all Auto-merge conditions; human-stops and stale-body lines still block.
- Rules agree across agents: form, never-open, classes, and repeat rule stated once in Auto-merge; Batch gate, babysit, open-PR pass, Handoffs, and Final summary refer to it. No agent, pipeline, reference, or template states a conflicting rule.
- State upgrades: no REPO.md field or state format change (a run-log line form is not a state file format change; the old-format line is handled by "class cannot be read counts as different").

## Unverified assumptions added

None.

## Out-of-scope findings

- `docs/guide.md` does not describe the decline line; may deserve a docs follow-up (docs scanner).
