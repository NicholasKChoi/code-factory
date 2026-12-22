# Simplify report: batch ENG-271..ENG-307

Skipped trims (no /simplify run, no commit, no rebase needed since no member below moved):
- eng-271-port-small-three
- eng-272-port-state-version
- eng-274-port-required-checks
- eng-277-port-merge-message
- eng-281-port-push
- eng-299-port-batch-risk
- eng-307-drive-loop-model

Trim member: eng-273-port-graph. /simplify ran as a single-pass inline review (the Agent tool was
unavailable, so not the 4-agent fan-out) over `git diff eng-272-port-state-version...HEAD`. The one
substantive file, `scripts/graph.py`, is a deliberate bug-for-bug port of graph.sh's gawk behavior
(escape handling, numeric id comparison, `shown` re-scan loop that is not equivalent to
`bytes.replace`). I found nothing to simplify without changing behavior, so I made no commit. The
rest of the diff is one-line renames from graph.sh to graph.py.

simplify-proof: eng-273-port-graph no-change /simplify reviewed the branch diff in a single pass and found nothing to trim without changing behavior
