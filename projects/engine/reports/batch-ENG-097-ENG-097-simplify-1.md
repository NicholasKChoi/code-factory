# Simplify pass: ENG-097 (eng-097-merge-message-pr-json-over-stdin, tip 7d0bf3a)

Loaded common.md, styleSources (CLAUDE.md, references/common.md, commands/upgrade.md) and LESSONS.md. Invoked the /simplify skill in the task checkout and applied its four angles (reuse, simplification, efficiency, altitude) to the 3-file diff by hand. I did not launch the four subagents it describes.

Findings: none worth changing. The script change is a minimal in-place move of the heredoc into a variable, with the JSON sent over stdin. The one comment states a hidden constraint (the 128 KiB per-argument cap). The tests use a subTest table and shared helpers.

Ran test_merge_message.py alone: 27 tests, OK. No commit made, nothing pushed.

simplify-proof: eng-097-merge-message-pr-json-over-stdin no-change /simplify reviewed the diff and changed nothing.
