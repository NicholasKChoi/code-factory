#!/usr/bin/env python3
"""Decides a Batch gate's risk-keyed steps (commands/manage.md Batch gate) from its members' risks.
Usage: batch-risk.py <branch> <low|standard|high> [<branch> <risk> ...]
  One pair per batch member, bottom-up. Members only: a base-only branch is never passed.
Output, exit 0, in this order:
  risk: <low|standard|high>     the batch risk, the highest risk among the members
  tech-lead: <sonnet|opus>      sonnet for a low or standard batch, opus for a high one; the table's
                                model only, before any REPO.md `models` override
  simplify: <run|none>          run when any member is high, else none
  member: <branch> <trim|skip>  one per member, in input order: trim for a high member, skip for
                                every other
A risk word other than exactly `low`, `standard`, or `high` counts as `high` for that member, with
one warning line on stderr naming the branch and the word; the exit is still 0.
Exits: 0 decided; 2 usage (no arguments or an odd argument count), with nothing on stdout.
Reads no file and calls nothing.
"""
import sys

RANKS = {"low": 0, "standard": 1, "high": 2}
BATCH = (("low", "sonnet", "none"), ("standard", "sonnet", "none"), ("high", "opus", "run"))


def main(argv):
    if not argv or len(argv) % 2:
        print("usage: batch-risk.py <branch> <low|standard|high> [<branch> <risk> ...]", file=sys.stderr)
        return 2
    batch = 0
    members = []
    for branch, word in zip(argv[0::2], argv[1::2]):
        if word not in RANKS:
            print(f"batch-risk.py: unknown risk '{word}' for {branch}; counted as high", file=sys.stderr)
        rank = RANKS.get(word, RANKS["high"])
        batch = max(batch, rank)
        members.append(f"member: {branch} {'trim' if rank == RANKS['high'] else 'skip'}")
    risk, model, simplify = BATCH[batch]
    print("\n".join([f"risk: {risk}", f"tech-lead: {model}", f"simplify: {simplify}", *members]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
