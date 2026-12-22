---
description: Ask for a drive of a project from this session; the question bot starts it, and it is refused while an interactive manager holds the project.
argument-hint: "[<slug>]"
---

# code-factory: drive

Arguments: `$ARGUMENTS`: the project slug, optional when exactly one project is under `projects/`.

All decisions (the lock check, the request write, whether a bot serves the project) belong to
`control.py`. This command takes no manager lock, starts no manager, commits nothing, and runs neither
`drive-loop.sh` nor `gh`. A request does not start a drive at once: a running question bot reads it
and starts the drive.

## Resolve the project

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/locate.py"
```

`FACTORY_DIR` is the path it prints. When that fails, show its message, point at `/code-factory:init`, and stop. List `$FACTORY_DIR/projects/`:

- no directory or no project: point at `/code-factory:init` and stop;
- several projects and no slug: list them and stop;
- a slug with no `projects/<slug>` directory: say so and stop;
- otherwise `PROJECT_DIR="$FACTORY_DIR/projects/<slug>"`, the only project when no slug was given.

## Ask for the drive

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/control.py "$PROJECT_DIR" drive
```

Pass no `--source`; it defaults to `session`. Show stdout as the reply, and act on the exit:

- 0: show stdout.
- 1 or 2: show stderr.
- 3: an interactive manager holds the project; show the holder (stdout) and stop. Do not start the bot.
- 4: the request is written but no running bot serves the project. When
  `$PROJECT_DIR/QUESTIONS.md` exists, run once
  `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/question-bot.py" start --respect-manual "$PROJECT_DIR/QUESTIONS.md"`.
  On exit 0 with a stdout line starting `skipped:`, nothing started: the project's `questionBot: manual`
  leaves starting the bot to the owner, or a running `start --only` bot serves another board (the line
  names it). Say which and that the drive request waits for the owner's bot, or is served from the next start without `--only` once the owner
  ends the `--only` run with a plain `start` or `stop`; it is success. Do not show the `control.py`
  stdout (the owner's bot serves the request). On any other exit 0 say
  the bot starts the drive. On a non-zero exit show its message, then stdout, which carries the fallback for a
  normal shell. When `QUESTIONS.md` does not exist, do not run `question-bot.py` (it fails with
  `no such board`); show stdout, which carries only the fallback.
