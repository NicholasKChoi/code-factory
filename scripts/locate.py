#!/usr/bin/env python3
"""Prints the factory state directory for the git repo containing the current directory.
Resolution: $CODE_FACTORY_DIR, then "stateDir" in <repo>/.claude/code-factory.json,
then <repo>/.claude/code-factory. A legacy <repo-parent>/<repo-name>-factory state dir is still found
when it exists and the in-repo one does not; /code-factory:init offers to move it.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plugin  # noqa: E402

# Run as a child so a config that is not a JSON object ends the script with the interpreter's own
# traceback from "<string>" and exit 1, as it always has; reading it in-process would change the traceback.
READ_STATE_DIR = 'import json,sys; print(json.load(open(sys.argv[1])).get("stateDir",""))'


def configured_dir(config):
    done = subprocess.run([sys.executable, "-c", READ_STATE_DIR, config], stdout=subprocess.PIPE, text=True)
    if done.returncode:
        sys.exit(done.returncode)
    return done.stdout.rstrip("\n")


def main():
    done = subprocess.run(plugin.script_cmd("code-repo"), stdout=subprocess.PIPE, text=True)
    if done.returncode:
        return done.returncode
    repo = done.stdout.rstrip("\n")

    state = os.environ.get("CODE_FACTORY_DIR", "")
    config = os.path.join(repo, ".claude", "code-factory.json")
    if not state and os.path.isfile(config):
        state = configured_dir(config)
        if state and not state.startswith("/"):
            state = repo + "/" + state

    if not state:
        state = repo + "/.claude/code-factory"
        trimmed = repo.rstrip("/") or "/"
        legacy = (os.path.dirname(trimmed) or ".") + "/" + os.path.basename(trimmed) + "-factory"
        if not os.path.exists(state + "/.git") and os.path.exists(legacy + "/.git"):
            state = legacy
    print(state)
    return 0


if __name__ == "__main__":
    sys.exit(main())
