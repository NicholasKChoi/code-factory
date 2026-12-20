# ENG-256 spec-gate (3)

Read at `origin/main` (178,617-byte `commands/manage.md`). ENG-252 and ENG-257 are not integrated, so the Auto-merge end state and `reconcile.py` are read from the M6 design and the ticket texts. ticket-lint printed no errors. It printed 22 `sibling-overlap` warnings; see Notes.

## Notes

- Sibling-overlap warnings (ENG-247 to 250, 253 to 255 on `commands/manage.md`, `declines.py`, the two tests): `commands/manage.md` is a REPO.md `hubFiles` entry, so no Depends-on is needed. I checked the passages against each sibling and they are disjoint. ENG-247 owns Batch steps 2 to 4 and Stale PR body, ENG-250 owns step 1 and Recorded PR head, ENG-249 owns Mode drive outside the Open-PR pass, and ENG-252 owns Auto-merge. Say this in one line of the ticket if the lint warning should clear.
- Scope grounding holds. Batch gate step 5 (line 1807), babysit On GREEN (2256), Open-PR pass steps 3 to 5 (about 1495 to 1523), the Final summary Needs you decline rule (575 to 590), and the `run` step 0 sentence "Auto-merge's reconcile ... makes no reconcile call" (1230) all exist at the base.
- The design contract for `merge.sh qualify`, `merge.sh open`, and `reconcile.py run` (arguments, exit table, `integrated` and `rebase-above` lines) matches the ticket. The 4,000-byte shrink fits the design byte-target table. No existing test asserts wording in these passages. I found no stale doc outside `commands/manage.md`, and the `scripts/declines.py` comment label stays valid.

## Spec gaps

- Header Type and the last criterion - the ticket is `Chore`, but criterion 5 (respec 1) adds a behavior the base lacks: Batch step 5 now makes a foreground `checks-evidence.sh` call, and the base makes none. The ticket also moves qualification and decline decisions into scripts, and the Chore criterion "no decision changes" sits beside criterion 5, which contradicts it. An implementer cannot tell which governs - set Type to `Feature` (milestone ticket), and reword the Chore criterion to the intended invariant: the PR set that merges and the declines logged equal the base's for the same inputs, except where the new step 5 checks call or the script contract differs, and the report names those cases.
- Risk (`standard`) - the ticket's own Invariants field lists "Merging stays gated", and the edit rewrites how the manager routes the Auto-merge decision and the merge path (the existing core control loop, and behavior an invariant guards). Both are `strongModelTriggers` in PROJECT.md, so Risk is `high`. The standard rating is understated - set Risk `high`. A high ticket needs Review focus entries with failing-test criteria. Entries to cover: the pin passed from `qualify` exit 0 to `merge.sh run`, the checks argument coming from a real call, and the reconcile after each merge. All of these are manager prose, and no test runs prose. Either state that each decision lives in tested code (`test_automerge.py` for ENG-252, `test_reconcile.py` for ENG-257) with a criterion naming the case in those tests, or have the owner accept the standard rating and record it in PROJECT.md Decisions. [owner]
- Out of scope vs Scope - Out of scope lists "`run` step 0" and "Mode `merge` step 1", but Scope edits the one `run` step 0 sentence about Auto-merge's reconcile making no reconcile call, and criterion 6 requires it. It also lists "Open-PR pass steps 1 and 2" twice. An implementer cannot tell whether to touch the sentence. Fix: in Out of scope, change "`run` step 0" to "`run` step 0 except the one sentence Scope names", and drop the duplicate "Open-PR pass steps 1 to 2" item. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 3 owner=1 mechanical=1
