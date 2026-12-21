# ENG-255 implementer report (Rework 1, review)

- Ticket: ENG-255 (model.py, gate-skip.py, runlog.py; manager and pass driver share them), risk high
- Branch: `eng-255-model-gate-skip-runlog-scripts`, base `origin/main` (3ddccee)
- Tip: 44a61a5414d1c122d04001224fca59540ab455c8 (one commit on top of the bounced tip 3559cee)
- Checkout: /home/choin/git/code-factory/.claude/code-factory/worktrees/eng-255-model-gate-skip-runlog-scripts
- `checkout.sh task` reused the checkout at 3559cee. The checkout has no `origin/<branch>` ref, so per common.md the own-commit pre-call record and check were skipped.

## Rework 1 fixes applied

- [x] tests/acceptance/test_gate_skip.py:93: the `spec-added` row of `test_each_reason_in_order` now sets `{"risk": "low", "criteria": ["- [ ] An acceptance test covers the widget."] + PLAIN}`, so rules 2 and 3 both hold. Break GR (rule 3 at `scripts/gate-skip.py:168-169` moved above rule 2 at `:166-167`) fails that row (`[spec-added]` subtest: got `acceptance: run criteria`, expected `run spec-added`). It is recorded below as a claim row for `test_gate_skip.py:89` "in order". I ticked the box in the ticket.

## Files touched

- `tests/acceptance/test_gate_skip.py`: the spec-added row of `test_each_reason_in_order` now carries a spec criterion (+2/-1 lines; every line after it moves down by one).

All other files are unchanged since implementer-5. Its Files touched list still holds. `commands/manage.md` size: 169049 bytes before (origin/main), 168019 bytes after (net -1030), unchanged by this pass.

## Tests run

- `python3 -m unittest discover -s tests/acceptance -p test_gate_skip.py`: 18 OK.
- lint (`commands.lint`: bash -n, py_compile, shellcheck -S warning, test_allow_coverage 19 OK, test_load_budget 4 OK, migration-check): pass.
- `commands.unit` (`python3 -m unittest discover -s bot/tests`): 160 OK, 63 skipped. The skipped tests need discord.py, which REPO.md Tooling gaps lists as absent.
- Invariant encoded by the change: rule 2 (`spec-added`) is checked before rule 3 (`criteria`).
- The acceptance-style file I edited is `tests/acceptance/test_gate_skip.py`. I ran it alone with `python3 -m unittest discover -s tests/acceptance -p test_gate_skip.py` from the task checkout (no `acceptanceSetup` is set): 18 OK, none skipped.

## Pre-existing tests edited

None in this pass. The edited row is in a test this ticket adds. The implementer-5 list still stands: `test_run_pass.py:RunPassCase.repo_md` and `test_run_pass.py:ReviewStageTest.test_skips`.

## Doc claims

None added or changed in this pass.

## Pinned outputs

None.

## Mutation checks

Built from: `at 44a61a5414d1c122d04001224fca59540ab455c8 1062cb46b5d3be38`.

I re-ran every break for every `tests/acceptance/test_gate_skip.py` item. The edit moved the lines of every item after :93, and one row's text changed. The other files' items (test_model.py, test_runlog.py, test_run_pass.py) are unchanged since implementer-5, which ran their breaks in the same kind of scratch, and their rows are carried over below. The checks ran in the `mutate-ENG-255` scratch (`checkout.sh scratch "$PROJECT_DIR" mutate-ENG-255 eng-255-model-gate-skip-runlog-scripts eng-255-model-gate-skip-runlog-scripts`, created at 44a61a5 with a clean task checkout, so nothing was copied in). The scratch needed no provisioning: everything is stdlib, there is no lockfile, and `commands.codegen` is empty. A runner script applied each break as an exact one-occurrence string replacement. It cleared `__pycache__`, ran the named test with `python3 -m unittest test_gate_skip.<Class>.<test>` from the scratch's tests/acceptance under `PYTHONDONTWRITEBYTECODE=1`, and checked three things: a failure (not an error), the item's own line in the traceback, and which subtests failed. It then ran `git checkout -- <file>` and `git diff --exit-code` before the next break. All 72 gate-skip break runs failed on the expected line, with no ERROR. tree-record.sh on the task checkout gave an empty status listing and `hash 6d9b3f285ef4cb73bf050b5c44bc358bfe4a646f` both before the scratch was created and after it was removed. The two match.

Break legend (file:line, change; "alt" marks a rejected alternative written as a working implementation):

- GR `scripts/gate-skip.py:166-169`: rule 3 (criteria) moved above rule 2 (spec-added) (alt: criteria checked first)
- G1 `scripts/gate-skip.py:161` `if not harness and not command:` -> `if False:`
- G2 `gate-skip.py:164` no-pattern return -> `pattern = re.compile(r"(?!)")` (alt: unparsable harness lets later rules decide)
- G3 `gate-skip.py:166` `pattern.fullmatch(p)` -> `pattern.search(p)` (alt: substring, not whole path)
- G3b `gate-skip.py:92` wildcard `[^/]+` -> `[^/]*`; G3c same line -> `.+`
- G4 `gate-skip.py:166` spec rule -> `if False:`
- G5 `gate-skip.py:168` criteria rule -> `if False:`
- G6 `gate-skip.py:168` `pattern.search(item)` -> `pattern.fullmatch(<item text after "] ">)` (alt: bare path only)
- G7 `gate-skip.py:168` drop `or PHRASE.search(item)`; G8 `gate-skip.py:60` drop `re.I`; G42 `gate-skip.py:60` `acceptance (test|spec)` -> `acceptance[ -](test|spec)` (alt: hyphenated agent name counts)
- G9 `gate-skip.py:168` `criteria(ticket)` -> `[ticket]` (alt: whole ticket)
- G10 `gate-skip.py:129` continuation lines dropped
- G11 `gate-skip.py:160` low rule inserted before every other rule (alt: the base driver's order); G12 same, Chore rule first; G15 `gate-skip.py:170-174` Chore rule before low
- G13 `gate-skip.py:170` low -> `if False:`; G14 `gate-skip.py:173` Chore -> `if False:`
- G16 `gate-skip.py:175` docs-only -> `if False:`; G17 `.endswith(".md")` -> `".md" in p`; G18 `.startswith("docs/")` -> `"docs/" in p`; G41 `gate-skip.py:176` `"skip"` -> `"run"`
- G19 `gate-skip.py:139` `bool(paths) and all(...)` -> `any(...)` (alt: part of the diff decides); G19b -> `all(...)` (empty diff qualifies)
- G20 `gate-skip.py:177` unit rule -> `if False:`; G21a `gate-skip.py:61` `^test_` -> `test_`; G21b `_test\.[^./]+$` -> `_test`; G21c drop `\.test\.`; G21d drop `\.spec\.`; G21e/f/g `gate-skip.py:62` drop `test` / `tests` / `__tests__`; G21h `gate-skip.py:135` `d in UNIT_DIRS` -> `d.startswith("test")`; G21i -> `d.split(".")[0] in UNIT_DIRS for d in parts`
- G22 `gate-skip.py:179` harness rule -> `if False:`; G24 `gate-skip.py:95` drop the trailing-punctuation `rstrip`
- G25 `gate-skip.py:89` -> `tokens[0].rstrip(":")`; G26 -> `tokens[0].strip("`")`
- G27 `gate-skip.py:115` `{base}...{tip}` -> `{base}...HEAD` (alt: diff to HEAD)
- G28 `gate-skip.py:115` `--no-renames` -> `-M` (alt: rename read by its new name)
- G29/G30/G31 `gate-skip.py:110/112/114` raise -> `return []` (alt: treat as empty diff)
- G32 `gate-skip.py:147` unknown id -> first row; G33 `gate-skip.py:154` -> `return row, ""`; G34 `gate-skip.py:189` drop `isabs`; G35 `gate-skip.py:144` -> lenient `mdtable.rows(..., strict=False)` read
- G36 `gate-skip.py:195` stderr prefix dropped; G37 `gate-skip.py:196` `return 2` -> `return 1`; G38 `gate-skip.py:198` success -> `return 2`
- G39 `templates/REPO.md:30` `acceptanceHarness:` key renamed; G40 `templates/REPO.md:25` `  acceptance:` key renamed
- M1 `scripts/model.py:179` `tier == "high"` -> `tier != "low"`; M2 -> `tier in ("high", "low")`; M3 -> drop `tier == "high" or`
- M4 `model.py:178` `agent in ("implementer", "docs")` -> `agent == "implementer"`
- M5/M6/M7 `model.py:181` review: `tier == "low"` removed / `tier in ("low","standard")` / `tier in ("low","high")`
- M8/M9/M10 `model.py:183` tech-lead: always sonnet / `tier != "low"` / always opus
- M11/M12/M13 `model.py:187` ticket: `ticket in ("other","new")` / `ticket != "new"` / always sonnet
- M14 `model.py:174` unknown risk -> `"low"`; M15 -> `risk.lower()` (alt: case-folded risk)
- M16 `model.py:189` frontmatter -> `"sonnet"`; M17 source -> `"table"`; M42 add `return model, source` after it (alt: frontmatter agents ignore `models`)
- M18 `agents/suite.md:5` `haiku` -> `sonnet`; M19 create `agents/no-such-agent.md`; M20 `model.py:170` `"sonnet"` -> `"opus"`; M21 `model.py:167` -> `return "sonnet"`; M22 `model.py:165` read whole file (alt: model line outside frontmatter counts)
- M23 `model.py:217` `True` -> `False`; M24 `model.py:181` `(tier == "low") != delta_text`; M25 `model.py:222` `False` -> `True`; M26 `model.py:179` `(tier == "high") != (rework_text is False)`
- M27 `model.py:214` agent check -> `if False:`; M28 `model.py:220` missing value -> `"mechanical"`; M29 `model.py:223` accept `new`; M30 `model.py:221` any value; M31 `model.py:211` drop `or flag in seen`; M32 `model.py:210` skip unknown flags; M33 `model.py:199-201` risk optional (default high); M34 `model.py:204` name check removed; M35 `model.py:202` drop `isabs`; M36 `model.py:235` no stderr line
- M37 `model.py:144` flow map ignored (`return out`); M38 `model.py:150` block lines ignored; M39 `model.py:193` any tier of a tier map applies (alt); M40 `model.py:190` unlisted agent takes the first override (alt); M41 `model.py:190` flags return before the override (alt: flags beat `models`); M52 `model.py:193` tier map only for table agents
- M43 `model.py:121` drop `MODEL_NAME.match(m)`; M44 drop `k not in TIERS`; M45 `model.py:146` bare value -> `return out`; M46 `model.py:155` drop `line[2] == " "`; M47 `model.py:125` any non-empty name; M48 `model.py:140` drop `agent in out`; M49 `model.py:241` missing REPO.md -> `models = {}`; M50 `templates/REPO.md:72` key renamed; M51 `model.py:248` success -> `return 3`
- R1 `scripts/runlog.py:98` success -> `return 3`; R2 `runlog.py:81` `"created"` -> `"resumed"`; R3 `runlog.py:76` reports -> project; R4 `runlog.py:78` stamp to minutes; R5 `runlog.py:75` integrated rows dropped (alt: live rows only); R6 `runlog.py:66` -> `"false"`; R7 `runlog.py:78` `now()` -> `utcnow()` (alt: UTC clock)
- R8 `runlog.py:71` resume -> `if False:`; R9 `runlog.py:72` resume appends a line; R10 `runlog.py:35` only `ended ...`; R11 only `HH:MM ended`; R14 `runlog.py:58` substring `"ended" in line`
- R12 `runlog.py:78` append into the newest log; R13 append into the oldest log
- R15 `runlog.py:70` sort by mtime (alt); R16 `runlog.py:71-72` resume any log without ended (alt)
- R17 `runlog.py:50` `"x"` -> `"w"` (alt: overwrite); R18 `runlog.py:43` unpadded suffix; R19 `runlog.py:47` `range(2)`; R21 `range(101)`; R20 `runlog.py:80` header not written; R22 `runlog.py:96` `return 2` -> `return 0`; R23 `runlog.py:50` create writes `x`; R24 `runlog.py:53` raise -> `return None, None`
- R25 `runlog.py:85` missing mode defaults to `run`; R26 drop `argv[0] != "open"`; R27 `runlog.py:89` drop `isabs`; R28 drop `not argv[2]`; R29 drop the newline check; R30 `runlog.py:73` graph -> `rows = []`; R31 `runlog.py:95` generic stderr; R32 `runlog.py:73-78` create before the graph read
- P1 `scripts/run-pass.py:910` decide -> the base `low`-or-Chore shortcut (reproduces the base behavior); P2 `run-pass.py:918` `low` printed as `low risk`; P3 `chore` printed as `Chore`; P4 non-low reasons print the word; P5 `unit-tests-only` printed as `unit`; P9 = P2 run on test_skip_list_reasons; P6 `run-pass.py:919` skip path does not set `tested`; P7 `run-pass.py:914` no issue line; P8 `run-pass.py:915` error -> skip

| item | break | failing assertion |
|------|-------|-------------------|
| tests/acceptance/test_gate_skip.py:36 | G39 templates/REPO.md:30 key renamed | tests/acceptance/test_gate_skip.py:36 |
| tests/acceptance/test_gate_skip.py:37 | G40 templates/REPO.md:25 key renamed | tests/acceptance/test_gate_skip.py:37 |
| tests/acceptance/test_gate_skip.py:80 | G4 scripts/gate-skip.py:166 spec rule off | tests/acceptance/test_gate_skip.py:80 |
| tests/acceptance/test_gate_skip.py:84 | G33 scripts/gate-skip.py:154 missing ticket read as empty | tests/acceptance/test_gate_skip.py:84 |
| tests/acceptance/test_gate_skip.py:85 | G36 scripts/gate-skip.py:195 prefix dropped | tests/acceptance/test_gate_skip.py:85 |
| tests/acceptance/test_gate_skip.py:89 | G13 scripts/gate-skip.py:170 low off | tests/acceptance/test_gate_skip.py:110 (> :80) |
| claim tests/acceptance/test_gate_skip.py:89 each reason | G1, G4, G5, G13, G14, G16, G20, G22, G11 (one row each) | tests/acceptance/test_gate_skip.py:110 |
| claim tests/acceptance/test_gate_skip.py:89 in order | G11 gate-skip.py:160 low first (alt), G15 gate-skip.py:170-174 Chore before low, GR gate-skip.py:166-169 criteria before spec-added (alt; `[spec-added]` row prints `run criteria`) | tests/acceptance/test_gate_skip.py:110 |
| tests/acceptance/test_gate_skip.py:106 | rows: no-harness G1; spec-added G4, GR; criteria G5; low G13, G15; chore G14; docs-only G16; unit-tests-only G20; harness G22, G24; default G11 | tests/acceptance/test_gate_skip.py:110 |
| tests/acceptance/test_gate_skip.py:110 | G1 scripts/gate-skip.py:161 off | tests/acceptance/test_gate_skip.py:110 (> :80) |
| tests/acceptance/test_gate_skip.py:114 | G20 scripts/gate-skip.py:177 off | tests/acceptance/test_gate_skip.py:123 |
| claim tests/acceptance/test_gate_skip.py:114 unit test file forms | G21a-i, one per form (gate-skip.py:61, :62, :135) | tests/acceptance/test_gate_skip.py:123 |
| tests/acceptance/test_gate_skip.py:122 | rows: test_a.py G20; a_test.go G20; a.test.ts G21c; a.spec.ts G21d; test/ G21e; tests/ G21f; __tests__ G21g; contest_a.py G21a; a_test_util.py G21b; testdata/ G21h; tests.c G21i | tests/acceptance/test_gate_skip.py:123 |
| tests/acceptance/test_gate_skip.py:123 | G21c scripts/gate-skip.py:61 drop `\.test\.` | tests/acceptance/test_gate_skip.py:123 |
| tests/acceptance/test_gate_skip.py:125 | G16 scripts/gate-skip.py:175 off | tests/acceptance/test_gate_skip.py:130 |
| claim tests/acceptance/test_gate_skip.py:125 docs forms | G17 `.md` substring, G18 `docs/` anywhere | tests/acceptance/test_gate_skip.py:130 |
| tests/acceptance/test_gate_skip.py:129 | rows: README.md G16, G41; docs/a.txt G16, G41; notes.mdx G17; src/docs/a.txt G18 | tests/acceptance/test_gate_skip.py:130 |
| tests/acceptance/test_gate_skip.py:130 | G17 scripts/gate-skip.py:175 `".md" in p` | tests/acceptance/test_gate_skip.py:130 |
| tests/acceptance/test_gate_skip.py:132 | G3 scripts/gate-skip.py:166 search (alt) | tests/acceptance/test_gate_skip.py:138 |
| claim tests/acceptance/test_gate_skip.py:132 spec | G4 gate-skip.py:166 off, G26 gate-skip.py:89 colon kept | tests/acceptance/test_gate_skip.py:138 |
| claim tests/acceptance/test_gate_skip.py:132 whole path | G3 search instead of fullmatch (alt) | tests/acceptance/test_gate_skip.py:138 |
| tests/acceptance/test_gate_skip.py:137 | rows: test_a.py G4, G26; old/... G3; .py.bak G3; test_.py G3b; test_a/b.py G3c | tests/acceptance/test_gate_skip.py:138 |
| tests/acceptance/test_gate_skip.py:138 | G3 scripts/gate-skip.py:166 search | tests/acceptance/test_gate_skip.py:138 |
| tests/acceptance/test_gate_skip.py:142 | G11 scripts/gate-skip.py:160 low first | tests/acceptance/test_gate_skip.py:159 |
| claim tests/acceptance/test_gate_skip.py:142 a spec runs for low | G11 low first | tests/acceptance/test_gate_skip.py:159 |
| claim tests/acceptance/test_gate_skip.py:142 a spec runs for chore | G12 Chore first | tests/acceptance/test_gate_skip.py:159 |
| claim tests/acceptance/test_gate_skip.py:142 a spec criterion runs for low | G5 criteria off, G11 | tests/acceptance/test_gate_skip.py:159 |
| claim tests/acceptance/test_gate_skip.py:142 a spec criterion runs for chore | G12 Chore first, G5 | tests/acceptance/test_gate_skip.py:159 |
| tests/acceptance/test_gate_skip.py:158 | rows: low adds G11; chore adds G12; low edits G11; chore edits G12; low criteria G5, G7, G8; chore criteria G12, G5; low without G13; chore without G14 | tests/acceptance/test_gate_skip.py:159 |
| tests/acceptance/test_gate_skip.py:159 | G5 scripts/gate-skip.py:168 off | tests/acceptance/test_gate_skip.py:159 |
| tests/acceptance/test_gate_skip.py:161 | G6 scripts/gate-skip.py:168 bare path only (alt) | tests/acceptance/test_gate_skip.py:170 |
| claim tests/acceptance/test_gate_skip.py:161 inside a sentence | G6 bare path only (alt) | tests/acceptance/test_gate_skip.py:170 |
| tests/acceptance/test_gate_skip.py:169 | rows: sentence G6; continuation line G6, G10; `acceptance-test` hyphen G42 (alt) | tests/acceptance/test_gate_skip.py:170 |
| tests/acceptance/test_gate_skip.py:170 | G6 scripts/gate-skip.py:168 | tests/acceptance/test_gate_skip.py:170 |
| tests/acceptance/test_gate_skip.py:172 | G9 scripts/gate-skip.py:168 whole ticket (alt) | tests/acceptance/test_gate_skip.py:173 |
| claim tests/acceptance/test_gate_skip.py:172 outside the section do not count | G9 whole ticket (alt) | tests/acceptance/test_gate_skip.py:173 |
| tests/acceptance/test_gate_skip.py:173 | G9 scripts/gate-skip.py:168 | tests/acceptance/test_gate_skip.py:173 |
| tests/acceptance/test_gate_skip.py:177 | G19 scripts/gate-skip.py:139 any (alt) | tests/acceptance/test_gate_skip.py:186 |
| claim tests/acceptance/test_gate_skip.py:177 mixed diffs run | G19 any instead of all (alt) | tests/acceptance/test_gate_skip.py:186 |
| claim tests/acceptance/test_gate_skip.py:177 empty diffs run | G19b empty diff qualifies | tests/acceptance/test_gate_skip.py:186 |
| tests/acceptance/test_gate_skip.py:185 | rows: docs+unit G19; empty G19b; docs+code G19; harness+code G19 | tests/acceptance/test_gate_skip.py:186 |
| tests/acceptance/test_gate_skip.py:186 | G19 scripts/gate-skip.py:139 | tests/acceptance/test_gate_skip.py:186 |
| tests/acceptance/test_gate_skip.py:188 | G4 scripts/gate-skip.py:166 off | tests/acceptance/test_gate_skip.py:192 |
| claim tests/acceptance/test_gate_skip.py:188 deleted spec runs | G4 | tests/acceptance/test_gate_skip.py:192 |
| claim tests/acceptance/test_gate_skip.py:188 renamed spec runs | G28 gate-skip.py:115 `-M` (alt: new name alone) | tests/acceptance/test_gate_skip.py:192 |
| tests/acceptance/test_gate_skip.py:191 | rows: deleted G4; renamed G4, G28 | tests/acceptance/test_gate_skip.py:192 |
| tests/acceptance/test_gate_skip.py:192 | G28 scripts/gate-skip.py:115 `-M` | tests/acceptance/test_gate_skip.py:192 |
| tests/acceptance/test_gate_skip.py:194 | G29 scripts/gate-skip.py:110 not a work tree read as empty | tests/acceptance/test_gate_skip.py:207 (> :84) |
| claim tests/acceptance/test_gate_skip.py:194 unreadable inputs exit 2 | G29, G30, G32, G34 | tests/acceptance/test_gate_skip.py:207 |
| tests/acceptance/test_gate_skip.py:206 | rows: not a work tree G29; unknown base G30; unknown id G32; relative project G34 | tests/acceptance/test_gate_skip.py:207 |
| tests/acceptance/test_gate_skip.py:207 | G30 scripts/gate-skip.py:112 read as empty | tests/acceptance/test_gate_skip.py:207 (> :84) |
| tests/acceptance/test_gate_skip.py:208 | G38 scripts/gate-skip.py:198 success returns 2 | tests/acceptance/test_gate_skip.py:208 |
| tests/acceptance/test_gate_skip.py:210 | G33 scripts/gate-skip.py:154 | tests/acceptance/test_gate_skip.py:213 |
| claim tests/acceptance/test_gate_skip.py:210 missing ticket exits 2 | G33; G37 gate-skip.py:196 exit 1 | tests/acceptance/test_gate_skip.py:213 |
| tests/acceptance/test_gate_skip.py:213 | G33 scripts/gate-skip.py:154 | tests/acceptance/test_gate_skip.py:213 (> :84) |
| tests/acceptance/test_gate_skip.py:215 | G31 scripts/gate-skip.py:114 read as empty | tests/acceptance/test_gate_skip.py:219 |
| claim tests/acceptance/test_gate_skip.py:215 bad branch tip exits 2 | G31 | tests/acceptance/test_gate_skip.py:219 |
| tests/acceptance/test_gate_skip.py:217 | rows: empty G31; not a commit G31 | tests/acceptance/test_gate_skip.py:219 |
| tests/acceptance/test_gate_skip.py:219 | G31 scripts/gate-skip.py:114 | tests/acceptance/test_gate_skip.py:219 (> :84) |
| tests/acceptance/test_gate_skip.py:221 | G35 scripts/gate-skip.py:144 lenient read | tests/acceptance/test_gate_skip.py:225 |
| claim tests/acceptance/test_gate_skip.py:221 malformed graph exits 2 | G35 | tests/acceptance/test_gate_skip.py:225 |
| tests/acceptance/test_gate_skip.py:225 | G35 scripts/gate-skip.py:144 | tests/acceptance/test_gate_skip.py:225 (> :84) |
| tests/acceptance/test_gate_skip.py:229 | G27 scripts/gate-skip.py:115 diff to HEAD (alt) | tests/acceptance/test_gate_skip.py:235 |
| claim tests/acceptance/test_gate_skip.py:229 branch tip not head | G27 HEAD (alt) | tests/acceptance/test_gate_skip.py:235 |
| tests/acceptance/test_gate_skip.py:233 | rows: (head docs, tip spec) G27, G4; (head spec, tip docs) G27 | tests/acceptance/test_gate_skip.py:235 |
| tests/acceptance/test_gate_skip.py:235 | G27 scripts/gate-skip.py:115 | tests/acceptance/test_gate_skip.py:235 |
| tests/acceptance/test_gate_skip.py:239 | G2 scripts/gate-skip.py:164 later rules decide (alt) | tests/acceptance/test_gate_skip.py:246 |
| claim tests/acceptance/test_gate_skip.py:239 harness without a path token runs | G2 | tests/acceptance/test_gate_skip.py:246 |
| tests/acceptance/test_gate_skip.py:245 | rows: low G2, G11; chore G2, G12; docs-only G2 | tests/acceptance/test_gate_skip.py:246 |
| tests/acceptance/test_gate_skip.py:246 | G2 scripts/gate-skip.py:164 | tests/acceptance/test_gate_skip.py:246 |
| tests/acceptance/test_gate_skip.py:248 | G2 scripts/gate-skip.py:164 | tests/acceptance/test_gate_skip.py:250 |
| claim tests/acceptance/test_gate_skip.py:248 empty harness with a command runs | G2, G11 | tests/acceptance/test_gate_skip.py:250 |
| tests/acceptance/test_gate_skip.py:250 | G2 scripts/gate-skip.py:164 | tests/acceptance/test_gate_skip.py:250 |
| tests/acceptance/test_gate_skip.py:252 | G1 scripts/gate-skip.py:161 off | tests/acceptance/test_gate_skip.py:254 |
| claim tests/acceptance/test_gate_skip.py:252 both empty still skips | G1 | tests/acceptance/test_gate_skip.py:254 |
| tests/acceptance/test_gate_skip.py:254 | G1 scripts/gate-skip.py:161 | tests/acceptance/test_gate_skip.py:254 |
| tests/acceptance/test_gate_skip.py:256 | G25 scripts/gate-skip.py:89 backticks kept | tests/acceptance/test_gate_skip.py:258 |
| claim tests/acceptance/test_gate_skip.py:256 backticked harness path is a pattern | G25 | tests/acceptance/test_gate_skip.py:258 |
| tests/acceptance/test_gate_skip.py:258 | G25 scripts/gate-skip.py:89 | tests/acceptance/test_gate_skip.py:258 |
| tests/acceptance/test_model.py:27 | M51 scripts/model.py:248 success returns 3 | tests/acceptance/test_model.py:27 |
| tests/acceptance/test_model.py:31 | M27 scripts/model.py:214 agent check off | tests/acceptance/test_model.py:31 |
| tests/acceptance/test_model.py:32 | M36 scripts/model.py:235 no stderr | tests/acceptance/test_model.py:32 |
| tests/acceptance/test_model.py:38 | M50 templates/REPO.md:72 key renamed | tests/acceptance/test_model.py:38 |
| tests/acceptance/test_model.py:70 | M1 scripts/model.py:179 | tests/acceptance/test_model.py:73 (> :27) |
| claim tests/acceptance/test_model.py:70 each table cell | M1-M13, one per cell group | tests/acceptance/test_model.py:73 |
| claim tests/acceptance/test_model.py:70 unknown risk reads as high | M14 model.py:174 -> low; M15 case-folded (alt) | tests/acceptance/test_model.py:73 |
| tests/acceptance/test_model.py:72 | rows: impl low M2; impl std M1; impl high M3; docs low M2, M4; docs std M1, M4; docs high M3, M4; review low M5; review std M6; review high M7; tl low M10; tl std M9; tl high M8; ticket new x3 M11; ticket mechanical x2 M12; ticket other x3 M13; impl bogus M3, M14; review "" M7, M14; tl LOW M8, M14, M15 | tests/acceptance/test_model.py:73 |
| tests/acceptance/test_model.py:73 | M1 scripts/model.py:179 | tests/acceptance/test_model.py:73 (> :27) |
| tests/acceptance/test_model.py:75 | M16 scripts/model.py:189 | tests/acceptance/test_model.py:78 |
| claim tests/acceptance/test_model.py:75 other agents take their frontmatter model | M16, M17 | tests/acceptance/test_model.py:78 |
| tests/acceptance/test_model.py:77 | rows: suite, babysitter, debugger M16; spec-gate M17 | tests/acceptance/test_model.py:78 |
| tests/acceptance/test_model.py:78 | M17 scripts/model.py:189 source table | tests/acceptance/test_model.py:78 (> :27) |
| tests/acceptance/test_model.py:79 | M18 agents/suite.md:5 haiku -> sonnet | tests/acceptance/test_model.py:79 |
| tests/acceptance/test_model.py:81 | M20 scripts/model.py:170 | tests/acceptance/test_model.py:83 |
| claim tests/acceptance/test_model.py:81 without a file | M20 default opus | tests/acceptance/test_model.py:83 |
| claim tests/acceptance/test_model.py:81 without a model line | M22 model.py:165 whole file (alt) | tests/acceptance/test_model.py:94 |
| tests/acceptance/test_model.py:82 | M19 create agents/no-such-agent.md | tests/acceptance/test_model.py:82 |
| tests/acceptance/test_model.py:83 | M20 scripts/model.py:170 | tests/acceptance/test_model.py:83 (> :27) |
| tests/acceptance/test_model.py:93 | M21 scripts/model.py:167 | tests/acceptance/test_model.py:93 |
| tests/acceptance/test_model.py:94 | M22 scripts/model.py:165 | tests/acceptance/test_model.py:94 |
| tests/acceptance/test_model.py:98 | M23 scripts/model.py:217 | tests/acceptance/test_model.py:101 |
| claim tests/acceptance/test_model.py:98 every risk | M24 model.py:181 XOR (low row), M23 (standard, high) | tests/acceptance/test_model.py:101 |
| tests/acceptance/test_model.py:100 | rows: low M24; standard M23; high M23 | tests/acceptance/test_model.py:101 |
| tests/acceptance/test_model.py:101 | M23 scripts/model.py:217 | tests/acceptance/test_model.py:101 (> :27) |
| tests/acceptance/test_model.py:103 | M25 scripts/model.py:222 | tests/acceptance/test_model.py:108 |
| claim tests/acceptance/test_model.py:103 raises sonnet cells | M25 | tests/acceptance/test_model.py:108 |
| claim tests/acceptance/test_model.py:103 keeps opus cells | M26 model.py:179 XOR | tests/acceptance/test_model.py:108 |
| tests/acceptance/test_model.py:107 | rows: impl low/std M25; impl high M26; docs low/std M25, M4; docs high M26, M4 | tests/acceptance/test_model.py:108 |
| tests/acceptance/test_model.py:108 | M25 scripts/model.py:222 | tests/acceptance/test_model.py:108 (> :27) |
| tests/acceptance/test_model.py:110 | M27 scripts/model.py:214 | tests/acceptance/test_model.py:116 |
| claim tests/acceptance/test_model.py:110 flag for an agent it does not apply to is usage | M27 | tests/acceptance/test_model.py:116 |
| tests/acceptance/test_model.py:115 | rows: all 7 M27 | tests/acceptance/test_model.py:116 |
| tests/acceptance/test_model.py:116 | M27 scripts/model.py:214 | tests/acceptance/test_model.py:116 (> :31) |
| tests/acceptance/test_model.py:118 | M28 scripts/model.py:220 | tests/acceptance/test_model.py:124 |
| claim tests/acceptance/test_model.py:118 bad arguments are usage | M28-M35 | tests/acceptance/test_model.py:124 |
| tests/acceptance/test_model.py:123 | rows: `--respec` alone M28; `--respec new` M29; `--bounce style` M30; repeated `--text-delta` M31; `--fast` M32; agent only M33; `../agents/review` M34; `Review` M34 | tests/acceptance/test_model.py:124 |
| tests/acceptance/test_model.py:124 | M29 scripts/model.py:223 | tests/acceptance/test_model.py:124 (> :31) |
| tests/acceptance/test_model.py:125 | M35 scripts/model.py:202 drop isabs | tests/acceptance/test_model.py:125 (> :31) |
| tests/acceptance/test_model.py:134 | M37 scripts/model.py:144 flow ignored | tests/acceptance/test_model.py:149 |
| claim tests/acceptance/test_model.py:134 each form | M37 flow, M38 model.py:150 block | tests/acceptance/test_model.py:149 |
| claim tests/acceptance/test_model.py:134 wins over table | M37, M38 (review standard row) | tests/acceptance/test_model.py:149 |
| claim tests/acceptance/test_model.py:134 wins over flags | M41 model.py:190 flags first (alt) | tests/acceptance/test_model.py:149 |
| claim tests/acceptance/test_model.py:134 for what it lists | M39 model.py:193 any tier (alt), M40 model.py:190 unlisted agent (alt) | tests/acceptance/test_model.py:149 |
| tests/acceptance/test_model.py:148 | rows (each form): review std M37/M38; review low delta M41; impl high M37/M38; impl high bounce M41; impl std bounce M39; impl low M39; ticket other M41; docs high M40 | tests/acceptance/test_model.py:149 |
| tests/acceptance/test_model.py:149 | M41 scripts/model.py:190 | tests/acceptance/test_model.py:149 (> :27) |
| tests/acceptance/test_model.py:151 | M42 scripts/model.py:189 return before override (alt) | tests/acceptance/test_model.py:153 |
| claim tests/acceptance/test_model.py:151 override beats the frontmatter | M42 | tests/acceptance/test_model.py:153 |
| tests/acceptance/test_model.py:153 | M42 scripts/model.py:189 | tests/acceptance/test_model.py:153 (> :27) |
| tests/acceptance/test_model.py:154 | M52 scripts/model.py:193 tier map for table agents only | tests/acceptance/test_model.py:154 (> :27) |
| tests/acceptance/test_model.py:155 | M39 scripts/model.py:193 any tier | tests/acceptance/test_model.py:155 (> :27) |
| tests/acceptance/test_model.py:157 | M43 scripts/model.py:121 | tests/acceptance/test_model.py:162 |
| claim tests/acceptance/test_model.py:157 value in no form is exit 2 | M43-M48 | tests/acceptance/test_model.py:162 |
| tests/acceptance/test_model.py:160 | rows: nested map M43; 4-space indent M46; bare `review` M45; tier `top` M44; `so net` M47; duplicate agent M48 | tests/acceptance/test_model.py:162 |
| tests/acceptance/test_model.py:162 | M43 scripts/model.py:121 | tests/acceptance/test_model.py:162 (> :31) |
| tests/acceptance/test_model.py:164 | M49 scripts/model.py:241 | tests/acceptance/test_model.py:166 |
| claim tests/acceptance/test_model.py:164 missing REPO.md is exit 2 | M49 | tests/acceptance/test_model.py:166 |
| tests/acceptance/test_model.py:166 | M49 scripts/model.py:241 | tests/acceptance/test_model.py:166 (> :31) |
| tests/acceptance/test_run_pass.py:628 | P2 scripts/run-pass.py:918 `low risk` text | tests/acceptance/test_run_pass.py:628 |
| tests/acceptance/test_run_pass.py:629 | P3 scripts/run-pass.py:918 `Chore` text | tests/acceptance/test_run_pass.py:629 |
| tests/acceptance/test_run_pass.py:640 | P1 scripts/run-pass.py:910 base shortcut | tests/acceptance/test_run_pass.py:647 |
| claim tests/acceptance/test_run_pass.py:640 skip list reasons | P4, P5, P9 (reason text per line) | tests/acceptance/test_run_pass.py:648 |
| tests/acceptance/test_run_pass.py:647 | P1 scripts/run-pass.py:910 | tests/acceptance/test_run_pass.py:647 |
| tests/acceptance/test_run_pass.py:648 | P4 scripts/run-pass.py:918 word printed | tests/acceptance/test_run_pass.py:648 |
| tests/acceptance/test_run_pass.py:649 | P5 scripts/run-pass.py:918 | tests/acceptance/test_run_pass.py:649 |
| tests/acceptance/test_run_pass.py:650 | P9 scripts/run-pass.py:918 | tests/acceptance/test_run_pass.py:650 |
| tests/acceptance/test_run_pass.py:652 | P6 scripts/run-pass.py:919 not tested | tests/acceptance/test_run_pass.py:652 |
| tests/acceptance/test_run_pass.py:654 | G1 scripts/gate-skip.py:161 | tests/acceptance/test_run_pass.py:659 |
| claim tests/acceptance/test_run_pass.py:654 no harness skips a high risk task | G1; P1 base shortcut | tests/acceptance/test_run_pass.py:659 |
| tests/acceptance/test_run_pass.py:659 | G1 scripts/gate-skip.py:161 | tests/acceptance/test_run_pass.py:659 |
| tests/acceptance/test_run_pass.py:660 | P4 scripts/run-pass.py:918 | tests/acceptance/test_run_pass.py:660 |
| tests/acceptance/test_run_pass.py:661 | P6 scripts/run-pass.py:919 | tests/acceptance/test_run_pass.py:661 |
| tests/acceptance/test_run_pass.py:663 | P7 scripts/run-pass.py:914 | tests/acceptance/test_run_pass.py:669 |
| claim tests/acceptance/test_run_pass.py:663 logs an issue | P7 | tests/acceptance/test_run_pass.py:669 |
| claim tests/acceptance/test_run_pass.py:663 launches | P8 scripts/run-pass.py:915 error skips | tests/acceptance/test_run_pass.py:670 |
| tests/acceptance/test_run_pass.py:669 | P7 scripts/run-pass.py:914 | tests/acceptance/test_run_pass.py:669 |
| tests/acceptance/test_run_pass.py:670 | P8 scripts/run-pass.py:915 | tests/acceptance/test_run_pass.py:670 |
| tests/acceptance/test_runlog.py:36 | R1 scripts/runlog.py:98 return 3 | tests/acceptance/test_runlog.py:36 |
| tests/acceptance/test_runlog.py:63 | R5 scripts/runlog.py:75 | tests/acceptance/test_runlog.py:68 |
| claim tests/acceptance/test_runlog.py:63 creates with the header lines | R5, R20 runlog.py:80 | tests/acceptance/test_runlog.py:68 |
| tests/acceptance/test_runlog.py:65 | R2 scripts/runlog.py:81 | tests/acceptance/test_runlog.py:65 |
| tests/acceptance/test_runlog.py:66 | R3 scripts/runlog.py:76 | tests/acceptance/test_runlog.py:66 |
| tests/acceptance/test_runlog.py:67 | R4 scripts/runlog.py:78 | tests/acceptance/test_runlog.py:67 |
| tests/acceptance/test_runlog.py:68 | R5 scripts/runlog.py:75 live rows only (alt) | tests/acceptance/test_runlog.py:68 |
| tests/acceptance/test_runlog.py:70 | R6 scripts/runlog.py:66 | tests/acceptance/test_runlog.py:74 |
| claim tests/acceptance/test_runlog.py:70 question board from PROJECT.md | R6 | tests/acceptance/test_runlog.py:74 |
| tests/acceptance/test_runlog.py:74 | R6 scripts/runlog.py:66 | tests/acceptance/test_runlog.py:74 |
| tests/acceptance/test_runlog.py:76 | R7 scripts/runlog.py:78 utcnow (alt) | tests/acceptance/test_runlog.py:77 |
| claim tests/acceptance/test_runlog.py:76 local clock | R7 (alt) | tests/acceptance/test_runlog.py:77 |
| tests/acceptance/test_runlog.py:77 | R7 scripts/runlog.py:78 | tests/acceptance/test_runlog.py:77 |
| tests/acceptance/test_runlog.py:81 | R8 scripts/runlog.py:71 | tests/acceptance/test_runlog.py:86 |
| claim tests/acceptance/test_runlog.py:81 resumes | R8 | tests/acceptance/test_runlog.py:86 |
| claim tests/acceptance/test_runlog.py:81 writes nothing | R9 runlog.py:72 | tests/acceptance/test_runlog.py:87 |
| tests/acceptance/test_runlog.py:86 | R8 scripts/runlog.py:71 | tests/acceptance/test_runlog.py:86 |
| tests/acceptance/test_runlog.py:87 | R9 scripts/runlog.py:72 | tests/acceptance/test_runlog.py:87 |
| tests/acceptance/test_runlog.py:89 | R10 scripts/runlog.py:35 | tests/acceptance/test_runlog.py:96 |
| claim tests/acceptance/test_runlog.py:89 either form | R10, R11 | tests/acceptance/test_runlog.py:96 |
| claim tests/acceptance/test_runlog.py:89 starts a new log | R12 runlog.py:78 append into newest | tests/acceptance/test_runlog.py:95 |
| tests/acceptance/test_runlog.py:92 | rows: `ended 14:02 drained` R11, R12; `14:02 ended` R10, R12 | tests/acceptance/test_runlog.py:96 |
| tests/acceptance/test_runlog.py:95 | R12 scripts/runlog.py:78 | tests/acceptance/test_runlog.py:95 |
| tests/acceptance/test_runlog.py:96 | R11 scripts/runlog.py:35 | tests/acceptance/test_runlog.py:96 |
| tests/acceptance/test_runlog.py:99 | R14 scripts/runlog.py:58 substring | tests/acceptance/test_runlog.py:101 |
| claim tests/acceptance/test_runlog.py:99 mention does not end the log | R14 | tests/acceptance/test_runlog.py:101 |
| tests/acceptance/test_runlog.py:101 | R14 scripts/runlog.py:58 | tests/acceptance/test_runlog.py:101 |
| tests/acceptance/test_runlog.py:103 | R15 scripts/runlog.py:70 by mtime (alt) | tests/acceptance/test_runlog.py:109 |
| claim tests/acceptance/test_runlog.py:103 newest by name not by mtime | R15 (alt), R16 any open log (alt) | tests/acceptance/test_runlog.py:109 |
| tests/acceptance/test_runlog.py:107 | R13 scripts/runlog.py:78 append into oldest | tests/acceptance/test_runlog.py:107 |
| tests/acceptance/test_runlog.py:108 | R12 scripts/runlog.py:78 | tests/acceptance/test_runlog.py:108 |
| tests/acceptance/test_runlog.py:109 | R15 scripts/runlog.py:70 | tests/acceptance/test_runlog.py:109 |
| tests/acceptance/test_runlog.py:111 | R15 scripts/runlog.py:70 | tests/acceptance/test_runlog.py:115 |
| claim tests/acceptance/test_runlog.py:111 suffixed log is newer than its plain name | R15 | tests/acceptance/test_runlog.py:115 |
| tests/acceptance/test_runlog.py:115 | R15 scripts/runlog.py:70 | tests/acceptance/test_runlog.py:115 |
| tests/acceptance/test_runlog.py:119 | R18 scripts/runlog.py:43 | tests/acceptance/test_runlog.py:123 |
| claim tests/acceptance/test_runlog.py:119 taken name moves to the next suffix | R18, R19 | tests/acceptance/test_runlog.py:123 |
| tests/acceptance/test_runlog.py:122 | R17 scripts/runlog.py:50 `"w"` (alt) | tests/acceptance/test_runlog.py:122 |
| tests/acceptance/test_runlog.py:123 | R18 scripts/runlog.py:43 | tests/acceptance/test_runlog.py:123 |
| tests/acceptance/test_runlog.py:126 | R19 scripts/runlog.py:47 | tests/acceptance/test_runlog.py:126 |
| tests/acceptance/test_runlog.py:127 | R20 scripts/runlog.py:80 | tests/acceptance/test_runlog.py:127 |
| tests/acceptance/test_runlog.py:129 | R22 scripts/runlog.py:96 | tests/acceptance/test_runlog.py:137 |
| claim tests/acceptance/test_runlog.py:129 exit 2 | R22 | tests/acceptance/test_runlog.py:137 |
| claim tests/acceptance/test_runlog.py:129 writes nothing | R17 (content), R21 (new file) | tests/acceptance/test_runlog.py:135 |
| tests/acceptance/test_runlog.py:135 | R17 scripts/runlog.py:50 | tests/acceptance/test_runlog.py:135 |
| tests/acceptance/test_runlog.py:136 | R21 scripts/runlog.py:47 `range(101)` | tests/acceptance/test_runlog.py:136 |
| tests/acceptance/test_runlog.py:137 | R22 scripts/runlog.py:96 | tests/acceptance/test_runlog.py:137 |
| tests/acceptance/test_runlog.py:139 | R23 scripts/runlog.py:50 | tests/acceptance/test_runlog.py:142 |
| claim tests/acceptance/test_runlog.py:139 create writes nothing | R23 | tests/acceptance/test_runlog.py:142 |
| claim tests/acceptance/test_runlog.py:139 raises past 99 | R24 runlog.py:53 | tests/acceptance/test_runlog.py:145 |
| tests/acceptance/test_runlog.py:142 | R23 scripts/runlog.py:50 | tests/acceptance/test_runlog.py:142 |
| tests/acceptance/test_runlog.py:145 | R24 scripts/runlog.py:53 | tests/acceptance/test_runlog.py:145 |
| tests/acceptance/test_runlog.py:150 | R26 scripts/runlog.py:85 | tests/acceptance/test_runlog.py:157 |
| claim tests/acceptance/test_runlog.py:150 bad calls exit 2 | R25-R29 | tests/acceptance/test_runlog.py:157 |
| claim tests/acceptance/test_runlog.py:150 malformed graph exit 2 | R30 runlog.py:73 | tests/acceptance/test_runlog.py:161 |
| claim tests/acceptance/test_runlog.py:150 write nothing | R32 runlog.py:73-78 create first | tests/acceptance/test_runlog.py:163 |
| tests/acceptance/test_runlog.py:154 | rows: missing mode R25; `shut` R26; relative project R27; empty mode R28; newline mode R29 | tests/acceptance/test_runlog.py:157 |
| tests/acceptance/test_runlog.py:157 | R26 scripts/runlog.py:85 | tests/acceptance/test_runlog.py:157 |
| tests/acceptance/test_runlog.py:161 | R30 scripts/runlog.py:73 | tests/acceptance/test_runlog.py:161 |
| tests/acceptance/test_runlog.py:162 | R31 scripts/runlog.py:95 | tests/acceptance/test_runlog.py:162 |
| tests/acceptance/test_runlog.py:163 | R32 scripts/runlog.py:73-78 | tests/acceptance/test_runlog.py:163 |

## Codegen, build, lint

- codegen: unset. build: unset.
- lint (`commands.lint`): pass at 44a61a5.
- No stage was skipped, and no acceptance spec was left unrun.

## Invariant check

Unchanged from implementer-5. This pass edits one test row only. State upgrades are never skipped: no template, state, or REPO.md field changed. Rules agree across agents: no prose changed. Merging stays gated: no gh calls were added. Plugin paths stay portable: no prompt calls changed.

## Unverified assumptions added

None.

## Defects fixed in code this ticket changes

- `test_gate_skip.py:test_each_reason_in_order` did not pin the rule 2 / rule 3 order: its spec-added row had no spec criterion. A reorder of the two rules now fails the `[spec-added]` row (break GR).

## Out-of-scope findings

None.

## Verdict
verdict: needs_review
tip: 44a61a5414d1c122d04001224fca59540ab455c8
