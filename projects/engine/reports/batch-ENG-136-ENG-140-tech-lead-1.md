# Tech-lead: batch ENG-136-ENG-140

Decision: OPENED four independent draft PRs, each based on main. No blockers, no untested hotspots.

| Task | PR | Base | New/update | Pushed head | Merge risk |
|------|----|------|-----------|-------------|-----------|
| ENG-136 | https://github.com/NicholasKChoi/code-factory/pull/201 | main | new | 1428e6ba2d192ef2cd1fde6b22779a6907193601 | low |
| ENG-138 | https://github.com/NicholasKChoi/code-factory/pull/202 | main | new | 2c1d0677d4ccac19077085d853a58cca98eb56e3 | low |
| ENG-139 | https://github.com/NicholasKChoi/code-factory/pull/203 | main | new | 882eb46c1640eb1f9c0fcb09d149b900fd9ccab0 | low |
| ENG-140 | https://github.com/NicholasKChoi/code-factory/pull/204 | main | new | ca4686259dfef056efe6d7db26c5b76b51869a76 | low |

Review focus: all four "No hotspots" (#201 deletion pinned by StartupTest ordering/task count; #202 behaviors pinned by test_tree_record.py; #203 message wording on an unchanged path; #204 prompt text over the existing --respect-manual branch).

Reviewed: each branch 2-3 commits over 3af2768 (base main); 28 files total diff across 4 branches. #201 carries "Fixes #132" (ENG-135, the other ticket naming it, is integrated and ENG-136 depends on it).

Notes (non-blocking): ENG-140 edits migration 010's inserted comment text only; already-migrated repos keep the old comment (no state format change). Rating of #201 could arguably be medium (behavior removal) but a revert fully undoes it.
