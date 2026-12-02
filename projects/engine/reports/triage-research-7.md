# triage-research-7

Question: how to triage the backlog item "Board items (Discord) carry the links the owner needs to act from a phone" (BACKLOG.md; manage.md:25 in the repo copy of the text).

Facts: the item edits templates/QUESTIONS.md rules, agents/research.md citation rules (currently cap permalinks at one or two lines), bot/board.py link passthrough and length cap, manager handoff items, and debugger repro items. It changes what the owner sees on every board item (new links). Per manage.md Triage rules (:443-452), a chore requires that nothing the owner sees changes; a milestone fits visible behavior however small or multi-file design. It is not a bug (nothing wrong now, a missing feature). Not docs only.

Options: A standalone bug (wrong: no defect), B chore (wrong: owner-visible output changes), C debug (cause is known), D milestone (spans 4 files plus bot cap, needs a design on cap/length), E docs (code in board.py may change), F drop (owner filed it 2026-12-01, so wanted).

Recommendation: D. No Priority (only A or B).

decided.sh backlog output: one line, about plugin scripts being stdlib-only Python; not relevant, so no Decided so far line.

## Board item

    ## Q1: Board links for phone use: plan this as a milestone?
    kind: decision
    blocks: backlog
    options: A) Standalone bug: fix as a defect | B) Standalone chore: small change, no design | C) Debug: cause unknown | D) Milestone: design first, then build | E) Docs only | F) Drop it
    recommendation: D: it changes what you see on every board item and touches the item rules, the research agent, the bot's length cap, and handoff and repro items
    research: reports/triage-research-7.md

    You decide how this backlog idea is handled; nothing else waits on it.
    The idea (yours, 2026-12-01): every Discord board item carries tappable links to what you must weigh (the PR, the preview deploy, each doc, design, ticket, or report), so you can act without opening the repo.
    - Today the research agent may link only one or two code lines, because links eat the board's message length limit.
    - Bot link passthrough and the length limit would need checking.
    - It is not a defect and the cause is known, so debug and bug do not fit.
