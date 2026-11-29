# ENG-155 implementer report

- Ticket: tickets/ENG-155-manage-driver-handoff-and-guide.md (no Rework; Re-spec 1 and 2 had no branch work)
- Branch: eng-155-manage-driver-handoff-and-guide, base origin/main 7992c246c2b59631c9cc89128da1e7709697f17f
- Tip: f98572e7dd32308c2cab1e7008716ea0a1cc0429 (one commit)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-155-manage-driver-handoff-and-guide (new, so there was no pre-call record and no own-commit check)
- Dependency ENG-154 is integrated on main (ea89296), so the base is origin/main.

## Files touched

- scripts/driver-handoff.py: new. `list` validates the handoff line grammar and per-kind rules. `done <key>` retires the lines with that key through a temp file plus rename, and deletes the file when the last line goes.
- tests/acceptance/test_driver_handoff.py: new. ScratchCase table cases over the script's exit codes.
- scripts/allow.sh: base group gains `Bash(python3 $scripts/driver-handoff.py *)`, and the header names it.
- commands/init.md: Permissions base list names `driver-handoff.py`.
- commands/upgrade.md: Permissions check names `driver-handoff.py` in the always-looked-up list and the no-flag list, and adds a "missing rule costs" clause.
- commands/manage.md:
  - new Load state `### Driver handoff`;
  - Files context-cap sentence names the handoff routing;
  - Rework in place: note on driver-written sections;
  - Mode `run` intro points at the Driver handoff;
  - Mode `drive` intro: `passDriver` exception;
  - Fresh-session loop: `passDriver` qualifier and a new **Pass driver** paragraph;
  - Mode `status` lists the handoff lines.
- templates/ticket.md: the Rework history comment names the driver-written body.
- docs/guide.md:
  - Flow intro;
  - `LOOP` row (driver, plus the scripts it calls and `driver-handoff.py`);
  - `GATES` and `BATCH` rows gain `verdict.py`;
  - drive-loop paragraph (session or driver, plugin flags for agent sessions, the cap applies to session passes, `agent:` lines);
  - new pass-driver opt-in paragraph.

## Tests

- `python3 -m unittest test_driver_handoff` (from tests/acceptance; single-file run, `acceptanceSetup` empty): 10 tests, all pass. Invariants it encodes:
  - a malformed line is never printed as `line:` and always forces exit 3;
  - valid lines print in file order even when malformed ones sit next to them;
  - the six line forms run-pass.py writes are valid;
  - `done` removes only the exact key (not a prefix such as h10), keeps the order, and deletes the file when no non-blank line remains;
  - an absent key, no file, or a repeated `done` exits 1 and leaves the file byte-identical;
  - a failed rename exits 4, leaves the content unchanged, and leaves no temp file;
  - usage errors exit 2 with no stdout and no file change.
- Also ran test_allow_coverage and test_allow (pass; coverage now includes the three new manage.md calls) and test_ticket_lint_invariants (pass, templates/ticket.md changed).
- `commands.unit`: 113 tests OK, 36 skipped (discord.py not installed locally).
- Acceptance spec run: `cd tests/acceptance && timeout 300 python3 -m unittest test_driver_handoff`, result OK.
- Pre-existing tests edited: none.

## Doc claims

- driver-handoff.py header: the grammar, per-kind rules, and exits 0/1/2/3/4. These match `problem`, `cmd_list`, `cmd_done`, and `main` in the same file.
- manage.md Driver handoff:
  - "exits 10 at its prescan while that file exists": run-pass.py:636.
  - "for each item it met off its fast path after it began changing state": run-pass.py header (exit 10, "After work was done, the handoff file is written") and `write_handoff`.
  - "every later driver pass falls back to a session": drive-loop.sh header, exit 10 runs `drive once`.
- manage.md Fresh-session loop, Pass driver paragraph: drive-loop.sh header lines 67-85. That covers the `agent:` lines, the pass line `session=driver` on every exit but 10, changed= from the fingerprint, exit 10 running a session in the same pass, exit 1 `usage-limit` taking the limit wait, any other exit a failed pass, and every other pick, `--lean`, and discovery running sessions. "a Batch gate of one new row that does not stack" is design M4 Stage groups 4.
- upgrade.md: "without the `driver-handoff.py` rule the manager's Driver handoff calls are denied in a drive pass, so the handoff file stays and every later driver pass falls back to a session". The file stays because manage.md Driver handoff routes nothing on a denied `list` (and stops on a denied `done`). The fallback is the same exit-10 path.
- guide.md:
  - "agent session the driver starts loads only code-factory": drive-loop.sh `CODE_FACTORY_DRIVE_CLAUDE_ARGS`.
  - LOOP row script list: the `self.bash(...)` and script names grepped from run-pass.py (graph, next, lock, checkout, verdict, ticket-lint, code-repo, batch-risk, ci-wait, stale-body, push at run-pass.py:1398).
  - Prescan list: run-pass.py header and design Prescan.
  - "drive-cost.py charges each agent: line's session ... a driver pass adds no manager cost": drive-cost.py header.
- templates/ticket.md: the driver body form is in the run-pass.py header ("Driver-written Rework").

## Mutation checks

All checks ran in the `mutate-ENG-155` scratch (`checkout.sh scratch ... mutate-ENG-155 <branch> <branch>`). The task tree was clean at the commit, so nothing was copied in. No provisioning was needed (stdlib only; no lockfile, codegen, or acceptanceSetup). Each break was applied to scripts/driver-handoff.py, one target test was run, then `git checkout --` and `git diff --exit-code`. The scratch was removed afterwards.

`tree-record.sh` gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before and after, so the two records match.

| item | break (driver-handoff.py) | failed at |
|------|---------------------------|-----------|
| test:53 one valid line of each kind, in file order | claimed "file order": print the valid lines sorted by key (rejected alternative) | test:58 |
| test:57 assertion | count a blank line as bad (cmd_list :91) | test:57 |
| test:58 assertion | `break` at a blank line (:92) | test:58 |
| test:60 / :62 no file exits 1, no output | :88 return 0; also print "no handoff file" before return 1 | test:62 (both) |
| test:64 driver lines valid; row :66 h1 | drop `review` from AGENTS (:40) | test:69 [h1] |
| row h2 (error, `-` agent and report) | error needs an agent (rejected alternative) | test:69 [h2] |
| row h3 (state, `-` fields) | state needs an agent | test:69 [h3] |
| row h4 (batch `<first>-<last>` id) | id must be `[A-Z]+-[0-9]+` (task id only, rejected alternative) | test:69 [h4] |
| row h5 (ci) | drop `ci` from KINDS (:39) | test:69 [h5] |
| row h6 (auto-merge) | drop `auto-merge` from KINDS | test:69 [h6] |
| test:69 assertion | the h1-h6 breaks above | test:69 |
| test:70 assertion | :99 `return 3 if bad else 1` | test:70 (every row) |
| test:72 malformed lines; row :89 too few fields | pad a 6-field line with why `-` (:54) | test:92 [too few fields] |
| row an empty field | `"" in fields[:5]` (:55) | test:92 [an empty field] |
| row a why of only spaces | `not fields[6]` instead of `.strip()` (:55) | test:92 [a why of only spaces] |
| row a key not h<digits> | delete KEY check (:58) | test:92 [a key not h<digits>] |
| row unknown kind | delete kind check (:62) | test:92 [unknown kind] |
| row unknown agent | delete agent check (:64) | test:92 [unknown agent] |
| row key reused | delete seen check (:60) | test:92 [key reused from an earlier line] |
| row return with - agent / - report / - word | drop that field from the `"-" in (...)` tuple (:66), one break per row | test:92 [each row] |
| row ci agent not babysitter | delete :68 check | test:92 [ci whose agent is not babysitter] |
| row ci why not #<n> | PR check only for auto-merge (:70) | test:92 [ci whose why is not #<n>] |
| row auto-merge why not #<n> | PR check only for ci (:70) | test:92 [auto-merge whose why is not #<n>] |
| test:92 assertion; claimed "valid lines still print" | `break` after the first malformed line (:97) | test:92 (every row) |
| test:94 assertion | :99 `return 0` | test:94 (every row) |
| test:98 removes only keyed line, keeping order; :101 | `return 1` after the rewrite (:124) | test:101 |
| test:102 assertion (whole key, not prefix) | `not line.startswith(key)` (rejected alternative) | test:102 |
| claimed "keeping order" | write `reversed(kept)` (:117) | test:102 |
| test:104 last line deletes the file; :107 | `return 1` after os.remove (:113) | test:107 |
| test:108 assertion | `if not kept:` instead of no non-blank line (:111) | test:108 |
| test:110 absent key or no file; :114 | no-match returns 0 (:109) | test:114 |
| test:115 assertion | no-match rewrites the file rstripped, then returns 1 | test:115 |
| test:118 assertion | done no-file returns 0 (:105) | test:118 |
| test:119 assertion | done no-file creates an empty file (:105) | test:119 |
| test:121 rerun no-op; :123 | `return 1` after the rewrite (:124) | test:123 |
| test:125 assertion | os.replace replaced by unlink (the write is dropped, returns 0) | test:125 |
| test:128 assertion | no-match returns 0 | test:128 |
| test:129 assertion | no-match rewrites the file rstripped | test:129 |
| test:131 failed rewrite exits 4; :141 | `except OSError: return 0` (:122) | test:141 |
| test:142 assertion | drop `{e}` from the message (:123) | test:142 |
| test:143 assertion (content unchanged) | write `kept` in place before the temp file (non-atomic alternative) | test:143 |
| test:144 assertion (no temp left) | drop `os.unlink(tmp)` (:120) | test:144 |
| test:148 usage; row :160 no subcommand | empty argv defaults to `list .` | test:162 [no subcommand] |
| row unknown subcommand | accept any non-`done` word as list (:128) | test:162 [unknown subcommand] |
| row list without PROJECT_DIR | `list` defaults to `.` | test:162 [list without PROJECT_DIR] |
| row done without PROJECT_DIR | `done` defaults to `. h1` | test:162 [done without PROJECT_DIR] |
| row done without key | `done <dir>` defaults key h1 | test:162 [done without key] |
| row list with an extra argument | `len(argv) >= 2` for list (:128) | test:162 [list with an extra argument] |
| test:162 assertion | the six row breaks above | test:162 |
| test:163 assertion | usage printed to stdout (:129) | test:163 (every row) |
| test:164 assertion | usage branch deletes the file for `done <dir>` | test:164 (content() raises at test:38, called from 164) |

Removed in this pass as no-break-can-fail: a precondition assertion on the test's own kind set, and an `exists` precondition before `done` removes the last line.

Extra evidence for criterion 7, on the pre-existing test_allow_coverage: with the `driver-handoff.py` rule removed from allow.sh in the scratch, it fails naming `python3 driver-handoff.py list` and `done`. After the reset it passes.

## Codegen, build, lint

- codegen and build: not set.
- lint (`commands.lint` with shellcheck present): clean.

## Invariant check

- Rules agree across agents: `grep driver-handoff|Driver handoff` over agents/, pipelines/, references/, and README.md finds nothing. manage.md is the only router. The upgrade.md and init.md lists, and allow.sh, agree.
- Merging stays gated: the `auto-merge` kind routes to Batch gate step 5 (Auto-merge, unchanged), and `return` lines route through the existing gate routing. No new open, ready, or merge path.
- Plugin paths stay portable: the new calls are `${CLAUDE_PLUGIN_ROOT}/scripts/...`. templates/ticket.md names `${CLAUDE_PLUGIN_ROOT}/scripts/run-pass.py`.
- State upgrades are never skipped: no REPO.md field or state file format changes. The ticket.md comment documents a form existing tickets never hold, so there is no migration (per Scope 5).

## Interpretations

- Scope 2 says the init.md and upgrade.md lists "name every no-flag script". I added `driver-handoff.py` to each named list; the lists already name verdict.py and run-pass.py. I did not add the older base scripts that upgrade.md's lookup has never named (graph, lock, checkout, ticket-lint, control, ...). init.md covers those as "the read-only and bookkeeping scripts", and adding upgrade lookups for them would change upgrade behavior outside this ticket.
- `list` and `done` read or write failures exit 4. The ticket leaves the code to the script; manage.md treats it as "any other" exit.
- A `PROJECT_DIR` that is not a directory exits 2. This stops a typo from reading as "no handoff".

## Unverified assumptions added

None. The failed-write test patches `os.replace` in-process; that is not an external behavior.

## Out-of-scope findings

- run-pass.py writes some `state` lines with an agent and report set (run-pass.py:812, usage-limit). `list` accepts them; noted only so the routing reader knows `state` lines are not always all `-`.

## Verdict
verdict: needs_review
tip: f98572e7dd32308c2cab1e7008716ea0a1cc0429
