# ENG-091 ticket author 11 (re-spec 4)

Ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-091-squash-commit-type-badge-and-body.md
Read at origin/main aa5e663 (fetched); branch tip 3c189a9 diff read from its task checkout. ticket-lint: clean.

## Summary

"squash and merge commits carry a type badge and a context body" (Chore, component commands, Risk raised to high, about 190 business-logic lines, no dependencies). The four gaps from spec-gate 10 are folded in:

1. The preparation logic moves into a new `scripts/merge-message.sh`, which has two subcommands:
   - `prepare <host/owner/repo> <pr> <project-dir> <squash|merge|rebase> [trailer]`: prints `subject:` and `body-file:` lines for squash or merge. For rebase it does nothing. A preparation failure exits 1 with `#<pr>: <step> failed: <detail>` and leaves no file. A usage error exits 2.
   - `clean <project-dir> <pr>`.
   The script never readies or merges a PR. Auto-merge prose now only does four things: calls prepare before `gh pr ready`; passes `--subject`/`--body-file` exactly when they are printed; runs clean after the merge call, or after a failed or denied ready; and logs `merge-failed` with the script's output line on any non-zero exit that is not a permission denial. The permissions follow the checks-evidence precedent: an always-allowed rule in allow.sh, a lookup in the upgrade.md Permissions check when maxMergeRisk is set, and the init.md base group. The permission paragraph also names the script. An acceptance spec `tests/acceptance/test_merge_message.py` covers:
   - the method flags;
   - the subject;
   - summary skipping and the empty-Summary case;
   - Source kinds;
   - the three Pipeline outcomes;
   - Merge risk;
   - line order and trailer;
   - the no-id property;
   - every preparation-failure exit;
   - clean;
   - the header;
   - a prose ordering check on manage.md Auto-merge.
2. Step 4 passes `--title ... --body ""`. The gh no-terminal rule is listed under Unverified assumptions. Step 5's title PATCH is now a raw `-f` field.
3. A Scope bullet and a criterion correct manage.md Stale PR body from "(step 4)" to step 3.
4. A failed PR, PROJECT.md, graph, or ticket read is a preparation failure. A missing or empty Summary omits the summary lines and the PR still merges.

The earlier resolutions are kept: the merge-failed widening, and the manager-supplied step 5 PATCH sentence.

## Spec choices to note

- `Source:` now names kinds from a fixed list instead of a stripped copy of the Source field. Real Source fields are free text full of ids, paths, and quotes, so a script cannot strip them reliably. The list: GitHub issue, design, RCA, discovery report, retro, backlog item, review follow-up, owner answer. It is taken from issue #86's list of origins plus the template's origins.
- The PR title rule stays in tech-lead prose and is out of scope for the script. A wrong badge neither blocks nor changes a merge, and the owner sees the title before the merge. If spec-gate counts it as an untested hotspot at high risk, the next step is a `title` subcommand.
- Branch tip 3c189a9 predates re-spec 3's rework. What still stands: the title rule and the step 5 title PATCH (switch it to `-f`). The rest is listed in the Re-spec 4 section.

## Diagrams

A Mermaid flowchart of Auto-merge's per-PR sequence: prepare, ready, merge, clean, and each failure or denial branch.

## Open questions

None.

## Overlap

None found. ENG-088 touches the Batch gate simplify path, not Auto-merge's merge line or `merge-failed`.

## Checks run

- No criterion depends on a search count.
- The quoted base text "(step 4)" is present in manage.md Stale PR body at origin/main.
- The existing allow.sh tests assert individual rules, not a rule count, so a new rule does not break them.
- No mutation criterion targets existing code, so there was nothing to apply in a scratch checkout. No scratch checkout was made.
