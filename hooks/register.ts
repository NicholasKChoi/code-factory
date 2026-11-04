import type { Register } from 'claude-code'

// Status line entry for code-factory managers running on this session's repo.
// Reads the locks scripts/lock.sh writes (`lock.sh status` also drops dead ones).

type Lock = {
  slug?: string
  repo?: string
  kind?: string
  mode?: string
  phase?: string
  updatedEpoch?: number
}

const POLL_MS = 10_000

function age(seconds: number): string {
  if (seconds < 90) return `${Math.max(0, Math.round(seconds))}s`
  if (seconds < 5400) return `${Math.round(seconds / 60)}m`
  return `${Math.round(seconds / 3600)}h`
}

function parse(line: string): Lock | undefined {
  try {
    return JSON.parse(line) as Lock
  } catch {
    return undefined
  }
}

export const register: Register = on => {
  let repo: string | undefined
  let last: string | undefined

  on('session.start', async ($, e, next) => {
    const started = await next(e)
    try {
      const git = await $.process.run(
        ['git', '-C', e.cwd, 'rev-parse', '--path-format=absolute', '--git-common-dir'],
        { timeoutMs: 5000 },
      )
      if (git.exitCode === 0) repo = git.stdout.trim().replace(/\/[^/]+\/?$/, '')
    } catch {
      repo = undefined
    }
    if (repo === undefined) return started

    const lockSh = `${$.plugin.root}/scripts/lock.sh`
    const poll = async () => {
      let text: string | undefined
      try {
        const ran = await $.process.run(['bash', lockSh, 'status'], { timeoutMs: 8000 })
        const now = (await $.clock.now()) / 1000
        const mine = ran.stdout
          .split('\n')
          .map(parse)
          .filter((l): l is Lock => l !== undefined && l.repo === repo)
        if (mine.length > 0) {
          const each = mine.map(l => {
            const parts = [`${l.slug ?? '?'} ${l.mode ?? l.kind ?? ''}`.trim()]
            if (l.phase) parts.push(l.phase)
            if (l.updatedEpoch) parts.push(`${age(now - l.updatedEpoch)} ago`)
            return parts.join(' · ')
          })
          text = `manager: ${each.join('  |  ')}`
        }
      } catch {
        text = undefined
      }
      if (text !== last) {
        last = text
        $.ui.status(text)
      }
    }

    await poll()
    $.clock.every(POLL_MS, poll)
    return started
  })
}
