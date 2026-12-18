# ENG-228 docs report 8 (Rework 3, rebase)

- Ticket: ENG-228; branch `eng-228-remote-control-docs`; tip `a030747edbb0f295047b4de34429993879ad1809` (merge commit, parents `e9d91cfa` and `origin/main` `1ecc2722`).
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-228-remote-control-docs`
- The checkout existed with no own commits ahead of `origin/<branch>` (empty patch-id list) and `checkout.sh task` left the tip unchanged, so the own-commit check was skipped.

## Docs touched

- `commands/manage.md` Mode `drive`: conflict resolved in the `chat` drive-stop sentence. It keeps main's `blocks=<milestone id>` clause and this ticket's slug form and Remote Control route. The Handoffs paragraph merged cleanly.
- `docs/guide.md`: conflict resolved in the `designQuestions: chat` paragraph. It keeps this ticket's slug form and pointer to "Running the design conversation from your phone", plus main's sentences on the loop treating the milestone as waiting and ending on `pick: wait`.

## Doc claims

Only conflict-region text was written, and every sentence in it is one the branch or main already held:

- manage.md: "`/code-factory:manage <slug> milestone <id>` to run in an interactive session, from a phone through Remote Control if the owner wants; its handoff is filed with `blocks=<milestone id>`". The slug form and the `blocks=` clause were already in the branch and in main (`commands/manage.md` Mode `drive`, Handoffs; `$B add ... blocks=<ids>` at line 672).
- guide.md: "While that handoff is open, a drive loop treats the milestone as waiting on you: other work is picked first, and when nothing else can move the loop ends on `pick: wait`." This is main's sentence, unchanged.
- The Remote Control section's `Manager locks above` reference still resolves: the heading "Manager locks and the footer label" is at `docs/guide.md:306`.

## Removed claims

None. Main's slugless `manage milestone <id>` wording in both conflicts was dropped, since the slug form replaces it.

## CONTEXT.md Design docs rows

None.

## Checks

- `test_load_budget.py`: OK (4 tests). `test_allow_coverage.py`: OK (19 tests).
- I did not run the full `commands.lint`.
- No conflict markers remain. I added no new links.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: a030747edbb0f295047b4de34429993879ad1809
