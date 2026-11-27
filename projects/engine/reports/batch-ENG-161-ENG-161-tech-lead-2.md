# Tech-lead ENG-161 batch

Decision: PASS. No blockers, no untested hotspots. Draft PR opened.

- #221 https://github.com/NicholasKChoi/code-factory/pull/221, base main, new, head b8df3cfb7b6bd2851493cfa1ac43f4f11d0da09f

Merge risk: medium - the log name format is read by two scripts and by name-order readers; backward-compatible (old names still parse), a revert undoes it.

Review focus:
- scripts/drive-loop.sh:141-154 - non-exclusive create or next-second fallback would append to another session's log or loop forever under a frozen clock; pinned by test_drive_loop.py test_log_names_are_exclusive_and_sorted_under_a_frozen_clock
- scripts/control.py:52 - pattern rejecting the suffix hides a log from Last drive:; pinned by test_control.py test_last_drive_reads_seconds_and_suffixed_names_newest_by_name

Reviewed: origin/main...b8df3cf, 8 files, +90/-7 (tests and CHANGELOG included).

Notes: none blocking. Sort rule checked: `_` (0x5f) sorts after `.` (0x2e), so suffixed names follow the plain name and precede the next second's. The loop exits 1 after _99 rather than looping.
