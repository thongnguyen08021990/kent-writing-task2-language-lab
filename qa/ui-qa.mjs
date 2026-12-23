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
import { readFile, writeFile, mkdir, symlink, rm } from 'node:fs/promises'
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

// Scratch (Chromium profile + chrome symlink) under the workspace,
// not /tmp: /tmp is a small tmpfs that fills during long sessions.
const scratch = join(ROOT, 'qa', '.tmp-qa')
const profile = join(scratch, `profile-${process.pid}`)
const binDir = join(scratch, 'bin')
await mkdir(profile, { recursive: true }) // wrapper requires existing profile dir
await mkdir(binDir, { recursive: true })
await symlink('/opt/meta-chromium/chrome', join(binDir, 'chrome')).catch(() => {})
const chrome = spawn(CHROME, [
  '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
  '--remote-debugging-pipe', `--user-data-dir=${profile}`,
  'about:blank',
], { stdio: ['ignore', 'pipe', 'pipe', 'pipe', 'pipe'],
     env: { ...process.env, PATH: `${binDir}:${process.env.PATH}` } })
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
  // 400 x 150ms = 60s budget: overlay parse under load
  // exceeded the old 15s budget in round 41.
  for (let i = 0; i < 400; i++) { if (await evaluate(expr)) return; await sleep(150) }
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
  // Overlay normalization is async (timer-yielded); shots/exercise
  // must wait until the analysis replaces the loading placeholder,
  // not just until degraded tiles appear.
  await waitFor(`!document.body.textContent.includes('Đang tải phân tích')`, 'overlay analysis loaded')
  for (let i = 0; i < 4; i++) {
    await evaluate(`document.querySelectorAll('.t2lab .tabs button')[${i}].click()`)
    await waitFor(`document.querySelectorAll('.t2lab .tabs button')[${i}].getAttribute('aria-selected') === 'true'`, `tab ${i}`)
    await sleep(120)
    report.shots[`${width}-tab${i + 1}-${TABS[i]}.png`] = await shot(`${width}-tab${i + 1}-${TABS[i]}.png`)
  }
  // Tab 3 exercises: answer hidden until first attempt, then feedback.
  await evaluate(`document.querySelectorAll('.t2lab .tabs button')[2].click()`)
  await waitFor(`document.querySelector('.t2lab .tile .cloze-input')`, 'tab3 cloze exercise')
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
      exampleVisible: card.textContent.includes('Critics of teaching international news as a school subject argue that teaching international news as a school subject is a waste of academic time.'),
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
    set(s[3], 'primary')       // Body 1 route
    set(s[4], 'primary')       // Body 2 route
    document.querySelectorAll('.t2lab .tabs button')[1].click()  // vocab tab
  })()`)
  await waitFor(`location.hash.includes('view_b_stronger/primary/primary')`, 'stance/route hash')
  await sleep(150)
  const m = await shot(`${width}-stance-route-switch.png`)
  m.contentChanged = (await evaluate(`document.querySelector('.t2lab .en')?.textContent || ''`)) !== before
  report.shots[`${width}-stance-route-switch.png`] = m
}

// Stress: longest 2025 title (de57, 75 chars) at 390px, vocab tab.
await page('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 1, mobile: true })
await page('Page.navigate', { url: `${base}#2025/de57` })
await waitFor(`document.querySelectorAll('.t2lab .tile').length > 0`, 'de57 render')
await waitFor(`!document.body.textContent.includes('Đang tải phân tích')`, 'de57 analysis loaded')
await evaluate(`document.querySelectorAll('.t2lab .tabs button')[1].click()`)
await sleep(150)
report.shots['390-stress-de57-vocab.png'] = await shot('390-stress-de57-vocab.png')

// de108 route_guidance pairing locks (round 28): forbidden combos
// arriving via hash are auto-corrected with a learner notice, the
// forbidden Body 2 option is disabled, valid pairings (incl.
// completely_* any-pairing) are left alone, and guidance shows.
const DE108_STATE = `(() => {
  const s = document.querySelectorAll('nav select')
  const guidance = document.querySelector('#route-guidance')
  return {
    selects: [...s].map(x => x.value),
    notice: document.querySelector('#notice')?.textContent || '',
    guidance: guidance?.textContent || '',
    guidanceHidden: guidance?.hidden,
    body2Disabled: [...s[4].options].filter(o => o.disabled).map(o => o.value),
    hash: location.hash,
  }
})()`
const de108 = {}
const de108Go = async (name, hash, waitExpr) => {
  await page('Page.navigate', { url: `${base}#${hash}` })
  await waitFor(waitExpr, `de108 ${name}`)
  await waitFor(`!document.body.textContent.includes('Đang tải phân tích')`, `de108 ${name} analysis`)
  await sleep(150)
  de108[name] = await evaluate(DE108_STATE)
  console.log(`de108 ${name}`, JSON.stringify(de108[name]))
}
const LA1 = 'g7_n28_de108_largely_agree_body1_primary'
const LA1A = 'g7_n28_de108_largely_agree_body1_alternative'
const LA2 = 'g7_n28_de108_largely_agree_body2_primary'
const LA2A = 'g7_n28_de108_largely_agree_body2_alternative'
const LD2A = 'g7_n28_de108_largely_disagree_body2_alternative'
// Cross pairing 1+2 via hash: Body 2 auto-corrected to Hướng 1.
await de108Go('largelyAgreeCross12',
  `2025/de108/largely_agree/${LA1}/${LA2A}/paraphrase/body1`,
  `document.querySelectorAll('nav select')[4].value === '${LA2}'`)
de108.largelyAgreeCross12.ok =
  de108.largelyAgreeCross12.selects[3] === LA1
  && de108.largelyAgreeCross12.selects[4] === LA2
  && de108.largelyAgreeCross12.notice.includes('lặp lại ý hành động tập thể')
  && de108.largelyAgreeCross12.guidance.includes('ghép Hướng 1')
  && de108.largelyAgreeCross12.guidanceHidden === false
  && de108.largelyAgreeCross12.body2Disabled.includes(LA2A)
// Valid pairing 2+2: untouched, no notice, guidance visible; shot.
await de108Go('largelyAgreeValid22',
  `2025/de108/largely_agree/${LA1A}/${LA2A}/paraphrase/body1`,
  `document.querySelectorAll('nav select')[4].value === '${LA2A}'`)
de108.largelyAgreeValid22.ok =
  de108.largelyAgreeValid22.selects[3] === LA1A
  && de108.largelyAgreeValid22.selects[4] === LA2A
  && de108.largelyAgreeValid22.notice === ''
  && de108.largelyAgreeValid22.guidanceHidden === false
report.shots['390-de108-pairing-guidance.png'] =
  await shot('390-de108-pairing-guidance.png')
// Picking forbidden Body 2 via the menu respects that menu and
// moves Body 1 instead (1+2 -> 2+2).
await evaluate(`(() => {
  const s = document.querySelectorAll('nav select')
  const set = (el, v) => { el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })) }
  set(s[3], '${LA1}')
})()`)
await waitFor(`document.querySelectorAll('nav select')[3].value === '${LA1}'`, 'de108 body1 reset')
await sleep(150)
await evaluate(`(() => {
  const s = document.querySelectorAll('nav select')
  s[4].value = '${LA2A}'
  s[4].dispatchEvent(new Event('change', { bubbles: true }))
})()`)
await waitFor(`document.querySelectorAll('nav select')[3].value === '${LA1A}'`, 'de108 route2 move body1')
await sleep(150)
de108.menuPickMovesBody1 = await evaluate(DE108_STATE)
de108.menuPickMovesBody1.ok =
  de108.menuPickMovesBody1.selects[3] === LA1A
  && de108.menuPickMovesBody1.selects[4] === LA2A
  && de108.menuPickMovesBody1.notice.includes('Đã chuyển Body 1')
console.log('de108 menuPickMovesBody1', JSON.stringify(de108.menuPickMovesBody1))
// largely_disagree: Body 2 alternative pairs with neither Body 1
// route; hash entry corrected to primary, option disabled.
await de108Go('largelyDisagreeAltBody2',
  `2025/de108/largely_disagree/primary/${LD2A}/paraphrase/body1`,
  `document.querySelectorAll('nav select')[4].value === 'primary'`)
de108.largelyDisagreeAltBody2.ok =
  de108.largelyDisagreeAltBody2.selects[4] === 'primary'
  && de108.largelyDisagreeAltBody2.notice.includes('thiếu ý thể chế và lợi ích quốc gia')
  && de108.largelyDisagreeAltBody2.guidance.includes('hướng Chính ở cả hai thân bài')
  && de108.largelyDisagreeAltBody2.body2Disabled.includes(LD2A)
// completely_agree: guidance allows every pairing, no lock.
await de108Go('completelyAgreeAnyPairing',
  '2025/de108/completely_agree/g7_n28_de108_completely_agree_body1_alternative/'
  + 'g7_n28_de108_completely_agree_body2_alternative/paraphrase/body1',
  `document.querySelectorAll('nav select')[4].value === 'g7_n28_de108_completely_agree_body2_alternative'`)
de108.completelyAgreeAnyPairing.ok =
  de108.completelyAgreeAnyPairing.notice === ''
  && de108.completelyAgreeAnyPairing.guidanceHidden === false
  && de108.completelyAgreeAnyPairing.body2Disabled.length === 0
report.de108Pairing = de108
const de108Bad = Object.entries(de108).filter(([, v]) => !v.ok).map(([n]) => n)

// de113 route_guidance pairing locks (reopen2 C31): alt Body 1 +
// primary Body 2 argues the same side twice in both largely_*
// stances; hash entry auto-corrected to alt Body 2 with notice,
// primary Body 2 disabled while alt Body 1 chosen, valid alt+alt
// kept with guidance visible.
const de113 = {}
const de113Go = async (name, hash, waitExpr) => {
  await page('Page.navigate', { url: `${base}#${hash}` })
  await waitFor(waitExpr, `de113 ${name}`)
  await waitFor(`!document.body.textContent.includes('Đang tải phân tích')`, `de113 ${name} analysis`)
  await sleep(150)
  de113[name] = await evaluate(DE108_STATE)
  console.log(`de113 ${name}`, JSON.stringify(de113[name]))
}
await de113Go('largelyAgreeForbidden',
  '2025/de113/largely_agree/g7_9_alt/primary/paraphrase/body1',
  `document.querySelectorAll('nav select')[4].value === 'g7_9_alt'`)
de113.largelyAgreeForbidden.ok =
  de113.largelyAgreeForbidden.selects[3] === 'g7_9_alt'
  && de113.largelyAgreeForbidden.selects[4] === 'g7_9_alt'
  && de113.largelyAgreeForbidden.notice.includes('chăm sóc và điều trị người đang bệnh')
  && de113.largelyAgreeForbidden.guidance.includes('Cách ghép hai thân bài')
  && de113.largelyAgreeForbidden.guidanceHidden === false
  && de113.largelyAgreeForbidden.body2Disabled.includes('primary')
await de113Go('largelyDisagreeForbidden',
  '2025/de113/largely_disagree/g7_9_alt/primary/paraphrase/body1',
  `document.querySelectorAll('nav select')[4].value === 'g7_9_alt'`)
de113.largelyDisagreeForbidden.ok =
  de113.largelyDisagreeForbidden.selects[3] === 'g7_9_alt'
  && de113.largelyDisagreeForbidden.selects[4] === 'g7_9_alt'
  && de113.largelyDisagreeForbidden.notice.includes('khuyến khích lối sống lành mạnh')
  && de113.largelyDisagreeForbidden.guidanceHidden === false
  && de113.largelyDisagreeForbidden.body2Disabled.includes('primary')
await de113Go('largelyAgreeValidAltAlt',
  '2025/de113/largely_agree/g7_9_alt/g7_9_alt/paraphrase/body1',
  `document.querySelectorAll('nav select')[4].value === 'g7_9_alt'`)
de113.largelyAgreeValidAltAlt.ok =
  de113.largelyAgreeValidAltAlt.selects[3] === 'g7_9_alt'
  && de113.largelyAgreeValidAltAlt.selects[4] === 'g7_9_alt'
  && de113.largelyAgreeValidAltAlt.notice === ''
  && de113.largelyAgreeValidAltAlt.guidanceHidden === false
report.shots['390-de113-pairing-guidance.png'] =
  await shot('390-de113-pairing-guidance.png')
report.de113Pairing = de113
const de113Bad = Object.entries(de113).filter(([, v]) => !v.ok).map(([n]) => n)

// Guided de1 (2026, round 41): guided-positive/negative render
// the guided Tab1 paraphrase set and guided Tab2 vocab (12
// items incl. permission slip / online portal), not the topic
// paraphrase/vocab, at both widths with no overflow.
const guided = {}
for (const width of [390, 1440]) {
  await page('Emulation.setDeviceMetricsOverride', {
    width, height: width === 390 ? 844 : 1000,
    deviceScaleFactor: 1, mobile: width === 390,
  })
  for (const stance of ['guided-positive', 'guided-negative']) {
    await page('Page.navigate', {
      url: `${base}#2026/de1/${stance}/sample/sample/paraphrase/body1` })
    await waitFor(
      `document.body.textContent.includes('In everyday life, writing by hand')`,
      `guided ${stance} tab1 paraphrase ${width}`)
    await waitFor(
      `!document.body.textContent.includes('Đang tải phân tích')`,
      `guided ${stance} analysis ${width}`)
    const tab1 = await evaluate(METRICS)
    await evaluate(
      `document.querySelectorAll('.t2lab .tabs button')[1].click()`)
    await waitFor(
      `document.body.textContent.includes('permission slip')`
      + ` && document.body.textContent.includes('online portal')`,
      `guided ${stance} tab2 vocab ${width}`)
    await sleep(150)
    const tab2 = await evaluate(METRICS)
    const text = await evaluate(`document.body.textContent`)
    guided[`${width}-${stance}`] = {
      tab1Overflow: tab1.hOverflow || tab1.overflowEls.length > 0,
      tab2Overflow: tab2.hOverflow || tab2.overflowEls.length > 0,
      notice: tab1.notice || tab2.notice,
      hasPermissionSlip: text.includes('permission slip'),
      hasOnlinePortal: text.includes('online portal'),
      hasDigitalDevices: text.includes('digital devices'),
    }
    guided[`${width}-${stance}`].ok =
      !guided[`${width}-${stance}`].tab1Overflow
      && !guided[`${width}-${stance}`].tab2Overflow
      && !guided[`${width}-${stance}`].notice
      && guided[`${width}-${stance}`].hasPermissionSlip
      && guided[`${width}-${stance}`].hasOnlinePortal
      && guided[`${width}-${stance}`].hasDigitalDevices
    console.log(`guided ${width} ${stance}`,
      JSON.stringify(guided[`${width}-${stance}`]))
  }
}
report.guidedDe1 = guided
const guidedBad = Object.entries(guided)
  .filter(([, v]) => !v.ok).map(([n]) => n)

// Class-closure C38: bad hash with a long unbroken token must
// warn, truncate, and not overflow at 390px; malformed percent
// encoding and extra parts must not crash render.
const badHash = {}
await page('Emulation.setDeviceMetricsOverride', {
  width: 390, height: 844, deviceScaleFactor: 1, mobile: true,
})
for (const [name, hash] of [
  ['longToken', `2099/${'x'.repeat(240)}/nope/nope/nope/badtab/badsection/${'y'.repeat(240)}`],
  ['malformedPercent', '2025/%E0%A4%A/view_a_stronger/primary/primary/paraphrase/body1'],
  ['extraParts', '2025/de1/view_a_stronger/primary/primary/paraphrase/body1/extra/parts'],
]) {
  await page('Page.navigate', { url: `${base}#${hash}` })
  await waitFor(`document.querySelectorAll('.t2lab .tile').length > 0`, `bad hash ${name}`)
  await waitFor(`!document.body.textContent.includes('Đang tải phân tích')`, `bad hash ${name} analysis`)
  await sleep(150)
  const m = await evaluate(METRICS)
  badHash[name] = { ...m, noticeLength: m.notice.length }
  badHash[name].ok = !m.hOverflow && m.overflowEls.length === 0
    && m.tiles > 0 && !/x{100}|y{100}/.test(m.notice)
  console.log(`badHash ${name}`, JSON.stringify(badHash[name]))
}
report.badHash = badHash
const badHashBad = Object.entries(badHash).filter(([, v]) => !v.ok).map(([n]) => n)
console.log(badHashBad.length ? `BAD HASH ISSUES in: ${badHashBad.join(', ')}` : 'bad hash long-token/malformed/extra-parts OK at 390, overflow 0')


report.consoleErrors = consoleErrors
await writeFile(join(OUT, 'ui-qa-report.json'), JSON.stringify(report, null, 2))
console.log('consoleErrors:', JSON.stringify(consoleErrors))
const bad = Object.entries(report.shots).filter(([, m]) => m.hOverflow || m.overflowEls.length || m.notice)
const exerciseBad = Object.entries(report.exercise).filter(([, e]) => !e.ok).map(([w]) => w)
console.log(bad.length ? `LAYOUT ISSUES in: ${bad.map(([n]) => n).join(', ')}` : 'no horizontal overflow / notice in any shot')
console.log(exerciseBad.length ? `EXERCISE ISSUES at widths: ${exerciseBad.join(', ')}` : 'tab3 exercise hide-until-attempt + feedback OK at 390/1440')
console.log(de108Bad.length ? `DE108 PAIRING ISSUES in: ${de108Bad.join(', ')}` : 'de108 pairing locks + guidance OK (cross corrected, valid kept, menu pick moves Body 1, largely_disagree alt blocked, completely any-pairing)')
console.log(de113Bad.length ? `DE113 PAIRING ISSUES in: ${de113Bad.join(', ')}` : 'de113 pairing locks + guidance OK (largely_agree/disagree alt+primary corrected, primary Body 2 disabled, alt+alt kept)')
console.log(guidedBad.length ? `GUIDED DE1 ISSUES in: ${guidedBad.join(', ')}` : 'guided de1 Tab1 paraphrase + Tab2 vocab (permission slip/online portal) OK at 390/1440, overflow 0')
chrome.kill(); server.close()
await rm(scratch, { recursive: true, force: true }).catch(() => {})
process.exit(bad.length || exerciseBad.length || de108Bad.length || de113Bad.length || guidedBad.length || badHashBad.length || consoleErrors.length ? 1 : 0) // wrapper child keeps pipes open; force exit
