# ENG-183 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-183-allow-rules-single-source.md

Summary: "Make allow.sh's rules array the single list of base-group scripts". Chore, component scripts, standalone, risk standard (new CLI flag on allow.sh), about 60 business-logic lines, no dependencies. Scope: add a read-only `allow.sh --print`. `commands/upgrade.md` reads its lookups from it and `commands/init.md` and the allow.sh header stop enumerating. Upgrade's cost sentences become one entry per line. Four tests that pin the header's script names are removed (their rule-presence assertions stay). Criteria cover `--print` parity with a normal run, that it writes nothing, and the unchanged unknown-flag exit.

Type: launch Chore, written Chore. `--print` adds a read-only CLI flag. I kept Chore because it changes no owner-visible behavior of an existing command, and the owner approved the fix in the backlog item.

Diagrams: none (single-component).

Open questions: none. The backlog's "consider merge=union" is placed out of scope: there is no `.gitattributes` at the base, and the one-entry-per-line list is the fix.

Overlap: none with open tickets (no siblings). BACKLOG items on the same files: none seen.

Lint: ticket-lint ran clean with `--spec`, apart from two review-only warnings. They are on prompt-text criteria (`upgrade.md`, `init.md`), where review-checked form is allowed.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-183-allow-rules-single-source.md
risk: standard
questions: 0
