#!/usr/bin/env python3
"""A toy script for the model checker's own tests: a flag file `toy-flag` in the working directory."""
import os
import sys

me = os.path.basename(sys.argv[0])
cmd = sys.argv[1] if len(sys.argv) > 1 else ""
flag = os.path.exists("toy-flag")
if cmd == "set":
    if flag:
        print("already set")
    else:
        open("toy-flag", "w").write("on\n")
        print("set " + os.environ.get("TOY_WORD", "?"))
elif cmd == "clear":
    if flag:
        os.remove("toy-flag")
    else:
        print("toy: nothing to clear", file=sys.stderr)
        sys.exit(1)
elif cmd == "show":
    print("flag: on" if flag else "flag: off")
    print("script: " + me)
elif cmd == "put":
    line = sys.stdin.readline().rstrip("\n")
    open("toy-flag", "w").write(line + "\n")
    print("put " + line)
else:
    print(f"usage: {me} (set|clear|show|put)", file=sys.stderr)
    sys.exit(2)
