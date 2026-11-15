required: no

Each project's `checkpoint.json` gains an optional key per open PR, `openPRs.<PR>.headSha`: the PR's
head commit SHA as a string, the head the manager last recorded. The batch gate compares it with the
task branch tip to decide whether a reworked task with an open PR needs an update push. Absent means
unknown.

No state needs rewriting: when the key is absent for an open PR, the manager fills it once from
`gh pr view <n> --json headRefOid` on first read. Change nothing in `checkpoint.json` here, and keep
every existing `openPRs` entry and value (`rerunTally` included) as it is. Tell the owner that a
reworked task with an open PR is now pushed to that PR by tech-lead, which rewrites the PR body whole
(edits made to the body by hand are replaced).
