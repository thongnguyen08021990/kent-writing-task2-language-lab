// UI QA: serve repo locally, drive headless Chromium via CDP, screenshot
// 4 tabs at 390px + 1440px, then switch stance/route and screenshot again.
// Usage: node qa/ui-qa.mjs   (CHROME=/path/to/chrome to override binary)
//
// Environment limits (verified 2026-12-21): direct chrome refuses startup
// without a Hatch WebGL domain policy, and the sandbox wrapper's Chromium
// has NO network (loopback http and file:// both return empty DOM;
// --remote-debugging-port is rejected). So CDP runs over
// --remote-debugging-pipe and Fetch interception fulfils each request with
// the exact bytes from disk that the local server below would serve.
import { spawn } from 'node:child_process'
import { createServer } from 'node:http'
import { readFile, writeFile, mkdir, symlink } from 'node:fs/promises'
import { extname, join, normalize } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = fileURLToPath(new URL('..', import.meta.url))
const OUT = join(ROOT, 'qa')
// Direct /opt/meta-chromium/chrome refuses startup without a Hatch WebGL
// domain policy; the sandbox wrapper injects it and execs `chrome` from PATH.
const CHROME = process.env.CHROME || '/opt/hatch/bin/hatch-chromium-sandbox'
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.md': 'text/markdown' }

const server = createServer(async (req, res) => {
  try {
    const path = normalize(join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname)))
    if (!path.startsWith(ROOT)) throw new Error('traversal')
    const body = await readFile(path === ROOT ? join(ROOT, 'index.html') : path)
    res.writeHead(200, { 'content-type': MIME[extname(path)] || 'application/octet-stream' })
    res.end(body)
  } catch { res.writeHead(404); res.end('not found') }
})
await new Promise(r => server.listen(0, '127.0.0.1', r))
const base = `http://127.0.0.1:${server.address().port}/index.html`

const profile = `/tmp/ll-qa-${process.pid}`
await mkdir(profile, { recursive: true }) // wrapper requires existing profile dir
await mkdir('/tmp/ll-qa-bin', { recursive: true })
await symlink('/opt/meta-chromium/chrome', '/tmp/ll-qa-bin/chrome').catch(() => {})
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--remote-debugging-pipe', `--user-data-dir=${profile}`,
  'about:blank',
], { stdio: ['ignore', 'pipe', 'pipe', 'pipe', 'pipe'],
     env: { ...process.env, PATH: `/tmp/ll-qa-bin:${process.env.PATH}` } })
chrome.stderr.on('data', () => {}) // drain dbus/fontconfig noise

// CDP over pipe: fd3 = commands in, fd4 = messages out, NUL-delimited JSON.
let seq = 0
const pending = new Map(), listeners = []
let buf = ''
chrome.stdio[4].setEncoding('utf8')
chrome.stdio[4].on('data', chunk => {
  buf += chunk
  let i
  while ((i = buf.indexOf('\0')) >= 0) {
    const raw = buf.slice(0, i); buf = buf.slice(i + 1)
    if (!raw) continue
    const msg = JSON.parse(raw)
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id) }
    else listeners.forEach(fn => fn(msg))
  }
})
const send = (method, params = {}, sessionId) => new Promise(resolve => {
  const id = ++seq
  pending.set(id, resolve)
  chrome.stdio[3].write(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }) + '\0')
})
const { result: { targetId } } = await send('Target.createTarget', { url: 'about:blank' })
const { result: { sessionId } } = await send('Target.attachToTarget', { targetId, flatten: true })
const page = (method, params) => send(method, params, sessionId)

const consoleErrors = []
listeners.push(msg => {
  if (msg.sessionId !== sessionId) return
  if (msg.method === 'Runtime.exceptionThrown')
    consoleErrors.push('exception: ' + (msg.params.exceptionDetails?.exception?.description || msg.params.exceptionDetails?.text))
  if (msg.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(msg.params.type))
    consoleErrors.push(`${msg.params.type}: ` + msg.params.args.map(a => a.value ?? a.description ?? '').join(' '))
  if (msg.method === 'Log.entryAdded' && msg.params.entry.level === 'error')
    consoleErrors.push('log: ' + msg.params.entry.text)
})
await page('Page.enable'); await page('Runtime.enable'); await page('Log.enable')
// Sandbox Chromium has no network: fulfil requests from disk (same bytes
// the local server serves) via Fetch interception.
listeners.push(async msg => {
  if (msg.sessionId !== sessionId || msg.method !== 'Fetch.requestPaused') return
  const { requestId, request } = msg.params
  try {
    const path = normalize(join(ROOT, decodeURIComponent(new URL(request.url).pathname)))
    if (!path.startsWith(ROOT)) throw new Error('traversal')
    const body = await readFile(path)
    await page('Fetch.fulfillRequest', {
      requestId, responseCode: 200,
      responseHeaders: [{ name: 'content-type', value: MIME[extname(path)] || 'application/octet-stream' }],
      body: body.toString('base64'),
    })
  } catch {
    console.log('404', request.url)
    await page('Fetch.fulfillRequest', { requestId, responseCode: 404, body: '' })
  }
})
await page('Fetch.enable', { patterns: [{ urlPattern: '*' }] })

const evaluate = async expression => {
  const { result, exceptionDetails } = (await page('Runtime.evaluate', {
    expression, awaitPromise: true, returnByValue: true,
  })).result
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text)
  return result.value
}
const sleep = ms => new Promise(r => setTimeout(r, ms))
async function waitFor(expr, label) {
  for (let i = 0; i < 100; i++) { if (await evaluate(expr)) return; await sleep(150) }
  throw new Error(`timeout waiting for ${label}`)
}

const METRICS = `(() => {
  const vw = innerWidth
  const overflow = []
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect()
    if (r.width && (r.right > vw + 1 || r.left < -1))
      overflow.push({ tag: el.tagName, cls: el.className?.toString().slice(0, 40),
        text: (el.textContent || '').trim().slice(0, 60),
        left: Math.round(r.left), right: Math.round(r.right) })
    if (overflow.length >= 12) break
  }
  const tabs = [...document.querySelectorAll('.t2lab .tabs button')]
  return {
    innerWidth: vw, scrollWidth: document.documentElement.scrollWidth,
    scrollHeight: document.documentElement.scrollHeight,
    hOverflow: document.documentElement.scrollWidth > vw + 1,
    overflowEls: overflow,
    hash: location.hash,
    notice: document.querySelector('#notice')?.textContent || '',
    selects: [...document.querySelectorAll('nav select')].map(s => s.value),
    tabLabels: tabs.map(b => b.textContent),
    selectedTab: tabs.findIndex(b => b.getAttribute('aria-selected') === 'true'),
    tiles: document.querySelectorAll('.t2lab .tile').length,
    firstEn: document.querySelector('.t2lab .en')?.textContent?.slice(0, 120) || '',
    barHeight: Math.round(document.querySelector('.t2lab .bar')?.getBoundingClientRect().height || 0),
  }
})()`

async function shot(name) {
  const m = await evaluate(METRICS)
  const { result } = await page('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: 0, y: 0, width: m.innerWidth, height: Math.min(m.scrollHeight, 12000), scale: 1 },
  })
  await writeFile(join(OUT, name), Buffer.from(result.data, 'base64'))
  console.log(name, JSON.stringify(m))
  return m
}

await mkdir(OUT, { recursive: true })
const report = { base, shots: {}, exercise: {}, consoleErrors }
const TABS = ['paraphrase', 'vocab', 'structure', 'linking']

for (const width of [390, 1440]) {
  await page('Emulation.setDeviceMetricsOverride', {
    width, height: width === 390 ? 844 : 1000, deviceScaleFactor: 1, mobile: width === 390,
  })
  await page('Page.navigate', { url: `${base}#2025/de1/view_a_stronger/primary/primary/paraphrase/body1` })
  await waitFor(`document.querySelectorAll('.t2lab .tile').length > 0`, 'initial render')
  for (let i = 0; i < 4; i++) {
    await evaluate(`document.querySelectorAll('.t2lab .tabs button')[${i}].click()`)
    await waitFor(`document.querySelectorAll('.t2lab .tabs button')[${i}].getAttribute('aria-selected') === 'true'`, `tab ${i}`)
    await sleep(120)
    report.shots[`${width}-tab${i + 1}-${TABS[i]}.png`] = await shot(`${width}-tab${i + 1}-${TABS[i]}.png`)
  }
  // Tab 3 exercises: answer hidden until first attempt, then feedback.
  await evaluate(`document.querySelectorAll('.t2lab .tabs button')[2].click()`)
  await sleep(150)
  const exercise = await evaluate(`(() => {
    const card = document.querySelector('.t2lab .tile')
    const btns = [...card.querySelectorAll('button')]
    const byText = t => btns.filter(b => b.textContent === t)
    const input = card.querySelector('.cloze-input')
    const before = {
      clozeInputs: document.querySelectorAll('.t2lab .cloze-input').length,
      assemblyPieces: document.querySelectorAll('.t2lab .pieces button').length,
      revealDisabled: byText('Xem đáp án')[0]?.disabled,
      exampleDisabled: byText('Xem câu minh họa')[0]?.disabled,
      exampleVisible: card.textContent.includes('Supporters of the opposing view argue that teaching'),
      exactRecall: card.textContent.includes('nhớ lại chính xác từ/cụm trong câu mẫu'),
    }
    input.value = 'zzz-not-the-answer'
    byText('Kiểm tra')[0].click()
    const afterWrong = {
      feedback: [...card.querySelectorAll('[aria-live]')].map(e => e.textContent).join(' | '),
      revealDisabled: byText('Xem đáp án')[0]?.disabled,
      exampleDisabled: byText('Xem câu minh họa')[0]?.disabled,
    }
    byText('Xem đáp án')[0].click()
    const afterReveal = [...card.querySelectorAll('[aria-live]')].map(e => e.textContent).join(' | ')
    // Assembly: pick every tray piece, check, then reset.
    let guard = 0
    while (card.querySelector('.pieces button') && guard++ < 10)
      card.querySelector('.pieces button').click()
    const chosenCount = card.querySelectorAll('.chosen button').length
    byText('Kiểm tra')[1].click()
    const assemblyFeedback = [...card.querySelectorAll('[aria-live]')].map(e => e.textContent).join(' | ')
    byText('Làm lại')[0].click()
    const afterReset = card.querySelectorAll('.chosen button').length
    // Correct cloze variant (contend for argue) must be accepted.
    input.value = 'contend'
    byText('Kiểm tra')[0].click()
    const afterCorrect = [...card.querySelectorAll('[aria-live]')].map(e => e.textContent).join(' | ')
    return { before, afterWrong, afterReveal, chosenCount, assemblyFeedback, afterReset, afterCorrect }
  })()`)
  exercise.ok = exercise.before.clozeInputs > 0 && exercise.before.assemblyPieces > 0
    && exercise.before.revealDisabled === true && exercise.before.exampleDisabled === true
    && exercise.before.exampleVisible === false && exercise.before.exactRecall === true
    && exercise.afterWrong.feedback.includes('Chưa khớp câu mẫu')
    && exercise.afterWrong.revealDisabled === false && exercise.afterWrong.exampleDisabled === false
    && exercise.afterReveal.includes('Đáp án trong câu mẫu: argue')
    && exercise.afterReveal.includes('Biến thể cũng được chấp nhận trong bài nhớ lại này')
    && exercise.chosenCount >= 3 && /Đúng|Chưa đúng/.test(exercise.assemblyFeedback)
    && exercise.afterReset === 0 && exercise.afterCorrect.includes('✓ Đúng với câu mẫu')
  report.exercise[width] = exercise
  console.log(`${width} tab3 exercise`, JSON.stringify(exercise))
  report.shots[`${width}-tab3-exercise.png`] = await shot(`${width}-tab3-exercise.png`)

  // Stance + route switch via the real <select> change handlers.
  const before = await evaluate(`document.querySelector('.t2lab .en')?.textContent || ''`)
  await evaluate(`(() => {
    const s = document.querySelectorAll('nav select')
    const set = (el, v) => { el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })) }
    set(s[2], 'view_b_stronger')   // stance
    set(s[3], 'alternative')       // Body 1 route
    set(s[4], 'alternative')       // Body 2 route
    document.querySelectorAll('.t2lab .tabs button')[1].click()  // vocab tab
  })()`)
  await waitFor(`location.hash.includes('view_b_stronger/alternative/alternative')`, 'stance/route hash')
  await sleep(150)
  const m = await shot(`${width}-stance-route-switch.png`)
  m.contentChanged = (await evaluate(`document.querySelector('.t2lab .en')?.textContent || ''`)) !== before
  report.shots[`${width}-stance-route-switch.png`] = m
}

// Stress: longest 2025 title (de57, 75 chars) at 390px, vocab tab.
await page('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
await page('Page.navigate', { url: `${base}#2025/de57` })
await waitFor(`document.querySelectorAll('.t2lab .tile').length > 0`, 'de57 render')
await evaluate(`document.querySelectorAll('.t2lab .tabs button')[1].click()`)
await sleep(150)
report.shots['390-stress-de57-vocab.png'] = await shot('390-stress-de57-vocab.png')

report.consoleErrors = consoleErrors
await writeFile(join(OUT, 'ui-qa-report.json'), JSON.stringify(report, null, 2))
console.log('consoleErrors:', JSON.stringify(consoleErrors))
const bad = Object.entries(report.shots).filter(([, m]) => m.hOverflow || m.overflowEls.length || m.notice)
const exerciseBad = Object.entries(report.exercise).filter(([, e]) => !e.ok).map(([w]) => w)
console.log(bad.length ? `LAYOUT ISSUES in: ${bad.map(([n]) => n).join(', ')}` : 'no horizontal overflow / notice in any shot')
console.log(exerciseBad.length ? `EXERCISE ISSUES at widths: ${exerciseBad.join(', ')}` : 'tab3 exercise hide-until-attempt + feedback OK at 390/1440')
chrome.kill(); server.close()
process.exit(bad.length || exerciseBad.length || consoleErrors.length ? 1 : 0) // wrapper child keeps pipes open; force exit
