# ENG-286 review 8 (delta, text-only rework)

Reviewed `ecb0600..bb87e86`. The only change is the two comment lines above `READ_STATE_DIR` at scripts/locate.py:16-17. They match the replacement text in review-6 verbatim. No other file or line changed. The code line below them is untouched.

Required fix check: scripts/locate.py:16 - landed verbatim. The facts the comment stated all survive: run as a child, interpreter's own traceback, exit 1, and in-process reading would change it.

Acceptance criteria and invariants: unchanged from the earlier approval, since the delta touches only a comment.

## Verdict
verdict: APPROVE
tip: bb87e866bc5a954bfb161e5e10ba66b6f1ca9b02
