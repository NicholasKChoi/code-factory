# ENG-008 spec gate 1

Verdict: NEEDS_SPEC

Read at origin/main: commands/managers.md, hooks/register.ts, scripts/lock.sh, commands/manage.md (Manager lock), README.md and docs/guide.md (Quick start, How it works, Developing), CHANGELOG.md. The scoped files and sections all exist, and the claims Scope lists (hook renews and ends locks, footer shown only with a state dir and re-located on each poll, repo-only filter, takeover through `--force`, lapse warning) match the code. The Type Docs lint error was ignored as instructed.

## Gaps

1. **Acceptance criteria / Scope - contradiction on `commands/manage.md`.** Scope says to check `commands/manage.md` and fix any contradiction. The criterion "No code, script, or command file changes (`git diff --name-only` lists only `.md` docs)" forbids it: `commands/manage.md` is a command file, though it is a `.md`. The implementer must guess which wins. Likely fix point: manage.md line 61 says "the Claude Code status line and `/code-factory:managers` show it", but the display is the prompt-footer label from the hook, so the new text will contradict it. Fix: state that `commands/manage.md` may change, and only prose. Make the criterion "git diff lists only `.md` files; no `.sh`, `.py`, `.ts`, `.json`".

2. **Invariants - understated.** The field says `none`. Once manage.md is edited, the change touches the paths of "Rules agree across agents" (`commands/**`) and is adjacent to "Plugin paths stay portable". `commands/managers.md` and `commands/manage.md` state the same lock and takeover rules the new guide text restates. Fix: list "Rules agree across agents" and "Plugin paths stay portable", and add a criterion that the lock, phase, and takeover statements agree across guide.md, commands/manage.md, and commands/managers.md.

3. **Acceptance criterion "No doc quotes the lease length or poll interval" is false in the end state or ambiguous.** `commands/manage.md` ("within a minute"), `commands/managers.md` ("within a minute"), the `scripts/lock.sh` header, and CHANGELOG.md ("every 10 seconds") already quote these values. A literal "no doc" cannot hold, and removing them would exceed Scope. Fix: "the text this ticket adds to README.md and docs/guide.md states no lease length or poll interval." A search over prose wording like this is allowed.

4. **CLAUDE.md vs "Out of scope: CHANGELOG.md".** The repo's CLAUDE.md, which is a `styleSources` file, says to add each change to `## Unreleased` in CHANGELOG.md. The implementer is bound by both. Fix: either add a one-line CHANGELOG entry to Scope, or say explicitly that a docs-only change is exempt and why. Recommend adding the entry.

5. **Unverified assumptions: `none` is incomplete.** The footer text is documented as a "dim label" in the "prompt footer". The code only shows that a string is appended to the `SessionMode` `modes` list. The dim styling, the footer placement, and the host's behavior of calling `ui.render` are host (Claude Code) behavior that no test here can check. "Dim" appears only in a code comment. Fix: list "Claude Code renders the `SessionMode` modes list in the prompt footer" as an unverified assumption, or drop "dim" and word the claim as "adds a label to the mode list".

6. **Criterion 2 mixes a vague test with the Scope rule.** "Every changed sentence is true of the code at the branch tip" is reviewable only against the Scope list. Fix: make it a checklist. The subsection states: (a) one manager per project, held by a lease lock; (b) the managers table fields; (c) lapsed locks omitted; (d) idle session keeps its lock until it ends; (e) takeover; (f) footer appears only with a state dir; (g) the two footer forms; (h) hook renews and ends, and locks lapse without it with a `lock.sh` warning. Also reword "documenting `lock.sh` internals out of scope" against the listed subcommand names: say the subsection names the six subcommands but does not describe their arguments.

## Notes

- Do not state in the docs that a lapsed lock comes back on the owner's next renew or phase. It is true in `lock.sh` but not in Scope, and it softens "lapse without hooks".
- The footer shows `l.mode ?? l.kind` and a phase clipped to 40 characters. "Slug, mode, phase, and age" is accurate. Do not promise the kind or the full phase.
- ENG-006 rewrites checkout statements in README.md, docs/guide.md, and commands. Different sections, so it is not throwaway work, but expect a merge conflict in guide.md; sequence them or tell the implementer to rebase.
- Depends on is `none`, but lint rejects Type Docs until ENG-007 merges. Consider `Depends on: ENG-007` so the lint error cannot block the gate later.
- No unit or acceptance test reads README.md or docs/guide.md, so existing tests are unaffected.
- Risk low is correct: no code changes, and `scripts/lock.sh` (a critical path) is not touched.
- Size, Diagrams, On merge (`none`), Open questions, and Input validation are fine.
