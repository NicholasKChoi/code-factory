# ENG-012 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-012-babysitter-no-git-add-all.md (lint clean)

Summary: Bug, component agents, Milestone none, Priority low, Risk low, about 3 lines plus a CHANGELOG line, no dependencies. Grep at origin/main of `git add`, `commit -a`, `commit -am` over agents, commands, pipelines, references, scripts, templates, hook, bot found one occurrence: `agents/babysitter.md` Mechanical fix, `git add -A && git commit ... && git push origin HEAD:<head>`. The ticket scopes the fix to that line: `git add -u` for tracked autofixes, explicit paths for newly generated files, and the existing "stop if git status shows something unintended" rule must stay reachable before the commit. Criteria: staging rule, a doc-wording search over agents/commands/pipelines/references for `git add -A|.|--all` (matches today), the escalation rule kept, the CHANGELOG line.

Diagrams: none (single component). Open questions: none. Overlap with existing tickets: none.
