# Pipeline: retro

Mines the delivery history of every ticket worked since the last completed retro and applies the fixes the owner approves to the engine, the repo knowledge,
or the project. Every stage is interactive: in a drive pass (`CODE_FACTORY_DRIVE_PASS=1`), do not
run it; put `retro recommended: <why>` under Needs you, which a board files as a handoff item
(manage.md Mode: `drive`, Handoffs), and end the pass. Its questions never go on
the board, even with `questionBoard` true: the owner weighs proposals against the evidence, which a
phone item cannot carry.

Intake: none. `next` picks `retro` at milestone close; recommend it when a task hits its cap. A
pending retro blocks only the milestone pipeline: in a drive with open PRs of any milestone, the
pass first reconciles them and, when `autoMerge.maxMergeRisk` is set, auto-merges those that qualify
(manage.md Mode: `drive`, Open-PR pass), then ends. Outside milestone close, a `merge` pick retries
such a PR whose latest Auto-merge decline can change on a retry (manage.md Mode: `merge`).

| stage | agents | owner questions | drive |
|-------|--------|-----------------|-------|
| mine | retro | | interactive |
| discuss | | each proposal not auto-filed, in chat | interactive |
| apply | | | interactive |

1. **Mine**: create a new, empty bundle dir, a subdirectory of this session's scratchpad directory
   named for the retro and today's date (`retro-<slug>-<YYYYMMDD>`), and launch `code-factory:retro`
   with its path and the window (default: none, so `retro-gather.py` starts the window at
   `checkpoint.json` `retro`, the pin of the last retro whose step 4 recorded it). The retro covers
   every ticket worked between that pin and now, clean ones included.
   A retro that stopped before step 4 recorded nothing, so the next one covers its tickets again.
2. **Discuss**: present the window (its start, pin, and ticket count), the metrics, and numbered
   proposals grouped by layer, each with its
   confidence. A proposal whose confidence `REPO.md` `retro.autoFile` lists for its layer is filed
   without asking (step 3); absent `retro.autoFile` means `engine` and `repo` take
   `[high, standard]` and `project` takes `[]`. Discuss the rest with the owner in this session, in
   chat, one proposal at a time with its evidence. List `low` proposals without asking about each;
   they stay in the report unless the owner picks one, and a pattern that recurs in the next retro
   comes back with higher confidence.
3. **Apply** approved and auto-filed proposals:
   - **project** and **repo** layers, approved: edit the files in the state dir (or a style source,
     lint config, or exemplar in the code repo, which goes through a normal ticket and PR).
   - **repo** layer, auto-filed: add a `BACKLOG.md` item (manage.md Backlog intake; a `match` line from `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/backlog.py" match "$PROJECT_DIR" '<item text>'` files nothing) with the file,
     the exact edit, the evidence, and `retro <date>, <confidence>`, tagged `(docs)` when the edit is
     to a doc in the code repo (docs pipeline). Log `retro-backlog: <title>`.
   - **engine** layer, approved or auto-filed: file the report's issue draft:
     `gh api -X POST repos/<repo>/issues -f title="<title>" -F body=@<draft> --jq .html_url`, where `<repo>` is the
     `OWNER/REPO` of `git -C ${CLAUDE_PLUGIN_ROOT} remote get-url origin` and is
     `NicholasKChoi/code-factory` when the plugin has no git remote. Log
     `engine-issue: <URL> <title>`. Never edit plugin files from a project session, even when the fix
     is one line. If `gh` fails, put the draft under Needs you.

   List every auto-filed proposal in the final summary so the owner sees what was filed.
4. Record the window end: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/retro-gather.py" record "$PROJECT_DIR" <bundle dir>`
   (one bare call, no prefix). It sets `checkpoint.json` `retro.lastRun` to today and `retro.sha` to
   the pin the gather took, so commits made after the pin, the Apply stage's included, fall in the
   next window. `retro-gather.py due` and `trigger` compare by commit order against `retro.sha`: a
   milestone whose every integration is at or before it is no longer due. Then commit. On a non-zero exit, still commit the Apply stage's edits (BACKLOG items,
   state-dir edits) with `checkpoint.json` unchanged, and tell the owner in chat the script's reason
   and that the retro window did not advance; when the bundle dir is gone (a session restart), say
   to rerun the retro.
