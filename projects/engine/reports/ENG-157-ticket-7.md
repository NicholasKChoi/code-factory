# ENG-157 ticket 7 (re-spec 3)

File: tickets/ENG-157-drive-pass-sandbox-network-allowlist.md (Bug, scripts, risk high, LOC 90, no dependencies).

Folded in Q155 option C. Scope names the 8 hosts as one exact-name constant in allow.sh: api.anthropic.com, api.github.com, github.com, platform.claude.com, http-intake.logs.us5.datadoghq.com, browser-intake-us5-datadoghq.com, claude.ai, mcp-proxy.anthropic.com. Criterion 1 now compares the written set to that list literally (fails on a missing, extra, or altered host); criterion 2 uses the same set. Open question removed (now `none`), "does not guess" wording removed. Docs scope (init.md, guide.md) says what the flag opens, including Datadog log intake and claude.ai, and states the egress cost (every sandboxed command, Datadog intake and GitHub as data-exit routes). Risk stays high. Re-spec 3 section appended.

Spec-gate 6 gap 1 closed. Other gaps: none mechanical; the optional `noplugin` note and suffix-matching assumption were not added (research 5 says exact hostnames work either way).

Lint: clean after changing a factory-report path to prose. Diagrams: none required. Overlaps: none. Open questions: none.
