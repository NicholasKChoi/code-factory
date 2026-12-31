#!/usr/bin/env python3
"""Opens a project's run log (manage.md Run log): resumes the current one or creates a new one without
ever overwriting a file, and says where this session's owner questions go. Stdlib only. Run by the manager as a command; run-pass.py imports log_name
and create.

Usage: runlog.py open <PROJECT_DIR> <mode>
       runlog.py questions <PROJECT_DIR>
  PROJECT_DIR  absolute path of the project state dir. mode: the log's mode text, one line.
Resume: the newest log of state.run_logs (by name, so run-<stamp>_NN.md sorts after run-<stamp>.md
and before the next second's) is resumed, and nothing is written to it, when it has no ended line (a
line `ended ...` or `HH:MM ended ...`). An older log without an ended line is never resumed.
Create: otherwise reports/run-<YYYYmmdd-HHMMSS>.md from the local clock, made with open(..., "x"); when
the name is taken, the suffixes _01 to _99 in turn. Its lines: `mode: <mode>`, `questionBoard: <v>`, the
value `questions` gives, then `<id><TAB><status>` per
graph row (what `graph.py list status` prints).
Stdout: `log: <path> created|resumed`, exit 0. Exit 2, nothing on stdout and nothing written, the
reason on stderr: a usage error, an unreadable TASK-GRAPH.md (a malformed row), or every name of the
second taken through _99.
questions: prints `questionBoard: <v>`, exit 0: PROJECT.md's questionBoard, false when the project,
the file, or the field does not exist (a new project). With CODE_FACTORY_QUESTIONS=chat in the environment, which asks this session's questions in chat
on a machine with no question bot, it is `questionBoard: false (CODE_FACTORY_QUESTIONS=chat)` instead, and
PROJECT.md, which every machine shares, stays as it is. A drive-loop.py pass (CODE_FACTORY_DRIVE_PASS=1)
has nobody to ask, so it ignores the variable. Unset, empty, or `board` changes nothing; any other value
is exit 2 for both commands.

Importable: log_name(stamp, n=0) -> the file name for suffix n (0: none). create(reports, stamp) ->
(path, open handle): tries the plain name then _01 to _99, writes nothing, raises NamesTaken past _99.
"""
import datetime
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import mdtable  # noqa: E402
import model  # noqa: E402
import state  # noqa: E402

USAGE = "usage: runlog.py open <PROJECT_DIR> <mode> | questions <PROJECT_DIR>"
IN_CHAT = "false (CODE_FACTORY_QUESTIONS=chat)"
ENDED = re.compile(r"^(\d\d:\d\d )?ended( |$)")


class NamesTaken(Exception):
    pass


class BadSetting(Exception):
    pass


def log_name(stamp, n=0):
    return f"run-{stamp}.md" if n == 0 else f"run-{stamp}_{n:02d}.md"


def create(reports, stamp):
    for n in range(100):
        path = os.path.join(reports, log_name(stamp, n))
        try:
            return path, open(path, "x", encoding="utf-8")
        except FileExistsError:
            continue
    raise NamesTaken(f"every run log name for {stamp} is taken")


def has_ended(path):
    with open(path, encoding="utf-8") as f:
        return any(ENDED.match(line) for line in f)


def question_board(project):
    where = os.environ.get("CODE_FACTORY_QUESTIONS", "")
    if where not in ("", "board", "chat"):
        raise BadSetting(f"CODE_FACTORY_QUESTIONS must be chat or board, got '{where}'")
    if where == "chat" and os.environ.get("CODE_FACTORY_DRIVE_PASS") != "1":
        return IN_CHAT
    try:
        fields, _ = model.read_fields(os.path.join(project, "PROJECT.md"))
    except FileNotFoundError:
        return "false"
    return fields.get("questionBoard", ("false",))[0] or "false"


def open_log(project, mode):
    logs = state.run_logs(project)
    if logs and not has_ended(logs[-1]):
        return logs[-1], "resumed"
    _, rows = state.graph(project)
    header = f"mode: {mode}\nquestionBoard: {question_board(project)}\n"
    header += "".join(f"{r['id']}\t{r.get('status', '')}\n" for r in rows)
    reports = os.path.join(project, "reports")
    os.makedirs(reports, exist_ok=True)
    path, f = create(reports, datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    with f:
        f.write(header)
    return path, "created"


def main(argv):
    questions = len(argv) == 2 and argv[0] == "questions"
    if not questions and (len(argv) != 3 or argv[0] != "open" or not argv[2] or "\n" in argv[2]):
        print(USAGE, file=sys.stderr)
        return 2
    project = argv[1]
    if not os.path.isabs(project) or not (questions or os.path.isdir(project)):
        print(f"runlog.py: PROJECT_DIR is not an absolute directory path: {project}", file=sys.stderr)
        return 2
    try:
        if questions:
            print(f"questionBoard: {question_board(project)}")
            return 0
        path, how = open_log(project, argv[2])
    except (BadSetting, mdtable.TableError, state.StateError, NamesTaken, OSError) as e:
        print(f"runlog.py: {e}", file=sys.stderr)
        return 2
    print(f"log: {path} {how}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
