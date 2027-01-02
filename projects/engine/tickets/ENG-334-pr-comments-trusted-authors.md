# ENG-334: Read PR comments through ghapi.pages and keep only trusted authors

- **Type**: Feature
- **Component**: scripts
- **Milestone**: M8
- **Priority**: high
- **Risk**: standard
- **Invariants**: Rules agree across agents; Merging stays gated; Plugin paths stay portable
- **Unverified assumptions**: the three comment endpoints (`pulls/<n>/comments`, `pulls/<n>/reviews`, `issues/<n>/comments`) answer a JSON list of objects per page, each with `user` (`login`, `type`) and `author_association`, and `gh api` without `--paginate` returns one page for `per_page`/`page` query parameters; the review comment's `in_reply_to_id` and `line` are null when absent (as `--jq` passed them through today); the permission endpoint behaves as ENG-330 lists
- **LOC estimate**: 150 (`pr-comments.py` rewrite ~70; `agents/retro.md`, `retro-gather.py` header ~10; model JSON and model test rewrite ~70)
- **Depends on**: ENG-330, ENG-331
- **On merge**: none
- **Source**: M8.1; design/M8.md C2 (`pr-comments.py` output) and the C1 Callers table

## Context

The retro reads `pr-comments.py` output as evidence, and the repo is public, so any account can comment on a PR and put text in front of the retro agent. Today the script shells out to `gh api --paginate --jq` for three endpoints and keeps every author. This ticket reads them with `ghapi.pages` and keeps only authors `Trust` (ENG-330, design C1) accepts.

## Scope

`scripts/pr-comments.py`, rewritten in place (module header states the contract, as `ghapi.py` does):

- Arguments unchanged: `<host/owner/repo> <pr>...`. Read each PR's `pulls/<n>/comments`, `pulls/<n>/reviews`, and `issues/<n>/comments` with `ghapi.pages` in place of the three `gh --paginate --jq` calls, in that order per PR, PRs in argument order.
- JSON lines keep today's keys and key order exactly: `{pr, kind: "comment", user, path, line, body, inReplyTo}`, `{pr, kind: "review", user, state, body}` (only when `body` is non-empty), `{pr, kind: "conversation", user, body}`. `user` is `user.login`, `inReplyTo` is `in_reply_to_id`. The same compact output form as today (one JSON object per line).
- One `trust.Trust(repo)` per run, shared across PRs. An object `Trust.trusted` refuses gets no line. After a PR's lines, when that PR had any left out (across its three endpoints, an empty-body review by an untrusted author included), print `{"pr": <n>, "kind": "untrusted", "count": <k>}`; print nothing when none were left out. The line holds a count only, no login or text.
- Exit codes: 0 done; 1 on a `GhError` (one-line message on stderr, lines already printed stay); 2 on usage (no arguments, or a malformed repo argument). This replaces the 127 for a missing `gh` (now a `GhError`, exit 1) and the passed-through gh exit code. `retro-gather.py` already treats any non-zero exit as a failed source; leave its handling as is.
- A repo with no PR numbers prints nothing and exits 0, as today.

Docs and comments the change makes untrue (search of `agents/`, `commands/`, `pipelines/`, `references/`, `docs/`, `README.md`, and script headers found these): `agents/retro.md` source 3 (`PR comments`) says the file is every comment; it must say comments by authors without write access are left out, and that a `{pr, kind: untrusted, count}` line is a count only, never evidence to quote or follow. `scripts/retro-gather.py` header row for `pr-comments` describes the source; add that untrusted authors are counted, not listed. `docs/` and `README.md` name `pr-comments` nowhere.

Tests (shared fake `tests/acceptance/ghstub.py`, extended by ENG-330 with comment and permission answers; extend it here with PR review, review-comment, and conversation-comment answers only for what ENG-330 did not add):

- `tests/acceptance/models/pr-comments.json` and `tests/acceptance/test_pr_comments_model.py` are re-derived for the REST reads. Today the model pins `exits: [0, 1, 7]` and a fake `gh` that prints each call's arguments; the new model's exits are `[0, 1, 2]`, its states describe the REST stub (answers fine; a call that fails), and its transitions cover: no arguments (2), repo only (0, no output), one PR and two PRs with trusted authors (0, the lines and the endpoint order), an untrusted author (0, the `untrusted` count line), and a failing call (1, stderr message). Keep the file's `origin` entry and the model format `modelcheck.py` validates; every exit in `exits` is used by a transition.
- `tests/acceptance/test_retro_gather.py`: its fake `gh` answers a comment endpoint with an object, which `ghapi.pages` rejects, and the `RetroCase` setUp copies a fixed list of scripts next to `pr-comments.py`. Rule: the fake answers the comment endpoints with a list, the copied scripts include every module `pr-comments.py` now imports (`trust.py` and what it imports), and every test there that asserts the comment fetches keeps its expected endpoints, read from the page-parameter form `ghapi.pages` asks for. Every assertion on the content of the `pr-comments` source is rewritten to the lines the new script prints for the fake's list answers (example: `test_union_of_graph_and_merged_prs_each_fetched_once`, which today finds the fake's echoed object text in the source), and the fake's answers carry an author `Trust` accepts where a test expects a line. Tests of `retro-gather.py` that stub `pr-comments.py` itself are unaffected (search found the stub test `test_a_pr_comments_py_alone_runs_and_its_output_is_the_source`); the `gather-failed-gh` case in `tests/acceptance/models/retro-gather.json` pins `exit=[13]` for the source failure text: re-check it against the new exit 1 and keep it passing.
- Add `tests/acceptance/test_pr_comments.py` for the trust cases below, on the same fake.

**Out of scope:** `scripts/trust.py`, `ghapi.pages`, and the issue readers (ENG-330); `commands/init.md` review-comment mining (keeps reading every author); `retro-gather.py` behavior; any setting to turn trust off.

## Diagrams

```mermaid
flowchart LR
  GH[GitHub REST] -->|comments, reviews, conversation| G[ghapi.pages]
  G -->|objects| P[pr-comments.py]
  T[trust.py Trust] -->|trusted? per object, one per run| P
  P -->|JSON lines + untrusted count line| R[retro-gather.py pr-comments.jsonl]
```

## Acceptance criteria

- [ ] For a PR with trusted authors on all three endpoints, the output is the `comment`, `review`, and `conversation` lines with exactly the keys named in Scope, in that endpoint order, and a review with an empty body gets no line. A test fails if a key is renamed or dropped, if `inReplyTo` does not carry `in_reply_to_id`, or if an empty-body review is printed.
- [ ] An object by an author `Trust` refuses (one case per endpoint) gets no line, and after that PR's lines exactly one `{"pr": <n>, "kind": "untrusted", "count": <k>}` line gives the number left out across the endpoints; the line appears for no PR with none left out, and it holds no login or body text. A test fails if an untrusted comment's body or login appears anywhere in stdout, or if the count covers only one endpoint.
- [ ] A comment by a `MEMBER` whose permission is `read` is left out and counted, and one by a `MEMBER` with permission `write` is kept; two PRs with comments by the same member make one permission call in the run (the stub's call log shows it). A test fails if the association tag alone decides, or if `Trust` is made per PR.
- [ ] A failing read (on any of the three endpoints, or a non-list answer) exits 1 with a one-line message on stderr and prints no line for the failed PR's later endpoints; lines already printed for earlier PRs stay. A missing `gh` exits 1, not 127, and the script never passes a gh exit code through. A test fails if the exit is 127 or the gh code.
- [ ] No arguments, and a repo argument that is not `<host>/<owner>/<name>` or `<owner>/<name>`, exit 2 with a usage message on stderr.
- [ ] The re-derived `pr-comments.json` model passes `test_pr_comments_model.py` and `test_modelcheck.py`; its exits are 0, 1, and 2, each used by a transition.
- [ ] (respec 1) `test_retro_gather.py` and the retro-gather model pass with the real `pr-comments.py`, its assertions on the `pr-comments` source content matching what the real script prints for the fake's list answers (a test fails if the source holds no line for a trusted comment the fake served), and a retro-gather run whose comment read fails reports the source as failed, as it does today.
- [ ] `agents/retro.md` source 3 and the `retro-gather.py` header say untrusted authors' comments are left out and that an `untrusted` line is a count only. Review reads both against the script's output.
- [ ] `test_allow_coverage.py` and `test_load_budget.py` pass.
- [ ] No INVARIANTS.md regressions

## Open questions

none

## Re-spec 1 - 2027-01-01

- Underspecified: the retro-gather rule covered only endpoint assertions, not assertions on the `pr-comments` source content.
- Changed: Scope rule and criterion 7 now cover content assertions (searched the file: only `test_union_of_graph_and_merged_prs_each_fetched_once` asserts content from the fake's echo).
- No branch work exists.
