// Validator Language Lab: đếm cấu trúc + classifier + cue coverage +
// overlay academic-v2 (nếu có) + unit test logic thuần (spec §10).
// Overlay chưa có không phải lỗi: in coverage 0 và vẫn kiểm phần còn lại.
// Nếu academic-v2.json chưa merge, fragments/*.json (và academic-v2/*.json)
// được merge tạm để validate sớm đúng schema sẽ render.
import { topics } from './lab-topics.js'
import {
  FUNCTION_TABLE, LINKER_LEXICON, classifyRecord, clozeAccepts, detectLinker, functionForTitle,
  findCueOccurrences, maskClozeAnswers, normalizeAnswer, normalizeOverlay, shuffleChunks,
  checkAssemblyOrder, spanIsSafe,
} from './language-lab.js'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import assert from 'node:assert/strict'

const readJson = path => JSON.parse(readFileSync(path, 'utf8'))
const errors = []
const warnings = []
const fail = msg => errors.push(msg)
const warn = msg => warnings.push(msg)

/* ---------------- Đếm cấu trúc (giữ nguyên assert cũ) ---------------- */
assert.equal(Object.keys(topics).length, 270)
const banks = {}
const canonical = new Map() // key -> {year,topicId,stanceId,section,routeId,slot,record,topic}
const addCanonical = (year, topicId, stanceId, section, routeId, slot, record, topic) => {
  const route = (section === 'body1' || section === 'body2') ? routeId : '-'
  canonical.set(`${year}/${topicId}/${stanceId}/${section}/${route}/${slot}`,
    { year, topicId, stanceId, section, routeId: route, slot, record, topic })
}
for (const [year, n, p, b] of [[2025, 115, 289, 1440], [2026, 155, 339, 1380]]) {
  const data = readJson(`${year}.json`)
  banks[year] = data
  assert.equal(Object.keys(data).length, n)
  let profiles = 0, branches = 0
  for (const [id, t] of Object.entries(data)) {
    const key = `${year}-${id}`, pair = topics[key]
    assert(t.question && pair?.length === 5 && pair.every(v => v.trim()) && pair[0] !== pair[3], key)
    for (const [stanceId, s] of Object.entries(t.stances)) {
      profiles++
      for (const [slot, r] of Object.entries(s.intro || {})) addCanonical(year, id, stanceId, 'intro', '-', slot, r, t)
      for (const [slot, r] of Object.entries(s.conclusion || {})) addCanonical(year, id, stanceId, 'conclusion', '-', slot, r, t)
      for (const section of ['body1', 'body2']) {
        const routes = Object.entries(s[section] || {})
        assert(routes.length, key)
        branches += routes.length
        for (const [routeId, rows] of routes) {
          assert(Object.keys(rows).length
            && Object.values(rows).every(r => r.en && r.section === section), key)
          for (const [slot, r] of Object.entries(rows)) {
            addCanonical(year, id, stanceId, section, routeId, slot, r, t)
          }
        }
      }
      assert(s.intro?.intro1 && Object.keys(s.conclusion || {}).length, key)
    }
  }
  assert.equal(profiles, p); assert.equal(branches, b)
  console.log({ year, topics: n, profiles, branches })
}
const handwriting = readJson('handwriting.json')
for (const name of ['positive', 'negative']) {
  assert(handwriting[name]?.intro2?.en, `handwriting ${name}`)
  for (const [slot, r] of Object.entries(handwriting[name])) {
    addCanonical(2026, 'de1', `guided-${name}`, r.section, 'sample', slot, r, banks[2026].de1)
  }
}

/* ---------------- Classifier coverage + cue coverage ---------------- */
const titleCounts = new Map()
let unknownFn = 0, reviewFn = 0
const cueStats = {}
for (const entry of canonical.values()) {
  const { record, year } = entry
  const pair = `${record.section}|${String(record.title || '').trim()}`
  titleCounts.set(pair, (titleCounts.get(pair) || 0) + 1)
  const c = classifyRecord(record, null)
  if (c.fn === 'unknown') unknownFn++
  if (c.needsReview) reviewFn++
  cueStats[year] ||= { records: 0, emptyWords: 0, cues: 0, invalidCues: 0, multiCues: 0 }
  const stats = cueStats[year]
  stats.records++
  if (!record.words?.length) stats.emptyWords++
  for (const cue of record.words || []) {
    stats.cues++
    const hits = findCueOccurrences(record.en, cue)
    if (!hits.length) stats.invalidCues++
    else if (hits.length > 1) stats.multiCues++
  }
}
for (const [pair, count] of titleCounts) {
  const [section, title] = pair.split('|')
  if (!functionForTitle(section, title)) {
    fail(`(section,title) chưa phân loại được chức năng: ${pair} ×${count} — cập nhật bảng/tiền tố, không để fallback lặng lẽ`)
  }
}
// Systemic pass (mọi route): cue nguyên văn biên từ, idea gist != vi,
// không placeholder/undefined/null trong trường hiển thị.
let ideaEqualsVi = 0, placeholderRecords = 0
for (const entry of canonical.values()) {
  const r = entry.record
  if (String(r.idea || '').trim() === String(r.vi || '').trim()) ideaEqualsVi++
  if (/(\b(undefined|null|TODO|TBD|placeholder|lorem ipsum)\b|\[NP\])/i.test(
    [r.en, r.vi, r.idea, r.title, r.structure].join(' '))) placeholderRecords++
}
const cueTotals = Object.values(cueStats).reduce((a, x) => ({
  emptyWords: a.emptyWords + x.emptyWords, invalidCues: a.invalidCues + x.invalidCues,
}), { emptyWords: 0, invalidCues: 0 })
if (cueTotals.emptyWords) fail(`words rỗng: ${cueTotals.emptyWords} record (systemic pass phải suy cue attested)`)
if (cueTotals.invalidCues) fail(`cue không nguyên văn biên từ: ${cueTotals.invalidCues}`)
if (ideaEqualsVi) fail(`idea trùng vi: ${ideaEqualsVi} record`)
if (placeholderRecords) fail(`placeholder/undefined/null: ${placeholderRecords} record`)
console.log('systemic:', { ideaEqualsVi, placeholderRecords, ...cueTotals })
console.log('classifier:', { records: canonical.size, unknownFn, reviewFn, titles: titleCounts.size })
console.log('cue coverage:', cueStats)

/* ---------------- Nạp overlay (tuỳ chọn) ---------------- */
let overlay = null, overlaySource = 'absent'
if (existsSync('academic-v2.json')) {
  overlay = normalizeOverlay(readJson('academic-v2.json'))
  overlaySource = 'academic-v2.json'
  if (!overlay) fail('academic-v2.json không đúng dạng overlay (thiếu topics/stances/records)')
} else {
  const fragmentFiles = ['fragments', 'academic-v2']
    .filter(dir => existsSync(dir))
    .flatMap(dir => readdirSync(dir).filter(f => f.endsWith('.json')).sort().map(f => `${dir}/${f}`))
  // Chỉ merge file đúng dạng overlay hoặc schema pilot {prompts:[...]};
  // file fragment khác (IPA, ghi chú…) không thuộc validator này.
  const overlayShaped = fragmentFiles
    .map(path => ({ path, data: readJson(path) }))
    .filter(({ data }) => data && (data.topics || data.stances || data.records
      || Array.isArray(data.prompts) || Array.isArray(data.fragments)))
  if (overlayShaped.length) {
    overlay = normalizeOverlay(overlayShaped.map(({ data }) => data))
    overlaySource = `fragments chưa merge: ${overlayShaped.map(({ path }) => path).join(', ')}`
    if (!overlay) fail('fragments không đúng dạng overlay')
  }
}

/* ---------------- Validate overlay ---------------- */
const ENUMS = {
  taskType: ['agree_disagree', 'discuss_both_views', 'advantages_disadvantages',
    'causes_solutions', 'causes_effects', 'positive_negative', 'two_part_question', 'other'],
  function: ['paraphrase', 'stance', 'topic_sentence', 'reason', 'additional_reason',
    'mechanism', 'specification', 'example', 'evidence', 'consequence', 'comparison',
    'concession', 'weighing', 'limitation', 'additional_aspect', 'wider_significance',
    'clarification', 'link_back', 'synthesis', 'conclusion'],
  modifiers: ['concession', 'comparison', 'condition', 'contrast', 'addition'],
  relationToPrev: ['restatement', 'stance_forecast', 'reason', 'mechanism', 'specification',
    'example', 'evidence', 'consequence', 'addition', 'contrast', 'concession',
    'comparison', 'weighing', 'limitation', 'synthesis', 'conclusion', 'sequence'],
  transform: ['lexical_substitution', 'voice_change', 'nominalisation', 'clause_restructure',
    'word_class_change', 'quantifier_preserved', 'attribution_change', 'scope_preserved'],
  nearSynonymRelation: ['substitutable_in_context', 'narrower', 'broader',
    'related_not_substitutable', 'register_variant'],
  clozeTarget: ['linker', 'verb_pattern', 'collocation_head', 'preposition'],
  slotType: ['noun_phrase', 'clause', 'verb_ing', 'bare_infinitive', 'to_infinitive',
    'adjective_phrase', 'adverbial', 'prepositional_phrase'],
}
const BANNED_IPA = ['ɐ', 'ɛ'] // ký tự hệ eSpeak cũ, không thuộc hệ BrE từ điển đã chốt
// Overlay schema spec: strict. Overlay chuyển từ fragments pilot: các thiếu
// sót schema (function/relation/frame slots/cue) là warning + coverage,
// vì fragments đang biên tập dở; span/enum sai vẫn fail ở cả hai.
const strictOverlay = !overlay?.convertedFrom
let suppressedWarnings = 0
const failOrWarn = msg => {
  if (strictOverlay) return fail(msg)
  // Thiếu sót schema đã biết của fragments pilot: đếm gộp, không in từng dòng.
  if (/relationToPrev bắt buộc|function bắt buộc|slot trong pattern|cue fallback/.test(msg)) {
    suppressedWarnings++; return
  }
  warn(msg)
}
const checkIpa = (ipa, where) => {
  if (!ipa) return
  for (const ch of BANNED_IPA) if (String(ipa).includes(ch)) failOrWarn(`${where}: IPA chứa ký tự cấm “${ch}”: ${ipa}`)
}
const checkNearSynonym = (ns, where) => {
  if (ns === undefined || ns === null) return
  if (!ns.term) fail(`${where}: nearSynonym thiếu term`)
  if (!ENUMS.nearSynonymRelation.includes(ns.relation)) fail(`${where}: relation không hợp lệ: ${ns.relation}`)
  if (ns.relation === 'substitutable_in_context' && !ns.substitutionTest) {
    fail(`${where}: substitutable_in_context bắt buộc có substitutionTest`)
  }
  if (ns.relation !== 'substitutable_in_context' && !ns.constraintVi) {
    fail(`${where}: nearSynonym bắt buộc có constraintVi`)
  }
  checkIpa(ns.ipa, where)
}
const checkSpan = (text, span, where) => {
  if (!spanIsSafe(text, span)) {
    fail(`${where}: span không an toàn/không khớp nguyên văn: ${JSON.stringify(span)} trong “${text}”`)
    return false
  }
  return true
}
const effectiveRecord = (entry, ov) => {
  const out = { ...entry.record }
  for (const field of ['en', 'vi', 'idea', 'words']) {
    if (ov?.corrected?.[field] !== undefined) out[field] = ov.corrected[field]
  }
  return out
}
const permutations = arr => arr.length <= 1 ? [arr]
  : arr.flatMap((x, i) => permutations([...arr.slice(0, i), ...arr.slice(i + 1)]).map(rest => [x, ...rest]))
const normalizeSentence = s => String(s).toLowerCase().replace(/\s+/g, ' ')
  .replace(/\s+([,.;!?])/g, '$1').trim().replace(/\.+$/, '')

function checkAssembly(assembly, en, where) {
  const chunks = assembly?.chunks || []
  if (chunks.length < 3 || chunks.length > 6) fail(`${where}: assembly phải có 3–6 chunk, hiện ${chunks.length}`)
  const ids = chunks.map(c => c.id)
  if (new Set(ids).size !== ids.length) fail(`${where}: chunk id trùng`)
  for (const chunk of chunks) if (!chunk.text || !chunk.role) fail(`${where}: chunk ${chunk.id} thiếu text/role`)
  for (const pair of assembly.precedence || []) {
    if (!Array.isArray(pair) || !ids.includes(pair[0]) || !ids.includes(pair[1])) {
      fail(`${where}: precedence tham chiếu id không tồn tại: ${JSON.stringify(pair)}`)
    }
  }
  for (const group of [...(assembly.movable || []), ...(assembly.equivalent || [])]) {
    const groupIds = Array.isArray(group) ? group : group?.ids || Object.keys(group?.variants || group?.forms || {})
    for (const id of groupIds) if (!ids.includes(id)) fail(`${where}: movable/equivalent tham chiếu id lạ: ${id}`)
  }
  // Movable chunks may only sit at an end of the sentence (see
  // checkAssemblyOrder): at most two of them (one initial, one final),
  // each originally at an end, no duplicates, and the original order
  // itself must be accepted.
  const movableIds = (assembly.movable || []).flatMap(g => g?.ids || [])
  if (movableIds.length > 2) {
    fail(`${where}: tối đa 2 chunk movable (một ở đầu, một ở cuối), hiện ${movableIds.length}`)
  }
  if (new Set(movableIds).size !== movableIds.length) {
    fail(`${where}: chunk movable bị trùng id`)
  }
  for (const id of movableIds) {
    const pos = ids.indexOf(id)
    if (pos !== 0 && pos !== ids.length - 1) {
      fail(`${where}: chunk movable không ở đầu/cuối câu gốc: ${id}`)
    }
  }
  if (chunks.length && !checkAssemblyOrder(assembly, ids).ok) {
    fail(`${where}: trật tự gốc không được checkAssemblyOrder chấp nhận`)
  }
  // Movable only for frontable subordinate/adverbial chunks: coordinate
  // but/and/or clauses and when-clauses never move (meaning/attachment
  // changes), and a final while-contrast clause does not front.
  for (const group of assembly.movable || []) {
    for (const id of group?.ids || []) {
      const chunk = chunks.find(c => c.id === id)
      if (!chunk) continue
      if (/^(but|and|or|yet|so|when|whenever)\b/i.test(chunk.text)) {
        fail(`${where}: chunk movable không hợp lệ (mệnh đề đẳng lập/when): “${chunk.text}”`)
      }
      if (chunks[chunks.length - 1]?.id === id && /^while\b/i.test(chunk.text)) {
        fail(`${where}: mệnh đề while cuối câu không được đưa lên đầu: “${chunk.text}”`)
      }
    }
  }
  // Không chu trình + tồn tại trật tự hợp lệ tái tạo được câu gốc.
  const variantTexts = (chunk, position, total) => {
    const texts = [chunk.text]
    for (const group of assembly.movable || []) {
      const form = (group?.variants || group?.forms)?.[chunk.id]
      if (!form) continue
      if (position === 0 && (form.initial || form.start)) texts.push(form.initial || form.start)
      if (position === total - 1 && (form.final || form.end)) texts.push(form.final || form.end)
    }
    return texts
  }
  let reconstructs = false, anyValid = false
  for (const order of permutations(chunks)) {
    if (!checkAssemblyOrder(assembly, order.map(c => c.id)).ok) continue
    anyValid = true
    const options = order.map((chunk, i) => variantTexts(chunk, i, order.length))
    const combos = options.reduce((acc, opts) => acc.flatMap(prefix => opts.map(o => [...prefix, o])), [[]])
    if (combos.some(parts => normalizeSentence(parts.join(' ')) === normalizeSentence(en))) {
      reconstructs = true; break
    }
  }
  if (!anyValid) fail(`${where}: precedence không có trật tự hợp lệ (chu trình?)`)
  else if (!reconstructs) fail(`${where}: không trật tự hợp lệ nào tái tạo được câu gốc`)
}

let overlayRecords = 0, unmatchedRecords = 0, vocabRecords = 0, relationRecords = 0, clozeCount = 0, assemblyCount = 0
let clozeVariants = 0, clozeNull = 0, assemblyNull = 0, assemblyMovable = 0, assemblyAltOrders = 0
let functionMismatch = 0
const DEV_META = /(sau vá|lỗi gốc|\bfinding\s+(?:P[012]|\d)|\bP[012]\s+gốc|\bF\d{2,}\b|\bpilot\b|xem position|dữ liệu gốc|không tự thêm|ghi nhận thiếu|eSpeak|IPA cũ|\[NP\]|body[12]\/|forecast_to_body1)/i
const checkDevMeta = (text, where) => {
  if (text && DEV_META.test(String(text))) {
    fail(`${where}: còn meta dev trong văn bản học viên: “${String(text).slice(0, 120)}”`)
  }
}
if (overlay) {
  for (const [key, topicOv] of Object.entries(overlay.topics)) {
    checkDevMeta(topicOv.taskNoteVi, `${key}.taskNoteVi`)
    checkDevMeta(topicOv.topicVocab?.nearSynonym?.constraintVi, `${key}.topicVocab`)
    const [year, id] = key.split('/')
    if (!banks[year]?.[id]) { fail(`overlay.topics khoá thừa: ${key}`); continue }
    if (topicOv.taskType && !ENUMS.taskType.includes(topicOv.taskType)) {
      fail(`${key}: taskType không hợp lệ: ${topicOv.taskType}`)
    }
    if (topicOv.taskType === 'other' && !topicOv.taskNoteVi) fail(`${key}: taskType other cần taskNoteVi`)
    const tv = topicOv.topicVocab
    if (tv) {
      if (!tv.term || !tv.vi) fail(`${key}: topicVocab thiếu term/vi`)
      checkIpa(tv.ipa, key)
      checkNearSynonym(tv.nearSynonym, key)
    }
  }
  for (const [key, stanceOv] of Object.entries(overlay.stances)) {
    const [year, id, stanceId] = key.split('/')
    const topic = banks[year]?.[id]
    const stanceKnown = topic?.stances?.[stanceId]
      || (year === '2026' && id === 'de1' && ['guided-positive', 'guided-negative'].includes(stanceId))
    if (!stanceKnown) { fail(`overlay.stances khoá thừa: ${key}`); continue }
    checkDevMeta(stanceOv.label, `${key}.label`)
    checkDevMeta(stanceOv.positionVi, `${key}.positionVi`)
    for (const [i, line] of (stanceOv.argumentChain || []).entries()) {
      checkDevMeta(line, `${key}.argumentChain[${i}]`)
    }
    const para = stanceOv.paraphrase
    if (!para) continue
    for (const [i, line] of (para.analysisVi || []).entries()) {
      checkDevMeta(line, `${key}.analysisVi[${i}]`)
    }
    for (const [i, line] of (para.pitfallsVi || []).entries()) {
      checkDevMeta(line, `${key}.pitfallsVi[${i}]`)
    }
    for (const [i, alt] of (para.alternatives || []).entries()) {
      checkDevMeta(alt.noteVi, `${key}.alternatives[${i}].noteVi`)
    }
    const intro1Key = `${year}/${id}/${stanceId}/intro/-/intro1`
    const intro1Entry = canonical.get(intro1Key)
    const intro1Ov = overlay.records[intro1Key]
    const intro1En = intro1Entry ? effectiveRecord(intro1Entry, intro1Ov).en : ''
    for (const [i, t] of (para.transforms || []).entries()) {
      const where = `${key} transforms[${i}]`
      if (!ENUMS.transform.includes(t.type)) fail(`${where}: type không hợp lệ: ${t.type}`)
      if (t.from) checkSpan(topic.question, t.from, `${where}.from`)
      if (t.to && intro1En) checkSpan(intro1En, t.to, `${where}.to`)
      if (!t.noteVi) warn(`${where}: thiếu noteVi`)
    }
    if (para.preserved) {
      for (const field of ['subject', 'quantifier', 'certainty', 'scope', 'bothSides', 'taskDemand']) {
        if (typeof para.preserved[field] !== 'boolean') fail(`${key}: preserved.${field} phải là boolean`)
      }
    }
    if ((para.alternatives || []).length > 2) {
      warn(`${key}: alternatives có ${para.alternatives.length} mục, UI chỉ hiện 2 đầu và ghi rõ phần còn lại`)
    }
  }
  const resolveEntry = key => {
    if (canonical.has(key)) return canonical.get(key)
    const parts = key.split('/')
    if (parts[4] === '*') {
      for (const route of ['primary', 'sample']) {
        const candidate = [...parts.slice(0, 4), route, parts[5]].join('/')
        if (canonical.has(candidate)) return canonical.get(candidate)
      }
      const prefix = `${parts.slice(0, 4).join('/')}/`
      for (const [candidateKey, entry] of canonical) {
        if (candidateKey.startsWith(prefix) && candidateKey.endsWith(`/${parts[5]}`)) return entry
      }
    }
    return null
  }
  for (const [key, ov] of Object.entries(overlay.records)) {
    const entry = resolveEntry(key)
    if (!entry) { failOrWarn(`overlay.records khoá chưa khớp dữ liệu gốc: ${key}`); unmatchedRecords++; continue }
    overlayRecords++
    const record = effectiveRecord(entry, ov)
    if (!ENUMS.function.includes(ov.function)) failOrWarn(`${key}: function bắt buộc và phải hợp lệ: ${ov.function}`)
    const tableFn = functionForTitle(record.section, record.title || '')
    if (tableFn && ov.function && tableFn !== ov.function) functionMismatch++
    for (const m of ov.modifiers || []) {
      if (!ENUMS.modifiers.includes(m)) fail(`${key}: modifier không hợp lệ: ${m}`)
    }
    if (ov.relationToPrev !== undefined && ov.relationToPrev !== null) {
      if (!ENUMS.relationToPrev.includes(ov.relationToPrev)) fail(`${key}: relationToPrev không hợp lệ: ${ov.relationToPrev}`)
      else relationRecords++
    } else if (!(entry.section === 'intro' && entry.slot === 'intro1')) {
      failOrWarn(`${key}: relationToPrev bắt buộc (chỉ intro1 được null)`)
    }
    if ('linker' in ov && ov.linker !== null) {
      if (!ov.linker.span) fail(`${key}: linker thiếu span (không có từ nối thì ghi linker: null)`)
      else checkSpan(record.en, ov.linker.span, `${key}.linker`)
    }
    for (const [i, ref] of (ov.reference || []).entries()) {
      if (ref.span) checkSpan(record.en, ref.span, `${key}.reference[${i}]`)
    }
    if (Array.isArray(ov.vocab)) {
      if (ov.vocab.length) vocabRecords++
      for (const [i, item] of ov.vocab.entries()) {
        const where = `${key}.vocab[${i}]`
        if (!item.span) fail(`${where}: vocab bắt buộc có span attested trong câu`)
        else checkSpan(record.en, item.span, where)
        if (!item.lemma || !item.pos || !item.vi) failOrWarn(`${where}: thiếu lemma/pos/vi`)
        if (LINKER_LEXICON.includes(String(item.lemma || '').trim().toLowerCase())) {
          fail(`${where}: từ nối “${item.lemma}” thuộc tab Liên kết, không phải thẻ từ vựng`)
        }
        checkIpa(item.ipa, where)
        checkNearSynonym(item.nearSynonym, where)
      }
    } else {
      // Record đã có overlay mà vẫn dựa vào cue fallback: cue phải nguyên văn.
      for (const cue of record.words || []) {
        if (!findCueOccurrences(record.en, cue).length) {
          failOrWarn(`${key}: cue fallback không nguyên văn trong câu: “${cue}”`)
        }
      }
    }
    if (ov.frame) {
      if (!ov.frame.pattern) fail(`${key}: frame thiếu pattern`)
      checkDevMeta(ov.frame.pattern, `${key}.frame.pattern`)
      const markers = (String(ov.frame.pattern || '').match(/\[[^\]]+\]/g) || []).length
      if (markers && markers !== (ov.frame.slots || []).length) {
        failOrWarn(`${key}: frame có ${markers} slot trong pattern nhưng khai ${(ov.frame.slots || []).length} slots`)
      }
      for (const slot of ov.frame.slots || []) {
        if (!ENUMS.slotType.includes(slot.type)) fail(`${key}: slot type không hợp lệ: ${slot.type}`)
        if (!slot.labelVi) fail(`${key}: slot thiếu labelVi`)
      }
    }
    if ('cloze' in ov && ov.cloze === null) {
      clozeNull++
      if (!ov.clozeReasonVi) fail(`${key}: cloze null phải kèm clozeReasonVi`)
    }
    if ('assembly' in ov && ov.assembly === null) {
      assemblyNull++
      if (!ov.assemblyReasonVi) fail(`${key}: assembly null phải kèm assemblyReasonVi`)
    }
    if (ov.cloze) {
      clozeCount++
      if ((ov.cloze.answers || []).length > 1) clozeVariants++
      for (const answer of ov.cloze.answers || []) {
        if (answer.length > 2 && ov.cloze.hintVi
            && new RegExp(`(?<![A-Za-z'’-])${answer.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![A-Za-z'’-])`, 'i').test(ov.cloze.hintVi)) {
          fail(`${key}: hintVi lộ đáp án cloze “${answer}”`)
        }
      }
      const cloze = ov.cloze
      if (!ENUMS.clozeTarget.includes(cloze.target)) fail(`${key}: cloze target không hợp lệ: ${cloze.target}`)
      if (cloze.span) {
        checkSpan(record.en, cloze.span, `${key}.cloze`)
        if (/[.!?]$/.test(cloze.span.text)) fail(`${key}: cloze span chứa dấu câu cuối câu`)
        for (const item of ov.vocab || []) {
          const overlaps = item.span && cloze.span.start < item.span.end && item.span.start < cloze.span.end
          const sameSpan = item.span && cloze.span.start === item.span.start && cloze.span.end === item.span.end
          if (overlaps && !sameSpan) fail(`${key}: cloze span chồng lấn vocab span (cắt giữa cụm cố định)`)
        }
      } else fail(`${key}: cloze thiếu span (không có span an toàn thì ghi cloze: null)`)
      const answers = (cloze.answers || []).map(normalizeAnswer)
      if (!answers.includes(normalizeAnswer(cloze.span?.text))) {
        fail(`${key}: cloze answers phải chứa đáp án gốc “${cloze.span?.text}”`)
      }
      if (new Set(answers).size !== answers.length) fail(`${key}: cloze answers trùng sau chuẩn hoá`)
    }
    if (ov.assembly) {
      const assemblies = Array.isArray(ov.assembly) ? ov.assembly : [ov.assembly]
      const sentenceCount = record.en.split(/(?<=[.!?])\s+(?=[A-Z“"])/).length // '9 p.m. could' không phải câu mới
      if (sentenceCount > 1 && !Array.isArray(ov.assembly)) {
        fail(`${key}: record hai câu phải tách assembly thành mảng theo từng câu hoặc ghi assembly: null`)
      }
      const sentences = record.en.split(/(?<=[.!?])\s+(?=[A-Z“"])/)
      if (Array.isArray(ov.assembly) && sentences.length !== assemblies.length) {
        fail(`${key}: assembly có ${assemblies.length} phần nhưng câu gốc có ${sentences.length} câu`)
      }
      assemblies.forEach((assembly, i) => {
        assemblyCount++
        if ((assembly.movable || []).length) assemblyMovable++
        const validOrders = permutations((assembly.chunks || []).map(c => c.id))
          .filter(order => checkAssemblyOrder(assembly, order).ok).length
        if (validOrders > 1) assemblyAltOrders++
        checkAssembly(assembly, sentences[i] || record.en,
          `${key}.assembly${assemblies.length > 1 ? `[${i}]` : ''}`)
      })
    }
  }
}

/* ------------- Guards: re-sample blocker classes (corpus-wide) ------------- */
{
  const normText = t => String(t || '').trim().toLowerCase().replace(/\s+/g, ' ').replace(/\.$/, '')
  let verbatimFrames = 0, truncatedIdeas = 0, viewArgueCues = 0
  for (const entry of canonical.values()) {
    const r = entry.record
    if (String(r.structure || '').trim() === String(r.en || '').trim()) verbatimFrames++
    const ideaTokens = String(r.idea || '').toLowerCase().match(/[\w']+/g) || []
    const viTokens = String(r.vi || '').toLowerCase().match(/[\w']+/g) || []
    if (normText(r.vi).startsWith(normText(r.idea))
        || (ideaTokens.length && ideaTokens.length < viTokens.length
            && ideaTokens.every((t, i) => t === viTokens[i]))) truncatedIdeas++
    for (const cue of r.words || []) {
      if (/\bview argue$/i.test(String(cue).trim())) viewArgueCues++
    }
  }
  if (verbatimFrames) fail(`formula/structure nguyên văn câu mẫu: ${verbatimFrames} record`)
  if (truncatedIdeas) fail(`idea là tiền tố cắt cụt của vi: ${truncatedIdeas} record`)
  if (viewArgueCues) fail(`cue cắt chủ ngữ+động từ “view argue”: ${viewArgueCues}`)

  if (existsSync('academic-v2.json')) {
    const academic = readJson('academic-v2.json')
    const NON_FINAL_LINKERS = new Set(['more importantly', 'above all',
      'in conclusion', 'to conclude', 'in summary', 'to sum up',
      'as a result', 'moreover', 'furthermore', 'in addition',
      'by contrast', 'in contrast', 'for this reason'])
    const GROWING_HEADS = new Set(['reliance', 'population', 'populations',
      'agency', 'trend', 'contact', 'use', 'number', 'demand', 'pressure',
      'interest', 'awareness', 'concern', 'competition', 'popularity',
      'importance', 'inequality', 'emissions', 'costs', 'prices', 'rates',
      'levels', 'dependence', 'influence', 'income', 'tax', 'risk'])
    const DETERMINERS = new Set(['the', 'a', 'an', 'this', 'that', 'these',
      'those', 'their', 'its', 'his', 'her', 'our', 'your', 'my', 'each',
      'every', 'any', 'some', 'no', 'other', 'another', 'one', 'two',
      'more', 'most', 'much', 'many', 'several', 'all', 'both', 'such'])
    const insteadOfOk = (en, span) => {
      const after = (en.slice(span.end).match(/[A-Za-z']+/g) || [])
        .map(w => w.toLowerCase())
      if (!after.length) return false
      if (after[0].endsWith('ing')) return true
      if (['simply', 'merely'].includes(after[0])) {
        return Boolean(after[1]?.endsWith('ing'))
      }
      return DETERMINERS.has(after[0])
        || ['it', 'them', 'this', 'that', 'these', 'those', 'one']
          .includes(after[0])
    }
    const counts = { badInstead: 0, badGrowing: 0, badPrevent: 0,
      badHints: 0, badMovableLinker: 0, badMovableSub: 0, metaChains: 0,
      metaLabels: 0, badVariants: 0, badAssemblyNull: 0 }
    for (const prompt of academic.prompts || []) {
      const where = `${prompt.year}/${prompt.id}`
      if (/key default|additional_lý do|B2g7|B1partialfix|B2_synthesis/
          .test(prompt.task_type || '')) counts.metaLabels++
      for (const vocab of prompt.tab2_vocabulary || []) {
        if ((vocab.example_en || '').includes(
            'embed within existing subjects major')) {
          fail(`${where}: ví dụ từ vựng de1 sai trật tự từ: ${vocab.example_en}`)
        }
      }
      for (const [stanceId, stance] of Object.entries(prompt.stances || {})) {
        const label = stance.label || ''
        if (/^Mặc định\b|^Lập trường mặc định/.test(label)
            || /key default/.test(label)
            || /^(Largely|Completely|Mainly|Positive|Negative)\b/.test(label)) {
          counts.metaLabels++
        }
        if (prompt.year === 2026 && prompt.id === 'de110'
            && stanceId === 'default' && label !== 'Chủ yếu tích cực') {
          fail(`2026/de110: nhãn lập trường chính phải là “Chủ yếu tích cực”, hiện “${label}”`)
        }
        for (const chain of stance.tab4_argument_chain || []) {
          if (chain.includes('_')
              || /\b(synthesis|integrated|primary|default)\b/i.test(chain)
              || /additional_lý do|B2g7|B1partialfix|B2_synthesis/.test(chain)) {
            counts.metaChains++
          }
        }
        const slots = Object.fromEntries(
          (stance.slots || []).map(s => [s.slot, s]))
        for (const slot of stance.slots || []) {
          if (prompt.year === 2025 && prompt.id === 'de95'
              && /disagree/.test(stanceId)
              && ['intro2', 'conclusion'].includes(slot.slot)) {
            if (/\bunnecessary\b/.test(slot.en)) {
              fail(`2025/de95 ${stanceId}/${slot.slot}: strawman “unnecessary” thay cho “not essential” của đề`)
            }
            if (!slot.en.includes('not essential')
                && !(stanceId === 'completely_disagree'
                     && slot.slot === 'conclusion'
                     && slot.en.includes('important ways')
                     && slot.en.includes('do not guarantee'))) {
              fail(`2025/de95 ${stanceId}/${slot.slot}: phải bác bỏ đúng “not essential”`)
            }
          }
        }
        for (const entry of stance.tab3_sentence_structure || []) {
          const slot = slots[entry.slot]
          if (!slot) continue
          if (entry.formula !== slot.structure || entry.example_en !== slot.en) {
            fail(`${where}/${stanceId}/${entry.slot}: tab3 formula/example_en không khớp slot`)
          }
          const cloze = entry.cloze
          if (cloze?.span) {
            const answers = (cloze.answers || []).map(a => a.toLowerCase())
            const original = cloze.span.text.toLowerCase()
            if ((answers.includes('instead of') && original === 'rather than'
                  && !insteadOfOk(slot.en, cloze.span))
                || (answers.includes('rather than') && original === 'instead of'
                  && !insteadOfOk(slot.en, cloze.span))) counts.badInstead++
            if (['growing', 'increasing'].includes(original)
                && answers.some(a => ['growing', 'increasing'].includes(a)
                    && a !== original)) {
              const head = (slot.en.slice(cloze.span.end)
                .match(/[A-Za-z']+/) || [''])[0].toLowerCase()
              if (!GROWING_HEADS.has(head)) counts.badGrowing++
            }
            if (['prevent', 'avoid'].includes(original)
                && answers.some(a => ['prevent', 'avoid'].includes(a)
                    && a !== original)
                && /suffering/i.test(slot.en.slice(cloze.span.end,
                    cloze.span.end + 30))) counts.badPrevent++
            // Wrong exact-recall variants: suggest (propose/tentative)
            // is not indicate (evidence shows); significant (important)
            // is not substantial/considerable (large in amount); and
            // find/discover do not substitute before determiner-that
            // ("find that amount" cannot become "discover that amount").
            if ((answers.some(a => ['suggest', 'suggests'].includes(a))
                  && answers.some(a => ['indicate', 'indicates'].includes(a)))
                || answers.filter(a => ['significant', 'substantial',
                    'considerable'].includes(a)).length > 1
                || (['find', 'discover'].includes(original)
                    && answers.some(a => ['find', 'discover'].includes(a)
                        && a !== original)
                    && /^\s+that\s+(amount|sum|money)\b/i
                        .test(slot.en.slice(cloze.span.end)))) {
              counts.badVariants++
            }
            const hint = cloze.hintVi || ''
            const en = slot.en
            const wrongHint =
              (['disadvantages', 'advantages'].includes(original)
                && hint.startsWith('Động từ'))
              || (/\bwaste (habits|material|reduction)\b/i.test(en)
                && original === 'waste' && hint.startsWith('Động từ'))
              || (/\ba separate (reason|journey|meal|visit)\b/i.test(en)
                && original === 'separate' && hint.startsWith('Động từ'))
              || (/\bwork (hard|long shifts)\b/i.test(en)
                && original === 'work' && hint.includes('Danh từ bổ nghĩa'))
              || (/\bwork experience\b/i.test(en) && original === 'work'
                && hint.startsWith('Động từ'))
              || (/\bpractice (in|through)\b/i.test(en)
                && original === 'practice' && hint.startsWith('Động từ'))
              || (/\brespond to needs that\b/i.test(en)
                && original === 'needs' && hint.startsWith('Động từ'))
              || (/\bthat appeared in\b/i.test(en) && original === 'appeared'
                && hint.includes('Phân từ'))
              || (/\bis also crucial for\b/i.test(en)
                && original === 'crucial'
                && !hint.includes('Tính từ vị ngữ'))
              || (original.endsWith('ing') && hint.startsWith('Tính từ')
                && /\b(whether|support|favour|justify|fears|from|aimed at)\s+\w*ing\b/i
                  .test(en))
            if (wrongHint) counts.badHints++
            // Adjective/noun homographs in context (round-3): an
            // attributive -ed/-ing head before a noun is an adjective
            // (protected funding, limited budgets, demanding jobs,
            // engaging presentation, existing venues, increasing
            // numbers, shared facilities, stated rules, repeated
            // exposure, living expenses, working conditions,
            // developing regions), not a verb/participle/gerund; a
            // passive/perfect participle (is regarded, are applied,
            // has corrected, have finished, can be shared) is not a
            // participle modifier; noun homographs (the claim that,
            // study habits, support session/networks, pay packet,
            // funding preference) are not verbs; and complete after a
            // modal is a verb, not an adjective.
            {
              const beforeWords = (en.slice(0, cloze.span.start)
                .toLowerCase().match(/[a-z']+/g) || [])
              const afterWords = (en.slice(cloze.span.end)
                .toLowerCase().match(/[a-z']+/g) || [])
              const prev = beforeWords[beforeWords.length - 1] || ''
              const prev2 = beforeWords[beforeWords.length - 2] || ''
              const nxt = afterWords[0] || ''
              const BE = ['is', 'are', 'was', 'were', 'am', 'be', 'been',
                'being', 'get', 'gets', 'got']
              const HAVE = ['has', 'have', 'had']
              const MODAL = ['can', 'could', 'may', 'might', 'must',
                'should', 'would', 'will', 'shall', 'cannot']
              const NON_NOUN_NEXT = new Set([...BE, ...HAVE, ...MODAL,
                'in', 'on', 'at', 'for', 'with', 'from', 'by', 'of', 'to',
                'into', 'through', 'during', 'against', 'between',
                'among', 'under', 'over', 'without', 'within', 'about',
                'as', 'than', 'and', 'or', 'but', 'that', 'which', 'who',
                'the', 'a', 'an', 'this', 'these', 'those', 'it', 'they',
                'we', 'he', 'she', 'you', 'i', 'entirely', 'instantly',
                'fairly', 'together', 'hard', 'well'])
              const attributive = ['protected', 'limited', 'demanding',
                'engaging', 'existing', 'increasing', 'shared', 'stated',
                'repeated', 'living', 'working', 'developing']
                .includes(original)
                && nxt && !NON_NOUN_NEXT.has(nxt) && !nxt.endsWith('ly')
                && ![...BE, ...HAVE, ...MODAL, 'to', 'by', 'while',
                  'when', 'before', 'after', 'spent', 'favour', 'favor']
                  .includes(prev)
              const passivePerfect = ['applied', 'regarded', 'corrected',
                'finished', 'shared'].includes(original)
                && ([...BE, ...HAVE].includes(prev)
                  || [...BE, ...HAVE].includes(prev2)
                  || (['and', 'or'].includes(prev)
                    && beforeWords.slice(-8).some(w => BE.includes(w))))
              const nounHomograph =
                (original === 'claim' && DETERMINERS.has(prev))
                || (original === 'study' && nxt === 'habits')
                || (original === 'pay' && nxt === 'packet')
                || (original === 'support'
                    && ['session', 'networks', 'afterwards'].includes(nxt))
                || (original === 'funding'
                    && (nxt === 'preference'
                      || ['public', 'university', 'scarce', 'general']
                        .includes(prev)
                      || (!prev && ['fails', 'for'].includes(nxt))
                      || (prev === 'and' && nxt === 'beyond')))
                || (original === 'disadvantages'
                    && hint.includes('làm chủ thể')
                    && beforeWords.includes('outweigh')
                    && beforeWords.indexOf('outweigh')
                        > beforeWords.lastIndexOf('whether'))
              const completeVerb = original === 'complete'
                && (MODAL.includes(prev) || prev === 'to'
                  || (prev === 'enough' && prev2 === 'easy'))
              const supportVerb = original === 'support'
                && prev === 'and' && nxt === 'affected'
              if ((attributive
                    && !hint.startsWith('Tính từ')
                    && !hint.startsWith('Danh từ bổ nghĩa'))
                  || (passivePerfect
                    && !hint.includes('bị động')
                    && !hint.includes('hoàn thành'))
                  || (nounHomograph && !hint.startsWith('Danh từ'))
                  || (completeVerb && !hint.startsWith('Động từ'))
                  || (supportVerb && !hint.startsWith('Động từ'))) {
                counts.badHints++
              }
            }
          }
          if (entry.assembly === null) {
            const reason = entry.assemblyReasonVi || ''
            const wordCount = (slot.en.match(/[A-Za-z']+/g) || []).length
            // A 10+ word sentence is not "too short" for assembly;
            // the reason must name the real structural obstacle.
            if (!reason || (/quá ngắn/i.test(reason) && wordCount >= 10)) {
              counts.badAssemblyNull++
            }
          }
          const assemblies = Array.isArray(entry.assembly)
            ? entry.assembly : entry.assembly ? [entry.assembly] : []
          for (const assembly of assemblies) {
            const chunks = Object.fromEntries(
              (assembly.chunks || []).map(c => [c.id, c]))
            for (const movable of assembly.movable || []) {
              for (const id of movable.ids || []) {
                const text = String(chunks[id]?.text || '').trim().toLowerCase()
                if (NON_FINAL_LINKERS.has(text.replace(/,$/, ''))) {
                  counts.badMovableLinker++
                }
                if (/^(because|since|unless|although|even though|even if|whereas|if)\b/
                    .test(text)) {
                  const idx = slot.en.toLowerCase().indexOf(text.slice(0, 20))
                  const preceding = idx > 0 ? slot.en.slice(0, idx) : ''
                  if (preceding.includes(';')
                      || /,\s+(but|and|yet|so)\s+/.test(preceding)
                      || /\b(but|and)\s+(I|we|they|he|she|it|this|these|those)\b/
                        .test(preceding)) counts.badMovableSub++
                }
              }
            }
          }
        }
      }
    }
    if (counts.badInstead) fail(`cloze instead of/rather than sai ngữ cảnh: ${counts.badInstead}`)
    if (counts.badGrowing) fail(`cloze growing/increasing ngoài whitelist: ${counts.badGrowing}`)
    if (counts.badPrevent) fail(`cloze prevent/avoid + suffering: ${counts.badPrevent}`)
    if (counts.badHints) fail(`gợi ý loại từ sai ngữ cảnh (homograph tính từ/danh từ/động từ, phân từ bị động/hoàn thành, gerund): ${counts.badHints}`)
    if (counts.badMovableLinker) fail(`linker không đứng cuối câu bị movable: ${counts.badMovableLinker}`)
    if (counts.badMovableSub) fail(`mệnh đề phụ movable qua dấu chấm phẩy/đẳng lập: ${counts.badMovableSub}`)
    if (counts.badVariants) fail(`cloze variant sai nghĩa (suggest/indicate, significant/substantial/considerable, find/discover + that amount): ${counts.badVariants}`)
    if (counts.badAssemblyNull) fail(`assembly null thiếu lý do hoặc lý do “quá ngắn” sai cho câu dài: ${counts.badAssemblyNull}`)
    if (counts.metaChains) fail(`chuỗi lập luận còn mã máy/meta: ${counts.metaChains}`)
    if (counts.metaLabels) fail(`nhãn lập trường còn Mặc định/mã máy/tiếng Anh: ${counts.metaLabels}`)
    console.log('re-sample guards:', counts)
  }

  const indexSource = readFileSync('index.html', 'utf8')
  if (indexSource.includes('(${code})') || indexSource.includes("default: 'Mặc định'")) {
    fail('index.html: menu còn hiển thị mã stance/route thô hoặc nhãn Mặc định')
  }
  if (readFileSync('language-lab.js', 'utf8').includes('Đã loại')) {
    fail('language-lab.js: Tab 2 còn bookkeeping “Đã loại...”')
  }
}

console.log('overlay:', {
  source: overlaySource,
  topics: overlay ? Object.keys(overlay.topics).length : 0,
  stances: overlay ? Object.keys(overlay.stances).length : 0,
  records: overlayRecords,
  coveragePct: canonical.size ? +(100 * overlayRecords / canonical.size).toFixed(2) : 0,
  vocabRecords, relationRecords, clozeCount, clozeVariants, clozeNull,
  assemblyCount, assemblyMovable, assemblyAltOrders, assemblyNull,
  functionMismatch, unmatchedRecords,
})

if (overlay && overlayRecords) {
  if (!clozeCount) fail('clozeCount phải > 0: chưa có overlay cloze nào')
  if (!assemblyCount) fail('assemblyCount phải > 0: chưa có overlay assembly nào')
  if (!clozeVariants) fail('phải có cloze với đáp án thay thế được chấp nhận')
  if (!assemblyAltOrders) fail('phải có assembly nhận trật tự thay thế (partial order)')
}

/* ---------------- Khẳng định âm: logic cũ đã bị xoá ---------------- */
const labSource = readFileSync('language-lab.js', 'utf8')
for (const banned of ['One key point is that', 'has attracted attention', 'public transit',
  'const equivalents', 'const phrases', 'const patterns']) {
  assert(!labSource.includes(banned), `language-lab.js còn chứa logic cũ: ${banned}`)
}

/* ---------------- Unit test logic thuần ---------------- */
// Classifier: mọi dòng bảng, xung đột Admittedly, title lạ, mark không đổi function.
for (const [pair, fn] of Object.entries(FUNCTION_TABLE)) {
  const [section, title] = pair.split('|')
  assert.equal(classifyRecord({ section, title, en: 'A sentence.', mark: 'S3' }, null).fn, fn, pair)
}
{
  const c = classifyRecord(
    { section: 'body2', title: 'Luận điểm chính', mark: 'S1', en: 'Admittedly, typing is faster.' }, null)
  assert.equal(c.fn, 'topic_sentence')
  assert.deepEqual(c.modifiers, ['concession'])
  assert.equal(c.needsReview, true)
  assert.equal(classifyRecord({ section: 'body1', title: 'Tiêu đề lạ', en: 'X.' }, null).fn, 'unknown')
  assert.equal(classifyRecord({ section: 'intro', title: 'Luận điểm chính', en: 'X.' }, null).fn, 'unknown',
    'không suy diễn chéo section')
  assert.equal(classifyRecord({ section: 'body1', title: 'Cơ chế', mark: 'S3', en: 'X.' }, null).fn, 'mechanism')
  assert.equal(classifyRecord({ section: 'body1', title: 'Minh họa', mark: 'S3', en: 'X.' }, null).fn, 'example')
  assert.equal(classifyRecord(
    { section: 'body1', title: 'Cơ chế', en: 'X.' }, { function: 'consequence' }).source, 'overlay')
}
// Linker detection: cụm dài nhất, sau dấu chấm, không bắt giữa mệnh đề.
assert.equal(detectLinker('On the other hand, costs rise.').text, 'On the other hand')
assert.equal(detectLinker('Costs rise. However, quality falls.').text, 'However')
assert.equal(detectLinker('This, however, is different.'), null)
// Biên từ: bốn ca audit §6.1 phải bị loại.
assert.equal(findCueOccurrences('unaffordable housing is common', 'affordable housing').length, 0)
assert.equal(findCueOccurrences('pedestrian zones expand', 'pedestrian zone').length, 0)
assert.equal(findCueOccurrences('he routinely speeds', 'routinely speed').length, 0)
assert.equal(findCueOccurrences('environmental footprints grow', 'environmental footprint').length, 0)
assert.equal(findCueOccurrences('Affordable housing matters; affordable housing helps.', 'affordable housing').length, 2)
assert.equal(spanIsSafe('unaffordable housing', { start: 2, end: 20, text: 'affordable housing' }), false)
// Cloze: đáp án thay thế, chuẩn hoá, ngoài danh sách bị từ chối.
{
  const cloze = { span: { start: 0, end: 5, text: 'argue' }, answers: ['argue', 'contend'] }
  assert(clozeAccepts(cloze, ' Contend '))
  assert(clozeAccepts(cloze, 'argue.'))
  assert(!clozeAccepts(cloze, 'claim'))
  assert(!clozeAccepts(cloze, ''))
  // Frame/ghi chú không được lộ đáp án trước lần thử đầu tiên.
  assert.equal(maskClozeAnswers('Supporters argue that X; contend that Y.', cloze),
    'Supporters ____ that X; ____ that Y.')
  assert.equal(maskClozeAnswers('arguments about arguing', cloze),
    'arguments about arguing', 'không che mảnh trong từ khác')
}
// Assembly: partial order nhận trật tự thay thế, từ chối vi phạm, equivalent, shuffle seed.
{
  const assembly = {
    chunks: [
      { id: 'link', role: 'linker', text: 'However,' },
      { id: 'subj', role: 'subject_np', text: 'teams' },
      { id: 'verb', role: 'verb_phrase', text: 'benefit' },
      { id: 'pp', role: 'prepositional_phrase', text: 'from speed' },
    ],
    precedence: [['subj', 'verb'], ['verb', 'pp']],
    movable: [{ ids: ['link'], variants: { link: { initial: 'However,', final: 'however' } } }],
    equivalent: [],
  }
  assert(checkAssemblyOrder(assembly, ['link', 'subj', 'verb', 'pp']).ok)
  assert(checkAssemblyOrder(assembly, ['subj', 'verb', 'pp', 'link']).ok, 'linker cuối câu phải được nhận')
  const bad = checkAssemblyOrder(assembly, ['verb', 'subj', 'pp', 'link'])
  assert(!bad.ok && bad.violated.join() === 'subj,verb')
  // Movable chunks never sit in the middle, even when every precedence
  // pair is satisfied (the round-3 blocker).
  for (const order of [['subj', 'link', 'verb', 'pp'],
    ['subj', 'verb', 'link', 'pp']]) {
    const result = checkAssemblyOrder(assembly, order)
    assert(!result.ok && result.reason === 'movable_position',
      `movable ở giữa phải bị từ chối: ${order.join(',')}`)
  }
  for (const order of permutations(['link', 'subj', 'verb', 'pp'])) {
    const expected = (order[0] === 'link' || order[order.length - 1] === 'link')
      && order.indexOf('subj') < order.indexOf('verb')
      && order.indexOf('verb') < order.indexOf('pp')
    assert.equal(checkAssemblyOrder(assembly, order).ok, expected, order.join(','))
  }
  // Non-movable relative order is enforced even with no precedence pairs.
  const noPrecedence = { ...assembly, precedence: [] }
  assert(checkAssemblyOrder(noPrecedence, ['subj', 'verb', 'pp', 'link']).ok)
  const fixedBad = checkAssemblyOrder(noPrecedence, ['link', 'pp', 'subj', 'verb'])
  assert(!fixedBad.ok && fixedBad.reason === 'fixed_order',
    'chunk cố định đảo thứ tự tương đối phải bị từ chối')
  // Two movable chunks: exactly one fronted, the other final. Stacking
  // both at the front, both at the end, or parking one in the middle
  // is rejected; swapping which one fronts is accepted.
  const twoMovable = {
    chunks: [
      { id: 'front', role: 'concession_clause', text: 'Although costs rise,' },
      { id: 'subj', role: 'subject_np', text: 'the scheme' },
      { id: 'verb', role: 'verb_phrase', text: 'still helps families' },
      { id: 'final', role: 'subordinate_clause', text: 'because rents are capped' },
    ],
    precedence: [['subj', 'verb']],
    movable: [
      { ids: ['front'], variants: { front: { initial: 'Although costs rise,', final: ', although costs rise' } } },
      { ids: ['final'], variants: { final: { initial: 'Because rents are capped,', final: 'because rents are capped' } } },
    ],
    equivalent: [],
  }
  assert(checkAssemblyOrder(twoMovable, ['front', 'subj', 'verb', 'final']).ok,
    'một mệnh đề ở đầu + một mệnh đề ở cuối phải được nhận')
  assert(checkAssemblyOrder(twoMovable, ['final', 'subj', 'verb', 'front']).ok,
    'đổi mệnh đề nào lên đầu vẫn phải được nhận')
  for (const order of [['front', 'final', 'subj', 'verb'],
    ['final', 'front', 'subj', 'verb'],
    ['subj', 'verb', 'front', 'final'],
    ['subj', 'front', 'verb', 'final'],
    ['front', 'subj', 'final', 'verb']]) {
    assert(!checkAssemblyOrder(twoMovable, order).ok,
      `hai movable xếp chồng/ở giữa phải bị từ chối: ${order.join(',')}`)
  }
  for (const order of permutations(['front', 'subj', 'verb', 'final'])) {
    const expected = order.indexOf('subj') < order.indexOf('verb')
      && [0, 3].includes(order.indexOf('front'))
      && [0, 3].includes(order.indexOf('final'))
    assert.equal(checkAssemblyOrder(twoMovable, order).ok, expected, order.join(','))
  }
  const equivalent = {
    chunks: [
      { id: 'a1', role: 'subject_np', text: 'the' },
      { id: 'v', role: 'verb_phrase', text: 'works' },
      { id: 'a2', role: 'object_np', text: 'the' },
    ],
    precedence: [['a1', 'v']],
    equivalent: [['a1', 'a2']],
  }
  assert(checkAssemblyOrder(equivalent, ['a2', 'v', 'a1']).ok, 'chunk tương đương hoán đổi không tính sai')
  const shuffled = shuffleChunks(assembly, '2026/de1/guided-positive/body2/sample/compare')
  assert(!checkAssemblyOrder(assembly, shuffled.map(c => c.id)).ok, 'xáo trộn không được ra trật tự hợp lệ')
  assert.deepEqual(shuffled.map(c => c.id),
    shuffleChunks(assembly, '2026/de1/guided-positive/body2/sample/compare').map(c => c.id),
    'cùng seed phải tái hiện được')
  assert.notDeepEqual(shuffled.map(c => c.id), ['subj', 'verb', 'pp', 'link'], 'không phải rotation cố định')
}
// Overlay fragments merge.
{
  const merged = normalizeOverlay([
    { records: { a: { function: 'reason' } } },
    { fragments: [{ records: { b: { function: 'example' } }, topics: { '2025/de1': {} } }] },
  ])
  assert.deepEqual(Object.keys(merged.records).sort(), ['a', 'b'])
  assert.equal(normalizeOverlay(null), null)
  assert.equal(normalizeOverlay({ version: 'academic-v2' }), null)
}

for (const message of warnings.slice(0, 20)) console.log('warning:', message)
if (warnings.length > 20) console.log(`warning: … và ${warnings.length - 20} warning nữa (tổng ${warnings.length})`)
if (suppressedWarnings) console.log(`warning: ${suppressedWarnings} thiếu sót schema fragments pilot (function/relation/frame slots/cue) đã đếm gộp`)
if (errors.length) {
  console.error(`\n${errors.length} lỗi validate:`)
  for (const message of errors.slice(0, 80)) console.error('-', message)
  if (errors.length > 80) console.error(`… và ${errors.length - 80} lỗi nữa`)
  process.exit(1)
}
console.log('check.js: OK')
