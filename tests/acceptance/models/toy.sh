#!/usr/bin/env bash
# A toy script for the model checker's own tests: a flag file `toy-flag` in the working directory.
me=$(basename "$0")
case "${1:-}" in
  set)
    if [ -e toy-flag ]; then echo "already set"; else echo on > toy-flag; echo "set ${TOY_WORD:-?}"; fi ;;
  clear)
    if [ -e toy-flag ]; then rm toy-flag; else echo "toy: nothing to clear" >&2; exit 1; fi ;;
  show)
    if [ -e toy-flag ]; then echo "flag: on"; else echo "flag: off"; fi
    echo "script: $me" ;;
  put)
    read -r line
    echo "$line" > toy-flag
    echo "put $line" ;;
  *)
    echo "usage: $me (set|clear|show|put)" >&2
    exit 2 ;;
esac
