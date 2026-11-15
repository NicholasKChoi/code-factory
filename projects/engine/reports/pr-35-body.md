## Summary
README.md and docs/guide.md now document `/code-factory:managers`. docs/guide.md gains a "Manager locks and the footer label" section: the per-project lease lock and its subcommands, what the managers table shows, taking over a lock, the prompt-footer label (idle and running forms, shown only in a repo with a state dir), and the hook that renews and ends this session's locks. `commands/manage.md` now names the prompt-footer label, not a status line, as the phase display. Non-goals: no code, script, or command behavior change; no lease or poll values documented.

## Merge risk
**low** - docs only; a revert fully undoes it, no public surface or critical path is touched.

## Review focus
No hotspots: prose-only change to four markdown files; claims were checked against `scripts/lock.sh`, `scripts/drive-loop.sh`, and `commands/manage.md`.

## Preview checks
- [ ] With the plugin loaded in a repo that has a state dir, open a session and run a manager: the prompt footer's mode list shows `◆ factory: ...` with the slug, mode, phase, and age, and `◇ factory: idle` when none runs. The host's footer rendering cannot be faked in tests.

## Reviewer guide
Reviewable change: +28/-2 LoC (all prose)
- [`docs/guide.md`](https://github.com/NicholasKChoi/code-factory/pull/35/files#diff-07fdd026b11c494c3b62c97f764f6939803c453389ebefd6b05e6f187d44859a) - new section on locks, the managers table, takeover, and the footer label; verify each statement against the scripts and hook.
- [`commands/manage.md`](https://github.com/NicholasKChoi/code-factory/pull/35/files#diff-4840ad7e18ecc310c0c737fea8fad3df576a8d9cc5c95c460fcd74afc64d3264) - one sentence naming the footer label as the phase display.
- [`README.md`](https://github.com/NicholasKChoi/code-factory/pull/35/files#diff-b335630551682c19a781afebcf4d07bf978fb1f8ac04c6bf87428ed5106870f5) - one quick-start line for `/code-factory:managers`.

## Invariants and scope
Invariants touched: none. Lock and takeover statements agree across guide.md, manage.md, and managers.md.

<!-- code-factory-stack -->
### Stack

Merge bottom-up (this PR marked `->`):

- -> #35

🤖 Generated with [Claude Code](https://claude.com/claude-code)
