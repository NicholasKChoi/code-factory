# ENG-074 spec gate 1

Verdict: NEEDS_SPEC

## Gaps

1. Context, Scope, and the first acceptance criterion - the note is to say a quoted assignment value is
   not detected. That is wrong for a quoted value without a space. `PREFIX_BREAKER` at origin/main has
   the branch `\b[A-Za-z_]\w*=\S*[ \t]+\Z`, and `\S*` matches `"ab"`, so `FOO="ab" bash ...` is caught.
   Only a value containing a space (`FOO="a b" bash ...`) escapes. Context says it right ("a quoted
   value containing a space"); Scope ("holds a space or quotes") and the criterion ("quoted or spaced
   value") do not. An implementer would write a false comment. Fix: reword both to "an assignment whose
   value contains whitespace (e.g. `FOO="a b"`)", and drop "or quotes" and "quoted".
2. First acceptance criterion - "`timeout` with options or several arguments" is loose. `timeout 60 bash`
   already has two words after `timeout`, and it is the caught form. The regex catches only `timeout`
   followed by exactly one token before the interpreter. Fix: "`timeout` with options or with anything
   other than a single duration token before the interpreter (e.g. `timeout -k 5 60 bash`)".

Read checks that passed: `PREFIX_BREAKER`, `collect_calls`, and `test_flags_a_prefix_in_front_of_the_interpreter`
exist. A grep of commands, agents, pipelines, and references found no prompt call with the uncaught forms.
The ENG-073 dependency is draft, which is fine. The ticket has no open questions. Risk `low` and On merge
`none` are right for a comment-only change. The prompts contain no throwaway-work overlap, and the
CHANGELOG exclusion is reasonable.

## Notes

- The note may also say that other wrappers (`nice`, `sudo`, `time`, `command`) are not recognized
  either. Optional.
