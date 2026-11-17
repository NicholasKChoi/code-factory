# ENG-074 spec gate 2

Verdict: READY

## Gap closure

1. Assignment wording: Context, Scope, and criterion 1 now say "an assignment whose value contains whitespace (e.g. `FOO="a b" bash`)". Closed. Checked against `PREFIX_BREAKER` at origin/main: the `VAR=\S*` branch catches `FOO="ab" bash` and misses `FOO="a b" bash`.
2. `timeout` wording: now "options or anything other than a single duration token (e.g. `timeout -k 5 60 bash`)". Closed. The regex `timeout[ \t]+\S+[ \t]+\Z` catches exactly one token and misses `timeout -k 5 60 bash`.

## New checks

No new gaps. Re-checked: `PREFIX_BREAKER` is at line 14 at origin/main. ENG-073 does not touch it. Risk low, On merge none, Invariants none, Unverified assumptions none, and no open questions all hold. The comment-only criteria are testable: the diff shows no executable line changed and the suite passes unchanged.

## Notes

- Criterion 1 still carries a "(respec 1)" tag. It is harmless in a ticket file.
- Optional: the note could also say that other wrappers (`nice`, `sudo`, `time`) are not recognized.
