# manage.md: Rework in place, the re-spec route, and the rework cap

Part of the manager prompt, `${CLAUDE_PLUGIN_ROOT}/commands/manage.md`, which the manager reads first (its Reference files section says when to read this file). Its sections, terms, and rules apply here, and a section named here without a file is one of manage.md's or of another reference file it lists.

### Rework in place

For a defect in the same unit of work:

1. Append `## Rework N - <date> (<gate>)` to the ticket: Findings with `file:line`, and a Required-fixes
   checklist. N is the count of the ticket's Rework sections + 1, not `reworkCount`; `<gate>` is one
   of review, acceptance-test, suite, tech-lead, babysit, owner, rebase. Update top-of-ticket Scope
   and Acceptance to the corrected end state, tagging changed criteria `(rework N)`. Then run
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" <ticket>` and fix what it reports.
   Record the gate that bounced it and the branch tip each earlier gate passed. Required fixes hold
   only the gate's blocking findings; its non-blocking notes are routed as in Owner answers, never into the rework.
   Every gate without a report (tech-lead via an owner answer, babysit, owner, rebase) builds the
   checklist from its findings as above.
   Then set `rework` (`graph.py` refuses it until the Rework section, with an unticked Required-fixes
   item, is appended) and bump `reworkCount` (not for the two kinds below).

   For a review, acceptance-test, or suite bounce, one call does both, the section, the lint, and the
   row, and is alone in its own Bash call:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/rework.py" append "$PROJECT_DIR" <id> <report> <gate>`
   (`<gate>` is review, acceptance-test, or suite; add `--text` for a text-only review bounce, below).
   Exit 0: it printed `rework <id> <N> <reworkCount>`; go on to step 2's relaunch. Exit 2 (usage,
   an unparsed report, a flag that disagrees with the report, a `criterion:` past the list): nothing
   is written; fix the call, or write the section by hand as above. Exit 3 (the report's word is not
   the gate's bounce word, or it has no Required fixes): nothing is written; the report is not a
   rework. Exit 4 (lint errors, on stderr): the section is in the ticket and the row is unchanged;
   fix the ticket as the lint says, then set the row by hand. Its header states the rest.
2. Relaunch the implementer on the same branch. The base-behind route (Rebases) only sets the status
   and launches nothing: its implementer (or docs agent) runs at the next gate step, `run` step 2 of
   the same pass when the pass reaches it.
3. After the implementer, the rework re-enters at review. The gate that bounced the task runs in full,
   except after a text-only rework.
   Every gate that had already passed the task runs in delta mode: pass it the tip it passed, and it
   checks only the change since then.

A Rework section `rework.py` wrote (through the manager's call or the pass driver) has a `Source:`
line (format in the script's header) and no Findings; its Acceptance criteria edits are done and Scope
is untouched. Add no Findings to it, and do not redo its criteria edits. Its `Source:` line is step
1's record of the gate that bounced the task (the heading's gate), the tips earlier gates passed, and
the tip it bounced (the delta base after a text-only rework). A Rework the manager writes by hand
keeps step 1 as it stands.

Two kinds of rework leave `reworkCount` alone; the heading suffix marks them:

- **Text-only**, `## Rework N - <date> (<gate>, text)`: every blocking finding is marked `(text)`
  (for review, `text-only: yes` in its verdict block). Copy each replacement text into Required
  fixes. Afterwards review runs in delta mode from the tip it
  bounced, and acceptance-test is skipped unless a changed line is user-facing text a test asserts.
- **Rebase**, `## Rework N - <date> (rebase)`: caused only by rebasing onto a sibling (a merge
  conflict, or a test made stale by the sibling's change, with no defect in this task's own diff), or
  by a base-behind conflict the rebase agent aborted on a PR of any milestone (Rebases). A branch
  with an open PR that only fell behind the base or a sibling goes through Rebases first. On a branch
  with an open PR this kind is only a new commit on top of `origin/<branch>` as it stands, which
  tech-lead's plain update push carries: a fix for a test the sibling's change made stale, or, for the
  aborted base-behind conflict, a merge of `origin/<baseBranch>` into the branch, run by the
  implementer or, for a Docs ticket, the docs agent. They never rebase or force-push a branch with an
  open PR. A branch with no open PR may still be rebased in its rework. Only `rebase.py` and the
  rebase agent force-push.

Cut a new ticket only for a distinct unit of work: another component, or a fix large enough to be its
own chunk.

### Re-spec route

Send a task to `needs_spec` instead of rework when any of these hold:

- a gate (tech-lead included) returns `verdict: NEEDS_SPEC`, acceptance-test returns
  `verdict: SPEC_GAP` (any failure classified spec-gap), or the suite's `fail:` line for the task
  is `spec-gap`; the findings are the report's `## Spec gaps` lines (for the suite, that task's
  failures in its failure list, of every class);
- the implementer reports `verdict: needs_spec`;
- `reworkCount` reaches `respecThreshold` and two reworks cite the same criterion or come from two
  different gates;
- the owner changes the design.

Then re-spec it with the findings, on the model `model.py` prints for `ticket <risk> --respec mechanical|other` (Risk and model choice says which; a re-spec that follows an owner answer carries what Owner answers,
Affects one ticket, says). Log every ticket launch as `ticket <id>: agent <agent id> (<model>)`. When
this session launched the ticket agent that last wrote or re-specced this ticket, and the model that
call prints is that agent's model, continue it with SendMessage, saying it is a
re-spec and giving the findings: it already holds the code and docs it read. Otherwise (another
model, or no such agent in this session, as in each new drive-loop pass) launch `code-factory:ticket`
in re-spec mode. Gaps tagged `[owner]` go to the user
as specific questions, and the task waits. Open questions marked `designer` go to one designer pass
(holding re-specs as in Owner answers), and the ticket is re-specced again with its answers before
the spec check. For a Bug ticket (the Type in the ticket file as the re-spec left it), each time the
ticket agent returns a re-spec report, whether it was continued with SendMessage or relaunched, file each `## Proposed docs item` in it as
`pipelines/standalone.md` `## ticket` says. After re-spec, run
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ticket-lint.py" --graph "$PROJECT_DIR/TASK-GRAPH.md" <ticket>`; on errors, send them back to the same
ticket agent (SendMessage, or a relaunch with only the lint output) as a format fix, which is not a
new re-spec round and does not count toward any threshold. Then run the spec check again (Gate
order); on a pass, set
`rework` (existing branch; the ticket's `## Re-spec N` section satisfies `graph.py`) or `spec_ready`
(no branch yet).

### Cap

A rework that would push `reworkCount` above `reworkCap` becomes a human-stop, and so does a task's
third `(rebase)` rework. When a task hits a cap, recommend a retro (in a drive pass, under Needs you).
