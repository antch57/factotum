import { expect, mock, test } from 'claude-code/testing'
import { compactText, connectorText } from '../hooks/register.js'

const ROW = {
  plugin: 'factotum-bar',
  component: 'AbovePrompt',
  surface: 'terminal',
  viewport: { columns: 80, rows: 24 },
  props: { bodyColumns: 76 },
} as const

const CORNER = {
  plugin: 'factotum-bar',
  component: 'BesidePrompt',
  surface: 'terminal',
  viewport: { columns: 120, rows: 30, isFullscreen: true },
  props: { maxColumns: 80 },
} as const
const cornerAt = (maxColumns: number) => ({ ...CORNER, props: { maxColumns } })

const MIXED = '{"jira":"connected","datadog":"needs-auth","github":"failed"}'

const BAR = JSON.stringify({
  client: 'acme',
  connectors: ['jira', 'datadog', 'github', 'slack'],
  check: ['factotum', 'connector-state', 'acme'],
})

const ran = (stdout: string) => ({ value: { exitCode: 0, stdout, stderr: '' } })

async function texts(ui: any) {
  const left = await ui.find({ type: 'Text', text: /^factotum: / })
  const right = await ui.find({ type: 'Text', text: /^connectors: / })
  return [left?.text, right?.text]
}

test('names first, then words once a check answers', async ($, on) => {
  const clock = mock.clock(on)
  on('env.get', () => ({ value: BAR }))
  on('session.start', ($, e) => e)
  let release: (v: unknown) => void = () => {}
  on('process.run', () => new Promise(resolve => (release = resolve)))
  await $.session.start({ cwd: '/tmp' })
  await clock.settle()

  let ui = await $.ui.mount(ROW)
  expect(await texts(ui)).toEqual(['factotum: acme', 'connectors: jira, datadog, github, slack'])
  await ui.unmount()

  release(ran('{"jira":"connected","datadog":"needs-auth","github":"failed","other":"x"}'))
  await clock.settle()
  ui = await $.ui.mount(ROW)
  expect((await texts(ui))[1]).toBe('connectors: jira ok, datadog reauth, github not connected, slack')
  await ui.unmount()
})

test('connectorText caps at four names and hides when empty', () => {
  const names = ['a', 'b', 'c', 'd', 'e', 'f']
  expect(connectorText(names, {})).toBe('connectors: a, b, c, d +2 more')
  expect(connectorText([], {})).toBe('')

  const all = { a: 'connected', b: 'connected', c: 'connected', d: 'connected' }
  expect(compactText(['a', 'b', 'c', 'd'], all)).toBe('4 ok')
  const mixed = { a: 'connected', b: 'needs-auth', c: 'failed', d: 'needs-auth' }
  expect(compactText(['a', 'b', 'c', 'd'], mixed)).toBe('1 ok, b reauth, c not connected +1 more')
  expect(compactText(['jira'], {})).toBe('')
})

test('fullscreen corner draws the summary and the row steps aside', async ($, on) => {
  const clock = mock.clock(on)
  on('env.get', () => ({ value: BAR }))
  on('session.start', ($, e) => e)
  on('process.run', () => ran(MIXED))
  await $.session.start({ cwd: '/tmp' })
  await clock.settle()

  let ui = await $.ui.mount(CORNER)
  expect((await ui.find({ type: 'Text', text: 'factotum: acme' }))?.text).toBe('factotum: acme')
  const summary = '1 ok, datadog reauth, github not connected'
  expect((await ui.find({ type: 'Text', text: summary }))?.text).toBe(summary)
  await ui.unmount()

  ui = await $.ui.mount({ ...ROW, viewport: { columns: 120, rows: 30, isFullscreen: true } })
  expect(await texts(ui)).toEqual([undefined, undefined])
  await ui.unmount()

  ui = await $.ui.mount({ ...ROW, viewport: { columns: 120, rows: 30, isFullscreen: false } })
  expect((await texts(ui))[0]).toBe('factotum: acme')
  await ui.unmount()
})

test('a narrow corner trims, then passes, and the row comes back', async ($, on) => {
  const clock = mock.clock(on)
  on('env.get', () => ({ value: BAR }))
  on('session.start', ($, e) => e)
  let release: (v: unknown) => void = () => {}
  on('process.run', () => new Promise(resolve => (release = resolve)))
  await $.session.start({ cwd: '/tmp' })
  await clock.settle()

  const summaryOf = (ui: any) => ui.find({ type: 'Text', text: /ok|reauth|not connected/ })
  let ui = await $.ui.mount(CORNER)
  expect((await ui.find({ type: 'Text', text: /^factotum: / }))?.text).toBe('factotum: acme')
  expect(await summaryOf(ui)).toBeUndefined()
  await ui.unmount()

  release(ran(MIXED))
  await clock.settle()
  ui = await $.ui.mount(cornerAt(14))
  expect((await ui.find({ type: 'Text', text: /^factotum: / }))?.text).toBe('factotum: acme')
  expect(await summaryOf(ui)).toBeUndefined()
  await ui.unmount()

  ui = await $.ui.mount(cornerAt(5))
  expect(await ui.find({ type: 'Text', text: /^factotum: / })).toBeUndefined()
  await ui.unmount()

  ui = await $.ui.mount(ROW)
  expect((await texts(ui))[0]).toBe('factotum: acme')
  await ui.unmount()
})

test('no variable draws nothing; a failed check keeps the names', async ($, on) => {
  const clock = mock.clock(on)
  let variable: string | undefined
  on('env.get', () => ({ value: variable }))
  on('session.start', ($, e) => e)
  on('process.run', () => ({ deny: 'cannot start' }))
  await $.session.start({ cwd: '/tmp' })
  await clock.settle()
  let ui = await $.ui.mount(ROW)
  expect(await texts(ui)).toEqual([undefined, undefined])
  await ui.unmount()
  ui = await $.ui.mount(CORNER)
  expect(await ui.find({ type: 'Text', text: /^factotum: / })).toBeUndefined()
  await ui.unmount()

  variable = BAR
  await $.session.start({ cwd: '/tmp' })
  await clock.settle()
  ui = await $.ui.mount(ROW)
  expect(await texts(ui)).toEqual(['factotum: acme', 'connectors: jira, datadog, github, slack'])
  await ui.unmount()
})

test('a check never overlaps the one before it', async ($, on) => {
  const clock = mock.clock(on)
  on('env.get', () => ({ value: BAR }))
  on('session.start', ($, e) => e)
  let runs = 0
  on('process.run', () => {
    runs++
    return new Promise(() => {})
  })
  await $.session.start({ cwd: '/tmp' })
  await clock.advance(60_000)
  await clock.advance(60_000)
  expect(runs).toBe(1)
})
