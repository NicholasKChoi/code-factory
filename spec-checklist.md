# Spec-review checklist

The review gate holds every diff to this list in addition to INVARIANTS.md. Group by area; each
item is something a reviewer can confirm or refute from the diff. An area or item with a `Paths:`
line applies only to diffs touching those globs.

## Contracts

- [ ] Field, API, and metric names match the Key surfaces section of CONTEXT.md exactly.

## Scope

- [ ] Nothing listed under Out of scope in CONTEXT.md or the project's PROJECT.md is implemented.
- [ ] No open question from PROJECT.md is answered with an invented constant.

## Naming

- [ ] Names state intent, not the one mode that is true today. No dead or aspirational enum values.

## Engine invariants

- [ ] For each rule the diff adds or changes, every other statement of it in agents/, commands/,
      pipelines/, and references/ agrees. Paths: agents/**, commands/**, pipelines/**, references/**
- [ ] A changed REPO.md field, state file format, or state dir layout has a migration and a
      stateVersion bump. Paths: templates/**, migrations/**, scripts/*state*.sh, scripts/*state*.py, scripts/init-state.sh, scripts/init-state.py
- [ ] Every Discord answer path writes QUESTIONS.md, including a late acknowledgment and a restart.
      Paths: bot/**
- [ ] No new gh pr create, ready, or merge call outside the tech-lead gate and Auto-merge.
      Paths: agents/**, commands/manage.md, pipelines/**, scripts/**
- [ ] Plugin files are referenced as ${CLAUDE_PLUGIN_ROOT}/... Paths: commands/**, agents/**, pipelines/**

