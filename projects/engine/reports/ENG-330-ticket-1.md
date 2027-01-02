# ENG-330 ticket report

File: `/home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-330-trust-rule-issue-readers.md`

Summary: "Add the write-access trust rule and route every issue reader through it". Feature, M8, component scripts, high risk, about 320 lines, no dependencies. The ticket adds `scripts/trust.py` (`Trust`, `open_trusted_issues`, and the CLI `issue` and `check`) and a public `ghapi.pages`. It routes `discovery.py` (`uncovered` and `new_issue`), `brief.py`, `start-pass.py`, the `run-pass.py` prompt line, `agents/discovery.md` and `commands/plan.md` through it, and removes `WRITERS` from `brief.py` and `start-pass.py`. The criteria cover each C1 row, a failed permission call, the cache, the CLI exit codes, each caller, and `ghapi.pages`. I also added an `allow.py` rule for `trust`, so the agents' calls are not prompted.

Diagram: one Mermaid flowchart, because the change crosses components. No other diagram.

Open questions: none.

Overlap: none with the open tickets. Outline B (`pr-comments.py`, C2) depends on this ticket and is left out here. Outlines C, D and G do not touch these files.

Type: the launch said Feature or Chore, and I wrote Feature. Discovery, brief and plan now hide issues that were visible before, so the owner sees a change.

## Decisions worth a look

- `ghstub.stub_issues` keeps its signature and trusts its issues by default. Without that, every existing discovery test would see zero issues.
- The lint warning (`review-only`, line 72) is on the criterion that `agents/discovery.md`, `commands/plan.md` and `run-pass.py` agree. Those are prompt text that no test can run, so it keeps its review-checked form. The prompt line in `run-pass.py` is also covered by a separate test criterion.
- No `docs/` or `README.md` text mentions write access, `author_association` or `WRITERS`, so no doc edit is in Scope.
- The Unverified assumptions field lists the permission endpoint answers and the `Bot` user type. The stub fakes both.

## Out-of-scope findings

- `commands/init.md` review-comment mining still reads every author. The design chose that, so I left it.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-330-trust-rule-issue-readers.md
risk: high
questions: 0
