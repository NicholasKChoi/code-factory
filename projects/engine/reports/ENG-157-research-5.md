# ENG-157 research 5: OAuth and telemetry hosts for `allow.sh --with-network`

Depth: high. Claude Code 2.1.332 installed.

## Question

Which exact hostnames does `allow.sh --with-network` add, beyond `api.anthropic.com`, `api.github.com`,
`github.com`, for (1) OAuth token refresh and (2) telemetry / error reporting?

What changes with the answer: the one host constant in `scripts/allow.sh` (ticket Scope, respec 2), and how
wide the sandbox egress becomes for every sandboxed Bash command in the repo (or every repo, with `--user`),
since `sandbox.network.allowedDomains` is not scoped to `claude -p` children.

## Facts

1. OAuth token refresh host is `platform.claude.com`. The official network-access table: "`platform.claude.com`:
   Anthropic Console account authentication. OAuth token exchange, refresh, and revocation also go to this host
   for claude.ai accounts" (https://code.claude.com/docs/en/network-config, "Network access requirements").
   Second source: the installed binary holds `TOKEN_URL:"https://platform.claude.com/v1/oauth/token"` and a
   `${TOKEN_URL}/revoke` path (grep of `/home/choin/.local/share/claude/versions/2.1.332`). `claude.ai` is listed
   for "claude.ai account authentication" (the browser sign-in), not for refresh; a headless pass never signs in.
2. Telemetry hosts, same table: `http-intake.logs.us5.datadoghq.com` ("Operational telemetry events ...
   Optional") and `browser-intake-us5-datadoghq.com` ("Operational error reports, sent when ... a server-side
   rollout gate enables them. Optional"). The doc also says feature-flag fetches and telemetry event logging
   go to `api.anthropic.com`, which is already in the set. Second source: both hosts are string constants in
   the binary (`var p="https://browser-intake-us5-datadoghq.com/api/v2/logs"` in the error-tracking chunk;
   `http-intake.logs.us5.datadoghq.com/api/v2/logs`). Statsig and Sentry: `*.sentry.io` /
   `o1158394.ingest.us.sentry.io` appear only in a host-constant table next to desktop-app hosts
   (`assets.claude.ai`, spellcheck, Microsoft/Google login), and the current doc does not list them; a
   third-party guide notes `statsig.anthropic.com` was dropped from the official list
   (https://hidekazu-konishi.com/entry/claude_code_and_desktop_corporate_proxy_guide.html).
3. Experiment (scratchpad CONNECT proxy that allows only `api.anthropic.com` and answers 403 to every other
   host, `claude -p "Reply with the single word ok." --output-format json --max-turns 1` through it, from this
   machine's normal login): exit 0, `is_error: false`, `subtype: success`, result `ok`. Proxy log:
   9 ALLOW `api.anthropic.com:443`; DENY `http-intake.logs.us5.datadoghq.com:443` (1), `mcp-proxy.anthropic.com:443`
   (15, claude.ai connectors), `mcp.vercel.com:443` (1, a user plugin's MCP), `registry.npmjs.org:443` (1).
   So a denied telemetry host does not fail a pass; it only drops events. `platform.claude.com` was not
   contacted because the token was fresh (refresh not exercised). The denied MCP connections log
   `ERR_PROXY_TUNNEL` in the debug file only, not in the result event, so they do not trip ENG-157's
   proxy-refusal stop.
4. Issue #209 itself scopes telemetry hosts conditionally: "any telemetry/feature-flag hosts `claude -p`
   contacts at startup, if a denied one makes the pass fail rather than just log" (gh issue view 209). Fact 3
   says that condition is not met.
5. Egress width: the allowlist applies to all sandboxed commands, not just pass children. `datadoghq.com`
   US5 log intake accepts logs for any Datadog account that presents its own API key (general Datadog intake
   behavior; not verified here against Datadog docs), so allowing it opens a channel a prompt-injected
   sandboxed command could post data out through. `platform.claude.com` is Anthropic's own auth host.
   (GitHub hosts already widen egress; the owner accepted that in Q152.)

No PROJECT.md decision or INVARIANTS.md entry constrains the host set (grep for sandbox/network/telemetry:
no hits).

## Options

- A) OAuth host only: add `platform.claude.com` (4 hosts total) - refresh works for long drives; no telemetry
  host - Datadog telemetry from passes is dropped (no pass failure, per experiment) - partially departs from
  the Q152 wording "telemetry hosts", but meets issue #209's own condition for them.
- B) Documented list: `platform.claude.com`, `http-intake.logs.us5.datadoghq.com`,
  `browser-intake-us5-datadoghq.com` (6 hosts) - matches Q152 literally and the official table; Anthropic
  gets pass telemetry - opens a generic third-party log intake to every sandboxed command; hosts may change
  with Claude Code releases (the table already moved off Statsig/Sentry) - no conflict.
- C) B plus `claude.ai` and `mcp-proxy.anthropic.com` (8 hosts) - also covers sign-in and claude.ai
  connectors in passes - neither is needed for a headless pass (sign-in is interactive; the pass succeeded
  with connectors denied); widest egress - extends past the ticket's "OAuth and telemetry" scope.

(Out of the ticket's scope, noted only: the drive loop could set `DISABLE_TELEMETRY=1` or
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` for passes, which stops the telemetry attempts entirely.)

## Recommendation

A. A denied telemetry host does not fail a pass (experiment), which is the condition issue #209 set for
including them, and leaving Datadog's shared log intake out keeps a data-exit route closed for every
sandboxed command; `platform.claude.com` is the one host the docs and the binary both name for refresh.

## Unknowns

- Whether a pass with an expired token actually fails when `platform.claude.com` is denied was not
  exercised (would need an expired credential; not done, to avoid touching the owner's login). It follows
  from the doc and the token URL in the binary, but it is unverified by run.
- Whether the sandbox proxy matches entries exactly or by suffix (for example if `claude.com` would cover
  `platform.claude.com`) was not checked; the recommendation lists the exact host, which works either way.
- Datadog intake accepting foreign API keys: general knowledge, not verified against Datadog docs here.
- The experiment used a stand-in proxy, not the real bubblewrap sandbox (this session's Bash had no proxy
  env); the host list a pass contacts does not depend on which proxy refuses it.

## Sources

- https://code.claude.com/docs/en/network-config (Network access requirements table)
- https://hidekazu-konishi.com/entry/claude_code_and_desktop_corporate_proxy_guide.html (Statsig/Sentry no longer listed)
- https://github.com/NicholasKChoi/code-factory/issues/209 (Hosts to cover)
- `/home/choin/.local/share/claude/versions/2.1.332` (strings: TOKEN_URL, Datadog intake constants, SENTRY_INGEST_HOST table)
- `tickets/ENG-157-drive-pass-sandbox-network-allowlist.md` Scope (respec 2) and Open questions
- Experiment files: `/tmp/claude-1000/-home-choin-git-code-factory/fa468975-5bf8-48ff-bd00-e38d5aa48adc/scratchpad/proxy.py`,
  `run.sh`, `proxy-minimal.log`, `out-minimal.json`, `debug-minimal.txt` (scratch; may be cleared)

## Board item

    ## Q<n>: Which sign-in and telemetry hosts may sandboxed commands reach for drive passes?
    kind: decision
    blocks: ENG-157
    options: A) Sign-in refresh host only: platform.claude.com; telemetry dropped, nothing fails | B) Also Anthropic's 2 Datadog telemetry hosts: Anthropic gets pass telemetry, wider egress | C) Also claude.ai and connector proxy: 8 hosts, neither needed by a pass
    recommendation: A: a pass with telemetry blocked still succeeded, and it keeps a shared log service closed
    research: reports/ENG-157-research-5.md

    You set how far sandboxed commands may reach out (a risk call); the drive-from-a-sandbox fix waits on it. You
    chose sign-in, GitHub and telemetry hosts; the issue named no hostnames, so these are from Claude Code's docs.
    - Sign-in: login refresh goes to platform.claude.com (docs and the installed CLI agree). Without it a drive
      that outlives its login token fails.
    - Telemetry: http-intake.logs.us5.datadoghq.com and browser-intake-us5-datadoghq.com, both marked optional.
      Test run with only the model API open: answered ok, the telemetry call was refused, no error.
    - The list applies to every sandboxed command in the repo, not just passes. The Datadog hosts take logs for
      any Datadog account, so they open a way to send data out. GitHub (already chosen) does too.
