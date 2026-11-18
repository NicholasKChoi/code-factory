# ENG-094 ticket (report 3, re-spec 1)

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-094-simplify-proof-kinds-presence-only.md

Summary: "simplify-proof.sh: reject content-free skill and no-change proofs, state the presence-only limit". Chore, component scripts, about 15 business-logic lines, no dependencies, Risk standard. Folded in spec-gate-2. I ran the `PROOF` regex from origin/main on the inputs. A lone backtick, empty, or whitespace-only value already parses to `''` and gets dropped. A doubled backtick leaves one backtick as the value, and `...` stays `...`. Context now says this. The failing rows are nonempty punctuation-only `skill` values (`...`, a doubled backtick). Empty, whitespace-only, and single-backtick rows stay as labelled guards. "Alphanumeric" now means Python `str.isalnum` per character, so Unicode letters and digits count and the underscore does not. A new criterion adds a non-ASCII `skill` row that must still pass.

Correction to the brief: `no-change` punctuation-only values are already `missing` at the base, because they cannot contain `/simplify`. Their rows are labelled guards too, and only the `skill` punctuation rows can fail at the base or when the check is removed. Context, Scope and the criteria now say this.

Criteria cover: `skill` punctuation rows fail at the base (respec 1); `no-change` and empty/whitespace/backtick guard rows (respec 1); Unicode alphanumerics accepted (respec 1); real-text kinds still pass; a content-free line does not hide a valid `commit`; the usage header states presence-only; pre-existing tests keep their assertions plus `bash -n` and shellcheck; CHANGELOG; invariants.

Diagrams: none ("no diagram required").
Open questions: owner, unchanged (should `skill`/`no-change` be verified beyond presence).
Overlap: none found. I did not read TASK-GRAPH.md.
Lint: `ticket-lint.py` passes clean.
