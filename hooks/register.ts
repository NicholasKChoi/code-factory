import { atom, read, update } from 'claude-code'
import type { Register } from 'claude-code'

// A dim label in the prompt footer's mode list for code-factory managers on this
// session's repo: each running manager's mode, phase, and last update; with none running, what
// `drive-end.py footer` prints (a stopped drive, open board items) when it prints anything, else
// idle while the question bot runs and disconnected while it does not.
// Reads the locks scripts/lock.sh writes. Shown only in repos that have a code-factory state dir.
// It also keeps this session's manager locks alive: lock.sh locks are leases, renewed on every poll
// (in any repo, since /code-factory:init can create the state dir mid-session) and ended with the
// session.

type Lock = {
  slug?: string
  repo?: string
  kind?: string
  mode?: string
  phase?: string
  updatedEpoch?: number
}

const POLL_MS = 10_000
const IDLE = '◇ factory: idle'
const DISCONNECTED = '◇ factory: disconnected'
const RUNNING = '◆ factory:'

const label = atom({ plugin: 'code-factory', key: 'manager' } as const, null)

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

function clip(text: string, max: number): string {
  return text.length > max ? `${text.slice(0, max - 1)}…` : text
}

// plugin.py, not this hook, picks <name>.py or <name>.sh at each run: no test runner here runs
// TypeScript, and plugin.py's choice is tested.
function scriptCmd(root: string, name: string): string[] {
  return ['python3', `${root}/scripts/plugin.py`, 'exec', name]
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    const started = await next(e)
    const root = $.plugin.root
    // The code repo and state dir when the repo has a code-factory state dir; undefined otherwise.
    // Re-checked on every poll until found, since /code-factory:init can create the state dir
    // mid-session.
    const locate = async (): Promise<{ repo: string; state: string } | undefined> => {
      try {
        const git = await $.process.run([...scriptCmd(root, 'code-repo'), e.cwd], {
          timeoutMs: 5000,
        })
        if (git.exitCode !== 0) return undefined
        const loc = await $.process.run(scriptCmd(root, 'locate'), {
          cwd: e.cwd,
          timeoutMs: 5000,
        })
        const state = loc.stdout.trim()
        if (loc.exitCode !== 0 || state === '' || !(await $.fs.exists(`${state}/REPO.md`))) {
          return undefined
        }
        return { repo: git.stdout.trim(), state }
      } catch {
        return undefined
      }
    }
    // The full label `drive-end.py footer` prints; undefined when it prints nothing or fails.
    const waiting = async (state: string, disconnected: boolean): Promise<string | undefined> => {
      try {
        const args = ['python3', `${root}/scripts/drive-end.py`, 'footer', state]
        if (disconnected) args.push('--disconnected')
        const ran = await $.process.run(args, { timeoutMs: 5000 })
        const out = ran.stdout.trim()
        return ran.exitCode === 0 && out !== '' ? out : undefined
      } catch {
        return undefined
      }
    }
    let where = await locate()
    if (where === undefined) await update($, label, () => null)

    const poll = async () => {
      try {
        // Read the ID each time: /clear starts a new session in the same process.
        await $.process.run([...scriptCmd(root, 'lock'), 'renew', await $.session.id()], {
          timeoutMs: 8000,
        })
      } catch {
        // the next poll retries; the lease outlasts several misses
      }
      if (where === undefined) where = await locate()
      if (where === undefined) return
      const { repo, state } = where
      let text = IDLE
      try {
        // No question bot process: nothing answers board questions or starts drives.
        const bot = await $.process.run([...scriptCmd(root, 'question-bot'), 'status'], {
          timeoutMs: 8000,
        })
        if (bot.exitCode === 0 && /^not running$/m.test(bot.stdout)) text = DISCONNECTED
      } catch {
        // keep idle: a failed check is not evidence the bot is down
      }
      const resting = text
      try {
        const ran = await $.process.run([...scriptCmd(root, 'lock'), 'status'], {
          timeoutMs: 8000,
        })
        if (ran.exitCode !== 0) throw new Error('lock status failed')
        const now = (await $.clock.now()) / 1000
        const mine = ran.stdout
          .split('\n')
          .map(parse)
          .filter((l): l is Lock => l !== undefined && l.repo === repo)
        if (mine.length > 0) {
          const each = mine.map(l => {
            const parts = [`${l.slug ?? '?'} ${l.mode ?? l.kind ?? ''}`.trim()]
            if (l.phase) parts.push(clip(l.phase, 40))
            if (l.updatedEpoch) parts.push(age(now - l.updatedEpoch))
            return parts.join(' · ')
          })
          text = `${RUNNING} ${each.join(', ')}`
        } else {
          text = (await waiting(state, resting === DISCONNECTED)) ?? resting
        }
      } catch {
        text = resting
      }
      await update($, label, () => text)
    }

    await poll()
    $.clock.every(POLL_MS, poll)
    return started
  })

  on('session.end', async ($, e, next) => {
    try {
      const ms = Math.min(3000, next.budget.remainingMs - 500)
      if (ms > 0) {
        await $.process.run([...scriptCmd($.plugin.root, 'lock'), 'end', e.sessionId], {
          timeoutMs: ms,
        })
      }
    } catch {
      // the lease lapses on its own within a minute
    }
    return next(e)
  })

  on('ui.render', { component: 'SessionMode' }, async ($, e, next) => {
    const text = await read($, label)
    return text === null ? next(e) : next({ ...e, props: { ...e.props, modes: [...e.props.modes, text] } })
  })
}
