# ENG-171 review 10

Delta review, tip 31cdda28bbb35daa1416fc55ce329226a808a1f6 against approved/bounced tip 28a648591c811f61d7c5add495cdcf3c414196d7 (review-8, text-only Rework 1).

## Required fixes check
1. `commands/manage.md` Mode `next` "Otherwise: `run`" bullet: landed verbatim. The defect phrase "every `run` or open-PR pass Auto-merge considers a PR again" is gone, and the other facts survive.
2. `commands/manage.md` Lean paragraph: landed verbatim. The `drained` conditions are listed without "no merge candidate fires". The `pick: merge ... then: run or then: drained, so it never prints pick: drained then` clause was added.
3. `scripts/next.sh` header: landed verbatim. `bash -n` passes, and the change is comments only.

The delta touches only those three hunks (two in `commands/manage.md`, one in `scripts/next.sh`), nothing else.

## Verdict
verdict: APPROVE
tip: 31cdda28bbb35daa1416fc55ce329226a808a1f6
