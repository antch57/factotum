// The factotum bar: a row above the prompt with the client on the left and the
// connectors with their state on the right. Config comes from FACTOTUM_BAR.
const WORDS = { connected: 'ok', 'needs-auth': 'reauth', failed: 'not connected' }
const MAX_NAMES = 4
const CHECK_EVERY_MS = 60_000

let bar = null
let states = {}
let running = false
let timer = null

export function connectorText(connectors, words) {
  if (!connectors.length) return ''
  const shown = connectors.slice(0, MAX_NAMES).map(n => (WORDS[words[n]] ? n + ' ' + WORDS[words[n]] : n))
  const more = connectors.length > MAX_NAMES ? ' +' + (connectors.length - MAX_NAMES) + ' more' : ''
  return 'connectors: ' + shown.join(', ') + more
}

async function check($) {
  if (running || !bar) return
  running = true
  try {
    const out = await $.process.run(bar.check)
    const parsed = JSON.parse(out.stdout)
    states = parsed && typeof parsed === 'object' && !Array.isArray(parsed) ? parsed : {}
  } catch {
    states = {}
  } finally {
    running = false
  }
  try {
    await $.ui.invalidate('ui.render')
  } catch {}
}

async function start($) {
  if (timer) timer.cancel()
  timer = null
  bar = null
  states = {}
  try {
    const parsed = JSON.parse(await $.env.get('FACTOTUM_BAR'))
    if (parsed && parsed.client && Array.isArray(parsed.check)) {
      bar = { client: String(parsed.client), connectors: (parsed.connectors || []).map(String), check: parsed.check }
    }
  } catch {
    bar = null
  }
  if (!bar) return
  if (!bar.connectors.length) return
  check($).catch(() => {})
  timer = $.clock.every(CHECK_EVERY_MS, () => check($).catch(() => {}))
}

export function register(on) {
  on('session.start', async ($, e, next) => {
    await start($)
    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (!bar) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const right = connectorText(bar.connectors, states)
    const children = [Box({ flexShrink: 0, children: [Text({ children: ['factotum: ' + bar.client] })] })]
    if (right) children.push(Text({ dimColor: true, wrap: 'truncate-end', children: [right] }))
    return Box({ flexDirection: 'row', justifyContent: 'space-between', children })
  })
}
