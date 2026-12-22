#!/usr/bin/env python3
r"""Reads a drive-loop pass's live context against the loop's cap, at a checkpoint where the manager
may end the pass cleanly.
Usage: pass-context.py check <unit>
  <unit> names the checkpoint, the point right before the manager starts:
    gate             a foreground launch group of Mode `run` steps 1 to 4 (one check per group,
                     also when the group carries a Batch gate's first launch)
    batch-gate       a Batch gate's first launch, when it launches on its own
    milestone-stage  a milestone stage's agent launch (designer, planner)
    ticket-stage     a ticket-stage launch group (standalone, docs, a milestone's tickets stage)
    debug            a debug pipeline's debugger launch
    babysit          a babysitter launch in Mode `babysit` (babysit.py's launch babysitter action)
  No unit exists, by design, for a point where ending the pass is unsafe: between the agents of one
  Batch gate (simplify, suite, tech-lead, and the push, babysitting start, Auto-merge, and Rebases
  that follow), a Rebases step (each one routes a push, a babysitter FIXED, a merge, a PR of any
  milestone behind the base, or a rebase an owner answer or the user directs; the push, FIXED, and
  directed ones end in its babysitting step), between an owner question's research and its
  filing, and between an agent's return and its routing.
Inputs, from env only:
  CODE_FACTORY_DRIVE_STREAM       absolute path of the pass's `--output-format stream-json` file
  CODE_FACTORY_DRIVE_CONTEXT_CAP  the cap in tokens; 0 is off
Context is input_tokens + cache_creation_input_tokens + cache_read_input_tokens (an absent field
is 0) of the last event with `type` assistant and a null `parent_tool_use_id`; sub-agent events
and lines that are not a JSON object are skipped. With no such event the context is 0.
Stdout, one line:
  off                  either variable unset or empty, or the cap is 0 (the stream is not read)
  ok <tokens> <cap>    context below the cap
  over <tokens> <cap>  context at or above the cap
  nothing              on exit 1 or 2
Exit: 0 off or ok; 3 over; 1 the stream file is missing or unreadable (stderr names it); 2 usage
  (no argument, not `check`, no unit, an unknown unit, extra arguments, or a cap that is not a
  non-negative integer). An argument error exits 2 before the env or the stream is read.
Marker: on over, <CODE_FACTORY_DRIVE_STREAM>.cap is overwritten with "<tokens> <cap>\n". When it
  cannot be written, a stderr message follows the over line and the exit stays 3. Off and ok leave
  it alone.
"""
import json
import os
import re
import sys

UNITS = ("gate", "batch-gate", "milestone-stage", "ticket-stage", "debug", "babysit")
USAGE = "usage: pass-context.py check " + "|".join(UNITS)


def usage():
    sys.stderr.write(USAGE + "\n")
    sys.exit(2)


def count(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def context(stream):
    tokens = 0
    try:
        with open(stream, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict) or event.get("type") != "assistant":
                    continue
                if event.get("parent_tool_use_id") is not None:
                    continue
                message = event.get("message")
                usage = message.get("usage") if isinstance(message, dict) else None
                usage = usage if isinstance(usage, dict) else {}
                tokens = sum(count(usage.get(k)) for k in
                             ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    except OSError as e:
        sys.stderr.write("pass-context.py: cannot read stream %s: %s\n" % (stream, e.strerror or e))
        sys.exit(1)
    return tokens


def main(argv):
    if len(argv) != 2 or argv[0] != "check" or argv[1] not in UNITS:
        usage()
    stream = os.environ.get("CODE_FACTORY_DRIVE_STREAM", "")
    cap = os.environ.get("CODE_FACTORY_DRIVE_CONTEXT_CAP", "")
    if cap and not re.fullmatch("[0-9]+", cap):
        usage()
    if not stream or not cap or not cap.strip("0"):
        print("off")
        return 0
    cap = int(cap)
    tokens = context(stream)
    if tokens < cap:
        print("ok %d %d" % (tokens, cap))
        return 0
    print("over %d %d" % (tokens, cap), flush=True)
    try:
        with open(stream + ".cap", "w") as f:
            f.write("%d %d\n" % (tokens, cap))
    except OSError as e:
        sys.stderr.write("pass-context.py: cannot write cap marker %s.cap: %s\n" % (stream, e.strerror or e))
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
