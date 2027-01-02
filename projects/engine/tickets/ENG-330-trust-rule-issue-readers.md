# ENG-330: Add the write-access trust rule and route every issue reader through it

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M8
- **Priority**: high
- **Risk**: high
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: `GET repos/<o>/<r>/collaborators/<login>/permission` answers a JSON object whose `permission` is `admin`, `write`, `read`, or `none` for a collaborator or member, and fails (HTTP 404/403) for a login it cannot resolve; `gh api` reports that failure as a non-zero exit, which `ghapi` raises as `GhError`; the `user.type` of a GitHub App account is `Bot`; the issue list and issue read return `author_association` and `user` on each issue
- **LOC estimate**: 320 (`trust.py` ~150, `ghapi.pages` ~10, callers in `discovery.py`, `brief.py`, `start-pass.py`, `run-pass.py` ~60, prompt edits ~40, allow rule)
- **Depends on**: none
- **On merge**: none
- **Source**: M8.1; design/M8.md C1 (Trust rule) and its Callers table

## Context

The repo is public, so any account can open an issue, and several scripts and prompts hand issue text to an agent. Today `brief.py` and `start-pass.py` each keep their own `WRITERS` filter on the issue's `author_association` tag alone, and `discovery.py`, `agents/discovery.md`, `commands/plan.md` and `run-pass.py` read every author. This ticket adds one gate, `scripts/trust.py`, and moves every issue reader behind it.

## Scope

New `scripts/trust.py` (stdlib only, a header stating the contract, as `ghapi.py` does):

- `Trust(repo)`, repo `<host>/<owner>/<name>`. `Trust.trusted(obj)` takes a GitHub REST issue, issue comment, review, or review comment. The first rule that holds decides, per design C1: `user` missing or `login` empty is untrusted; `user.type == "Bot"` is trusted; association `OWNER` is trusted; `MEMBER` and `COLLABORATOR` are trusted only when the permission lookup (`ghapi.get`, `collaborators/<login>/permission`) returns `admin` or `write`; every other association, missing or unknown included, is untrusted with no call. The lookup is made once per login per `Trust` object.
- Fail closed: a `GhError`, a passed deadline, or a permission answer with no string `permission` is untrusted, is cached for the object's life with no retry, and is counted in `Trust.failed` (int).
- `open_trusted_issues(repo, deadline=None) -> (list, int)`: the `ghapi.open_issues` dicts that are trusted, in the same order, and the count left out. A `GhError` from the listing itself propagates.
- CLI (stdout only; repo from FACTORY_DIR REPO.md `host` and `repo` through `link.read_repo_md`):
  - `trust.py issue <FACTORY_DIR> <n>`: exit 0 and one JSON line `{number, title, labels: [names], body, state}` for an open issue (not a PR) by a trusted author; exit 3 and `untrusted: #<n> opened by someone without write access` or `not open: #<n>` (a PR or a closed issue) on stdout; exit 1 with the message on stderr for a gh or REPO.md failure; exit 2 on usage.
  - `trust.py check <host/owner/repo> <login> <association> [<type>]`: exit 0 and `trusted`, or exit 3 and `untrusted`; a lookup failure is untrusted; exit 2 on usage.

`scripts/ghapi.py`: a public `pages(repo, path, deadline=None) -> [dict]`, the `key=None` form of the private `_pages`. Update the module header's Contract block. `_pages` keeps its `key` argument for the check-run and status readers; `pages` is how trust.py and a later ticket read comment lists.

Callers (each stops reading issue text around the gate):

- `scripts/discovery.py`: `uncovered` lists only trusted issues, numbers unchanged on stdout, and prints one stderr line `discovery.py uncovered: <k> issues by authors without write access left out` when k > 0. `new_issue` (used by `due`) compares the watermark with the highest trusted open issue only, and a failure stays `False`. Its local `open_issues` helper returns the trusted dicts' numbers instead of `ghapi.list_open_issues`. Update the module header line about how issues are read.
- `scripts/brief.py` `issues_part`: `open_trusted_issues` replaces the `WRITERS` filter; the "opened by people without write access" count is its second value; remove `WRITERS`.
- `scripts/start-pass.py` `issue_text`: `Trust.trusted(issue)` replaces `WRITERS`; the existing Stopped messages stay; remove `WRITERS`.
- `scripts/run-pass.py` `_ticket_inputs`, the `item` prompt line: name `trust.py issue` (with the factory dir and the issue number) in place of `gh api repos/.../issues/<n>`, and say to leave out an issue it refuses.
- `agents/discovery.md` Issues: read each listed issue with `trust.py issue`, skip one that exits 3, and report the stderr count from `uncovered` as `untrusted issues: <k>`. Keep the rest of the bullet (watermark rule) as is.
- `commands/plan.md` step 1: run `trust.py issue "$FACTORY_DIR" <n>`; on exit 3 tell the user and stop, and the user can describe the work in their own words.
- `scripts/allow.py`: an allow rule for `trust` (the same shape as the `discovery` entry), so the agents' calls are not prompted; `tests/acceptance/test_allow_coverage.py` passes.

Tests (the shared fake is `tests/acceptance/ghstub.py`): extend it with issue, issue-comment, and permission answers, each carrying `user` and `author_association`. `stub_issues` keeps its call signature and by default makes each listed issue trusted (owner-authored), so existing discovery and model tests that pin issue numbers keep their expected values; a case about trust names its authors. Existing tests that depend on the change (examples: `test_discovery.py`, `test_discovery_model.py`, `test_brief.py`, `test_start_pass.py`, `tests/acceptance/models/discovery.json`): a test of the changed behavior gets the new expected value; any other keeps its expected value and trusts its issues in its setup. Add `tests/acceptance/test_trust.py`.

Docs and comments the change makes untrue (search found these; the implementer fixes each): `scripts/discovery.py` header ("Issues are read over REST ..."), `scripts/ghapi.py` header Contract, the `agents/discovery.md` Issues bullet, the `commands/plan.md` step 1 command, the `run-pass.py` prompt line, and `pipelines/discovery.md` (the `standalone` row's "open GitHub issues" source, the sentence saying `standalone` is due as soon as an open issue is numbered above its watermark, and the `uncovered` usage comment "open issues above <above> ..."): each must say trusted (write-access) issues only. The search of `docs/`, `README.md`, and `references/` for `write access`, `author_association`, and `WRITERS` found none; the general mentions of "open issues" as a discovery source elsewhere in `docs/` and `README.md` stay true and are not edited. (respec 1)

**Out of scope:** `pr-comments.py` and `agents/retro.md` (another ticket, C2); `commands/init.md` review-comment mining (stays reading every author); the answer log, triage, auto-accept, and drive digest; any REPO.md setting to turn trust off.

## Diagrams

```mermaid
flowchart LR
  GH[GitHub REST] -->|issues, permission| T[trust.py]
  T -->|trusted issues + left-out count| D[discovery.py uncovered / due]
  T -->|trusted issues + count| B[brief.py issues_part]
  T -->|trusted? per issue| S[start-pass.py issue_text]
  T -->|issue JSON or exit 3| A[agents/discovery.md, commands/plan.md, run-pass prompt]
```

## Acceptance criteria

- [ ] `Trust.trusted` decides each design C1 row: a test per row uses one author each (no `user` or empty `login`; `Bot`; `OWNER`; `MEMBER` or `COLLABORATOR` with permission `write` or `admin`; `MEMBER` or `COLLABORATOR` with `read` or `none`; each of `CONTRIBUTOR`, `FIRST_TIME_CONTRIBUTOR`, `NONE`, a missing and an unknown association). The test fails if an association tag alone makes a `MEMBER` with `read` permission trusted, and fails if `OWNER` or a Bot triggers a permission call.
- [ ] A permission call that fails, or answers without a string `permission`, gives untrusted and raises `Trust.failed`; the same login asked again makes no second call. A passed deadline is untrusted, not an exception.
- [ ] Two issues by the same member make exactly one permission call (the stub's call log shows it).
- [ ] `open_trusted_issues` returns the trusted dicts in listing order and the left-out count, and a failing listing raises `GhError`.
- [ ] `trust.py issue` exits 0 with the one JSON line for an open trusted issue, 3 with the `untrusted:` line for an untrusted author, 3 with the `not open:` line for a PR and for a closed issue, 1 with a stderr message when gh fails, and 2 on bad usage. `trust.py check` exits 0 or 3 with `trusted` or `untrusted` per the rows above and treats a failed lookup as untrusted.
- [ ] `discovery.py uncovered` prints only trusted issue numbers above the watermark that nothing names, with the stderr count line when some were left out and no such line when none were; a test fails if an untrusted issue number is printed or the stderr line is missing.
- [ ] `discovery.py due` does not make `standalone` due for an untrusted issue numbered above the watermark, and does for a trusted one; a gh failure still gives not-due.
- [ ] `brief.py` lists only trusted issues and shows the count of the others as "opened by people without write access"; an issue by a `MEMBER` whose permission is `read` is counted there, not listed.
- [ ] `start-pass.py --issue <n>` stops with the existing "without write access" message for an untrusted author, including a `MEMBER` whose permission is `read`, and proceeds for a trusted one.
- [ ] Removing `WRITERS` leaves no reference: `brief.py` and `start-pass.py` still import and run their tests.
- [ ] The prompt text the `item` branch of `_ticket_inputs` builds names `trust.py issue` and no longer tells the ticket agent to read the issue with `gh api`; a test reads the built prompt lines (wording left to the implementer).
- [ ] `agents/discovery.md` Issues, `commands/plan.md` step 1, and `run-pass.py` agree: each reads an issue only through `trust.py issue` and handles exit 3 by leaving the issue out (discovery) or stopping (plan). Review reads the three statements together.
- [ ] `ghapi.pages` returns every object across pages and raises `GhError` for an answer that is not a list of objects; the existing `ghapi` tests keep their assertions.
- [ ] `tests/acceptance/test_allow_coverage.py` and `test_load_budget.py` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2027-01-01

- Underspecified: the doc search skipped `pipelines/`, so `pipelines/discovery.md` would stay stale.
- Changed: Scope now lists the three statements in `pipelines/discovery.md` to update.
- Branch work: none yet; all criteria unchanged.

## Rework 1 - 2027-01-02 (review)
Source: reports/ENG-330-review-6.md; passed tips: none; bounced tip: d66c60ecd57ab20dc42676e54c80f0e02228160f

### Required fixes
- [x] tests/acceptance/test_trust.py:109 - Add the missing claim row to the Mutation checks of the next implementer report: `| claim tests/acceptance/test_trust.py:109 a failing listing raises | T listing GhError swallowed (found = []) | tests/acceptance/test_trust.py:111 |`. The break must be recorded as failing on :111 at the tip under review. No code change.
