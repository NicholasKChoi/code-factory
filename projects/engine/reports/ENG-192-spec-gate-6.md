# ENG-192 spec-gate (round 6)

ticket-lint exited 0 with no output. The round-4 gap is closed. The hash is now defined over the final sorted (path, content) pairs, deletions included, and criterion 2 requires it to be equal before and after committing the same test-file state. Scope files exist at origin/main: `scripts/mutation-items.sh`, `scripts/verdict.py` (`rule_implementer`, line 337), `agents/implementer.md` (lines 72 and 147), `agents/review.md` (line 101), `docs/guide.md` (line 149), `tests/acceptance/test_mutation_items.py`. The search found no other statement that says `mutation-items.sh` prints only item lines. `scripts/allow.sh` only lists the script. Risk `standard` holds. No exception clause is added against a rule stated outside the files Scope edits.

## Notes

- The `at` line carries the HEAD sha, which changes on commit. Only the hash is compared, so this is harmless.

## Verdict
verdict: READY
