# Tech-lead gate: ENG-011 (batch ENG-011-ENG-011)

Decision: no blockers and no untested hotspots. I opened one draft PR (new).

## PR

- https://github.com/NicholasKChoi/code-factory/pull/53
  - base `main`, head `eng-011-rework-push-owner`
  - new PR, pushed head bb94e043e6ef7f9156282c1f0fde46766b5e1c4c
  - The push was a plain fast-forward that created the branch on origin.
  - `gh pr edit --body-file` failed with the Projects (classic) GraphQL deprecation error, as in earlier runs. I set the body through `gh api -X PATCH .../pulls/53 -F body=@file` instead.
  - Verified after the edit: draft is true, base is `main`, head SHA matches.

## Merge risk
**medium** - changes the state file format (a new optional `checkpoint.json` key, migration 006, `stateVersion` 6). The key is backward-compatible because a missing value is filled when it is first read, and a revert undoes the change.

## Review focus
No hotspots: the change is prompt prose with no executable logic for a test to pin. The riskiest paths (recovery after a non-fast-forward rejection, starting babysitting once per stack) were each reworked through dedicated review rounds.

## Reviewed

- **Commit range:** origin/main 0047ee1..bb94e04 (4 commits).
- **Files:** `commands/manage.md` (+41/-17), `agents/tech-lead.md` (+32/-15), `migrations/006-pr-head-sha.md` (+12), `docs/guide.md` (+2/-2), `templates/REPO.md` (+1/-1), `CHANGELOG.md` (+14). Reviewable change is +88/-35, excluding the CHANGELOG.
- **Invariants:**
  - Rules agree: checked `agents/babysitter.md`, `agents/rebase.md`, `agents/implementer.md:101`, `references/common.md:73`, README, and pipelines. None contradicts the new rule.
  - Merging stays gated: pushing a branch is not create, ready, or merge, and Auto-merge reads the body's merge risk, which is rewritten on an update.
  - State upgrades: migration 006 plus the `stateVersion` 6 bump. The state CONTEXT.md line 31 already names `openPRs.<PR>.headSha`.
  - Plugin paths: still `${CLAUDE_PLUGIN_ROOT}`.
- **Other checks:** no open question was answered (PROJECT.md has none open, and the body-rewrite decision is recorded in the ticket as the owner's). No security or concurrency surface.

## Non-blocking notes (follow-ups for BACKLOG.md)

1. **An update task inside an open stack waits on the PR below it** (`commands/manage.md:729-733`, step 1).
   - **Gap:** an update task joins a batch only when its dependencies are in the batch or `integrated`. A reworked PR whose lower PR is still open (`in_review`) is not batched until that PR merges.
   - **Dead end:** when the lower PR merges, Rebases force-pushes a rewritten `origin/<upper>`. The local task branch, with its rework commits on the old base, has diverged from it. Tech-lead's plain push is then rejected (a human-stop), and `checkout.sh task` would exit 4 on that checkout.
   - **Impact:** it fails safe (no wrong push) but stalls. In this repo, `autoMerge.maxMergeRisk: high` merges the lower PRs before babysit moves up, so the gap mainly affects repos whose PRs wait for a human.
   - **Direction:** let an update task batch when its dependencies are `in_review` with their recorded heads unchanged. Or rebase the local task branch onto the rewritten origin branch before the gate.
2. **A stale merge risk after a non-fast-forward rejection** (`agents/tech-lead.md` step 3 with `commands/manage.md:765-769`).
   - **Gap:** update PRs pushed before the rejection have new heads but keep their old bodies, because bodies are set in step 5. The manager then sets them `in_review` and babysits them. Auto-merge reads the old body's merge risk.
   - **Impact:** in a repo with `maxMergeRisk` below `high`, an update that raised the risk could be auto-merged under the old rating. It is rare: it needs a rejection, an update below the rejected branch, and a risk increase.
   - **Direction:** tech-lead writes the body of each already-pushed update before it stops. Or the manager does not auto-merge those PRs until a clean update run.
3. **`gh pr edit --body-file` fails here.**
   - **Problem:** it fails with the GraphQL Projects (classic) deprecation error. The new update path (`agents/tech-lead.md` step 5) depends on that command, so every update run will hit the error.
   - **Direction:** name the REST fallback (`gh api -X PATCH repos/<repo>/pulls/<n> -F body=@<file>`) in the prompt.
4. **The reconcile assumption only holds before rework commits land.**
   - **Limit:** the ticket assumes `checkout.sh task` reconciles onto a moved origin, and it does so only when the move happens before rework commits land (`scripts/checkout.sh:347-367`: fast-forward, or reset with no local-only commits). If origin moves after the rework commits exist, the result is exit 4 or a rejected push, which is a human-stop, not data loss. Tech-lead step 3's "a plain push still suffices" is true only in that order.
5. **A branch commit subject carries the ticket id** ("Tighten ENG-011 changelog entry", bb94e04).
   - **Fix:** a squash merge discards it if the squash message is taken from the PR title, so no action is needed unless the merge keeps commit subjects.

## Cleanup

The scratch checkout `tech-lead-ENG-011-ENG-011` is removed after this report is written (result below in the handback).
