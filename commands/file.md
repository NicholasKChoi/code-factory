---
description: File a bug, chore, docs, or feature item into a project's BACKLOG.md from this session, tagged and uncommitted, the same as the Discord /bug, /chore, /docs, and /feature commands.
argument-hint: "[<slug>] <bug|chore|docs|feature> <summary>"
---

# code-factory: file

Arguments: `$ARGUMENTS`. The first word is the project slug unless it is `bug`, `chore`, `docs`, or `feature`; with
exactly one project under `projects/`, the slug is optional. The next word is the kind (`bug`, `chore`,
`docs`, or `feature`); the rest is the summary. With no kind or no summary, show the argument hint and stop.

All decisions (the duplicate check, the tag, the drive request) belong to `control.py`. This command
takes no manager lock, starts no manager, commits nothing, and runs neither `drive-loop.py` nor `gh`.

## Resolve the project

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"
```

`FACTORY_DIR` is the path it prints. When that fails, show its message, point at `/code-factory:init`, and stop. List `$FACTORY_DIR/projects/`:

- no directory or no project: point at `/code-factory:init` and stop;
- several projects and no slug: list them and stop;
- a slug with no `projects/<slug>` directory: say so and stop;
- otherwise `PROJECT_DIR="$FACTORY_DIR/projects/<slug>"`, the only project when no slug was given.

## File it

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/control.py "$PROJECT_DIR" file <kind> -- <summary words>
```

Pass no `--source`; it defaults to `session`. Pass the summary as separate words, after `--` so a first
word that starts with `-` stays part of the summary. Put every word in single quotes, and write a single
quote inside a word as `'\''`. For `can't parse "a b"; rm` the words are `'can'\''t'`, `'parse'`, `'"a'`,
`'b";'`, `'rm'`. Never build the line with `eval` or an unquoted expansion of the summary.

Show `control.py` stdout as the reply, and act on its exit:

- 0: show stdout.
- 1 or 2: show stderr.
- 5: the same tag and text is already in `BACKLOG.md`; show stdout (the duplicate) and stop.
- 4: the item is filed and only the drive waits for a running question bot. When
  `$PROJECT_DIR/QUESTIONS.md` exists, run once
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py" start --respect-manual "$PROJECT_DIR/QUESTIONS.md"`.
  On exit 0 with a stdout line starting `skipped:`, nothing started: the project's `questionBot: manual`
  leaves starting the bot to the owner, or a running `start --only` bot serves another board (the line
  names it). Say the item is filed, which of the two it was, and that the drive request waits for the
  owner's bot, or is served from the next start without `--only` once the owner ends the `--only` run with a plain `start` or `stop`; it is
  success. Do not show the `control.py` stdout (the owner's bot serves the request). On any other
  exit 0 say the item is filed and the bot starts the drive. On a non-zero exit show its message, then
  stdout, which carries the fallback for a normal shell. When `QUESTIONS.md` does not exist, do not run `question-bot.py`
  (it fails with `no such board`); say the item is filed and show stdout, which carries only the fallback.

The item arrives tagged and uncommitted; the next manager state commit commits it.
