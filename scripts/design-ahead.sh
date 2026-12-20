#!/usr/bin/env bash
# Runs scripts/design-ahead.py with this script's arguments and passes its stdout, stderr, and exit
# code through. design-ahead.py's docstring holds the usage and the full contract.
exec python3 "$(dirname "${BASH_SOURCE[0]}")/design-ahead.py" "$@"
