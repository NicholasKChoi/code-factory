# ENG-157 ticket-4 (re-spec 2)

Ticket: tickets/ENG-157-drive-pass-sandbox-network-allowlist.md. Folded owner answer Q152 (option B): `--with-network` allows api.anthropic.com, api.github.com, github.com, plus the OAuth refresh and telemetry hosts, as one constant in allow.sh. Two criteria updated; Re-spec 2 section added. Task checkout edits untouched.

Gap: issue #209 gives no hostnames for the OAuth refresh host or telemetry hosts (categories only; it names api.anthropic.com, api.github.com, github.com). I did not invent them. The open question is kept (owner), narrowed to those hostnames. The implementer writes the three named hosts only.

ticket-lint: no errors; one warning (open question remains).
