# ENG-103 review 3

Verdict: **REQUEST CHANGES**

Branch eng-103-session-file-and-drive-commands, tip ffb54aaa1b7d7bb7e462f3a1308865bb473408fb, diff `git diff origin/main...HEAD` (one commit, 6 files). Full review (first review of this ticket, not delta mode).

## Blocking findings

1. `commands/file.md:34-38` - correctness (text) - The quoting rule only single-quotes a word that holds one of the listed characters. The list leaves out `{` `}` `[` `]` `~` (and tab or newline), so bash still expands those words before `control.py` sees them, and the filed summary changes without any warning. Checked in bash: `retry {1..3}` becomes `retry 1 2 3`, `~/x` becomes `/home/<user>/x` (which also writes the owner's home path into BACKLOG.md), and `a{b,c}` becomes `ab ac`. Summaries in this repo often name paths like `~/.claude/...`. Ticket Scope (design question 8) asks for the summary to reach `control.py` as words, unchanged. Quoting every word meets that rule and does not depend on a list being complete. Direction: replace the text from "Put a word in single quotes when it holds a shell metacharacter" through "...`b";'`, `rm`." with exactly:
   "Put every word in single quotes, and write a single quote inside a word as `'\''`. For `can't parse "a b"; rm` the words are `'can'\''t'`, `'parse'`, `'"a'`, `'b";'`, `'rm'`."
   Keep the sentence that follows ("Never build the line with `eval` or an unquoted expansion of the summary.") unchanged. Facts that must survive: the summary is passed as separate words; single quotes; `'\''` for an embedded quote; the `can't parse "a b"; rm` example; no `eval` or unquoted expansion. The only fact removed is the metacharacter list, which is the defect.

2. `docs/guide.md:336-338` - contract (text) - "when no bot serves the project yet, the command starts it once" says more than the code does. Both commands (`commands/file.md` exit 4, `commands/drive.md` exit 4) run `question-bot.sh start` only when `$PROJECT_DIR/QUESTIONS.md` exists. Otherwise they only show the normal-shell fallback (`control.py` `waiting()`, the "no QUESTIONS.md" branch). Direction: replace "A drive request needs the question bot, which reads it and starts the drive; when no bot serves the project yet, the command starts it once. A request does not start a drive at once." with exactly:
   "A drive request needs the question bot, which reads it and starts the drive. When no bot serves the project yet, the command starts the bot once if the project has a `QUESTIONS.md`, and otherwise shows how to run the drive from a normal shell. A request does not start a drive at once."
   Facts that must survive: a request needs the question bot; the bot reads it and starts the drive; the command starts the bot once; a request does not start a drive at once.

## Manager must act (sequencing, not a diff change)

At this tip `bot/run.py` has no `request_loop` and no `write_alive`; ENG-102 (`spec_ready`, not built) owns both. If ENG-103 merges before ENG-102, two things follow:
- `control.py` `served()` is always false, so every session `drive` (and every `file` with `driveOnAnswer`) exits 4.
- The command then starts the bot and replies "the bot starts the drive" (`commands/drive.md:41-42`, `commands/file.md:47-48`). The guide says the same at `docs/guide.md:336`. No bot code reads the request yet, so no drive starts.

The plugin runs from main, so the false reply goes live on merge. The ticket lists only ENG-100 under Depends on. The manager should hold ENG-103's merge until ENG-102 merges, or add ENG-102 as a dependency. No change to this diff is needed for that.

## Spec gaps

None that block. The sequencing item above is for the graph, not the ticket text.

## Acceptance criteria

- Front matter, resolution via `locate.sh` and `projects/<slug>`, slug optional only with exactly one project, several projects with no slug lists them and stops before `control.py`: **pass** (file.md:15-26, drive.md:15-26).
- `file` reads a first word of `bug`/`chore`/`docs` as the kind and any other first word as the slug: **pass** (file.md:8-10).
- Every plugin-script call uses `${CLAUDE_PLUGIN_ROOT}/scripts/<name>`, and `test_allow_coverage` passes: **pass** on reading the calls. `allow.sh:61` has `Bash(python3 $scripts/control.py *)`, and the calls carry no `timeout`, `env`, or `VAR=` prefix. The suite run is the implementer's (495 OK, test_allow_coverage 15 OK); I did not run acceptance (review role).
- Exit handling (0 stdout; 1/2 stderr; 3 drive shows holder, no bot; 5 file shows duplicate, no bot; 4 runs `question-bot.sh start` at most once and reports success or failure with the fallback), and no `drive-loop.sh`, lock, commit, or `gh` invocation: **pass** (file.md:40-50, drive.md:34-44). The codes match the `control.py` header and code.
- Exit 4 with no QUESTIONS.md skips the bot start and shows the fallback; `file` exit 4 is reported as filed with the drive waiting: **pass**.
- Quoting rule stated with `'\''` and no `eval`, and the `can't parse "a b"; rm` example passes as words: **fail**. The example itself is right (joined by `control.py` it gives `can't parse "a b"; rm`), but the rule's metacharacter list misses brace, tilde, and glob-bracket expansion (finding 1).
- manage.md names a session as a second source: **pass** (manage.md:248-250). No sentence limits filed items to Discord.
- Guide and README name both commands, and no text claims `drive` works under an interactive manager or starts without the bot: **pass** for the criterion as written. Separately, the guide over-claims when the bot is started (finding 2).
- CHANGELOG Unreleased entry: **pass**. I reread it against the whole diff and every clause holds.
- Acceptance, bot tests, and lint pass, and existing tests keep their assertions: lint **pass** (I ran it: bash -n, py_compile, shellcheck, exit 0). Acceptance and bot tests are **unverified by me** (implementer record: 495 OK, 91 OK). The diff edits no test file.
- No INVARIANTS.md regressions: **pass** (below).

## Invariants touched

- Plugin paths stay portable: holds. Every plugin file is named through `${CLAUDE_PLUGIN_ROOT}`.
- Rules agree across agents: holds. The manage.md Backlog intake sentence is updated. No other statement in agents/, commands/, pipelines/, or references/ limits filed items to Discord (`pipelines/milestone.md:82` is about questions). The exit-code tables in both commands match `control.py`.
- Merging stays gated: holds. No `gh` call, `drive-loop.sh` invocation, lock, or commit.
- State upgrades are never skipped: not touched (no REPO.md field, template, or state layout change).
- No owner answer is lost: not touched (no bot change).

## Bot reconciliation

REPO.md has no `reviewBot` block, so this section was skipped.

## UI inspection

Not run: `commands.preview` is empty, and the diff has no browser UI.

## Non-blocking notes

- `commands/file.md:31`: a summary whose first word starts with `-` is read by argparse as an option. `-h` prints help and exits 0 with nothing filed. `--dry-run ...` exits 2 with "unrecognized arguments". `--source Discord ...` silently relabels the item. Passing `--` before the words fixes all three; I verified that `control.py`'s parser then takes `--dry-run` as a summary word. That would be `control.py "$PROJECT_DIR" file <kind> -- <summary words>`, and `allow.sh`'s `control.py *` rule still matches. Worth adding with finding 1.
- `README.md:73` and `docs/guide.md:55`: the example `/code-factory:file payments bug "login 500s"` passes the double quotes inside `$ARGUMENTS`. Under file.md's own rule they become literal characters of the summary, so the item is filed as `"login 500s"` with the quotes. Dropping the quotes from the example (`... bug login 500s`) shows the intended use.
- File exit 4 when `question-bot.sh start` succeeds: the prompt also says to show stdout, and stdout tells the user to run `question-bot.sh start`, which the command has just done. The model is told to report success, so the reply should read fine, but the two messages can appear together.

## Coverage

- Reviewed: `commands/file.md`, `commands/drive.md`, `commands/manage.md` (Backlog intake hunk plus its neighbors), `docs/guide.md` (both hunks plus the neighboring slash-command paragraph), `README.md`, and `CHANGELOG.md`, all against `scripts/control.py`, `scripts/allow.sh`, `scripts/question-bot.sh` (header), `bot/run.py` (grep for the request consumer), the ENG-102 ticket, and design M2 Session commands and Caller table.
- Siblings compared: `commands/managers.md:1-9` and `commands/manage.md:1-3,22-23` for front matter and the `locate.sh` resolution. The new files follow them.
- Review checklist: I applied Every diff and Engine prompts. No `REPO.md` field changed, so no migration is needed; `CLAUDE_PLUGIN_ROOT` is used throughout; the rule-consistency grep is done; CHANGELOG is present. Scripts, Bot, and Hook do not apply.
- Not run (review role): the acceptance suite and the bot tests. LSP was not used because the diff has no code symbols.
