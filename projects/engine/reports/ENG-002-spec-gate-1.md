# ENG-002 spec-gate report 1

Ticket: tickets/ENG-002-acceptance-cases-lock-graph-discovery.md. Base: origin/main (d0b15a2). ENG-001 has no branch yet, so its fixture was read from its ticket and design/M1.md "Harness".

**Verdict: NEEDS_SPEC** (two small gaps, both fixable by editing the ticket)

## Gaps

1. Acceptance criteria, `test_discovery.py` bullet - "the `docs` case first records a run and asserts the interval has not passed or has" is self-contradictory. An implementer would guess. The SHA rule alone decides only when the interval has passed. `record` stamps `at` as now, and the shortest interval unit is `m` (60 s), so the test has to backdate `at` in `discovery.json`. Proposed fix: "the `docs` case records a run, backdates `at` in `discovery.json` past the interval and asserts `docs` is not printed while the base SHA equals the recorded `sha`. It then advances the base on origin and asserts `docs` is printed." Also say each case checks only the scanner it is about, since `standalone` and `milestone` stay due and decide the exit code.

2. Scope item 1 / criteria 1 and 3, `Scratch.run(env=...)` semantics - the ticket sets owners per call through `run(env=...)`, but the design contract only says `env: dict | None`. It does not say whether the dict overlays `Scratch.env` or replaces it. If it replaces, `XDG_STATE_HOME` is lost and `lock.sh` writes to the real `~/.local/state/code-factory`, which the criteria forbid. The only isolation check is "nothing is written under the real `~/.local/state`", which a reviewer cannot confirm by observation. Proposed fix: (a) Scope states "read `run`'s `env` handling at ENG-001's tip. If it replaces, pass `{**s.env, ...}`; do not change `fixture.py`." (b) Add a test-observable criterion: after an acquire, a lock file exists under `<s.env XDG_STATE_HOME>/code-factory`. It can also be a `setUp`-level assertion in the lock test file. This also covers the "no owner exits 2" case, which has to blank `CLAUDE_CODE_SESSION_ID` (the fixture sets it).

## Checks passed

- Grounded scope: `scripts/lock.sh`, `graph.sh` and `discovery.sh` exist and behave as the cases describe. The `lock.sh` exit codes are 0, 2 and 3. `graph.sh` archive writes the header once and refuses a live dependent. `discovery.sh` due exits 0 or 1, and `record` of an unknown scanner exits 1. The `docs` SHA rule and the `standalone` gh rule are as stated. `tests/` does not exist yet and ENG-001 creates it. `fixture.py` names match the design contract.
- Existing tests: `bot/tests` does not reference these scripts. No test depends on what the ticket changes. The Scope rule for existing tests is stated.
- Invariants `none` is right: the files are tests only, and none of the `Paths:` globs match `tests/**`.
- Contracts: `add_row(**cells)`, `stub_gh(stdout, code)` and `ScratchCase.s` match the design.
- Dependencies and size: depends on ENG-001, about 350 test lines. Harness-only tickets may stack per design M1.2. No overlap: ENG-004's `clean` only calls `graph.sh list` and `archive`, and does not change them.
- On merge: the exemplars item matches the design ("the ticket that adds `test_lock.py` carries the `exemplars` item").
- Risk `standard` is right: tests only, `criticalPaths` `lock.sh` is unchanged.
- Docs: README and `docs/guide.md` mention acceptance only as a pipeline gate, so nothing is stale. Input validation does not apply. Unverified assumptions `none` is fine: `gh` is the local stub and `git fetch origin` hits the local bare origin.
- Open questions: none.

## Notes

- The lapsed-lease case can use `CODE_FACTORY_LOCK_LEASE=0` per call or a lock file with an old `renewedEpoch`. Either works, so it is left to the implementer.
- Criterion "nothing written under the real ~/.local/state, `.git`, or network" is copied from ENG-001. Once gap 2 is fixed it needs no more.
