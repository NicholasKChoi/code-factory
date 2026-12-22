# code-factory engine: Task graph

Structured rows only. Narrative lives in the ticket file.

Statuses: `draft` → `spec_ready` → `ready` → `in_progress` → `needs_review` → `reviewed` → `tested`
→ `in_review` → `awaiting_merge` → `integrated`. Side states: `needs_spec`, `rework`, `bounced`,
`blocked`, `superseded`, `discarded`.

| id | title | milestone | criteria | component | risk | dependsOn | relatesTo | branch | branchTip | status | reworkCount | pr | ticket |
|----|-------|-----------|----------|-----------|------|-----------|-----------|--------|-----------|--------|-------------|----|--------|
| ENG-258 | Lower MANAGE_LIMIT to 120000 | M6 | M6.1,M6.5 | | standard | ENG-246,ENG-247,ENG-248,ENG-249,ENG-250,ENG-251,ENG-252,ENG-253,ENG-254,ENG-255,ENG-256,ENG-257 | | | | discarded | | | tickets/ENG-258-lower-manage-limit-to-120000.md |
| ENG-264 | Model checker: modelcheck.py, fixture impl and old_scripts, CI full history | M7 | M7.6 | scripts | standard | | | | | draft | | | tickets/ENG-264-model-checker.md |
| ENG-265 | scripts/plugin.py script_cmd and every Python, bot, and hook caller through it | M7 | M7.1,M7.2 | scripts | high | | | | | draft | | | tickets/ENG-265-script-resolver.md |
| ENG-282 | checkout state machine model and model test on the live checkout.sh | M7 | M7.6 | scripts | standard | ENG-264 | | | | draft | | | tickets/ENG-282-checkout-model.md |
| ENG-266 | drive-loop plugin-updated end, per-pass guard hooks, per-call lock resolution | M7 | M7.2 | scripts | high | ENG-265 | | | | draft | | | tickets/ENG-266-drive-loop-plugin-updated.md |
| ENG-267 | Port allow.sh to allow.py with both rule forms; resolvers in migrations 001 and 005 | M7 | M7.1,M7.2,M7.3 | scripts | high | ENG-264,ENG-265,ENG-266 | | | | draft | | | tickets/ENG-267-allow-py.md |
