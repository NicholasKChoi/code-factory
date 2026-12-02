# ENG-210 implementer report 7 (Rework 2)

- Ticket ENG-210, branch `eng-210-state-scratch-files-ignored`, tip `241dbd6fbf8a917e719af1ba90bd706c89444343`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-210-state-scratch-files-ignored`
- I did not call `checkout.sh task` on this pass, so no own-commit check applies. The checkout was clean at a0d9f63 when I started.

## Files touched (one commit, 241dbd6)

- `references/common.md`: scratch bullet. "Inside it" is now "Inside your scratch dir", and the line is rewrapped (optional fix from Rework 2). No other text changed.

No code or test change was needed. Both Rework 2 items are done. I did not tick the boxes in the ticket file.

## Tests

I did not re-run the test files. No test or production file changed since the previous report. The mutation runs below ran them: every break failed its test, and `git diff --exit-code` was clean after each reset.

## Doc claims

- `references/common.md` scratch bullet: "Inside your scratch dir, make a subdirectory named for your agent and the ticket, batch, or PR id you work on (`implementer-<id>`)". This is a wording change only, and "your scratch dir" is the scratchpad directory, checkout dir, or `$TMPDIR` dir the bullet names just before it.

## Mutation checks

Quoted line from `mutation-items.sh <task checkout> origin/main` at the final tip:

`at 241dbd6fbf8a917e719af1ba90bd706c89444343 7f84e075d8bfa054`

The hash is identical to the one at a0d9f63, so the test files are unchanged and the item lines are the same. I re-ran every break at this content in the `mutate-ENG-210` scratch, created with `checkout.sh scratch` only. The tests need no install or codegen, so nothing else was provisioned. The runs went through `run.sh <scratch>` using `/tmp/implementer-ENG-210/mut3.py`. Each break was reset with `git checkout --` and `git diff --exit-code` before the next. The scratch was removed afterwards.

`tree-record.sh` of the task checkout before and after: empty status, hash `6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both times. They match.

Files: `ti` is `tests/acceptance/test_init_state.py`, `tm` is `tests/acceptance/test_state_scratch_ignore_migration.py`. "Prod" is the production line broken. The "Failing line" column is the line of the item's own assertion that failed, taken from the traceback.

| Item | Break (prod) | Failing line |
|---|---|---|
| ti:21 content | `init-state.sh:47` drop `scratch-*/` from the literal | ti:21 |
| ti:24 test, ti:30 row, ti:33 assertion | covered by the seven ti:33 rows below | ti:33 |
| ti:33 row `scratch/a` | `init-state.sh:47` rules `scratch-*/`, `projects/*/scratch/` | ti:33 (path=`scratch/a`) |
| ti:33 row `scratch-implementer-X-1/a` | rules `scratch/`, `projects/*/scratch-*/` | ti:33 |
| ti:33 row `projects/p/scratch/a` | rules `/scratch/` (root-anchored), `scratch-*/` | ti:33 |
| ti:33 row `projects/p/scratch-implementer-X-1/a` | rules `scratch/`, `/scratch-*/` | ti:33 |
| ti:33 row `tickets/X-1-scratch-and-clean.md` | adds `tickets/*-scratch-*.md` (rejected alternative: ignore by name, not directory) | ti:33 |
| ti:33 row `scratch.md` | adds `scratch*.md` | ti:33 |
| ti:33 row `my-scratch/a` | `*scratch/` instead of `scratch/` (rejected alternative: suffix match) | ti:33 |
| tm:35 migrate rc | `017:29` `exit 1` after the `added` echo | tm:35 |
| tm:51 test, tm:53 `added 2 rule(s)` | `017:26` `added` counts by 2 | tm:53 |
| tm:54 owner lines first, rules after | `017:25` `>` instead of `>>` (overwrite); line 53 passes | tm:54 |
| tm:56 `nothing to change` | `017:43` message becomes `all good` | tm:56 |
| tm:57 second run byte-identical | `017:24-27` rule `printf` moved out of the `if`, `added` still counts only absent rules; line 56 passes | tm:57 |
| tm:59 test, tm:69 row, tm:76 row "only absent rules are added" | `017:24` skip every rule when any `scratch` text is present | tm:76 (subtest "only absent rules are added") |
| tm:76 row "an owner rule that only contains a scratch rule is not present" | `017:24` `grep -qF` (substring), the rejected alternative to whole-line `-x`; only this row fails | tm:76 |
| tm:76 row "no trailing newline does not glue a rule to the last line" | `017:20` condition replaced with `false`; only this row fails | tm:76 |
| tm:76 row "missing gitignore is created outside a git repo" | after `017:19` write `x` into an absent `.gitignore`; only this row fails | tm:76 |
| tm:78 test, tm:80 `untracked 2 path(s)` | `017:36` list `--cached` only, so the ticket and `.gitignore` are untracked too | tm:80 |
| tm:81 ls-files after | `017:39` untrack command replaced by `true`; line 80 passes | tm:81 |
| tm:83 on disk | `017:39` `git rm -r -q` without `--cached`; lines 80 and 81 pass | tm:83 |
| tm:84 second run `nothing to change` | `017:43` message becomes `all good` | tm:84 |
| tm:86 test, tm:94 | `017:33` check reduced to `[[ -n $top ]]` (a parent repo counts as the state repo) | tm:94 |
| tm:98 exit code | `017:15` `exit 1` | tm:98 |
| tm:99 usage text | `017:14` `use:` | tm:99 |
| tm:101 test, tm:104 header | `017:2` `required: yes` | tm:104 |
| tm:105 header | `017:3` `unattended: no` | tm:105 |

The break `017:24` `grep -qF` is the only break for a stated choice in this table that needs the "rejected alternative" framing: the whole-line `-x` match is the choice the row name states, and `-qF` (substring) is the alternative.

## Codegen, build, lint

None set for codegen and build. The only change is prose in `references/common.md`, so I ran no lint.

## Invariant check

Rules agree across agents: the scratch bullet is still the only statement of the fallback. State upgrades, Merging stays gated, and Plugin paths stay portable are untouched by this pass.

## Unverified assumptions added

None.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 241dbd6fbf8a917e719af1ba90bd706c89444343
