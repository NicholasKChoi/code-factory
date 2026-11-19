# ENG-103: Session commands /code-factory:file and /code-factory:drive

- **Type**: Feature
- **Component**: commands
- **Milestone**: M2
- **Priority**: high
- **Risk**: standard
- **Invariants**: Plugin paths stay portable (`commands/**`: the new commands name plugin files only as `${CLAUDE_PLUGIN_ROOT}/...`); Rules agree across agents (`commands/**`: the Backlog intake sentence in `commands/manage.md` and the exit table the commands act on must match `control.py`); Merging stays gated (the commands never run `drive-loop.sh` or any `gh` call)
- **Unverified assumptions**: `question-bot.sh start <QUESTIONS.md>` exits 0 once the board is registered and the bot is started or restarted, and non-zero with a message when it cannot (for example `no such board`); the session's sandbox allows it, as `allow.sh` already lists it; `locate.sh` fails with a printed message outside a repo that has state
- **LOC estimate**: 120 (`commands/file.md` ~55 and `commands/drive.md` ~45 prompt lines; doc edits ~20; no executable code)
- **Depends on**: ENG-100
- **On merge**: none
- **Source**: M2 design (`design/M2.md` Session commands, Caller table, Behavior rules `/code-factory:file`, `/code-factory:drive`); criterion M2.3 (session file and drive); plan `plans/M2-20261118.md` outline D with design questions 3 and 8 adopted

## Context

The owner can file work and ask for a drive from Discord only; a terminal session has no command for either, and `drive-loop.sh` cannot run from a sandboxed session. This adds two thin session commands that resolve the project and run `control.py` (ENG-100), the one code path both front ends share, and on exit 4 start the question bot once so it can serve the request. All decisions (lock check, duplicate rule, request write, bot-serves rule) stay in `control.py`; the prompts only resolve the slug, pass arguments, and act on the exit code. Prompt files only, no runnable code.

## Scope

**`commands/file.md` (new)** (`/code-factory:file [<slug>] <bug|chore|docs> <summary>`) and **`commands/drive.md` (new)** (`/code-factory:drive [<slug>]`), each with `description` (and `argument-hint`) front matter like `commands/manage.md` and `commands/managers.md`. Both:

- Resolve the project as `commands/manage.md` Load state does: `FACTORY_DIR=$(bash "${CLAUDE_PLUGIN_ROOT}/scripts/locate.sh")`, `PROJECT_DIR="$FACTORY_DIR/projects/<slug>"`. In `file`, the first word is the slug unless it is `bug`, `chore`, or `docs`. With exactly one directory under `$FACTORY_DIR/projects/` the slug is optional; with several and no slug, the command lists them and stops without calling `control.py` (new in ENG-100); with a slug that has no `projects/<slug>` dir, it says so and stops. When `locate.sh` fails or there is no `projects/`, the command shows `locate.sh`'s message, points at `/code-factory:init`, and does not call `control.py` (new in ENG-100).
- Run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/control.py "$PROJECT_DIR" file <kind> <summary words>` or `... drive`, with no `--source` (it defaults to `session`). Neither command takes the manager lock, starts a manager, commits state, or runs `drive-loop.sh`. (`control.py` is new in ENG-100.)
- Design question 8: the summary is passed as separate words, each in single quotes when it holds a shell metacharacter; a single quote inside a word is written `'\''`. The command never builds the line with `eval` or an unquoted expansion of the summary.
- Show `control.py` stdout as the reply. Exit handling: 0 show stdout. 1 or 2 show stderr. On `drive`, 3 shows the holder (stdout) and stops, with no bot start. On `file`, 5 shows stdout (the duplicate) and stops. 4 is below. (`control.py` is new in ENG-100.)
- Exit 4, once per invocation: when `$PROJECT_DIR/QUESTIONS.md` exists, run `bash ${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.sh start "$PROJECT_DIR/QUESTIONS.md"`; when it succeeds, say the bot starts the drive (for `file`, also that the item was filed); when it fails, show its message and the normal-shell fallback from `control.py` stdout. Design question 3: when `QUESTIONS.md` does not exist, `question-bot.sh start` is not run (it would fail with `no such board`); show stdout, which carries only the fallback. For `file`, exit 4 means the item is filed and only the drive waits; the reply says that. (`control.py` is new in ENG-100.)

**`commands/manage.md`**: the Backlog intake sentence that says items the owner files "from Discord" (`/bug`, `/chore`, `/docs`; the question bot writes them) becomes untrue: items also come from a session (`/code-factory:file`, which `control.py` writes), arrive tagged and uncommitted, and the next state commit commits them. Scope does not dictate the new sentence.

**`docs/guide.md`**: add a paragraph beside the slash-commands paragraph ("To file work from your phone") that names `/code-factory:file` and `/code-factory:drive`, what each does, that `drive` is refused while an interactive manager holds the project, and that a request needs the question bot (the command starts it once). The paragraph does not claim a drive starts at once. The `/code-factory:managers` quick-start block lists commands, so add the two commands there as well.

**`README.md`**: the Quick start command block lists session commands (`/code-factory:managers` is the neighbor); add the two commands there.

**`CHANGELOG.md`**: `## Unreleased` entry.

**Tests:** none new. `tests/acceptance/test_allow_coverage.py` already reads every `commands/*.md` call to `${CLAUDE_PLUGIN_ROOT}/scripts/` and checks it against `allow.sh` rules, so the new prompt calls (`control.py`, `question-bot.sh start`, `locate.sh`) are covered once ENG-100's `control.py` rule exists. The prompts avoid `timeout`, `env`, or a `VAR=` prefix before the interpreter, which that test rejects. No test asserts command wording.

**Out of scope:** any `control.py`, `intake.py`, `allow.sh`, or bot change (ENG-100, ENG-101, ENG-102); a `/code-factory:status` command (`control.py status` runs from a session without one); a `--source` or `--lean` option; starting `drive-loop.sh` from a session; the guide's overview mermaid `SLASH` node and the bot-side `/drive` and `/status` text (ENG-102 owns them).

## Diagrams

```mermaid
flowchart LR
  C["/code-factory:file, /code-factory:drive"] -->|"slug, kind, summary"| P["scripts/control.py"]
  C -->|"locate.sh"| F["factory state dir"]
  P -->|"exit 0/1/2/3/5, stdout"| C
  P -->|"exit 4"| C
  C -->|"question-bot.sh start QUESTIONS.md, once"| QB["question bot"]
```

## Acceptance criteria

- [ ] `commands/file.md` and `commands/drive.md` exist with front matter (`description`, `argument-hint`); both resolve the project via `locate.sh` and `projects/<slug>`, treat the slug as optional only with exactly one project, and list the projects and stop when several exist and none is given, without calling `control.py` (reviewer reads the prompts against Scope's resolution rules; no test asserts their wording).
- [ ] In `file`, a first word of `bug`, `chore`, or `docs` is read as the kind, not the slug; any other first word is the slug.
- [ ] Every call to a plugin script in the two commands uses `${CLAUDE_PLUGIN_ROOT}/scripts/<name>` with no absolute path, and `python3 -m unittest discover -s tests/acceptance` (including `test_allow_coverage.py`) passes with ENG-100's `control.py` allow rule in place: that test fails if a call is not covered by an `allow.sh` rule or carries a `timeout`, `env`, or variable prefix.
- [ ] The commands act on each `control.py` exit as Scope states it: 0 shows stdout; 1 and 2 show stderr; 3 (`drive`) shows the holder and does not run `question-bot.sh`; 5 (`file`) shows the duplicate and does not run `question-bot.sh`; 4 runs `question-bot.sh start` at most once and reports its success or its failure with the fallback. Neither command contains a `drive-loop.sh` invocation, a manager-lock call, a commit, or a `gh` call.
- [ ] Exit 4 with no `$PROJECT_DIR/QUESTIONS.md` skips `question-bot.sh start` and shows the stdout fallback (design question 3); exit 4 from `file` is reported as filed, with the drive waiting.
- [ ] The summary quoting rule (design question 8) is stated: a summary with a single quote in it is passed with `'\''` escaping, never through `eval`. Reviewer confirms with a summary such as `can't parse "a b"; rm` that the command line the prompt describes passes it as words to `control.py`.
- [ ] `commands/manage.md` no longer says only Discord files tagged, uncommitted BACKLOG items; it names a session as a second source. A search over `commands/manage.md` for the Backlog intake text finds no sentence that limits filed items to Discord.
- [ ] `docs/guide.md` and `README.md` name `/code-factory:file` and `/code-factory:drive`; no README or guide text claims a session `drive` works while an interactive manager holds the project or starts a drive without the bot.
- [ ] `CHANGELOG.md` `## Unreleased` has an entry for the two commands.
- [ ] `python3 -m unittest discover -s tests/acceptance` and `python3 -m unittest discover -s bot/tests` pass; `lint` passes. Existing tests keep their assertions.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Rework 1 - 2026-11-18 (review, text)

Findings (reports/ENG-103-review-3.md; the replacement texts are in that report, finding 1 and 2):
1. `commands/file.md:34-38` - correctness (text) - The quoting rule only single-quotes a word that holds one of the listed characters. The list leaves out `{` `}` `[` `]` `~` (and tab or newline), so bash still expands those words before `control.py` sees them, and the filed summary changes without any warning. Checked in bash: `retry {1..3}` becomes `retry 1 2 3`, `~/x` becomes `/home/<user>/x` (which also writes the owner's home path into BACKLOG.md), and `a{b,c}` becomes `ab ac`. Summaries in this repo often name paths like `~/.claude/...`. Ticket Scope (design question 8) asks for the summary to reach `control.py` as words, unchanged. Quoting every word meets that rule and does not depend on a list being complete. Direction: replace the text from "Put a word in single quotes when it holds a shell metacharacter" through "...`b";'`, `rm`." with exactly:
   "Put every word in single quotes, and write a single quote inside a word as `'\''`. For `can't parse "a b"; rm` the words are `'can'\''t'`, `'parse'`, `'"a'`, `'b";'`, `'rm'`."
   Keep the sentence that follows ("Never build the line with `eval` or an unquoted expansion of the summary.") unchanged. Facts that must survive: the summary is passed as separate words; single quotes; `'\''` for an embedded quote; the `can't parse "a b"; rm` example; no `eval` or unquoted expansion. The only fact removed is the metacharacter list, which is the defect.

2. `docs/guide.md:336-338` - contract (text) - "when no bot serves the project yet, the command starts it once" says more than the code does. Both commands (`commands/file.md` exit 4, `commands/drive.md` exit 4) run `question-bot.sh start` only when `$PROJECT_DIR/QUESTIONS.md` exists. Otherwise they only show the normal-shell fallback (`control.py` `waiting()`, the "no QUESTIONS.md" branch). Direction: replace "A drive request needs the question bot, which reads it and starts the drive; when no bot serves the project yet, the command starts it once. A request does not start a drive at once." with exactly:
   "A drive request needs the question bot, which reads it and starts the drive. When no bot serves the project yet, the command starts the bot once if the project has a `QUESTIONS.md`, and otherwise shows how to run the drive from a normal shell. A request does not start a drive at once."
   Facts that must survive: a request needs the question bot; the bot reads it and starts the drive; the command starts the bot once; a request does not start a drive at once.

Required fixes:
- [x] (text) `commands/file.md`: apply finding 1 exactly (quote every word).
- [x] (text) `docs/guide.md`: apply finding 2 exactly.
- [x] (text) `commands/file.md`: pass `--` before the summary words to `control.py`; drop the double quotes from the `bug "login 500s"` examples in `README.md` and `docs/guide.md`.
