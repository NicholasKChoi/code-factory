# ENG-203: Make the sibling-overlap warning match real files only, and match one file named two ways once

- **Type**: Bug
- **Component**: scripts
- **Milestone**: none
- **Priority**: medium
- **Risk**: standard
- **Invariants**: Merging stays gated
- **Unverified assumptions**: none
- **LOC estimate**: 40 (a file-token filter and a same-file comparison in `sibling_overlap` of `scripts/ticket-lint.py`, a header sentence)
- **Depends on**: ENG-200
- **On merge**: none
- **Source**: BACKLOG.md follow-up to ENG-194 (sibling-overlap path matching)

## Context

`ticket-lint.py --graph` over the engine tickets prints about 600 `sibling-overlap` warnings, so a real overlap is lost in the noise and the writer learns to ignore the rule. Two defects of the path matching cause part of it.

### Cause

`sibling_overlap` in `scripts/ticket-lint.py` compares the sets of strings `scope_paths` returns. `scope_paths` accepts any backticked token with no space that has a `/` or ends in `.<word>`, so code names such as `sys.path`, `board.parse`, `commands.unit`, `autoMerge.requiredChecks`, and numbers like `0.3` count as files and pair every ticket that mentions them. The set intersection is exact-string, so `allow.sh` in one Scope and `scripts/allow.sh` in another are two files and a real overlap goes unwarned, while `./util.py` and `util.py` likewise differ. ENG-194's tests (`tests/acceptance/test_ticket_lint_siblings.py`) only use full `src/...py` paths, so neither case was exercised. `scope_paths` is also read by the `--spec` Scope-file check, the `criticalPaths` check, and the invariants check, which want exact tokens; this ticket leaves those unchanged.

A third source of noise is hub files named by nearly every ticket (the engine's `CHANGELOG.md` is in most Scopes, `README.md` and `docs/guide.md` in many). Exempting them is a policy decision, see Open questions.

Docs: `agents/ticket.md` Explore (the Depends-on sibling rule and the `sibling-overlap` sentence)

## Scope

- `scripts/ticket-lint.py` `sibling_overlap`: before comparing, drop from each Scope path set every token that is not a file name. A token is a file name when it contains a `/`, or when it has no `/` and its last `.`-suffix is a file extension the repo's tickets name files with (examples of the kind: `md`, `sh`, `py`, `json`, `yml`; the implementer picks the set and keeps it in one named constant). A token with a placeholder or glob character (`<`, `>`, `*`, `$`) or an empty file name (`.git`, `.md`) is dropped. Do not change `scope_paths`'s return value or its other callers.
- Same function: two paths name the same file when they are equal after removing a leading `./`, or when one has no `/` and equals the last path segment of the other. Group by that rule, so a bare file name against the same name with its directory yields one warning, and the warning and the once-per-pair-per-file record (`rep.overlaps`) name the file once per pair whichever form each ticket used, preferring the form with the directory. Two paths that both have a directory and differ in it are different files.
- The header docstring of `scripts/ticket-lint.py`, the `sibling-overlap` paragraph: its statement of what counts as a shared file changes (only file names count; one file named with or without its directory counts once). Scope states the statement, the implementer writes the text. No other doc states the matching (searched the agent, command, pipeline, reference, and docs files and the README; the ticket agent's prompt only says the lint warns).
- Tests: new cases in `tests/acceptance/test_ticket_lint_siblings.py` on its existing helpers. Every existing lint test keeps its assertions.

**Out of scope:** exempting hub files (Open questions); changing `scope_paths` for the `--spec`, `criticalPaths`, and invariants checks; making the warning an error.

## Diagrams

Single-component change outside the core control loop; no diagram required.

## Acceptance criteria

- [ ] Two open tickets (graph status not integrated, superseded, or discarded) that share only a code-name token in Scope, such as a dotted attribute name or a decimal number, produce no `sibling-overlap` warning; the same two tickets sharing a real file path produce one. A regression test covers a dotted attribute name and a number, and fails at the base, where both pair the tickets.
- [ ] A bare file name in one ticket's Scope and the same name with a directory in the other's (`allow.sh` and `scripts/allow.sh`) produce exactly one warning naming the pair and the file, in both directions of which ticket is linted. A test covers both directions and fails at the base, which warns nothing.
- [ ] (respec 1) `util.py` and `./util.py` count as one file. Two paths with different directories and the same final segment (`a/util.py`, `b/util.py`) do not pair. A test covers each, and one mutation is a comparison by final segment alone, which the second case catches.
- [ ] A bare real file name such as `README.md` that both tickets name still warns, so the filter does not drop genuine bare file names. A test covers it.
- [ ] A placeholder or glob token shared by two tickets (a token with `<id>`, `*`, or a leading-dot-only name) produces no warning. A test covers one of each.
- [ ] When two tickets share the file in two forms and also another file, the output holds one warning per distinct file. A test counts the warnings.
- [ ] The `--spec` Scope-file check, the `criticalPaths` check, and the invariants check see the same tokens as before; the pre-existing lint tests keep their assertions.
- [ ] The header docstring's `sibling-overlap` paragraph matches the new matching; review reads it against the script.
- [ ] No INVARIANTS.md regressions

## Open questions

- owner: Hub files (`CHANGELOG.md`, `README.md`, `docs/guide.md`) are in most Scopes and still pair nearly every ticket after this fix. Exempt them from `sibling-overlap`? The source would be the `hubFiles` list ENG-199 adds to `REPO.md` (not integrated), which makes this a follow-up that depends on ENG-199, or a different exemption the owner picks. Does not block this ticket: the two defects above stand alone.

## Re-spec 1 - 2026-11-29

- Criterion 3 used a bare `x` that Scope's extension filter drops; the example is now `util.py` / `./util.py` (also in Context).
- No branch work affected.

## Re-spec 2 - 2026-11-29

- The `util.py` / `./util.py` fix from the spec-gate gap was already in place (Re-spec 1); the remaining overlap was ENG-200, which also edits `scripts/ticket-lint.py` (its header and `main`).
- Set Depends on ENG-200 so this waits for it to integrate; the Scope edits to `sibling_overlap` and the header docstring are read against ENG-200's end state.
- No branch work exists to preserve.

## Rework 1 - 2026-11-29 (review)

Source: reports/ENG-203-review-7.md; passed tips: none; bounced tip: b10fa1c5d58d3cc30bb743fdb6497c5cda9bb996

### Required fixes

- [ ] scripts/ticket-lint.py:185 - Change the condition to `if name and ("/" in tok or (stem and ext in FILE_EXTENSIONS)):` so a token with a `/` and a non-empty last segment (`deploy/Dockerfile`) counts as a file. Make `test_bare_real_file_name_still_warns` a table `test_real_file_names_still_warn` with the rows `README.md` and `deploy/Dockerfile`; each row pairs the token in both Scopes and asserts `len(out) == 1`. The `deploy/Dockerfile` row gives 0 at this tip and 1 after the fix, and it fails when the condition goes back to `... and stem != ""`.
- [ ] scripts/ticket-lint.py:45-51 - (text) Replace the `sibling-overlap` paragraph with exactly:
  ```
    sibling-overlap  warning: the ticket's Scope paths (before `**Out of scope:**`; only file names count:
                   a token with a `/` and a non-empty last segment, or a bare name with a non-empty stem
                   ending in a known file extension, and none with `<`, `>`, `*`, or `$`) share a file with
                   another ticket file in the same directory whose id has a graph row with a status outside
                   integrated, superseded, and discarded, and neither ticket's Depends on reaches the other,
                   directly or through other tickets' Depends on fields. One file named with and without its
                   directory (`allow.sh`, `scripts/allow.sh`, `./allow.sh`) counts once; two different
                   directories do not match. Each pair is reported once per shared file per run.
  ```
- [ ] tests/acceptance/test_ticket_lint_siblings.py:150 - Re-run the mutation record at the new tip and record the four placeholder, glob, and dot-only row breaks with their failing line, `test_ticket_lint_siblings.py:150` (the assertion), not 148 (the `subTest` line).
