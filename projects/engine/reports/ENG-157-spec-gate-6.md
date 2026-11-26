# ENG-157 spec gate 6

Verdict: NEEDS_SPEC

Lint: no errors; one warning (Open questions is not none). On this ticket the warning is a real gap, not an edge case.

## Gaps

1. Open questions / Decisions / Testable criteria - `owner` - The host set is undefined, and Q155 is still open.
   - Scope (respec 2) says `--with-network` adds `api.anthropic.com`, `api.github.com`, `github.com`, "plus the OAuth token refresh host and the telemetry/feature-flag hosts". It names none of the last two.
   - The Open question says "the implementer writes the three named hosts and does not guess the others". That contradicts the Scope sentence that the flag adds the OAuth and telemetry hosts.
   - Criteria 1 and 2 say "every host of the Scope host set", so the expected value cannot be checked. An implementer must either ship 3 hosts (an unstated departure from Scope and Q152) or guess.
   - The host list sets how far every sandboxed command in the repo (or every repo, with `--user`) can reach, so it is a main-path risk decision.
   - Q155 (QUESTIONS.md, still unanswered) offers three options:
     - A: `platform.claude.com` only.
     - B: A plus the two Datadog hosts `http-intake.logs.us5.datadoghq.com` and `browser-intake-us5-datadoghq.com`.
     - C: B plus `claude.ai` and `mcp-proxy.anthropic.com`.
   - Its recommendation is A. Research 5 found a denied telemetry host does not fail a pass.
   - The ticket does not handle Q155 without guessing. It does not wait on the answer, and it names no hosts.
   - Proposed fix: hold the ticket until Q155 is answered. Then:
     - List the exact hosts in Scope as the one constant.
     - Make criteria 1 and 2 state that the written set equals that list.
     - Delete the Open question.
     - Drop the "implementer does not guess" sentence.
     - Update the 85 LOC estimate and the "Re-spec" note if the count changes.
   - Alternative, if the owner wants progress before answering: re-spec to the three named hosts, with the OAuth and telemetry hosts moved to Out of scope and a follow-up ticket. That drops `platform.claude.com`, so a drive that outlives its login token still fails. Say so in the ticket.

## Checks done

- Re-checked only what respec 2 changed (the host set). The rest was verified in gate 3 and not touched since. Scope groups, criteria 3 to 11, docs list, and the Unverified assumptions are unchanged from the READY verdict.
- Unverified assumptions: once hosts are named, the listed assumption (the allowlist is honored by the proxy) covers all of them. Research 5 notes that suffix versus exact matching of entries is unknown. Add it only if a chosen host depends on it.
- Item 16 (high risk): hotspots from gate 3 still hold. These are the stop on the first proxy-refused pass and the `--user` settings rewrite. Both have failing-test criteria. A new hotspot comes with the host set: it widens egress for every sandboxed command, and a revert of the settings file does not undo what an already-running session has sent. A test that pins the written set to the owner-approved list covers it, once the list is named.

## Notes

- `docs/guide.md` and `commands/init.md` should name the hosts, or at least that the flag opens GitHub (and any log host the owner picks) to all sandboxed commands, since that is the cost Q155 flags.
- Gate 3's optional note still stands: assert `noplugin` keeps the pass-failed line when its stream also holds the proxy text.
