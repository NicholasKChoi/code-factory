# Simplify pass, batch ENG-226-ENG-226

Member: eng-226-bot-drive-end-post. Skill /simplify ran with 4 review agents (reuse, simplification, efficiency, altitude).

Applied (commit 9bc8650):
- bot/run.py `waiting_lines`: two `is_open` list filters replaced by one stable `sorted(..., key=not is_open)`. Same order, no test changed.

Skipped (behavior change, cross-file refactor, or out of the diff's scope):
- Shared atomic JSON write helper, `intake.state_dir()` for notices path, `board_of` map, importlib loader replaced by a module import.
- Moving the end-of-log rule into scripts/drive-end.py, separating the sweep from `request_loop`, running sweeps concurrently, mtime-skip caching.
- Guild id resolved once per notice in `thread_url`, `notice_head` and `drive_notice` truncation rewrites, docstring trims (they hold rule sentences).

Tests: bot/tests 160 OK (63 skipped); tests/acceptance/test_drive_end_sweep.py 19 OK. No test or assertion removed or narrowed.

simplify-proof: eng-226-bot-drive-end-post commit 9bc865052cb4686a0073251aa589670df651ec8f
