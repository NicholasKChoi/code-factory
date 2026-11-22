# ENG-141 spec gate 10

**Verdict**: READY

ticket-lint (`--graph`, `--spec <code repo> origin/main`) exits 0 with no output. Read at `origin/main`.

## Gaps

none

## Checks

- Re-spec 3 changes are in the ticket. The common.md call-shape sentence, the `--with-run` flag, the headless handoff wording, the unreadable-settings case, the CHANGELOG entry, and the base-vs-changed prose records are all there.
- Grounding: `allow.sh` rules and flags match the ticket (`--with-run` -> `run.sh`/`serve.sh start`, `--with-prs` -> `pr.sh`/`push.sh`/`rebase.sh`, `--with-merge` -> `merge.sh`). The base text the ticket quotes exists: common.md line 61 ("One plain command per call, or a short `&&` chain"), upgrade.md line 30 ("the path is not matched"), manage.md line 1507 ("When the permission check denies `merge.sh` or `checks-evidence.sh`"). `locate.sh` is allowed with no argument, which the Unverified assumptions cover.
- Criteria are observable outcomes over prose, and each search criterion concerns doc wording only. The CLAUDE.md ban on wording tests is respected: the ticket adds none and keeps existing tests unchanged.
- Risk standard: no `criticalPaths` file (`scripts/lock.sh` etc.) changes, only prose that calls it. No strongModelTrigger applies. Item 16 does not apply.
- Invariants named are the ones whose Paths match. No exception clauses are added against a rule stated elsewhere (item 17): the common.md rule and manage.md rule are stated once each and point to each other.
- On merge `none` and Docs line are fine. No input validation, no overlap with another open ticket (ENG-142 stays out of scope).

## Notes

- Scope calls manage.md's "Plugin script calls" a section, but it does not exist at base (manage.md has no such heading). The implementer must create it, and common.md's pointer names it. This is already implied; no change is needed.
- `code-repo.sh` has no allow rule, so the split `ticket-lint.py` form may stop for approval. The ticket already lists this under Out of scope.
