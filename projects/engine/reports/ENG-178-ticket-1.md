# ENG-178 ticket report

File: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md

Summary: Bug, component scripts (also touches bot), Milestone none, Priority medium, Risk high (the invariant "No owner answer is lost" guards the behavior, plus lock, request, and start ordering across the bot and `drive-loop.sh`; no criticalPaths entry), about 70 LOC, no dependencies. Cause (from reading the code, no RCA): `scripts/drive-loop.sh` exits 0 at the held-lock `--from-answer` branch and at both yield stops without leaving any deferred request, and `bot/run.py` `take_request` removes a request before the start that then exits at the lock. Fix: the loop re-leaves the drive request (same file `control.py` writes) in those three places; `take_request` leaves a request in place while a live interactive manager holds the project. Criteria cover the held-interactive start, both yield stops, a drive-kind holder and a normal end leaving no request, the sweep deferral and later start, status-failure fallback, the lock-appears-after-removal race, and the guide docs.

Diagram: a sequence diagram, grouped into read, act, and record phases (crosses bot, `drive-loop.sh`, `lock.sh`, and the request file).

Docs: `docs/guide.md` Answering questions from Discord; `docs/guide.md` Manager locks and the footer label.

Open questions: none.

Overlaps: ENG-174 (bot/) may touch `bot/run.py`; the ENG-178 change in `take_request` is small and local, so rebase conflicts are possible but not a content overlap I could confirm. `design/M2.md` (state dir, designer-owned) has a row that says the request is spent when an interactive manager takes the lock; it becomes stale, and the ticket lists it as out of scope.

Not run: the criterion-check step had no search or mutation criteria that name commands, so no scratch checkout was made. Lint: `ticket-lint.py --graph ... --spec` exited 0 after adding two Invariants entries it required.

Self-check (common.md): the ticket is high risk, so the low-ticket item self-check does not apply.

## Verdict
verdict: WRITTEN
ticket: /home/choin/git/code-factory/.claude/code-factory/projects/engine/tickets/ENG-178-drive-resume-after-interactive.md
risk: high
questions: 0
