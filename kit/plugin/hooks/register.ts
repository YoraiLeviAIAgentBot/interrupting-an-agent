import type { Register } from 'claude-code'

// Watches one file. Its content is "now|words" (break in) or "next|words" (wait for the next step).
// session.py replaces this path with the one of its own test folder.
const BOX = '/path/to/test-folder/in.txt'

export const register: Register = on => {
  let running: string | undefined // the id of the turn that is running, if any
  let busy = false
  on('turn.start', ($, e, next) => { if (e.agentId === undefined) running = e.turnId; return next(e) })
  on('turn.complete', ($, e, next) => { if (e.agentId === undefined) running = undefined; return next(e) })
  on('session.start', async ($, e, next) => {
    const result = await next(e)
    $.ui.status('interrupt: listening')
    $.clock.every(200, async () => {
      if (busy || !(await $.fs.exists(BOX))) return
      busy = true
      try {
        const raw = String(await $.fs.read(BOX)).trim()
        await $.fs.remove(BOX)
        const how = raw.slice(0, raw.indexOf('|'))
        const text = raw.slice(raw.indexOf('|') + 1)
        if (how === 'now' && running !== undefined) {
          await $.turn.abort({ turnId: running }) // stops the thinking
          running = undefined
        }
        void $.prompt.submit(how === 'next' ? { text, wait: false } : { text })
      } catch (err) { $.ui.status('interrupt failed: ' + String(err).slice(0, 80)) }
      busy = false
    })
    return result
  })
}
