# ENG-327 spec gate

Read at `origin/main` 0199545. `ticket-lint.py --graph --spec` exits 0 with no output. No scratch checkout was made and no test was run; behavior at the base was judged by reading.

The re-spec closes the earlier gap (unrecognized forms are now rejected). The named files, test constants, and `run-pass.py` handling match the code. `ticket-deps.py` and the `critical-path` rule are the only callers of `read_critical_paths`. The `docs/guide.md` follow-up is ENG-328, which depends on this ticket. One case is still left to be read silently.

## Notes

- A column-0 line that is neither a comment, a `- ` entry, nor a key (a path typed flush left without its dash) still ends a block list at that point under today's rule. Rejecting it too would fit "never skipped or partly read".
- Scope ignores "continuation lines" of other keys but rejects a `- ` line that gives no path. A `why:` value continued on a line starting `- ` falls under both. No current REPO.md form in `templates/REPO.md` does this.

## Spec gaps

- Scope, `read_critical_paths` "Key line" / "Everything else is rejected" - no statement covers indented entry lines under a key line that already holds a value (`[]`, an empty quoted string, or a one-line list), for example `hubFiles: []` with `- docs/guide.md` uncommented below it from the template - the rejected forms are listed only for "the key line" and "the block" (which follows a bare key), and today's code returns at `[]` without reading further, so an implementer would keep that early return and the entries would be dropped silently, or a one-line list would be partly read - add to Scope's rejected forms any line that is indented or a `- ` entry, and is not blank or a comment, following a key line that holds a value, for all three value forms; criterion 4's table then covers it as a rejected form Scope lists. [mechanical]

## Verdict
verdict: NEEDS_SPEC
gaps: 1 owner=0 mechanical=1
