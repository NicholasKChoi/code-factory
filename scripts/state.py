"""Reads the graph table, checkpoint.json, and run logs of a project, and writes the checkpoint. Stdlib
only. Imported by scripts, never run as a command; a caller puts this directory on sys.path first.

graph(project) -> (cols, rows)
  Reads <project>/TASK-GRAPH.md through mdtable.rows(strict=True), naming the file in an error. cols is
  the header of the first table whose first cell is `id`. rows are dicts keyed by column, one per row
  with a non-empty id, from every table whose header equals cols (same columns, same order); rows of an
  `id` table with another header are dropped. A missing file gives ([], []). A row whose cell count
  differs from its header, in any table with an `id` column, raises mdtable.TableError.

deps(row) -> [id]
  The row's dependsOn split on commas and whitespace, empty cells dropped; [] without that column.

checkpoint(project) -> dict
  <project>/checkpoint.json; a missing file reads as {"openPRs": {}}. Malformed JSON raises StateError;
  JSON that is not an object raises NotAnObject (a StateError). Any other OSError propagates.

recorded_head(cp, pr) -> str or None
  openPRs.<pr>.headSha when it is a string matching declines.HEX, else None (also for a wrong-typed
  openPRs or entry).

update_checkpoint(project, fn)
  Reads like checkpoint, applies fn(dict) in place, then replaces checkpoint.json with the result
  through a uniquely named temp file in the same directory and os.replace, keeping the file's mode
  (0o644 for a new file). Nothing is written when the read or fn raises; a failed write removes its
  temp file; a temp left by a crashed write is never reused.

run_logs(project) -> [path]
  <project>/reports/run-*.md sorted by name; [] when there are none.

StateError(ValueError): a state file that cannot be read as it should be.
"""
import glob
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import declines  # noqa: E402
import mdtable  # noqa: E402


class StateError(ValueError):
    pass


class NotAnObject(StateError):
    pass


def graph(project):
    path = os.path.join(project, "TASK-GRAPH.md")
    try:
        with open(path) as f:
            text = f.read()
    except FileNotFoundError:
        return [], []
    cols = next((h for h, _ in mdtable.tables(text) if h and h[0] == "id"), [])
    rows = [r for r in mdtable.rows(text, {"id"}, where=path) if r["id"] and list(r) == cols]
    return cols, rows


def deps(row):
    return [d for d in re.split(r"[\s,]+", row.get("dependsOn", "")) if d]


def checkpoint(project):
    path = os.path.join(project, "checkpoint.json")
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        return {"openPRs": {}}
    except ValueError as e:
        raise StateError("checkpoint.json: %s" % e) from e
    if not isinstance(data, dict):
        raise NotAnObject("checkpoint.json is not a JSON object")
    return data


def recorded_head(cp, pr):
    prs = cp.get("openPRs")
    entry = prs.get(pr) if isinstance(prs, dict) else None
    sha = entry.get("headSha") if isinstance(entry, dict) else None
    return sha if isinstance(sha, str) and declines.HEX.fullmatch(sha) else None


def update_checkpoint(project, fn):
    path = os.path.join(project, "checkpoint.json")
    data = checkpoint(project)
    fn(data)
    fd, tmp = tempfile.mkstemp(dir=project, prefix=".checkpoint-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def run_logs(project):
    return sorted(glob.glob(os.path.join(project, "reports", "run-*.md")))
