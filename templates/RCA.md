# <ID> root cause: <symptom, one line>

- **Status**: investigating | waiting <Q-ids> | confirmed | escalated
- **Passes**: <n> of 6; board round trips <n> of 3
- **Debug branch**: <`debug/<id>` and its preview URL, or none>
- **Ticket**: <tickets/<id>-<slug>.md once written, or none>

<!-- The debug loop's state (manage.md Mode: debug). The debugger reads this file at the start of
     every pass and rewrites it at the end; nothing about the bug lives anywhere else. Owner
     attachments the bot saved are cited by path (reports/attachments/...). Never paste a secret,
     token, cookie, or user record here or into a diagnostic log line. -->

## Symptom

<What the owner or a log saw: the request, the response or error verbatim, where and when, how often.>

## Evidence

- <log line, test output, or attachment path; where it came from>

## Hypotheses

1. <the most likely cause first> - <what would confirm or rule it out> - <cheapest next step>

## Ruled out

- <hypothesis> - <the evidence that ruled it out>

## Cause

<`file:symbol`, and why it produces the symptom. Empty until a step confirmed it: a failing test,
a diagnostic log line, or the owner's repro.>

## Why it escaped

<The gate that should have caught it and why it did not: the assumption the tests faked, the review
focus that missed it. Retro reads this line.>

## Fix direction

<Where the fix belongs (the cause, not the symptom), other places with the same defect, and the test
that must fail before the fix and pass after.>

## Owner repro steps

<Steps only the owner can take (signed-in preview, production data, a device), each with what to
send back. Empty when none are needed.>

## Pass log

<!-- One line per pass, appended: `<n> <YYYY-MM-DD> <step taken> -> <result>`. -->
