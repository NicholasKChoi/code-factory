# Backlog

- (milestone) Backlog intake should match existing items by file and symbol (GitHub #48): BACKLOG.md had three duplicate pairs (`graph.sh list`, drive-loop `sleep 20`, `gh pr edit`); manage.md Backlog intake says only "unless ... already covers it". Recommend standalone chore, standard. Source: discovery standalone 2026-11-15, standard.
- (docs) LESSONS.md: append the lesson "A ticket that adds a script, or a prompt call to one, states the script's
  stdout line forms, every exit code and its meaning, what each caller does on each exit, and the `allow.sh`
  rule group a headless pass needs" (exact text: projects/engine/retros/retro-2026-11-16.md pattern 3).
  Evidence: ENG-051 Re-specs 5-7 and Q61, ENG-062, ENG-049 Reworks 3-4, ENG-021 Rework 1. Source: retro 2026-11-16, standard.
- (docs) LESSONS.md: append the lesson "On every pass, rework and text rework included, reread the branch's whole
  `CHANGELOG.md` `## Unreleased` entry against the whole branch diff" (exact text: projects/engine/retros/retro-2026-11-16.md
  pattern 6). Evidence: ENG-030, ENG-049, ENG-054 Rework 2; ENG-032, ENG-042 Rework 1. Source: retro 2026-11-16, standard.
- (docs) LESSONS.md: append the lesson "An acceptance test does not rest on git behavior that varies by version;
  force the condition with config or observe our own command, and assert the control first" (exact text:
  projects/engine/retros/retro-2026-11-16.md pattern 7). Evidence: ENG-005 Rework 2, ENG-050 Rework 2. Source: retro 2026-11-16, standard.
- (docs) REPO.md `## Conventions not captured in styleSources`: add the note that the plugin runs from the main
  checkout only the owner updates, so a reconcile that records a merge changing plugin dirs while the code
  repo's HEAD is not the new base tip files one "pull main" handoff (exact text: projects/engine/retros/retro-2026-11-16.md
  pattern 8). Evidence: Q8; #97 and #105-#112 merged but unloaded on 2026-11-16. Source: retro 2026-11-16, standard.
- Standalone ticket stage: write tickets that edit the same file section one after another, not in parallel (GitHub #115): `pipelines/standalone.md` `## ticket` writes every tagged item in parallel, so sibling tickets cannot see each other; eight re-spec sections on ENG-033, ENG-034, ENG-054, ENG-056. Recommend standalone chore, standard. Source: discovery standalone 2026-11-16, standard (discovery/standalone-2026-11-16-2.md).
- spec-gate and ticket: hold a high-risk ticket to tech-lead's untested-hotspot bar before it is built (GitHub #114): `agents/tech-lead.md` Untested hotspots returns NEEDS_SPEC late; spec-gate has no matching check (ENG-049 Re-spec 3, Rework 3-4; ENG-051 Re-spec 4). Recommend standalone chore, standard. Source: discovery standalone 2026-11-16, standard (discovery/standalone-2026-11-16-2.md).
- needs_spec rows: decide re-spec or spec-gate from the latest reports, and fold pending gate gaps into an owner-answer re-spec (GitHub #113): `scripts/next.sh` `last(id,"ticket") > last(id,"spec-gate")` misreads two re-specs between gates; manage.md Owner answers drops pending gate gaps (ENG-051). Recommend standalone bug, standard; may be high risk. Source: discovery standalone 2026-11-16, standard (discovery/standalone-2026-11-16-2.md).
- allow.sh has no rule for scripts that prompts call: next.sh, fold-knowledge.sh, question-bot.sh, discovery.sh, push.sh, so a headless pass may prompt on them (some, such as push.sh and question-bot.sh, may be deliberate). Evidence: tests/acceptance/test_allow_coverage.py exempt table on branch eng-065-allow-coverage-acceptance-test. Source: ENG-065 implementer.
- tests/acceptance/test_allow_coverage.py prefix check only catches `timeout <one token> bash`; `timeout -k 5 60 bash` and `FOO="a b" bash` slip through. No such call exists in prompts today. Source: ENG-065 review.
