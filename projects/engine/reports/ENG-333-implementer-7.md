# ENG-333 implementer report

- Ticket: ENG-333, Batch quiet drive-end notices into one digest message (first pass, no Rework sections)
- Branch: `eng-333-drive-notices-digest` (one local commit on `origin/main` 880eafd5)
- Tip: `15580f8a4486f86b0a59674b439a918f5d490aab`
- Checkout: `/home/choin/git/code-factory/.claude/code-factory/worktrees/eng-333-drive-notices-digest`
- Own-commit check: skipped. The checkout did not exist before the `checkout.py task` call.

## Files touched

- `bot/run.py`: adds `DIGEST_QUIET`/`DIGEST_HOLD`, `digest_path`, `valid_held`/`valid_digest`, `DriveDigest` (load/add/drop/remove/due/save), and `urgent`. `drive_end_sweep` gains a `digest=None` argument that splits the at-once path from the held path. Adds `held_end`, `held_board`, `digest_text`, `digest_notice`, and `flush_digest`. `waiting_lines` is split into `waiting_items` and `waiting_line`, with `read_board` and `notice_tail` pulled out of `drive_notice`; its text is unchanged. `request_loop` takes `digest` and flushes once per full sweep. `start_up` passes `DriveDigest(digest_path())`. The module docstring and the `drive_end_sweep`, `request_loop`, and `start_up` docstrings are updated.
- `bot/tests/test_discord.py`: two added assertions in `test_heartbeat_first_boot_drives_before_the_request_loop`.
- `docs/guide.md`: the Drives "Messages you" bullet now names the at-once cases and the held ones, and gives a window table.
- `tests/acceptance/test_drive_end_sweep.py`: driver hooks, plus 4 new classes with 18 new tests.
  - Driver hooks: an injected clock (`times`), an optional digest passed to `request_loop`, `no_record`, per-sweep `pending` snapshots, `posts`, a `flushes` counter, a `journal` file that survives `os._exit`, `die_on` (name and sweep) at `os.replace`, `add_during_post`, and the `sub` action.
  - Helpers: `pending_file`, `write_pending`, `journal`, `run_digest`.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py`, run through `run-command.py` at the tip: 39 tests, OK. 23 of them are pre-existing, none of which passes a digest, and their assertions are unchanged.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 162 tests, OK (discord.py 2.4.0 is installed here, so the discord tests ran).
- Acceptance spec file edited: `tests/acceptance/test_drive_end_sweep.py`. Single-file command: `python3 -m unittest discover -s tests/acceptance -p test_drive_end_sweep.py` (`commands.acceptanceSetup` is empty). Result: 39 OK. I then ran the whole file 3 more times and the `DigestRestartTest` class 36 more times, all OK.
- **Flake to report**: one early run of `DigestRestartTest` reported `FAILED (failures=1)`, and its traceback was not captured. I could not reproduce it in 36 reruns of that class and 4 of the file, and I did not find a cause.
- Invariants the new tests encode:
  - An urgent End drops its held entry and saves the pending file before it posts, and it sets the record after the post.
  - A held End saves the pending file before the record.
  - There is one entry per log path. `last` is the latest add, and `first` is reset only when the digest is empty.
  - The quiet window is measured from `last` and the hold window from `first`.
  - There is one flush per full sweep, only when the loop has both a record and a digest, and an empty digest never posts.
  - A one-entry digest posts exactly the base text.
  - A multi-entry digest has one mention, drive lines in pending order, and one list deduped by (project, Q id), prefixed with the project title only when the entries span projects.
  - Boards are read at flush time.
  - Over `TEXT_MAX`, waiting lines are cut before drive lines.
  - A failed post keeps the pending file, and an entry added or replaced during a post is kept.
  - A missing, unreadable, or out-of-layout pending file starts empty; the last two log exactly one warning.
  - An entry whose log was deleted, or whose project is not served, still posts.

## Pre-existing tests edited

- `bot/tests/test_discord.py:StartupTest.test_heartbeat_first_boot_drives_before_the_request_loop`: no existing assertion changed. It gains `assertIsInstance(passed["digest"], run.DriveDigest)` and `assertEqual(passed["digest"].path, run.digest_path())`. The ticket's "Existing tests" rule allows this: it keeps its assertions and gains one for the digest.
- `tests/acceptance/test_drive_end_sweep.py`: no pre-existing case changed.
  - The shared `DRIVER` and `SweepCase` gained hooks and helpers. `request_loop` is now also passed `digest=digest`, which is `None` unless `cfg["digest"]` is set, so every pre-existing case still runs with no digest, as the ticket's rule requires.
  - `record=` is `None` only when the new `no_record` key is set.

## Doc claims

Each claim was checked against the code at the tip.

- Module docstring, "A drive that was interrupted, or stopped for a stop or a cap, posts its own message at once.": `bot/run.py:urgent`, and `drive_end_sweep`'s else branch. `start_up` always passes a digest.
- Module docstring, "The rest are held in drive-digest.json and posted together as one message when the check after each sweep of all the served projects finds that none has joined them for DIGEST_QUIET seconds, or that DIGEST_HOLD seconds have passed since the first joined.": `DriveDigest.add`, `DriveDigest.due`, and `request_loop`'s single `flush_digest` call after the project loop.
  - Caveat: after a partial removal, `first` becomes the flush's start time (`DriveDigest.remove`), which is at or before when any entry left over joined.
- Module docstring, "Each log's last seen state is kept in drive-notices.json beside the thread state, and the held notices in drive-digest.json beside it.": `notices_path` and `digest_path` (both under `STATE_DIR`).
- `DriveDigest` docstring, "by absolute log path in the order they were first held, kept in path with first and last, the wall-clock times (clock, time.time by default) of the first add since the digest was empty and of the latest add ... a missing or unreadable file is empty, and a change whose write fails is kept in memory.":
  - `DriveDigest.__init__`, `add` (`if not self.logs: self.first = now`; a dict reassignment keeps key order), `load`, `save` (which logs and does not raise).
  - Caveat: after a partial flush, `remove` sets `first` to the flush start.
- `DriveDigest.add` docstring, "Holds end under path, replacing an older entry for it.": `self.logs[path] = {...}`.
- `DriveDigest.remove` docstring, "Removes the entries of posted that are still held unchanged. An entry held again since the post began (at since) stays, and the hold window of what is left starts at since.": the `is entry` identity check (`add` always builds a new dict), and `self.first = since`.
- `drive_end_sweep` docstring, "Without a digest each such log posts its own notice at once. Given a digest (DriveDigest), only a log that is interrupted, or ended with class stop or cap, posts at once, after any entry the digest holds for it is dropped and the pending file saved; any other news is held in the digest, and its pending file saved, before the record is set, and flush_digest posts it later.": the branch at `bot/run.py:692-705`. `DriveDigest.drop` saves only when it removed an entry, which the docstring's "any entry the digest holds" covers.
- `request_loop` docstring, "Without a digest each notice posts in its own project's sweep. Given a record and a digest, quiet notices are held in the digest's pending file (drive-digest.json) and, once per sweep of all the served projects, flush_digest posts them when due.": `request_loop` and `flush_digest`.
- `start_up` docstring, "... the drive notice record, and the drive digest loaded from its pending file.": `start_up`'s `digest=DriveDigest(digest_path())`.
- `flush_digest` docstring, "Posts the held notices as one message once the digest is due: DIGEST_QUIET seconds after the latest add, or DIGEST_HOLD seconds after the first. It goes through the transport of the first served project that has one; with none, or when the post fails, the digest stays for the next call. After a post the posted entries are removed.": `flush_digest` and `DriveDigest.due`.
- `digest_notice` docstring, "One message for the held entries, at most TEXT_MAX characters with the owner mention: a line per drive, then the union of their waiting lines read from the boards now, one per (project, Q id), each prefixed by its project's title when the entries span projects. Waiting lines that do not fit are cut first, then drive lines. A single entry gets drive_notice's text.":
  - The function body. `DRIVE_LINE_ROOM` caps each drive line so that the final fallback (one drive plus the two "…and" lines) fits.
- `held_board` docstring, "The board of a held entry's project: its served board, else <project>/QUESTIONS.md.": the function body.
- `waiting_items` docstring: moved unchanged from `waiting_lines`.
- Comments:
  - "# Saved before the post: a stop after the post must not leave it for a digest." (`drive_end_sweep`): the order in the branch.
  - "# Not sort_keys: the order of logs is the order the message lists the drives in." (`DriveDigest.save`): `digest_notice` iterates `entries.values()`.
  - The `DIGEST_QUIET`, `DIGEST_HOLD`, and `DRIVE_LINE_ROOM` line comments: their uses in `due` and `digest_notice`.
- `docs/guide.md`: "A stop, the pass cap, or an interruption messages you at once. A usage-limit pause and an end with items waiting on you are held and join one message, for every project the bot serves, with a single `Waiting on you:` list", plus the table rows "quiet | 15 minutes | the message goes out once no notice has joined it for this long" and "hold | 60 minutes | the message goes out this long after its first notice, even while more keep coming".
  - Sources: `urgent`, `drive_end.owner_needed` (the non-urgent notify cases are a running pause, or an end with new items), and `DIGEST_QUIET`/`DIGEST_HOLD`.
  - The check runs every sweep (`REQUEST_CHECK` = 5 s), so "goes out" is accurate to within a sweep. The table gives no measured timings.

## Pinned outputs

None. The text tests compare against the base's `drive_notice` output, produced live in the same test (`test_a_digest_of_one_entry_posts_the_text_of_its_notice_without_a_digest`), or against text built from the ticket's format.

## Bug ticket

Not a Bug ticket.

## Mutation checks

Table built from the run: `at 15580f8a4486f86b0a59674b439a918f5d490aab fc79189ed69294a9`

**Setup**
- All breaks ran in the `mutate-ENG-333` scratch (`checkout.py scratch ... mutate-ENG-333 eng-333-drive-notices-digest eng-333-drive-notices-digest`, created at `15580f8a`), one break at a time. After each break, `/tmp/implementer-ENG-333/mutate.py` runs `git checkout -- bot/run.py` and `git diff --exit-code`.
- Provisioning in the scratch: none needed. The repo is stdlib plus discord.py, which is installed system-wide, and it has no lockfile install, no `codegen`, and no `acceptanceSetup`.
- `tree-record.py` on the task checkout, before the scratch was created: listing empty (clean tree), `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. After `checkout.py remove`: listing empty, `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f`. They match.

**Earlier checks, not used in the table**
- An earlier scratch at older tips took the same steps. I removed assertions that no production break could fail without first failing the driver's exit-code check: pending still held after the drop write, record lacks the log, record ended after the restart.
- After that scratch I also changed two assertions (`:758`, `:904`). Every break in the table below was re-run at the final tip.

Breaks in the table are on `bot/run.py` lines at the tip, and `S` stands for `tests/acceptance/test_drive_end_sweep.py`.

| item | break (bot/run.py line: change) | alternative substituted | failing assertion |
|---|---|---|---|
| bot/tests/test_discord.py:710 | 851: `digest=None` | | bot/tests/test_discord.py:710 |
| bot/tests/test_discord.py:711 | 851: `DriveDigest(notices_path())` | | bot/tests/test_discord.py:711 |
| tests/acceptance/test_drive_end_sweep.py:680 | 696-703: post, then drop | post before the drop is saved | S:689 |
| claim S:680 | "stopped at its drop write" posts nothing at once: 696-703 post before drop | post-then-drop | S:689 |
| claim S:680 | "leaves the held entry": 511-515 save before the entry is stored | | S:684 |
| claim S:680 | "for one digest post": 526 `del` becomes `pass` (posted entries never removed, so it reposts) | | S:691 |
| tests/acceptance/test_drive_end_sweep.py:684 | 511-515: save before storing the entry | | S:684 |
| tests/acceptance/test_drive_end_sweep.py:689 | 696-703: post before drop | post-then-drop | S:689 |
| tests/acceptance/test_drive_end_sweep.py:691 | 737: `len(entries) == 0` (one entry takes the multi-line text) | | S:691 |
| tests/acceptance/test_drive_end_sweep.py:693 | 529: drop `self.save()` in `remove` | | S:693 |
| tests/acceptance/test_drive_end_sweep.py:695 | 698: no drop | | S:700 |
| claim S:695 | "stopped after its post": 700 post becomes `pass` | | S:702 |
| claim S:695 | "leaves no entry": 698 no drop | | S:700 |
| claim S:695 | "for a digest" (no digest posts it): 532 drop `bool(self.logs) and` | | S:704 |
| tests/acceptance/test_drive_end_sweep.py:700 | 698: `digest.drop(path)` becomes `pass` | | S:700 |
| tests/acceptance/test_drive_end_sweep.py:702 | 700: urgent post becomes `pass` | | S:702 |
| tests/acceptance/test_drive_end_sweep.py:704 | 532: `due` without the empty check | | S:704 |
| tests/acceptance/test_drive_end_sweep.py:706 | 692: `if False:` (held End posts at once) | | S:710 |
| claim S:706 | "held" (posts nothing in its sweep): 692 `if False:` | post at once | S:710 |
| claim S:706 | "posts once": 526 `del` becomes `pass` | | S:714 |
| claim S:706 | "after the restart" (still pending for it): 511-515 save before store | | S:711 |
| tests/acceptance/test_drive_end_sweep.py:710 | 692: `if False:` | | S:710 |
| tests/acceptance/test_drive_end_sweep.py:711 | 511-515: save before store | | S:711 |
| tests/acceptance/test_drive_end_sweep.py:714 | 526: `del` becomes `pass` | | S:714 |
| tests/acceptance/test_drive_end_sweep.py:716 | 504: `return empty` (restart ignores the file) | | S:728 |
| claim S:716 | "the stored digest": 504 `return empty` | restart starts empty | S:728 (rows quiet, hold) |
| claim S:716 | "by its stored first": 532 hold from `self.last` | hold measured from last | S:728 (row hold) |
| claim S:716 | "and last": 532 quiet from `self.first` | quiet measured from first | S:728 (rows quiet not yet, hold not yet) |
| tests/acceptance/test_drive_end_sweep.py:724 | row quiet not yet: 532 quiet from first; row quiet: 532 `> DIGEST_QUIET`; row hold not yet: 532 quiet from first; row hold: 532 hold from last | quiet from first; hold from last | S:728 (each row) |
| tests/acceptance/test_drive_end_sweep.py:728 | 532: `now - self.last > DIGEST_QUIET` | | S:728 |
| tests/acceptance/test_drive_end_sweep.py:733 | 698: no drop | | S:740 |
| claim S:733 | "drops the entry": 698 no drop | | S:740 |
| claim S:733 | "keeps the record": 702-703 drop `continue` (record set after a failed post) | | S:741 |
| claim S:733 | "posts once next sweep": 532 `due` without the empty check (an extra empty post) | | S:742 |
| tests/acceptance/test_drive_end_sweep.py:738 | 702: `log.exception` becomes `pass` | | S:738 |
| tests/acceptance/test_drive_end_sweep.py:739 | 511-515: save before store | | S:739 |
| tests/acceptance/test_drive_end_sweep.py:740 | 698: no drop | | S:740 |
| tests/acceptance/test_drive_end_sweep.py:741 | 702-703: drop `continue` | | S:741 |
| tests/acceptance/test_drive_end_sweep.py:742 | 532: `due` without the empty check | | S:742 |
| tests/acceptance/test_drive_end_sweep.py:745 | 511: key `f"{path}#{end.pauses}"` | a second entry appended | S:753 |
| claim S:745 | "replaces its entry": 511 `setdefault` (keeps the older entry) | keep the first entry | S:754 |
| claim S:745 | "first stays": 509-510 `self.first = now` on every add | | S:755 |
| claim S:745 | "until the digest empties": 509 `if not self.first:` (first never resets) | | S:758 |
| tests/acceptance/test_drive_end_sweep.py:753 | 511: per-pauses key | append | S:753 |
| tests/acceptance/test_drive_end_sweep.py:754 | 511/513: `setdefault` | | S:754 |
| tests/acceptance/test_drive_end_sweep.py:755 | 509-510: first on every add | | S:755 |
| tests/acceptance/test_drive_end_sweep.py:756 | 529: no save in `remove` | | S:756 |
| tests/acceptance/test_drive_end_sweep.py:758 | 509: `if not self.first:` | | S:758 |
| tests/acceptance/test_drive_end_sweep.py:761 | 532: quiet from `self.first` | quiet from first | S:771 (row hold) |
| claim S:761 | "quiet window since the last add": 532 quiet from first | from first | S:771 (row hold) |
| claim S:761 | "or the hold since the first": 532 hold from last | from last | S:771 (row hold) |
| tests/acceptance/test_drive_end_sweep.py:765 | row quiet: 532 `> DIGEST_QUIET`; row hold: 532 hold from last | | S:771 (each row) |
| tests/acceptance/test_drive_end_sweep.py:771 | 532: hold from last | | S:771 |
| tests/acceptance/test_drive_end_sweep.py:773 | 819-824: flush inside the project loop | flush per project | S:781 (row digest) |
| claim S:773 | "once per sweep of all projects": flush per project | per project | S:781 (row digest) |
| claim S:773 | "only with a record": 820 `if digest is not None:` | | S:781 (row no record) |
| claim S:773 | "and a digest": 820 `if record is not None:` | | S:781 (row no digest) |
| tests/acceptance/test_drive_end_sweep.py:779 | row digest: flush per project; row no digest: 820 `record is not None`; row no record: 820 `digest is not None` | | S:781 (each row) |
| tests/acceptance/test_drive_end_sweep.py:781 | 820: `if record is not None:` | | S:781 |
| tests/acceptance/test_drive_end_sweep.py:782 | 532: `due` without the empty check | | S:782 |
| tests/acceptance/test_drive_end_sweep.py:784 | 783-784: `digest.remove(posted, now)` after a failed post | | S:790 |
| claim S:784 | "keeps the file": remove after a failed post | | S:790 |
| claim S:784 | "next sweep posts it": 783-784 `digest.logs.clear()` after a failed post | | S:791 |
| claim S:784 | "once": 526 `del` becomes `pass` | | S:791 |
| tests/acceptance/test_drive_end_sweep.py:788 | 783: `log.exception` becomes `pass` | | S:788 |
| tests/acceptance/test_drive_end_sweep.py:789 | 511-515: save before store | | S:789 |
| tests/acceptance/test_drive_end_sweep.py:790 | remove after a failed post | | S:790 |
| tests/acceptance/test_drive_end_sweep.py:791 | 526: `del` becomes `pass` | | S:791 |
| tests/acceptance/test_drive_end_sweep.py:792 | 529: no save in `remove` | | S:792 |
| tests/acceptance/test_drive_end_sweep.py:794 | 524-526: `self.logs.clear()` | remove everything | S:807 |
| claim S:794 | "held ... stays pending": 524-526 `clear()` | | S:807 (row new log) |
| claim S:794 | "or replaced ... stays pending": 525 `if path in self.logs:` | remove by path, not by identity | S:807 (row posted log) |
| tests/acceptance/test_drive_end_sweep.py:796 | row new log: `clear()`; row posted log: remove by path | by path | S:807 (each row) |
| tests/acceptance/test_drive_end_sweep.py:806 | 532: `> DIGEST_QUIET` | | S:806 |
| tests/acceptance/test_drive_end_sweep.py:807 | 525: `if path in self.logs:` | by path | S:807 |
| tests/acceptance/test_drive_end_sweep.py:812 | 737: `len(entries) == 0` | multi-line text for one entry | S:822 |
| claim S:812 | "posts the text of its notice without a digest": 737 `== 0` | | S:822 |
| tests/acceptance/test_drive_end_sweep.py:820 | 608: `waiting_items` returns `[]` | | S:820 |
| tests/acceptance/test_drive_end_sweep.py:822 | 737: `== 0` | | S:822 |
| tests/acceptance/test_drive_end_sweep.py:824 | 752-753: dedupe by Q id alone | by id, not (project, id) | S:844 (row two projects) |
| claim S:824 | "one message" (one owner mention): 750 each drive line prefixed with the mention | | S:844 |
| claim S:824 | "with one list": 751 a `Waiting on you:` header per entry | list per drive | S:844 |
| claim S:824 | "deduped per project": 752-753 dedupe by id only | by id | S:844 (row two projects) |
| claim S:824 | drive lines in pending order (criterion): 744 iterate `sorted(entries)` | sorted by path | S:844 (row two projects) |
| claim S:824 | same Q id in one project appears once: 752-753 no dedupe | | S:844 (both rows) |
| tests/acceptance/test_drive_end_sweep.py:828 | row two projects: 754 prefix never (`""`); row one project: 754 prefix always | prefix always / never | S:844 (each row) |
| tests/acceptance/test_drive_end_sweep.py:844 | 754: prefix `""` | | S:844 |
| tests/acceptance/test_drive_end_sweep.py:847 | 692-693, 737: notice text rendered at hold time (`HELD_TEXT[path] = await drive_notice(...)`) and returned by `digest_notice` | board as held, not at flush | S:854 |
| claim S:847 | "read from the board at flush time": hold-time snapshot | snapshot at hold | S:854 |
| tests/acceptance/test_drive_end_sweep.py:853 | 513: `"new": []` | | S:853 |
| tests/acceptance/test_drive_end_sweep.py:854 | hold-time snapshot | snapshot | S:854 |
| tests/acceptance/test_drive_end_sweep.py:857 | 755-762: cut drive lines first, then waiting lines | drive lines first | S:879 (row waiting lines) |
| claim S:857 | "cuts waiting lines first": stage order swapped | drives first | S:879 |
| claim S:857 | "then drive lines": 759 `for d in ():` (jump to one drive) | | S:883 |
| tests/acceptance/test_drive_end_sweep.py:862 | row waiting lines: stages swapped; row drive lines: stages swapped | drives first | S:879, S:882 |
| tests/acceptance/test_drive_end_sweep.py:872 | 757: `len(text) <= budget + 100` | | S:872 |
| tests/acceptance/test_drive_end_sweep.py:877 | 756: `len(waits)` as the cut count | | S:877 |
| tests/acceptance/test_drive_end_sweep.py:879 | stages swapped | drives first | S:879 |
| tests/acceptance/test_drive_end_sweep.py:880 | 755: `for k in (len(waits), 0):` (all waiting lines or none) | | S:880 |
| tests/acceptance/test_drive_end_sweep.py:882 | 760: `len(drives) - d - 1` | | S:882 |
| tests/acceptance/test_drive_end_sweep.py:883 | 759: `for d in ():` | | S:883 |
| tests/acceptance/test_drive_end_sweep.py:887 | 502-503: return the old file's logs on a layout mismatch | keep the old entries | S:908 (row wrong entry) |
| claim S:887 | "missing ... starts empty" (no warning): 496-497 warn on a missing file | | S:904 (row missing) |
| claim S:887 | "unusable ... starts empty": keep the old logs | | S:908 |
| claim S:887 | "and the next add replaces it": keep the old logs | | S:908 |
| tests/acceptance/test_drive_end_sweep.py:895 | row missing: warn when missing; row not json: 499 warning doubled; row wrong entry: 469-470 no type check; row extra key: 475 `<= set(data)` | subset, not equal keys | S:904 (each row) |
| tests/acceptance/test_drive_end_sweep.py:904 | 499: warning logged twice | | S:904 |
| tests/acceptance/test_drive_end_sweep.py:906 | 502: layout warning uses the unreadable text | | S:906 |
| tests/acceptance/test_drive_end_sweep.py:908 | 502-503: keep the old logs | | S:908 |
| tests/acceptance/test_drive_end_sweep.py:910 | 779: post only entries whose log exists | drop entries of deleted logs | S:915 |
| claim S:910 | "a deleted log still posts": 779 exists filter | | S:915 |
| claim S:910 | "an unserved project still posts": 779 post only entries of served projects | | S:931 (both rows) |
| tests/acceptance/test_drive_end_sweep.py:914 | 513: `"new": []` | | S:914 |
| tests/acceptance/test_drive_end_sweep.py:915 | 779: exists filter | | S:915 |
| tests/acceptance/test_drive_end_sweep.py:926 | both rows: 774 `transports.get(served_projects(boards)[0])` (the first served project even without a transport); both rows: served-only filter | first served, not first with a transport | S:931 (each row) |
| tests/acceptance/test_drive_end_sweep.py:931 | 774: first served project's transport, regardless | | S:931 |

## Codegen, build, lint

- `codegen`, `build`: not set in REPO.md.
- `lint` (`py_compile` over `bot/ scripts/ tests/acceptance/ migrations/`, `test_allow_coverage`, `test_load_budget`, `migration-check.py`): exit 0.
- `git diff --stat origin/main`: only the four files above. No tool-made changes to revert.
- No acceptance spec was left unrun.

## Invariant check

- **No owner answer is lost** (`bot/**`): upheld.
  - The notice path writes no board and no answer. Waiting lines are read-only `boardlib.parse`.
  - Each path orders its writes as the Scope requires:
    - Urgent: drop and save, then post, then the record.
    - Held: pending save, then the record.
    - Flush: post, then remove and save.
  - Stop-and-restart tests cover the drop-write stop, the stop after the urgent post, and the stop at the record write of a held End.
  - The only duplicates possible are the three accepted windows the ticket lists.
- **State that two processes must agree on lives under the per-user state dir** (LESSONS, `bot/**`): upheld. `drive-digest.json` is under `STATE_DIR`, beside `drive-notices.json`, and never under TMPDIR.
- **State upgrades are never skipped**: not triggered. The change adds no `REPO.md` field and no state-dir file (the pending file is per-user under `XDG_STATE_HOME`, as the notice record is), so no migration is needed.
- **Input validation**: the pending file (8 fields per entry, nested) is checked by the hand readers `valid_held`/`valid_digest`, following `NoticeRecord`. This rests on the PROJECT.md 2026-11-23 decision that plugin code stays stdlib-only with hand readers that reject unknown forms, instead of the schema-library rule. `schemaLibrary` is empty.

## Unverified assumptions added to the ticket

None. The two listed in the ticket stand: `FakeTransport` raising before it records stands in for the first, and the unwritable-file fallback uses `NoticeRecord`'s in-memory path. I added no new reliance on outside behavior.

## Defects fixed in code this ticket adds or changes

None found beyond what the tests drove during writing.

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 15580f8a4486f86b0a59674b439a918f5d490aab
