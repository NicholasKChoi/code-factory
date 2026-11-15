# Simplify: ENG-002 (batch-ENG-002-ENG-002-simplify-1)

Verdict: no change. Tip stays e408d1a.

Read common.md, CLAUDE.md, and LESSONS.md (empty). The three test files (test_lock, test_graph, test_discovery) already use tables with subTest, shared helpers, and meaningful precondition assertions. The one near-duplicate in test_discovery (the "7" step repeated in the not-early test) is a deliberate precondition. Nothing worth trimming.

Tests: bot/tests OK (skipped=18); acceptance test_lock, test_graph (1 expected failure, documents a known `graph.sh list` bug), test_discovery all OK.

Out of scope: `graph.sh list` with no columns fails "unknown column: " (already pinned by the expectedFailure test).
