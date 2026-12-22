#!/usr/bin/env bash
# Plans a manager pass's auto-upgrade: which pending migrations may run with no owner present, and
# whether another project's manager on the same code repo holds a live lock. Runs no migration.
# Usage: upgrade-plan.sh <FACTORY_DIR> <PROJECT_DIR>
# Pending migrations, their order, and their kinds come from state-version.py on <FACTORY_DIR>.
# Prints one line per migration that may run, in order, as state-version.py does
# (`<file> required|optional`), up to the first whose first five lines contain `unattended: no`; that
# one is printed as `stop <file>` and nothing after it is. A missing `unattended:` line counts as yes.
# The `current`/`target` line is not printed.
# Repo guard, checked before any migration is listed: a live lock (lock.py status) whose `repo` equals
# <PROJECT_DIR>'s code repo (code-repo.py, as lock.py acquire resolves it) and whose `project` is not
# <PROJECT_DIR>'s realpath, or that is a design-lane lock (`"lane"` set; lock.py --lane) of any
# project, <PROJECT_DIR>'s included, since a design-ahead session writes state too. Each such holder is printed as `held <project> mode <mode> phase <phase>`.
# Exit 0: the plan (nothing printed when nothing is pending; the guard is then not checked).
# Exit 2: usage error, no REPO.md in <FACTORY_DIR>, or a failed state-version.py, code-repo.py, or
#         lock.py status; a message on stderr and no migration listed.
# Exit 4: the repo guard tripped; the holders are printed and no migration is listed.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: upgrade-plan.sh <FACTORY_DIR> <PROJECT_DIR>" >&2
  exit 2
fi
factory=$1 project=$2
scripts=$(dirname "${BASH_SOURCE[0]}")

code=0
versions=$(python3 "$scripts/state-version.py" "$factory") || code=$?
case $code in
  0) exit 0 ;;
  1) ;;
  *) echo "upgrade-plan.sh: state-version.py exited $code: $versions" >&2; exit 2 ;;
esac

if ! repo=$(python3 "$scripts/code-repo.py" "$project"); then
  echo "upgrade-plan.sh: cannot resolve the code repo of $project" >&2
  exit 2
fi
if ! locks=$(python3 "$scripts/lock.py" status); then
  echo "upgrade-plan.sh: lock.py status failed; the repo guard cannot be checked" >&2
  exit 2
fi
code=0
python3 - "$repo" "$project" "$locks" <<'PY' || code=$?
import json, os, sys
repo, project, locks = sys.argv[1], os.path.realpath(sys.argv[2]), sys.argv[3]
held = False
for line in locks.splitlines():
    try:
        lock = json.loads(line)
    except ValueError:
        print("upgrade-plan.sh: unreadable lock.py status line: %s" % line, file=sys.stderr)
        sys.exit(2)
    if lock.get("repo") == repo and (lock.get("project") != project or lock.get("lane")):
        print("held %s mode %s phase %s" % (lock.get("project"), lock.get("mode"), lock.get("phase")))
        held = True
sys.exit(4 if held else 0)
PY
(( code == 0 )) || exit "$code"

while IFS= read -r line; do
  [[ $line == "current "* ]] && continue
  file=${line% *}
  if [[ $(head -5 "$file") == *'unattended: no'* ]]; then
    echo "stop $file"
    break
  fi
  echo "$line"
done <<< "$versions"
