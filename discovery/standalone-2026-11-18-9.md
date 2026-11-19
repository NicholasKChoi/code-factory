# Discovery: standalone, 2026-11-18 (run 9)

Window: 1d2460b..cfb8965 (origin/main). Last marks: alerts=none, ci=44239219245, issue=133.

## Checked
- CI: last 30 base-branch runs, all success. No item.
- Issues: `discovery.sh uncovered` printed 150, 151, 152, 153 (exit 0). All read; all real, none duplicate.
- Dependabot: 403, alerts disabled for the repo. Skipped. No outdated check (no package manifest dependencies of note).
- New debt: no TODO/FIXME/HACK/XXX added since last SHA.
- Lint drift: skipped (no scratch checkout made; CI lint passes on every base run, so no drift).

## Items

1. GitHub issue #151: checks-evidence.sh exits 3 when babysit is false instead of watching CI. Pipeline: standalone bug, Priority medium, confidence high.
   Evidence: scripts/checks-evidence.sh lines 50-52 (`if [[ $babysit == false ]]; then ... exit 3`) and header line 16; issue cites two PRs that never auto-merged. Code matches the issue plainly.
2. GitHub issue #152: next.sh misses tagged backlog items lacking the "- " bullet. Pipeline: standalone bug, Priority medium, confidence high.
   Evidence: scripts/next.sh line 157 `re.findall(r"(?m)^- \(([^)]*)\)", ...)` requires the bullet; issue shows items invisible for 15 h and 24 h.
3. GitHub issue #150: keep spec-gate for standard tickets (follow-up to cfb8965). Pipeline: standalone chore, Priority medium, confidence standard.
   Evidence: commands/manage.md line 597 and 605 limit spec-gate to `high`; issue gives retro data (8 of 14 standard tickets bounced). Reverses a deliberate recent owner change, so owner judgment remains.
4. GitHub issue #153: drive-loop runs with only the code-factory plugin, no MCP servers, and caps pass context. Pipeline: milestone, Priority medium, confidence standard.
   Evidence: issue measurements (74-83k start tokens, passes to 284k, two errored passes costing $25-28); needs CLI flag research and a design. Owner memory says drive-loop is off, so want is uncertain.

## Watermarks
ci=44406094448, issue=153, alerts=none
