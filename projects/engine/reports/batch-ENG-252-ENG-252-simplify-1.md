# Simplify, batch ENG-252

Ran /simplify (4 parallel cleanup agents: reuse, simplification, efficiency, altitude) on eng-252-merge-qualify-open-automerge-py.

Fixed: the decline-line rule was duplicated in the merge.sh `decline` heredoc and automerge.py `decline_lines`. It now lives in `declines.decline_lines`; merge.sh and `automerge.qualify` both call it. Unit tests test_automerge, test_merge, test_load_budget, test_allow_coverage pass; bash -n and shellcheck clean.

Skipped (larger refactors or behavior/interface changes, or minor): factor `require_checks`/`max_merge_risk` parser in next.py; single-pass `open_declines`; merge_risk/stale_body single gh call (changes stale-body.sh interface); test helper sharing across test files; test table merging; merge.sh exec placement; checks parsed three times.

simplify-proof: eng-252-merge-qualify-open-automerge-py commit 724780bb3f8a1505700704f7641df6bd69747954
