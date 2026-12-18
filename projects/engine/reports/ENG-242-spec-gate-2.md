# ENG-242 spec gate

Checked against origin/main after `git fetch`. `ticket-lint.py` exits 0 with one warning, `sibling-overlap` with ENG-244.

## Notes

- sibling-overlap warning: ENG-242 names `docs/guide.md` only in its Docs field. Scope edits only `commands/manage.md`, and the ticket says guide.md stays true (line 519 names `merge.sh refresh` with no timeout). ENG-244 edits guide.md only where it describes `drive-end.py`. The two touch different text, so they can run in parallel. ENG-243 already depends on both.
- Grounding: `manage.md` step 0.5 has the "After those calls return, for each PR the batched read reports open" paragraph (line 1259) and the `merge.sh refresh` call (line 1261). It states no timeout. The Rebases section (line 1980) states "a Bash tool timeout of 600000 ms".
- `scripts/refresh.py` matches the Context. `GH_TIMEOUT = 120`. `CODE_FACTORY_REFRESH_READS` defaults to 12 and `CODE_FACTORY_REFRESH_INTERVAL` to 5. `write_head` sets `openPRs.<pr>.headSha` and replaces `checkpoint.json` atomically.
- Budget: `manage.md` is 177358 bytes against `MANAGE_LIMIT` 180000, about 2.6 KB of room. The one-or-two-sentence addition fits.
- Stale-doc search: `merge.sh refresh` appears only at `manage.md` lines 1261, 1337, and 1806, and at `docs/guide.md` line 519. None becomes untrue. Line 1806 already says refresh "writes it itself".
- Both scenario criteria cover prose in a command file, which no test can run, so reviewer confirmation is allowed. The ticket correctly avoids a wording test.
- Risk is standard. No `criticalPaths` symbol changes and no code changes.

## Verdict
verdict: READY
