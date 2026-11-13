---
description: Deprecated - use /code-factory:manage <slug>, which starts a new project for a slug with no project yet.
argument-hint: "<slug>"
---

`/code-factory:new-project` is replaced by `/code-factory:manage <slug>`: a slug with no project dir
starts the milestone pipeline's stage `project`. Tell the user this in one line, then follow
`${CLAUDE_PLUGIN_ROOT}/commands/manage.md` with arguments `$ARGUMENTS`. This alias goes away in the
next release.
