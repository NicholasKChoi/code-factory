#!/usr/bin/env python3
"""Runs the acceptance tests locally, one unittest process per test module, several at once.
Usage: test-parallel.py [-j <jobs>] [<module> ...]
  -j      how many modules run at once; default: the CPU count (nproc).
  module  a test module name as ci-shard.py prints it (test_lock, not test_lock.py); default: every
          tests/acceptance/test_*.py, largest file first, so the long modules start early.
Runs each module as CI does (`PYTHONPATH=tests/acceptance python3 -m unittest <module>` from the repo
root, scripts/ci-shard.py and .github/workflows/ci.yml), with its output in a log of its own.
Output: one line per module as it ends, `ok <module> <seconds>s` or `FAIL <module> <seconds>s`; then,
for each failed module, its whole log between `=== <module> ===` lines; then
`<passed>/<total> modules passed in <seconds>s`.
Exits: 0 every module passed; 1 any module failed; 2 usage error. Logs are removed on exit.
"""
import concurrent.futures
import fnmatch
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

USAGE = "usage: test-parallel.py [-j <jobs>] [<module> ...]"
NAME = "test-parallel.py"


def die(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def cpu_count():
    try:
        return len(os.sched_getaffinity(0))
    except AttributeError:
        return os.cpu_count() or 1


def parse(argv):
    """(jobs, modules). Option parsing stops at the first argument that is not an option."""
    jobs = str(cpu_count())
    n = 0
    while n < len(argv) and argv[n].startswith("-") and argv[n] != "-":
        arg = argv[n]
        n += 1
        if arg == "--":
            break
        if arg[1] != "j":
            die(USAGE)
        if len(arg) > 2:
            jobs = arg[2:]
        elif n < len(argv):
            jobs = argv[n]
            n += 1
        else:
            die(USAGE)
    if not re.fullmatch(r"[1-9][0-9]*", jobs):
        die(f"{NAME}: -j needs a positive integer, got '{jobs}'")
    return int(jobs), argv[n:]


def default_modules(acceptance):
    names = [name for name in os.listdir(acceptance) if fnmatch.fnmatchcase(name, "test_*.py")]
    if not names:
        print("ls: cannot access 'test_*.py': No such file or directory", file=sys.stderr)
    names.sort(key=lambda name: (-os.stat(os.path.join(acceptance, name)).st_size, name))
    return [name[:-3] for name in names]


def run_module(root, logs, module):
    """True when `python3 -m unittest <module>` passes; its stdout and stderr go to `<logs>/<module>.log`."""
    env = dict(os.environ, PYTHONPATH="tests/acceptance")
    with open(os.path.join(logs, module + ".log"), "wb") as log:
        try:
            return subprocess.run(["python3", "-m", "unittest", module], cwd=root, env=env, stdout=log,
                                  stderr=subprocess.STDOUT).returncode == 0
        except OSError:
            return False


def main(argv):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    acceptance = os.path.join(root, "tests", "acceptance")
    jobs, modules = parse(argv)
    if not modules:
        modules = default_modules(acceptance)
    for module in modules:
        if not os.path.isfile(os.path.join(acceptance, module + ".py")):
            die(f"{NAME}: no module tests/acceptance/{module}.py")

    logs = tempfile.mkdtemp(prefix="cf-test-parallel.", dir=os.environ.get("TMPDIR") or "/tmp")
    try:
        failed = set()
        printing = threading.Lock()

        def run_one(module):
            start = time.monotonic()
            passed = run_module(root, logs, module)
            with printing:
                if not passed:
                    failed.add(module)
                print(f"{'ok' if passed else 'FAIL'} {module} {int(time.monotonic() - start)}s", flush=True)

        start = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(jobs, len(modules)))) as pool:
            list(pool.map(run_one, modules))

        count = 0
        for module in modules:
            if module in failed:
                count += 1
                with open(os.path.join(logs, module + ".log"), errors="replace") as log:
                    print(f"=== {module} ===\n{log.read()}=== {module} ===")
        print(f"{len(modules) - count}/{len(modules)} modules passed in {int(time.monotonic() - start)}s")
        return 1 if count else 0
    finally:
        shutil.rmtree(logs, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
