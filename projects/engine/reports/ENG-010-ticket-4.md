# ENG-010 ticket 4 (re-spec 3)

File: tickets/ENG-010-shellcheck-in-lint.md. Gate wording fix only; `-S warning` unchanged.

- Context: gate catches unguarded `cd` (SC2164) and masked return values (SC2155); notes SC2086 is note severity and not flagged.
- Scope: quoting language dropped (now `cd` guards, declare/assign splits, other warning-level findings).
- Criterion 2: unguarded `cd` case only. Criterion 3: "absent" means a PATH excluding /usr/bin/shellcheck (e.g. `env PATH=<dir>`). Criterion 5 aligned.
- Re-spec 3 section appended; changed criteria tagged. ticket-lint.py passes.
- No open questions, no diagrams, no overlap.
