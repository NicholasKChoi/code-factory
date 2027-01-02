---
description: Run one low-cost pass of a project with no manager session - records merged PRs, writes tickets for filed items, then takes ready tasks to PRs, and merges them when REPO.md autoMerge allows it.
argument-hint: "[<slug>]"
---

# code-factory: pass

Arguments: `$ARGUMENTS`: the project slug, optional when exactly one project is under `projects/`.

`start-pass.py` does all the work and its agents run as their own sessions. Do not load
`/code-factory:manage`, read state files, or do any of the pass yourself: this session's few steps are
what keeps a pass cheap.

Run this in the background, since a pass can take over an hour, and wait for it to finish without
polling. While it runs, change, commit, and push nothing in the state dir; the script commits its own.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/start-pass.py" <slug>
```

Then tell the user, in a few plain lines: what moved (`headline:`), each answer applied (`answer:`), a link to each PR opened or merged, the cost
(`cost:`, in dollars), and by exit code:

- 0: done. With `changed: no`, nothing was ready.
- 10: `reason:` names what waits. For a ticket that `failed its check again after a rewrite`, tell the user each `gap:` line
  in plain words, and that running this command again rewrites and checks it once more. The rest waits for a
  manager: say it in plain words, and that `/code-factory:manage <slug> run` handles it. When answered board
  items are all it names, give `/code-factory:manage <slug> answers` instead, then this command again. Do not start either yourself. For a `not merged #<n>:`
  line in the output, give the reason in plain words, and say that the user can merge that PR on GitHub, or fix the
  cause, and run this command again, which tries it again.
- 3: the `stopped:` line says why no pass ran.
- 1: `reason:`, and `limit:` when a usage limit stopped it.
- 2, or a denied call: show the message and stop.

A `finding:` line is a problem the ticket author or the spec check left out of a small ticket. List them, and say that
`/code-factory:plan <slug> <the problem>` writes a ticket for one.
