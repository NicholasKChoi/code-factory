# ENG-176 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-176-discovery-record-scanned-sha.md

Claim verified as a real defect. `scripts/discovery.sh` computes `sha` from the local `origin/<base>` ref when `record` runs, with no fetch. Any fetch during the scan moves the ref, `record` stamps a commit the scanner never read, and `due` then skips `docs` until the next commit lands. Only `docs` compares `sha`. Confidence is better than the item's "low": the code path is plain, but the trigger needs a fetch mid-scan (the existing test never exercises it).

Ticket: Bug, scripts, standalone (milestone none), Priority low, Risk standard (it changes a CLI surface: `record --sha` and a new `base` subcommand). About 40 LOC, no dependencies. The fix has the manager capture the base SHA once with `discovery.sh base` before launching scanners and pass it to `record --sha` in step 3. Stamping an earlier SHA only causes a later rescan, never a skip. Scope also covers `pipelines/discovery.md` and the `docs/guide.md` DISC row. Criteria cover:
- a regression test that fails at the base;
- the unchanged default path;
- a bad sha leaving state untouched;
- `--sha` combined with watermarks;
- `base` matching the SHA `record` stamps.

Diagrams: none (single-component). Open questions: none. Overlap: none found with open tickets. Lint: clean except one expected review-only warning on the doc criterion. Scratch checkout: not used.

## Proposed docs item
Not needed: `Docs:` names `pipelines/discovery.md` and `docs/guide.md`.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-176-discovery-record-scanned-sha.md
risk: standard
questions: 0
