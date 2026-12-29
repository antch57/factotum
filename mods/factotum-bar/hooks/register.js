// The factotum bar: the client and its connectors' state. In the fullscreen
// terminal it is a cell in the bottom-right corner beside the prompt; anywhere
// else (main screen, screen reader, no room, older Claude Code) it is a row above
// the prompt. The row steps aside while the corner shows. Config comes from FACTOTUM_BAR.
const WORDS = { connected: 'ok', 'needs-auth': 'reauth', failed: 'not connected' }
const MAX_NAMES = 4
const MAX_ATTENTION = 2
const CHECK_EVERY_MS = 60_000

let bar = null
let states = {}
let running = false
let cornerShown = false
let timer = null

export function connectorText(connectors, words) {
  if (!connectors.length) return ''
  const shown = connectors.slice(0, MAX_NAMES).map(n => (WORDS[words[n]] ? n + ' ' + WORDS[words[n]] : n))
  const more = connectors.length > MAX_NAMES ? ' +' + (connectors.length - MAX_NAMES) + ' more' : ''
  return 'connectors: ' + shown.join(', ') + more
}

export function compactText(connectors, words) {
  const ok = connectors.filter(n => words[n] === 'connected').length
  const bad = connectors.filter(n => words[n] === 'needs-auth' || words[n] === 'failed')
  const parts = []
  if (ok) parts.push(ok + ' ok')
  for (const n of bad.slice(0, MAX_ATTENTION)) parts.push(n + ' ' + WORDS[words[n]])
  const more = bad.length > MAX_ATTENTION ? ' +' + (bad.length - MAX_ATTENTION) + ' more' : ''
  return parts.join(', ') + more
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
  cornerShown = false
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

  on('ui.render', { component: 'BesidePrompt' }, async ($, e, next) => {
    let cell = null
    if (bar && e.surface === 'terminal') {
      const { Box, Text } = $.ui.resolve(e)
      const left = 'factotum: ' + bar.client
      const summary = compactText(bar.connectors, states)
      const room = e.props.maxColumns
      if (summary && left.length + 1 + summary.length <= room) {
        cell = Box({
          flexDirection: 'row',
          children: [Text({ children: [left] }), Box({ marginLeft: 1, children: [Text({ dimColor: true, children: [summary] })] })],
        })
      } else if (left.length <= room) {
        cell = Box({ flexDirection: 'row', children: [Text({ children: [left] })] })
      }
    }
    const shown = cell !== null
    if (e.surface === 'terminal' && shown !== cornerShown) {
      cornerShown = shown
      try {
        $.ui.invalidate('ui.render').catch(() => {})
      } catch {}
    }
    return cell || next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (!bar) return next(e)
    if (cornerShown && e.surface === 'terminal' && e.viewport.isFullscreen) return next(e)
    const { Box, Text } = $.ui.resolve(e)
    const right = connectorText(bar.connectors, states)
    const children = [Box({ flexShrink: 0, children: [Text({ children: ['factotum: ' + bar.client] })] })]
    if (right) children.push(Text({ dimColor: true, wrap: 'truncate-end', children: [right] }))
    return Box({ flexDirection: 'row', justifyContent: 'space-between', children })
  })
}
