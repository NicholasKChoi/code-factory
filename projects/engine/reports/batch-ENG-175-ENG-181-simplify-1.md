# Simplify batch ENG-175..ENG-181

## Trimmed

- eng-180-board-followup-same-thread: /simplify run; merged the duplicated board write and KeyError handling in `Sync.post` (bot/sync.py) and tightened `followed()`. Unit tests (`python3 -m unittest discover -s bot/tests`): 127 run, OK, 38 skipped. Tip e065efb4276ead02b43a1b0643b67926fb05cde2.
- eng-181-requirechecks-unrun-workflow: /simplify run; changed nothing. Tip 534ed38228cdea411540c3a8d1f103e9a8e00a0c.

simplify-proof: eng-180-board-followup-same-thread commit e065efb4276ead02b43a1b0643b67926fb05cde2
simplify-proof: eng-181-requirechecks-unrun-workflow no-change The /simplify skill reviewed the branch diff against origin/main and changed nothing.

## Skipped trims (not touched)

- eng-175-board-decided-so-far, tip 42ce9bbccff047a0c9b8b0ba27ce3e1c94264fdf
- eng-176-discovery-record-scanned-sha, tip 93649db59c3aa1b36c79df48eea848290e655d42
- eng-179-ticket-agent-doc-search-and-test-case, tip cca24308822e4b21af0390059358f0d695867b81
