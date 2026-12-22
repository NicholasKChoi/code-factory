# Batch simplify report (ENG-278 to ENG-305)

Skipped trims (per the manager): eng-278-port-stale-body, eng-285-port-babysit-start, eng-292-port-agent-cap-guard.

Rebases: none were needed. No trim commit was made, so no member moved.

The `/simplify` skill ran without the Agent tool, so it did a single-pass review of all four angles and not the 4-agent fan-out.

- eng-280-port-merge: `/simplify` reviewed the diff (scripts/merge.py plus the renamed references). It found nothing to fix. The helpers are used by more than one call site. The check_* functions share one signature because the dispatch table calls them that way. The docstring states the contract the script header rule requires.
- eng-305-port-question-bot: `/simplify` reviewed scripts/question-bot.py. It found nothing to fix. The port keeps the shell script's semantics (set -e, $(cat)), and the helpers are each used more than once.

simplify-proof: eng-280-port-merge no-change /simplify ran a single-pass review (Agent tool unavailable) over scripts/merge.py and its callers and found nothing to simplify
simplify-proof: eng-305-port-question-bot no-change /simplify ran a single-pass review (Agent tool unavailable) over scripts/question-bot.py and found nothing to simplify
