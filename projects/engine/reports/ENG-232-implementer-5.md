# ENG-232 implementer report 5

- Ticket: ENG-232, branch `eng-232-trim-manage-md-under-limit`, tip `d18001ed5c7892554d0760978ce0419104edc663`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-232-trim-manage-md-under-limit`
- Base: main at 7154c9a (checkout.sh created the checkout fresh, so no own-commit check applied).

## Files touched

- `commands/manage.md`: 8 insertions, 13 deletions, all in `### Rebases`. Only removes or shortens text.

## Sizes (criterion 1)

- Base size: 175156 bytes. `MANAGE_LIMIT` = 175146 (unchanged; `tests/acceptance/test_load_budget.py` is not in the diff).
- Open PRs (`gh pr list --state open`): #313, #314, #315, #316, #317. Only #314 and #316 touch `commands/manage.md`.
  - #316: 175253 at head minus 175146 at merge-base = +107.
  - #314: 175561 at head minus 175146 at merge-base = +415.
  - #313, #315, #317: 0.
  - Combined growth: 522. Required size: 175146 - 522 - 100 = 174524 or less.
- Trimmed size: 174518 bytes, 6 under the required 174524. Headroom for the two PRs plus margin: 175146 - 174518 = 628 = 522 + 106.
- The base's 175156 is above the limit, so `test_manage_md_is_within_its_limit` fails at the base (10 bytes over; I did not run it at the base). After the trim, `python3 -m unittest discover -s tests/acceptance -p test_load_budget.py` passes (4 tests, OK).

## Removed or shortened passages (criterion 4; base SHA 7154c9a, file `commands/manage.md`, `### Rebases`)

| Removed text | Where the rule is still stated |
|---|---|
| "A failed read logs an `issue:` line, lists the task under Needs you, and makes no call, as for a failed `checkout.sh task`." (now "A failed read is handled as a failed `checkout.sh task`.") | The base-behind bullet's own sentence a few lines above: "A non-zero exit or a failed check logs an `issue:` line, lists the task under Needs you, and makes no `rebase.sh` call for it." |
| ", so a child GitHub already re-pointed prints `unchanged`" after "`--merged` accepts either base for the lowest child" | `rebase.sh`'s header is the contract for its output lines (Rebases: "Its header is the contract: ... the output lines"). The clause only explained one output. |
| "the row stays `in_review`, no gate re-run, no babysitting start" in the Pushed outcome | Same bullet list, exit 0 bullet: "The row stays `in_review` with no `rework`, gate, or `reworkCount` change. A clean base-behind rebase re-runs no gate". Babysitting: "nor does base-behind, whose `milestone=none` row the open-PR pass re-checks." The Pushed outcome still says "handle it as exit 0". |
| "the reconcile caller is a `direct` call, since the children's pushed heads need a wait nothing else starts;" in the Babysitting step intro | Reconcile bullet in the caller list: "It is a direct caller of the babysitting step." |
| "(the reconcile caller included)" in the `direct` entry | Same reconcile bullet. |
| "so the children passed are an unbroken run from the bottom of the children" | The preceding sentence: "each child whose new tip this run recorded, bottom-up, up to the first child that was not rebased ...; no child above that one is passed." |
| "pinned to the recorded `headSha`, a babysitter GREEN only after its own `checks-evidence.sh` call with `requireChecks` true (Mode `babysit`, On GREEN)" in `--in-flight` (now "as the exit 0 bullet below says") | The `By exit` "0 with `start`" bullet: "its GREEN merges only through Auto-merge, under its conditions and Head pin (the recorded `headSha` ...); a babysitter GREEN first gets its `checks-evidence.sh` call with `requireChecks` true (Mode `babysit`, On GREEN)." |
| "Every denial is a start the walk needed, since only the callers whose start the script decides make the call." | Filler explaining why the denial case exists. The denial rule (handle per Plugin script calls, log an `issue:`, start nothing, end babysitting for `fixed`) stays in that bullet. |

## Other references (criterion 5)

No heading was removed or renamed. The `## Plugin script calls` pointer in `references/common.md` still resolves.

## Checks

- Codegen, build, `commands.unit`, lint: not run. The diff changes one prompt file, and `commands.codegen` and `commands.build` are empty. Lint covers scripts only, so a change to this file cannot affect it. The load-budget acceptance file ran and passed, as above.
- Mutation checks: none. Prose-only change, no unit test or acceptance spec added or edited.
- Bug regression: the existing size test is the regression. It fails at the base by arithmetic (175156 > 175146).
- Pre-existing tests edited: none.
- Doc claims added: one, "as the exit 0 bullet below says" in `--in-flight`. It points to the `By exit` "0 with `start`" bullet, which states the Auto-merge-only rule.
- Invariant check: Rules agree across agents, Merging stays gated, and Plugin paths stay portable are upheld. No rule or path was changed, and every cut restatement has its remaining statement above.
- Process note: I ran a bare `git stash` and `git stash pop` once by mistake before committing. The work tree was unchanged afterward and the commit holds only the diff above.

## Verdict
verdict: needs_review
tip: d18001ed5c7892554d0760978ce0419104edc663
