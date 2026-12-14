#!/usr/bin/env bash
# Runs scripts/next.py with this script's arguments and passes its stdout, stderr, and exit code
# through. next.py's docstring holds the usage and the full contract.
exec python3 "$(dirname "${BASH_SOURCE[0]}")/next.py" "$@"
