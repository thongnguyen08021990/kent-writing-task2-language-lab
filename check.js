// Validator Language Lab: đếm cấu trúc + classifier + cue coverage +
// overlay academic-v2 (nếu có) + unit test logic thuần (spec §10).
// Overlay chưa có không phải lỗi: in coverage 0 và vẫn kiểm phần còn lại.
// Nếu academic-v2.json chưa merge, fragments/*.json (và academic-v2/*.json)
// được merge tạm để validate sớm đúng schema sẽ render.
import { topics } from './lab-topics.js'
import {
  FUNCTION_TABLE, LINKER_LEXICON, SLOT_TYPE_LABELS, alignedSlotTexts,
  assembleChunkText,
  assemblySentenceParts, buildNearSynonym, classifyRecord, clozeAccepts,
  clozeAnswers, clozeFrameMaskInfo, clozeVariantFrameOk,
  correctClozeHintVi,
  deriveByGerundMovable, deriveMovableAdjuncts,
  deriveRelationToPrev,
  derivedFunctionTitle, detectLinker, isEmbeddedScopeMovable,
  deriveRelation, functionForTitle, findCueOccurrences, hasAuthorWeighing,
  hasAuthorHeadWeighing, hasWeighingEvidence, isAttributedHead,
  isAuthorSynthesisHead, isFragmentExample, prevIsMixedEffects,
  isIdeaDuplicate, isMainRouteCode,
  makeFrame, maskClozeAnswers, normalizeAnswer, normalizeFrame,
  normalizeOverlay,
  numberedFramePattern, slotChipTexts,
  routeMenuEntries, safeSubstitutionTest, shuffleChunks, weighingFallback,
  checkAssemblyOrder, spanIsSafe, isGeneralClaimExample,
  isUsableOverlay, isUsableYearBank, parseOverlayJsonTextChunked,
  EXPECTED_OVERLAY_EQUIVALENT_GROUPS,
  EXPECTED_OVERLAY_RECORD_KEY_DIGEST,
  EXPECTED_OVERLAY_STANCE_KEY_DIGEST, overlayKeySetDigest,
  semanticFunctionOverride, isInfinitiveToCloze,
} from './language-lab.js'
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import assert from 'node:assert/strict'

const readJson = path => JSON.parse(readFileSync(path, 'utf8'))
const errors = []
const warnings = []
const fail = msg => errors.push(msg)
const warn = msg => warnings.push(msg)
// Ý (idea) là gist tiếng Việt cho học viên: không để shorthand/meta tiếng
// Anh (View A, best way, proportionate, personal touch…) lọt vào. Từ vay
// mượn đã Việt hoá (internet, online, video, carbon…) không thuộc lớp này.
const IDEA_ENGLISH_META = /\b(view|vs|some|important|way|vertical|horizontal|only|people|main|best|vital|effort|alternatives?|growth|venue|agree|more|short-haul|schooling|should|stopped|sprawl|purpose|anyone|create|safeguards|low-rise|hedge|science|overcrowded|outweigh|leftovers|equal|often|impossible|fully|responsible|responsibility|basic|accessible|proportionate|nothing|public support|expansion|free entitlement|intro|carers|workload|burnout|overtime|importance|health promotion|most|ever|worsen|interest|income-linked payments|personal touch|coaching)\b/i

/* ---------------- Đếm cấu trúc (giữ nguyên assert cũ) ---------------- */
assert.equal(Object.keys(topics).length, 270)
const banks = {}
const canonical = new Map() // key -> {year,topicId,stanceId,section,routeId,slot,record,topic}
const addCanonical = (year, topicId, stanceId, section, routeId, slot, record, topic) => {
  const route = (section === 'body1' || section === 'body2') ? routeId : '-'
  canonical.set(`${year}/${topicId}/${stanceId}/${section}/${route}/${slot}`,
    { year, topicId, stanceId, section, routeId: route, slot, record, topic })
}
// Round-27: 2025 branches 1440 -> 1442 (de52 completely_disagree
// body2 gained two alternative mitigation routes; profiles 289
// unchanged, recount verified in round27_sync phase B).
for (const [year, n, p, b] of [[2025, 115, 289, 1442], [2026, 155, 339, 1380]]) {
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
let ideaEqualsVi = 0, placeholderRecords = 0, ideaEnglishMeta = 0
for (const entry of canonical.values()) {
  const r = entry.record
  if (String(r.idea || '').trim() === String(r.vi || '').trim()) ideaEqualsVi++
  if (IDEA_ENGLISH_META.test(String(r.idea || ''))) ideaEnglishMeta++
  if (/(\b(undefined|null|TODO|TBD|placeholder|lorem ipsum)\b|\[NP\])/i.test(
    [r.en, r.vi, r.idea, r.title, r.structure].join(' '))) placeholderRecords++
}
const cueTotals = Object.values(cueStats).reduce((a, x) => ({
  emptyWords: a.emptyWords + x.emptyWords, invalidCues: a.invalidCues + x.invalidCues,
}), { emptyWords: 0, invalidCues: 0 })
if (cueTotals.emptyWords) fail(`words rỗng: ${cueTotals.emptyWords} record (systemic pass phải suy cue attested)`)
if (cueTotals.invalidCues) fail(`cue không nguyên văn biên từ: ${cueTotals.invalidCues}`)
if (ideaEqualsVi) fail(`idea trùng vi: ${ideaEqualsVi} record`)
if (ideaEnglishMeta) fail(`idea còn meta/shorthand tiếng Anh: ${ideaEnglishMeta} record`)
if (placeholderRecords) fail(`placeholder/undefined/null: ${placeholderRecords} record`)
console.log('systemic:', { ideaEqualsVi, ideaEnglishMeta, placeholderRecords, ...cueTotals })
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
    'clarification', 'link_back', 'synthesis',
    // Round-29: Khuyến nghị = recommendation (relation solution).
    'recommendation', 'conclusion'],
  modifiers: ['concession', 'comparison', 'condition', 'contrast', 'addition'],
  relationToPrev: ['restatement', 'stance_forecast', 'reason', 'mechanism', 'specification',
    'example', 'evidence', 'consequence', 'addition', 'contrast', 'concession',
    'comparison', 'weighing', 'limitation', 'synthesis', 'conclusion', 'sequence',
    // Round-26 JS relations: integrated body1 attributed head opens
    // the first view (topic_view, 64 heads) and a body2 head titled
    // (giải pháp) introduces the solution (solution, 3 heads).
    'topic_view', 'solution'],
  transform: ['lexical_substitution', 'voice_change', 'nominalisation', 'clause_restructure',
    'word_class_change', 'quantifier_preserved', 'attribution_change', 'scope_preserved'],
  nearSynonymRelation: ['substitutable_in_context', 'narrower', 'broader',
    'related_not_substitutable', 'register_variant'],
  clozeTarget: ['linker', 'verb_pattern', 'collocation_head', 'preposition'],
  slotType: ['noun_phrase', 'clause', 'verb_ing', 'bare_infinitive', 'to_infinitive',
    'adjective_phrase', 'adverbial', 'prepositional_phrase', 'verb_phrase', 'content',
    'indirect_question', 'reduced_indirect_question', 'relative_to_infinitive'],
}
// Chip loại cụm hiển thị cho học viên phải khớp đúng tập slot type được
// validator chấp nhận: type mới mà thiếu nhãn chip (hoặc ngược lại) là lỗi.
if (JSON.stringify([...ENUMS.slotType].sort())
    !== JSON.stringify(Object.keys(SLOT_TYPE_LABELS).sort())) {
  fail(`ENUMS.slotType lệch SLOT_TYPE_LABELS (chip): ${
    ENUMS.slotType.filter(t => !SLOT_TYPE_LABELS[t]).join(',') || '-'} / ${
    Object.keys(SLOT_TYPE_LABELS).filter(t => !ENUMS.slotType.includes(t)).join(',') || '-'}`)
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
  // FULLREAD B rechunk: two-sentence parts can reach 8 chunks.
  if (chunks.length < 2 || chunks.length > 8) fail(`${where}: assembly phải có 2–8 chunk, hiện ${chunks.length}`)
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
  // Movable groups may only sit at an end of the sentence (see
  // checkAssemblyOrder): at most two groups (one initial, one final),
  // each originally a contiguous block at an end, no duplicate ids,
  // and the original order itself must be accepted.  Round-27: a
  // group may span two chunks (split if-clause "If some of them can
  // switch without losing access" + "to work," derived by
  // deriveMovableAdjuncts, 5 records), so contiguity is checked per
  // group, not per chunk id.
  const movableGroups = assembly.movable || []
  const movableIds = movableGroups.flatMap(g => g?.ids || [])
  // REOPEN C26: derivation thêm nhóm mệnh đề phụ/it-is-argued ở
  // giữa câu gốc (because trước while, it is claimed chen giữa)
  // nên tối đa 3 nhóm; nhóm giữa phải có dạng initial+final.
  // FULLREAD D generic adjunct derivation: up to 4 groups.
  if (movableGroups.length > 4) {
    fail(`${where}: tối đa 4 nhóm movable, hiện ${movableGroups.length}`)
  }
  if (new Set(movableIds).size !== movableIds.length) {
    fail(`${where}: chunk movable bị trùng id`)
  }
  for (const group of movableGroups) {
    const gids = group?.ids || []
    const positions = gids.map(id => ids.indexOf(id))
    const contiguousAtEnd = positions.length
      && positions.every((pos, i) => pos === positions[0] + i)
      && (positions[0] === 0
        || positions[positions.length - 1] === ids.length - 1)
    // Round 36: if ngay sau từ nối mở đầu (For example, if…,
    // subject…) suy movable để đứng medial trước while cuối câu
    // (#57); nhóm một mảnh if ở vị trí 1 sau linker là hợp lệ.
    const ifAfterLinker36 = gids.length === 1
      && positions[0] === 1
      && /^if\b/i.test(chunks[1]?.text || '')
      && /^(for example|for instance|however|overall|on balance),?$/i
        .test(String(chunks[0]?.text || '').trim())
    // Round 37: khối when bị cắt hai mảnh giữa câu, ngay trước
    // mệnh đề độc lập sau dấu chấm phẩy (#25), suy movable đưa
    // lên đầu; vị trí gốc giữa câu là hợp lệ.
    const whenSplitSemi37 = gids.length === 2
      && positions.every((pos, i) => pos === positions[0] + i)
      && /^when\b/i.test(chunks[positions[0]]?.text || '')
      && /^and\b/i.test(chunks[positions[0] + 1]?.text || '')
      && /;\s*$/.test(String(
        chunks[positions[0] + 1]?.text || '').trim())
      && chunks[positions[1] + 1]?.role === 'main_clause'
    const reopenMedial44 = positions.length
      && positions.every((pos, i) => pos === positions[0] + i)
      && /^(because|although|even though|even when|even if|whereas|when|while|since|unless|where|so that|before|after|rather than|instead of|without|by|with|in|on|at|for|through|among|during|despite|under|over|between|across|within|upon|against|towards?|to|if|as|once|provided|however|overall|on balance|admittedly|nevertheless|for example|for instance|by contrast|in contrast|more importantly|it is (argued|claimed|believed|suggested|said)|(?:some|many|others|critics|supporters|opponents|proponents|advocates|detractors|some people|many people)\s+(?:maintain|argue|claim|contend|assert|believe|say|suggest|hold|stress)|[a-z]+ing|[a-z]+(?:ed|en)\s+by)\b/i
        .test(String(chunks[positions[0]]?.text || '').trim())
      && gids.every(id => {
        const form = (group?.variants || group?.forms)?.[id]
        // FULLREAD check18: an adjunct immediately before a
        // but-main-clause (or the rather-than tail of a supported
        // participle, de146) legitimately offers initial+medial
        // only; a final form after but/rather-than would change
        // scope, so validate must not demand one.
        const nextChunk = chunks[positions[positions.length - 1] + 1]
        const initialMedialOnly = form?.initial && form?.medial
          && nextChunk
          && ((nextChunk.role === 'main_clause'
              && /^but\b/i.test(String(nextChunk.text || '').trim()))
            || (nextChunk.role === 'adverbial'
              && /^rather than\b/i
                .test(String(nextChunk.text || '').trim())))
        return form?.initial && (form?.final || form?.end
          || positions[positions.length - 1] === ids.length - 1
          || initialMedialOnly)
      })
    if (!contiguousAtEnd && !ifAfterLinker36 && !whenSplitSemi37
        && !reopenMedial44) {
      fail(`${where}: nhóm movable không ở đầu/cuối câu gốc: ${gids.join('+')}`)
    }
  }
  if (chunks.length && !checkAssemblyOrder(assembly, ids).ok) {
    fail(`${where}: trật tự gốc không được checkAssemblyOrder chấp nhận`)
  }
  // Movable only for frontable subordinate/adverbial chunks: coordinate
  // but/and/or/yet/so clauses never move (meaning/attachment changes).
  // Round-27: when/while adjuncts DO move -- deriveMovableAdjuncts in
  // language-lab.js derives them conservatively (complete finite
  // main-clause adjunct at an end, not reduced/embedded/list-cut;
  // 532 derived adjunct groups integrated, 247 when + 132 final-while
  // among them), and fronting/trailing such an adjunct is the natural
  // equivalent order the assembly exercise must accept.  The old
  // blanket when/final-while ban contradicted that derivation and
  // failed 382 derived groups; coordinate clauses stay banned.
  for (const group of assembly.movable || []) {
    const gids = group?.ids || []
    // Round-30: mảnh "and…" là vế thứ hai của mệnh đề because bị
    // cắt hai mảnh, movable theo nhóm với mảnh because ngay trước
    // nó ("…because practical services support independence" +
    // "and modern communication helps them stay connected") thì
    // hợp lệ; mệnh đề đẳng lập đứng một mình vẫn bị cấm.
    const becauseSplitGroup = gids.length === 2
      && /^(because|since|if|although|even though)\b/i.test(
        chunks.find(c => c.id === gids[0])?.text || '')
    // Round 37: mảnh and là phần tiếp nối của khối even though/
    // when bị cắt mảnh (#20 and supervised practice, #25 and
    // targeted feedback;) movable theo khối thì hợp lệ.
    const adjunctSplitGroup37 = gids.length >= 2
      && /^(even though|even when|even if|whereas|when|while|because|since|although|unless|so that|before|after|if|rather than)\b/i.test(
        // CONFIRM9 C25: mảnh and là tiếp nối của khối rather-than
        // bound ("rather than merely knowing the dates" + "and
        // causes of the conflict", de98-2025) movable theo khối
        // thì hợp lệ như khối adjunct bị cắt mảnh ở trên.
        chunks.find(c => c.id === gids[0])?.text || '')
    for (const id of gids) {
      const chunk = chunks.find(c => c.id === id)
      if (!chunk) continue
      // Round 35: "so that…" là mệnh đề mục đích phụ thuộc, không
      // phải vế đẳng lập "so…"; movable đưa lên đầu được.
      // Round 36: mảnh and/or là phần tiếp nối của khối
      // because/if bị cắt hai mảnh (because… + and/or…; if… +
      // and the exception stays temporary, #25) movable theo
      // khối thì hợp lệ.
      if (/^(but|and|or|yet|so)\b/i.test(chunk.text)
          && !/^so that\b/i.test(chunk.text)
          && !(becauseSplitGroup && id === gids[1]
            && /^(and|or)\b/i.test(chunk.text))
          && !(adjunctSplitGroup37 && id !== gids[0]
            && /^(and|or|but)\b/i.test(chunk.text))) {
        fail(`${where}: chunk movable không hợp lệ (mệnh đề đẳng lập): “${chunk.text}”`)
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
    // FULLREAD B6 parenthetical: renderer inserts the first
    // comma ("Intelligence, it is claimed, is…").
    if (combos.some(parts => normalizeSentence(parts.join(' ')) === normalizeSentence(en)
        || normalizeSentence(assembleChunkText(parts, en)) === normalizeSentence(en))) {
      reconstructs = true; break
    }
  }
  if (!anyValid) fail(`${where}: precedence không có trật tự hợp lệ (chu trình?)`)
  else if (!reconstructs) fail(`${where}: không trật tự hợp lệ nào tái tạo được câu gốc`)
}

let overlayRecords = 0, unmatchedRecords = 0, vocabRecords = 0, relationRecords = 0, clozeCount = 0, assemblyCount = 0
let clozeVariants = 0, clozeNull = 0, assemblyNull = 0, assemblyMovable = 0, assemblyAltOrders = 0
let functionMismatch = 0, weighingFallbackAllowed = 0, weighingChecked = 0
let derivedOverrideAllowed = 0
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
  // Câu ngay trước trong cùng lập trường (ngữ cảnh stanceContext
  // của normalizeOverlay) cho derivedFunctionTitle: on-the-side
  // sau câu nêu cả hai mặt là cụ thể hóa, không phải lý do.
  const prevEnByKey = new Map()
  if (existsSync('academic-v2.json')) {
    for (const prompt of readJson('academic-v2.json').prompts || []) {
      for (const [stanceId, stance] of
        Object.entries(prompt.stances || {})) {
        const slots = stance.slots || []
        const headOf = sec => slots.find(x => x.section === sec
          && x.slot === (sec === 'body1' ? 'b1s1' : 'b2s1'))
        for (const slot of slots) {
          const route = (slot.section === 'body1'
            || slot.section === 'body2') ? (slot.route || '*') : '-'
          const sameRoute = slots.filter(x => x.section === slot.section
            && ((x.route || '*') === route || route === '-'))
          const idx = sameRoute.findIndex(x => x.slot === slot.slot)
          let prevEn = ''
          if (idx > 0) prevEn = sameRoute[idx - 1].en || ''
          else if (slot.slot === 'b2s1') prevEn = headOf('body1')?.en || ''
          else if (slot.slot === 'b1s1') {
            prevEn = slots.find(x => x.slot === 'intro2')?.en || ''
          } else if (slot.section === 'body2') {
            prevEn = headOf('body2')?.en || ''
          }
          prevEnByKey.set(
            `${prompt.year}/${prompt.id}/${stanceId}/`
            + `${slot.section}/${route}/${slot.slot}`, prevEn)
        }
      }
    }
  }
  for (const [key, ov] of Object.entries(overlay.records)) {
    const entry = resolveEntry(key)
    if (!entry) { failOrWarn(`overlay.records khoá chưa khớp dữ liệu gốc: ${key}`); unmatchedRecords++; continue }
    overlayRecords++
    const record = effectiveRecord(entry, ov)
    if (!ENUMS.function.includes(ov.function)) failOrWarn(`${key}: function bắt buộc và phải hợp lệ: ${ov.function}`)
    const tableFn = functionForTitle(record.section, record.title || '')
    // Function overlay phải khớp derivation ngữ nghĩa từ chính câu
    // nguồn (derivedFunctionTitle, cùng logic normalizeOverlay dùng
    // để dựng record): title "Cân trọng lượng" không bằng chứng cân
    // hạ xuống fallback của câu; minh họa chen giữa câu là example
    // dù title ghi lý do/cụ thể hóa/hệ quả; lý do phản bác bằng
    // however chen giữa là comparison/contrast; cơ chế tự giới hạn
    // bằng vế but là limitation/comparison; "Tổng hợp hai phía"
    // ngoài integrated là consequence/limitation; on-the-side sau
    // câu hai mặt là specification. Round-29: 47 record thuộc các
    // lớp override có bằng chứng trong câu này (example 24,
    // synthesis-downgrade 7, mechanism-but 10, however-reason 5,
    // on-side 1) — khớp derivation thì không phải mismatch, lệch
    // derivation mới là mismatch. Khai weighing khi câu không có
    // bằng chứng cân vẫn là mismatch.
    if (tableFn === 'weighing' || ov.function === 'weighing') weighingChecked++
    const derived = derivedFunctionTitle(entry.record.section,
      entry.record.title || '', entry.record.en,
      entry.record.title || '', key.split('/')[2],
      prevEnByKey.get(key) || '')
    if (ov.function === 'weighing' && !hasWeighingEvidence(record.en)) {
      functionMismatch++
    } else if (ov.function && derived.fn !== ov.function) {
      functionMismatch++
    } else if (tableFn && ov.function && tableFn !== ov.function) {
      if (tableFn === 'weighing') weighingFallbackAllowed++
      else derivedOverrideAllowed++
    }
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
    for (const ideaText of [ov.idea, ov.corrected?.idea]) {
      if (ideaText && IDEA_ENGLISH_META.test(String(ideaText))) {
        fail(`${key}: idea overlay còn meta/shorthand tiếng Anh: “${String(ideaText).slice(0, 120)}”`)
      }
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
        // FULLFIX-E C32/C24 (confirm8-F I26): leak so trên chuỗi
        // đã gấp confusable hai phía — hint lộ đáp án trá hình
        // homoglyph (аrgue) không còn lọt regex.
        if (answer.length > 2 && ov.cloze.hintVi
            && new RegExp(`(?<![a-z0-9'’-])${normalizeAnswer(answer).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![a-z0-9'’-])`).test(normalizeAnswer(ov.cloze.hintVi))) {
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
    // Cắt cụt = tiền tố THẬT SỰ ngắn hơn vi. Idea bằng nguyên vi (chỉ
    // khác dấu chấm cuối) là câu hoàn chỉnh trùng bản dịch — UI ẩn
    // idea trùng vi (isIdeaDuplicate), không phải idea bị cắt giữa câu.
    if ((normText(r.idea) && normText(r.vi).startsWith(normText(r.idea))
          && normText(r.idea) !== normText(r.vi))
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
    // Round-42: instead of takes an NP / adjective / PP /
    // gerund complement (hand-read 52 approved rather-than
    // records: bare NP, adjective, PP through/to/on/with/by,
    // only/merely + NP/adj/gerund); only a bare VP or clause
    // complement is ungrammatical (hand-read 29 rejected:
    // base verb, simply/merely + base verb or -ed participle,
    // whether/because clause).  Reject heads are the
    // hand-read corpus list; the variant-record count pin
    // below forces a fresh hand-read if the class grows.
    const INSTEAD_REJECT_HEADS = new Set(['whether',
      'because', 'falls', 'replace', 'replaces', 'rank',
      'abandon', 'eliminate', 'build', 'hear', 'work',
      'repeat', 'respond', 'accept', 'fix', 'reduce',
      'disappeared'])
    const INSTEAD_REJECT_AFTER_ADV = new Set(['read',
      'reduced', 'copied', 'describe', 'encourage',
      'because'])
    const insteadOfOk = (en, span) => {
      const after = (en.slice(span.end).match(/[A-Za-z']+/g) || [])
        .map(w => w.toLowerCase())
      if (!after.length) return false
      if (['simply', 'merely'].includes(after[0])) {
        return Boolean(after[1])
          && !INSTEAD_REJECT_AFTER_ADV.has(after[1])
          && !INSTEAD_REJECT_HEADS.has(after[1])
      }
      return !INSTEAD_REJECT_HEADS.has(after[0])
    }
    const counts = { badInstead: 0, insteadVariants42: 0,
      badGrowing: 0, badPrevent: 0,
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
            if (answers.includes('instead of')
                && original === 'rather than') {
              counts.insteadVariants42++
            }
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
                  'when', 'before', 'after', 'spent', 'favour', 'favor',
                  // FULLREAD: than + V-ing + NP is a gerund clause
                  // ("more beneficial than developing technology"),
                  // not an attributive adjective.
                  'than']
                  .includes(prev)
              const passivePerfect = ['applied', 'regarded', 'corrected',
                'finished', 'shared'].includes(original)
                && ([...BE, ...HAVE].includes(prev)
                  || [...BE, ...HAVE].includes(prev2)
                  || (['and', 'or'].includes(prev)
                    && beforeWords.slice(-8).some(w => BE.includes(w))))
              const nounHomograph =
                // 'some claim.' (2025 de105 intro1): quantifier
                // subject + verb, not determiner + noun.
                (original === 'claim' && DETERMINERS.has(prev)
                  && !['some', 'many', 'few', 'several', 'all',
                    'both', 'more', 'most'].includes(prev))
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
    // Class-closure recount: OV-B C23 removed instead-of
    // before PP/participle complements on 11 records
    // (155 -> 144, hand-verified per frame in closure_ovb).
    if (counts.insteadVariants42 !== 144) {
      fail(`cloze instead-of variant records ${counts.insteadVariants42}, kỳ vọng 144 (class-closure recount; recount + hand-read lại nếu đổi)`)
    }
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
  if (indexSource.includes('(${code})') || indexSource.includes("default: 'Mặc định'")
      || indexSource.includes('Thay thế (biên tập')
      || !indexSource.includes('routeMenuEntries')) {
    fail('index.html: menu còn mã stance/route thô, nhãn Mặc định hoặc meta biên tập')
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
  functionMismatch, weighingFallbackAllowed, weighingChecked,
  derivedOverrideAllowed,
  unmatchedRecords,
})
if (functionMismatch) {
  fail(`function lệch title ngoài fallback cân-không-bằng-chứng: ${functionMismatch}`)
}

if (overlay && overlayRecords) {
  if (!clozeCount) fail('clozeCount phải > 0: chưa có overlay cloze nào')
  if (!assemblyCount) fail('assemblyCount phải > 0: chưa có overlay assembly nào')
  if (!clozeVariants) fail('phải có cloze với đáp án thay thế được chấp nhận')
  if (!assemblyAltOrders) fail('phải có assembly nhận trật tự thay thế (partial order)')
}

/* ---------------- Khẳng định âm: logic cũ đã bị xoá ---------------- */
const labSource = readFileSync('language-lab.js', 'utf8')
// 'const phrases'/'const patterns' không còn trong danh sách cấm: đó là
// biến local chứa regex anchor, không phải bảng logic cũ.
for (const banned of ['One key point is that', 'has attracted attention', 'public transit',
  'const equivalents']) {
  assert(!labSource.includes(banned), `language-lab.js còn chứa logic cũ: ${banned}`)
}

/* ------------- Guards: JS-derived invariants (data unchanged) ------------- */
if (overlay) {
  let badIntro2 = 0, badDiscussHead = 0, badFrame = 0, badSubstitutable = 0
  let discussHeadsChecked = 0, integratedHeadsChecked = 0
  let emptyPitfalls = 0
  const resolveGuardEntry = key => {
    if (canonical.has(key)) return canonical.get(key)
    const parts = key.split('/')
    if (parts[4] === '*') {
      for (const route of ['primary', 'sample']) {
        const candidate = [...parts.slice(0, 4), route, parts[5]].join('/')
        if (canonical.has(candidate)) return canonical.get(candidate)
      }
      const prefix = `${parts.slice(0, 4).join('/')}/`
      for (const [candidateKey, entry] of canonical) {
        if (candidateKey.startsWith(prefix)
            && candidateKey.endsWith(`/${parts[5]}`)) return entry
      }
    }
    return null
  }
  for (const stanceOv of Object.values(overlay.stances)) {
    for (const line of stanceOv.paraphrase?.pitfallsVi || []) {
      if (!String(line || '').trim()) emptyPitfalls++
    }
  }
  for (const [key, ov] of Object.entries(overlay.records)) {
    const [, , stanceId, section, , slot] = key.split('/')
    if (slot === 'intro2' && ov.relationToPrev !== 'stance_forecast') badIntro2++
    if (/^(view_[ab]_stronger|integrated)$/.test(stanceId)
        && (slot === 'b1s1' || slot === 'b2s1')) {
      discussHeadsChecked++
      const entry = resolveGuardEntry(key)
      const en = ov.corrected?.en || entry?.record?.en || ''
      const title = entry?.record?.title || ''
      const explicitConcession = /nhượng bộ|phía đối lập/i.test(title)
        || /^\s*(admittedly|it is true that|granted|although|even though)\b/i
          .test(en)
      const contrastMark = /^\s*(however|nevertheless|nonetheless|in contrast|by contrast|on the other hand|on the positive side|on the negative side)\b/i
        .test(en) || /\bnevertheless\b/i.test(en)
        || /[,;]\s*(however|nonetheless),/i.test(en)
      const onSide = /^\s*on the (positive|negative) side\b/i.test(en)
      if (stanceId === 'integrated') {
        integratedHeadsChecked++
        // Integrated: hai thân là hai thành phần của tổng hợp, không
        // mặc định nhượng bộ/cân trọng lượng. Thân 1 quy chiếu phía
        // thứ nhất (Supporters/Critics/Those who… argue…, title quan
        // điểm A/phía được nêu tên) = topic_view (mở quan điểm thứ
        // nhất, round-26: 64 đầu thân), không quy chiếu = thành phần
        // A (addition); thân 2 = thành phần còn lại (contrast khi quy
        // chiếu phía kia/từ nối tương phản, addition khi bổ sung,
        // synthesis khi người viết tự tích hợp hai phía, solution khi
        // title ghi (giải pháp), specification khi "on the ... side"
        // cụ thể hoá một mặt đã nêu). Chỉ dấu hiệu nhượng bộ rõ mới
        // là concession, chỉ người viết tự cân ở đầu đoạn
        // (hasAuthorHeadWeighing) mới là weighing. Thứ tự khớp
        // deriveRelationToPrev trong language-lab.js.
        const intro2En = overlay.records[
          key.replace(/\/body[12]\/[^/]+\/(b1s1|b2s1)$/,
            '/intro/-/intro2')]?.corrected?.en || ''
        const body1En = overlay.records[
          key.replace(/\/body2\/([^/]+)\/b2s1$/,
            '/body1/$1/b1s1')]?.corrected?.en || ''
        const expected = onSide
          ? (prevIsMixedEffects(slot === 'b1s1' ? intro2En : body1En)
            ? 'specification' : 'contrast')
          : slot === 'b2s1' && isAuthorSynthesisHead(en) ? 'synthesis'
          : slot === 'b2s1' && /\(giải pháp\)/i.test(title) ? 'solution'
          : slot === 'b1s1' && explicitConcession ? 'concession'
          : hasAuthorHeadWeighing(en) ? 'weighing'
          : slot === 'b2s1' && explicitConcession ? 'concession'
          : slot === 'b1s1' && (isAttributedHead(en)
              || /quan điểm a|phía được nêu tên/i.test(title))
            ? 'topic_view'
          : slot === 'b1s1' ? 'addition'
          : (contrastMark || isAttributedHead(en)) ? 'contrast'
          : 'addition'
        if (ov.relationToPrev !== expected) badDiscussHead++
      } else {
        // view_*_stronger: thân 1 phía yếu hơn được nhượng bộ; thân 2
        // chỉ là weighing khi chính câu đầu đoạn tự cân
        // (hasAuthorHeadWeighing: outweigh/so sánh hơn + than/on
        // balance/...), không có bằng chứng thì là contrast với phía
        // nhượng bộ — cấu trúc lập trường tự nó không phải bằng chứng.
        if (slot === 'b1s1' && ov.relationToPrev !== 'concession') {
          badDiscussHead++
        }
        if (slot === 'b2s1') {
          const expected = onSide ? 'contrast'
            : /\(giải pháp\)/i.test(title) ? 'solution'
            : hasAuthorHeadWeighing(en) ? 'weighing'
            : explicitConcession ? 'concession' : 'contrast'
          if (ov.relationToPrev !== expected) badDiscussHead++
        }
      }
    }
    const pattern = ov.frame?.pattern || ''
    // Giới từ kép trong pattern hiển thị và slot content bị gán NP mặc định.
    if (/\b(of|for|with|from|in|on|by|under|over|against|between|among|through|during|about|into)\s+\[cụm giới từ/i
        .test(pattern)) badFrame++
    for (const frameSlot of ov.frame?.slots || []) {
      if (/^(luận điểm chính của đoạn|lý do trực tiếp của luận điểm|hệ quả trực tiếp của cơ chế đã nêu|trường hợp cụ thể minh họa luận điểm|chi tiết cụ thể hóa ý chung|cơ chế vận hành của luận điểm|tổng hợp hai thân bài.*|phạm vi và lượng từ của đề giữ nguyên|lập trường \+ mức độ)$/
          .test(frameSlot.labelVi || '') && frameSlot.type === 'noun_phrase') badFrame++
    }
    if (/\bbecause\s*\[/i.test(pattern) && !/\bbecause of\s*\[/i.test(pattern)) {
      const brackets = [...pattern.matchAll(/\[([^\]]+)\]/g)]
      const becauseAt = brackets.findIndex(m => /\bbecause\s*$/
        .test(pattern.slice(0, m.index).trimEnd().toLowerCase().slice(-12)))
      const becauseSlot = (ov.frame?.slots || [])[becauseAt]
      // because [NP chủ ngữ] + động từ hữu hạn ngay sau slot trong
      // pattern ("because [thiết bị số] are faster") là cụm danh từ
      // chủ ngữ, không phải mệnh đề; because [lý do] đứng một mình
      // mới phải là mệnh đề đầy đủ. Chủ ngữ bị tách khỏi động từ bởi
      // segment bổ nghĩa ("because [chủ ngữ của mệnh đề lý do] + who
      // [mệnh đề quan hệ] + [động từ chính + phần còn lại...]",
      // "... + such as [ví dụ] + [động từ chính...]") vẫn là NP chủ
      // ngữ của mệnh đề lý do đó, với điều kiện slot động từ chính
      // của chính mệnh đề ấy đứng sau trong cùng pattern.
      const followingWord = becauseAt >= 0
        ? (pattern.slice(brackets[becauseAt].index
            + brackets[becauseAt][0].length).trim().toLowerCase()
          .match(/^[a-z']+/) || [''])[0] : ''
      const splitSubject = becauseSlot?.type === 'noun_phrase'
        && /^chủ ngữ của mệnh đề/.test(becauseSlot.labelVi || '')
        && (ov.frame?.slots || []).slice(becauseAt + 1)
          .some(s => /^động từ chính \+ phần còn lại của mệnh đề/
            .test(s.labelVi || ''))
      // Token-aligned [nội dung] after because masks only the first
      // content run of the because-clause subject ("because
      // [nội dung] funding supports...", "because [nội dung]
      // clinical roles require..."): the slot is that subject NP
      // fragment, and the retained anchor after it carries the rest
      // of the subject plus the finite verb. That is a correct NP
      // chip, not a because-clause mislabelled as NP. A because
      // slot with no finite verb anywhere after it in the pattern
      // is still flagged.
      const afterBecause = becauseAt >= 0
        ? pattern.slice(brackets[becauseAt].index
            + brackets[becauseAt][0].length) : ''
      const finiteAfter = /\b(can|could|may|might|must|should|will|would|shall|is|are|was|were|has|have|does|did|cannot)\b/i
        .test(afterBecause)
        || /\b[a-z]+(s|es)\b/i.test(afterBecause)
        || /\b(give|make|create|require|observe|practise|enable|replace|impose|provide|attract|delay|slow|reward|add|leave|help|allow|cause|lead|show|mean|keep|bring|take|need|feel|seem|become|remain|depend|reflect|shape|build|gain|lose|live|use|travel|matter|influence|affect|determine)\b/i
          .test(afterBecause)
      // Same subject-NP fragment when makeFrame types the masked
      // run as its attributive adjective ("because [tính từ bổ
      // nghĩa] records can provide...", "because [nội dung]
      // economic gaps create..."): adjective chip + retained
      // subject head + finite verb is correct.
      const subjectModifier = ((becauseSlot?.type === 'adjective_phrase'
          && ['nội dung', 'tính từ bổ nghĩa'].includes(becauseSlot.labelVi))
        || (becauseSlot?.type === 'content'
          && ['sở hữu cách bổ nghĩa', 'từ chỉ số lượng bổ nghĩa',
            'từ chỉ lượng bổ nghĩa', 'chủ ngữ phối hợp: nội dung',
            // Danh từ bổ nghĩa của đầu cụm chủ ngữ nằm ngoài slot
            // ("because [university] funding supports…"): cùng
            // lớp với tính từ/sở hữu/số lượng bổ nghĩa ở trên,
            // không phải mệnh đề lý do bị gán sai loại. Round-29
            // chip nhiều token bổ nghĩa ("because [broad car]
            // restrictions can…", "because [weak community]
            // support leaves…") mang nhãn cụm danh từ bổ nghĩa,
            // cùng lớp mảnh chủ ngữ này (badFrame 2 là false
            // positive của guard, frame đúng).
            'danh từ bổ nghĩa', 'cụm danh từ bổ nghĩa',
            // FULLREAD: because [nội dung] + finite verb after =
            // subject head fragment (imprisonment/health/…),
            // same class as danh từ đầu cụm chủ ngữ above.
            'nội dung',
            // Round 41: đầu cụm chủ ngữ của mệnh đề because
            // ("because [food] becomes…") cùng lớp mảnh chủ ngữ.
            'danh từ đầu cụm chủ ngữ', 'cụm danh từ chủ ngữ']
            .includes(becauseSlot.labelVi)))
        && finiteAfter
      // Round-24 chip typing fixed the de73/de135 residuals
      // ("because children observe..." subject NP, "because
      // [online] study enables..." attributive adjective); no
      // per-record exemption remains (round24 guard asserts both).
      // Nhãn "cụm danh từ chủ ngữ" của makeFrame + động từ hữu hạn
      // đứng sau trong pattern ("because [rehabilitation] better
      // reflects…", "because [expansion] based on … destroys…")
      // cũng là cụm chủ ngữ của mệnh đề lý do, cùng lớp với các
      // mảnh chủ ngữ ở trên (round-26 badFrame x2 là false
      // positive của guard, frame đúng).
      const subjectNp = splitSubject || subjectModifier
        || (becauseSlot?.type === 'noun_phrase'
          && (['can', 'could', 'may', 'might', 'must', 'should', 'will',
            'would', 'shall', 'is', 'are', 'was', 'were', 'has', 'have',
            'cannot', 'require', 'matter', 'provide', 'need', 'become',
            'remain', 'attract', 'travel', 'shape', 'build', 'gain',
            'lose', 'live', 'reflect', 'depend', 'create', 'use']
            .includes(followingWord) || /(s|es)$/.test(followingWord)
            || (becauseSlot.labelVi === 'nội dung' && finiteAfter)
            || (becauseSlot.labelVi === 'cụm danh từ chủ ngữ'
              && finiteAfter)))
      if (becauseSlot && becauseSlot.type !== 'clause' && !subjectNp) badFrame++
    }
  }
  const nearSynonyms = []
  for (const topicOv of Object.values(overlay.topics)) {
    for (const item of topicOv.vocab || []) {
      if (item.nearSynonym) nearSynonyms.push([item, item.exampleEn])
    }
    if (topicOv.topicVocab?.nearSynonym) nearSynonyms.push([topicOv.topicVocab, ''])
  }
  for (const [item, exampleEn] of nearSynonyms) {
    const ns = item.nearSynonym
    if (ns.relation !== 'substitutable_in_context') continue
    if (!ns.substitutionTest
        || /can replace .* without changing the claim/.test(ns.substitutionTest)
        || /\ban\s+[bcdfgjklmnpqrstvwxyz]/i.test(ns.substitutionTest)
        || /\ba\s+[aeiou]/i.test(ns.substitutionTest.replace(/\ba\s+(uni|use|user|eu|one|once)/gi, ''))) {
      badSubstitutable++
    }
    void exampleEn
  }
  if (badIntro2) fail(`intro2 relationToPrev phải là stance_forecast: ${badIntro2}`)
  if (badDiscussHead) fail(`đầu thân discuss/integrated sai quan hệ (view: concession/weighing/solution; integrated: topic_view/addition/contrast trừ nhượng bộ/cân có bằng chứng): ${badDiscussHead}`)
  if (badFrame) fail(`frame còn giới từ kép/content bị gán noun_phrase/because không phải clause: ${badFrame}`)
  if (badSubstitutable) fail(`substitutable_in_context thiếu câu thử thay an toàn/mạo từ sai: ${badSubstitutable}`)
  if (emptyPitfalls) fail(`pitfalls rỗng chưa bị lọc: ${emptyPitfalls}`)
  console.log('js-derived guards:', { badIntro2, badDiscussHead,
    discussHeadsChecked, integratedHeadsChecked, badFrame,
    badSubstitutable, emptyPitfalls })
  // Frame typing theo complement thật + assembly casing + By-movable +
  // nhãn route: guard toàn corpus cho các lớp lỗi fresh-sample.
  let badDoublePrep = 0, atAdjModifierAllowed = 0
  let badToTyping = 0, badRatherThan = 0, badThan = 0
  let badWhileBut = 0, badAssembleCase = 0, badByMovable = 0, byMovable = 0
  let assembleCaseChecked = 0
  const PROPER_OK = new Set(['I', 'January', 'February', 'March', 'April',
    'May', 'June', 'July', 'August', 'September', 'October', 'November',
    'December', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday',
    'Saturday', 'Sunday', 'English', 'Vietnamese', 'British', 'American',
    'European', 'Asian', 'African', 'Australian', 'French', 'German',
    'Spanish', 'Italian', 'Japanese', 'Korean', 'Chinese', 'Indian',
    'Western', 'Earth', 'Internet', 'Olympic', 'Olympics', 'London',
    'Paris', 'Shakespeare', 'Picasso', 'Guernica', 'Jamaica', 'Kenya',
    'Puerto', 'Rico', 'Christmas', 'Easter', 'Ramadan'])
  const uniqueComplement = (en, phrase) => {
    const re = new RegExp(`\\b${phrase.replace(/ /g, '\\s+')}\\s+([A-Za-z][A-Za-z'-]*)`, 'gi')
    const hits = [...String(en || '').matchAll(re)]
    return hits.length === 1 ? hits[0][1].toLowerCase() : null
  }
  for (const ov of Object.values(overlay.records)) {
    const en = ov.corrected?.en || ''
    if (ov.frame?.pattern && en) {
      const frame = makeFrame(ov.frame.pattern, en)
      if (/\b(of|for|with|from|in|on|at|by|under|over|against|between|among|through|during|about|into|to)\s+\[cụm giới từ/i
          .test(frame.pattern)) badDoublePrep++
      ;[...frame.pattern.matchAll(/\[([^\]]+)\]/g)].forEach((m, i) => {
        const before = frame.pattern.slice(0, m.index).trim().toLowerCase()
        const type = frame.slots[i]?.type
        if (/\b(linked|related|connected|contribute|respond|suited|access|according) to$/.test(before)
            && type === 'to_infinitive') badToTyping++
        if (/rather than$/.test(before)) {
          const next = uniqueComplement(en, 'rather than')
          if (next && /^(in|on|at|for|with|from|by|through|during)$/.test(next)
              && type !== 'prepositional_phrase') badRatherThan++
          if (next && next.endsWith('ing') && type !== 'verb_ing') badRatherThan++
          if (next && /^(a|an|the|this|that|these|those)$/.test(next)
              && type !== 'noun_phrase') badRatherThan++
        } else if (/\bthan$/.test(before)) {
          const next = uniqueComplement(en, 'than')
          if (next && /^(in|on|at|for|with|from|by|through|during)$/.test(next)
              && type !== 'prepositional_phrase') badThan++
          if (next && /^(it|they|we|he|she)$/.test(next)
              && type !== 'clause') badThan++
          if (next === 'ever' && type !== 'adverbial') badThan++
        }
        if (/\b(while|but)$/.test(before)) {
          const phrase = before.endsWith('while') ? 'while' : 'but'
          const next = uniqueComplement(en, phrase)
          if (phrase === 'but' && next
              && /^(in|on|at|for|with|from|by)$/.test(next)
              && type !== 'prepositional_phrase') badWhileBut++
          // V-ing gerund ("while continuing to use…") không phải mệnh đề;
          // V-ing bổ nghĩa chủ ngữ ("while struggling learners receive…")
          // thì mệnh đề là đúng nên guard chỉ xét gerund + to/giới từ.
          const gerund = next && next.endsWith('ing')
            && new RegExp(`\\b${phrase}\\s+${next}\\s+(to|for|with|from|in|on|by)\\b`, 'i').test(en)
          if (gerund && type === 'clause') badWhileBut++
        }
        if (/\bat$/.test(before) && type !== 'noun_phrase') {
          // "at [tính từ bổ nghĩa] rates" (at different rates): slot là
          // tính từ bổ nghĩa đứng trước danh từ đầu cụm sau at, không
          // phải giới từ kép — chỉ cho phép đúng dạng này (nhãn tính từ
          // + danh từ ngay sau slot trong pattern); at + PP/clause/
          // content… vẫn bị flag.
          const afterSlot = frame.pattern.slice(m.index + m[0].length)
            .trim().toLowerCase()
          const followingNoun = (afterSlot.match(/^[a-z][a-z'-]*/) || [''])[0]
          // Round 34: "at [peak] times" — peak là danh từ bổ
          // nghĩa cho times, cùng lớp cho phép như tính từ bổ
          // nghĩa (7 ca corpus, nhãn danh từ bổ nghĩa + danh từ
          // đầu cụm ngay sau slot).
          const atAdjModifier = ((type === 'adjective_phrase'
              && /tính từ/.test(m[1]))
            || (type === 'content'
              && /^(sở hữu cách|từ chỉ số lượng|từ chỉ lượng|danh từ) bổ nghĩa$/
                .test(m[1]))) && followingNoun
            && !['is', 'are', 'was', 'were', 'can', 'could', 'will',
              'would', 'should', 'may', 'might', 'must', 'and', 'but',
              'or', 'to', 'for', 'with', 'from', 'in', 'on', 'by']
              .includes(followingNoun)
          // Round 41: "at [home]" là trạng ngữ cố định, không
          // phải giới từ kép (chip trạng ngữ, không cụm danh từ).
          const atAdverbial41 = (type === 'adverbial'
              && m[1] === 'trạng ngữ')
            // "at [school]": đầu cụm sau giới từ là một danh từ,
            // type content đúng, không phải giới từ kép.
            || (type === 'content'
              && m[1] === 'danh từ đầu cụm sau giới từ')
          if (atAdjModifier || atAdverbial41) atAdjModifierAllowed++
          else badDoublePrep++
        }
      })
    }
    const assemblies = Array.isArray(ov.assembly) ? ov.assembly
      : ov.assembly ? [ov.assembly] : []
    for (const assembly of assemblies) {
      const chunks = assembly.chunks || []
      for (const chunk of chunks) {
        const starter = (String(chunk.text || '').trim()
          .match(/^([A-Z][a-z]+)\b/) || [])[1]
        if (!starter) continue
        assembleCaseChecked++
        const assembled = assembleChunkText(
          ['Although costs rise,', chunk.text], en)
        const afterComma = (assembled.match(/,\s+([A-Z][a-z]+)\b/) || [])[1]
        if (afterComma && !PROPER_OK.has(afterComma)) badAssembleCase++
      }
      const movableIds = new Set((assembly.movable || [])
        .flatMap(g => g.ids || []))
      const first = chunks[0], last = chunks[chunks.length - 1]
      const ids = chunks.map(c => c.id)
      if (first && /^by\s+[a-z]+ing\b/i.test(first.text)
          && /,\s*$/.test(first.text)) {
        byMovable++
        if (!movableIds.has(first.id)
            || !checkAssemblyOrder(assembly,
              [...ids.slice(1), first.id]).ok) badByMovable++
      }
      if (last && last !== first && /^by\s+[a-z]+ing\b/i.test(last.text)
          && movableIds.has(last.id)) {
        const fixed = ids.filter(id => !movableIds.has(id))
        const others = ids.filter(id => movableIds.has(id) && id !== last.id)
        if (!checkAssemblyOrder(assembly,
          [last.id, ...fixed, ...others]).ok) badByMovable++
      }
    }
  }
  if (badDoublePrep) fail(`frame còn giới từ kép (kể cả At [cụm giới từ…]): ${badDoublePrep}`)
  if (badToTyping) fail(`linked/related/access… to bị gán to_infinitive: ${badToTyping}`)
  if (badRatherThan) fail(`rather than + PP/V-ing/NP bị gán sai loại: ${badRatherThan}`)
  if (badThan) fail(`than + PP/mệnh đề/ever bị gán sai loại: ${badThan}`)
  if (badWhileBut) fail(`while/but + V-ing/PP bị gán mệnh đề: ${badWhileBut}`)
  if (badAssembleCase) fail(`assembleChunkText còn chữ hoa từ thông thường sau dấu phẩy: ${badAssembleCase}`)
  if (!assembleCaseChecked) fail('assembleChunkText corpus guard không kiểm được mảnh nào')
  if (badByMovable) fail(`By+V-ing hoàn chỉnh chưa movable/trật tự tương đương bị từ chối: ${badByMovable}`)
  if (!byMovable) fail('không có By+V-ing đầu câu nào trong corpus để guard movable')
  console.log('frame/assembly guards:', { badDoublePrep,
    atAdjModifierAllowed, badToTyping,
    badRatherThan, badThan, badWhileBut, badAssembleCase,
    assembleCaseChecked, badByMovable, byMovable })

  // Nhãn route mọi menu 2025+2026: phân biệt, có nội dung, không meta
  // biên tập; primary/*_main trong cùng menu không trùng nhãn.
  let badRouteLabels = 0, routeMenus = 0, primaryMainMenus = 0
  for (const bank of Object.values(banks)) {
    for (const topic of Object.values(bank)) {
      for (const stance of Object.values(topic.stances || {})) {
        for (const section of ['body1', 'body2']) {
          const routeIds = Object.keys(stance[section] || {})
          if (!routeIds.length) continue
          routeMenus++
          const entries = routeMenuEntries(stance, section, routeIds)
          const labels = entries.map(([, label]) => label)
          if (new Set(labels).size !== labels.length) badRouteLabels++
          for (const label of labels) {
            if (/editorial_2026|biên tập 2026|\(biên tập\)|\bg7_|depth_/i.test(label)) badRouteLabels++
            if (routeIds.length > 1 && !label.includes(' — ')) badRouteLabels++
            // Nhãn hoàn chỉnh: không dấu ba chấm cắt cụt, không kết thúc
            // bằng từ treo giữa cụm, không meta tiếng Anh.
            if (/(?:…|\.\.\.)\s*$/.test(label)) badRouteLabels++
            if (IDEA_ENGLISH_META.test(label)) badRouteLabels++
            const lastWord = label.trim().split(/\s+/).pop()?.toLowerCase()
            if (['và', 'của', 'cho', 'trong', 'giữa', 'với', 'để', 'là',
              'mà', 'như', 'khi', 'nếu', 'vì', 'từ', 'ở'].includes(lastWord)) {
              badRouteLabels++
            }
          }
          const mains = entries.filter(([code]) => isMainRouteCode(code))
          if (mains.length > 1) {
            primaryMainMenus++
            if (new Set(mains.map(([, l]) => l)).size !== mains.length) badRouteLabels++
          }
        }
      }
    }
  }
  if (badRouteLabels) fail(`nhãn route trùng/meta/thiếu nội dung: ${badRouteLabels}`)
  console.log('route label guards:', { badRouteLabels, routeMenus, primaryMainMenus })

  // Round-7 vocab/hint guards: fragment examples, exact vocab fixes,
  // quoted hint phrases verbatim, passive "It is argued that…",
  // while-conjunction hints, [chủ thể] slot typing, movable if nested
  // in because, substitutable downgrade contradictions, and the
  // broader/narrower direction for shortened condition subjects.
  if (existsSync('academic-v2.json')) {
    const academic = readJson('academic-v2.json')
    let fragmentVocab = 0, exactVocab = 0, quotedHint = 0, arguedHint = 0
    let whileHint = 0, subjectClauseSlot = 0, movableIfBecause = 0
    let topicDowngrade = 0, explicitDowngrade = 0
    const promptOf = (year, id) => academic.prompts.find(
      p => p.year === year && p.id === id)
    const vocabOf = (year, id, idx) => promptOf(year, id)
      ?.tab2_vocabulary?.[idx]
    if (vocabOf(2026, 'de128', 1)?.ipa_br !== '/ə ˈdiːkriːs ɪn kraɪm/')
      exactVocab++  // noun stress, not verb /dɪˈkriːs/
    if (/can develop/.test(vocabOf(2026, 'de38', 7)?.example_en || ''))
      exactVocab++
    if (/a powerful work motivation/.test(
      vocabOf(2026, 'de80', 3)?.example_en || '')) exactVocab++
    if (vocabOf(2025, 'de87', 0)?.vi !== 'làm việc từ xa') exactVocab++
    for (const prompt of academic.prompts) {
      for (const item of prompt.tab2_vocabulary || []) {
        if (isFragmentExample(item.example_en)) fragmentVocab++
      }
      if (prompt.topic_pair_correction?.relation
          === 'substitutable_in_context') {
        const rendered = overlay.topics[`${prompt.year}/${prompt.id}`]
          ?.topicVocab?.nearSynonym
        if (rendered?.relation !== 'substitutable_in_context'
            || !rendered?.substitutionTest) topicDowngrade++
      }
      for (const stance of Object.values(prompt.stances || {})) {
        for (const entry of stance.tab3_sentence_structure || []) {
          const cloze = entry.cloze
          if (cloze) {
            const quoted = String(cloze.hintVi || '')
              .match(/“([^”]+)”/)
            if (quoted && !entry.example_en.toLowerCase()
                .includes(quoted[1].toLowerCase())) quotedHint++
            if (cloze.span.text.toLowerCase() === 'argued'
                && String(cloze.hintVi || '')
                  .startsWith('Động từ chính')) arguedHint++
            if (cloze.span.text.toLowerCase() === 'while'
                && String(cloze.hintVi || '')
                  .startsWith('Động từ')) whileHint++
          }
          for (const slot of entry.frame?.slots || []) {
            if (/^chủ thể/.test(slot.label || '')
                && slot.type === 'clause') subjectClauseSlot++
          }
          const parts = Array.isArray(entry.assembly)
            ? entry.assembly : entry.assembly ? [entry.assembly] : []
          for (const part of parts) {
            const byId = new Map((part.chunks || [])
              .map(c => [c.id, c]))
            for (const group of part.movable || []) {
              const text = (group.ids || [])
                .map(id => byId.get(id)?.text || '').join(' ')
              const idxs = (group.ids || []).map(id =>
                (part.chunks || []).findIndex(c => c.id === id))
              const before = (part.chunks || [])
                .slice(0, Math.min(...idxs))
                .map(c => c.text).join(' ')
              // Only a plain if-clause nested inside an unclosed
              // because-clause is rescoped by fronting. An even-if
              // concessive adjunct after a comma-closed because
              // clause ("... because skills can be developed,
              // even if levels differ") fronts without rescope.
              if (/^\s*if\b/i.test(text)
                  && /\bbecause\b/i.test(before)
                  && !/[,;]\s*$/.test(before.trim())) {
                movableIfBecause++
              }
            }
          }
        }
      }
    }
    for (const topicOv of Object.values(overlay.topics)) {
      const items = [...(topicOv.vocab || []),
        ...(topicOv.topicVocab ? [topicOv.topicVocab] : [])]
      for (const item of items) {
        const ns = item.nearSynonym
        if (!ns || ns.relation !== 'related_not_substitutable') continue
        const stripped = String(ns.constraintVi || '')
          .replace(/[^.;]*không thay[^.;]*/gi, '')
        const explicit = /thay (nhau )?(được|thế được)/i.test(stripped)
          && !/thay (nhau )?(được|thế được) (khi|trong hầu hết|trong nhiều|phần lớn|ở đa số|trong phần lớn)/i
            .test(stripped)
        if (explicit) explicitDowngrade++
      }
    }
    // Shortened condition subjects must not invert broader/narrower.
    const relationOf = (key, term) => (overlay.topics[key]?.vocab || [])
      .find(item => item.term === term)?.nearSynonym?.relation
    if (relationOf('2026/de19', 'cultural exchange') !== 'narrower')
      exactVocab++
    if (relationOf('2026/de136', 'the impact of news coverage')
        !== 'broader') exactVocab++
    if (fragmentVocab) fail(`ví dụ vocab còn là mảnh câu/mệnh lệnh: ${fragmentVocab}`)
    if (exactVocab) fail(`vocab exact round7 bị hồi quy (de128/de38/de80/de87/de19/de136): ${exactVocab}`)
    if (quotedHint) fail(`hint trích cụm không nguyên văn trong câu: ${quotedHint}`)
    if (arguedHint) fail(`argued bị động bị gán động từ chính: ${arguedHint}`)
    if (whileHint) fail(`while bị gán động từ: ${whileHint}`)
    if (subjectClauseSlot) fail(`slot [chủ thể] bị gán clause: ${subjectClauseSlot}`)
    if (movableIfBecause) fail(`if/even if lồng trong because còn movable: ${movableIfBecause}`)
    if (topicDowngrade) fail(`topic substitutable bị hạ nhãn mâu thuẫn condition: ${topicDowngrade}`)
    if (explicitDowngrade) fail(`condition nói thay được nhưng nhãn related: ${explicitDowngrade}`)
    console.log('round7 vocab/hint guards:', { fragmentVocab, exactVocab,
      quotedHint, arguedHint, whileHint, subjectClauseSlot,
      movableIfBecause, topicDowngrade, explicitDowngrade })
  }
}

  // Round-8 guards: by-gerund movable chỉ subject-controlled, formula
  // however/but order + nhãn chip while/think/before, cloze to-infinitive,
  // fake by+V-ing, vocab de87/de84/de39/de20 + condition wrong phrase,
  // alt idea fragments, titles de53/de35.
  if (existsSync('academic-v2.json')) {
    const academic = readJson('academic-v2.json')
    let byDerived = 0, badByDerived = 0, fakeByFormula = 0
    let howeverOrder = 0, badChipLabel = 0, clozeToInf = 0, badClozeTo = 0
    const promptOf = (year, id) => academic.prompts.find(
      p => p.year === year && p.id === id)
    const vocabTerm = (year, id, term) => promptOf(year, id)
      ?.tab2_vocabulary?.find(v => v.term === term)
    const checkFormula = (en, structure) => {
      if (!structure) return
      if (/by \+ V-ing/.test(structure)
          && !/\bby\s+[a-z]+ing\b/i.test(en || '')) fakeByFormula++
      // Học viên thấy frame đã derive (makeFrame), không thấy formula
      // gốc: guard however quét pattern hiển thị. Formula gốc ghi
      // "+ however [vế đối lập]" cho cả however đầu câu 2, sau dấu
      // chấm phẩy và giữa câu sau chủ ngữ; derivation phải viết lại
      // đúng ba vị trí đó, còn sót "+ however [" ở pattern hiển thị
      // mới là dạy sai trật tự.
      const frame = makeFrame(structure, en || '')
      if (/\+ however \[/.test(frame.pattern)) howeverOrder++
      ;[...frame.pattern.matchAll(/\[([^\]]+)\]/g)].forEach((m, i) => {
        const before = frame.pattern.slice(0, m.index).trim().toLowerCase()
        const type = frame.slots[i]?.type
        if (/\bhowever$/.test(before) && type === 'content') badChipLabel++
        // but + VP chung chủ ngữ vẫn là vế đối lập; chỉ NP/AdjP mới
        // không được gọi là vế.
        if (/\bbut$/.test(before) && /^vế đối lập/.test(m[1])
            && ['noun_phrase', 'adjective_phrase'].includes(type))
          badChipLabel++
        if (/\bwhile$/.test(before) && /^mệnh đề/.test(m[1])
            && type === 'verb_ing') badChipLabel++
        if (/\b(think|believe)$/.test(before) && /^quan điểm/.test(m[1])
            && type === 'clause') badChipLabel++
        if (/\bbefore$/.test(before) && /^mốc thời gian/.test(m[1])
            && type === 'clause') badChipLabel++
      })
    }
    const bankSlotList = []
    for (const [year, bank] of Object.entries(banks))
      for (const [id, topic] of Object.entries(bank))
        for (const stance of Object.values(topic.stances || {}))
          for (const section of Object.values(stance || {}))
            for (const route of Object.values(section || {})) {
              if (route?.en) bankSlotList.push({ year: +year, id, s: route })
              else for (const s of Object.values(route || {}))
                if (s?.en) bankSlotList.push({ year: +year, id, s })
            }
    for (const { s } of bankSlotList) checkFormula(s.en, s.structure)
    for (const prompt of academic.prompts)
      for (const stance of Object.values(prompt.stances || {})) {
        for (const s of stance.slots || []) checkFormula(s.en, s.structure)
        for (const e of stance.tab3_sentence_structure || []) {
          checkFormula(e.example_en, e.formula)
          const c = e.cloze
          if (c && /\bto\s+$/i.test(e.example_en.slice(0, c.span.start))) {
            // Gợi ý học viên thấy là correctClozeHintVi đã derive,
            // không phải hintVi gốc trong dữ liệu.
            const hintVi = correctClozeHintVi(c, e.example_en)
            if (hintVi.startsWith('Động từ nguyên mẫu sau “to”')) clozeToInf++
            else if (/^Động từ (kết hợp với|chính (kết hợp với|đi với mệnh đề that))/
                .test(hintVi)) badClozeTo++
            if (c.span.text.endsWith('ing')
                && hintVi.includes('nguyên mẫu')) badClozeTo++
          }
          const parts = Array.isArray(e.assembly) ? e.assembly
            : e.assembly ? [e.assembly] : []
          for (const part of parts) {
            const before = new Set((part.movable || [])
              .flatMap(g => g.ids || []))
            const derived = deriveByGerundMovable(part)
            for (const g of derived.movable || [])
              for (const id of g.ids || []) if (!before.has(id)) {
                byDerived++
                const idx = part.chunks.findIndex(x => x.id === id)
                const rest = part.chunks.filter((_, i) => i !== idx)
                  .map(x => x.text).join(' ')
                if (/\bthat\s+[^.]*\b(can|could|should|will|would|is|are|was|were|has|have)\b/i
                    .test(rest)
                    || /\b(because|even though)\b/i.test(rest)
                    || /\b(caused|measured|developed|shaped|chosen|made|usable|uninfluenced|manipulation|means)\s*$/i
                      .test(rest.trim())
                    // Chủ ngữ trừu tượng purpose/aim… + be + to V không
                    // kiểm soát gerund; merely/simply/solely cuối phần
                    // cố định sẽ bị bỏ rơi khi đưa cụm by lên đầu; cụm by
                    // sau than là bổ ngữ so sánh, không movable.
                    || /\b(purpose|aim|goal|function|objective|role|intention)\b[^.]*\b(is|are|was|were)\s+to\s+[a-z]+/i
                      .test(rest)
                    || /\b(merely|simply|solely)\s*$/i.test(rest.trim())
                    || /\bthan\s*$/i.test(rest.trim())) badByDerived++
              }
          }
        }
      }
    let exactRound8 = 0
    const pair87 = promptOf(2025, 'de87')?.topic_pair_correction
    if (pair87?.term !== 'working from home'
        || pair87?.near_synonym !== 'remote work'
        || pair87?.vi !== 'làm việc tại nhà') exactRound8++
    if (topics['2025-de87']?.[0] !== 'working from home'
        || topics['2025-de87']?.[3] !== 'remote work') exactRound8++
    if (vocabTerm(2025, 'de87', 'remote work')?.usage_kind !== 'expansion'
        || vocabTerm(2025, 'de87', 'working from home')?.usage_kind
          !== 'in_sentence') exactRound8++
    if (vocabTerm(2026, 'de84', 'viewing duration')?.ipa_br
        !== '/ˈvjuːɪŋ djʊˈreɪʃən/') exactRound8++
    if (!/\bproportionate\b/.test(
      vocabTerm(2025, 'de39', 'proportionate')?.example_en || ''))
      exactRound8++
    if ((vocabTerm(2026, 'de20', 'supply chains')?.example_vi || '')
        .includes('sản xuất trong nước')) exactRound8++
    for (const [year, id, term, head] of [
      [2025, 'de5', 'household goods', 'Goods for the home'],
      [2025, 'de6', 'household waste', 'Waste from homes'],
      [2025, 'de64', 'charitable aid', 'Aid from charities'],
      [2025, 'de71', 'non-essential flights', 'Unnecessary flights'],
    ]) if (!String(vocabTerm(year, id, term)
        ?.near_synonym_conditions || '').startsWith(head)) exactRound8++
    if (JSON.stringify(academic).includes('bank BrE')) exactRound8++
    const OLD_IDEAS = new Set([
      'Hệ quả: Đối với độc giả thị lực kém',
      'Minh họa: Chẳng hạn, tại một địa điểm linh thiêng',
      'Kiểm tra định kỳ có thể nhận diện người lái có kiến thức',
      'Hệ quả: Vì thế, giấy chứng nhận đạt bài kiểm tra có thể chẳng',
      'Lý do trực tiếp: Mối quan hệ hoặc bản sắc phù hợp',
      'Truyền thống lợi: chuẩn mực và thuộc về qua thế hệ',
      'Lập trường A: nên thường theo truyền thống',
    ])
    let altFragments = 0
    for (const { year, id, s } of bankSlotList)
      if (['2025:de50', '2025:de35', '2026:de50', '2026:de74',
        '2026:de150', '2026:de35'].includes(`${year}:${id}`)
          && OLD_IDEAS.has(s.idea)) altFragments++
    let badTitles = 0
    for (const key of ['2025:de53', '2026:de35']) {
      const byEn = new Map()
      for (const { year, id, s } of bankSlotList) {
        if (`${year}:${id}` !== key) continue
        if (!byEn.has(s.en)) byEn.set(s.en, new Set())
        byEn.get(s.en).add(s.title)
      }
      for (const titles of byEn.values()) if (titles.size > 1) badTitles++
    }
    // 34 = 37 cũ trừ 1 purpose-subject (2026/de148 b1s1, dangling khi
    // đưa lên đầu) và 2 merely-stranded (2026/de4 b1s2/b2s2). Round 22
    // viết lại câu làm derived tăng 34 -> 36; cả 36 ca đã quét tay lại
    // (integrator round 22): chủ ngữ mệnh đề chính kiểm soát gerund,
    // đưa cụm by lên đầu không dangling/stranded/so sánh. Pin đúng 36
    // để ca derived mới nào cũng buộc quét tay lại, không tự qua.
    // Round 23: assembly re-chunking of the 37 EN-changed records
    // moved 9 by-gerund movables into the data itself, so the
    // renderer-derived remainder is 27, all verified safe above
    // (badByDerived checks dangling/stranded/comparative cases).
    // Round 24: EN-changed assembly regeneration derived one more
    // (28), still bad=0 under the same dangling/stranded checks.
    // Round 32: intro/degree EN rewrites + 218 assembly
    // re-chunks derived one fewer (27), bad still 0.
    // Round 34: hand EN rewrites + sync re-chunks derived one
    // more (28); integrator hand-scanned all 28 (main-clause
    // subject controls the gerund in every case: programmes,
    // activity, advertising, parents, tourists, measures,
    // governments, limits, AI, platforms, retailers, robots,
    // fuel prices, mega-cities, tuition, offenders, technology),
    // bad still 0.
    // Round 35: churn net zero (28); integrator hand-scanned
    // all 28 (subjects: vocational programmes, physical
    // activity, advertising, parents, education/training,
    // tourists, measures, governments, limits, AI, longer
    // education, platforms, governments/employers, compulsory
    // art education, retailers, robots, fuel prices,
    // mega-cities, free tuition, offenders, technology; the
    // de37 branch EN was rewritten so the state, not its role,
    // controls the gerund and its by-chunk merged into the verb
    // phrase on re-chunk), bad still 0.
    // Round 41: de37 view_a conclusion rewritten (general
    // duty), its by-removing-barriers chunk no longer exists;
    // derived 28 -> 27, bad still 0.
    // Round 42: handoverlay rechunks derive 29 (de65
    // by-achieving x2, de128 by-choosing x2 among them);
    // integrator hand-scanned all 29, main-clause subject
    // controls the gerund in every case, bad still 0.
    // REOPEN4: C22 rechunk derives 31 (de143 by-reducing x2
    // new; urban trees controls the gerund), bad still 0.
    if (byDerived !== 31 || badByDerived)
      fail(`by-gerund movable suy sai lớp (derived=${byDerived}, bad=${badByDerived}, kỳ vọng 31 an toàn)`)
    if (fakeByFormula) fail(`formula by+V-ing giả, câu không có by+V-ing: ${fakeByFormula}`)
    if (howeverOrder) fail(`frame hiển thị còn đặt however sau lập trường/vế trước: ${howeverOrder}`)
    if (badChipLabel) fail(`nhãn chip however/but/while/think/before không khớp loại cụm: ${badChipLabel}`)
    // 385 cloze đứng sau "to", 370 là to-infinitive thật (round 16,
    // round 19, round 20 và round 21 viết lại câu, mỗi vòng làm mất cloze
    // to-infinitive); 12 ca còn
    // lại đã quét tay từng ca: "to" giới từ + V-ing (give priority/
    // weight to V-ing ×4, devoted to recognising ×2), "point to" treo
    // giới từ + instead of ×2, "respond to needs" danh từ ×2, và hai
    // đồng hình bổ nghĩa bị khai thành động từ ("contribute ... to
    // research teams", "limited to repeat offending") — gợi ý
    // V-ing/danh từ/bổ nghĩa của chúng đúng, không phải nguyên mẫu.
    // Kỳ vọng cũ 378 đếm cả hai đồng hình trên thành nguyên mẫu.
    // Round 23: one to-infinitive cloze was nulled when its EN was
    // rewritten (span no longer attested), leaving 368.  Round 24
    // EN rewrites nulled two more, leaving 366, bad still 0.
    // Round 32: intro EN rewrites left one fewer (365), bad 0.
    // Round 35: EN rewrites honestly nulled five to-infinitive
    // cloze (360), bad still 0.
    if (badClozeTo || clozeToInf !== 360)
      fail(`cloze to-infinitive hint sai (nguyên mẫu=${clozeToInf}, bad=${badClozeTo})`)
    if (exactRound8) fail(`vocab round8 de87/de84/de39/de20/condition hồi quy: ${exactRound8}`)
    if (altFragments) fail(`alt idea fragment còn sót: ${altFragments}`)
    if (badTitles) fail(`cùng câu de53/de35 còn nhiều title: ${badTitles}`)
    console.log('round8 guards:', { byDerived, badByDerived, fakeByFormula,
      howeverOrder, badChipLabel, clozeToInf, badClozeTo, exactRound8,
      altFragments, badTitles })
  }


  // Round-9 BLOCKING guards: tab2 term-in-example, duplicate-example
  // VI mismatch, tab4 endpoint completeness, paraphrase modal/agent
  // drift, integrated comparison, conditional outweigh, forecast
  // tautology, plus exact regressions for the round-9 rewrites.
  if (existsSync('academic-v2.json')) {
    const academic = readJson('academic-v2.json')
    const normWords = s => String(s || '').toLowerCase()
      .replace(/’/g, "'").replace(/-/g, ' ')
      .replace(/[^a-z0-9' ]/g, ' ').split(/\s+/).filter(Boolean)
    const lemmas = w0 => {
      let w = w0.replace(/^'+|'+$/g, '')
      const v = new Set([w])
      if (w.endsWith("'s")) { v.add(w.slice(0, -2)); w = w.slice(0, -2) }
      if (w.endsWith('ies') && w.length > 4) v.add(w.slice(0, -3) + 'y')
      if (w.endsWith('ves')) { v.add(w.slice(0, -3) + 'f'); v.add(w.slice(0, -3) + 'fe') }
      if (w.endsWith('es')) { v.add(w.slice(0, -2)); v.add(w.slice(0, -1)) }
      if (w.endsWith('s') && !w.endsWith('ss')) v.add(w.slice(0, -1))
      if (w.endsWith('ing')) {
        v.add(w.slice(0, -3)); v.add(w.slice(0, -3) + 'e')
        const m = w.match(/^(.+)(.)\2ing$/)
        if (m) v.add(m[1] + m[2])
      }
      if (w.endsWith('ed')) {
        v.add(w.slice(0, -2)); v.add(w.slice(0, -1)); v.add(w.slice(0, -2) + 'e')
        const m = w.match(/^(.+)(.)\2ed$/)
        if (m) v.add(m[1] + m[2])
      }
      if (w.endsWith('ied')) v.add(w.slice(0, -3) + 'y')
      if (w.endsWith('er')) { v.add(w.slice(0, -2)); v.add(w.slice(0, -2) + 'e') }
      if (w.endsWith('est')) { v.add(w.slice(0, -3)); v.add(w.slice(0, -3) + 'e') }
      if (w.endsWith('ly')) v.add(w.slice(0, -2))
      const irr = { children: 'child', people: 'person', men: 'man',
        women: 'woman', better: 'good', best: 'good', more: 'much',
        most: 'much', less: 'little', fewer: 'few', went: 'go',
        gone: 'go', made: 'make', took: 'take', given: 'give',
        known: 'know', shown: 'show', grown: 'grow', written: 'write',
        chosen: 'choose', brought: 'bring', thought: 'think',
        taught: 'teach', bought: 'buy', spent: 'spend', kept: 'keep',
        left: 'leave', felt: 'feel', found: 'find', told: 'tell',
        became: 'become', began: 'begin', ran: 'run', saw: 'see',
        came: 'come', did: 'do', does: 'do', is: 'be', are: 'be',
        was: 'be', were: 'be', has: 'have', had: 'have', lives: 'life',
        data: 'datum', media: 'medium', criteria: 'criterion',
        phenomena: 'phenomenon', analyses: 'analysis', feet: 'foot',
        teeth: 'tooth', held: 'hold', paid: 'pay', curricula: 'curriculum' }
      if (irr[w]) v.add(irr[w])
      return v
    }
    const termPresent = (term, example) => {
      const tw = normWords(term), ew = normWords(example)
      if (!tw.length) return true
      for (let i = 0; i + tw.length <= ew.length; i++)
        if (tw.every((t, j) => [...lemmas(ew[i + j])]
            .some(x => lemmas(t).has(x)))) return true
      if (tw.length >= 2) { // separable phrasal: hold governments accountable
        let pos = 0; const idx = []
        for (const t of tw) {
          let found = -1
          for (let i = pos; i < ew.length; i++)
            if ([...lemmas(ew[i])].some(x => lemmas(t).has(x))) { found = i; break }
          if (found < 0) return false
          idx.push(found); pos = found + 1
        }
        if (idx[idx.length - 1] - idx[0] <= tw.length + 2) return true
      }
      return false
    }
    let termAbsent = 0, dupDiffVi = 0, viViewMismatch = 0
    let tab4Truncated = 0, paraphraseModalDrift = 0
    let integratedNoComparison = 0, outweighConditionMismatch = 0
    let forecastTautology = 0, exactRound9 = 0
    const normVi = s => String(s || '').replace(/\s+/g, ' ')
      .trim().toLowerCase().replace(/\.$/, '')
    const labelPrefix = /^(quan điểm [ab] mạnh hơn|tích hợp hai phía|kết lại|nhìn chung|tóm lại|xét tổng thể):\s*/
    for (const prompt of academic.prompts) {
      const dup = new Map()
      for (const v of prompt.tab2_vocabulary || []) {
        if (!termPresent(v.term, v.example_en)) termAbsent++
        const key = String(v.example_en || '').trim().toLowerCase()
        if (!dup.has(key)) dup.set(key, new Set())
        dup.get(key).add(v.example_vi)
        if (/quan điểm thứ (nhất|hai)/.test(v.example_vi || '')
            && !/\b(first|second) view\b/i.test(v.example_en || ''))
          viViewMismatch++
      }
      for (const vis of dup.values()) if (vis.size > 1) dupDiffVi++
      if (/\b(should|must|ought to)\b/i.test(prompt.question))
        for (const para of prompt.tab1_paraphrase?.paraphrases || [])
          if (/\b(is|are) (proposed|presented as)\b/i.test(para.en)
              || /\bis proposed by\b/i.test(para.en))
            paraphraseModalDrift++
      for (const [stanceId, stance] of Object.entries(prompt.stances || {})) {
        const slots = Object.fromEntries(
          (stance.slots || []).map(s => [s.slot, s]))
        const chains = stance.tab4_argument_chain || []
        if (chains.length && slots.intro2 && chains[0].includes('→')) {
          const seg = normVi(chains[0].split('→').pop())
            .replace(labelPrefix, '')
          const vi = normVi(slots.intro2.vi)
          const i = vi.indexOf(seg)
          if (i >= 0 && i + seg.length < vi.length - 3) tab4Truncated++
        }
        if (chains.length && slots.conclusion) {
          const m = chains[chains.length - 1]
            .match(/^(Kết bài[^:]*: )(.*)$/s)
          if (m) {
            const seg = normVi(m[2]).replace(labelPrefix, '')
            const vi = normVi(slots.conclusion.vi)
            const i = vi.indexOf(seg)
            if (i >= 0 && i + seg.length < vi.length - 3) tab4Truncated++
          }
        }
        if (stanceId === 'integrated'
            && /\b(matters more|more important|better|main environmental problem)\b/i
              .test(prompt.question)) {
          const txt = `${slots.intro2?.en || ''} ${slots.conclusion?.en || ''}`
          if (!/\b(more|better|best|stronger|greater|preferable|default|norm|priority)\b/i
              .test(txt)) integratedNoComparison++
        }
        if (stanceId.includes('outweigh')) {
          const concl = slots.conclusion?.en || ''
          const introPos = `${slots.intro2?.en || ''} ${stance.position || ''}`
          if (/\b(outweigh|greater)\b[^.]*\b(where|provided|under those conditions)\b/i
                .test(concl)
              && !/\b(where|when|provided|condition)\b/i.test(introPos))
            outweighConditionMismatch++
        }
        if (/\blikely to (fall|rise)\b/i.test(prompt.question)) {
          const txt = `${slots.intro2?.en || ''} ${slots.conclusion?.en || ''}`
          if (/\bcan\b[^.]*\b(where|when|if)\b[^.]*\boutweigh/i.test(txt)
              && !/\b(likely|probably|expected)\b/i.test(txt))
            forecastTautology++
        }
      }
    }
    const promptOf9 = (year, id) => academic.prompts.find(
      p => p.year === year && p.id === id)
    const slotEn = (year, id, stance, slot) => promptOf9(year, id)
      ?.stances?.[stance]?.slots?.find(s => s.slot === slot)?.en || ''
    const allSlotEn = (year, id, stance) => (promptOf9(year, id)
      ?.stances?.[stance]?.slots || []).map(s => s.en).join(' ')
    if (!/second view is stronger/.test(slotEn(2026, 'de31', 'view_b_stronger', 'conclusion'))
        || !/unsuitable for an equal role/.test(slotEn(2026, 'de31', 'view_b_stronger', 'conclusion'))
        || /equal access is fair/i.test(allSlotEn(2026, 'de31', 'view_b_stronger')))
      exactRound9++
    // Round-35 hand differentiation: de84 integrated is a
    // genuine split (neither matters more), not the content view.
    if (!/Neither content nor duration matters more in general/.test(slotEn(2026, 'de84', 'integrated', 'intro2'))
        || !/Neither factor matters more in general/.test(slotEn(2026, 'de84', 'integrated', 'conclusion')))
      exactRound9++
    // Round-31: de93 advantages verdict is unconditional again
    // (superseding the round-28/30 conditional-on-safeguards
    // wording): advantages outweigh overall in intro2 and
    // conclusion, and authorised access / accurate, current
    // records strengthen/add to the advantage as their own
    // sentence, not as a with-clause condition.  The overlay
    // label/position are aligned unconditional in
    // round31_sync phase B2.
    if (!/advantages outweigh the disadvantages overall, because digital storage/.test(
          slotEn(2026, 'de93', 'advantages_outweigh', 'intro2'))
        || !/Authorised access and accurate, current records strengthen that advantage/.test(
          slotEn(2026, 'de93', 'advantages_outweigh', 'intro2'))
        || !/advantages are greater overall/.test(
          slotEn(2026, 'de93', 'advantages_outweigh', 'conclusion'))
        || !/Authorised access and accurate, current records add to that benefit/.test(
          slotEn(2026, 'de93', 'advantages_outweigh', 'conclusion'))
        || /with access restricted|with authorised access|limit who can use them|risks remain real/.test(
          slotEn(2026, 'de93', 'advantages_outweigh', 'intro2')
          + slotEn(2026, 'de93', 'advantages_outweigh', 'conclusion')))
      exactRound9++
    const de100paras = promptOf9(2026, 'de100')
      ?.tab1_paraphrase?.paraphrases || []
    if (!de100paras.every(x => /governments/i.test(x.en)
        && /\b(should|ought to)\b/i.test(x.en)
        && /(24 hours|around the clock)/i.test(x.en)
        && /(free|fare-free)/i.test(x.en)
        && /congestion/i.test(x.en))) exactRound9++
    if (!/likely to fall/.test(slotEn(2026, 'de128', 'largely_agree', 'conclusion')))
      exactRound9++
    const de129body = allSlotEn(2026, 'de129', 'advantages_outweigh')
    if (!/independent shops/.test(de129body)
        || !/family bakery/.test(de129body)) exactRound9++
    if (/\b(excessive|mobile)\b/i.test((promptOf9(2025, 'de52')
        ?.stances?.completely_agree?.slots || [])
        .filter(s => s.slot !== 'intro1').map(s => s.en).join(' ')))
      exactRound9++
    if (/\bSTEM\b|maximise/i.test(allSlotEn(2025, 'de56', 'completely_agree')))
      exactRound9++
    if (/\bEU\b|harmonising/i.test(allSlotEn(2025, 'de55', 'view_b_stronger'))
        || /\bEU\b|harmonising/i.test(allSlotEn(2025, 'de55', 'integrated')))
      exactRound9++
    if (!/negative development/.test(slotEn(2025, 'de96', 'default', 'conclusion')))
      exactRound9++
    if (!/large companies/.test(slotEn(2025, 'de32', 'largely_disagree', 'intro2'))
        || !/promote their products/.test(slotEn(2025, 'de32', 'largely_disagree', 'intro2'))
        || (promptOf9(2025, 'de32')?.tab1_paraphrase?.paraphrases || [])
          .some(x => /\bmajor\b|\bharms\b/i.test(x.en))) exactRound9++
    if (/primarily|international organisations/i
        .test(`${slotEn(2025, 'de57', 'disagree', 'intro2')} ${slotEn(2025, 'de57', 'disagree', 'conclusion')}`))
      exactRound9++
    if (!/largely positive/.test(slotEn(2025, 'de72', 'default', 'conclusion'))
        || !/outweighs/.test(slotEn(2025, 'de72', 'default', 'conclusion')))
      exactRound9++
    if (termAbsent) fail(`tab2 example không chứa term (kể cả biến thể): ${termAbsent}`)
    if (dupDiffVi) fail(`tab2 trùng example_en nhưng khác example_vi: ${dupDiffVi}`)
    if (viViewMismatch) fail(`tab2 example_vi nêu quan điểm thứ nhất/hai mà example_en không có: ${viViewMismatch}`)
    if (tab4Truncated) fail(`tab4 intro/conclusion endpoint còn cắt cụt so với slot VI: ${tab4Truncated}`)
    if (paraphraseModalDrift) fail(`tab1 paraphrase đổi should thành is proposed/presented: ${paraphraseModalDrift}`)
    if (integratedNoComparison) fail(`integrated thiếu phán quyết so sánh: ${integratedNoComparison}`)
    if (outweighConditionMismatch) fail(`outweigh điều kiện ở conclusion lệch intro/position: ${outweighConditionMismatch}`)
    if (forecastTautology) fail(`forecast tautology can...where outweigh, không likely: ${forecastTautology}`)
    if (exactRound9) fail(`round9 exact regression: ${exactRound9}`)
    console.log('round9 guards:', { termAbsent, dupDiffVi, viViewMismatch,
      tab4Truncated, paraphraseModalDrift, integratedNoComparison,
      outweighConditionMismatch, forecastTautology, exactRound9 })
  }

  // Round-5 tab3 guards: modifier nhượng bộ/tương phản của luận điểm
  // chính, chip chủ ngữ/than-NP, nhãn wh-, so/so-that trùng, by+V-ing
  // giả, assembly ', A', trạng từ bị bỏ rơi, khung hai câu chưa đánh dấu,
  // gợi ý cloze sai loại từ. Quét trên overlay đã derive (frame/cloze/
  // assembly như học viên thấy), mọi lớp phải bằng 0 và mẫu số kiểm tra
  // phải > 0 để guard không rỗng.
  if (overlay) {
    let modifierMissing = 0, modifierChecked = 0
    let subjectNpClause = 0, thanNpClause = 0, thanClauseChecked = 0
    let whMislabel = 0, whChecked = 0, soDuplicate = 0, soChecked = 0
    let fakeBy = 0, byChecked = 0, assemblyCommaA = 0, aChunksChecked = 0
    let strandedAccepted = 0, strandedChecked = 0
    let multiUnmarked = 0, multiChecked = 0
    let clozeHintPos = 0, clozeHintChecked = 0
    const newTypeCounts = { indirect_question: 0,
      reduced_indirect_question: 0, relative_to_infinitive: 0 }
    const GOVERNING_WH = 'decide|decides|deciding|consider|considering|change|changes|affect|affects|determine|determines|show|shows|check|checks|ask|asks|tell|tells|reveal|reveals|understand|understands|explain|explains|choose|chooses|choosing|know|knows|express|identify|identifies|suggest|suggests|see|learn|judge|assess|remember|wonder|recognise|recognize|depends|depend|views|question|measures|explaining|curious|accounts|idea|choice|showing|evidence|disagreement|knowing|reflects|reflect|seeing|understanding|regarding|investigation'
    const FINITE_NEXT = ['can', 'could', 'may', 'might', 'must', 'should',
      'will', 'would', 'shall', 'is', 'are', 'was', 'were', 'has', 'have',
      'cannot']
    for (const [key, ov] of Object.entries(overlay.records)) {
      const en = ov.corrected?.en || ''
      const section = key.split('/')[3]
      const title = ov.corrected?.title || ov.title || ''
      const classified = classifyRecord({ section, title, en }, ov)
      const head = (en.trim().match(
        /^(admittedly|however|nevertheless|in contrast|on the other hand)\b/i)
        || [])[1]?.toLowerCase()
      if (classified.fn === 'topic_sentence'
          && (/nhượng bộ/i.test(title) || head === 'admittedly')) {
        modifierChecked++
        if (!classified.modifiers.includes('concession')) modifierMissing++
      }
      if (classified.fn === 'topic_sentence'
          && (/đối lập|tương phản/i.test(title)
            || ['however', 'nevertheless', 'in contrast', 'on the other hand']
              .includes(head))) {
        modifierChecked++
        if (!classified.modifiers.includes('contrast')) modifierMissing++
      }
      const frame = ov.frame
      if (frame) {
        const pat = frame.pattern || ''
        for (const slot of frame.slots || []) {
          if (slot.type in newTypeCounts) newTypeCounts[slot.type]++
          // Nhãn chip phải khớp loại: câu hỏi gián tiếp (rút gọn) và
          // mệnh đề quan hệ rút gọn không lẫn nhau.
          if ((slot.type === 'indirect_question'
                && !(/câu hỏi gián tiếp/.test(slot.labelVi || '')
                  && !/rút gọn/.test(slot.labelVi || '')))
              || (slot.type === 'reduced_indirect_question'
                && !/câu hỏi gián tiếp rút gọn/.test(slot.labelVi || ''))
              || (slot.type === 'relative_to_infinitive'
                && !/mệnh đề quan hệ rút gọn/.test(slot.labelVi || ''))
              || (/câu hỏi gián tiếp rút gọn/.test(slot.labelVi || '')
                && slot.type !== 'reduced_indirect_question')
              || (/câu hỏi gián tiếp/.test(slot.labelVi || '')
                && !/rút gọn/.test(slot.labelVi || '')
                && !/(chủ ngữ của câu hỏi gián tiếp|chưa trọn)/
                  .test(slot.labelVi || '')
                && slot.type !== 'indirect_question')
              || (/mệnh đề quan hệ rút gọn/.test(slot.labelVi || '')
                && slot.type !== 'relative_to_infinitive')) whMislabel++
          if (/^(chủ thể|chủ ngữ)(?=\s|:|\d|$)/i.test(slot.labelVi || '')
              && slot.type === 'clause') subjectNpClause++
        }
        ;[...pat.matchAll(/\[([^\]]+)\]/g)].forEach((m, i) => {
          const type = frame.slots[i]?.type
          const following = pat.slice(m.index + m[0].length).trim()
          const followingWord = (following.toLowerCase()
            .match(/^[a-z']+/) || [''])[0]
          // Slot đứng ngay trước động từ hữu hạn/modal trong pattern là
          // cụm danh từ chủ ngữ của động từ đó, không phải mệnh đề S+V.
          if (type === 'clause' && !following.startsWith('+')
              && FINITE_NEXT.includes(followingWord)) subjectNpClause++
          const before = pat.slice(0, m.index).trim().toLowerCase()
          if (/\bthan$/.test(before) && type === 'clause') {
            thanClauseChecked++
            const complements = [...en.matchAll(/\bthan\s+([^,;.]+)/gi)]
            if (complements.length === 1) {
              const comp = complements[0][1].trim()
              const words = comp.toLowerCase().match(/[a-z']+/g) || []
              // than + NP trần/mạo từ + danh từ mà gán mệnh đề là sai;
              // than + NP + would/could/can… là mệnh đề tỉnh lược, đúng.
              const npOnly = words.length === 1
                || (/^(the|a|an|this|that|these|those|their|its|his|her|our|your|my|each|every|any|some|no|other|another|one|two|more|most|much|many|several|all|both|such)$/
                    .test(words[0] || '')
                  && !words.some(w => [...FINITE_NEXT, 'does', 'did', 'do',
                    'who', 'which', 'that'].includes(w)))
              if (npOnly) thanNpClause++
            }
          }
        })
        if (/câu hỏi gián tiếp|mệnh đề quan hệ/.test(pat)) {
          whChecked++
          // Segment quan hệ duy nhất nhưng câu mẫu là động từ chi phối
          // + wh- (deciding who…, change which…) là câu hỏi gián tiếp.
          if (/\+ (who|which|whom|where|when)\s*\[mệnh đề quan hệ/.test(pat)
              && !/câu hỏi gián tiếp/.test(pat)
              && new RegExp(`\\b(${GOVERNING_WH})`
                + '(\\s+(?:others|readers?|a reader|them|us|you|newcomers|students?))?'
                + '\\s+(who|which|whom|where|when)\\b', 'i').test(en)) {
            whMislabel++
          }
          // Segment câu hỏi gián tiếp phải có động từ chi phối đứng
          // trước wh- trong câu mẫu, hoặc giới từ đứng ngay trước wh-
          // làm tân ngữ cho mệnh đề danh từ đó ("may clash with how a
          // family ... budgets", "choices about which activities...",
          // "accounts of who was present") — cả hai đều là câu hỏi
          // gián tiếp thật, không phải mệnh đề quan hệ. Dạng rút gọn
          // phải có wh- + (danh từ) + to V thật.
          for (const m of pat.matchAll(
            /([A-Za-z][A-Za-z\s+'/-]*?)\s*\[(câu hỏi gián tiếp[^\]]*)\]/g)) {
            // REOPEN4 C20: nhãn một phần (chủ ngữ của câu hỏi
            // gián tiếp / chưa trọn) không phải segment câu hỏi
            // gián tiếp trọn để kiểm động từ chi phối.
            if (/chưa trọn/.test(m[2])) continue
            const anchor = m[1].trim().toLowerCase()
            const whWord = (anchor.match(
              /\b(who|which|whom|where|when|what|how|whether|why)\b(?!.*\b(who|which|whom|where|when|what|how|whether|why)\b)/)
              || [])[1]
            const prepWh = whWord && new RegExp(
              `\\b(about|with|of|on|in|from|for|to|through|against|between|under|over)\\s+${whWord}$`)
              .test(anchor)
              && new RegExp(
                `\\b(about|with|of|on|in|from|for|to|through|against|between|under|over)\\s+${whWord}\\b`, 'i')
                .test(en)
            if (whWord && !prepWh && !new RegExp(
              `\\b(${GOVERNING_WH})\\b[^.;]*\\b${whWord}\\b`, 'i').test(en)) {
              whMislabel++
            }
            if (/rút gọn/.test(m[2]) && whWord
                && !new RegExp(`\\b${whWord}\\s+(?:\\w+\\s+)?to\\s+\\w+`, 'i')
                  .test(en)
                && !/\bwhen and where to \w+/i.test(en)) whMislabel++
          }
          if (/mệnh đề quan hệ rút gọn/.test(pat)
              && !/\b(which|whom)\s+(?:\w+\s+)?to\s+\w+/i.test(en)) {
            whMislabel++
          }
          // Giới từ/lượng từ + which trong câu mẫu không được bỏ anchor
          // (chỉ tính khi khung không có segment prep/of-which nào).
          if (/\b(in|from|on|at|for|with|through|under|against|between) which\b/i
                .test(en)
              && /\bwhich\s*\[/.test(pat)
              && !/\b(in|from|on|at|for|with|through|under|against|between) which\s*(?:to V\s*)?\[/
                .test(pat)) whMislabel++
          if (/\b(many|none|all|both|some|most|few|several|each) of which\b/i
                .test(en)
              && /\bwhich\s*\[/.test(pat) && !/of which\s*\[/.test(pat)) {
            whMislabel++
          }
        }
        if (/\bso\s*\[/.test(pat) || /\bso that\s*\[/.test(pat)) {
          soChecked++
          if (/\bso\s*\[/.test(pat) && /\bso that\s*\[/.test(pat)) soDuplicate++
        }
        if (/by \+ V-ing/.test(pat)) {
          byChecked++
          if (!/\bby\s+[a-z]+ing\b/i.test(en)
              || (/\b(?:uninfluenced|shaped|caused|manipulation|usable|influenced)\b[^.]*\bby\s+(?:advertising|marketing|recycling facilities)\b/i
                  .test(en)
                && /by \+ V-ing \[cách thức\]/.test(pat))) fakeBy++
        }
        const boundaries = [...en.matchAll(/[.!?]\s+(?=[A-Z])/g)]
        if (boundaries.length) {
          multiChecked++
          const core = pat.replace(/\s*— cụm then chốt:.*$/, '')
          const marks = [...pat.matchAll(/Câu (\d+):/g)]
            .map(m => Number(m[1]))
          if ((!marks.length && !/\.\s/.test(core))
              || (marks.length
                && Math.max(...marks) < boundaries.length + 1)) {
            multiUnmarked++
          }
        }
      }
      const assemblies = Array.isArray(ov.assembly) ? ov.assembly
        : ov.assembly ? [ov.assembly] : []
      for (const assembly of assemblies) {
        for (const chunk of assembly.chunks || []) {
          if (/^A\s/.test(String(chunk.text || '').trim())) {
            aChunksChecked++
            const assembled = assembleChunkText(
              ['Although costs rise,', chunk.text], en)
            if (/,\s+A\s/.test(assembled)) assemblyCommaA++
          }
        }
        // Trật tự thay thế được chấp nhận không được bỏ rơi
        // merely/simply/solely ở cuối câu.
        if ((assembly.chunks || []).some(c =>
          /\b(merely|simply|solely)\s*[.!?]?$/i
            .test(String(c.text || '').trim()))) {
          strandedChecked++
          const ids = (assembly.chunks || []).map(c => c.id)
          const byId = new Map((assembly.chunks || []).map(c => [c.id, c]))
          for (const order of permutations(ids)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(assembly, order).ok) continue
            const parts = order.map((id, pos) => {
              let text = byId.get(id)?.text || ''
              for (const group of assembly.movable || []) {
                const form = (group?.variants || group?.forms)?.[id]
                if (!form) continue
                if (pos === 0) text = form.initial || form.start || text
                if (pos === order.length - 1) {
                  text = form.final || form.end || text
                }
              }
              return text
            })
            if (/\b(merely|simply|solely)\s*[.!?]?$/i
              .test(parts.join(' ').trim())) strandedAccepted++
          }
        }
      }
      if (ov.cloze?.hintVi && ov.cloze.span) {
        clozeHintChecked++
        const hint = ov.cloze.hintVi, span = ov.cloze.span
        const after = en.slice(span.end).trim()
        const afterWord = (after.match(/^[A-Za-z-]+/) || [''])[0]
          .toLowerCase()
        // Động từ nguyên mẫu lấy tân ngữ có mạo từ không phải tính từ
        // ("and narrow the results"); cụm V-ing làm chủ ngữ không phải
        // danh từ bổ nghĩa ("Learning local customs … can prevent…",
        // khác "Teaching time is limited").
        if (/^Tính từ đứng trước/.test(hint)
            && ['the', 'a', 'an', 'this', 'that', 'these', 'those']
              .includes(afterWord)) clozeHintPos++
        if (/^Danh từ bổ nghĩa đứng trước/.test(hint) && span.start === 0
            && /ing$/i.test(span.text || '')) {
          const words = after.toLowerCase().match(/[a-z']+/g) || []
          const modalAt = words.findIndex(w => [...FINITE_NEXT, 'had']
            .includes(w))
          if (modalAt >= 3) clozeHintPos++
        }
      }
    }
    if (modifierMissing) fail(`luận điểm chính thiếu modifier concession/contrast: ${modifierMissing}`)
    if (subjectNpClause) fail(`slot chủ ngữ bị gán chip mệnh đề: ${subjectNpClause}`)
    if (thanNpClause) fail(`than + cụm danh từ bị gán mệnh đề (không phải tỉnh lược would/could): ${thanNpClause}`)
    if (whMislabel) fail(`nhãn wh- sai (quan hệ/gián tiếp/rút gọn/giới từ+which): ${whMislabel}`)
    if (soDuplicate) fail(`khung còn cả so [hệ quả] và so that [mục đích] trùng: ${soDuplicate}`)
    if (fakeBy) fail(`khung by + V-ing giả (tác nhân bị động/không có by+V-ing): ${fakeBy}`)
    if (assemblyCommaA) fail(`assembly còn ', A' viết hoa sau dấu phẩy: ${assemblyCommaA}`)
    if (strandedAccepted) fail(`trật tự assembly bỏ rơi merely/simply/solely được chấp nhận: ${strandedAccepted}`)
    if (multiUnmarked) fail(`khung câu hai/ba câu chưa đánh dấu Câu 1/Câu 2: ${multiUnmarked}`)
    if (clozeHintPos) fail(`gợi ý cloze sai loại từ (tính từ/danh từ bổ nghĩa): ${clozeHintPos}`)
    // Token-aligned [nội dung] formulas (round 23) no longer carry
    // curated than-clause / by+V-ing / which-to-V labels, so those
    // three denominators are legitimately 0 in the corpus; the
    // types remain unit-tested against makeFrame below. The other
    // denominators must stay non-zero or the guard is empty.
    for (const [type, count] of Object.entries(newTypeCounts)) {
      if (!count && type !== 'relative_to_infinitive'
          && type !== 'reduced_indirect_question') {
        fail(`slot type mới ${type} không xuất hiện trong corpus derive`)
      }
    }
    if (!modifierChecked || !whChecked || !soChecked
        || !aChunksChecked || !strandedChecked
        || !multiChecked || !clozeHintChecked) {
      fail('round5 tab3 guard có mẫu số bằng 0 (guard rỗng)')
    }
    console.log('round5 tab3 guards:', { modifierMissing, modifierChecked,
      subjectNpClause, thanNpClause, thanClauseChecked, whMislabel,
      whChecked, soDuplicate, soChecked, fakeBy, byChecked,
      assemblyCommaA, aChunksChecked, strandedAccepted, strandedChecked,
      multiUnmarked, multiChecked, clozeHintPos, clozeHintChecked,
      ...newTypeCounts })
  }

/* ------------- Guards: round11 (audit round 6) blocker classes ------------- */
{
  const academic11 = readJson('academic-v2.json')
  const prompts11 = new Map(academic11.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts11 = { dupVocabEn: 0, dupVocabVi: 0, crossDupVocab: 0,
    garbledCondition: 0, materialSecurity: 0, doubleChinh: 0,
    dupRouteLabel: 0, dupFrameWords: 0, bracketDup: 0, nestedBracket: 0,
    metaParen: 0, cueFragment: 0, exactRound11: 0 }
  const crossExamples = new Map()
  for (const prompt of academic11.prompts) {
    const seenEn = new Set(), seenVi = new Set()
    for (const v of prompt.tab2_vocabulary || []) {
      const en = String(v.example_en || '').trim().toLowerCase()
      const vi = String(v.example_vi || '').trim().toLowerCase()
      if (seenEn.has(en)) counts11.dupVocabEn++
      if (seenVi.has(vi)) counts11.dupVocabVi++
      seenEn.add(en); seenVi.add(vi)
      const where = `${prompt.year}/${prompt.id}`
      if (crossExamples.has(en) && crossExamples.get(en) !== where) {
        counts11.crossDupVocab++
      } else crossExamples.set(en, where)
      if (/hướng lập luận|production spread\.allows/
          .test(v.near_synonym_conditions || '')) {
        counts11.garbledCondition++
      }
      if (v.term === 'material security'
          && (v.vi !== 'bảo đảm về vật chất'
            || /an toàn vật chất|an ninh vật chất/
              .test(v.example_vi || ''))) counts11.materialSecurity++
      if (/an toàn vật chất/.test(v.example_vi || '')
          && /material security/i.test(v.example_en || '')) {
        counts11.materialSecurity++
      }
    }
  }
  // Route labels: exactly one "Chính" per section, no duplicate label.
  for (const [year, bank] of Object.entries(banks)) {
    for (const [de, topic] of Object.entries(bank)) {
      for (const stance of Object.values(topic.stances || {})) {
        for (const labels of Object.values(stance.route_labels || {})) {
          const values = Object.values(labels)
          if (values.filter(l => l.startsWith('Chính')).length > 1) {
            counts11.doubleChinh++
          }
          if (new Set(values).size !== values.length) {
            counts11.dupRouteLabel++
          }
        }
      }
      void year; void de
    }
  }
  // Frame/formula duplicated adjacent English words or phrases
  // (idioms X to/by X exempt), bracket-content duplication, nested
  // brackets, learner meta parentheticals and cue fragments.
  // Round-35: town by town / case by case are the same X-by-X
  // idiom class (de45 conclusion, de70 cue).
  const IDIOM_DUP = /^(face to face|step by step|week to week|side by side|may or may|town by town|case by case)$/
  const dupWords = text => {
    const outside = String(text || '').replace(/\[[^\]]*\]/g, ' [] ')
    const toks = [...outside.matchAll(/[A-Za-z][A-Za-z'-]{2,}/g)]
      .map(m => [m[0].toLowerCase(), m.index])
    for (let n = 3; n >= 1; n--) {
      for (let i = 0; i + 2 * n <= toks.length; i++) {
        const a = toks.slice(i, i + n).map(t => t[0])
        const b = toks.slice(i + n, i + 2 * n).map(t => t[0])
        if (a.join(' ') !== b.join(' ')) continue
        const seg = outside.slice(toks[i][1],
          toks[i + 2 * n - 1][1] + toks[i + 2 * n - 1][0].length)
        if (/^[A-Za-z' -]+$/.test(seg)
            && !IDIOM_DUP.test(seg.toLowerCase())
            && !IDIOM_DUP.test(`${a.join(' ')} to ${a.join(' ')}`)
            && !(n === 1 && ['face', 'week', 'side', 'step']
              .includes(a[0]))) return a.join(' ')
      }
    }
    return null
  }
  const checkFrameText = text => {
    if (dupWords(text)) counts11.dupFrameWords++
    if (/\[[^\]]*\[[^\]]*\]/.test(text)) counts11.nestedBracket++
    if (/\([^)]*[A-Za-z≠][^)]*\)/.test(text)) counts11.metaParen++
    if (/cue:/i.test(text)) counts11.cueFragment++
    for (const m of String(text || '')
        .matchAll(/\[([A-Za-z][A-Za-z' -]{8,})\]\s+([A-Za-z][A-Za-z' -]+)/g)) {
      const inside = m[1].toLowerCase().split(/\s+/)
      const after = m[2].toLowerCase().split(/\s+/)
      for (let n = Math.min(inside.length, after.length); n >= 2; n--) {
        if (inside.slice(-n).join(' ') === after.slice(0, n).join(' ')) {
          counts11.bracketDup++; break
        }
      }
    }
  }
  for (const entry of canonical.values()) {
    checkFrameText(entry.record.structure)
    for (const w of entry.record.words || []) {
      if (dupWords(w) && !IDIOM_DUP.test(w.toLowerCase())
          && !/(town by town|case by case)/.test(w.toLowerCase())) {
        counts11.dupFrameWords++
      }
    }
  }
  for (const prompt of academic11.prompts) {
    for (const stance of Object.values(prompt.stances || {})) {
      for (const t of stance.tab3_sentence_structure || []) {
        checkFrameText(t.formula)
      }
    }
  }
  // Exact stance/alt propositions from the round-6 sample.
  const stanceText = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en)
      }
    }
    return parts.join(' ')
  }
  const exact = (cond, msg) => { if (!cond) { counts11.exactRound11++; fail(`round11 exact: ${msg}`) } }
  for (const [year, de] of [[2025, 'de17'], [2026, 'de27']]) {
    const text = stanceText(year, de, 'completely_disagree')
    exact(!/should not be required|uniform requirement|small shop|no law compelled/i.test(text)
      && /even voluntary provision/i.test(text),
      `${year}/${de} completely_disagree phải bác should + cung cấp tự nguyện, không dựng required`)
  }
  for (const [year, de] of [[2025, 'de43'], [2026, 'de118']]) {
    const text = stanceText(year, de, 'integrated')
    exact(!/where infrastructure is limited|where conditions permit|where land and infrastructure allow/i.test(text)
      && /without long car journeys/i.test(text),
      `${year}/${de} integrated một quy tắc phân bổ nhất quán`)
  }
  {
    const text = stanceText(2025, 'de78', 'largely_agree')
    exact(!/some people's skills|use-dependent|universal loss/i.test(text)
      && /losing the ability to communicate face to face/i.test(text),
      '2025/de78 largely_agree phải bảo vệ mất khả năng chung')
    const de101 = stanceText(2025, 'de101', 'default')
    exact(!/work ethic/i.test(de101)
      && /financial pressure/i.test(de101)
      && /family expectations/i.test(de101),
      '2025/de101 phát triển đủ ba nguyên nhân, giữ hành vi work harder')
    const p107 = prompts11.get('2025/de107').stances.default
    const intro107 = p107.slots.find(s => s.slot === 'intro2')
    exact(/subsidised housing/i.test(intro107.en)
      && /trợ giá/.test(p107.position)
      && /trợ giá/.test(p107.tab4_argument_chain.at(-1)),
      '2025/de107 intro/position/tab4 phải có nửa giải pháp')
    const de57 = stanceText(2025, 'de57', 'agree')
    exact(/rather than (with )?each national government/i.test(de57)
      && !/International organisations are|International environmental bodies/i.test(de57),
      '2025/de57 một tổ chức quốc tế thay vì từng chính phủ quốc gia')
    const de24 = stanceText(2025, 'de24', 'default')
    exact(!/cosmetic procedures|procedural risks/i.test(de24),
      '2025/de24 giữ phạm vi surgery/operations')
    const label = (year, de, stanceId, sec, route) =>
      banks[year][de].stances[stanceId].route_labels[sec][route]
    // Round-27 label trim: equal protection now worded "bảo vệ mọi
    // người lái trẻ như nhau" (licence/DOB fragment removed).
    exact(/như nhau/.test(label(2025, 'de38', 'completely_agree',
      'body2', 'g7_n14_age_check_1')), 'de38 age_check nhãn như nhau')
    exact(/trí nhớ thể chế/.test(label(2025, 'de19', 'disagree',
      'body1', 'g7_full_senior_network')), 'de19 nhãn trí nhớ thể chế')
    exact(/nhắm mục tiêu/.test(label(2025, 'de102', 'integrated',
      'body2', 'g7_n30_de102_integrated_body2_alternative')),
      'de102 nhãn nhắm mục tiêu')
    exact(/phán đoán/.test(label(2025, 'de3', 'largely_agree',
      'body1', 'g7_full_judgement')), 'de3 nhãn phán đoán')
    exact(!/sách|điện tử|thuốc/.test(label(2026, 'de129',
      'advantages_outweigh', 'body2', 'primary')),
      '2026/de129 nhãn khớp route')
  }
  for (const [key, value] of Object.entries(counts11)) {
    if (value && key !== 'exactRound11') {
      fail(`round11 guard ${key}: ${value}`)
    }
  }
  console.log('round11 guards:', counts11)
}

/* ---------------- Round-12 guards (audit round 7) ---------------- */
{
  const academic12 = readJson('academic-v2.json')
  const prompts12 = new Map(academic12.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts12 = {
    requiringDrift: 0, claimedDowngrade: 0, verbatimParaphrase: 0,
    verbatimIntro1: 0, attributionDrift: 0, mainRespParaphrase: 0,
    conditionalVerdict: 0, degreeCollapse: 0, tab2Jaccard: 0,
    tab2FirstPerson: 0, tab2PosVariant: 0, tab2DupGloss: 0,
    tab2DupNear: 0, tab2DupExampleVi: 0, exactRound12: 0,
  }
  const toks12 = s => new Set(String(s).toLowerCase()
    .match(/[a-z']+/g) || [])
  const jaccard12 = (a, b) => {
    const A = toks12(a), B = toks12(b)
    const inter = [...A].filter(x => B.has(x)).length
    return inter / (A.size + B.size - inter || 1)
  }
  const POS12 = new Set(['noun phrase', 'noun phrase [U]', 'noun [U]', 'verb phrase',
    'noun phrase [pl.]', 'noun [pl.]', 'adjective', 'verb', 'noun',
    'noun [C]', 'noun [C/U]', 'adjective phrase',
    'prepositional phrase', 'phrasal verb', 'adverb phrase', 'adverb',
    'adverbial phrase', 'preposition', 'gerund phrase',
    // Round-32 tab2 minors: precise labels for participle
    // entries (discouraged/modelled) and invariant-plural
    // species; kept instead of flattening to adjective/noun [C].
    'past participle', 'past participle (passive adjective)',
    'noun [C] (plural: species)',
    // Round-33 tab2 hand edit: 2026 de40 "populations age" is a
    // clause (subject + verb), not a noun phrase; precise label
    // kept instead of flattening back to the wrong POS.
    'clause',
    // Round-35 tab2 hand edits: precise labels kept instead of
    // flattening (inherently better, punished/reused passive
    // verb phrases, in season predicative PP, introduced
    // species invariant plural).
    'adverb + comparative adjective', 'passive verb phrase',
    'prepositional phrase (predicative)',
    'noun phrase [C; species không đổi dạng số nhiều]',
    // HT-08 layer 4 (Nam): 8 single verbs are genuinely [I/T]
    // (retrain/resign/enrol/harmonise/coordinate/annotate);
    // precise label kept instead of flattening back to 'verb'.
    'verb [I/T]',
    // HT-08 9 blocking (Nam): mainstream singular-usually-the
    // (B2 de73#10) and retrain [I, T] split (B7 de28#8).
    'noun [singular, usually the mainstream]', 'verb [I, T]'])
  const exampleViSeen = new Map()
  for (const p of academic12.prompts) {
    const q = p.question
    for (const t of p.tab1_paraphrase.paraphrases) {
      if (/\bshould\b/i.test(q)
          && !/requir|force|compulsory|must/i.test(q)
          && /\brequiring\b/i.test(t.en)) counts12.requiringDrift++
      if (t.en.trim().toLowerCase().replace(/\.$/, '')
          && q.toLowerCase().includes(
            t.en.trim().toLowerCase().replace(/\.$/, ''))) {
        counts12.verbatimParaphrase++
      }
      if (/claimed (negative|harm)|said to have harmed|claimed effects/i
          .test(t.en)) counts12.claimedDowngrade++
      if (!/\b(main|primary)\b/i.test(q)
          && /\b(main|primary) responsibility\b/i.test(t.en)) {
        counts12.mainRespParaphrase++
      }
    }
    for (const [sid, stance] of Object.entries(p.stances)) {
      for (const s of stance.slots) {
        if (s.slot === 'intro1'
            && q.toLowerCase().includes(
              s.en.trim().toLowerCase().replace(/\.$/, ''))) {
          counts12.verbatimIntro1++
        }
        if (s.slot === 'intro1'
            && !/\b(widely|often)\b/i.test(q)
            && /\b(widely|often) (argued|believed)\b/i.test(s.en)) {
          counts12.attributionDrift++
        }
        if (['intro2', 'conclusion'].includes(s.slot)
            && /\b(mainly|largely) (positive|negative) (when|where)\b/i
              .test(s.en)) counts12.conditionalVerdict++
        if (['intro2', 'conclusion'].includes(s.slot)
            && /\bpositive only when\b/i.test(s.en)) {
          counts12.conditionalVerdict++
        }
      }
    }
    for (const [a, b] of [['largely_agree', 'completely_agree'],
        ['largely_disagree', 'completely_disagree']]) {
      if (p.stances[a] && p.stances[b]) {
        const body = sid => p.stances[sid].slots
          .filter(s => s.section.startsWith('body'))
          .map(s => s.en).join(' ')
        if (jaccard12(body(a), body(b)) >= 0.8) {
          counts12.degreeCollapse++
        }
      }
    }
    const vocab12 = p.tab2_vocabulary
    for (let i = 0; i < vocab12.length; i++) {
      const v = vocab12[i]
      if (/\bI\b/.test(v.example_en)) counts12.tab2FirstPerson++
      if (!POS12.has(v.pos)) counts12.tab2PosVariant++
      const keyVi = v.example_vi.trim().toLowerCase()
      if (exampleViSeen.has(keyVi)
          && exampleViSeen.get(keyVi) !== `${p.year}/${p.id}`) {
        // cross-prompt duplicate only counts for the audited pair
        // class: identical example_vi with different terms
        if (exampleViSeen.get(keyVi + '|term') !== v.term) {
          counts12.tab2DupExampleVi++
        }
      } else {
        exampleViSeen.set(keyVi, `${p.year}/${p.id}`)
        exampleViSeen.set(keyVi + '|term', v.term)
      }
      for (let j = i + 1; j < vocab12.length; j++) {
        if (jaccard12(v.example_en, vocab12[j].example_en) >= 0.8) {
          counts12.tab2Jaccard++
        }
        if (v.vi.trim().toLowerCase()
            === vocab12[j].vi.trim().toLowerCase()) {
          counts12.tab2DupGloss++
        }
        if (v.near_synonym.trim().toLowerCase()
            === vocab12[j].near_synonym.trim().toLowerCase()) {
          counts12.tab2DupNear++
        }
      }
    }
  }
  // Exact round-7 propositions (source text, all routes).
  const stanceText12 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en)
      }
    }
    return parts.join(' ')
  }
  const exact12 = (cond, msg) => {
    if (!cond) { counts12.exactRound12++; fail(`round12 exact: ${msg}`) }
  }
  exact12(!/requiring everyone/i.test(
    stanceText12(2026, 'de154', 'disadvantages_outweigh')
    + stanceText12(2026, 'de154', 'advantages_outweigh')),
    '2026/de154 should own không thành requiring everyone')
  {
    const p98 = prompts12.get('2026/de98')
    exact12(!/claimed negative/i.test(
      p98.tab1_paraphrase.paraphrases.map(t => t.en).join(' ')),
      '2026/de98 tab1 không claimed negative effects')
    const ld = stanceText12(2026, 'de98', 'largely_disagree')
    exact12(/even where the replacement is frequent/i.test(ld)
      && !/occasional fast food can sit/i.test(ld),
      '2026/de98 largely_disagree bác thay thế thường xuyên')
    const vb = stanceText12(2026, 'de37', 'view_b_stronger')
      + stanceText12(2026, 'de37', 'integrated')
    exact12(!/primary responsibility|lifestyle choices/i.test(vb),
      '2026/de37 view_b/integrated giữ phạm vi diet, không primary')
    exact12(!/mainly negative when/i.test(
      stanceText12(2026, 'de136', 'default')),
      '2026/de136 verdict mainly negative vô điều kiện')
    const va = stanceText12(2026, 'de66', 'view_a_stronger')
    exact12(/little or nothing to tell us about the present/i.test(va)
      && !/little practical guidance/i.test(va),
      '2026/de66 view_a bảo vệ little/nothing to tell us')
    const la = stanceText12(2026, 'de82', 'largely_agree')
    exact12(/best way/i.test(la) && !/provided homes are built/i.test(la)
      && !/improving an isolated route/i.test(la),
      '2026/de82 largely best way không điều kiện quy hoạch')
    const ag = stanceText12(2026, 'de78', 'agree')
    exact12(/natural aptitude/i.test(ag)
      && !/basic reading|more urgently/i.test(ag),
      '2026/de78 agree giữ tiêu chí natural aptitude')
    exact12(/report more positive stories instead/i.test(
      stanceText12(2025, 'de27', 'default')),
      '2025/de27 thân bài phát triển câu hỏi tin tích cực')
    exact12(/no home-based arrangement can replace school for any child/i
      .test(stanceText12(2025, 'de18', 'completely_disagree')),
      '2025/de18 completely khác largely ở thân bài')
    exact12(!/additional (spending|space programmes)|redirecting part/i
      .test(stanceText12(2025, 'de93', 'largely_agree')
        + stanceText12(2025, 'de93', 'completely_agree')),
      '2025/de93 không thu hẹp thành additional/part')
    const ca94 = stanceText12(2025, 'de94', 'completely_agree')
    exact12(/better spent encouraging children/i.test(ca94)
      && /from an early age/i.test(ca94)
      && !/greater public investment/i.test(ca94),
      '2025/de94 completely là so sánh chuyển tiền, from an early age')
    const cd104 = stanceText12(2025, 'de104', 'completely_disagree')
    exact12(/interviews in general, not only structured/i.test(cd104),
      '2025/de104 completely không chỉ structured interviews')
    exact12(!/basic test|simple test/i.test(
      stanceText12(2025, 'de39', 'completely_agree')),
      '2025/de39 completely không điều kiện basic/simple test')
    exact12(!/simple to enforce|easily checked/i.test(
      stanceText12(2025, 'de38', 'completely_agree')),
      '2025/de38 completely best way không dựa dễ thực thi')
    exact12(!/modern organisations/i.test(
      stanceText12(2025, 'de19', 'agree')),
      '2025/de19 agree không thu hẹp modern organisations')
    const p82 = prompts12.get('2025/de82')
    exact12(!/main responsibility/i.test(
      p82.tab1_paraphrase.paraphrases.map(t => t.en).join(' ')),
      '2025/de82 paraphrase không thêm main responsibility')
    const tab4va = prompts12.get('2025/de22')
      .stances.view_a_stronger.tab4_argument_chain.join(' ')
    exact12(/không bạo lực/.test(tab4va)
      && !/không thể gây hại cho cộng đồng ngoài nhà tù/.test(tab4va),
      '2025/de22 view_a tab4 lặp lại không bạo lực, không vòng tròn')
    const v10 = prompts12.get('2025/de10').tab2_vocabulary[8]
    exact12(!/contradictory|mâu thuẫn/i.test(
      v10.example_en + v10.vi + v10.near_synonym_conditions),
      '2025/de10[8] compulsory electives không mâu thuẫn')
    exact12(prompts12.get('2026/de13').tab2_vocabulary[5]
      .near_synonym !== 'public services',
      '2026/de13[5] socialising near-synonym không nhiễm')
    exact12(/mọi cấp/.test(
      prompts12.get('2026/de62').tab2_vocabulary[2].example_vi),
      '2026/de62[2] widen opportunity VI giữ mọi cấp')
  }
  for (const [key, value] of Object.entries(counts12)) {
    if (value && key !== 'exactRound12') {
      fail(`round12 guard ${key}: ${value}`)
    }
  }
  console.log('round12 guards:', counts12)
}

/* ---------------- Round-14 guards (audit round 8) ---------------- */
{
  const academic14 = readJson('academic-v2.json')
  const prompts14 = new Map(academic14.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts14 = {
    tab2Rhotic: 0, tab2DoublePrimary: 0, tab2PosHead: 0,
    tab2ThirdPhrase: 0, tab4Meta: 0, integratedMetaPos: 0,
    cueFragment14: 0, falseWhichToV: 0, exactRound14: 0,
  }
  const THIRD_OK = new Set(['bre teacher', 'saving hay',
    'alien life thu', 'dilute the impact', 'handwriting decline',
    'give greater weight to', 'a period of unemployment',
    'resolve disagreements'])
  const STOP14 = new Set(['a', 'an', 'the', 'of', 'to', 'for',
    'in', 'on', 'their', 'its', 'his', 'her', 'our', 'your', 'my'])
  for (const p of academic14.prompts) {
    for (const v of p.tab2_vocabulary) {
      if (/ər(?=[\s/])/.test(v.ipa_br)) counts14.tab2Rhotic++
      if (!v.term.trim().includes(' ')
          && (v.ipa_br.match(/ˈ/g) || []).length > 1) {
        counts14.tab2DoublePrimary++
      }
      const term = v.term.toLowerCase()
      if (v.pos === 'adverb phrase'
          && /(better|higher|lower|available|compulsory|necessary|important|effective)$/
            .test(term)) counts14.tab2PosHead++
      if (v.pos === 'noun phrase'
          && /^(free|able|willing|likely|ready|eager) to [a-z]+$/
            .test(term)) counts14.tab2PosHead++
      const allowed = new Set(`${v.term} ${v.near_synonym}`
        .toLowerCase().match(/[a-z']+/g) || [])
      const pat14 = /(?:^|;\s*)([A-Za-z][A-Za-z'-]*(?: [A-Za-z][A-Za-z'-]*){1,4}?)\s+(?:là|làm|gồm|chỉ|nhấn|rộng|hẹp|thường|dễ|khó|mất|đổi|giữ|không)\b/g
      for (const m of v.near_synonym_conditions.matchAll(pat14)) {
        const chunk = m[1].toLowerCase()
        if (THIRD_OK.has(chunk)) continue
        const extra = chunk.match(/[a-z']+/g).filter(w =>
          !STOP14.has(w) && !allowed.has(w)
          && !allowed.has(w.replace(/s$/, '')) && !allowed.has(w + 's'))
        if (extra.length) counts14.tab2ThirdPhrase++
      }
    }
    const pair14 = p.topic_pair_correction || {}
    for (const k of ['ipa_br', 'near_synonym_ipa_br']) {
      if (pair14[k] && /ər(?=[\s/])/.test(pair14[k])) {
        counts14.tab2Rhotic++
      }
    }
    for (const [sid, stance] of Object.entries(p.stances)) {
      if (sid === 'integrated'
          && /\bbody\b|kết luận (điều chỉnh|phân vai)|trình bày hai phía/i
            .test(stance.position)) counts14.integratedMetaPos++
      for (const chain of stance.tab4_argument_chain) {
        for (const seg of chain.split(' → ')) {
          if (/khớp hệ quả|\bS[1-6]\b|giữ (important|vital)|không vital|luận điểm Thân|quan điểm này:|Hai body|body trình bày|kết luận (điều chỉnh|phân vai)|thay vì chỉ nhắm$|phải trả sưởi$/
              .test(seg)) counts14.tab4Meta++
        }
      }
    }
  }
  // Cue fragments + false which+toV in source records.
  const ADJ14 = /^(Trong|Ở|Trên|Với|Đối với|Thay vì|Khi|Nếu|Sau|Trước|Do|Nhờ|Giữa|Ngoài|Dưới|Theo|Bằng cách)\b/
  for (const entry of canonical.values()) {
    const r = entry.record
    const core = String(r.idea || '').split(': ').slice(1).join(': ')
      .trim() || String(r.idea || '')
    const vi = String(r.vi || '').replace(/\.$/, '')
    if (vi.toLowerCase().startsWith(core.toLowerCase())
        && vi.slice(core.length).startsWith(',')) {
      const bare = core.replace(/^(Ví dụ|Chẳng hạn),\s*/, '')
      if (ADJ14.test(bare) && !bare.includes(',')
          && bare.split(/\s+/).length <= 16) {
        counts14.cueFragment14++
      }
    }
    if (/which \+ danh từ \+ to V/.test(r.structure || '')
        && !/\bwhich\s+(?:\w+\s+)?to\s+\w+/i.test(r.en)) {
      counts14.falseWhichToV++
    }
  }
  const stanceText14 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en)
      }
    }
    return parts.join(' ')
  }
  const exact14 = (cond, msg) => {
    if (!cond) { counts14.exactRound14++; fail(`round14 exact: ${msg}`) }
  }
  {
    const ag60 = stanceText14(2025, 'de60', 'agree')
    exact14(/should not force children/i.test(ag60)
      && !/not remain compulsory|differentiated support|adapted materials/i
        .test(ag60), '2025/de60 agree không ép, không lý do hỗ trợ')
    exact14(!/largely disagree|phần lớn không đồng ý/i.test(
      stanceText14(2025, 'de60', 'disagree')
      + prompts14.get('2025/de60').stances.disagree
        .tab4_argument_chain.join(' ')),
      '2025/de60 disagree không phần lớn')
    exact14(!/mainly entertainment|chủ yếu là (trò tiêu khiển|giải trí)/i
      .test(stanceText14(2025, 'de44', 'view_a_stronger')
        + prompts14.get('2025/de44').stances.view_a_stronger.position),
      '2025/de44 nothing more than, không chủ yếu')
    const d100 = stanceText14(2025, 'de100', 'default')
    exact14(/Two causes stand out/i.test(d100)
      && /car-dependent planning/i.test(d100)
      && !/megacit/i.test(d100), '2025/de100 hai nguyên nhân')
    const vb89 = stanceText14(2025, 'de89', 'view_b_stronger')
    exact14(/best way to reduce congestion overall/i.test(vb89)
      && !/targeted road investment|specific locations|particularly outside/i
        .test(vb89), '2025/de89 view_b best way, không selective')
    exact14(!/provided that rules/i.test(
      stanceText14(2025, 'de4', 'view_a_stronger')),
      '2025/de4 view_a kết luận không điều kiện safeguards')
    exact14(!/Olympic|World Cup/i.test(
      stanceText14(2025, 'de32', 'largely_agree')
      + stanceText14(2025, 'de32', 'largely_disagree')),
      '2025/de32 ví dụ địa phương, không mega-event')
    const adv141 = stanceText14(2026, 'de141', 'advantages_outweigh')
    exact14(/advantages outweigh/i.test(adv141)
      && !/where essential access is protected|provided essential access/i
        .test(adv141), '2026/de141 outweigh vô điều kiện')
    exact14(!/Hai body/i.test(
      prompts14.get('2026/de45').stances.integrated.position
      + prompts14.get('2026/de58').stances.integrated.position),
      '2026/de45+de58 integrated position không meta')
    // Round-28 VI: reliably = ổn định (not đáng tin cậy).
    exact14(/không thể tiếp cận ổn định thông tin/.test(
      prompts14.get('2025/de40').stances.integrated.position),
      '2025/de40 integrated phủ định rõ')
    const alt91 = banks[2026].de91.stances.default.body2
      .editorial_2026_alternative.b2s2
    exact14(/Spreading jobs and services/i.test(alt91.en)
      && alt91.title === 'Lý do trực tiếp',
      '2026/de91 alt b2s2 là lý do, không lặp biện pháp')
    const v = (y, de, i) => prompts14.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact14(v(2025, 'de17', 10).vi === 'sự giám sát của công chúng'
      && v(2025, 'de65', 6).ipa_br === '/ˌwelˈbiːɪŋ/'
      && /lack of competence/.test(v(2025, 'de104', 12).example_en)
      && v(2026, 'de50', 1).pos === 'adjective phrase'
      // Round-31 tab2: severe accident -> serious accident
      // (standard collocation; severe goes with injury/pain).
      && v(2026, 'de50', 3).term === 'serious accident'
      && v(2026, 'de50', 3).ipa_br === '/ˈsɪəriəs ˈæksɪdənt/'
      && v(2026, 'de69', 4).pos === 'adjective phrase'
      && v(2026, 'de105', 10).vi === 'giả định nơi làm việc'
      && v(2026, 'de134', 8).ipa_br === '/ˈɪnfluənsə ˈædvətaɪzɪŋ/',
      'tab2 exact 12 hồi quy')
  }
  for (const [key, value] of Object.entries(counts14)) {
    if (value && key !== 'exactRound14') {
      fail(`round14 guard ${key}: ${value}`)
    }
  }
  console.log('round14 guards:', counts14)
}


/* ---------------- Round-15 guards (audit round 9) ---------------- */
{
  const academic15 = readJson('academic-v2.json')
  const prompts15 = new Map(academic15.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts15 = {
    tab2Attestation: 0, tab2ExampleMissingExactTerm: 0,
    guidedAssembly: 0, tab4NotFull: 0, exactRound15: 0,
  }
  // Tab2 attestation corpus-wide (round 23 definition):
  // in_sentence only when the exact term occurs at a word boundary
  // (possessive 's allowed) in an academic slot sentence learners
  // see. A substring inside an inflected form (outpace in
  // outpaces/outpacing, deliberate transmission in transmissions,
  // venue in venues) is expansion, as is prompt-only attestation.
  const exactTermIn = (term, text) => new RegExp(
    `(?<![A-Za-z’'])${term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`
    + `(?:[’']s)?(?![A-Za-z’'])`, 'i').test(text)
  let tab2InSentence = 0, tab2Expansion = 0
  for (const p of academic15.prompts) {
    const slotTexts = Object.values(p.stances)
      .flatMap(st => st.slots.map(s => s.en))
    for (const v of p.tab2_vocabulary) {
      const want = slotTexts.some(t => exactTermIn(v.term, t))
        ? 'in_sentence' : 'expansion'
      if (v.usage_kind !== want) counts15.tab2Attestation++
      if (want === 'in_sentence') tab2InSentence++
      else tab2Expansion++
      // Tab2 example must contain the exact term at a word
      // boundary, not merely a substring/inflection of it.
      if (!exactTermIn(v.term, v.example_en || '')) {
        counts15.tab2ExampleMissingExactTerm++
      }
    }
  }
  // 2603/637 after the round-23 EN sync: four terms lost exact
  // attestation when their slot sentences were rewritten, so they
  // correctly flipped in_sentence -> expansion (pre-sync 2607/633).
  // Round-24 EN sync flipped two more: 2601/639.  Round-26 EN
  // sync (86 overlay slots rewritten): 12 terms lost exact
  // attestation, 1 gained it, net 2590/650 (recomputed
  // word-boundary both ways in round26_sync; attestationWrong
  // guard below stays 0).  Round-30 sync (336 EN-changed
  // overlay slots, intro1 rewrites): 19 terms lost exact
  // attestation, 3 gained it, net 2574/666 (recomputed
  // word-boundary both ways in round23_sync via round30_sync;
  // attestationWrong guard below stays 0).  Round-31 overlay
  // tab2 edits (42 items, incl. de70 intensive care needs ->
  // round-the-clock care): net 2570/670, and the round31 sync
  // of 16 EN-changed slots flipped none (recomputed both ways
  // in round31_sync phase D).  Round-32: overlay tab2 net
  // 2567/673 pre-sync; sync of 218 EN-changed slots flipped
  // 4 terms to in_sentence and 3 to expansion (incl. the
  // integrator intro paraphrases), net 2568/672 (recomputed
  // both ways in round32_sync phase D).  Round-34 hand edits +
  // sync: 8 terms lost in_sentence (2026 de40 safety net /
  // occupational pension saving / basic needs / sustainable
  // system, de42 unverified records and de129 standardised
  // designs renamed by handoverlay, de87 undue prominence,
  // de99 first-hand reassurance), 1 gained it (2025 de83
  // amusing), net 2561/679 (recomputed both ways in
  // round34_sync phase D; attestationWrong guard stays 0).
  // Round-35 hand edits + sync (223 EN-changed slots): 26 terms
  // lost in_sentence, 4 gained it, net 2539/701 (recomputed both
  // ways in round35_sync phase D; attestationWrong stays 0).
  // Round-36: de76 terms renamed without article (international
  // language now exact in slot ENs) and de29 deliberate
  // transmission now exact in the integrated EN; 2 gained
  // in_sentence, none lost, net 2541/699 (round36_sync phase D).
  // Round-40 recount: de24 celebrity culture + de59
  // productivity gain lost in-sentence attestation on EN
  // rewrite, net 2540/700 (round40_sync phase D).
  // Round-41 recount: de41 engaging displays + historical
  // significance, de64 transcend, de83 purchasing criteria,
  // de37 barriers lost in-sentence on EN rewrite, net
  // 2535/705 (round41_sync phase D).
  // Round-42 recount: EN rewrites net -1 in-sentence,
  // 2534/706 (round42_sync phase D).
  if (tab2InSentence !== 2534 || tab2Expansion !== 706) {
    fail(`tab2 attestation counts ${tab2InSentence}/${tab2Expansion}, `
      + 'kỳ vọng 2534/706')
  }
  // Guided de1 intro1 assembly: pen/pencil/brush not split, only
  // the fronted PP movable.
  const de1 = prompts15.get('2026/de1')
  for (const st of Object.values(de1.stances)) {
    const t = st.tab3_sentence_structure
      .find(x => x.slot === 'intro1')
    const texts = (t.assembly?.chunks || []).map(c => c.text)
    if (!texts.includes('writing by hand with a pen, pencil or brush')
        || texts.some(x => /with a pen,$/.test(x))
        || JSON.stringify(t.assembly?.movable?.map(m => m.ids))
          !== '[["c1"]]') counts15.guidedAssembly++
  }
  // Telegraphic tab4 prompts + de24: chains are full slot
  // sentences, attribution and endings intact.
  const fullChains = st => {
    const by = {}
    for (const s of st.slots) (by[s.section] ||= []).push(s)
    const chains = []
    const join = (label, slots) => {
      if (slots?.length) chains.push(label + slots.map(s =>
        s.vi.replace(/\.$/, '')).join(' → ') + '.')
    }
    join('Mở bài: ', by.intro)
    join('Thân bài 1: ', by.body1)
    join('Thân bài 2: ', by.body2)
    join('Kết bài: ', by.conclusion)
    return chains
  }
  for (const de of ['de24', 'de99', 'de102', 'de111', 'de114',
    'de153', 'de155']) {
    for (const st of Object.values(
      prompts15.get(`2026/${de}`).stances)) {
      if (JSON.stringify(st.tab4_argument_chain)
          !== JSON.stringify(fullChains(st))) {
        counts15.tab4NotFull++
      }
    }
  }
  const stanceText15 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en)
      }
    }
    return parts.join(' ')
  }
  const exact15 = (cond, msg) => {
    if (!cond) { counts15.exactRound15++; fail(`round15 exact: ${msg}`) }
  }
  {
    exact15(!/digital (services|product|experience)|online booking/
      .test(stanceText15(2025, 'de19', 'agree')),
      '2025/de19 agree bằng chứng không hẹp digital')
    exact15(!/leaving its culture and environment intact|fails the standard/
      .test(stanceText15(2025, 'de35', 'completely_agree')),
      '2025/de35 completely không định nghĩa zero-impact')
    const vb44 = stanceText15(2025, 'de44', 'view_b_stronger')
    exact15(/does not depend on it/.test(vb44)
      && !/massive amounts of money|These benefits therefore/
        .test(vb44),
      '2025/de44 view_b tiêu chí phụ thuộc/thay thế, không tiền')
    exact15(!/tăng cả hai phía/.test(
      prompts15.get('2025/de46').stances.integrated.position),
      '2025/de46 integrated position không tăng cả hai phía')
    const lg56 = stanceText15(2025, 'de56', 'largely_agree')
      + stanceText15(2025, 'de56', 'largely_disagree')
      + prompts15.get('2025/de56').stances.largely_agree
        .tab4_argument_chain.join(' ')
      + prompts15.get('2025/de56').stances.largely_disagree
        .tab4_argument_chain.join(' ')
    exact15(!/\bSTEM\b|maximise|dành riêng ngân sách|sản xuất lương thực/
      .test(lg56),
      '2025/de56 largely không STEM/maximise/dành riêng/thêm lĩnh vực')
    const vb67 = stanceText15(2025, 'de67', 'view_b_stronger')
    exact15(/focus only on/.test(vb67)
      && !/basic protection/.test(vb67),
      '2025/de67 view_b chỉ certain species, không basic protection')
    exact15(!/permanently free/.test(
      stanceText15(2025, 'de70', 'largely_disagree')),
      '2025/de70 largely không strawman permanently')
    exact15(!/hoàn toàn không bị ảnh hưởng/.test(
      prompts15.get('2025/de83').stances.largely_agree
        .tab4_argument_chain.join(' ')
      + prompts15.get('2025/de83').stances.largely_disagree
        .tab4_argument_chain.join(' ')),
      '2025/de83 largely tab4 không absolute')
    exact15(!/memorise the definition of interest rates/.test(
      stanceText15(2025, 'de84', 'largely_agree')
      + stanceText15(2025, 'de84', 'largely_disagree')),
      '2025/de84 largely ví dụ khớp hai phản đối')
    const d27 = stanceText15(2026, 'de27', 'largely_agree')
      + stanceText15(2026, 'de27', 'completely_agree')
    exact15(/provide a sports hall and community rooms/.test(d27)
      && !/help extend the opening hours|when the benefits to residents/
        .test(d27),
      '2026/de27 provide sports+social, kết luận vô điều kiện')
    exact15(JSON.stringify(prompts15.get('2026/de27')
      .stances.completely_disagree.tab4_argument_chain)
      === JSON.stringify(fullChains(prompts15.get('2026/de27')
        .stances.completely_disagree)),
      '2026/de27 completely tab4 khớp slots')
    const cd11 = stanceText15(2026, 'de11', 'completely_disagree')
    exact15(/Automated feedback/.test(cd11)
      && !/course gives useful feedback|pause a lesson/.test(cd11),
      '2026/de11 completely body1 không khen online feedback')
    exact15(/across the whole network/.test(
      stanceText15(2026, 'de100', 'largely_agree'))
      && !/well-chosen overnight route/.test(
        stanceText15(2026, 'de100', 'largely_agree')),
      '2026/de100 largely toàn mạng lưới, không một tuyến đêm')
    exact15(/spend more on facilities for ordinary people/.test(
      stanceText15(2026, 'de104', 'view_b_stronger')),
      '2026/de104 view_b intro có phân bổ')
    exact15(/reasons for this trend and how it can be reversed/
      .test(prompts15.get('2026/de124').tab1_paraphrase
        .paraphrases[1].en),
      '2026/de124 paraphrase giữ why/how')
    exact15(!/outweigh the disadvantages where|advantages greater where|disadvantages greater where/
      .test(stanceText15(2026, 'de18', 'advantages_outweigh')
        + stanceText15(2026, 'de123', 'advantages_outweigh')
        + stanceText15(2026, 'de123', 'disadvantages_outweigh')),
      '2026/de18+de123 verdict outweigh vô điều kiện')
    exact15(!/Mental rộng hơn cognitive|trí tuệ và tâm lý/.test(
      JSON.stringify(prompts15.get('2026/de16').tab1_paraphrase)
      + stanceText15(2026, 'de16', 'largely_agree')
      + prompts15.get('2026/de16').stances.largely_disagree
        .position),
      '2026/de16 mental abilities là nhận thức')
    exact15(/repeated alerts amplify anxiety/.test(
      stanceText15(2026, 'de136', 'default')),
      '2026/de136 kết luận phát triển từ thân bài')
    const gn = de1.stances['guided-negative']
    const gnConcl = gn.slots.find(s => s.slot === 'conclusion')
    exact15(/mainly negative because/.test(gnConcl.en)
      && /chủ yếu tiêu cực vì/.test(gnConcl.vi)
      && /mainly negative because/.test(gnConcl.structure)
      && /mainly negative because/.test(handwriting.negative
        .conclusion.en),
      'guided-negative kết luận because/vì đồng bộ')
    const v = (y, de, i) => prompts15.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact15(prompts15.get('2026/de62').topic_pair_correction.vi
        === 'giáo dục miễn phí'
      && /sau thuế/.test(v(2026, 'de115', 2).near_synonym_conditions)
      && !/chỉ các nước\/vùng lân cận/.test(prompts15.get(
        '2026/de103').topic_pair_correction
        .near_synonym_conditions)
      && /phương tiện cá nhân vào trung tâm/.test(
        v(2026, 'de141', 1).vi)
      && v(2025, 'de114', 1).vi === 'yêu cầu và khối lượng học tập'
      && !/quá dài/.test(v(2026, 'de2', 10).example_vi)
      && /đội ngũ chuyên môn/.test(v(2026, 'de2', 8).example_vi)
      && /thực vật/.test(v(2025, 'de67', 1)
        .near_synonym_conditions),
      'tab2 semantic exact hồi quy')
    exact15(!/Một số người cho rằng sự phổ biến/.test(
      stanceText15(2025, 'de73', 'largely_agree')
      + prompts15.get('2025/de73').stances.largely_agree.slots
        .map(s => s.vi).join(' '))
      && !/for which transparent limits/.test(
        stanceText15(2025, 'de80', 'integrated'))
      && !/challenge lạm quyền/.test(prompts15.get('2026/de114')
        .stances.default.slots.map(s => s.idea).join(' ')),
      'tab3 exact/minor hồi quy')
    // Sample attestation flips named in audit round 9.
    const termKind = (y, de, sub) => prompts15.get(`${y}/${de}`)
      .tab2_vocabulary.find(x =>
        x.term.toLowerCase().includes(sub))?.usage_kind
    exact15(termKind(2025, 'de14', 'seasonal') === 'expansion'
      && termKind(2025, 'de17', 'sports facilities') === 'expansion'
      && termKind(2025, 'de67', 'wildlife') === 'expansion'
      && termKind(2026, 'de37', 'public health') === 'expansion'
      && termKind(2026, 'de120', 'deter') === 'expansion'
      && termKind(2025, 'de39', 'predictable') === 'in_sentence'
      && termKind(2025, 'de100', 'outpace') === 'expansion'
      && termKind(2026, 'de29', 'deliberate') === 'in_sentence'
      && termKind(2026, 'de54', 'outweigh') === 'in_sentence'
      && termKind(2026, 'de103', 'downstream') === 'in_sentence',
      'tab2 attestation mẫu hồi quy (outpace chỉ dạng biến đổi; deliberate transmission round36 đã exact trong câu)')
  }
  for (const [key, value] of Object.entries(counts15)) {
    if (value && key !== 'exactRound15') {
      fail(`round15 guard ${key}: ${value}`)
    }
  }
  console.log('round15 guards:', counts15)
}

/* ---------------- Round-16 guards (audit round 10) ---------------- */
{
  const academic16 = readJson('academic-v2.json')
  const prompts16 = new Map(academic16.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts16 = {
    tab2PosNp: 0, tab2AntonymNear: 0, tab2IpaInconsistent: 0,
    exactRound16: 0,
  }
  // POS: adverbial/adjective phrases must not be labelled noun
  // phrase (nothing more than, free of charge, inherently
  // damaging, comparative-than, in season, adverb+adjective).
  const ANTONYM_NEAR = new Map([
    ['guided online schooling', 'unaided internet access'],
    ['planned purchase', 'impulse buy'],
    ['passive attention', 'active learning'],
    ['paid recommendations', 'independent advice'],
    ['sustained frustration', 'temporary boredom'],
    ['social media algorithms', 'social networking platforms'],
  ])
  const ipaByTerm = new Map()
  const ipaByNear = new Map()
  const noteIpa = (map, term, ipa) => {
    const key = String(term || '').toLowerCase()
    if (!map.has(key)) map.set(key, new Set())
    map.get(key).add(ipa)
  }
  for (const p of academic16.prompts) {
    for (const v of p.tab2_vocabulary) {
      const t = v.term.toLowerCase()
      if (v.pos === 'noun phrase'
          && (t === 'nothing more than' || t === 'free of charge'
            || t === 'in season'
            || (/^[a-z]+ly (damaging|harmful|beneficial|advertised|difficult)$/
              .test(t))
            || (/\bthan\b/.test(t)
              && !/\b(influence|importance|priority|weight|demand|access|support|funding|attention|time|money|resources?|opportunities)\b/
                .test(t)))) counts16.tab2PosNp++
      if (ANTONYM_NEAR.get(t) === v.near_synonym.toLowerCase()) {
        counts16.tab2AntonymNear++
      }
      noteIpa(ipaByTerm, v.term, v.ipa_br)
    }
    const pair = p.topic_pair_correction
    if (pair) {
      noteIpa(ipaByTerm, pair.term, pair.ipa_br)
      noteIpa(ipaByNear, pair.near_synonym,
        pair.near_synonym_ipa_br)
    }
  }
  for (const set of [...ipaByTerm.values(), ...ipaByNear.values()]) {
    if (set.size > 1) counts16.tab2IpaInconsistent++
  }
  const stanceText16 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en)
      }
    }
    return parts.join(' ')
  }
  const stanceVi16 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.vi)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.vi)
      }
    }
    return parts.join(' ')
  }
  const exact16 = (cond, msg) => {
    if (!cond) { counts16.exactRound16++; fail(`round16 exact: ${msg}`) }
  }
  {
    const para = (y, de, i) => prompts16.get(`${y}/${de}`)
      .tab1_paraphrase.paraphrases[i].en
    exact16(!/fast food/i.test(para(2025, 'de98', 1))
      && /musicians, painters and writers/.test(para(2025, 'de98', 1))
      && /Advertisements may amuse or annoy some people/
        .test(para(2025, 'de83', 1))
      && /more than anything else/.test(para(2025, 'de65', 1))
      && /life is meaningless/.test(para(2025, 'de65', 1))
      && /little or no outdoor space/.test(para(2025, 'de110', 1)),
      'tab1 de98/de83/de65/de110 paraphrase đúng đề')
    const va50 = prompts16.get('2025/de50').stances.view_a_stronger
    const body1Vi = va50.slots.filter(s => s.section === 'body1')
      .map(s => s.vi.replace(/\.$/, '')).join(' → ')
    exact16(va50.tab4_argument_chain[1]
      === `Thân bài 1: ${body1Vi}.`,
      '2025/de50 view_a tab4 body1 khớp route primary')
    exact16(!/supervises them in person|quota|tone-based targets/
      .test(stanceText16(2025, 'de88', 'largely_disagree')
        + stanceText16(2025, 'de58', 'largely_agree')
        + stanceText16(2025, 'de58', 'largely_disagree')),
      '2025/de88 ví dụ không ngược, de58 largely không quota')
    exact16(/little or no outdoor space/
      .test(stanceText16(2025, 'de110', 'default'))
      && !/homes without outdoor space|having no garden can/
        .test(stanceText16(2025, 'de110', 'default')),
      '2025/de110 giữ little or no')
    const vb125 = prompts16.get('2026/de125')
      .stances.view_b_stronger.slots.find(s => s.slot === 'b2s1')
    exact16(/dịch vụ thiết thực/.test(vb125.vi)
      && !/y tế, lương hưu/.test(vb125.vi)
      && !/holds institutions to account/
        .test(stanceText16(2026, 'de147', 'default')
          + prompts16.get('2026/de147').stances.default.position),
      '2026/de125 VI khớp EN, de147 không holds institutions')
    exact16(/không nên làm giảm chính mức phạt/
      .test(stanceVi16(2025, 'de37', 'agree'))
      && !/quan trọng hơn một tiết học/
        .test(stanceVi16(2025, 'de82', 'view_a_stronger')
          + stanceVi16(2025, 'de82', 'view_b_stronger')
          + stanceVi16(2025, 'de82', 'integrated'))
      && /chăm con, nghỉ ngơi hay cam kết xã hội/
        .test(JSON.stringify(banks[2025].de111))
      && !/phần lớn quảng cáo được thiết kế/
        .test(stanceVi16(2026, 'de148', 'largely_agree'))
      && /được hỗ trợ đầy đủ/
        .test(stanceVi16(2026, 'de131', 'largely_agree'))
      && !/extensive|lengthy art course/
        .test(stanceText16(2026, 'de2', 'largely_agree')
          + stanceText16(2026, 'de2', 'largely_disagree')),
      'alt/minor de37/de82/de111/de148/de131/de2 hồi quy')
    const v = (y, de, i) => prompts16.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact16(v(2025, 'de44', 3).pos === 'adverb phrase'
      && v(2026, 'de38', 12).pos === 'adjective phrase'
      && v(2026, 'de45', 2).pos === 'adverb phrase'
      && /can harm sleep/.test(v(2026, 'de38', 1).example_en)
      && /Measures against preventable harms/
        .test(v(2026, 'de146', 6).example_en)
      && /must work with limited resources/
        .test(v(2025, 'de67', 1).example_en)
      && /mạch lạc qua nhiều đoạn/.test(v(2026, 'de92', 6).vi)
      && /chi tiêu công thường xuyên/
        .test(v(2026, 'de127', 6).example_vi)
      && v(2025, 'de5', 7).vi === 'mua chịu/trả sau'
      && v(2025, 'de18', 12).near_synonym
        === 'teacher-led online learning'
      && v(2026, 'de146', 12).ipa_br
        === '/ˌɒpəˈtjuːnəti ˈkɒst/',
      'tab2 POS/example/gloss/near/IPA exact hồi quy')
    const termKind16 = (y, de, sub) => prompts16.get(`${y}/${de}`)
      .tab2_vocabulary.find(x =>
        x.term.toLowerCase().includes(sub))?.usage_kind
    // Round-30: de5 intro1 rewritten ('widening array of
    // appliances'), so the term no longer occurs in a slot
    // sentence and correctly flips to expansion.
    exact16(termKind16(2025, 'de5', 'increasingly wide range')
        === 'expansion'
      && termKind16(2025, 'de24', 'improve their appearance')
        === 'expansion',
      'tab2 attestation de5 expansion (round30 intro), de24 expansion')
  }
  for (const [key, value] of Object.entries(counts16)) {
    if (value && key !== 'exactRound16') {
      fail(`round16 guard ${key}: ${value}`)
    }
  }
  console.log('round16 guards:', counts16)
}

/* ---------------- Round-17 guards (audit round 11) ---------------- */
{
  const academic17 = readJson('academic-v2.json')
  const prompts17 = new Map(academic17.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts17 = {
    tab2PosPhrase: 0, tab2PosSameTerm: 0, metaStructure: 0,
    truncatedLabel: 0, exactRound17: 0,
  }
  const posByTerm17 = new Map()
  for (const p of academic17.prompts) {
    for (const v of p.tab2_vocabulary) {
      const words = v.term.split(' ')
      const head = words[words.length - 1].toLowerCase()
      if (words.length > 1 && /^noun( \[|$)/.test(v.pos)
          && v.pos !== 'noun phrase'
          && v.pos !== 'noun phrase [pl.]') counts17.tab2PosPhrase++
      if (words.length > 1 && v.pos === 'adjective') {
        counts17.tab2PosPhrase++
      }
      if (words.length === 1
          && (v.pos === 'noun phrase' || v.pos === 'verb phrase')) {
        counts17.tab2PosPhrase++
      }
      if (v.pos === 'adverbial phrase') counts17.tab2PosPhrase++
      if (v.pos === 'noun phrase [pl.]'
          && /(ss|us|is|ness|status|crisis|analysis|loss|process)$/
            .test(head)) counts17.tab2PosPhrase++
      const key = v.term.toLowerCase()
      if (!posByTerm17.has(key)) posByTerm17.set(key, new Set())
      posByTerm17.get(key).add(v.pos)
    }
  }
  for (const [term, labels] of posByTerm17) {
    // Round-32: a parenthetical plural note ("noun [C] (plural:
    // species)") is the same countability label, not a conflict.
    const base = new Set([...labels].map(l =>
      l.replace(/\s*\([^)]*\)$/, '')))
    // Round-35: discipline [C] academic field (2025 de56) vs
    // [U] self-control (2026 de33/de57) are different senses,
    // each stated in its condition text, not a conflict.
    if (term !== 'safeguard' && term !== 'discipline'
        && base.size > 1
        && [...base].every(l => l.startsWith('noun'))) {
      counts17.tab2PosSameTerm++
    }
  }
  const stanceText17 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) {
        parts.push(r.en, r.vi, r.structure || '')
      }
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) {
          parts.push(r.en, r.vi, r.structure || '')
        }
      }
    }
    return parts.join(' ')
  }
  const allText17 = (year, de) => Object.keys(
    banks[year][de].stances)
    .map(sid => stanceText17(year, de, sid)).join(' ')
    + JSON.stringify(prompts17.get(`${year}/${de}`).stances)
  for (const de of ['de42', 'de73']) {
    if (/\[Cụ thể hóa\] chi tiết của nhánh vừa mở|argue that, \[/
        .test(allText17(2026, de))) counts17.metaStructure++
  }
  for (const de of ['de135', 'de118']) {
    const labels = Object.values(banks[2026][de].stances)
      .flatMap(s => Object.values(s.route_labels || {})
        .flatMap(sec => Object.values(sec))).join(' | ')
    if (/có thể dừng$|vào tầm đi bộ$|vỉa hè\/vườn chung$|qua cùng ghế$/
        .test(labels.replace(/ \| /g, '\n'))) {
      counts17.truncatedLabel++
    }
    if (labels.includes('có thể dừng |')
        || labels.includes('vào tầm đi bộ |')
        || labels.includes('vỉa hè/vườn chung |')
        || labels.includes('qua cùng ghế |')) {
      counts17.truncatedLabel++
    }
  }
  const exact17 = (cond, msg) => {
    if (!cond) { counts17.exactRound17++; fail(`round17 exact: ${msg}`) }
  }
  {
    exact17(!/as public viewing venues|as viewing venues/
        .test(stanceText17(2025, 'de105', 'agree'))
      && /will no longer be needed/.test(
        stanceText17(2025, 'de105', 'agree'))
      && !/perceived lack of aptitude|find it especially difficult/
        .test(allText17(2025, 'de60'))
      && /natural ability for languages/.test(
        stanceText17(2025, 'de60', 'disagree'))
      && !/luận điểm khả năng, không phải cơ hội|nurture creative potential|access to creative opportunities/
        .test(allText17(2025, 'de42'))
      && /only government action can solve/.test(
        stanceText17(2025, 'de77', 'largely_agree'))
      && !/only governments have the authority|intervention is indispensable/
        .test(stanceText17(2025, 'de77', 'largely_agree'))
      && !/unable to harm the public outside prison/
        .test(allText17(2025, 'de22'))
      && !/normal conditions|normal supply conditions|normal household/
        .test(stanceText17(2025, 'de80', 'view_a_stronger'))
      && !/planned period without work|planned break|indefinite unemployment is not/
        .test(stanceText17(2025, 'de61', 'largely_agree'))
      // Round-38 de64 integrated rewritten as two funds:
      // protected domestic share + separate cross-border
      // emergency fund (no longer one-criterion ranking).
      && /protected share/.test(stanceText17(2025, 'de64', 'integrated'))
      && /separate emergency fund/.test(
        stanceText17(2025, 'de64', 'integrated'))
      && !/one criterion/.test(
        stanceText17(2025, 'de64', 'integrated')),
      '2025 stance de105/de60/de42/de77/de22/de80/de61/de64')
    const intro47 = Object.values(banks[2025].de47.stances)
      .map(s => s.intro.intro1.en + s.intro.intro2.en).join(' ')
    // Round-40 de47 view A intro verdict: lasting advantages
    // outweigh even substantial costs (unconditional; the
    // realistic-budget condition is integrated only).
    exact17(!/\bmajor\b/.test(intro47)
      && /advantages outweigh even substantial costs/.test(intro47)
      && /negative effects/.test(intro47)
      // Round-37 hand2025 restores recycling AND waste
      // avoidance in view_b intro2 (was 'taught this').
      && /should be taught recycling and waste avoidance at home/.test(
        stanceText17(2025, 'de82', 'view_b_stronger'))
      && !/families have greater influence/.test(
        stanceText17(2025, 'de82', 'view_b_stronger'))
      // Round-42 de82 view_a: broad-but-not-universal reach
      // (every-child/equal-terms overclaim removed, caveat
      // implementation/access kept).
      && /organised lessons can reach pupils/.test(
        stanceText17(2025, 'de82', 'view_a_stronger'))
      && !/on equal terms|only schools can/.test(
        stanceText17(2025, 'de82', 'view_a_stronger'))
      && !/\[view B/.test(allText17(2025, 'de82'))
      && /becoming increasingly common in everyday life/.test(
        stanceText17(2025, 'de51', 'default')),
      '2025 stance de47/de82/de51')
    exact17(!/simply for their tone|simply because their tone/
        .test(allText17(2025, 'de58'))
      && !/A common argument is that films/.test(allText17(2025, 'de59'))
      && !/will largely disappear/.test(allText17(2025, 'de88'))
      && /between students and teachers will disappear by 2050/
        .test(stanceText17(2025, 'de88', 'largely_agree'))
      && /online shopping becoming increasingly popular while many local shops close/
        .test(stanceText17(2025, 'de92', 'default'))
      && !/each of which is developed below/.test(allText17(2025, 'de28')),
      '2025 minors de58/de59/de88/de92/de28')
    const para87 = prompts17.get('2026/de87')
      .tab1_paraphrase.paraphrases.map(t => t.en).join(' ')
    exact17(!/Heavy use of portable games can be harmful/
        .test(stanceText17(2026, 'de38', 'largely_agree'))
      && !/teacher is better for complex or safety-critical/
        .test(allText17(2026, 'de75'))
      && !/\blaw\b|legal limits|new laws/.test(para87)
      && !/limited by law|limited by new laws|legal limits on crime reporting/
        .test(allText17(2026, 'de87')),
      '2026 de38 heavy-use, de75 teacher, de87 law-added')
    const para13 = prompts17.get('2026/de13')
      .tab1_paraphrase.paraphrases.map(t => t.en).join(' ')
    // Round-30 intro1: 'Cycling ... has become less common'.
    exact17(/Cycling as a means of getting around has become less common/.test(allText17(2026, 'de124'))
      && /waste of time and money/.test(
        stanceText17(2026, 'de53', 'largely_agree'))
      && !/routinely funding large artworks|should normally rely/
        .test(stanceText17(2026, 'de155', 'largely_disagree'))
      && !/state has both the power and the duty/.test(
        banks[2026].de37.stances.view_b_stronger.intro.intro2.en
        + banks[2026].de37.stances.view_b_stronger.conclusion.conclusion.en)
      && !/heavy digital communication can weaken|heavy reliance on short messages/
        .test(stanceText17(2026, 'de92', 'largely_agree'))
      && !/country-of-origin/.test(allText17(2026, 'de20'))
      && !/sometimes argued/.test(allText17(2026, 'de78'))
      && /personal and private information/.test(para13)
      && /everyday/.test(para13),
      '2026 minors de124/de53/de155/de37/de92/de20/de78/de13')
    const v = (y, de, i) => prompts17.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact17(v(2025, 'de11', 9).vi === 'tính chủ động cá nhân'
      && /đòi hỏi nhiều thời gian/.test(v(2025, 'de21', 11).vi)
      && v(2026, 'de28', 5).near_synonym === 'portable knowledge'
      && /áp dụng được ở bối cảnh khác/.test(v(2026, 'de28', 5).vi)
      && /phù hợp với nhiệm vụ/.test(v(2026, 'de75', 3).example_vi)
      && /gây hại cho người tiêu dùng/.test(v(2026, 'de95', 3).example_vi)
      && /dự đoán trước/.test(v(2026, 'de61', 10).vi)
      && /nhu cầu địa phương chưa được đáp ứng/
        .test(v(2026, 'de142', 4).vi)
      && /rác thải thông thường/.test(v(2026, 'de68', 5).vi) // round-35 gloss
      && !/sáng kiến cá nhân|khắt khe|chuyển đổi được|đón trước|tội phạm mạng cho phép/
        .test(JSON.stringify([
          v(2025, 'de11', 9), v(2025, 'de21', 11),
          v(2026, 'de28', 5), v(2026, 'de61', 10),
          v(2025, 'de46', 3)])),
      'tab2 de11/de21/de28/de75/de95 + minors gloss')
    exact17(/greater than the advantages if everyone owned/
        .test(stanceText17(2026, 'de154', 'disadvantages_outweigh'))
      && /greater than the disadvantages if everyone owned/
        .test(stanceText17(2026, 'de154', 'advantages_outweigh'))
      && !/consider the (dis)?advantages if everyone owned[^.]*greater\./
        .test(allText17(2026, 'de154'))
      && /main benefit of international cooperation/
        .test(allText17(2026, 'de103'))
      && /main interest of international cooperation/
        .test(allText17(2026, 'de103'))
      && !/most important benefit|more important benefit|main practical interest|central benefit/
        .test(allText17(2026, 'de103'))
      && /tutor's feedback on submitted work/
        .test(allText17(2026, 'de97')),
      'tab3 de154/de103, alt de97 feedback')
  }
  for (const [key, value] of Object.entries(counts17)) {
    if (value && key !== 'exactRound17') {
      fail(`round17 guard ${key}: ${value}`)
    }
  }
  console.log('round17 guards:', counts17)
}

/* ---------------- Round-18 guards (audit round 12) ---------------- */
{
  const academic18 = readJson('academic-v2.json')
  const prompts18 = new Map(academic18.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts18 = {
    tab4Meta: 0, tab4NotActual: 0, thesisAppend: 0,
    slotOrder: 0, exactRound18: 0,
  }
  for (const p of academic18.prompts) {
    for (const t of p.tab1_paraphrase.paraphrases) {
      if (/this essay/i.test(t.en)) counts18.thesisAppend++
    }
    for (const st of Object.values(p.stances)) {
      const bySec = {}
      for (const s of st.slots) (bySec[s.section] ||= []).push(s)
      const want = []
      if (bySec.intro) want.push('Mở bài: ' + bySec.intro
        .map(s => s.vi.replace(/\.$/, '')).join(' → ') + '.')
      for (const [i, sec] of [[1, 'body1'], [2, 'body2']]) {
        if (bySec[sec]) want.push(`Thân bài ${i}: ` + bySec[sec]
          .map(s => s.vi.replace(/\.$/, '')).join(' → ') + '.')
      }
      if (bySec.conclusion) want.push('Kết bài: ' + bySec.conclusion
        .map(s => s.vi.replace(/\.$/, '')).join(' → ') + '.')
      if (JSON.stringify(st.tab4_argument_chain)
          !== JSON.stringify(want)) counts18.tab4NotActual++
      if (st.tab4_argument_chain.some(c =>
        /^Kết bài khép|quan điểm [AB] mạnh hơn:|tích hợp hai phía:|diễn đạt lại không/.test(c))) {
        counts18.tab4Meta++
      }
      const marks = st.slots.map(s => `${s.section}:${s.mark}`)
      const sorted = [...st.slots].sort((a, b) =>
        ['intro', 'body1', 'body2', 'conclusion'].indexOf(a.section)
        - ['intro', 'body1', 'body2', 'conclusion'].indexOf(b.section)
        || a.mark.localeCompare(b.mark))
        .map(s => `${s.section}:${s.mark}`)
      if (JSON.stringify(marks) !== JSON.stringify(sorted)) {
        counts18.slotOrder++
      }
    }
  }
  for (const year of [2025, 2026]) {
    for (const p of Object.values(banks[year])) {
      for (const s of Object.values(p.stances)) {
        for (const sec of ['body1', 'body2']) {
          for (const slots of Object.values(s[sec] || {})) {
            const marks = Object.values(slots).map(r => r.mark)
            if (JSON.stringify(marks)
                === JSON.stringify(['S1', 'S2', 'S3', 'S5', 'S4'])) {
              counts18.slotOrder++
            }
          }
        }
      }
    }
  }
  const stanceText18 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) {
        parts.push(r.en, r.vi, r.idea || '')
      }
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) {
          parts.push(r.en, r.vi, r.idea || '')
        }
      }
    }
    parts.push(JSON.stringify(s.route_labels || {}))
    return parts.join(' ')
  }
  const allText18 = (year, de) => Object.keys(
    banks[year][de].stances)
    .map(sid => stanceText18(year, de, sid)).join(' ')
    + JSON.stringify(prompts18.get(`${year}/${de}`))
  const exact18 = (cond, msg) => {
    if (!cond) { counts18.exactRound18++; fail(`round18 exact: ${msg}`) }
  }
  {
    const de18body1 = Object.values(
      banks[2025].de18.stances.completely_disagree.body1)
      .flatMap(slots => Object.values(slots).map(r => r.en)).join(' ')
    exact18(!/work at their own pace and spend more time|make strong academic progress|build a project demonstrating|connect children in remote areas with specialist/.test(de18body1)
      && /not equal schooling/.test(de18body1)
      && !/chịu trách nhiệm chính trong việc duy trì sức khỏe/.test(allText18(2025, 'de48'))
      && !/bear chính|chính responsibility/.test(allText18(2025, 'de48'))
      && /essential living costs can still be met/.test(stanceText18(2025, 'de61', 'largely_agree'))
      && !/planned break|khoảng nghỉ có kế hoạch|thời gian không đi làm đã chuẩn bị/.test(stanceText18(2025, 'de61', 'largely_agree'))
      && !/sponsor/i.test(Object.keys(banks[2025].de32.stances)
        .map(sid => stanceText18(2025, 'de32', sid)).join(' ')),
      '2025 de18/de48/de61/de32')
    const t66 = prompts18.get('2026/de66').tab1_paraphrase
    const t110 = prompts18.get('2026/de110').tab1_paraphrase
    const t118 = prompts18.get('2026/de118').tab1_paraphrase
    exact18(/phía mình bảo vệ trình bày sau/.test(t66.analysis.join(' '))
      && !/phải khớp thứ tự hai quan điểm/.test(t66.analysis.join(' '))
      && /chủ yếu tích cực hay chủ yếu tiêu cực/.test(t110.pitfalls.join(' '))
      && !/Che mất lập trường tích cực/.test(t110.pitfalls.join(' '))
      && !/mảnh rời|giữ trọn cụm/.test(t118.pitfalls.join(' '))
      && prompts18.get('2026/de141').stances.advantages_outweigh.label
        === 'Lợi ích lớn hơn bất lợi'
      && /rather remain unemployed/.test(stanceText18(2026, 'de46', 'largely_agree'))
      && !/planned break|temporary period without work|brief pause|budgeted period/.test(stanceText18(2026, 'de46', 'largely_agree')),
      '2026 de66/de110/de118/de141/de46')
    exact18(/I largely disagree that it is the best way/.test(stanceText18(2026, 'de117', 'largely_disagree'))
      && /I largely disagree that most government funding/.test(stanceText18(2026, 'de56', 'largely_disagree'))
      && /I completely disagree that most government funding/.test(stanceText18(2026, 'de56', 'completely_disagree'))
      && !/larger share|chi phí lab/.test(JSON.stringify(Object.values(prompts18.get('2025/de112').stances).map(s => s.position)))
      && /Theo một ý kiến/.test(prompts18.get('2026/de15').tab1_paraphrase.paraphrases[0].vi),
      'minors extent/de112/de15')
    const v18 = (y, de, i) => prompts18.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact18(v18(2026, 'de145', 7).near_synonym === 'the cost of housing'
      && /reduce housing costs thành reduce the cost of housing/.test(v18(2026, 'de145', 7).near_synonym_conditions)
      && /Không thay trực tiếp/.test(v18(2025, 'de113', 2).near_synonym_conditions)
      && !/Health promotion matters most|Health promotion prevents/.test(allText18(2025, 'de113'))
      // Round-32 tab2 minor: de65 self-esteem gloss is
      // "lòng tự trọng", explicitly distinguished from
      // self-confidence (ability) in the condition text.
      && v18(2025, 'de65', 5).vi === 'lòng tự trọng'
      && /Self-confidence là tự tin vào khả năng; self-esteem là lòng tự trọng, cảm nhận về giá trị của bản thân/.test(v18(2025, 'de65', 5).near_synonym_conditions)
      && !/rɪˈkʌrɪŋ/.test(JSON.stringify(academic18.prompts.flatMap(p => p.tab2_vocabulary)))
      && /crowd out time for play/.test(v18(2026, 'de33', 11).example_en)
      && /Changes in dietary habits are raising/.test(v18(2025, 'de115', 4).example_en),
      'tab2 de145/de113/minors')
    exact18(/cannot be recycled locally/.test(allText18(2025, 'de6'))
      && /recycling infrastructure is still needed/.test(allText18(2025, 'de6'))
      && /harmful peer influence can fill the gap/.test(allText18(2025, 'de29'))
      && /poaching and overfishing continue/.test(allText18(2025, 'de31'))
      && /Interviews in general, not only structured ones/.test(stanceText18(2025, 'de104', 'completely_disagree'))
      && !/dangerous individuals/.test(allText18(2026, 'de151'))
      && /outside that classroom format/.test(stanceText18(2025, 'de88', 'largely_agree'))
      && /wider distribution and targeted advertising/.test(allText18(2025, 'de76'))
      && !/overseas training programme/.test(allText18(2026, 'de76')),
      'alt de6/de29/de31/de104/de151/de88/de76')
    const de60asm = Object.values(prompts18.get('2025/de60').stances)
      .flatMap(s => s.tab3_sentence_structure)
      .filter(t => t.example_en.startsWith('Time freed'))
    exact18(/Whether art classes such as painting and drawing should be compulsory/.test(allText18(2026, 'de2'))
      && de60asm.length > 0
      && de60asm.every(t => t.assembly.chunks[0].text
        === 'Time freed from a subject a pupil finds demoralising')
      && !/future current needs/.test(allText18(2025, 'de113'))
      && /future treatment needs/.test(allText18(2025, 'de113')),
      'tab3 de2/de60/de113')
  }
  for (const [key, value] of Object.entries(counts18)) {
    if (value && key !== 'exactRound18') {
      fail(`round18 guard ${key}: ${value}`)
    }
  }
  console.log('round18 guards:', counts18)
}


/* ---------------- Round-19 guards (audit round 13) ---------------- */
{
  const academic19 = readJson('academic-v2.json')
  const prompts19 = new Map(academic19.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts19 = {
    truncatedCue: 0, truncatedIdea: 0, exactRound19: 0,
  }
  const FUNC_END19 = new Set(('whose the a an of to for with without '
    + 'and or but than as in on at by from into over under that which '
    + 'who whom when where while because although if so such more most '
    + 'less very not no their its his her our your my this these those '
    + 'is are was were be been being can could may might should would '
    + 'will do does did have has had both either neither').split(' '))
  const KEEP_END19 = new Set(['paying for', 'depend on', 'needs to have',
    'matter more', 'sleep less', 'share less', 'receive less',
    'flown in', 'opportunities to move on'])
  const checkCueIdea19 = (en, vi, idea, words) => {
    for (const cue of words || []) {
      // Numerals are tokens too: "schooling until 18" ends in
      // its complement 18, not in the preposition "until"
      // (round-32 integrator; de97 primary cues).
      const toks = String(cue).toLowerCase()
        .match(/[a-z][a-z'-]*|\d+(?:\.\d+)?/g) || []
      if (!toks.length || !FUNC_END19.has(toks[toks.length - 1])) continue
      if (KEEP_END19.has(String(cue).toLowerCase())) continue
      const idx = String(en).toLowerCase()
        .indexOf(String(cue).toLowerCase())
      if (idx >= 0 && /^\s+[A-Za-z]/.test(
        String(en).slice(idx + String(cue).length))) {
        counts19.truncatedCue++
      }
    }
    const ideaText = String(idea || '').trim()
    const core = ideaText.includes(': ')
      && ideaText.split(': ')[0].length < 40
      ? ideaText.split(': ').slice(1).join(': ') : ideaText
    const norm19 = t => String(t || '').trim().toLowerCase()
      .replace(/\s+/g, ' ').replace(/\.$/, '')
    const c = norm19(core), v = norm19(vi)
    if (v.startsWith(c) && c.length < v.length
        && !/^[,;:.]/.test(v.slice(c.length))) {
      counts19.truncatedIdea++
    }
    if (/không gì hơn là$/.test(ideaText)) counts19.truncatedIdea++
  }
  for (const year of [2025, 2026]) {
    for (const topic of Object.values(banks[year])) {
      for (const st of Object.values(topic.stances)) {
        for (const sec of ['intro', 'conclusion']) {
          for (const r of Object.values(st[sec] || {})) {
            checkCueIdea19(r.en, r.vi, r.idea, r.words)
          }
        }
        for (const sec of ['body1', 'body2']) {
          for (const slots of Object.values(st[sec] || {})) {
            for (const r of Object.values(slots)) {
              checkCueIdea19(r.en, r.vi, r.idea, r.words)
            }
          }
        }
      }
    }
  }
  for (const p of academic19.prompts) {
    for (const st of Object.values(p.stances)) {
      for (const slot of st.slots) {
        checkCueIdea19(slot.en, slot.vi, slot.idea, slot.words)
      }
    }
  }
  const stanceText19 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) {
        parts.push(r.en, r.vi, r.idea || '')
      }
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) {
          parts.push(r.en, r.vi, r.idea || '')
        }
      }
    }
    parts.push(JSON.stringify(s.route_labels || {}))
    return parts.join(' ')
  }
  const allText19 = (year, de) => Object.keys(
    banks[year][de].stances)
    .map(sid => stanceText19(year, de, sid)).join(' ')
    + JSON.stringify(prompts19.get(`${year}/${de}`))
  const exact19 = (cond, msg) => {
    if (!cond) { counts19.exactRound19++; fail(`round19 exact: ${msg}`) }
  }
  {
    exact19(/Supporters of more positive coverage argue/
        .test(stanceText19(2025, 'de58', 'largely_disagree'))
      && !/should therefore report more positive/
        .test(stanceText19(2025, 'de58', 'largely_disagree'))
      // Round-38 de64 two-fund integration supersedes the
      // round-19 severity-alone ranking.
      && /protected domestic share/.test(stanceText19(2025, 'de64', 'integrated'))
      && /cross-border fund allocated by severity/
        .test(stanceText19(2025, 'de64', 'integrated'))
      && !/severity and urgency alone/.test(allText19(2025, 'de64'))
      && !/state has both the power and the duty to protect public health|tend to achieve better long-term outcomes/
        .test(allText19(2025, 'de48'))
      // Round-35 de48 differentiation: view A responsibility
      // lies mainly with individuals; view B + integrated keep
      // governments ensure citizens have access (7 mentions).
      && /responsibility lies mainly with individuals/
        .test(stanceText19(2025, 'de48', 'view_a_stronger'))
      && (allText19(2025, 'de48')
        .match(/ensure that citizens have access/g) || []).length >= 7
      && /largely disagree both/.test(stanceText19(2025, 'de93', 'largely_disagree'))
      && /completely disagree both/.test(stanceText19(2025, 'de93', 'completely_disagree'))
      && !/can be justified/.test(stanceText19(2025, 'de93', 'completely_disagree')),
      '2025 de58/de64/de48/de93')
    exact19(!/major (sporting events|events|sport)\b|Olympics or World Cup|Olympics hay World Cup/
        .test(allText19(2025, 'de47'))
      // Round-30 tab1 rewrites keep both tasks: de25 why +
      // positive/negative, de100 causes + remedies, de109 too
      // little time and care from family and friends.
      // Round-32 integrator Tab1 rewrite (intro1 took the old
      // paraphrase text): both tasks kept in the new wording.
      && /why this is occurring and whether it is positive or negative need examination/
        .test(prompts19.get('2025/de25').tab1_paraphrase.paraphrases[0].en)
      && /its causes and possible remedies need to be identified/
        .test(prompts19.get('2025/de100').tab1_paraphrase.paraphrases[0].en)
      && /receive too little time and care from family and friends/
        .test(prompts19.get('2025/de109').tab1_paraphrase.paraphrases[1].en)
      && !/professional caregivers/.test(allText19(2025, 'de109'))
      && /Preventing illness by promoting a healthy lifestyle is a more important use of public money/
        .test(prompts19.get('2025/de113').tab1_paraphrase.paraphrases[1].en)
      && !/general funding preference for lifestyle|must first meet that present need before funding/
        .test(allText19(2025, 'de113')),
      '2025 de47/de25/de100/de109/de113')
    exact19(/largely negative development/.test(allText19(2025, 'de92'))
      && /I disagree that younger leaders/.test(stanceText19(2025, 'de19', 'disagree'))
      && /why this is happening and what solutions/.test(
        prompts19.get('2025/de31').tab1_paraphrase.paraphrases[0].en)
      && /I largely disagree that films and recordings are generally better/
        .test(stanceText19(2025, 'de59', 'largely_disagree'))
      && /I completely agree that films and video recordings are better/
        .test(stanceText19(2025, 'de59', 'completely_agree'))
      && /greater influence on their behaviour/
        .test(stanceText19(2025, 'de63', 'view_b_stronger')),
      '2025 minors extent/de92/de19/de31/de59/de63')
    exact19((allText19(2026, 'de38')
        .match(/entertainment such as electronic games on handheld devices harms/g) || []).length >= 5
      && !/every child, without exception|only schools reliably combine/
        .test(allText19(2026, 'de11'))
      && /signs of neglect, distress or unsafe circumstances/
        .test(stanceText19(2026, 'de11', 'completely_disagree'))
      && !/disadvantages can outweigh|mobile communication technology|does more harm than good/
        .test(allText19(2026, 'de97'))
      && /weighed against the advantage/.test(allText19(2026, 'de97'))
      && /smartphones, tablets and other mobile devices/.test(
        prompts19.get('2026/de97').tab1_paraphrase.paraphrases[1].en)
      && !/can outweigh the harm|can outweigh the loss|can harm families/
        .test(allText19(2026, 'de98'))
      && !/can impose/.test(stanceText19(2026, 'de21', 'negative'))
      && /must take immediate action to ensure all nations reduce consumption of fossil fuels such as gas and oil/
        .test(stanceText19(2026, 'de65', 'largely_agree')),
      '2026 de38/de11/de97/de98/de21/de65')
    // Round-30: de6 'provide free basic housing' (free kept),
    // de52 tab1 P0 'balance of benefits and drawbacks' keeps
    // the outweigh task (P1 keeps the whether form).
    exact19(/I completely agree that governments should provide free basic housing/
        .test(stanceText19(2026, 'de6', 'completely_agree'))
      && prompts19.get('2026/de46').stances.largely_agree.label
        === 'Phần lớn đồng ý: nhiều người thà thất nghiệp còn hơn việc gây hại kéo dài'
      && /balance of benefits and drawbacks need to be examined/.test(
        prompts19.get('2026/de52').tab1_paraphrase.paraphrases[0].en)
      && !/short course|khóa ngắn/.test(allText19(2026, 'de61'))
      && !/potentially positive|mainly negative unless/.test(allText19(2026, 'de122'))
      && /large public artworks such as sculptures deserve government funding/.test(
        prompts19.get('2026/de155').tab1_paraphrase.paraphrases[1].en)
      && !/excessive television viewing matters more/.test(allText19(2026, 'de84'))
      && !/where the verified cost|when comparative needs assessments|Some argue that most government education funding/
        .test(allText19(2026, 'de56'))
      && !/regarded as a positive quality|seen as a virtue/.test(allText19(2026, 'de89')),
      '2026 minors de6/de46/de52/de61/de122/de155/de84/de56/de89')
    const v19 = (y, de, i) => prompts19.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact19(/Không thay trực tiếp/.test(v19(2026, 'de34', 2).near_synonym_conditions)
      && /is\/includes phải đổi thành are\/include/.test(
        prompts19.get('2026/de34').topic_pair_correction.near_synonym_conditions)
      && v19(2026, 'de5', 2).pos === 'noun phrase [U]'
      && /cùng làm việc chung/.test(v19(2026, 'de5', 2).near_synonym_conditions)
      // Round-37 C8 supersedes the old de50 condition: the
      // digital/electronic distinction was overstated.
      && /thay thế được trong phần lớn/.test(v19(2025, 'de50', 3).near_synonym_conditions)
      && /Không thay trực tiếp/.test(v19(2026, 'de67', 10).near_synonym_conditions)
      && /Không thay trực tiếp/.test(v19(2025, 'de97', 1).near_synonym_conditions)
      && /không tự nó có nghĩa là học toàn thời gian/.test(v19(2026, 'de51', 2).near_synonym_conditions) // round-35 condition
      && /as well as providing formal education/.test(v19(2026, 'de90', 1).example_en)
      && /global body gợi/.test(v19(2025, 'de57', 2).near_synonym_conditions)
      // Round-31 tab2 example rewrite drops the stray "same".
      && /above a fixed upper limit/.test(v19(2026, 'de144', 12).example_en)
      && /Không thay trực tiếp ở vị trí danh từ/.test(v19(2026, 'de85', 1).near_synonym_conditions)
      && /Không thay trực tiếp/.test(v19(2025, 'de108', 11).near_synonym_conditions),
      'tab2 de34/de5/de50/minors')
    exact19(!Object.values(prompts19.get('2026/de29').stances)
        .some(st => st.slots.some(s =>
          /cân trọng lượng|hàm ý meta/.test(s.structure)
          && ['b1s4', 'b2s4'].includes(s.slot)))
      && /thẩm quyền chấp nhận rủi ro/.test(allText19(2026, 'de29'))
      && /promotional fees finance competitions and athlete development and bring sport/
        .test(allText19(2025, 'de32'))
      && !/and brings sport/.test(allText19(2025, 'de32')),
      'alt de29/de32')
  }
  for (const [key, value] of Object.entries(counts19)) {
    if (value) fail(`round19 guard ${key}: ${value}`)
  }
  console.log('round19 guards:', counts19)
}

/* ---------------- Round-20 guards (audit round 14) ---------------- */
{
  const academic20 = readJson('academic-v2.json')
  const prompts20 = new Map(academic20.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts20 = { metaStructure: 0, bareNounPos: 0, exactRound20: 0 }
  const META20 = ['luận điểm chính của đoạn',
    'lý do trực tiếp của luận điểm',
    'hệ quả trực tiếp của cơ chế đã nêu',
    'cơ chế vận hành của luận điểm', 'chi tiết cụ thể hóa ý chung',
    'trường hợp cụ thể minh họa luận điểm',
    'phạm vi và lượng từ của đề giữ nguyên',
    'tổng hợp hai thân bài + lập trường giữ nguyên mức độ',
    'lập trường + mức độ', 'lý do bổ sung độc lập']
  const scanFrame20 = text => {
    for (const lab of String(text || '').matchAll(/\[([^\]]+)\]/g)) {
      if (META20.includes(lab[1])) counts20.metaStructure++
    }
  }
  const stanceText20 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) {
        parts.push(r.en, r.vi); scanFrame20(r.structure)
      }
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) {
          parts.push(r.en, r.vi); scanFrame20(r.structure)
        }
      }
    }
    return parts.join(' ')
  }
  const allText20 = (year, de) => Object.keys(
    banks[year][de].stances)
    .map(sid => stanceText20(year, de, sid)).join(' ')
  for (const p of academic20.prompts) {
    for (const v of p.tab2_vocabulary) {
      if (v.pos === 'noun') counts20.bareNounPos++
    }
    for (const st of Object.values(p.stances)) {
      for (const slot of st.slots) scanFrame20(slot.structure)
      for (const t of st.tab3_sentence_structure) scanFrame20(t.formula)
    }
  }
  const exact20 = (cond, msg) => {
    if (!cond) { counts20.exactRound20++; fail(`round20 exact: ${msg}`) }
  }
  const tab1en20 = (y, de, i) => prompts20.get(`${y}/${de}`)
    .tab1_paraphrase.paraphrases[i].en
  {
    // 2025 twelve
    exact20(/make a visit itself enjoyable/
        .test(stanceText20(2025, 'de41', 'view_a_stronger'))
      && !/make learning more enjoyable/
        .test(stanceText20(2025, 'de41', 'view_a_stronger'))
      // Round-31 de76 P0 near-verbatim rewrite keeps both
      // tasks: tactics + which works best.
      && /those tactics and the question of which works best need to be examined/.test(tab1en20(2025, 'de76', 0))
      && /which of these methods is the most effective/
        .test(tab1en20(2025, 'de76', 1))
      // Round-30 de85 P0 keeps both tasks without the question
      // form: disadvantages + possible government help.
      && /their disadvantages and possible government help need to be examined/.test(tab1en20(2025, 'de85', 0))
      && /how can governments help/.test(tab1en20(2025, 'de85', 1))
      && /skills/.test(tab1en20(2025, 'de3', 0))
      && /skills and vocational training/.test(tab1en20(2025, 'de3', 1)),
      '2025 de41 alt enjoyable, de76/de85 tab1 questions, de3 skills')
    // Round-30 intro1 rewrites: de5 'widening array of
    // appliances', de11 'keep everything they earn and pay no
    // tax' (zero-tax proposition kept, attribution kept).
    exact20(/purchasing a growing variety of items for the home/
        .test(tab1en20(2025, 'de5', 0))
      // Round-34 hand intro1 rewrite keeps the widening-range
      // proposition in its own wording.
      && /buying a wider and wider range of goods for the home/
        .test(allText20(2025, 'de5'))
      && !/domestic appliances, from televisions/
        .test(allText20(2025, 'de5'))
      && /Some argue that people should keep everything they earn and pay no tax/
        .test(stanceText20(2025, 'de11', 'disagree'))
      && !/low taxes on high earners/.test(allText20(2025, 'de11'))
      && /advertising revenue/.test(allText20(2025, 'de51'))
      && !/\buplifting\b/.test(allText20(2025, 'de58'))
      && /space, airtime and/.test(allText20(2025, 'de58')),
      '2025 de5 household goods, de11 zero tax, de51 revenue, de58')
    exact20(!/dẫn dắt|người dạy giá trị môi trường chính/
        .test(allText20(2025, 'de82'))
      && /không thể đáp ứng/.test(stanceText20(2025, 'de93', 'largely_agree'))
      && !/safe and lawful/
        .test(stanceText20(2025, 'de61', 'completely_disagree'))
      && /completely disagree/.test(
        stanceText20(2025, 'de61', 'completely_disagree').toLowerCase())
      && /all lawbreakers/.test(allText20(2025, 'de22'))
      && /better alternatives to prison/.test(allText20(2025, 'de22')),
      '2025 de82 vi lead, de93 vi, de61 completely, de22 all/better')
    // 2026 three
    exact20(/should be banned/.test(allText20(2026, 'de50'))
      && /entirely bad/.test(allText20(2026, 'de125'))
      // Round-35 de125 integrated split: real decline and
      // better support each shape a substantial part.
      && /Neither picture is complete alone/
        .test(stanceText20(2026, 'de125', 'integrated'))
      // Round-31 de101 P0 near-verbatim rewrite keeps both
      // tasks as causes + remedies, without the question form.
      && /the causes of the rise and possible remedies need to be considered/i.test(tab1en20(2026, 'de101', 0)),
      '2026 de50 ban, de125 entirely bad, de101 tab1 note')
    // Tab2
    const v20 = (y, de, i) => prompts20.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact20(/succeed in/.test(v20(2025, 'de74', 3).near_synonym_conditions)
      && v20(2025, 'de50', 2).vi === 'sách bản giấy cầm được'
      // Round-34 handoverlay tab2: chặt (ambiguous) -> nghiêm khắc.
      && v20(2026, 'de63', 1).vi === 'hình phạt nghiêm khắc, nặng hơn'
      && !academic20.prompts.some(p => p.tab2_vocabulary
        .some(v => v.vi.includes('răn đe tội phạm')))
      && !JSON.stringify(academic20).includes('sách giấy/vật lý'),
      'tab2 de74 succeed, de50 physical, stricter, deterring')
    // Alt + tab3
    const de28 = prompts20.get('2025/de28').stances.default
    const de28slot = de28.slots.find(s => s.slot === 'b2s3')
    const de28tab3 = de28.tab3_sentence_structure
      .find(t => t.slot === 'b2s3')
    exact20(/pressures outside/.test(allText20(2025, 'de111'))
      && /Teachers may then avoid/.test(allText20(2025, 'de1'))
      // Round-33 hand title: However contrast carrying a
      // consequence (weakened bonds / emotional strain).
      && de28slot.title === 'Hệ quả'
      && de28tab3.function === 'Hệ quả'
      && /^However,/.test(de28tab3.formula),
      'alt de111 pressures, de1 structure, tab3 de28 contrast')
  }
  for (const [key, value] of Object.entries(counts20)) {
    if (value) fail(`round20 guard ${key}: ${value}`)
  }
  console.log('round20 guards:', counts20)
}


/* ---------------- Round-21 guards (audit round 15) ---------------- */
{
  const academic21 = readJson('academic-v2.json')
  const prompts21 = new Map(academic21.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts21 = { severedCue: 0, exactRound21: 0 }
  const stanceText21 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en, r.vi)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en, r.vi)
      }
    }
    return parts.join(' ')
  }
  const allText21 = (year, de) => Object.keys(
    banks[year][de].stances)
    .map(sid => stanceText21(year, de, sid)).join(' ')
  const exact21 = (cond, msg) => {
    if (!cond) { counts21.exactRound21++; fail(`round21 exact: ${msg}`) }
  }
  const tab1en21 = (y, de, i) => prompts21.get(`${y}/${de}`)
    .tab1_paraphrase.paraphrases[i].en
  // Corpus cue scan: severed alt/source/academic/handwriting cues.
  const PREP21 = new Set(['through', 'during', 'before', 'between',
    'after', 'across', 'beyond', 'near', 'towards', 'toward',
    'around', 'among', 'within', 'along', 'against', 'upon', 'per',
    'via', 'of', 'to', 'for', 'with', 'without', 'in', 'on', 'at',
    'by', 'from', 'into', 'over', 'under', 'about', 'until',
    'since', 'despite', 'besides', 'except', 'onto', 'as', 'than'])
  const EXACT11_21 = new Set(['that making international', 'and policy',
    'or cinema', 'but constant availability can displace',
    'which cultural sites require', 'which evidence supports each',
    'which working conditions produced', 'which models',
    'whose peer', 'who cannot give', 'who face long medical',
    'links makes international events'])
  const SEVERED_END_E = new Set(('the a an each every any no '
    + 'this that these those my your his her its our their '
    + 'either neither some can could will would shall should '
    + 'may might must is are was were be been being has have '
    + 'had do does did very too so quite rather highly')
    .split(' '))
  const scanCues21 = (en, words) => {
    const low = String(en || '').toLowerCase()
    for (const w of words || []) {
      const wl = w.toLowerCase()
      // Numerals are tokens too (see round19 note): a cue
      // ending "until 18" is complete, not severed at "until".
      const toks = wl.match(/[a-z][a-z'-]*|\d+(?:\.\d+)?/g) || []
      if (!toks.length) continue
      const idx = low.indexOf(wl)
      const after = idx >= 0 ? en.slice(idx + w.length) : ''
      if (EXACT11_21.has(w)) counts21.severedCue++
      // Phrasal-verb particle ending is a complete cue
      // ("opportunities to move on while…"), not severed prep.
      if (PREP21.has(toks[toks.length - 1])
          && !/\b(move|moves|moved|moving|carry|carries|carried|go|goes|went|come|comes|came) on$/.test(wl)
          && /^\s+[A-Za-z]/.test(after)) counts21.severedCue++
      // FULLFIX-E C28 (confirm8-F C28-3/4/6/7): mở rộng candidate
      // pool — cue kết thúc determiner/aux/degree mà EN còn từ
      // ngay sau là cắt mandatory complement/head (receive the,
      // age group can, offer very, serves each). Loại more/all/
      // another: cue hợp lệ kết thúc các từ đó vẫn còn từ theo
      // sau (matter more to, at all than, one another beyond).
      // Baseline banks+academic+handwriting: 0 hit, severedCue
      // pin giữ nguyên 0, không hạ pin.
      if (SEVERED_END_E.has(toks[toks.length - 1])
          && /^\s+[A-Za-z]/.test(after)) counts21.severedCue++
      if (['and', 'or', 'but'].includes(toks[0])
          || (toks[0] === 'that' && toks[1]
            && toks[1].endsWith('ing'))) counts21.severedCue++
      if (['they', 'he', 'she', 'we', 'you'].includes(
            toks[toks.length - 1])
          && /^\s+(is|are|was|were|can|could|may|might|should|would|will|has|have|had)\b/.test(after)) {
        counts21.severedCue++
      }
    }
  }
  for (const year of [2025, 2026]) {
    for (const p of Object.values(banks[year])) {
      for (const st of Object.values(p.stances)) {
        for (const sec of ['intro', 'conclusion']) {
          for (const r of Object.values(st[sec] || {})) {
            scanCues21(r.en, r.words)
          }
        }
        for (const sec of ['body1', 'body2']) {
          for (const slots of Object.values(st[sec] || {})) {
            for (const r of Object.values(slots)) {
              scanCues21(r.en, r.words)
            }
          }
        }
      }
    }
  }
  for (const p of academic21.prompts) {
    for (const st of Object.values(p.stances)) {
      for (const slot of st.slots) scanCues21(slot.en, slot.words)
    }
  }
  {
    const hand21 = readJson('handwriting.json')
    for (const side of Object.values(hand21)) {
      for (const r of Object.values(side)) {
        if (r && r.words) scanCues21(r.en, r.words)
      }
    }
  }
  {
    // 2025 blocking
    exact21(/right to use fresh water as they like/
        .test(stanceText21(2025, 'de80', 'view_a_stronger'))
      && /Supporters of the right to use fresh water as they like/
        .test(allText21(2025, 'de80'))
      && !/household choice in water use|unlimited waste/
        .test(allText21(2025, 'de80'))
      && /strictly control fresh-water use/
        .test(stanceText21(2025, 'de80', 'view_b_stronger')),
      '2025 de80 view A as they like, view B strictly control')
    exact21(!/fully responsible|extremely difficult|truly impossible/
        .test(allText21(2025, 'de35'))
      && /impossible to be a responsible tourist/
        .test(stanceText21(2025, 'de35', 'largely_agree')),
      '2025 de35 impossible unsoftened')
    exact21(!/basic (cycling )?(test|assessment)|short, affordable/
        .test(allText21(2025, 'de39'))
      && /pass a test before/.test(allText21(2025, 'de39')),
      '2025 de39 largely pass a test, no basic condition')
    // 2026 blocking
    const de138 = prompts21.get('2026/de138')
    exact21(/không phải quan điểm của đề/
        .test(de138.tab1_paraphrase.analysis.join(' '))
      && /as a subject/.test(
        stanceText21(2026, 'de138', 'view_a_stronger'))
      && !/geography/.test(
        stanceText21(2026, 'de138', 'view_a_stronger'))
      && /embedded within existing lessons/
        .test(stanceText21(2026, 'de138', 'integrated')), // round-35 wording
      '2026 de138 tab1 integrated vs separate subject')
    exact21(/more effective overall in addressing crime/
        .test(stanceText21(2026, 'de108', 'largely_agree'))
      && /more effective overall in addressing crime/
        .test(stanceText21(2026, 'de108', 'completely_agree'))
      && !/non-dangerous/.test(allText21(2026, 'de108')),
      '2026 de108 education more effective overall')
    exact21(/urban air pollution|air pollution/.test(
        stanceText21(2026, 'de5', 'largely_disagree'))
      || /cleaner air/.test(allText21(2026, 'de5')),
      '2026 de5 chain aligned')
    exact21(!/alongside essential services|merely/.test(
        stanceText21(2026, 'de12', 'completely_disagree'))
      && /completely disagree/.test(
        stanceText21(2026, 'de12', 'completely_disagree')
          .toLowerCase()),
      '2026 de12 completely unconditional')
    exact21(/most government funding|most of the government/
        .test(allText21(2026, 'de56').toLowerCase())
      && !/largest share|after essential teaching/
        .test(allText21(2026, 'de56')),
      '2026 de56 most = more than half, unconditional')
    exact21(!/help ensure|short course|cannot guarantee/
        .test(stanceText21(2026, 'de61', 'largely_agree'))
      && /every year/.test(stanceText21(2026, 'de61', 'largely_agree'))
      && /happy family life/.test(
        stanceText21(2026, 'de61', 'largely_disagree')),
      '2026 de61 every year to ensure happy family life')
    // Round-30 de95: largely_agree no longer redefines the
    // premise away; it admits advertising's useful functions
    // and still argues the ban (functions met non-commercially,
    // persuasion harms outweigh).  Tab1 keeps both reasons.
    exact21(/no useful purpose and can be damaging/
        .test(tab1en21(2026, 'de95', 0))
      && /advertising performs useful functions/
        .test(stanceText21(2026, 'de95', 'largely_agree'))
      && /society would benefit from a ban on all forms of advertising/
        .test(stanceText21(2026, 'de95', 'largely_agree'))
      && !/truthful advertisements/
        .test(stanceText21(2026, 'de95', 'largely_disagree')),
      '2026 de95 both reasons kept')
    // 2026 minors
    exact21(/entitled to time off/.test(allText21(2026, 'de70'))
      && !/basic right|automatically allowed/
        .test(allText21(2026, 'de70'))
      && !/short course|can be as valuable/
        .test(allText21(2026, 'de2'))
      && !/well-chosen artwork|affordable upkeep/
        .test(allText21(2026, 'de155')),
      '2026 de70 entitled, de2, de155 minors')
    // Tab2
    const v21 = (y, de, i) => prompts21.get(`${y}/${de}`)
      .tab2_vocabulary[i - 1]
    exact21(/Không thay trực tiếp trong khung just as effectively/
        .test(v21(2025, 'de18', 3).near_synonym_conditions)
      && /không nói sales raise/
        .test(v21(2025, 'de12', 2).near_synonym_conditions)
      && /không nói sales raise/
        .test(v21(2026, 'de148', 2).near_synonym_conditions)
      && /settle after release/.test(v21(2025, 'de68', 8).example_en)
      && v21(2026, 'de75', 5).vi === 'giảng dạy trong lớp học'
      && /extinction of a species is an irreversible loss/
        .test(v21(2026, 'de96', 12).example_en),
      'tab2 de18/de12/de68/de75/de96')
    // Idea de86/de11
    const acadText21 = JSON.stringify(academic21)
    exact21(!acadText21.includes('Thiết bị hợp cửa hàng')
      && !acadText21.includes('Lập luận đúng zero tax'),
      'idea de86/de11 exact minors')
  }
  for (const [key, value] of Object.entries(counts21)) {
    if (value) fail(`round21 guard ${key}: ${value}`)
  }
  console.log('round21 guards:', counts21)
}


/* ---------------- Round-22 guards (audit round 16) ---------------- */
{
  const academic22 = readJson('academic-v2.json')
  const prompts22 = new Map(academic22.prompts.map(p =>
    [`${p.year}/${p.id}`, p]))
  const counts22 = { ideaFragment: 0, tab2PosHead: 0,
    structureFuncMissing: 0, assemblyBadEnd: 0,
    severedCueExact: 0, exactRound22: 0 }
  const stanceText22 = (year, de, stanceId) => {
    const s = banks[year][de].stances[stanceId]
    const parts = []
    for (const sec of ['intro', 'conclusion']) {
      for (const r of Object.values(s[sec] || {})) parts.push(r.en, r.vi, r.idea)
    }
    for (const sec of ['body1', 'body2']) {
      for (const slots of Object.values(s[sec] || {})) {
        for (const r of Object.values(slots)) parts.push(r.en, r.vi, r.idea)
      }
    }
    return parts.join(' ')
  }
  const exact22 = (cond, msg) => {
    if (!cond) { counts22.exactRound22++; fail(`round22 exact: ${msg}`) }
  }
  const core22 = idea => String(idea || '').replace(/^[^:]{1,40}:\s*/, '')
  const BAD_CUES22 = new Set(['supervisors helps',
    'new water filter actually', 'specific advert comes',
    'safe make physical activity', 'wind generation use',
    'difficult to pass', 'argue that it',
    'distributed according to family',
    'time required for dangerous', 'arts also convey moral',
    'influencer content make', 'share part of its harvest',
    'provided users place reasonable limits'])
  const FUNC22 = ['rather than', 'instead of', 'together with',
    'before', 'beyond', 'rather', 'whenever', 'unlike']
  const scanRec22 = r => {
    // Full-VI fallback ideas ("<label>: <full VI>") are complete
    // even when the VI itself starts with Vì/Trong khi...; "Vì vậy"
    // is a discourse linker, not a subordinate fragment. A fragment
    // is a subordinate/coordinator start whose core is NOT the full
    // VI (or the VI minus a short leading linker reaching its end).
    const core = core22(r.idea).replace(/ \(ý chính\)$/, '')
      .trim().replace(/\.$/, '')
    const vi = String(r.vi || '').trim().replace(/\.$/, '')
    const idx = vi.toLowerCase().indexOf(core.toLowerCase())
    const complete = core && idx >= 0
      && idx + core.length >= vi.length - 1 && idx <= 25
    if (!complete
        && /^(Vì(?! vậy\b)|Và|Nhưng|Còn|Chứ|Trong khi)(?=\s|$)/.test(core)) {
      counts22.ideaFragment++
    }
    for (const w of r.words || []) {
      if (BAD_CUES22.has(w)) counts22.severedCueExact++
    }
    for (const f of FUNC22) {
      const re = new RegExp(`\\b${f}\\b`, 'i')
      if (re.test(r.en || '') && !re.test(r.structure || '')) {
        counts22.structureFuncMissing++
      }
    }
  }
  for (const year of [2025, 2026]) {
    for (const p of Object.values(banks[year])) {
      for (const st of Object.values(p.stances)) {
        for (const sec of ['intro', 'conclusion']) {
          for (const r of Object.values(st[sec] || {})) scanRec22(r)
        }
        for (const sec of ['body1', 'body2']) {
          for (const slots of Object.values(st[sec] || {})) {
            for (const r of Object.values(slots)) scanRec22(r)
          }
        }
      }
    }
  }
  {
    const hand22 = readJson('handwriting.json')
    for (const side of Object.values(hand22)) {
      for (const r of Object.values(side)) if (r && r.en) scanRec22(r)
    }
  }
  const PREP22 = new Set(('of for to from on in with by at among '
    + 'between against over under into through without within about '
    + 'as than towards toward upon per via').split(' '))
  const UNC22 = new Set(['news', 'integrity', 'ownership', 'bias',
    'impact', 'influence', 'pressure', 'use', 'leave', 'access',
    'ethics', 'money', 'range', 'pool', 'opportunity', 'owed'])
  const VERB22 = new Set(['searching for life on other planets',
    'sorting waste', 'limiting car use', 'studying the past',
    'learning a foreign language', 'being rich',
    'sorting recyclable materials'])
  for (const p of academic22.prompts) {
    for (const v of p.tab2_vocabulary) {
      const toks = v.term.toLowerCase().match(/[a-z][a-z'-]*/g) || []
      let cut = toks.length
      for (let i = 1; i < toks.length; i++) {
        if (PREP22.has(toks[i])) { cut = i; break }
      }
      const head = toks[cut - 1] || ''
      if (v.pos.includes('[pl.]') && UNC22.has(head)) {
        counts22.tab2PosHead++
      }
      if (VERB22.has(v.term.toLowerCase())
          && !['verb phrase', 'gerund phrase'].includes(v.pos)) {
        counts22.tab2PosHead++
      }
    }
    for (const st of Object.values(p.stances)) {
      for (const s of st.slots) scanRec22(s)
      for (const t of st.tab3_sentence_structure) {
        const asms = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const a of asms) {
          for (const c of (a.chunks || []).slice(0, -1)) {
            const toks = c.text.match(/[A-Za-z][A-Za-z'-]*/g) || []
            const last = (toks[toks.length - 1] || '').toLowerCase()
            if (['who', 'which', 'whose', 'whom', 'where', 'such',
              'a', 'an', 'the', 'and', 'or'].includes(last)) {
              counts22.assemblyBadEnd++
            }
          }
        }
      }
    }
  }
  exact22(/carry greater weight than that social harm/
      .test(stanceText22(2025, 'de102', 'view_a_stronger'))
    && /I completely disagree/.test(
      stanceText22(2025, 'de94', 'completely_disagree'))
    && !/reinvested wisely/.test(
      stanceText22(2025, 'de94', 'completely_disagree'))
    && !/provided users place/.test(
      stanceText22(2025, 'de52', 'largely_disagree'))
    && !/foundation course|optional language lessons/.test(
      stanceText22(2025, 'de60', 'agree')),
    '2025 de102/de94/de52/de60 stance exacts')
  exact22(/binding general rule/.test(
      stanceText22(2026, 'de87', 'largely_agree'))
    // Round-30 de87 largely_disagree disagrees with limiting
    // detail itself: detail reported in full, accuracy/privacy
    // standards govern how, not how much.  Round-34 hand rewrite
    // (standards-based disclosure) keeps that stance in new
    // wording: editors free to publish detailed verified facts
    // under safeguards, without withholding the detail itself.
    && /Editors should be free to publish detailed verified facts/.test(
      stanceText22(2026, 'de87', 'largely_disagree'))
    && /without withholding the detail itself/.test(
      stanceText22(2026, 'de87', 'largely_disagree'))
    && !/theo luật hiện hành|ban hành giới hạn pháp lý mới/.test(
      stanceText22(2026, 'de87', 'largely_disagree'))
    && /housing normally outweighs/.test(
      stanceText22(2026, 'de143', 'largely_disagree'))
    && !/automatically take priority/.test(
      stanceText22(2026, 'de143', 'largely_disagree'))
    // Class-closure C11 (OV-A): "more opportunities than
    // problems" was a task change; paraphrase now keeps
    // "more business opportunities" without the comparison.
    && /more business opportunities/.test(
      prompts22.get('2026/de86').tab1_paraphrase.paraphrases[1].en)
    && !/more opportunities than problems/.test(
      prompts22.get('2026/de86').tab1_paraphrase.paraphrases[1].en)
    // REOPEN C03/C07: stance side flipped to the Tab1 reading
    // (more business opportunities, writer weight; no
    // opportunities-than-problems / outweigh comparison).
    && /more business opportunities/.test(
      stanceText22(2026, 'de86', 'view_b_stronger'))
    && /give more weight to the opportunities/.test(
      stanceText22(2026, 'de86', 'view_b_stronger'))
    && !/more opportunities than problems|outweigh the harm/.test(
      stanceText22(2026, 'de86', 'view_b_stronger'))
    && !/share part of its harvest/.test(
      JSON.stringify(banks[2026].de54)),
    '2026 de87/de143/de86/de54 stance exacts')
  exact22(!/Nên giam/.test(
      stanceText22(2026, 'de56', 'completely_disagree'))
    && prompts22.get('2026/de18').tab2_vocabulary[1].pos
      === 'noun phrase [U]',
    'de56 idea polarity, de18 social pressure POS')
  {
    const de1 = prompts22.get('2026/de1')
    const gp = de1.stances['guided-positive']
    const b2s4 = gp.tab3_sentence_structure.find(t => t.slot === 'b2s4')
    const chunks = b2s4.assembly.chunks
    const detail = gp.tab3_sentence_structure
      .find(t => t.slot === 'b1_six_p_detail')
    const b2s2 = gp.tab3_sentence_structure.find(t => t.slot === 'b2s2')
    exact22(chunks.some(c => c.text === 'a handwritten note'
        && c.role === 'subject_np')
      && detail.cloze.answers.includes('spot')
      && b2s2.cloze.answers.includes('edited'),
      'guided handwritten note chunk, cloze spot/edited')
  }
  for (const [key, value] of Object.entries(counts22)) {
    if (value) fail(`round22 guard ${key}: ${value}`)
  }
  console.log('round22 guards:', counts22)
}

/* ---------------- Round-23 guards (audit round 17) ---------------- */
{
  const academic23 = readJson('academic-v2.json')
  const counts23 = { assemblyJoinMismatch: 0, movableNotAtEnd: 0,
    originalOrderRejected: 0, formulaVerbatim: 0,
    formulaStructureMismatch: 0, slotSourceMismatch: 0 }
  let assemblyRecords23 = 0, assemblyParts23 = 0, cloze23 = 0
  let vocab23 = 0
  for (const prompt of academic23.prompts) {
    vocab23 += (prompt.tab2_vocabulary || []).length
    for (const [stanceId, stance] of Object.entries(prompt.stances)) {
      const slots = Object.fromEntries(
        stance.slots.map(x => [x.slot, x]))
      for (const slot of stance.slots) {
        // Overlay slot must equal its source primary/guided record.
        let rec = null
        if (stanceId.startsWith('guided-')) {
          rec = handwriting[stanceId === 'guided-positive'
            ? 'positive' : 'negative'][slot.slot]
        } else {
          const sv = banks[prompt.year][prompt.id].stances[stanceId]
          rec = (slot.section === 'intro'
            || slot.section === 'conclusion')
            ? sv[slot.section][slot.slot]
            : sv[slot.section][slot.route][slot.slot]
        }
        if (!rec || slot.en !== rec.en || slot.vi !== rec.vi
            || slot.idea !== rec.idea
            || slot.structure !== rec.structure
            || slot.title !== rec.title
            || JSON.stringify(slot.words)
              !== JSON.stringify(rec.words)) {
          counts23.slotSourceMismatch++
        }
      }
      for (const t of stance.tab3_sentence_structure) {
        if (t.cloze) cloze23++
        if (t.formula.trim() === t.example_en.trim()) {
          counts23.formulaVerbatim++
        }
        if (t.formula !== slots[t.slot]?.structure
            || t.example_en !== slots[t.slot]?.en) {
          counts23.formulaStructureMismatch++
        }
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        if (parts.length) assemblyRecords23++
        assemblyParts23 += parts.length
        const joined = parts.flatMap(part => part.chunks)
          .map(c => c.text).join(' ')
        // FULLREAD B6: parenthetical "Intelligence, it is claimed,"
        // chunk join omits the first comma by design; renderer
        // inserts it, so join is exact modulo that comma.
        if (joined !== t.example_en
            && assembleChunkText(parts.flatMap(part => part.chunks)
              .map(c => c.text), t.example_en) !== t.example_en) {
          counts23.assemblyJoinMismatch++
        }
        for (const part of parts) {
          const ids = part.chunks.map(c => c.id)
          for (const group of part.movable || []) {
            for (const id of group.ids || []) {
              const pos = ids.indexOf(id)
              // FULLREAD C22/C26: bare discourse linker medial
              // (for example/however/overall…) is a legitimate
              // movable position; other medial movable is not.
              if (pos !== 0 && pos !== ids.length - 1
                  && part.chunks[pos]?.role !== 'linker') {
                counts23.movableNotAtEnd++
              }
            }
          }
          if (ids.length
              && !checkAssemblyOrder(part, ids).ok) {
            counts23.originalOrderRejected++
          }
        }
      }
    }
  }
  for (const [key, value] of Object.entries(counts23)) {
    if (value) fail(`round23 guard ${key}: ${value}`)
  }
  // Verified counts after the round-32 pipeline
  // (round32_source2025 -> round32_source2026 -> round32_sync ->
  // round32_overlay): cloze 5255 unchanged (218 EN-changed
  // overlay slots, 35 cloze spans re-anchored exact, 19 nulled
  // by the shared sync and restored on a safe structural
  // element of the new EN, none lost), assembly 8294 records /
  // 8647 parts (218 records re-chunked generic + 9 exact hand
  // re-chunks in round32_sync, 4 round-31 exact kept), vocab
  // 3240, reviewFn 647 recount (topic-sentence heads opening
  // Admittedly 436 / However 185 / Nevertheless 26; +9 from
  // the source2025 degree-sustaining body heads), cues
  // 12035 + 13756 = 25791 recount (strict cue regeneration
  // 2025 all routes + 2026 alt/guided, dedupe/containment
  // drops, possessive-boundary cue expansions; every cue
  // verbatim word-boundary, invalidCues 0, truncated/severed
  // guards 0).
  // Round-33 hand-edit pipeline (hand2025 311 fields ->
  // hand2026 115 -> handoverlay tab2 132 -> round33_sync
  // mechanical): cloze 5254 (29 EN-changed overlay slots, 1
  // span re-anchored exact, 1 nulled honestly where the hand
  // rewrite removed its span and no replacement exercise was
  // generated), assembly 8294/8647 (22 records re-chunked
  // generic + 7 exact hand re-chunks in round33_sync), vocab
  // 3240, reviewFn 645 (2 topic-sentence heads retitled by
  // hand), cues 12064 + 13760 = 25824 (hand cue completions;
  // every cue verbatim word-boundary, invalidCues 0).
  // Round-34 hand-edit pipeline (hand2025 544 changes ->
  // hand2026+handwriting 309 fields -> handoverlay tab2 97 ->
  // round34_sync mirrors + mechanical): cloze 5245 (46
  // EN-changed overlay slots, 6 spans re-anchored exact, 9
  // nulled honestly where hand rewrites removed the span),
  // assembly 8294/8646 (2026 de40 view_a conclusion hand
  // rewrite merged two sentences into one semicolon sentence,
  // so one sentence part fewer; 46 records re-chunked in sync:
  // 30 generic + 16 exact, plus 11 final-integrator FE-incomplete
  // exact hand re-chunks), vocab 3240, reviewFn 647 recount,
  // cues 12083 + 13759 = 25842 (hand cue completions; every
  // cue verbatim word-boundary, invalidCues 0).
  const cueTotal23 = Object.values(cueStats)
    .reduce((a, x) => a + x.cues, 0)
  // Round-35 recount: cloze 5160 (85 honestly nulled on EN
  // rewrite, 27 re-anchored, 12 expanded to the Tab2 term
  // phrase; net -85 from 5245), assembly 8294/8613, cues
  // 12100 + 13825 = 25925 (hand cue completions).
  // Round-36 recount: cloze 5154 (6 honestly nulled, 3
  // re-anchored on 33 EN-changed slots), assembly 8294/8600
  // (hand conclusions merged 13 sentence parts), cues
  // 12101 + 13839 = 25940 (hand cue completions).
  // Round-37 recount (integrator, post data-merge): cloze
  // 5152 (2 honestly nulled on de142 own-voice rewrite, 1
  // re-anchored, 17 EN-changed slots), assembly 8294/8600,
  // cues 12105 + 13844 = 25949, reviewFn 649 (classifier
  // needsReview on the hand-rewritten records; unknownFn 0).
  // Round-38 recount (integrator, post data-merge + sync):
  // cloze 5143 (9 honestly nulled on EN rewrite, 8 re-anchored,
  // 61 EN-changed slots), assembly 8294/8597 (3 sentence parts
  // merged by hand rewrites), cues 12128 + 13846 = 25974 (hand
  // cue completions + de13 degree-restored conclusions).
  // Round-39 recount (integrator, post data-merge + sync):
  // cloze 5138 (5 honestly nulled on EN rewrite, 2 re-anchored,
  // 30 EN-changed slots), assembly 8294/8594 (3 sentence parts
  // merged by hand rewrites), cues 12042 + 13850 = 25892
  // (83 contained subset cues dropped by hand2025 completions,
  // hand2026 cue completions net +4).
  // Round-40 recount (integrator, post data-merge + sync):
  // cloze 5135 (3 honestly nulled on EN rewrite, 10
  // re-anchored, 48 EN-changed slots), assembly 8294/8594,
  // cues 12067 + 13854 = 25921 (hand cue completions).
  // Round-41 recount (integrator, post data-merge + sync):
  // cloze 5125 (10 honestly nulled on EN rewrite, 9
  // re-anchored, 56 EN-changed slots), assembly 8294/8593
  // (1 sentence part merged by hand rewrites), cues 12073 +
  // 13855 = 25928 (hand cue completions de20/de119).
  // Round-42 recount: cloze 5125 (1 honestly nulled de49
  // argue span, hand re-anchored on believe; 24 EN-changed
  // slots), assembly 8294/8593, cues 12085 + 13855 = 25940.
  // Class-closure recount (integrator, post S25/S26/OV-A/
  // OV-B + closure_sync): cloze 5125 (7 spans re-anchored,
  // 0 nulled; 15 EN-changed slots), assembly 8294/8588
  // (S26 de17 conclusion merged 2 sentences into 1), cues
  // unchanged 25940 (cue completions replace fragments).
  // Class-closure C37: reviewFn 649 -> 0. Phân loại toàn bộ
  // 649 record cũ: cả 649 là b1s1/b2s1 Luận điểm chính mở đầu
  // Admittedly 440 / However 184 / Nevertheless 25, fn
  // topic_sentence và modifier concession 440 / contrast 209
  // đã gắn sẵn; needsReview cũ là cờ thừa, không phải chưa
  // kiểm chứng. Derivation chỉ còn cờ title lạ (evaluation).
  if (cloze23 !== 5125 || assemblyRecords23 !== 8294
      || assemblyParts23 !== 8588 || vocab23 !== 3240
      || reviewFn !== 0 || cueTotal23 !== 25951) { // FULLREAD recount exact: source cue completions +11 (25940->25951)
    fail(`round24 counts cloze=${cloze23} assembly=${assemblyRecords23}/`
      + `${assemblyParts23} vocab=${vocab23} reviewFn=${reviewFn} `
      + `cues=${cueTotal23}, kỳ vọng 5125, 8294/8592, 3240, 0, 25951`)
  }
  console.log('round23 guards:', { ...counts23, cloze: cloze23,
    assemblyRecords: assemblyRecords23,
    assemblyParts: assemblyParts23, vocab: vocab23,
    reviewFn, cues: cueTotal23 })
}


/* ---------------- Round-24 guards (audit round 18) ---------------- */
{
  const academic24 = readJson('academic-v2.json')
  const counts24 = {
    assemblyRenderMissing: 0, embeddedMovable: 0,
    altOrderPunctuation: 0, adjNpChip: 0, clauseSingleToken: 0,
    ratherThanHintWrong: 0, weighingMislabelled: 0,
    conclusionDegreeMissing: 0, structureCollapse: 0,
    structureAdjacentPlaceholder: 0, structureNoPlaceholder: 0,
    attestationWrong: 0, exampleTermMissing: 0, de72BodyOrder: 0,
    exactRound24: 0,
  }
  let multiRecords24 = 0, multiParts24 = 0, renderParts24 = 0
  let movableGroups24 = 0, mainAdjunctMovable24 = 0
  let altOrdersChecked24 = 0, ratherThanTotal24 = 0
  const headLabels24 = {}
  let attIn24 = 0, attExp24 = 0, exampleTotal24 = 0
  const wordBoundary24 = (term, text) => new RegExp(
    `(?<![A-Za-z’'])${term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`
    + `(?:[’']s)?(?![A-Za-z’'])`, 'i').test(text)
  for (const prompt of academic24.prompts) {
    const slotTexts24 = Object.values(prompt.stances)
      .flatMap(st => st.slots.map(s => s.en))
    for (const v of prompt.tab2_vocabulary || []) {
      exampleTotal24++
      const want = slotTexts24.some(en => wordBoundary24(v.term, en))
        ? 'in_sentence' : 'expansion'
      if (v.usage_kind !== want) counts24.attestationWrong++
      if (want === 'in_sentence') attIn24++; else attExp24++
      if (!wordBoundary24(v.term, v.example_en)) {
        counts24.exampleTermMissing++
      }
      const ns = buildNearSynonym(v, v.example_en || '')
      if (ns) headLabels24[ns.headLabel] =
        (headLabels24[ns.headLabel] || 0) + 1
    }
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        // Multi-sentence assembly: every part renders against its
        // own sentence (337 records / 683 parts after the round-24
        // conclusion degree restatements; 257/517 before sync).
        const rendered = assemblySentenceParts(t.assembly,
          t.example_en)
        renderParts24 += rendered.length
        if (rendered.length !== parts.length) {
          counts24.assemblyRenderMissing++
        }
        if (parts.length > 1) {
          multiRecords24++
          multiParts24 += parts.length
        }
        for (const part of parts) {
          const byId = Object.fromEntries(
            part.chunks.map(c => [c.id, c]))
          const ids = part.chunks.map(c => c.id)
          for (const group of part.movable || []) {
            movableGroups24++
            if (group.ids.some(id =>
              isEmbeddedScopeMovable(part, id))) {
              counts24.embeddedMovable++
            }
            const text = group.ids.map(id => byId[id]?.text || '')
              .join(' ')
            if (/^(because|even if)\b/i.test(text)) {
              mainAdjunctMovable24++
            }
            // Alt order (movable group to the other end) must not
            // produce '.,' / ',.' punctuation.
            const rest = ids.filter(id => !group.ids.includes(id))
            for (const order of [[...group.ids, ...rest],
              [...rest, ...group.ids]]) {
              if (JSON.stringify(order) === JSON.stringify(ids)) {
                continue
              }
              if (!checkAssemblyOrder(part, order).ok) continue
              altOrdersChecked24++
              const texts = order.map(id => {
                const variant = group.variants?.[id]
                return variant
                  ? (order[0] === id ? variant.initial
                    : variant.final)
                  : byId[id].text
              })
              if (/\.,|,\./.test(
                assembleChunkText(texts, t.example_en))) {
                counts24.altOrderPunctuation++
              }
            }
          }
        }
        if (t.cloze
            && /^rather than$/i.test(
              String(t.cloze.span?.text || '').trim())) {
          ratherThanTotal24++
          if (!/bị loại trừ/.test(
            correctClozeHintVi(t.cloze, t.example_en))) {
            counts24.ratherThanHintWrong++
          }
        }
      }
    }
  }
  // Chip typing: attributive-adjective chip never typed NP; a
  // clause chip never spans a single token (aligned span).
  for (const ov of Object.values(overlay.records)) {
    const pattern = ov.frame?.pattern || ''
    const en = ov.corrected?.en || ''
    const segments = pattern.split(/(\[[^\]]+\])/g)
    let pos = 0, slotIndex = 0
    for (let i = 0; i < segments.length; i++) {
      const segment = segments[i]
      if (!segment.startsWith('[')) {
        const literal = segment.trim()
        if (literal) {
          const at = en.toLowerCase().indexOf(
            literal.toLowerCase(), pos)
          if (at >= 0) pos = at + literal.length
        }
        continue
      }
      const slot = (ov.frame?.slots || [])[slotIndex++]
      if (slot?.labelVi === 'tính từ bổ nghĩa'
          && slot.type === 'noun_phrase') counts24.adjNpChip++
      const nextLiteral = (segments[i + 1] || '').trim()
      let span = ''
      if (nextLiteral) {
        const at = en.toLowerCase().indexOf(
          nextLiteral.toLowerCase(), pos)
        span = at >= 0 ? en.slice(pos, at) : ''
        if (at >= 0) pos = at
      } else {
        span = en.slice(pos)
      }
      if (slot?.type === 'clause'
          && span.trim().split(/\s+/).filter(Boolean).length <= 1) {
        counts24.clauseSingleToken++
      }
    }
  }
  const frameOf24 = key => overlay.records[key]?.frame
  const de73Frame = frameOf24(
    '2026/de73/view_b_stronger/conclusion/-/conclusion')
  const de135Frame = frameOf24(
    '2026/de135/positive/conclusion/-/conclusion')
  if (!de73Frame?.pattern.includes('because children observe')
      || !de135Frame?.slots.some(s =>
        s.labelVi === 'tính từ bổ nghĩa'
        && s.type === 'adjective_phrase')) {
    counts24.exactRound24++
  }
  // Weighing restriction: 2025 de71 slots titled Cân trọng lượng
  // without weighing evidence derive comparison/consequence/
  // synthesis, never weighing; "address both sectors rather than
  // one" (de71/de3 class) is synthesis, not weighing.
  for (const [key, ov] of Object.entries(overlay.records)) {
    if (/^2025\/de71\//.test(key) && ov.function === 'weighing'
        && !hasWeighingEvidence(ov.corrected?.en || '')) {
      counts24.weighingMislabelled++
    }
  }
  if (weighingFallback(
      'A comprehensive environmental strategy should address both '
      + 'transport sectors rather than singling out one.')?.fn
      === 'weighing'
    || overlay.records[
      '2025/de3/largely_agree/body1/primary/b1s4']?.function
      === 'weighing') {
    counts24.weighingMislabelled++
  }
  // Conclusion degree: every largely/completely conclusion states
  // its degree (87 restatements added in round 24: 68 in 2025,
  // 19 in 2026).
  let conclusions24 = 0
  for (const year of [2025, 2026]) {
    for (const topic of Object.values(banks[year])) {
      for (const [stanceId, stance] of
        Object.entries(topic.stances)) {
        if (!/^(largely|completely)_/.test(stanceId)) continue
        conclusions24++
        const degree = stanceId.split('_')[0]
        if (!new RegExp(`\\b${degree}\\b`, 'i').test(
          stance.conclusion.conclusion.en)) {
          counts24.conclusionDegreeMissing++
        }
      }
    }
  }
  // Structure collapse detectors (token-aligned masked runs, as in
  // fix/round24_source.py guards): masked comparative/superlative,
  // participle, cross-comma clause merge, masked subject.
  const COMP24 = new Set(('easier harder wider narrower older '
    + 'younger smaller larger bigger stronger weaker faster slower '
    + 'broader cheaper safer clearer shorter longer stricter poorer '
    + 'richer healthier happier busier wealthier lonelier riskier '
    + 'steadier cleaner closer quieter deeper newer fairer fuller '
    + 'simpler greater higher lower fewer better worse further '
    + 'farther earlier later sooner largest smallest nearest '
    + 'youngest oldest greatest strongest weakest fastest slowest '
    + 'broadest cheapest safest clearest shortest longest strictest '
    + 'poorest richest healthiest happiest busiest cleanest closest '
    + 'quietest deepest newest fairest simplest biggest easiest '
    + 'hardest widest narrowest best worst most least').split(' '))
  const PART24 = new Set(('drawn undertaken written given taken '
    + 'shown known seen done gone chosen broken spoken forgotten '
    + 'hidden driven ridden risen fallen grown thrown worn born '
    + 'beaten become begun brought bought caught taught thought '
    + 'sold told paid sent built spent left kept held stood sat '
    + 'slept woke eaten flown swum won lost made found heard felt '
    + 'meant dealt led').split(' '))
  const SUBJ24 = new Set(('someone everyone anyone somebody '
    + 'everybody anybody people children').split(' '))
  const SUBJADV24 = new Set(('now today then often always also '
    + 'still just even increasingly generally usually sometimes '
    + 'rarely already').split(' '))
  const AUX24 = new Set(('am is are was were has have had do does '
    + 'did can could may might must should would will shall cannot')
    .split(' '))
  const tok24 = s => s.match(
    /[A-Za-z]+(?:['’-][A-Za-z]+)*|\d+(?:\.\d+)?|[^\sA-Za-z\d]/g)
    || []
  for (const { record } of canonical.values()) {
    const en = record.en, structure = record.structure || ''
    if (/\[nội dung\]\s+\[nội dung\]/.test(structure)) {
      counts24.structureAdjacentPlaceholder++
    }
    if (!/\[[^\]]+\]/.test(structure)) {
      counts24.structureNoPlaceholder++
    }
    const et = tok24(en.trim())
    const stoks = []
    for (const part of structure.match(/\[nội dung\]|[^\s]+/g)
      || []) {
      if (part === '[nội dung]') stoks.push(part)
      else stoks.push(...tok24(part))
    }
    const runs = [], starts = []
    let cursor = 0
    stoks.forEach((token, idx) => {
      if (token === '[nội dung]') {
        const next = stoks.slice(idx + 1)
          .find(u => u !== '[nội dung]')
        const start = cursor, run = []
        if (next === undefined) {
          run.push(...et.slice(cursor))
          cursor = et.length
        } else {
          while (cursor < et.length
            && et[cursor].toLowerCase() !== next.toLowerCase()) {
            run.push(et[cursor++])
          }
        }
        runs.push(run)
        starts.push(start)
      } else {
        while (cursor < et.length
          && et[cursor].toLowerCase() !== token.toLowerCase()) {
          cursor++
        }
        cursor++
      }
    })
    const masked = new Set()
    starts.forEach((start, i) =>
      runs[i].forEach((_, j) => masked.add(start + j)))
    let collapse = false
    runs.forEach((run, ri) => {
      const low = run.map(x => x.toLowerCase())
      if (low.some(x => COMP24.has(x))) collapse = true
      if (low.some(x => PART24.has(x)
        || (/^[a-z]/.test(x)
          && (x.endsWith('ing') || x.endsWith('ed'))))) {
        // Round-39 de8: masked span is the whole coordinated
        // NP subject after whether ("job satisfaction or
        // having a permanent job" before finite "matters");
        // the gerund heads the second conjunct inside the
        // subject, it is not a severed verb head.  Only this
        // whether + or-having + finite-verb shape is exempt.
        const prevTok = (et[starts[ri] - 1] || '').toLowerCase()
        const nextTok = (et[starts[ri] + run.length] || '')
          .toLowerCase()
        const whetherCoordNp = prevTok === 'whether'
          && low.includes('or') && low.includes('having')
          && !low.some(x => AUX24.has(x))
          && ['matters', 'is', 'are', 'was', 'were']
            .includes(nextTok)
        // FULLREAD de112 route rewrite: masked single noun
        // "funding" (share of funding / proper funding) is a noun
        // head, not a severed -ing verb.
        const fundingNoun = low.length === 1 && low[0] === 'funding'
        if (!whetherCoordNp && !fundingNoun) collapse = true
      }
      const commaAt = run.indexOf(',')
      if (commaAt >= 0) {
        const after = run.slice(commaAt + 1)
          .filter(x => /[A-Za-z0-9]/.test(x[0]))
        const next = (et[starts[ri] + run.length] || '')
          .toLowerCase()
        if (after.length
          && !after.some(x => ['and', 'or']
            .includes(x.toLowerCase()))
          && (AUX24.has(next) || next.endsWith('s'))) {
          collapse = true
        }
      }
    })
    et.forEach((token, i) => {
      if (!masked.has(i) || !/[A-Za-z]/.test(token[0])) return
      const low = token.toLowerCase()
      const next = (et[i + 1] || '').toLowerCase()
      const prev = (et[i - 1] || '').toLowerCase()
      if (SUBJ24.has(low)
        && (AUX24.has(next) || SUBJADV24.has(next)
          || PART24.has(next))) collapse = true
      if (SUBJADV24.has(low) && SUBJ24.has(prev)) collapse = true
    })
    if (collapse) counts24.structureCollapse++
  }
  // de72 view_a: body order matches intro (workplace first), slot
  // keys and section fields remapped to the new body.
  const de72 = banks[2026].de72.stances.view_a_stronger
  const de72Body1 = de72.body1.primary
  const de72Body2 = de72.body2.primary
  if (!/^Work can provide/.test(de72Body1.b1s1?.en || '')
      || !/^Supporters of a social life outside work/
        .test(de72Body2.b2s1?.en || '')
      || Object.values(de72Body1).some(r => r.section !== 'body1')
      || Object.values(de72Body2).some(r => r.section !== 'body2')
      || !Object.keys(de72Body1).every(k => k.startsWith('b1'))
      || !Object.keys(de72Body2).every(k => k.startsWith('b2'))) {
    counts24.de72BodyOrder++
  }
  for (const [key, value] of Object.entries(counts24)) {
    if (value) fail(`round24 guard ${key}: ${value}`)
  }
  // Verified recount after the round-32 pipeline: multi
  // 343/696, render 8647 (every assembly part renders against
  // its sentence; clause-final "overall," no longer gets a
  // comma inserted by assembleChunkText), movable 2458 raw
  // groups / 453 main-adjunct (218 re-chunked records
  // preserved 7 movable groups; 2 because/although adjunct
  // movables from EN-changed records did not survive
  // re-chunking), alt 2319 checked (round-31's 2176 + JS
  // discourse medial/scope/two-fronted movable derivation,
  // minus 1 alt order lost in re-chunking), ratherThan cloze
  // 192, attestation 2568/672 (see round-15 note).
  // altOrderPunctuation stays 0 and every original order is
  // still accepted.
  // Round-33 recount: movable 2455 raw groups / 452
  // main-adjunct (handoverlay fixed however initial in
  // de23/de119, removing 2 raw movable groups; sync re-chunk
  // of 2026 de49 conclusion lost its because movable to the
  // hand EN rewrite, de85 because movable preserved by exact
  // re-chunk), alt 2318 checked, ratherThan 192, attestation
  // 2568/672 unchanged.  Tab2 hand edits: Gần nghĩa 3225 ->
  // 3215 and Tương phản 10 -> 20 (contrast heads hand-written
  // into condition text); Dạng sai 2 / Không nên dùng 1 /
  // Trái nghĩa 2 (3240 total).
  // Round-34 recount: multi 342/694 and render 8646 (2026 de40
  // view_a conclusion merged into one sentence), movable 2448
  // raw groups / 449 main-adjunct, alt 2307 checked (sync
  // re-chunk of 46 EN-changed records + 121 handoverlay and 27
  // exact hand re-chunks; movable texts that did not survive
  // the hand EN rewrites are honestly gone, altOrderPunctuation
  // and originalOrderRejected stay 0), ratherThan cloze 191
  // (one rather-than cloze among the 9 honestly nulled),
  // attestation 2561/679 (see round-15 note).  Tab2 handoverlay
  // 97 hand edits: Gần nghĩa 3215 -> 3213 and Tương phản 20 ->
  // 22; Dạng sai 2 / Không nên dùng 1 / Trái nghĩa 2 (3240).
  // Round-35 recount: multi 310/629, render 8613, movable 2409
  // raw groups / 428 main-adjunct (215 sync re-chunks + 141
  // handoverlay + 34 exact; More importantly non-final linker
  // movable removed x3), alt 2293 checked, ratherThan cloze
  // 185, attestation 2539/701.  Tab2 handoverlay 111 hand
  // edits: Gần nghĩa 3213 -> 3214, Không nên dùng 1 -> 0;
  // Tương phản 22 / Dạng sai 2 / Trái nghĩa 2 (3240).
  // Round-36 recount (post-sync): multi 297/603, render 8600,
  // movable 2403 raw / 424 main-adjunct (33 sync re-chunks, 15
  // exact hand; merged conclusions lost parts/movables), alt
  // 2290 checked, ratherThan 185, attestation 2541/699.
  // Tab2 handoverlay 44 hand edits: Gần nghĩa 3214 -> 3216,
  // Tương phản 22 -> 21, Dạng sai 2 -> 1; Không nên dùng 0 /
  // Trái nghĩa 2 (3240).
  // Round-37 JS recount (snapshot de22bb0, data không đổi): alt
  // 2290 -> 2285 checked (5 part mất trật tự thay thế duy nhất
  // do reject main > concession > because / discourse
  // verb-object / when medial-final and-so của audit D).
  // Round-37 integrator recount (post data-merge + sync):
  // movable 2403 -> 2402 raw groups (17 sync re-chunks, 7
  // exact hand; one movable text did not survive the EN
  // rewrites), alt 2285 -> 2284 checked, head labels Gần
  // nghĩa 3216 -> 3214 / Tương phản 21 -> 23 (handoverlay
  // contrast markers family bonds + provocation).
  // Round-38 recount (post-sync): multi 294/597, render 8597,
  // movable 2396 raw / 422 main-adjunct (61 sync re-chunks of
  // EN-changed records + 191 rechunk hand specs; movable texts
  // that did not survive hand rewrites are honestly gone),
  // alt 2279 checked, ratherThan 185, attestation 2542/698.
  // Round-39 recount (post-sync): multi 291/591, render 8594,
  // movable 2390 raw / 420 main-adjunct (30 sync re-chunks of
  // EN-changed records, 1 exact hand re-chunk de19; movable
  // texts that did not survive hand rewrites are honestly
  // gone), alt 2273 checked, ratherThan 185, attestation
  // 2542/698 (de31 lost, de151 gained).
  // Round-40 recount (post-sync): multi 291/591, render 8594,
  // movable 2385 raw / 419 main-adjunct (48 sync re-chunks of
  // EN-changed records; movable texts that did not survive
  // hand rewrites are honestly gone), alt 2267 checked,
  // ratherThan 185, attestation 2540/700 (de24 celebrity
  // culture, de59 productivity gain lost in_sentence).
  // Tab2 handoverlay false not-substitutable/contrast labels
  // removed: Gần nghĩa 3214 -> 3217, Tương phản 23 -> 20.
  // Round-41 recount (post-sync): multi 290/589, render 8593,
  // movable 2379 raw / 417 main-adjunct (56 sync re-chunks of
  // EN-changed records + 22 handoverlay rechunk specs;
  // movable texts that did not survive hand rewrites are
  // honestly gone), alt 2261 checked, ratherThan 184 (one
  // rather-than cloze honestly nulled on EN rewrite),
  // attestation 2535/705 (5 terms lost, see round15 pin).
  // Round-42 recount (post-sync): movable 2377 raw / 416
  // main-adjunct (24 sync re-chunks + 76 handoverlay specs /
  // 94 parts, 1 sync-owned), alt 2260, ratherThan 184,
  // Class-closure recount (JS slice on base): alt 2259 (một
  // trật tự mẫu bị loại bởi guard xếp chồng overall/on
  // balance + dangling without; nevertheless verb-object
  // được nhận không nằm trong mẫu này). Integrator recount
  // trên dữ liệu đã sync: multi 289/587, render 8592,
  // movable 2375 raw (OV-B rechunk 41 + sync re-chunk 15
  // EN-changed, de17 part merge), alt 2251 checked,
  // attestation 2534/706, head labels Gan nghia 3218 /
  // Tuong phan 19 (Tab2 condition rewrites de113/de145).
  // FULLREAD recount exact on integrated A+B+C+D data:
  // stored movable raw 2375->2495, main-adjunct 416->426,
  // alt orders checked 2296->2364 (rechunk B + derivation D).
  if (multiRecords24 !== 285 || multiParts24 !== 579
      || renderParts24 !== 8588 || movableGroups24 !== 2495
      || mainAdjunctMovable24 !== 426
      || altOrdersChecked24 !== 2377 // CONFIRM15A recount exact (2374->2377 parenthetical trước bổ ngữ nguyên mẫu)
      || ratherThanTotal24 !== 184 || conclusions24 !== 308
      || attIn24 !== 2534 || attExp24 !== 706
      || exampleTotal24 !== 3240
      // Round-31 Tab2 minors: net Gần nghĩa 3227 -> 3225
      // and Tương phản 8 -> 10; Dạng sai 2 / Không nên dùng 1 /
      // Trái nghĩa 2 (3240 total; headings derived in JS from
      // condition text).
      || headLabels24['Gần nghĩa'] !== 3218
      || headLabels24['Tương phản — không thay thế'] !== 19
      || (headLabels24['Không nên dùng — không thay thế'] || 0) !== 0
      || headLabels24['Trái nghĩa'] !== 2
      || headLabels24['Dạng sai cần tránh'] !== 1) {
    fail(`round24 counts multi=${multiRecords24}/${multiParts24} `
      + `render=${renderParts24} movable=${movableGroups24}/`
      + `${mainAdjunctMovable24} alt=${altOrdersChecked24} `
      + `ratherThan=${ratherThanTotal24} `
      + `conclusions=${conclusions24} attestation=${attIn24}/`
      + `${attExp24} examples=${exampleTotal24} `
      + `headLabels=${JSON.stringify(headLabels24)}`)
  }
  console.log('round24 guards:', { ...counts24,
    multiRecords: multiRecords24, multiParts: multiParts24,
    renderParts: renderParts24, movableGroups: movableGroups24,
    mainAdjunctMovable: mainAdjunctMovable24,
    altOrdersChecked: altOrdersChecked24,
    ratherThan: ratherThanTotal24, conclusions: conclusions24,
    attestationIn: attIn24, attestationExpansion: attExp24,
    headLabels: headLabels24 })
}


/* ---------------- Round-31 guards (audit round 24) ---------------- */
{
  const academic31 = readJson('academic-v2.json')
  const counts31 = { subjectObjectChip: 0, headModifierFinite: 0,
    forExampleTitle: 0, clozePredicativeAttributive: 0,
    becauseVerdictMovable: 0, insteadMovable: 0, chipTautology: 0,
    chipUnnumbered: 0, althoughSemiAccepted: 0 }
  const DET31 = ['the', 'a', 'an', 'this', 'these', 'those', 'every',
    'each', 'any', 'no', 'some', 'all', 'both', 'either', 'neither',
    'another', 'its', 'their', 'his', 'her', 'our', 'your', 'my']
  const GOV_PREP31 = ['for', 'in', 'on', 'at', 'with', 'from', 'of',
    'to', 'by', 'about', 'through', 'during', 'under', 'over',
    'against', 'between', 'among', 'into', 'across', 'without',
    'within', 'beyond', 'outside', 'inside', 'around', 'near',
    'behind', 'upon', 'towards', 'toward', 'per', 'via']
  const REPORT31 = ['agree', 'disagree', 'argue', 'argues', 'believe',
    'believes', 'think', 'thinks', 'claim', 'claims', 'acknowledge',
    'acknowledges', 'consider', 'considers', 'regard', 'regards',
    'see', 'sees', 'find', 'finds', 'maintain', 'contend', 'assert',
    'say', 'says', 'stress', 'stresses', 'show', 'shows',
    'demonstrate', 'prove', 'reveal', 'indicate', 'suggest',
    'suggests', 'ensure', 'ensures']
  for (const prompt of academic31.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const slot of stance.slots) {
        if (/^\s*for (example|instance)\b/i.test(slot.en)
            && derivedFunctionTitle(slot.section, slot.title,
              slot.en).fn !== 'example') {
          counts31.forExampleTitle++
        }
        const frame = makeFrame(slot.structure, slot.en)
        const chips = slotChipTexts(frame)
        chips.forEach(chip => {
          if (!chip) return
          const raw = chip.replace(/^Ô \d+ · /, '')
          if (/^([^:]+): \1$/.test(raw)) counts31.chipTautology++
          if (frame.slots.length > 1 && !/^Ô \d+ · /.test(chip)) {
            counts31.chipUnnumbered++
          }
        })
        let slotIndex = 0
        for (const m of frame.pattern.matchAll(/\[([^\]]+)\]/g)) {
          const label = m[1]
          const before = frame.pattern.slice(0, m.index)
          const after = frame.pattern.slice(m.index + m[0].length)
          if (label === 'danh từ bổ nghĩa'
              && /\b(the|a|an)\s*$/i.test(before.trim())
              && /^\s+(costs|needs|demands|benefits|changes|works|means)\s+(far|more|less)\b/i
                .test(after)) {
            counts31.headModifierFinite++
          }
          if (/^(cụm danh từ chủ ngữ|chủ ngữ|chủ thể)(?=\s|:|$)/i
              .test(label)) {
            const toks = before.replace(/\[[^\]]+\]/g, ' SLOT ')
              .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
            const low = toks.map(t => t.toLowerCase())
            let detAt = -1
            for (let i = low.length - 1;
              i >= Math.max(0, low.length - 3); i--) {
              if (DET31.includes(low[i])) { detAt = i; break }
            }
            if (detAt > 0) {
              const beforeDet = low[detAt - 1]
              const between = low.slice(detAt + 1)
              // Round 39: "…disagree with this view because
              // [taxation] is…" — liên từ phụ thuộc ngay trước ô
              // mở mệnh đề mới, ô là chủ ngữ của mệnh đề đó,
              // không phải tân ngữ của giới từ trước mạo từ.
              const betweenClean = between.every(w =>
                !GOV_PREP31.includes(w) && w !== ',' && w !== 'slot'
                && w !== ';' && w !== '.'
                && !['because', 'although', 'while', 'when', 'if',
                  'that', 'whether', 'since', 'unless', 'whereas']
                  .includes(w))
              if (betweenClean
                  && (GOV_PREP31.includes(beforeDet)
                    || beforeDet === 'it'
                    || (!REPORT31.includes(beforeDet)
                      && /(ing|ed)$/.test(beforeDet)))) {
                counts31.subjectObjectChip++
              }
            }
          }
          slotIndex++
        }
        void slotIndex
      }
      for (const t of stance.tab3_sentence_structure) {
        if (t.cloze) {
          const hint = correctClozeHintVi(t.cloze, t.example_en)
          const quoted = (hint.match(/“([^”]+)”/) || [])[1] || ''
          const afterFirst = (t.example_en.slice(t.cloze.span.end)
            .trim().match(/^[A-Za-z-]+/) || [''])[0].toLowerCase()
          if (/^Tính từ vị ngữ/.test(hint) && quoted && afterFirst
              && quoted.toLowerCase().startsWith(afterFirst)
              && !['to', 'at', 'in', 'on', 'for', 'with', 'from',
                'of', 'by', 'about', 'through', 'during', 'under',
                'over', 'against', 'between', 'among', 'into',
                'across', 'without', 'within', 'beyond', 'and', 'or',
                'but', 'than', 'that', 'which', 'who', 'when',
                'while', 'because', 'if', 'enough'].includes(afterFirst)) {
            counts31.clozePredicativeAttributive++
          }
        }
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const part of parts) {
          const derived = deriveMovableAdjuncts(part)
          const chunks = part.chunks || []
          for (const group of derived.movable || []) {
            const text = (group.ids || [])
              .map(id => chunks.find(c => c.id === id)?.text || '')
              .join(' ').trim()
            if (/\binstead[.!?]?$/i.test(text)) {
              counts31.insteadMovable++
            }
            if (/^because\b/i.test(text)) {
              const idx = chunks.findIndex(c => c.id === group.ids[0])
              const before = chunks.slice(0, idx)
                .map(c => c.text || '').join(' ')
              if (/\band\s+I\b[^.;]*\bmainly\s+(?:a\s+)?(?:positive|negative)\b/i
                  .test(before)) {
                counts31.becauseVerdictMovable++
              }
            }
          }
          const first = chunks[0]
          const joined = chunks.map(c => c.text).join(' ')
          // Round 34: although xuống cuối sau mệnh đề độc lập sau
          // dấu chấm phẩy dính vào mệnh đề gần nhất thay vì lập
          // trường trước dấu chấm phẩy (de26 intro2) nên phải bị
          // từ chối; guard cũ round 31 kỳ vọng ngược lại.
          if (first && /^although\b/i.test(first.text)
              && joined.includes(';')
              && checkAssemblyOrder(part,
                [...chunks.slice(1).map(c => c.id), first.id]).ok) {
            counts31.althoughSemiAccepted++
          }
        }
      }
    }
  }
  for (const [key, value] of Object.entries(counts31)) {
    if (value) fail(`round31 guard ${key}: ${value}`)
  }
  console.log('round31 guards:', counts31)
  // Unit round-31: ca được nêu tên trong audit.
  // Round 36: "reach the [city]" mạo từ nằm ngoài slot nên slot
  // chỉ là danh từ đầu cụm tân ngữ, không phải cả cụm danh từ.
  assert.equal(makeFrame(
    'Drivers who still need to cross or reach the [nội dung] may divert.',
    'Drivers who still need to cross or reach the city may divert.')
    .slots[0].labelVi, 'danh từ đầu cụm tân ngữ')
  // Round 34 chip logic: slot là danh từ đầu cụm đơn lẻ sau
  // "a first" nên nhãn là danh từ đầu cụm (như ca chip criteria
  // "with clear [criteria]"), không còn cụm danh từ trọn vẹn.
  assert.equal(makeFrame(
    'Automatic punishment for a first [nội dung] may be counterproductive.',
    'Automatic punishment for a first offence may be counterproductive.')
    .slots[0].labelVi, 'danh từ đầu cụm sau giới từ')
  assert.equal(makeFrame(
    'even though the [nội dung] costs far more.',
    'even though the operation costs far more.')
    .slots[0].labelVi, 'danh từ đầu cụm chủ ngữ')
  assert.equal(makeFrame(
    'Digital [nội dung] has reduced the practical need.',
    'Digital communication has reduced the practical need.')
    .slots[0].labelVi, 'danh từ đầu cụm chủ ngữ')
  assert.equal(correctClozeHintVi(
    { span: { start: 35, end: 44, text: 'essential' },
      hintVi: 'Tính từ vị ngữ sau động từ nối, đi với “household use” trong câu mẫu.' },
    'The defensible boundary is between essential household use, '
      + 'which should remain accessible.'),
    'Tính từ bổ nghĩa đứng trước “household use” trong cụm danh từ của câu mẫu.')
  assert.deepEqual(derivedFunctionTitle('body2', 'Cụ thể hóa',
    'For example, a household can plan balanced meals.'),
    { fn: 'example', title: 'Minh họa' })
  const asm31 = texts => ({
    chunks: texts.map((text, i) => ({ id: `c${i + 1}`, text,
      role: i === 0 && /^(overall|on balance),?$/i.test(text)
        ? 'linker' : 'main_clause' })),
    precedence: [], movable: [], equivalent: [] })
  // Because phán quyết phối hợp không đưa lên đầu; because mệnh đề
  // chính duy nhất vẫn đưa lên đầu được.
  assert.equal(checkAssemblyOrder(asm31([
    'Digital records make research easier,',
    'and I see the trend as mainly positive',
    'because it helps relatives understand their shared past.']),
    ['c3', 'c1', 'c2']).ok, false)
  assert.equal(checkAssemblyOrder(asm31([
    'I', 'can see the trend as mainly positive',
    'because it can help relatives understand their shared past.']),
    ['c3', 'c1', 'c2']).ok, true)
  // Without…instead không đưa lên đầu (instead bị bỏ rơi).
  assert.equal(checkAssemblyOrder(asm31([
    'After repeated exposure,', 'they may learn',
    'where messages appear and move past them',
    'without reading the claim, checking prices independently instead.']),
    ['c4', 'c2', 'c3', 'c1']).ok, false)
  // While/as mệnh đề đầy đủ cuối câu đưa lên đầu; serve as không.
  assert.equal(checkAssemblyOrder(asm31([
    'Road safety', 'could improve',
    'as cyclists become more predictable.']),
    ['c3', 'c1', 'c2']).ok, true)
  assert.equal(checkAssemblyOrder(asm31([
    'Parks', 'serve', 'as vital gathering places.']),
    ['c3', 'c1', 'c2']).ok, false)
  // Admittedly/However cuối câu sau mệnh đề chính duy nhất;
  // REOPEN C26: however sau mệnh đề chính + lý do because là
  // tương phản cả lập trường kèm lý do nên được nhận.
  assert.equal(checkAssemblyOrder(asm31([
    'However,', 'I believe', 'universities should explore subjects '
      + 'outside their main discipline.']),
    ['c2', 'c3', 'c1']).ok, true)
  assert.equal(checkAssemblyOrder(asm31([
    'However,', 'I believe the trend is positive',
    'because it improves living standards.']),
    ['c2', 'c3', 'c1']).ok, true)
  // Overall medial sau dấu chấm phẩy và sau chủ ngữ trần.
  assert.equal(checkAssemblyOrder(asm31([
    'Overall,', 'education and health', 'reveal',
    'dimensions of success that economic progress alone misses;',
    'I place education above economic progress']),
    ['c2', 'c3', 'c4', 'c1', 'c5']).ok, true)
  assert.equal(checkAssemblyOrder(asm31([
    'Overall,', 'I', 'largely agree that costs rise']),
    ['c2', 'c1', 'c3']).ok, true)
  // Chip đánh số mọi ô + không tautology trạng ngữ.
  const chipFrame31 = makeFrame(
    'they are [nội dung] better than [nội dung] overall.',
    'they are inherently better than modern games overall.')
  assert.deepEqual(slotChipTexts(chipFrame31),
    ['Ô 1 · trạng ngữ', null])
  assert.equal(numberedFramePattern(chipFrame31),
    'they are [trạng ngữ · ô 1] better than [cụm danh từ bổ nghĩa · ô 2] overall.')
}

/* ---------------- Round-32 guards (audit round 31) ---------------- */
{
  const counts32 = { exampleOpenerBad: 0, exampleGeneralBad: 0,
    concessionMechanismBad: 0, medialNeverthelessBad: 0,
    clozeNounVerbHint: 0, origOrderBad: 0,
    discourseBeforeSubAccepted: 0, howeverFinalAfterSubAccepted: 0,
    whileAlthoughFinalAccepted: 0, twoFrontedAccepted: 0,
    althoughBecauseFinalAccepted: 0, becauseAlthoughFinalAccepted: 0,
    discourseMedialAccepted: 0 }
  // B: For example/For instance mở đầu là Minh họa ở mọi đường
  // (canonical nhánh thay thế không overlay + overlay đã chuẩn hoá).
  for (const entry of canonical.values()) {
    const en = entry.record.en || ''
    if (/^\s*for (example|instance)\b/i.test(en)) {
      const c = classifyRecord(entry.record, null)
      if (c.fn !== 'example' || c.displayTitle !== 'Minh họa') {
        counts32.exampleOpenerBad++
      }
    }
    if (/\bnevertheless\b/i.test(en)
        && !/^\s*nevertheless\b/i.test(en)
        && !detectLinker(en)) counts32.medialNeverthelessBad++
  }
  if (overlay) {
    for (const rec of Object.values(overlay.records)) {
      const en = rec.corrected?.en || ''
      if (/^\s*for (example|instance)\b/i.test(en)
          && (rec.function !== 'example' || rec.title !== 'Minh họa')) {
        counts32.exampleOpenerBad++
      }
      if (rec.function === 'example' && isGeneralClaimExample(en)) {
        counts32.exampleGeneralBad++
      }
      if (rec.function === 'concession'
          && semanticFunctionOverride(en, 'concession')?.fn
            === 'mechanism') counts32.concessionMechanismBad++
      if (rec.cloze?.span && en) {
        const hint = correctClozeHintVi(rec.cloze, en)
        const spanText = rec.cloze.span.text || ''
        const at = en.indexOf(spanText)
        if (at >= 0 && /^Động từ/.test(hint)
            && /\b(requires?|needs?|affects?)\s+$/i
              .test(en.slice(0, at))
            && /^\s+(built|chains|plans|requirements)\b/i
              .test(en.slice(at + spanText.length))) {
          counts32.clozeNounVerbHint++
        }
      }
    }
  }
  // D: quét trật tự thay thế (assembly <= 8 mảnh, hoán vị đầy đủ):
  // từ nối diễn ngôn trước mệnh đề phụ, however cuối sau mệnh đề
  // phụ, while+although xếp chồng cuối đều phải 0; hai adjunct
  // cùng lên đầu / because+although cuối / từ nối medial phải có
  // ca được nhận; although+because cuối (round 34: because dính
  // vào mệnh đề although) phải 0; trật tự gốc luôn được nhận.
  const academic32 = readJson('academic-v2.json')
  const perms32 = a => a.length <= 1 ? [a]
    : a.flatMap((x, i) => perms32(
        [...a.slice(0, i), ...a.slice(i + 1)]).map(r => [x, ...r]))
  for (const prompt of academic32.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart, t.example_en)
          const ids = part.chunks.map(c => c.id)
          if (!checkAssemblyOrder(part, ids).ok) {
            counts32.origOrderBad++
          }
          if (ids.length > 8) continue
          for (const order of perms32(ids)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            const heads = order.map(id =>
              (part.chunks.find(c => c.id === id).text.trim()
                .match(/^(although|even though|while|because|since|however|admittedly|overall|on balance|but)\b/i)
                || [])[1]?.toLowerCase())
            const tail = heads.slice(-2)
            if (tail.includes('although')
                && tail.some(h => h === 'while')
                // REOPEN2: while cố định trong bổ ngữ + although
                // cuối câu nhượng bộ cho cả lập trường là tự nhiên
                // (de92/de102 intro2); chỉ tính xấu khi while là
                // nhóm movable xếp chồng với although.
                && part.movable.some(g => (g.ids || [])
                    .includes(order[order.length - 2]))) {
              counts32.whileAlthoughFinalAccepted++
            }
            for (let i = 1; i < heads.length - 1; i++) {
              if (['however', 'admittedly', 'overall', 'on balance']
                    .includes(heads[i])
                  && ['because', 'although', 'even though', 'but',
                    'while', 'when', 'if'].includes(heads[i + 1])) {
                // Round 33: từ nối sau vị ngữ mệnh đề chính hoàn
                // chỉnh đứng trước adjunct là tự nhiên ("contact
                // is largely positive, on balance, because…");
                // chỉ tính xấu khi mệnh đề chính chưa hoàn chỉnh
                // (sau chủ ngữ/mệnh đề phụ) hoặc trước vế but.
                const prevChunk = part.chunks.find(
                  c => c.id === order[i - 1])
                const frontedStack = ['subordinate_clause',
                    'concession_clause', 'condition_clause']
                    .includes(prevChunk?.role)
                  && order.slice(0, i - 1).every(id =>
                    (part.movable || []).some(g => g.ids.includes(id)))
                // Round 35: overall/on balance sau mệnh đề because
                // hoàn chỉnh, trước although/even though, tổng kết
                // cả lập trường kèm nhượng bộ — không tính xấu.
                // Round 36: cùng lớp sau mệnh đề mục đích so hoàn
                // chỉnh (2025 de84 conclusion: lập trường + so +
                // overall + although).
                const overallBeforeAlthough35 =
                  ['overall', 'on balance'].includes(heads[i])
                  && ['although', 'even though'].includes(heads[i + 1])
                  && prevChunk?.role === 'subordinate_clause'
                  && /^(because|since|so)\b/i.test(
                    String(prevChunk?.text || '').trim())
                if (!overallBeforeAlthough35
                    && ((heads[i + 1] === 'but'
                      && !['overall', 'on balance'].includes(heads[i]))
                    || (['subject_np', 'linker', 'subordinate_clause',
                      'concession_clause', 'condition_clause']
                      .includes(prevChunk?.role) && !frontedStack)
                    || /\b(even|especially|only|simply|merely)\s*,?$/i
                      .test(String(prevChunk?.text || '').trim()))) {
                  counts32.discourseBeforeSubAccepted++
                }
              }
            }
            // Round 36: however cuối sau phán quyết mainly
            // positive/negative + because lý do của phán quyết
            // (#59) tương phản cả phán quyết, không tính xấu.
            const mainlyVerdict36 = /\bI\s+(consider|regard|see|believe)\b[^.;]*\bmainly\s+(positive|negative)\b/i
              .test(part.chunks.map(c => c.text || '').join(' '))
            // REOPEN C26: however cuối sau mệnh đề lý do
            // because/since/as không tính xấu; sau nhượng bộ
            // although/even though vẫn xấu.
            if (heads.at(-1) === 'however'
                && ['although', 'even though']
                  .includes(heads[heads.length - 2])
                && heads[0] !== 'because'
                && !(mainlyVerdict36
                  && heads[heads.length - 2] === 'because')) {
              counts32.howeverFinalAfterSubAccepted++
            }
            if (['although', 'because', 'while', 'when', 'if']
                  .includes(heads[0])
                && ['although', 'because', 'while', 'when', 'if']
                  .includes(heads[1])) counts32.twoFrontedAccepted++
            // Round 37 (D): main > although > because ở stack
            // cuối bị từ chối kể cả sau lập trường ngôi một
            // (because dính vào mệnh đề nhượng bộ); ngoại lệ
            // medial round 36 bị gỡ.
            // FULLREAD #35: although medial before because
            // final, original because-before-although, is a
            // swapped pair of main-clause adjuncts (round35
            // counts it good), not a bad final stack.
            if (tail[0] === 'although' && tail[1] === 'because'
                && [order[order.length - 2], order[order.length - 1]]
                  .every(id => (part.movable || [])
                    .some(g => g.ids.includes(id)))
                && !(ids.indexOf(order[order.length - 1])
                  < ids.indexOf(order[order.length - 2]))) {
              counts32.althoughBecauseFinalAccepted++
            }
            if (tail[0] === 'because' && tail[1] === 'although') {
              counts32.becauseAlthoughFinalAccepted++
            }
            if (heads.some((h, i) => ['however', 'admittedly',
                  'overall', 'on balance'].includes(h)
                && i > 0 && i < heads.length - 1)) {
              counts32.discourseMedialAccepted++
            }
          }
        }
      }
    }
  }
  const bad32 = ['exampleOpenerBad', 'exampleGeneralBad',
    'concessionMechanismBad', 'medialNeverthelessBad',
    'clozeNounVerbHint', 'origOrderBad',
    'discourseBeforeSubAccepted', 'howeverFinalAfterSubAccepted',
    'whileAlthoughFinalAccepted', 'althoughBecauseFinalAccepted']
  if (bad32.some(k => counts32[k] !== 0)
      || counts32.twoFrontedAccepted === 0
      || counts32.becauseAlthoughFinalAccepted === 0
      || counts32.discourseMedialAccepted === 0) {
    fail(`round32 guards ${JSON.stringify(counts32)}`)
  }
  console.log('round32 guards:', counts32)
  // Ca đặt tên round 32.
  assert.equal(deriveRelationToPrev({ section: 'body2', slot: 'b2s1',
    title: 'Luận điểm chính', fn: 'topic_sentence',
    en: 'However, I believe this trend is largely negative because it harms students’ mental health and widens educational inequality.',
    stanceId: 'default', taskType: 'positive_negative',
    intro2En: 'I regard it as a largely negative development.',
    body1Relation: 'reason' }), 'weighing', 'de25 however verdict')
  assert.equal(deriveRelationToPrev({ section: 'body2', slot: 'b2s1',
    title: 'Luận điểm chính', fn: 'topic_sentence',
    en: 'However, profit-driven healthcare creates serious health inequality between rich and poor.',
    stanceId: 'default', taskType: 'outweigh',
    intro2En: 'While private healthcare offers advantages, I believe its disadvantages clearly outweigh the benefits.',
    body1Relation: 'concession' }), 'weighing', 'de90 outweigh')
  assert(classifyRecord({ section: 'body1', title: 'Luận điểm chính',
    en: 'Some advertising undoubtedly creates artificial desires and promotes products of questionable value, but this does not show that doing so is advertising’s main purpose.' },
    { function: 'topic_sentence' }).modifiers.includes('concession'),
    'de12 concession modifier')
  assert.equal(semanticFunctionOverride(
    'Minimum training, licensing, weather rules and equipment standards reduce preventable risk and stop inexperienced operators from exposing participants to unreasonable danger.',
    'concession').fn, 'mechanism', 'de49 concession mechanism')
  assert.equal(assembleChunkText(
    ['climate change', 'overall,', 'is a broad economic risk.'],
    'Overall, climate change is a broad economic risk.'),
    'Climate change, overall, is a broad economic risk.',
    'de86 overall medial commas')
  // Integrator: overall cuối mệnh đề trong câu gốc không bị
  // chèn dấu phẩy trước (assemblyRenderMissing 13).
  assert.equal(assembleChunkText(
    ['If postponing parenthood leads to fewer births overall,',
     'it', 'can contribute',
     'to population ageing and a smaller future workforce.'],
    'If postponing parenthood leads to fewer births overall, '
    + 'it can contribute to population ageing and a smaller '
    + 'future workforce.'),
    'If postponing parenthood leads to fewer births overall, '
    + 'it can contribute to population ageing and a smaller '
    + 'future workforce.',
    'de106 overall clause-final, no comma inserted')
  const asm32 = (texts, movable = []) => ({
    chunks: texts.map((text, i) => ({ id: `c${i + 1}`, text,
      role: i === 1 ? 'subject_np' : 'main_clause' })),
    precedence: [], movable, equivalent: [] })
  assert(checkAssemblyOrder(asm32(['Overall,',
    'for business generally,', 'the opportunities',
    'outweigh the harm.']), ['c2', 'c1', 'c3', 'c4']).ok,
    'de86 For business generally, overall, phải được nhận')
  assert(makeFrame(
    'day centres provide company, meals and basic [nội dung] checks.',
    'day centres provide company, meals and basic health checks.')
    .pattern.includes('[danh từ bổ nghĩa]'), 'de109 health modifier')
  assert(makeFrame(
    'Overall, enough security to reduce financial [nội dung] is necessary.',
    'Overall, enough security to reduce financial anxiety is necessary.')
    .pattern.includes('[danh từ đầu cụm tân ngữ]'),
    'de8 anxiety object')
  assert(correctClozeHintVi({ span: { start: 72, end: 77,
      text: 'trust' },
    hintVi: 'Động từ kết hợp với “built” trong câu mẫu.' },
    'Coordinated action must therefore begin before a crisis, which requires trust built through good relations.')
    .startsWith('Danh từ làm tân ngữ'), 'de108 trust noun')
}

/* ---------------- Round-33 guards (audit round 32 D) ---------------- */
{
  const counts33 = { asEvidenceMovable: 0, discourseStackedAccepted: 0,
    discourseThanAccepted: 0, medialVerbAccepted: 0,
    chipYearSubject: 0, chipContactSubject: 0 }
  const academic33 = readJson('academic-v2.json')
  const perms33 = a => a.length <= 1 ? [a]
    : a.flatMap((x, i) => perms33(
        [...a.slice(0, i), ...a.slice(i + 1)]).map(r => [x, ...r]))
  for (const prompt of academic33.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart, t.example_en)
          const byId33 = id => part.chunks.find(c => c.id === id)
          for (const group of part.movable || []) {
            const text = (group.ids || [])
              .map(id => byId33(id)?.text || '').join(' ').trim()
            if (/^as\s+[a-z-]+\s+(that|of)\b/i.test(text)) {
              counts33.asEvidenceMovable++
            }
          }
          const ids = part.chunks.map(c => c.id)
          if (ids.length > 8) continue
          for (const order of perms33(ids)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            order.forEach((id, i) => {
              const text = String(byId33(id)?.text || '').trim()
              if (!/^(overall|on balance|however|admittedly|nevertheless),?$/i
                  .test(text) || i === 0 || i === order.length - 1) {
                return
              }
              const prev = byId33(order[i - 1])
              const next = byId33(order[i + 1])
              const nextText = String(next?.text || '').trim()
              if (/^(even so|nevertheless|however|admittedly|overall|on balance|all things considered|in contrast|by contrast|on the other hand|for example|for instance)\b/i
                  .test(nextText)) {
                counts33.discourseStackedAccepted++
              }
              const prevText = String(prev?.text || '').trim()
              const tail = prevText.match(
                /\b(that|who|which|than)\s+([^,;]+)$/i)
              if (prev?.role === 'subject_np' && tail
                  && tail.index > 0
                  && !/^(for|in|on|at|with|from|of|to|by)\b/i
                    .test(tail[2].trim())
                  && !/\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|cannot)\b/i
                    .test(tail[2])
                  && next?.role === 'verb_phrase') {
                counts33.discourseThanAccepted++
              }
              if (prev?.role === 'verb_phrase') {
                counts33.medialVerbAccepted++
              }
            })
          }
        }
      }
    }
  }
  if (overlay) {
    for (const rec of Object.values(overlay.records)) {
      const en = rec.corrected?.en || ''
      const frame = rec.frame
      if (!frame || !en) continue
      const texts = alignedSlotTexts(frame.pattern || '', en) || []
      ;(frame.slots || []).forEach((slot, i) => {
        const text = String(texts[i] || '').trim().toLowerCase()
        if (slot.labelVi !== 'cụm danh từ chủ ngữ') return
        if (text === 'year'
            && /\b(testing|requiring)\b[^.]*\b(each|every)\s+year\b/i
              .test(en)) counts33.chipYearSubject++
        if (text === 'contact'
            && /\b(increasing|expanding)\s+(global|international)\s+contact\b/i
              .test(en)) counts33.chipContactSubject++
      })
    }
  }
  if (counts33.asEvidenceMovable || counts33.discourseStackedAccepted
      || counts33.discourseThanAccepted || counts33.chipYearSubject
      || counts33.chipContactSubject
      || counts33.medialVerbAccepted === 0) {
    fail(`round33 guards ${JSON.stringify(counts33)}`)
  }
  console.log('round33 guards:', counts33)
  // Ca đặt tên round 33: medial tự nhiên sau động từ/bổ ngữ phải
  // được nhận; as-evidence dangling, however trước even so và
  // however trong than-clause phải bị từ chối.
  const asm33 = (texts, roles) => ({
    chunks: texts.map((text, i) => ({ id: `c${i + 1}`,
      role: roles[i], text })),
    precedence: [], movable: [], equivalent: [] })
  const medial33 = [
    [['Overall,', 'I', 'agree', 'that costs rise.'],
      ['linker', 'subject_np', 'verb_phrase', 'that_clause'],
      ['c2', 'c3', 'c1', 'c4'], 'I agree overall that'],
    [['On balance,', 'schools', 'are well placed',
      'to teach recycling.'],
      ['linker', 'subject_np', 'verb_phrase', 'adverbial'],
      ['c2', 'c3', 'c1', 'c4'], 'well placed on balance to'],
    [['However,', 'I', 'believe', 'libraries remain valuable.'],
      ['linker', 'subject_np', 'verb_phrase', 'complement'],
      ['c2', 'c3', 'c1', 'c4'], 'I believe however'],
    [['Overall,', 'roles', 'should be open', 'to any applicant.'],
      ['linker', 'subject_np', 'verb_phrase', 'prepositional_phrase'],
      ['c2', 'c3', 'c1', 'c4'], 'open overall to'],
    [['Overall,', 'enough security', 'is', 'necessary.'],
      ['linker', 'subject_np', 'verb_phrase', 'complement'],
      ['c2', 'c3', 'c1', 'c4'], 'is overall necessary'],
    [['Overall,', 'cooperation', 'should reinforce',
      'each other because costs shift.'],
      ['linker', 'subject_np', 'verb_phrase', 'complement'],
      ['c2', 'c3', 'c1', 'c4'], 'reinforce overall because'],
  ]
  for (const [texts, roles, order, name] of medial33) {
    assert(checkAssemblyOrder(asm33(texts, roles), order).ok, name)
  }
  assert(!checkAssemblyOrder(asm33(
    ['The popularity of fashion', 'is presented',
      'as evidence that people copy one another.'],
    ['subject_np', 'verb_phrase', 'prepositional_phrase']),
    ['c3', 'c1', 'c2']).ok, 'de99 as-evidence dangling')
  assert(checkAssemblyOrder(asm33(
    ['However,', 'fertility risks', 'change with age,',
      'so postponement can reduce time;',
      'even so, stability can outweigh this drawback.'],
    ['linker', 'subject_np', 'complement', 'main_clause',
      'main_clause']),
    ['c2', 'c1', 'c3', 'c4', 'c5']).ok,
    'de23 however medial sau chủ ngữ')
  assert(!checkAssemblyOrder(asm33(
    ['However,', 'fertility risks', 'change with age,',
      'so postponement can reduce time;',
      'even so, stability can outweigh this drawback.'],
    ['linker', 'subject_np', 'complement', 'main_clause',
      'main_clause']),
    ['c2', 'c3', 'c4', 'c1', 'c5']).ok,
    'de23 however trước even so')
  assert(!checkAssemblyOrder(asm33(
    ['Admittedly,', 'growth often overwhelms systems faster than authorities',
      'can expand', 'them.'],
    ['linker', 'subject_np', 'verb_phrase', 'complement']),
    ['c2', 'c1', 'c3', 'c4']).ok, 'de119 however/admittedly than-clause')
  assert.equal(makeFrame(
    'testing every driver each [nội dung] creates costs.',
    'testing every driver each year creates costs.')
    .slots[0].labelVi, 'danh từ đầu cụm chỉ thời gian', 'chip year')
  assert.equal(makeFrame(
    'increasing global [nội dung] threatens traditions.',
    'increasing global contact threatens traditions.')
    .slots[0].labelVi, 'danh từ đầu cụm chủ ngữ', 'chip contact')
  // Stacked comma: dạng medial có dấu phẩy hai phía khi ghép,
  // không xếp chồng với dấu phẩy của mảnh trước.
  assert.equal(assembleChunkText(
    ['Schools are well placed', 'on balance,', 'to teach recycling.'],
    'On balance, schools are well placed to teach recycling.'),
    'Schools are well placed, on balance, to teach recycling.',
    'stacked comma medial')
  assert.equal(assembleChunkText(
    ['growth outweighs the drawbacks,', 'on balance'],
    'On balance, growth outweighs the drawbacks.'),
    'Growth outweighs the drawbacks, on balance.',
    'stacked comma final')
}

/* ---------------- Round-34 guards (audit round 28 D/E/F) ---------------- */
{
  const counts34 = { finalStackBadAccepted: 0,
    althoughSemiAccepted: 0, forExampleBeforeSubAccepted: 0,
    discourseAfterDiscourseAccepted: 0, strandedPrepAccepted: 0,
    beIngObjectAccepted: 0, gerundIncompleteAccepted: 0,
    howeverBeforeButAccepted: 0, origOrderBad: 0,
    alignedEmpty: 0, clozeTargetBlankBad: 0,
    clozeFrameBlankBad: 0, chipGoodAdj: 0, chipPeakAdj: 0,
    chipPeopleModifier: 0, chipPossessiveGeneric: 0,
    chipNounSuffixAdj: 0, howeverFinalVariantOffered: 0,
    conclusionSubordinateMovable: 0,
    forExampleMedialAccepted: 0,
    howeverMedialAfterFrontedBecause: 0,
    overallBeforeButAccepted: 0, particleRestored: 0,
    listRestored: 0 }
  const academic34 = readJson('academic-v2.json')
  // Chỉ xét trật tự khả thi (mảnh cố định giữ thứ tự, nhóm movable
  // liên tục): mọi trật tự được checker nhận đều thuộc lớp này,
  // quét hoán vị đầy đủ chỉ tốn thời gian vào trật tự chắc chắn sai.
  const plausible34 = part => {
    const ids = part.chunks.map(c => c.id)
    const groups = (part.movable || []).map(g => g.ids || [])
    const movIds = new Set(groups.flat())
    const fixed = ids.filter(id => !movIds.has(id))
    const out = [], seen = new Set()
    const rec = (fi, remaining, acc) => {
      if (fi === fixed.length && !remaining.length) {
        const key = acc.join()
        if (!seen.has(key)) { seen.add(key); out.push([...acc]) }
        return
      }
      if (fi < fixed.length) rec(fi + 1, remaining, [...acc, fixed[fi]])
      remaining.forEach((g, i) => rec(fi,
        remaining.filter((_, j) => j !== i), [...acc, ...g]))
    }
    rec(0, groups, [])
    return out
  }
  const head34 = text => (String(text || '').trim()
    .match(/^(although|even though|even if|even when|while|when|where|if|once|because|since|unless|whereas|as|however|admittedly|nevertheless|overall|on balance|for example|for instance|but)\b/i)
    || [])[1]?.toLowerCase() || ''
  const badFinalPair34 = (a, b) =>
    (['although', 'even though', 'while', 'when', 'if', 'even if', 'as', 'once']
        .includes(a) && ['because', 'since'].includes(b))
    || (['as', 'although', 'while', 'when', 'once'].includes(a)
        && ['even if', 'if'].includes(b))
    || (a === 'if' && b === 'even though')
    || (a === 'even though' && b === 'if')
    || (a === 'when' && b === 'although')
    || (a === 'once'
      && ['even though', 'although', 'while', 'whereas', 'when']
        .includes(b))
  const discourseFinalSafe34 = rest => !/[;:]/.test(rest)
    && !/\b(because|although|even though|while|when|if|since|unless|whereas)\b/i
      .test(rest)
    && !/,\s*(?:as|but|so|yet)\b/i.test(rest)
    && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
  for (const prompt of academic34.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart, t.example_en)
          const byId34 = id => part.chunks.find(c => c.id === id)
          const ids = part.chunks.map(c => c.id)
          if (!checkAssemblyOrder(part, ids).ok) {
            counts34.origOrderBad++
          }
          const movableIds34 = new Set((part.movable || [])
            .flatMap(g => g.ids || []))
          // O2: derivation không chào dạng final của however khi
          // however cuối câu dính vào mệnh đề phụ/vế thứ hai, và
          // không chào mệnh đề phụ lên đầu câu In conclusion.
          for (const group of part.movable || []) {
            const gids = group.ids || []
            const gtext = gids.map(id => byId34(id)?.text || '')
              .join(' ').trim()
            if (gids.length === 1 && part.chunks[0]?.id === gids[0]
                && /^however\s*,?$/i.test(gtext)) {
              const form = (group.variants || group.forms)?.[gids[0]]
              const rest = part.chunks.slice(1)
                .map(c => c.text || '').join(' ')
              // REOPEN C26: dạng final được chào khi phần còn
              // lại là mệnh đề chính + lý do because/since/as
              // (không chấm phẩy/hai chấm/but/nhượng bộ/điều kiện).
              const reasonFinalSafe44 = !/[;:]/.test(rest)
                && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
                  .test(rest)
                && !/\b(although|even though|while|whereas|if|unless)\b/i
                  .test(rest)
                && (/\b(because|since)\b/i.test(rest)
                  || /,\s*as\s+[a-z]/i.test(rest))
                && !/\b(overall|on balance)\s*[.!?]?$/i
                  .test(rest.trim())
              if ((form?.final || form?.end)
                  && !discourseFinalSafe34(rest)
                  && !reasonFinalSafe44) {
                counts34.howeverFinalVariantOffered++
              }
            }
            if (/^\s*(in conclusion|to conclude|in summary|to sum up)\b/i
                  .test(String(part.chunks[0]?.text || ''))
                && part.chunks[0]?.id !== gids[0]
                // REOPEN4: although/even-though concession in a
                // conclusion (de110-2025, rechunked whole) is
                // natural in both positions; reason/time/
                // condition subordinates stay bad here.
                && /^(even if|because|since|when|while|if|unless|whereas|as)\b/i
                  .test(gtext)) {
              counts34.conclusionSubordinateMovable++
            }
          }
          if (ids.length > 8) continue
          const relevant34 = (part.movable || []).some(group =>
            head34((group.ids || [])
              .map(id => byId34(id)?.text || '').join(' ')))
            || part.chunks.some(c => /;/.test(c.text || ''))
          if (!relevant34) continue
          for (const order of plausible34(part)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            const heads = order.map(id => head34(byId34(id)?.text))
            // Hai mệnh đề phụ movable xếp chồng cuối câu theo
            // chiều dính phạm vi (although+because, as+even if…)
            const tailIds = []
            for (let i = order.length - 1; i >= 0; i--) {
              if (!movableIds34.has(order[i])) break
              tailIds.unshift(order[i])
            }
            const tailHeads = []
            const tailGroups34 = []
            for (const id of tailIds) {
              const group = (part.movable || [])
                .find(g => (g.ids || []).includes(id))
              if (group && group.ids[0] === id) {
                tailHeads.push(head34(byId34(id)?.text))
                tailGroups34.push(group)
              }
            }
            // Round 37 (D): main > concession > because stack
            // cuối bị từ chối, không còn ngoại lệ medial.
            for (let i = 0; i + 1 < tailHeads.length; i++) {
              const ifSince34 = tailHeads[i] === 'if'
                && tailHeads[i + 1] === 'since'
                && ids.indexOf(order.find(id =>
                    /^since\b/i.test(byId34(id)?.text || '')))
                  < ids.indexOf(order.find(id =>
                    /^if\b/i.test(byId34(id)?.text || '')))
              // FULLREAD #35: although medial before because
              // final with original because-before-although
              // order is a swapped pair of main-clause adjuncts,
              // not a bad final stack (see language-lab.js).
              const althoughBecauseSwap34 =
                ['although', 'even though', 'while']
                  .includes(tailHeads[i])
                && ['because', 'since'].includes(tailHeads[i + 1])
                && (() => {
                  const concGroup = tailGroups34[i]
                  const reasonGroup = tailGroups34[i + 1]
                  return concGroup && reasonGroup
                    && (ids.indexOf(reasonGroup.ids[0])
                      < ids.indexOf(concGroup.ids[0])
                      // CONFIRM10 C26: cặp while+because đuôi đúng
                      // thứ tự gốc liền nhau (de92) không phải stack
                      // xấu khi although medial đầu câu làm alt-order.
                      || ids.indexOf(reasonGroup.ids[0])
                        === ids.indexOf(
                          concGroup.ids[concGroup.ids.length - 1]) + 1)
                })()
              if (!ifSince34 && !althoughBecauseSwap34
                  && badFinalPair34(tailHeads[i], tailHeads[i + 1])) {
                counts34.finalStackBadAccepted++
              }
            }
            order.forEach((id, i) => {
              const chunk = byId34(id)
              const text = String(chunk?.text || '').trim()
              const head = heads[i]
              const prev = byId34(order[i - 1])
              const next = byId34(order[i + 1])
              const prevText = String(prev?.text || '').trim()
              const nextText = String(next?.text || '').trim()
              if (['although', 'even though'].includes(head)
                  && order.slice(i + 1)
                    .every(x => movableIds34.has(x))
                  && order.slice(0, i).some(x =>
                    /;/.test(String(byId34(x)?.text || '')))) {
                counts34.althoughSemiAccepted++
              }
              if (!movableIds34.has(id)) return
              if (['for example', 'for instance'].includes(head)
                  && i > 0 && i < order.length - 1) {
                if (/^(although|even though|even if|while|when|unless|whereas|but)\b/i
                    .test(nextText)) {
                  counts34.forExampleBeforeSubAccepted++
                } else if (prev?.role === 'subject_np') {
                  counts34.forExampleMedialAccepted++
                }
              }
              if (!['overall', 'on balance', 'however', 'admittedly',
                  'nevertheless'].includes(head)
                  || i === 0 || i === order.length - 1) return
              if (/\b(overall|however|on balance|admittedly|nevertheless)\s*,?$/i
                  .test(prevText)) {
                counts34.discourseAfterDiscourseAccepted++
              }
              if (prev?.role === 'verb_phrase') {
                const prevWord = (prevText.replace(/[,;:]+$/, '')
                  .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
                if (['from', 'to', 'for', 'with', 'on', 'in', 'at',
                    'of', 'by', 'into', 'against', 'over', 'under',
                    'through', 'between', 'among', 'about', 'towards',
                    'toward'].includes(prevWord)) {
                  counts34.strandedPrepAccepted++
                }
                if (/\b(am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+ing$/i
                      .test(prevText.replace(/[,;:]+$/, ''))
                    && next?.role === 'complement'
                    && !/^(because|although|while|when|if|to|for|with|in|on|at|by)\b/i
                      .test(nextText)) {
                  counts34.beIngObjectAccepted++
                }
                const beforePrev = byId34(order[i - 2])
                if ((/^[a-z]+(ed|en)$/i.test(prevText)
                      || /^(found|known|located|based|made|given|taken|built|written|chosen|shown|seen|done|set|put|left|kept|held|brought|taught|sold|bought|sent|spent|lost|won|grown|drawn|broken|spoken|driven|hidden|forgotten|born|paid|met|led|read)$/i
                        .test(prevText))
                    && beforePrev?.role === 'subject_np'
                    && /^[a-z]+ing\b/i
                      .test(String(beforePrev.text || ''))) {
                  counts34.gerundIncompleteAccepted++
                }
              }
              if (prev?.role === 'subject_np'
                  && /^[a-z]+ing\b/i.test(prevText)
                  && next?.role === 'verb_phrase'
                  && (/^[a-z]+(ed|en)$/i.test(nextText)
                    || /^(found|known|located|based|made|given|taken|built|written|chosen|shown|seen|done|set|put|left|kept|held|brought|taught|sold|bought|sent|spent|lost|won|grown|drawn|broken|spoken|driven|hidden|forgotten|born|paid|met|led|read)$/i
                      .test(nextText))) {
                counts34.gerundIncompleteAccepted++
              }
              if (/^but\b/i.test(nextText)) {
                if (['overall', 'on balance'].includes(head)) {
                  counts34.overallBeforeButAccepted++
                } else {
                  counts34.howeverBeforeButAccepted++
                }
              }
              if (head === 'however' && prev?.role === 'subject_np'
                  && heads[0] === 'because') {
                counts34.howeverMedialAfterFrontedBecause++
              }
            })
          }
        }
      }
    }
  }
  if (overlay) {
    for (const rec of Object.values(overlay.records)) {
      const en = rec.corrected?.en || ''
      const frame = rec.frame
      if (frame && en) {
        if (/\]\s+(away|back)\s+(from|with|to)\b/i
            .test(frame.pattern || '')) counts34.particleRestored++
        if (/\],\s+[a-z][a-z'-]*,\s+and\b/i
            .test(frame.pattern || '')) counts34.listRestored++
        const texts = alignedSlotTexts(frame.pattern || '', en) || []
        ;(frame.slots || []).forEach((slot, i) => {
          const text = String(texts[i] || '').trim()
          if (!text && frame.kind !== 'outline'
              && texts.length === (frame.slots || []).length) {
            counts34.alignedEmpty++
          }
          const lower = text.toLowerCase()
          if (lower === 'good'
              && /\bthan\s+good\b/i.test(en)
              && slot.labelVi === 'tính từ bổ nghĩa') {
            counts34.chipGoodAdj++
          }
          if (lower === 'peak'
              && slot.labelVi === 'tính từ bổ nghĩa') {
            counts34.chipPeakAdj++
          }
          if (lower === 'people'
              && slot.labelVi === 'danh từ bổ nghĩa'
              && /\bwhat\s+people\s+buy\b/i.test(en)) {
            counts34.chipPeopleModifier++
          }
          if (/^[a-z]+'s$/i.test(text)
              && ['nội dung', 'danh từ bổ nghĩa']
                .includes(slot.labelVi)) {
            counts34.chipPossessiveGeneric++
          }
          if (/^[a-z]+(tion|sion|ness|ment|ity|ance|ence|ism|ship|hood)$/i
                .test(text)
              // REOPEN2: freelance là tính từ thật dù đuôi -ance.
              && text.toLowerCase() !== 'freelance'
              && slot.labelVi === 'tính từ bổ nghĩa') {
            counts34.chipNounSuffixAdj++
          }
        })
        if (rec.cloze?.span && spanIsSafe(en, rec.cloze.span)) {
          const maskedFrame = maskClozeAnswers(
            numberedFramePattern(frame), rec.cloze,
            { en, targetOrdinal: true })
          if ((maskedFrame.match(/____/g) || []).length > 1) {
            counts34.clozeFrameBlankBad++
          }
        }
      }
      if (rec.cloze?.span && en && spanIsSafe(en, rec.cloze.span)) {
        const masked = maskClozeAnswers(en, rec.cloze,
          { en, targetOnly: true })
        if ((masked.match(/____/g) || []).length !== 1) {
          counts34.clozeTargetBlankBad++
        }
      }
    }
  }
  const bad34 = ['finalStackBadAccepted', 'althoughSemiAccepted',
    'forExampleBeforeSubAccepted', 'discourseAfterDiscourseAccepted',
    'strandedPrepAccepted', 'beIngObjectAccepted',
    'gerundIncompleteAccepted', 'howeverBeforeButAccepted',
    'origOrderBad', 'alignedEmpty', 'clozeTargetBlankBad',
    'clozeFrameBlankBad', 'chipGoodAdj', 'chipPeakAdj',
    'chipPeopleModifier', 'chipPossessiveGeneric',
    'chipNounSuffixAdj', 'howeverFinalVariantOffered',
    'conclusionSubordinateMovable']
  if (bad34.some(k => counts34[k] !== 0)
      || counts34.forExampleMedialAccepted === 0
      || counts34.howeverMedialAfterFrontedBecause === 0
      || counts34.overallBeforeButAccepted === 0
      || counts34.particleRestored === 0
      || counts34.listRestored === 0) {
    fail(`round34 guards ${JSON.stringify(counts34)}`)
  }
  console.log('round34 guards:', counts34)

  // Ca đặt tên round 34: trật tự thay thế hai chiều.
  const asm34 = (chunks, movableIds) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') || text.endsWith('.')
          ? text : `${text},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }),
    equivalent: [] })
  const forExample34 = asm34([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'A technician who completes an apprenticeship'],
    ['c3', 'verb_phrase', 'can be earning'],
    ['c4', 'complement', 'experience'],
    ['c5', 'subordinate_clause',
      'while a classmate is still accumulating student debt.'],
  ], ['c1', 'c5'])
  assert(checkAssemblyOrder(forExample34,
    ['c2', 'c1', 'c3', 'c4', 'c5']).ok,
    'for example medial sau chủ ngữ phải được nhận')
  assert(!checkAssemblyOrder(forExample34,
    ['c2', 'c3', 'c4', 'c1', 'c5']).ok,
    'for example trước while phải bị từ chối')
  const becauseHowever34 = asm34([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'disagree'],
    ['c4', 'subordinate_clause',
      'because young offenders need a different response.'],
  ], ['c1', 'c4'])
  assert(checkAssemblyOrder(becauseHowever34,
    ['c4', 'c2', 'c1', 'c3']).ok,
    'Because…, I, however, disagree phải được nhận')
  // Round 35: Because…, however, I disagree là tự nhiên (however
  // tương phản đoạn trước, because là lý do của lập trường); round
  // 34 từ chối lớp này nên trật tự tự nhiên bị chấm sai.
  assert(checkAssemblyOrder(becauseHowever34,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'Because…, however, I disagree phải được nhận')
  assert(checkAssemblyOrder(becauseHowever34,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'REOPEN C26 however cuối sau because lý do phải được nhận')
  const overallBut34 = asm34([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'main_clause',
      'Audiences benefit from international content'],
    ['c3', 'main_clause',
      'but strong domestic production is still necessary.'],
  ], ['c1'])
  assert(checkAssemblyOrder(overallBut34, ['c2', 'c1', 'c3']).ok,
    'content, overall, but phải được nhận')
  const howeverBut34 = asm34([
    ['c1', 'linker', 'However,'],
    ['c2', 'main_clause',
      'Audiences benefit from international content'],
    ['c3', 'main_clause',
      'but strong domestic production is still necessary.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(howeverBut34, ['c2', 'c1', 'c3']).ok,
    'content, however, but phải bị từ chối')
  const strandedPrep34 = asm34([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'Audiences'],
    ['c3', 'verb_phrase', 'benefit from'],
    ['c4', 'complement', 'international content.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(strandedPrep34,
    ['c2', 'c3', 'c1', 'c4']).ok,
    'benefit from, overall, content phải bị từ chối')
  assert(checkAssemblyOrder(strandedPrep34,
    ['c2', 'c1', 'c3', 'c4']).ok,
    'Audiences, overall, benefit phải được nhận')
  const beIng34 = asm34([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'Climate pressures'],
    ['c3', 'verb_phrase', 'are driving'],
    ['c4', 'complement', 'animal populations down.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(beIng34, ['c2', 'c3', 'c1', 'c4']).ok,
    'are driving, overall, populations phải bị từ chối')
  const stacking34 = asm34([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'believe'],
    ['c4', 'complement', 'this trend is negative overall'],
    ['c5', 'prepositional_phrase', 'for many communities.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(stacking34,
    ['c2', 'c3', 'c4', 'c1', 'c5']).ok,
    'negative overall however phải bị từ chối')
  const gerund34 = asm34([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np',
      'Replacing a distinctive market with the same chain outlets'],
    ['c3', 'verb_phrase', 'found'],
    ['c4', 'complement',
      'elsewhere removes a place tied to local routines.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(gerund34, ['c2', 'c1', 'c3', 'c4']).ok,
    'however trong chủ ngữ gerund chưa trọn phải bị từ chối')
  assert(!checkAssemblyOrder(gerund34, ['c2', 'c3', 'c1', 'c4']).ok,
    'however sau phân từ found phải bị từ chối')
  // Round 34 integrator (2025 de86): chủ ngữ gerund trọn vẹn +
  // động từ thường ngôi ba + although movable chứa trợ động từ
  // không phải dangling participle; for example medial tự nhiên.
  const gerundSubject34 = asm34([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np',
      'covering the full tuition of a qualified student from a '
      + 'low-income family'],
    ['c3', 'verb_phrase', 'removes'],
    ['c4', 'complement', 'the fee barrier to enrolment,'],
    ['c5', 'concession_clause',
      'although help with living costs may still be needed.'],
  ], ['c1', 'c5'])
  assert(checkAssemblyOrder(gerundSubject34,
    ['c2', 'c1', 'c3', 'c4', 'c5']).ok,
    'for example medial sau chủ ngữ gerund trọn phải được nhận')
  // Round 34 integrator (2025 de2 intro2): nhóm movable because
  // hai mảnh bị tách/đảo ở cuối câu phải bị từ chối và checker
  // phải kết thúc (vòng lặp finalHeads34 cũ lặp vô hạn ở đây).
  const splitBecause34 = {
    chunks: [
      { id: 'c1', role: 'subject_np', text: 'I' },
      { id: 'c2', role: 'verb_phrase',
        text: 'completely disagree' },
      { id: 'c3', role: 'that_clause',
        text: 'that traditional games are inherently better,' },
      { id: 'c4', role: 'subordinate_clause',
        text: 'because modern games can develop digital and '
          + 'strategic abilities relevant to contemporary life' },
      { id: 'c5', role: 'verb_phrase',
        text: 'and can provide adaptive, individualised practice '
          + 'that traditional formats rarely offer.' },
    ],
    // Trạng thái sau derivation: cặp precedence dính mảnh
    // movable đã được gỡ (addGroup trong deriveMovableAdjuncts).
    precedence: [['c1', 'c2'], ['c2', 'c3']],
    movable: [{ ids: ['c4', 'c5'], variants: {
      c4: { initial: 'Because modern games can develop digital '
              + 'and strategic abilities relevant to '
              + 'contemporary life',
            final: 'because modern games can develop digital '
              + 'and strategic abilities relevant to '
              + 'contemporary life' },
      c5: { initial: 'and can provide adaptive, individualised '
              + 'practice that traditional formats rarely offer,',
            final: 'and can provide adaptive, individualised '
              + 'practice that traditional formats rarely offer' },
    } }],
    equivalent: [] }
  assert(!checkAssemblyOrder(splitBecause34,
    ['c1', 'c2', 'c3', 'c5', 'c4']).ok,
    'because hai mảnh đảo thứ tự phải bị từ chối, không treo')
  assert(checkAssemblyOrder(splitBecause34,
    ['c4', 'c5', 'c1', 'c2', 'c3']).ok,
    'because hai mảnh đưa lên đầu phải được nhận')
  const althoughSemi34 = asm34([
    ['c1', 'concession_clause',
      'Although narrowing income gaps can reduce hardship,'],
    ['c2', 'main_clause',
      'I largely disagree that it is the best route;'],
    ['c3', 'main_clause',
      'reliable public services address wider needs.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(althoughSemi34, ['c2', 'c3', 'c1']).ok,
    'although cuối sau dấu chấm phẩy phải bị từ chối')
  assert.equal((deriveMovableAdjuncts(althoughSemi34).movable || [])
    .length, 0, 'although qua dấu chấm phẩy không movable')
  const asEvenIf34 = asm34([
    ['c1', 'subordinate_clause', 'As more people need such care,'],
    ['c2', 'main_clause', 'demand for care can grow'],
    ['c3', 'subordinate_clause',
      'even if a prevention programme reduces some risks.'],
  ], ['c1', 'c3'])
  assert(!checkAssemblyOrder(asEvenIf34, ['c2', 'c1', 'c3']).ok,
    'as + even if xếp chồng cuối phải bị từ chối')
  assert(checkAssemblyOrder(asEvenIf34, ['c2', 'c3', 'c1']).ok,
    'even if + as xếp chồng cuối phải được nhận')
  // Dấu phẩy hai phía khi ghép từ nối medial trước adjunct.
  assert.equal(assembleChunkText(
    ['I disagree with treating young offenders as adults',
      'however,', 'because their stage requires a different response.'],
    'However, I disagree because their stage requires a response.'),
    'I disagree with treating young offenders as adults, however, '
      + 'because their stage requires a different response.',
    'however trước because phải có dấu phẩy hai phía')
  assert.equal(assembleChunkText(
    ['I completely agree that cycling improves road safety',
      'overall,', 'because it keeps drivers alert.'],
    'Overall, I completely agree because it keeps drivers alert.'),
    'I completely agree that cycling improves road safety, overall, '
      + 'because it keeps drivers alert.',
    'overall trước because phải có dấu phẩy hai phía')
  assert.equal(assembleChunkText(
    ['A technician who completes an apprenticeship', 'for example,',
      'can be earning experience.'],
    'For example, a technician can be earning experience.'),
    'A technician who completes an apprenticeship, for example, '
      + 'can be earning experience.',
    'for example medial phải có dấu phẩy hai phía')
  // Round 34 finisher: however trần cuối câu sau because đưa lên
  // đầu phải có dấu phẩy; overall trạng ngữ cuối câu gốc thì không.
  assert.equal(assembleChunkText(
    ['Because their stage requires a different response,',
      'I disagree with treating young offenders as adults',
      'However,'],
    'However, I disagree with treating young offenders as adults '
      + 'because their stage requires a different response.'),
    'Because their stage requires a different response, I disagree '
      + 'with treating young offenders as adults, however.',
    'however cuối câu phải có dấu phẩy trước')
  assert.equal(assembleChunkText(
    ['Building more roads is the best way to reduce congestion',
      'overall.'],
    'Building more roads is the best way to reduce congestion '
      + 'overall.'),
    'Building more roads is the best way to reduce congestion '
      + 'overall.',
    'overall trạng ngữ cuối câu gốc không thêm dấu phẩy')
  const feIncomplete34 = asm34([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np',
      'a town that redesigns a junction and enforces its speed'],
    ['c3', 'verb_phrase', 'limits'],
    ['c4', 'complement', 'consistently can reduce serious crashes.'],
  ], ['c1'])
  assert(!checkAssemblyOrder(feIncomplete34,
    ['c2', 'c1', 'c3', 'c4']).ok,
    'for example chen giữa speed limits phải bị từ chối')
  const feComplete34 = asm34([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'A technician who completes an apprenticeship'],
    ['c3', 'verb_phrase', 'can be earning'],
    ['c4', 'complement', 'experience.'],
  ], ['c1'])
  assert(checkAssemblyOrder(feComplete34,
    ['c2', 'c1', 'c3', 'c4']).ok,
    'for example sau chủ ngữ trọn phải được nhận')
  // Khung/cloze/chip đặt tên.
  const innovation34 = makeFrame(
    'Strong research skills also support [nội dung] in [nội dung], '
      + '[nội dung] and [nội dung], which drives development.',
    'Strong research skills also support innovation in medicine, '
      + 'energy and technology, which drives development.')
  assert.deepEqual(alignedSlotTexts(innovation34.pattern,
    'Strong research skills also support innovation in medicine, '
      + 'energy and technology, which drives development.'),
    ['innovation', 'medicine', 'energy', 'technology'],
    'alignment không cắt innovation thành novation')
  const clozeEn34 = 'While imprisonment is necessary for serious '
    + 'crimes, I believe alternative punishments are more effective '
    + 'for less serious offences.'
  const cloze34 = { span: {
      start: clozeEn34.indexOf(' for ') + 1,
      end: clozeEn34.indexOf(' for ') + 4, text: 'for' },
    answers: ['for'],
    hintVi: 'Giới từ cố định đi với “necessary” trong câu này.' }
  assert.equal(maskClozeAnswers(clozeEn34, cloze34,
    { en: clozeEn34, targetOnly: true }),
    'While imprisonment is necessary ____ serious crimes, I believe '
      + 'alternative punishments are more effective for less '
      + 'serious offences.',
    'cloze chỉ che đúng lần xuất hiện đích')
  assert.equal((maskClozeAnswers(clozeEn34, cloze34,
    { en: clozeEn34, targetOrdinal: true }).match(/____/g) || [])
    .length, 1, 'khung cloze chỉ một chỗ trống')
  const chipLabel34 = (structure, en) =>
    makeFrame(structure, en).slots[0].labelVi
  assert.equal(chipLabel34(
    'this kind of growth can do more harm than [tính từ bổ nghĩa] '
      + 'in the long term.',
    'this kind of growth can do more harm than good in the long term.'),
    'danh từ làm đối tượng so sánh', 'chip good')
  assert.equal(chipLabel34(
    'A comprehensive environmental [cụm danh từ chủ ngữ] should '
      + 'address both sectors.',
    'A comprehensive environmental strategy should address both sectors.'),
    'danh từ đầu cụm chủ ngữ', 'chip strategy')
  assert.equal(chipLabel34(
    'Consumers with clear [cụm danh từ tân ngữ] can base a purchase '
      + 'on need.',
    'Consumers with clear criteria can base a purchase on need.'),
    'danh từ đầu cụm sau giới từ', 'chip criteria')
  assert.equal(chipLabel34(
    'commuters have an alternative during [tính từ bổ nghĩa] periods.',
    'commuters have an alternative during peak periods.'),
    'danh từ bổ nghĩa', 'chip peak')
  assert.equal(chipLabel34(
    'what [danh từ bổ nghĩa] buy matters.',
    'what people buy matters.'),
    // REOPEN C20: what là hạn định, slot people chỉ là đầu cụm
    // chủ ngữ, chip không ghi cả cụm danh từ.
    'danh từ đầu cụm chủ ngữ', 'chip people')
  assert.equal(chipLabel34(
    'responses must combine protection with plant '
      + '[tính từ bổ nghĩa] and emissions reductions.',
    'responses must combine protection with plant conservation '
      + 'and emissions reductions.'),
    // CONFIRM9 C18: conservation là đầu cụm sau with, không tân ngữ
    'danh từ đầu cụm sau giới từ', 'chip conservation')
  assert.equal(chipLabel34(
    'refusing to challenge a [nội dung] proposal may be read as respect.',
    "refusing to challenge a manager's proposal may be read as respect."),
    'sở hữu cách bổ nghĩa', 'chip possessive')
  assert.equal(makeFrame(
    'Frequent notifications interrupt conversations by drawing '
      + '[nội dung] from the [nội dung] who is physically present.',
    'Frequent notifications interrupt conversations by drawing '
      + 'attention away from the person who is physically present.')
    .pattern,
    'Frequent notifications interrupt conversations by drawing '
      // Round 40: person là đầu cụm sau giới từ, không nội dung.
      + '[nội dung] away from the [danh từ đầu cụm sau giới từ] '
      + 'who is physically present.',
    'structure giữ away')
  assert.equal(makeFrame(
    'Workers often experience [nội dung], and a persistent sense '
      + 'of [nội dung].',
    'Workers often experience burnout, depression, and a persistent '
      + 'sense of meaninglessness.').pattern,
    'Workers often experience [nội dung], depression, and a '
      // Class-closure C18: meaninglessness là đầu cụm sau of,
      // không còn nội dung chung chung.
      + 'persistent sense of [danh từ đầu cụm sau giới từ].',
    'structure giữ mục danh sách depression')
  // F1: overlay một phần / JSON hỏng / bank năm một phần.
  // Round 35 (F): overlay đủ hợp đồng gồm cả Tab 1 (2 paraphrase/
  // đề), Tab 2 (12 vocab/đề), cloze/assembly/chain khớp counts.
  // Round 36 (F): fixture đủ hợp đồng phải đủ NỘI DUNG thật
  // (vocab term/vi/example, paraphrase en+vi, analysis/pitfalls,
  // chain bước chuỗi, cloze span/answers, assembly chunk id/text),
  // không chỉ đủ số lượng như fixture rỗng trước đây.
  // Round 38 (F): fixture đủ hợp đồng gồm cả Tab 2
  // ipa/pos/nearSynonym(+conditions)/exampleVi/usageKind,
  // topicVocab (topic_pair_correction), stance label/position,
  // Tab 3 frame formula/structure, cloze hint/target và
  // assembly chunk role + join khớp corrected.en.
  const near38 = { term: 'near term', headLabel: 'Gần nghĩa',
    relation: 'related_not_substitutable',
    constraintVi: 'Chỉ liên quan, không thay trực tiếp.',
    // Round 42 (F): fixture đủ hợp đồng gồm substitutionTest
    // (ngưỡng đếm toàn lớp) như overlay thật.
    substitutionTest: 'Thử thay vào câu mẫu để kiểm tra nghĩa.' }
  const fullOverlay34 = {
    topics: Object.fromEntries(Object.keys(topics)
      .map(key => [key.replace('-', '/'),
        { taskNoteVi: `discuss both views and give your own opinion ${key}`,
          topicVocab: { term: 'topic term', ipa: 'tɒpɪk',
            vi: 'nghĩa đề', nearSynonym: { ...near38,
              ipa: 'nɪə tɜːm' } },
          vocab: Array.from({ length: 12 }, (_, vi) => ({
            term: `term ${vi}`, ipa: 'tɜːm', pos: 'noun',
            vi: `nghĩa ${vi}`, usageKind: 'in_sentence',
            exampleEn: `Example ${vi}.`,
            exampleVi: `Ví dụ ${vi}.`,
            nearSynonym: { ...near38 } })) }])),
    // REOPEN5 C32: fixture đủ hợp đồng phải mang key-set thật
    // (stance suy từ banks 289+339 + 2 guided, record đúng
    // 8294 khoá của overlay) vì isUsableOverlay ghim digest
    // key-set exact — khoá giả stance-*/record-* bị reject.
    stances: Object.fromEntries([
      ...Object.entries(banks).flatMap(([year, data]) =>
        Object.entries(data).flatMap(([id, t]) =>
          Object.keys(t.stances).map(stanceId =>
            `${year}/${id}/${stanceId}`))),
      '2026/de1/guided-positive', '2026/de1/guided-negative',
    ].map(key => [key, {
          label: `Lập trường ${key}`,
          positionVi: 'Vị trí lập trường.',
          paraphrase: { alternatives: [
            { en: 'A.', vi: 'Câu A.', noteVi: 'Ghi chú A.' },
            { en: 'B.', vi: 'Câu B.', noteVi: 'Ghi chú B.' }],
            analysisVi: ['Phân tích 1.', 'Phân tích 2.',
              'Phân tích 3.'],
            pitfallsVi: ['Bẫy 1.', 'Bẫy 2.', 'Bẫy 3.',
              'Bẫy 4.'] },
          argumentChain: ['Mở bài: a', 'Thân bài 1: b',
            'Thân bài 2: c', 'Kết bài: d'] }])),
    records: Object.fromEntries(
      (Object.keys(overlay?.records || {}).length === 8294
        ? Object.keys(overlay.records)
        : Array.from({ length: 8294 }, (_, i) => `record-${i}`))
      .map((key, i) => [key, {
        // Round 40 (F): fixture đủ hợp đồng gồm cả
        // function/relation/mark/title, corrected
        // title/mark/words, vocab trong record và assembly
        // movable/precedence/equivalent đúng cấu trúc + ngưỡng.
        function: 'reason', relationToPrev: 'reason',
        mark: 'S1', title: 'Lý do trực tiếp',
        corrected: { en: 'A word here.', vi: 'Một từ ở đây.',
          // FULLFIX-E I09: record content must differ across
          // topics in the fixture too (whole-object dup guard).
          idea: `Ý chính ${i}.`, title: 'Lý do trực tiếp', mark: 'S1',
          words: ['word', 'here'] },
        frame: { pattern: 'A [nội dung] [nội dung] [nội dung].',
          slots: [{ labelVi: 'nội dung', type: 'content' },
            { labelVi: 'nội dung', type: 'content' },
            { labelVi: 'nội dung', type: 'content' }],
          kind: 'frame' },
        vocab: [{ lemma: 'word', pos: 'noun', vi: 'từ',
          ipa: 'wɜːd', span: { start: 2, end: 6, text: 'word' },
          nearSynonym: { ...near38 } }],
        ...(i < 5152 ? { cloze: {
          span: { start: 2, end: 6, text: 'word' },
          target: 'collocation_head', hintVi: 'Gợi ý danh từ.',
          answers: ['word', 'words'], en: 'A word here.' } }
          : { clozeReasonVi: 'Không có yếu tố an toàn để che.' }),
        assembly: i < 306
          ? [0, 1].map(() => ({
              chunks: [
                { id: 'c1', role: 'subject_np', text: 'A' },
                { id: 'c2', role: 'complement', text: 'word' },
                { id: 'c3', role: 'adverbial', text: 'here.' }],
              precedence: [['c1', 'c2'], ['c2', 'c3'],
                ['c1', 'c3']],
              movable: [{ ids: ['c3'], variants: { c3: {
                initial: 'Here,', medial: 'here,',
                final: 'here.' } } }],
              equivalent: [] }))
          : { chunks: [
                { id: 'c1', role: 'subject_np', text: 'A' },
                { id: 'c2', role: 'complement', text: 'word' },
                { id: 'c3', role: 'adverbial', text: 'here.' }],
              precedence: [['c1', 'c2'], ['c2', 'c3'],
                ['c1', 'c3']],
              movable: [{ ids: ['c3'], variants: { c3: {
                initial: 'Here,', medial: 'here,',
                final: 'here.' } } }],
              equivalent: [] } }])),
    counts: { prompts: 270, vocab_items: 3240, paraphrases: 540,
      cloze: 5152, assembly_records: 8294, assembly_parts: 8600,
      movable_groups: 8600, precedence_pairs: 25800,
      record_vocab: 8294,
      // Round 42: counts khai đúng tổng fixture để tước một
      // dạng initial/medial hoặc substitutionTest cũng reject.
      initial_forms: 8600, medial_forms: 8600, final_forms: 8600,
      substitution_tests: 11828,
      // Class-closure C32: counts khai đúng tổng fixture của
      // danh sách nội dung học viên để tước một dòng/cue/slot/
      // đáp án cũng reject, không chỉ tước toàn bộ.
      analysis_lines: 1890, pitfall_lines: 2520,
      cue_words: 16588, frame_slots: 24882,
      cloze_answers: 10304 } }
  // Round 42 (F): fixture đủ hợp đồng gồm đúng 2 lập trường
  // guided (guided-positive/guided-negative của de1-2026) với
  // Tab 1/Tab 2 riêng, paraphrase khác anh em positive/default.
  // REOPEN5: key-set thật đã chứa sẵn cả 4 khoá này nên chỉ ghi
  // đè nội dung, không xoá khoá nào (tổng giữ nguyên 630).
  {
    const guidedVocab42 = Object.values(fullOverlay34.topics)[0]
      .vocab.map(v => ({ ...v, nearSynonym: { ...v.nearSynonym } }))
    const mkStance42 = (ens, vocab) => ({
      // FULLFIX-E I27: stance labels unique within a topic.
      label: `Lập trường guided ${ens[0]}`, positionVi: 'Vị trí lập trường.',
      paraphrase: { alternatives: ens.map(en => ({
        en, vi: `Câu ${en}`, noteVi: `Ghi chú ${en}` })),
        analysisVi: ['Phân tích 1.', 'Phân tích 2.',
          'Phân tích 3.'],
        pitfallsVi: ['Bẫy 1.', 'Bẫy 2.', 'Bẫy 3.', 'Bẫy 4.'] },
      argumentChain: ['Mở bài: a', 'Thân bài 1: b',
        'Thân bài 2: c', 'Kết bài: d'],
      ...(vocab ? { vocab: guidedVocab42 } : {}) })
    fullOverlay34.stances['2026/de1/positive'] =
      mkStance42(['P1.', 'P2.'])
    fullOverlay34.stances['2026/de1/default'] =
      mkStance42(['D1.', 'D2.'])
    fullOverlay34.stances['2026/de1/guided-positive'] =
      mkStance42(['GP1.', 'GP2.'], true)
    fullOverlay34.stances['2026/de1/guided-negative'] =
      mkStance42(['GN1.', 'GN2.'], true)
  }
  assert(isUsableOverlay(fullOverlay34), 'overlay đủ hợp đồng dùng được')
  // Round 36 (F): overlay rỗng ruột đủ counts nhưng hỏng nội
  // dung từng trường phải bị coi là tải hỏng (failure + retry),
  // không bao giờ render [object Object]. Mỗi biến thể chỉ hỏng
  // một trường, counts giữ nguyên.
  const hollow36 = mutate => {
    const copy = JSON.parse(JSON.stringify(fullOverlay34))
    mutate(copy)
    return copy
  }
  const firstTopic36 = o => Object.values(o.topics)[0]
  const firstStance36 = o => Object.values(o.stances)[0]
  const hollowCases36 = [
    ['vocab rỗng', o => { firstTopic36(o).vocab[0] = {} }],
    ['vocab thiếu vi', o => { firstTopic36(o).vocab[0].vi = ' ' }],
    ['vocab thiếu exampleEn',
      o => { delete firstTopic36(o).vocab[0].exampleEn }],
    ['paraphrase thiếu vi',
      o => { delete firstStance36(o).paraphrase.alternatives[0].vi }],
    ['paraphrase en rỗng',
      o => { firstStance36(o).paraphrase.alternatives[1].en = '' }],
    ['thiếu analysisVi',
      o => { delete firstStance36(o).paraphrase.analysisVi }],
    ['pitfallsVi rỗng',
      o => { firstStance36(o).paraphrase.pitfallsVi = [] }],
    ['chain bước object',
      o => { firstStance36(o).argumentChain[0] = { text: 'a' } }],
    ['chain bước rỗng',
      o => { firstStance36(o).argumentChain[1] = '  ' }],
    ['cloze span thiếu start',
      o => { delete Object.values(o.records)[0].cloze.span.start }],
    ['cloze span lệch text',
      o => { Object.values(o.records)[0].cloze.span.text = 'words' }],
    ['cloze answers rỗng',
      o => { Object.values(o.records)[0].cloze.answers = [] }],
    ['cloze answer không phải chuỗi',
      o => { Object.values(o.records)[0].cloze.answers = [42] }],
    ['assembly part rỗng',
      o => { Object.values(o.records)[0].assembly = [{}] }],
    ['assembly chunk thiếu text',
      o => { delete Object.values(o.records)[0].assembly[0]
        .chunks[0].text }],
  ]
  for (const [name36, mutate36] of hollowCases36) {
    assert(!isUsableOverlay(hollow36(mutate36)),
      `overlay rỗng ruột (${name36}) phải bị từ chối`)
  }
  // Round 38 (F): từng trường bị tước của Tab 2/3 + lập trường
  // phải bị reject trung thực (degraded + retry). Câu điều kiện
  // mặc định của buildNearSynonym là dấu hiệu
  // near_synonym_conditions bị tước, không phải nội dung thật.
  const DEFAULT_NEAR38 =
    'Chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.'
  const vocab38 = o => firstTopic36(o).vocab[0]
  const topicVocab38 = o => firstTopic36(o).topicVocab
  const record38 = o => Object.values(o.records)[0]
  const hollowCases38 = [
    ['vocab ipa_br bị tước', o => { delete vocab38(o).ipa }],
    ['vocab pos rỗng', o => { vocab38(o).pos = ' ' }],
    ['vocab near_synonym bị tước',
      o => { vocab38(o).nearSynonym = null }],
    ['vocab near_synonym term rỗng',
      o => { vocab38(o).nearSynonym.term = '' }],
    ['vocab near_synonym_conditions mặc định',
      o => { vocab38(o).nearSynonym.constraintVi = DEFAULT_NEAR38 }],
    ['vocab near_synonym_conditions rỗng',
      o => { vocab38(o).nearSynonym.constraintVi = '' }],
    ['vocab near_synonym relation rỗng',
      o => { vocab38(o).nearSynonym.relation = '' }],
    ['vocab near_synonym headLabel rỗng',
      o => { vocab38(o).nearSynonym.headLabel = '' }],
    ['vocab example_vi bị tước',
      o => { delete vocab38(o).exampleVi }],
    ['vocab usage_kind bị tước',
      o => { delete vocab38(o).usageKind }],
    ['vocab usage_kind sai enum',
      o => { vocab38(o).usageKind = 'bogus' }],
    ['topic_pair_correction bị tước',
      o => { delete firstTopic36(o).topicVocab }],
    ['topicVocab term rỗng', o => { topicVocab38(o).term = '' }],
    ['topicVocab ipa rỗng', o => { topicVocab38(o).ipa = '' }],
    ['topicVocab vi rỗng', o => { topicVocab38(o).vi = '' }],
    ['topicVocab near_synonym bị tước',
      o => { topicVocab38(o).nearSynonym = null }],
    ['topicVocab near term rỗng',
      o => { topicVocab38(o).nearSynonym.term = '' }],
    ['topicVocab near ipa rỗng',
      o => { topicVocab38(o).nearSynonym.ipa = '' }],
    ['topicVocab near conditions mặc định',
      o => { topicVocab38(o).nearSynonym.constraintVi =
        DEFAULT_NEAR38 }],
    ['topicVocab near relation rỗng',
      o => { topicVocab38(o).nearSynonym.relation = '' }],
    ['topicVocab near headLabel rỗng',
      o => { topicVocab38(o).nearSynonym.headLabel = '' }],
    ['stance label bị tước',
      o => { delete firstStance36(o).label }],
    ['stance position bị tước',
      o => { firstStance36(o).positionVi = ' ' }],
    ['record corrected.en rỗng',
      o => { record38(o).corrected.en = '' }],
    ['record corrected.vi rỗng',
      o => { record38(o).corrected.vi = '' }],
    ['record corrected.idea rỗng',
      o => { record38(o).corrected.idea = '' }],
    ['Tab3 formula/structure bị tước (frame)',
      o => { delete record38(o).frame }],
    ['Tab3 formula rỗng',
      o => { record38(o).frame.pattern = '' }],
    ['Tab3 structure slots rỗng',
      o => { record38(o).frame.slots = [] }],
    ['Tab3 slot labelVi rỗng',
      o => { record38(o).frame.slots[0].labelVi = '' }],
    ['Tab3 slot type rỗng',
      o => { record38(o).frame.slots[0].type = '' }],
    ['cloze hint bị tước',
      o => { delete record38(o).cloze.hintVi }],
    ['cloze target rỗng', o => { record38(o).cloze.target = '' }],
    ['cloze-null thiếu lý do',
      o => { delete Object.values(o.records)[6000]
        .clozeReasonVi }],
    ['assembly bị tước', o => { delete record38(o).assembly }],
    ['assembly chunk role bị tước',
      o => { delete record38(o).assembly[0].chunks[0].role }],
    ['assembly join lệch câu mẫu',
      o => { record38(o).assembly[0].chunks[0].text =
        'A different sentence.' }],
  ]
  for (const [name38, mutate38] of hollowCases38) {
    assert(!isUsableOverlay(hollow36(mutate38)),
      `overlay rỗng ruột round38 (${name38}) phải bị từ chối`)
  }
  // Round 39 (F): task_type/taskNoteVi + paraphrase note/noteVi
  // bị tước/rỗng phải bị reject trung thực; overlay nguyên vẹn
  // (fullOverlay34 ở trên) vẫn được nhận.
  const hollowCases39 = [
    ['task_type/taskNoteVi bị tước',
      o => { delete firstTopic36(o).taskNoteVi }],
    ['task_type/taskNoteVi rỗng',
      o => { firstTopic36(o).taskNoteVi = '  ' }],
    ['paraphrase note/noteVi bị tước',
      o => { delete firstStance36(o).paraphrase
        .alternatives[0].noteVi }],
    ['paraphrase note/noteVi rỗng',
      o => { firstStance36(o).paraphrase
        .alternatives[1].noteVi = '' }],
  ]
  for (const [name39, mutate39] of hollowCases39) {
    assert(!isUsableOverlay(hollow36(mutate39)),
      `overlay rỗng ruột round39 (${name39}) phải bị từ chối`)
  }
  // Round 40 (F): corrected.words, assembly movable/
  // precedence (cấu trúc + ngưỡng đếm), vocab trong record và
  // field còn sót (function/relation/mark/title, corrected
  // title/mark, frame.kind, cloze.en) bị tước/rỗng/hỏng tham
  // chiếu phải bị reject; overlay nguyên vẹn ở trên vẫn nhận.
  const hollowCases40 = [
    ['corrected.words bị tước',
      o => { delete record38(o).corrected.words }],
    ['corrected.words rỗng',
      o => { record38(o).corrected.words = [] }],
    ['corrected.words không phải chuỗi',
      o => { record38(o).corrected.words = [42] }],
    ['corrected.words chuỗi rỗng',
      o => { record38(o).corrected.words = ['  '] }],
    ['corrected.title bị tước',
      o => { delete record38(o).corrected.title }],
    ['corrected.mark rỗng',
      o => { record38(o).corrected.mark = '' }],
    ['record function bị tước',
      o => { delete record38(o).function }],
    ['record relationToPrev rỗng',
      o => { record38(o).relationToPrev = ' ' }],
    ['record mark bị tước', o => { delete record38(o).mark }],
    ['record title rỗng', o => { record38(o).title = '' }],
    ['frame.kind bị tước', o => { delete record38(o).frame.kind }],
    ['cloze.en bị tước', o => { delete record38(o).cloze.en }],
    ['assembly movable bị tước',
      o => { delete record38(o).assembly[0].movable }],
    ['assembly precedence bị tước',
      o => { delete record38(o).assembly[0].precedence }],
    ['assembly equivalent bị tước',
      o => { delete record38(o).assembly[0].equivalent }],
    ['movable ids tham chiếu lạ',
      o => { record38(o).assembly[0].movable[0].ids = ['c9'] }],
    ['movable variant rỗng',
      o => { record38(o).assembly[0].movable[0]
        .variants.c3 = {} }],
    ['precedence tham chiếu lạ',
      o => { record38(o).assembly[0].precedence[0] = ['c1', 'c9'] }],
    ['precedence tự tham chiếu',
      o => { record38(o).assembly[0].precedence[0] = ['c1', 'c1'] }],
    ['tước toàn bộ movable (ngưỡng đếm)',
      o => { for (const r of Object.values(o.records)) {
        const parts = Array.isArray(r.assembly)
          ? r.assembly : [r.assembly]
        for (const part of parts) part.movable = [] } }],
    ['tước toàn bộ precedence (ngưỡng đếm)',
      o => { for (const r of Object.values(o.records)) {
        const parts = Array.isArray(r.assembly)
          ? r.assembly : [r.assembly]
        for (const part of parts) part.precedence = [] } }],
    ['tước toàn bộ vocab trong record (ngưỡng đếm)',
      o => { for (const r of Object.values(o.records)) {
        delete r.vocab } }],
    ['record vocab lemma rỗng',
      o => { record38(o).vocab[0].lemma = '' }],
    ['record vocab span lệch câu',
      o => { record38(o).vocab[0].span.text = 'words' }],
    ['record vocab near_synonym bị tước',
      o => { record38(o).vocab[0].nearSynonym = null }],
  ]
  for (const [name40, mutate40] of hollowCases40) {
    assert(!isUsableOverlay(hollow36(mutate40)),
      `overlay rỗng ruột round40 (${name40}) phải bị từ chối`)
  }
  // Round 41 (F): tước toàn bộ variants.*.final (dạng cuối câu của
  // movable) hoặc tước guided Tab1/Tab2 (guided stance mất vocab
  // riêng / paraphrase rơi về bản đề thường) phải bị reject.
  const hollowCases41 = [
    ['tước toàn bộ movable variants final (ngưỡng đếm)',
      o => { for (const r of Object.values(o.records)) {
        const parts = Array.isArray(r.assembly)
          ? r.assembly : [r.assembly]
        for (const part of parts) {
          for (const group of part.movable || []) {
            for (const form of Object.values(
                group.variants || {})) delete form.final
          }
        } } }],
    ['guided stance thiếu vocab Tab 2 riêng',
      o => { const k = Object.keys(o.stances)[0]
        o.stances['2026/de1/guided-positive'] = o.stances[k]
        delete o.stances[k] }],
    ['guided vocab bị tước một mục nội dung',
      o => { const k = Object.keys(o.stances)[0]
        const topic = Object.values(o.topics)[0]
        o.stances['2026/de1/guided-positive'] = {
          ...o.stances[k],
          vocab: topic.vocab.map(v => ({ ...v })) }
        delete o.stances[k]
        delete o.stances['2026/de1/guided-positive']
          .vocab[0].exampleVi }],
    ['guided paraphrase trùng bản đề thường (Tab 1 bị tước)',
      o => { const keys = Object.keys(o.stances)
        const topic = Object.values(o.topics)[0]
        o.stances['2026/de1/positive'] = o.stances[keys[0]]
        o.stances['2026/de1/guided-positive'] = {
          ...o.stances[keys[1]],
          paraphrase: o.stances[keys[0]].paraphrase,
          vocab: topic.vocab.map(v => ({ ...v })) }
        delete o.stances[keys[0]]
        delete o.stances[keys[1]] }],
  ]
  for (const [name41, mutate41] of hollowCases41) {
    assert(!isUsableOverlay(hollow36(mutate41)),
      `overlay rỗng ruột round41 (${name41}) phải bị từ chối`)
  }
  // Round 42 (F): tước một/toàn bộ dạng initial/medial,
  // tước toàn bộ substitutionTest, guided-negative trùng
  // paraphrase default, hoặc số lập trường guided khác 2 đều
  // phải bị reject (ngưỡng đếm + distinctness + assert =2).
  const eachForm42 = (o, fn) => {
    for (const r of Object.values(o.records)) {
      const parts = Array.isArray(r.assembly)
        ? r.assembly : [r.assembly]
      for (const part of parts) {
        for (const group of part.movable || []) {
          for (const form of Object.values(group.variants || {})) {
            fn(form)
          }
        }
      }
    }
  }
  const hollowCases42 = [
    ['tước một dạng initial (ngưỡng đếm)',
      o => { let done = false
        eachForm42(o, f => { if (!done && f.initial
          && (f.medial || f.final)) { delete f.initial; done = true } }) }],
    ['tước toàn bộ movable variants initial (ngưỡng đếm)',
      o => eachForm42(o, f => { delete f.initial })],
    ['tước một dạng medial (ngưỡng đếm)',
      o => { let done = false
        eachForm42(o, f => { if (!done && f.medial
          && (f.initial || f.final)) { delete f.medial; done = true } }) }],
    ['tước toàn bộ movable variants medial (ngưỡng đếm)',
      o => eachForm42(o, f => { delete f.medial })],
    ['tước toàn bộ nearSynonym.substitutionTest (ngưỡng đếm)',
      o => {
        for (const t of Object.values(o.topics)) {
          delete t.topicVocab?.nearSynonym?.substitutionTest
          for (const v of t.vocab) {
            delete v.nearSynonym?.substitutionTest
          }
        }
        for (const st of Object.values(o.stances)) {
          for (const v of st.vocab || []) {
            delete v.nearSynonym?.substitutionTest
          }
        }
        for (const r of Object.values(o.records)) {
          for (const v of r.vocab || []) {
            delete v.nearSynonym?.substitutionTest
          }
        } }],
    ['guided-negative paraphrase trùng default',
      o => { o.stances['2026/de1/guided-negative'].paraphrase =
        JSON.parse(JSON.stringify(
          o.stances['2026/de1/default'].paraphrase)) }],
    ['guided stance total = 1',
      o => { o.stances['2026/de1/negative'] =
          o.stances['2026/de1/guided-negative']
        delete o.stances['2026/de1/guided-negative'] }],
    ['guided stance total = 3',
      o => { const k = Object.keys(o.stances)
          .find(key => !key.includes('guided'))
        o.stances['2025/de1/guided-positive'] = o.stances[k]
        delete o.stances[k] }],
  ]
  for (const [name42, mutate42] of hollowCases42) {
    assert(!isUsableOverlay(hollow36(mutate42)),
      `overlay rỗng ruột round42 (${name42}) phải bị từ chối`)
  }
  // Class-closure C32: tước một phần danh sách nội dung học
  // viên (analysis/pitfalls/cue words/slot khung/đáp án cloze)
  // hoặc garble enum/nhất quán nội bộ phải bị reject; trước
  // đây các ca này qua vì chỉ kiểm danh sách không rỗng.
  const hollowCases43 = [
    ['analysisVi tước một dòng (ngưỡng đếm)',
      o => { firstStance36(o).paraphrase.analysisVi.pop() }],
    ['pitfallsVi tước một dòng (ngưỡng đếm)',
      o => { firstStance36(o).paraphrase.pitfallsVi.pop() }],
    ['chain bước garble mất tiền tố đoạn',
      o => { firstStance36(o).argumentChain[0] = 'x' }],
    ['corrected.words tước một cue (ngưỡng đếm)',
      o => { record38(o).corrected.words.pop() }],
    ['corrected.words cue không nguyên văn trong câu',
      o => { record38(o).corrected.words = ['zzzqqq'] }],
    ['record function garble enum',
      o => { record38(o).function = 'garbage' }],
    ['record relationToPrev garble enum',
      o => { record38(o).relationToPrev = 'garbage' }],
    ['frame.pattern mất ngoặc slot',
      o => { record38(o).frame.pattern = 'plain text' }],
    ['frame.kind garble enum',
      o => { record38(o).frame.kind = 'garbage' }],
    ['frame.slots tước một slot',
      o => { record38(o).frame.slots.pop() }],
    ['frame.slot.type garble enum',
      o => { record38(o).frame.slots[0].type = 'garbage' }],
    ['frame.slot.labelVi lệch pattern',
      o => { record38(o).frame.slots[0].labelVi = 'garbage' }],
    ['cloze.target garble enum',
      o => { record38(o).cloze.target = 'garbage' }],
    ['cloze.answers tước một variant (ngưỡng đếm)',
      o => { record38(o).cloze.answers.pop() }],
    ['cloze.answers mất span text',
      o => { record38(o).cloze.answers = ['zzzqqq'] }],
    ['assembly chunk role garble enum',
      o => { record38(o).assembly[0].chunks[0].role = 'garbage' }],
    ['nearSynonym relation garble enum',
      o => { vocab38(o).nearSynonym.relation = 'garbage' }],
    ['nearSynonym headLabel garble enum',
      o => { vocab38(o).nearSynonym.headLabel = 'garbage' }],
  ]
  for (const [name43, mutate43] of hollowCases43) {
    assert(!isUsableOverlay(hollow36(mutate43)),
      `overlay rỗng ruột class-closure C32 (${name43}) phải bị từ chối`)
  }
  const truncatedOverlay34 = normalizeOverlay({
    version: 'academic-v2',
    counts: { prompts: 270, assembly_records: 8294 },
    prompts: [{ year: 2025, id: 'de1', stances: { default: {
      slots: [{ slot: 'intro1', section: 'intro', route: '-',
        title: 'Diễn đạt lại đề', en: 'A sentence.' }] } } }] })
  assert(!isUsableOverlay(truncatedOverlay34),
    'overlay cắt còn 1/270 đề là tải hỏng')
  const missingRecord34 = { ...fullOverlay34,
    records: { ...fullOverlay34.records } }
  delete missingRecord34.records[
    Object.keys(missingRecord34.records)[0]]
  assert(!isUsableOverlay(missingRecord34),
    'overlay thiếu record so với counts là tải hỏng')
  assert(!isUsableOverlay({ ...fullOverlay34,
      counts: { prompts: 270, assembly_records: 30 },
      records: Object.fromEntries(Array.from({ length: 30 },
        (_, i) => [`record-${i}`, {}])) }),
    'counts khai thấp không hạ ngưỡng record hợp đồng')
  const parsed34 = await parseOverlayJsonTextChunked(
    '{"version":"academic-v2","counts":{"prompts":1},'
      + '"prompts":[{"id":"de1"}]}')
  assert.equal(parsed34.counts.prompts, 1)
  assert.equal(parsed34.prompts.length, 1)
  await assert.rejects(parseOverlayJsonTextChunked(
    '{"version":"academic-v2","prompts":[{"id":"de1"}]} garbage'),
    'rác thừa sau overlay JSON phải bị từ chối')
  await assert.rejects(parseOverlayJsonTextChunked(
    '{"version":@@,"prompts":[{"id":"de1"}]}'),
    'đầu overlay JSON hỏng phải bị từ chối')
  const bank2025_34 = Object.fromEntries(Object.keys(topics)
    .filter(key => key.startsWith('2025-'))
    .map(key => [key.slice(5), { stances: { default: {} } }]))
  assert(isUsableYearBank(bank2025_34, 2025),
    'bank 2025 đủ đề dùng được')
  assert(!isUsableYearBank({ de1: bank2025_34.de1 }, 2025),
    'bank năm cắt còn một đề là tải hỏng')
  // O2 + REOPEN C26: however medial và final sau mệnh đề lý do
  // as đều được chào; mệnh đề phụ cuối
  // câu In conclusion không movable.
  const howeverO2 = deriveMovableAdjuncts(asm34([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely disagree with'],
    ['c4', 'complement',
      'this view, as evidence links diet to better health.'],
  ], ['c1']))
  const howeverForm34 = howeverO2.movable[0].variants.c1
  assert(howeverForm34.medial && howeverForm34.final,
    'REOPEN C26 however O2 chào cả medial và final sau as lý do')
  assert(checkAssemblyOrder(howeverO2, ['c2', 'c1', 'c3', 'c4']).ok,
    'however medial O2 được nhận')
  assert(checkAssemblyOrder(howeverO2, ['c2', 'c3', 'c4', 'c1']).ok,
    'REOPEN C26 however final O2 sau as lý do được nhận')
  const conclusionO2 = deriveMovableAdjuncts(asm34([
    ['c1', 'linker', 'In conclusion,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'favour vertical cities'],
    ['c4', 'concession_clause',
      'even though low-rise streets offer easier outdoor access.'],
  ], ['c4']))
  assert.equal((conclusionO2.movable || []).length, 0,
    'even though cuối câu In conclusion không movable')
}

/* ---------------- Round-35 guards (audit D cloze/F) ---------------- */
{
  const counts35 = { origOrderBad: 0,
    whileFrontedColonAccepted: 0, asFinalAfterRelativeAccepted: 0,
    howeverInsideBecauseAccepted: 0, overallVerbObjectAccepted: 0,
    overallColonAccepted: 0, overallColonStanceAccepted: 0,
    overallBeforeWhileWhenAccepted: 0,
    overallThatPPAccepted: 0, howeverFinalOverallStackAccepted: 0,
    whileGerundFrontedAccepted: 0, ratherThanFrontedAccepted: 0,
    soThatFrontedAccepted: 0, howeverAsBecauseFrontedAccepted: 0,
    althoughMedialBeforeBecauseAccepted: 0,
    forExampleVerbToAccepted: 0, howeverAfterFrontedBecauseAccepted: 0,
    overallBeforeAlthoughAccepted: 0,
    clozeBlankBad: 0, clozeFrameBlankBad: 0 }
  const academic35 = readJson('academic-v2.json')
  const plausible35 = part => {
    const ids = part.chunks.map(c => c.id)
    const groups = (part.movable || []).map(g => g.ids || [])
    const movIds = new Set(groups.flat())
    const fixed = ids.filter(id => !movIds.has(id))
    const out = [], seen = new Set()
    const rec = (fi, remaining, acc) => {
      if (fi === fixed.length && !remaining.length) {
        const key = acc.join()
        if (!seen.has(key)) { seen.add(key); out.push([...acc]) }
        return
      }
      if (fi < fixed.length) rec(fi + 1, remaining, [...acc, fixed[fi]])
      remaining.forEach((g, i) => rec(fi,
        remaining.filter((_, j) => j !== i), [...acc, ...g]))
    }
    rec(0, groups, [])
    return out
  }
  const head35 = text => (String(text || '').trim()
    .match(/^(although|even though|even if|while|when|if|because|since|unless|whereas|as|however|admittedly|nevertheless|overall|on balance|for example|for instance|rather than|so that|but)\b/i)
    || [])[1]?.toLowerCase() || ''
  for (const prompt of academic35.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart)
          const byId35 = id => part.chunks.find(c => c.id === id)
          const ids = part.chunks.map(c => c.id)
          if (!checkAssemblyOrder(part, ids).ok) {
            counts35.origOrderBad++
          }
          const movableIds35 = new Set((part.movable || [])
            .flatMap(g => g.ids || []))
          for (const order of plausible35(part)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            const texts = order.map(id =>
              String(byId35(id)?.text || '').trim())
            const heads = texts.map(head35)
            // While cuối vế sau dấu hai chấm đưa lên đầu.
            if (heads[0] === 'while' && ids.indexOf(order[0]) > 0
                && part.chunks.slice(0, ids.indexOf(order[0]))
                  .some(c => String(c.text || '').includes(':'))) {
              counts35.whileFrontedColonAccepted++
            }
            if (heads[heads.length - 1] === 'as'
                && ids.indexOf(order[order.length - 1]) === 0
                && byId35(order[order.length - 2])?.role
                  === 'relative_clause') {
              counts35.asFinalAfterRelativeAccepted++
            }
            if (heads[heads.length - 1] === 'however'
                && /\b(overall|on balance)\s*,?$/i
                  .test(texts[texts.length - 2] || '')) {
              counts35.howeverFinalOverallStackAccepted++
            }
            if (heads[0] === 'however'
                && ['as', 'because'].includes(heads[1])) {
              counts35.howeverAsBecauseFrontedAccepted++
            }
            if (heads[0] === 'because' && heads[1] === 'however') {
              counts35.howeverAfterFrontedBecauseAccepted++
            }
            if (/^while\s+[a-z]+ing\b/i.test(texts[0])
                && ids.indexOf(order[0]) === ids.length - 1) {
              counts35.whileGerundFrontedAccepted++
            }
            if (heads[0] === 'rather than'
                && ids.indexOf(order[0]) === ids.length - 1) {
              counts35.ratherThanFrontedAccepted++
            }
            if (heads[0] === 'so that'
                && ids.indexOf(order[0]) === ids.length - 1) {
              counts35.soThatFrontedAccepted++
            }
            order.forEach((id, i) => {
              if (i === 0 || i === order.length - 1) return
              const prev = byId35(order[i - 1])
              const next = byId35(order[i + 1])
              const prevText = texts[i - 1], nextText = texts[i + 1]
              const head = heads[i]
              if (['although', 'even though'].includes(head)
                  && ['because', 'since'].includes(heads[i + 1])
                  && movableIds35.has(id)) {
                counts35.althoughMedialBeforeBecauseAccepted++
              }
              if (['for example', 'for instance'].includes(head)
                  && prev?.role === 'verb_phrase'
                  && /^to\s+[a-z]+\b/i.test(nextText)) {
                counts35.forExampleVerbToAccepted++
              }
              if (!['overall', 'on balance', 'however', 'admittedly',
                  'nevertheless'].includes(head)) return
              const becauseAt = heads.slice(0, i)
                .findIndex((h, j) => h === 'because'
                  && order.slice(0, j).some(x => !movableIds35.has(x)))
              if (becauseAt >= 0
                  && !texts.slice(becauseAt, i).some(x => x.includes(';'))
                  && !['because', 'since', 'although', 'even though',
                    'but'].includes(heads[i + 1])) {
                counts35.howeverInsideBecauseAccepted++
              }
              if (!['overall', 'on balance'].includes(head)) return
              if (/:\s*$/.test(prevText)) {
                // Round 39: overall sau hai chấm của lập trường
                // ngôi một (de32) là trật tự tự nhiên; overall sau
                // hai chấm thường vẫn là lớp xấu round 35.
                const stanceBefore35 = order.slice(0, i)
                  .map(x => String(byId35(x)?.text || ''))
                  .join(' ')
                if (/\bI\s+(?:largely\s+|completely\s+|firmly\s+|partly\s+)?(agree|disagree|believe|consider|regard|support|oppose|favour|favor)\b/i
                    .test(stanceBefore35)) {
                  counts35.overallColonStanceAccepted++
                } else {
                  counts35.overallColonAccepted++
                }
              }
              if (['while', 'when'].includes(heads[i + 1])
                  && !(/^(while|when)\s+(?:still\s+|not\s+|only\s+|even\s+)?[a-z]+ing\b/i
                      .test(nextText)
                    && !/\b(is|are|was|were|remain|remains|can|could|should|will|would|may|might|must|has|have)\b/i
                      .test(nextText))) {
                counts35.overallBeforeWhileWhenAccepted++
              }
              if (['although', 'even though'].includes(heads[i + 1])) {
                counts35.overallBeforeAlthoughAccepted++
              }
              if (prev?.role === 'that_clause'
                  && next?.role === 'prepositional_phrase') {
                counts35.overallThatPPAccepted++
              }
              if (prev?.role === 'verb_phrase'
                  && next?.role === 'complement'
                  && !/^(that|to|for|because|although|even though|while|when|if|as|but|and|or|only|each other|one another)\b/i
                    .test(nextText)) {
                const lastVerb = (prevText.replace(/[,;:]+$/, '')
                  .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
                if (!['believe', 'consider', 'regard', 'agree',
                    'disagree', 'argue', 'claim', 'think', 'feel',
                    'seem', 'seems', 'remain', 'remains', 'am', 'is',
                    'are', 'was', 'were', 'be', 'been', 'being', 'has',
                    'have', 'had', 'oppose', 'opposes', 'favour',
                    'favours', 'favor', 'favors', 'support', 'supports',
                    'acknowledge', 'acknowledges'].includes(lastVerb)
                    && !/\b(am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)$/i
                      .test(prevText.replace(/[,;:]+$/, ''))) {
                  counts35.overallVerbObjectAccepted++
                }
              }
            })
          }
        }
      }
    }
  }
  // Cloze: đúng một chỗ trống ở lần xuất hiện đích, kể cả khi
  // caller chỉ truyền {en} hoặc {en, offset} không kèm targetOnly.
  if (overlay) {
    for (const rec of Object.values(overlay.records)) {
      const en = rec.corrected?.en || ''
      if (!rec.cloze?.span || !en || !spanIsSafe(en, rec.cloze.span)) {
        continue
      }
      for (const context of [{ en }, { en, offset: 0 },
          { en, targetOnly: true }]) {
        const masked = maskClozeAnswers(en, rec.cloze, context)
        if ((masked.match(/____/g) || []).length !== 1) {
          counts35.clozeBlankBad++
        }
      }
      if (rec.frame) {
        const frameText = numberedFramePattern(rec.frame)
        const maskedFrame = maskClozeAnswers(frameText, rec.cloze,
          { en })
        if ((maskedFrame.match(/____/g) || []).length > 1) {
          counts35.clozeFrameBlankBad++
        }
      }
    }
  }
  // FULLREAD F12-23: finite while-clause fronted across a colon
  // is now a good order (own subject, natural concession);
  // reduced while+participle across colon stays rejected by
  // fixture below, so accepted count must exist, not be zero.
  const bad35 = ['origOrderBad',
    'asFinalAfterRelativeAccepted', 'howeverInsideBecauseAccepted',
    'overallVerbObjectAccepted', 'overallColonAccepted',
    'overallBeforeWhileWhenAccepted', 'overallThatPPAccepted',
    'howeverFinalOverallStackAccepted', 'clozeBlankBad',
    'clozeFrameBlankBad']
  const good35 = ['whileFrontedColonAccepted',
    'whileGerundFrontedAccepted',
    'ratherThanFrontedAccepted', 'soThatFrontedAccepted',
    'howeverAsBecauseFrontedAccepted',
    'althoughMedialBeforeBecauseAccepted', 'forExampleVerbToAccepted',
    'howeverAfterFrontedBecauseAccepted',
    'overallBeforeAlthoughAccepted',
    'overallColonStanceAccepted']
  if (bad35.some(k => counts35[k] !== 0)
      || good35.some(k => counts35[k] === 0)) {
    fail(`round35 guards ${JSON.stringify(counts35)}`)
  }
  console.log('round35 guards:', counts35)

  // Ca đặt tên round 35 (mẫu #3/#11/#16/#19/#35/#38/#42/#45/#49/
  // #50/#51/#53/#55/#56/#57/#58/#59/#60 của audit D).
  const asm35 = (chunks, movableIds) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,.\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${bare},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }),
    equivalent: [] })
  const accept35 = (asm, order, name) =>
    assert(checkAssemblyOrder(asm, order).ok, name)
  const reject35 = (asm, order, name) =>
    assert(!checkAssemblyOrder(asm, order).ok, name)
  // Adjunct cuối câu suy movable theo mẫu.
  accept35(asm35([
    ['c1', 'subject_np', 'This'], ['c2', 'verb_phrase', 'allows'],
    ['c3', 'complement', 'cities to improve public spaces'],
    ['c4', 'adverbial',
      'while preserving more public money for services.']], []),
    ['c4', 'c1', 'c2', 'c3'], '#3 while-preserving đưa lên đầu')
  accept35(asm35([
    ['c1', 'subject_np', 'A comprehensive environmental strategy'],
    ['c2', 'verb_phrase', 'should address'],
    ['c3', 'complement', 'both transport sectors'],
    ['c4', 'adverbial', 'rather than singling out one.']], []),
    ['c4', 'c1', 'c2', 'c3'], '#11 rather than + V-ing đưa lên đầu')
  accept35(asm35([
    ['c1', 'subject_np', 'Sport'], ['c2', 'verb_phrase', 'is'],
    ['c3', 'complement', 'sometimes viewed as a distraction'],
    ['c4', 'adverbial',
      'rather than a meaningful contribution to progress.']], []),
    ['c4', 'c1', 'c2', 'c3'], '#16 rather than + NP sau viewed as')
  // REOPEN2 C26: rather-than + NP tương phản sau mệnh đề chính
  // duy nhất đưa lên đầu được (confirm-D de2 specialised
  // devices); guard round-35 cũ kỳ vọng ngược lại.
  accept35(asm35([
    ['c1', 'subject_np', 'Facilities'],
    ['c2', 'verb_phrase', 'can be located'],
    ['c3', 'complement', 'according to residents’ needs'],
    ['c4', 'adverbial', 'rather than the availability of sponsors.']],
    []), ['c4', 'c1', 'c2', 'c3'],
    'REOPEN2 rather than + NP tương phản đưa lên đầu')
  accept35(asm35([
    ['c1', 'subject_np', 'Any selective admission'],
    ['c2', 'verb_phrase', 'should be reviewed'],
    ['c3', 'complement', 'regularly, with transfer kept open,'],
    ['c4', 'subordinate_clause',
      'so that an early decision never becomes a permanent label.']],
    []), ['c4', 'c1', 'c2', 'c3'], '#19 so that đưa lên đầu')
  accept35(asm35([
    ['c1', 'linker', 'However,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely disagree with'],
    ['c4', 'complement', 'targeting only flights,'],
    ['c5', 'subordinate_clause',
      'as cars remain a major source of emissions.']], ['c1']),
    ['c1', 'c5', 'c2', 'c3', 'c4'], '#51 however + as đưa lên')
  accept35(asm35([
    ['c1', 'linker', 'However,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'believe'],
    ['c4', 'that_clause', 'that buying goods is largely positive'],
    ['c5', 'subordinate_clause',
      'because it can improve living standards.']], ['c1']),
    ['c1', 'c5', 'c2', 'c3', 'c4'], '#53 however + because đưa lên')
  // Although medial trước because; for example giữa động từ và to V.
  accept35(asm35([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'regard'],
    ['c3', 'complement', 'the trend as mainly positive'],
    ['c4', 'subordinate_clause',
      'because the search connects generations,'],
    ['c5', 'concession_clause',
      'although sensitive information needs careful handling.']],
    ['c5']), ['c1', 'c2', 'c3', 'c5', 'c4'],
    '#35 although medial trước because')
  const forExample35 = asm35([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'one household'],
    ['c3', 'verb_phrase', 'may want'],
    ['c4', 'adverbial', 'to travel frequently,'],
    ['c5', 'concession_clause',
      'while another would rather save the money.']], ['c1', 'c5'])
  accept35(forExample35, ['c2', 'c3', 'c1', 'c4', 'c5'],
    '#38 for example giữa may want và to travel')
  accept35(forExample35, ['c5', 'c2', 'c3', 'c1', 'c4'],
    '#38 for example + to V khi while đưa lên đầu')
  // Phạm vi bị đổi / cắt cụm: phải từ chối.
  // FULLREAD 2026-12:F12-23: finite while-clause after a colon
  // fronted before the stance is a natural concession with its
  // own subject ("While society would be spared ..., I largely
  // agree that society would benefit from a ban: ..."); the
  // round-35 #42 reject expectation is superseded. Reduced
  // while + participle after a colon stays rejected (implicit
  // subject belongs to the post-colon clause).
  accept35(asm35([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase', 'largely agree'],
    ['c3', 'that_clause',
      'that society would benefit from a ban on advertising:'],
    ['c4', 'main_clause',
      'factual information can come from non-commercial sources,'],
    ['c5', 'concession_clause',
      'while society would be spared the damage of manipulation.']],
    ['c5']), ['c5', 'c1', 'c2', 'c3', 'c4'],
    'F12-23 finite while sau hai chấm đưa lên đầu')
  reject35(asm35([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase', 'completely disagree'],
    ['c3', 'that_clause',
      'that universities should encourage broader study:'],
    ['c4', 'main_clause',
      'students can explore subjects outside their discipline,'],
    ['c5', 'concession_clause',
      'while remaining free to choose outside subjects.']],
    ['c5']), ['c5', 'c1', 'c2', 'c3', 'c4'],
    'F12-23 reduced while sau hai chấm vẫn từ chối')
  reject35(asm35([
    ['c1', 'subordinate_clause', 'As incomes rise,'],
    ['c2', 'subject_np', 'diets'],
    ['c3', 'verb_phrase', 'often shift'],
    ['c4', 'complement', 'towards more animal products,'],
    ['c5', 'relative_clause',
      'which require more land than plant foods.']], ['c1']),
    ['c2', 'c3', 'c4', 'c5', 'c1'],
    '#45 as xuống cuối sau mệnh đề quan hệ')
  const howeverBecause35 = asm35([
    ['c1', 'linker', 'However,'],
    ['c2', 'main_clause', 'I largely disagree'],
    ['c3', 'subordinate_clause',
      'because, when rights are properly managed,'],
    ['c4', 'subject_np', 'the fees companies pay'],
    ['c5', 'verb_phrase', 'can provide'],
    ['c6', 'complement', 'substantial financial support.']], ['c1'])
  reject35(howeverBecause35, ['c2', 'c3', 'c1', 'c4', 'c5', 'c6'],
    '#49 however trong because trước chủ ngữ')
  reject35(howeverBecause35, ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#49 however trong because sau chủ ngữ')
  reject35(howeverBecause35, ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'],
    '#49 however trong because giữa động từ và tân ngữ')
  accept35(asm35([
    ['c1', 'linker', 'However,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'believe'],
    ['c4', 'complement',
      'companies should provide community facilities'],
    ['c5', 'subordinate_clause',
      'because this brings substantial mutual benefits.']],
    ['c1', 'c5']), ['c5', 'c1', 'c2', 'c3', 'c4'],
    '#50 because đưa lên đầu + however trước chủ ngữ')
  const overall55 = asm35([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'the financial risks'],
    ['c3', 'verb_phrase', 'can outweigh'],
    ['c4', 'complement', 'the benefits'],
    ['c5', 'subordinate_clause',
      'when facilities become costly to maintain.']], ['c1'])
  reject35(overall55, ['c2', 'c3', 'c1', 'c4', 'c5'],
    '#55 overall cắt can outweigh + the benefits')
  reject35(overall55, ['c2', 'c3', 'c4', 'c1', 'c5'],
    '#55 overall trước when')
  const overall56 = asm35([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'the fairest system'],
    ['c3', 'verb_phrase', 'shares responsibility broadly evenly:'],
    ['c4', 'main_clause',
      'the state guarantees essential costs through a pension,'],
    ['c5', 'concession_clause',
      'while savings supply a substantial second pillar'],
    ['c6', 'adverbial', 'rather than a small top-up.']], ['c1'])
  reject35(overall56, ['c2', 'c3', 'c1', 'c4', 'c5', 'c6'],
    '#56 overall sau dấu hai chấm')
  reject35(overall56, ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#56 overall trước while')
  accept35(asm35([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'main_clause',
      'advertisements are largely a positive development'],
    ['c3', 'subordinate_clause',
      'because it improves access to information and services,'],
    ['c4', 'concession_clause',
      'even though intrusive targeting needs restraint.']],
    ['c1', 'c4']), ['c2', 'c3', 'c1', 'c4'],
    '#57 overall trước even though sau because')
  const overall58 = asm35([
    ['c1', 'linker', 'Overall,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'that_clause',
      'that a higher minimum age is the best single measure'],
    ['c5', 'prepositional_phrase', 'for improving road safety,'],
    ['c6', 'concession_clause',
      'while training remains a necessary supporting measure.']],
    ['c1'])
  reject35(overall58, ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#58 overall cắt NP + PP trong mệnh đề that')
  reject35(overall58, ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'],
    '#58 overall trước while')
  reject35(asm35([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'scientific curiosity'],
    ['c3', 'verb_phrase', 'justifies'],
    ['c4', 'complement', 'continued listening and research,'],
    ['c5', 'main_clause',
      'but deliberate contact should wait for agreement.']], ['c1']),
    ['c2', 'c3', 'c1', 'c4', 'c5'],
    '#59 overall cắt justifies + tân ngữ')
  accept35(asm35([
    ['c1', 'linker', 'Overall,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'that_clause',
      'that it is impossible to be a responsible tourist'],
    ['c5', 'subordinate_clause',
      'because travellers have limited control over supply chains,'],
    ['c6', 'concession_clause',
      'although conscious choices can still reduce harm.']],
    ['c1', 'c6']), ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'],
    '#60 overall trước although sau because')
  // Cloze #29/#32: chỉ che lần xuất hiện đích.
  const cloze29 = { span: { start: 24, end: 26, text: 'on' },
    answers: ['on'] }
  const en29 = 'Innovation also depends on designers, entrepreneurs '
    + 'and communicators, not only on scientists.'
  assert.equal(maskClozeAnswers(en29, cloze29, { en: en29, offset: 0 }),
    'Innovation also depends ____ designers, entrepreneurs and '
    + 'communicators, not only on scientists.', '#29 cloze on x2')
  const en32 = 'Although transport can improve equal access to '
    + 'education, I believe parents should transport their children '
    + 'to school because they can respond to individual needs.'
  const cloze32 = { span: { start: en32.indexOf(' to ') + 1,
      end: en32.indexOf(' to ') + 3, text: 'to' }, answers: ['to'] }
  assert.equal((maskClozeAnswers(en32, cloze32, { en: en32 })
    .match(/____/g) || []).length, 1, '#32 cloze to x3 một chỗ trống')
  assert.equal(maskClozeAnswers(
    '[nội dung] also depends on designers, not only on scientists.',
    cloze29, { en: en29 }),
    '[nội dung] also depends ____ designers, not only on scientists.',
    '#29 khung cloze chỉ che đích')
  // F: overlay bị tước Tab 1/Tab 2/cloze/assembly/chain là tải
  // hỏng (banner + thử lại), không nhận là đã tải.
  if (overlay) {
    assert(isUsableOverlay(overlay),
      'overlay thật đủ hợp đồng Tab1/Tab2/cloze/assembly/chain')
    const topicKey35 = Object.keys(overlay.topics)[0]
    const stanceKey35 = Object.keys(overlay.stances)[0]
    const recordKey35 = Object.keys(overlay.records)
      .find(k => overlay.records[k].cloze
        && overlay.records[k].assembly)
    assert(!isUsableOverlay({ ...overlay, topics: {
      ...overlay.topics,
      [topicKey35]: { ...overlay.topics[topicKey35], vocab: [] } } }),
      'overlay tước Tab 2 một đề là tải hỏng')
    assert(!isUsableOverlay({ ...overlay, stances: {
      ...overlay.stances,
      [stanceKey35]: { ...overlay.stances[stanceKey35],
        paraphrase: { alternatives: [] } } } }),
      'overlay tước Tab 1 một lập trường là tải hỏng')
    assert(!isUsableOverlay({ ...overlay, stances: {
      ...overlay.stances,
      [stanceKey35]: { ...overlay.stances[stanceKey35],
        argumentChain: [] } } }),
      'overlay tước chuỗi Tab 4 là tải hỏng')
    assert(!isUsableOverlay({ ...overlay, records: {
      ...overlay.records,
      [recordKey35]: { ...overlay.records[recordKey35],
        cloze: null } } }),
      'overlay thiếu cloze so với counts là tải hỏng')
    assert(!isUsableOverlay({ ...overlay, records: {
      ...overlay.records,
      [recordKey35]: { ...overlay.records[recordKey35],
        assembly: null } } }),
      'overlay thiếu assembly so với counts là tải hỏng')
  }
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
  // Class-closure C37: modifier đã xác định nên không còn
  // needsReview (649 ca cũ đều thuộc lớp này).
  assert.equal(c.needsReview, false)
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
assert.equal(detectLinker('This, however, is different.').text, 'however',
  'however chen giữa câu là từ nối tương phản (round 32)')
assert.equal(detectLinker(
  'Public museums and galleries nevertheless offer cultural experiences.').text,
  'nevertheless', 'nevertheless trước động từ phải được nhận (de105)')
// Biên từ: bốn ca audit §6.1 phải bị loại.
assert.equal(findCueOccurrences('unaffordable housing is common', 'affordable housing').length, 0)
assert.equal(findCueOccurrences('pedestrian zones expand', 'pedestrian zone').length, 0)
assert.equal(findCueOccurrences('he routinely speeds', 'routinely speed').length, 0)
assert.equal(findCueOccurrences('environmental footprints grow', 'environmental footprint').length, 0)
assert.equal(findCueOccurrences('Affordable housing matters; affordable housing helps.', 'affordable housing').length, 2)
assert.equal(spanIsSafe('unaffordable housing', { start: 2, end: 20, text: 'affordable housing' }), false)
// Fragment vocab examples: NP/AdjP fragments and subjectless
// imperatives are fragments; full declaratives (incl. noun homographs
// and -ed modifiers) are not.
for (const frag of ['Protection through regulation and policy.',
  'Reduce income and environmental barriers.',
  'An informal meeting afterwards.',
  'Distribute public resources by need.',
  'Greater priority to career preparation.']) {
  assert.equal(isFragmentExample(frag), true, frag)
}
for (const full of ['Access to medical care matters.',
  'Colleagues may meet only during scheduled calls.',
  'Employers struggle to retain trained staff between terms.',
  'Elderly care should be funded as an essential public service.']) {
  assert.equal(isFragmentExample(full), false, full)
}
// Broader/narrower: shortened condition subjects keep direction;
// third-party comparisons stay related instead of inverting.
assert.equal(deriveRelation({
  term: 'cultural exchange', near_synonym: 'sharing cultural traditions',
  near_synonym_conditions: 'Sharing traditions chỉ chia sẻ truyền thống, hẹp hơn exchange vì exchange còn gồm tiếp xúc hai chiều.',
}, 'Cultural exchange can build mutual understanding.'), 'narrower')
assert.equal(deriveRelation({
  term: 'the impact of news coverage',
  near_synonym: 'the impact of the media',
  near_synonym_conditions: 'The media rộng hơn news coverage vì còn gồm giải trí và quảng cáo.',
}, 'The impact of news coverage can shape public debate.'), 'broader')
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
  // Round 32/33: however ngay sau chủ ngữ ("teams, however,
  // benefit") và sau động từ ("teams benefit, however, from
  // speed") đều là trật tự tự nhiên.
  assert(checkAssemblyOrder(assembly, ['subj', 'link', 'verb', 'pp']).ok,
    'however medial sau chủ ngữ phải được nhận')
  assert(checkAssemblyOrder(assembly, ['subj', 'verb', 'link', 'pp']).ok,
    'however medial sau động từ phải được nhận')
  for (const order of permutations(['link', 'subj', 'verb', 'pp'])) {
    const expected = (order[0] === 'link'
        || order[order.length - 1] === 'link'
        || order.join() === 'subj,link,verb,pp'
        || order.join() === 'subj,verb,link,pp')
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
  // Two movable chunks: one fronted + one final, swapping which
  // one fronts, stacking both at the front, or stacking
  // because + although at the end is accepted (round 32/34: hai
  // adjunct cùng lên đầu tự nhiên; although + because ở cuối bị
  // từ chối vì because dính vào mệnh đề although); parking one
  // in the middle is rejected.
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
  assert(checkAssemblyOrder(twoMovable,
    ['subj', 'verb', 'final', 'front']).ok,
    'because + although xếp chồng cuối câu phải được nhận')
  for (const order of [['front', 'final', 'subj', 'verb'],
    ['final', 'front', 'subj', 'verb']]) {
    assert(checkAssemblyOrder(twoMovable, order).ok,
      `hai adjunct cùng đầu phải được nhận: ${order.join(',')}`)
  }
  assert(!checkAssemblyOrder(twoMovable,
    ['subj', 'verb', 'front', 'final']).ok,
    'although + because xếp chồng cuối câu phải bị từ chối (round 34)')
  for (const order of [['subj', 'front', 'verb', 'final'],
    ['front', 'subj', 'final', 'verb']]) {
    assert(!checkAssemblyOrder(twoMovable, order).ok,
      `movable kẹt giữa mệnh đề chính phải bị từ chối: ${order.join(',')}`)
  }
  for (const order of permutations(['front', 'subj', 'verb', 'final'])) {
    const expected = order.indexOf('subj') < order.indexOf('verb')
      && !order.slice(order.indexOf('subj') + 1,
          order.indexOf('verb')).some(id =>
          id === 'front' || id === 'final')
      && order.join() !== 'subj,verb,front,final'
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

// Frame slot typing: ngữ cảnh ép loại, placeholder nội dung không thành NP,
// giới từ kép được sửa nhãn, because/because of đối chiếu câu mẫu.
{
  const types = (pattern, en) => makeFrame(pattern, en).slots.map(x => x.type)
  assert.deepEqual(types('[luận điểm] + because [lý do]',
    'Games help because they combine activity.'), ['content', 'clause'])
  // because [mệnh đề lý do…]; [view B] can…: động từ sau slot kế tiếp
  // không hạ mệnh đề lý do thành cụm danh từ chủ ngữ (2026 de151).
  const becauseReason = makeFrame(
    'On balance, [view A đầy đủ], because [mệnh đề lý do: ba lý do song song]; [view B] can support, but should not replace [án].',
    'On balance, all lawbreakers should be sent to prison, because certain custody deters crime, treats comparable cases alike and gives victims clear justice; rehabilitation can support prisoners, but it should not replace the sentence.')
  assert.equal(becauseReason.slots[1].type, 'clause')
  assert.equal(becauseReason.slots[1].labelVi,
    'mệnh đề lý do: ba lý do song song')
  const becauseOf = makeFrame('[luận điểm] + because [lý do]',
    'I regard it as key because of its role in strategy.')
  assert(becauseOf.pattern.includes('because of [lý do]'),
    'frame because phải sửa thành because of theo câu mẫu')
  assert.deepEqual(becauseOf.slots.map(x => x.type), ['content', 'noun_phrase'])
  assert.deepEqual(types('[x] because of both [cause 1] and [cause 2]',
    'x because of both demands and priorities.'),
    ['content', 'noun_phrase', 'noun_phrase'])
  assert.deepEqual(types('If [điều kiện], [hệ quả]',
    'If lessons focus on events, students lose time.'), ['clause', 'content'])
  assert.deepEqual(types('[a] + so [hệ quả] + but [vế đối lập]',
    'Costs rise, so families struggle, but support helps.'),
    ['content', 'clause', 'clause'])
  assert.deepEqual(types('[a] + therefore [hệ quả]',
    'Cuts could therefore reduce capacity.'), ['noun_phrase', 'verb_phrase'])
  assert.deepEqual(types('[a] + without [điều kiện thiếu vắng]',
    'Schools build awareness without sacrificing core learning.'),
    ['content', 'verb_ing'])
  assert.deepEqual(types('[a] + without [điều kiện thiếu vắng]',
    'Punishment without appropriate support may fail.'),
    ['content', 'noun_phrase'])
  assert.deepEqual(types('[a] rather than [lựa chọn bị thay thế]',
    'Games use common objects rather than specialised devices.'),
    ['content', 'noun_phrase'])
  assert.deepEqual(types('[a] rather than [lựa chọn bị thay thế]',
    'A workshop could recruit graduates rather than wait several years.'),
    ['content', 'bare_infinitive'])
  assert.deepEqual(types('[a] + by + V-ing [cách thức]',
    'by embedding news in subjects'), ['content', 'verb_ing'])
  const doublePrep = makeFrame('From [cụm giới từ chỉ bối cảnh/phạm vi], [hệ quả]',
    'From small towns, people move.')
  assert(!/From \[cụm giới từ/.test(doublePrep.pattern),
    'pattern không được còn giới từ kép')
  assert.equal(doublePrep.slots[0].type, 'noun_phrase')
  const outline = makeFrame('[luận điểm chính của đoạn] — cụm then chốt: games.',
    'Traditional games help children.')
  assert.equal(outline.kind, 'outline')
  assert.equal(outline.slots[0].type, 'content',
    'placeholder nội dung một khối không bị gán cụm danh từ')
  assert.deepEqual(types('learn to [kỹ năng]',
    'children learn to solve problems.'), ['verb_phrase'])
  assert.deepEqual(types('is linked to [nguyên nhân]',
    'offending is linked to addiction.'), ['noun_phrase'])
  assert.deepEqual(types('access to [thông tin]',
    'access to information matters.'), ['noun_phrase'])
  assert.deepEqual(types('contribute to [hệ quả]',
    'contribute to reducing emissions.'), ['verb_ing'])
  assert.deepEqual(types('the only way to [mục tiêu]',
    'the only way to end poverty.'), ['verb_phrase'])
  assert.deepEqual(types('[a] rather than [b]',
    'learn in workshops rather than in classrooms.'),
    ['content', 'prepositional_phrase'])
  assert.deepEqual(types('[a] rather than [b]',
    'support rather than punishment.'), ['content', 'noun_phrase'])
  assert.deepEqual(types('[a] rather than [b]',
    'rather than simply punish offenders, schools help.'),
    ['content', 'bare_infinitive'])
  const atFrame = makeFrame('At [cụm giới từ chỉ bối cảnh], [hệ quả]',
    'At family meals, phones distract.')
  assert(!/At \[cụm giới từ/.test(atFrame.pattern),
    'At [cụm giới từ…] phải sửa thành cụm danh từ')
  assert.equal(atFrame.slots[0].type, 'noun_phrase')
  // "at [tính từ bổ nghĩa] rates" (at different rates): tính từ bổ
  // nghĩa cho danh từ sau at, không phải cụm danh từ/giới từ kép.
  assert.deepEqual(types('learners may develop at [tính từ bổ nghĩa] rates',
    'learners may develop at different rates.'), ['adjective_phrase'])
  assert.deepEqual(types('[a] than [b]',
    'more expensive than in previous generations.'),
    ['content', 'prepositional_phrase'])
  assert.deepEqual(types('[a] than [b]', 'better than it was before.'),
    ['content', 'clause'])
  assert.deepEqual(types('[a] than [b]',
    'more important than ever before.'), ['content', 'adverbial'])
  assert.deepEqual(types('[a] than [b]', 'more effective than prison.'),
    ['content', 'noun_phrase'])
  assert.deepEqual(types('while [b], [a]',
    'while protecting time, schools help.'), ['verb_ing', 'content'])
  assert.deepEqual(types('while [b], [a]',
    'while visitors ask questions, residents explain.'),
    ['clause', 'content'])
  assert.deepEqual(types('while [b], [a]',
    'while still young, children learn.'), ['adjective_phrase', 'content'])
  assert.deepEqual(types('[a] but [b]', 'not punishment but support.'),
    ['content', 'noun_phrase'])
  assert.deepEqual(types('[a] but [b]',
    'can help but also require effort.'), ['content', 'verb_phrase'])
  assert.deepEqual(types('[a] but [b]',
    'costs rise, but support helps families.'), ['content', 'clause'])
  // Chip while/think/before theo complement thật (round8).
  assert.deepEqual(types('[a] while [mệnh đề đối chiếu]',
    'Residents explain while visitors inspect the site.'),
    ['content', 'clause'])
  assert.deepEqual(types('[a] while [mệnh đề đối chiếu]',
    'Residents explain while protecting the site.'),
    ['content', 'verb_ing'])
  assert.deepEqual(types('Some people think [quan điểm A]',
    'Some people think traditional games support development.'),
    ['clause'])
  assert.deepEqual(types('I believe [chủ thể] should [hành động]',
    'I believe governments should act.'),
    ['noun_phrase', 'verb_phrase'])
  assert.deepEqual(types('[a] before [mốc thời gian]',
    'Act before shortages become emergencies.'), ['content', 'clause'])
  assert.deepEqual(types('[a] before [mốc thời gian]',
    'Save before having a first child.'), ['content', 'verb_ing'])
  assert.deepEqual(types('[a] before [mốc thời gian]',
    'Prepare before a crisis.'), ['content', 'noun_phrase'])
  assert.equal(makeFrame('[could create alone]').slots[0].type, 'verb_phrase')
  assert.equal(makeFrame('[demand can grow]').slots[0].type, 'clause')
  assert.equal(makeFrame('[open a new branch]').slots[0].type, 'verb_phrase')
}
// Tab 4 relation theo cấu trúc lập trường.
{
  const rel = deriveRelationToPrev
  assert.equal(rel({ section: 'intro', slot: 'intro2', title: 'Lập trường của bài',
    en: 'Admittedly, costs rise, but I largely agree.', fn: 'stance',
    stanceId: 'largely_agree' }), 'stance_forecast')
  for (const stanceId of ['view_a_stronger', 'view_b_stronger']) {
    assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
      en: 'Supporters argue that X.', fn: 'topic_sentence', stanceId }), 'concession')
    // Thân 2 view không tự cân chỉ vì lập trường: không bằng chứng
    // cân trong câu thì contrast; có outweigh/on balance thì weighing.
    assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
      en: 'I believe Y.', fn: 'topic_sentence', stanceId }), 'contrast')
    assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
      en: 'I believe the benefits outweigh the costs.',
      fn: 'topic_sentence', stanceId }), 'weighing')
    assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
      en: 'On balance, this view is stronger.',
      fn: 'topic_sentence', stanceId }), 'weighing')
  }
  // Integrated: thân 1 quy chiếu phía thứ nhất mở quan điểm đó
  // (topic_view, round-26), thành phần còn lại quy chiếu phía kia
  // (contrast), không nhượng bộ/cân mặc định; outweigh nằm trong
  // mệnh đề quy chiếu không thành weighing của người viết. Thân 1
  // integrated không quy chiếu vẫn là thành phần A (addition).
  assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
    en: 'Those who stress hard work argue that effort drives success.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'topic_view')
  assert.equal(rel({ section: 'body1', slot: 'b1s1',
    title: 'Luận điểm chính (quan điểm A)',
    en: 'Supporters of the domestic-only view argue that charities '
      + 'should serve people within their own country first.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'topic_view')
  assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
    en: 'Hard work drives success for most households.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'addition')
  // Đầu thân 2 ghi rõ giải pháp là solution, không phải addition.
  assert.equal(rel({ section: 'body2', slot: 'b2s1',
    title: 'Luận điểm chính (giải pháp)',
    en: 'Quality of life can be protected through planned housing growth.',
    fn: 'topic_sentence', stanceId: 'default' }), 'solution')
  // Title round-26: Đối chiếu = comparison, Luận điểm bổ sung =
  // additional_reason, Luận điểm của phía ủng hộ = topic_sentence
  // với quan hệ topic_view ở slot không phải đầu thân.
  assert.equal(functionForTitle('body1', 'Đối chiếu'), 'comparison')
  assert.equal(functionForTitle('body2', 'Đối chiếu'), 'comparison')
  assert.equal(functionForTitle('body1', 'Luận điểm bổ sung'),
    'additional_reason')
  assert.equal(functionForTitle('body1', 'Luận điểm của phía ủng hộ'),
    'topic_sentence')
  // Round-29: Khuyến nghị = recommendation, quan hệ solution.
  assert.equal(functionForTitle('body1', 'Khuyến nghị'), 'recommendation')
  assert.equal(functionForTitle('body2', 'Khuyến nghị'), 'recommendation')
  assert.equal(rel({ section: 'body2', slot: 'b2s4', title: 'Khuyến nghị',
    en: 'News organisations should therefore report more positive stories.',
    fn: 'recommendation', stanceId: 'default' }), 'solution')
  assert.equal(rel({ section: 'body2',
    slot: 'b2g7_n22_de27_default_body2_distinct_3', title: 'Khuyến nghị',
    en: 'Editors should instead give credible positive developments '
      + 'regular prominence.',
    fn: 'recommendation', stanceId: 'default' }), 'solution')
  // Round-30: slot typing theo span thật — tính từ vị ngữ, danh từ
  // đầu cụm, động từ chính/phối hợp và trạng ngữ không bị nhãn/chip
  // danh từ bổ nghĩa/cụm danh từ.
  assert.deepEqual(makeFrame(
    'because people who are already [nội dung] need help now.',
    'because people who are already ill need help now.').slots,
    [{ labelVi: 'tính từ bổ ngữ', type: 'adjective_phrase' }])
  // Round-31: đầu cụm sau tính từ bổ nghĩa là danh từ đầu cụm chủ
  // ngữ, không phải cả cụm danh từ chủ ngữ.
  assert.deepEqual(makeFrame('A meaningful [nội dung] encompasses family.',
    'A meaningful life encompasses family.').slots,
    [{ labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' }])
  assert.deepEqual(makeFrame('Admittedly, medical [nội dung] links '
    + 'healthy eating.', 'Admittedly, medical evidence links healthy '
    + 'eating.').slots,
    [{ labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' }])
  // Class-closure C19: động từ đơn là động từ chính, không
  // ghi cụm động từ chính dạy sai kích thước.
  assert.deepEqual(makeFrame('movements each [nội dung] distinct values.',
    'movements each express distinct values.').slots,
    [{ labelVi: 'động từ chính', type: 'content' }])
  assert.deepEqual(makeFrame('opportunities to practise writing and '
    + '[nội dung] information actively.',
    'opportunities to practise writing and process information '
    + 'actively.').slots,
    [{ labelVi: 'động từ chính', type: 'content' }])
  assert.deepEqual(makeFrame('than through [nội dung] academic lessons.',
    'than through predominantly academic lessons.').slots,
    [{ labelVi: 'trạng ngữ', type: 'adverbial' }])
  assert.deepEqual(makeFrame('receive help for [nội dung] to address '
    + 'difficulties.', 'receive help for long enough to address '
    + 'difficulties.').slots,
    [{ labelVi: 'trạng ngữ', type: 'adverbial' }])
  // Đầu cụm danh từ thật vẫn là danh từ bổ nghĩa.
  assert.deepEqual(makeFrame('because [nội dung] change creates pressure.',
    'because climate change creates pressure.').slots,
    [{ labelVi: 'danh từ bổ nghĩa', type: 'content' }])
  // Cloze hint: limited bổ nghĩa cho đầu cụm budget, không phải
  // danh từ bổ nghĩa research trong compound phối hợp.
  assert.equal(correctClozeHintVi(
    { span: { start: 20, end: 27, text: 'limited' },
      hintVi: 'Tính từ đứng trước “research” trong cụm danh từ của câu mẫu.' },
    'A government with a limited research and infrastructure budget '
    + 'may have to choose.'),
    'Phân từ quá khứ bổ nghĩa cho “budget” trong cụm danh từ của câu mẫu.')
  // Movable round-30/31: on balance medial sau although/if và cuối
  // câu, PP mở đầu xuống cuối, because cắt hai mảnh lên đầu, when
  // mở đầu xuống cuối. Round 34: although xuống cuối sau mệnh đề
  // độc lập sau dấu chấm phẩy dính vào mệnh đề gần nhất nên bị
  // từ chối (de26 intro2), ngược kỳ vọng round-31 cũ.
  const asm30 = (texts, movable = []) => ({
    chunks: texts.map((text, i) => ({ id: `c${i + 1}`, text,
      role: i === 0 && /^after\b/i.test(text)
        ? 'prepositional_phrase'
        : i === 0 && /^when\b/i.test(text)
          ? 'subordinate_clause' : 'main_clause' })),
    precedence: [], movable, equivalent: [] })
  const althoughMovable30 = [{ ids: ['c5'], variants: { c5: {
    initial: 'Although taxing unhealthy food can discourage '
      + 'consumption,',
    final: 'although taxing unhealthy food can discourage consumption' } } }]
  assert.equal(checkAssemblyOrder(asm30(
    ['On balance,', 'making vegetables cheaper', 'is',
      'the most direct way,',
      'although taxing unhealthy food can discourage consumption.'],
    althoughMovable30), ['c5', 'c1', 'c2', 'c3', 'c4']).ok, true)
  assert.equal(checkAssemblyOrder(asm30(
    ['On balance,', 'the independence gained', 'outweighs the pressure',
      'for many students.']), ['c2', 'c3', 'c4', 'c1']).ok, true)
  assert.equal(checkAssemblyOrder(asm30(
    ['After a loss,', 'a coach', 'can ask',
      'young players to identify one decision.']),
    ['c2', 'c3', 'c4', 'c1']).ok, true)
  assert.equal(checkAssemblyOrder(asm30(
    ['Older people today', 'have', 'a better life',
      'because practical services support independence',
      'and modern communication helps them stay connected.']),
    ['c4', 'c5', 'c1', 'c2', 'c3']).ok, true)
  assert.equal(checkAssemblyOrder(asm30(
    ['When the worker returns,', 'ordinary living costs',
      'may still leave', 'little room.']),
    ['c2', 'c3', 'c4', 'c1']).ok, true)
  assert.equal(checkAssemblyOrder(asm30(
    ['Although sharing personal data creates privacy risks,', 'I',
      'consider the trend mainly positive',
      'because it makes banking more convenient;',
      'strong safeguards are limits',
      'that must be maintained.'],
    [{ ids: ['c1'], variants: { c1: {
      initial: 'Although sharing personal data creates privacy risks,',
      final: ', although sharing personal data creates privacy risks' } } }]),
    ['c2', 'c3', 'c4', 'c5', 'c6', 'c1']).ok, false)
  // Title/function/relation round-30 khớp nhau.
  assert.deepEqual(derivedFunctionTitle('body2', 'Tổng hợp hai phía',
    'Governments should therefore fund science generously while '
    + 'protecting a basic level for every other subject.',
    'Tổng hợp hai phía', 'largely_agree', ''),
    { fn: 'recommendation', title: 'Khuyến nghị' })
  assert.deepEqual(derivedFunctionTitle('body1', 'Hệ quả',
    'Together, education and healthcare show whether economic '
    + 'progress brings healthier lives.',
    'Hệ quả', 'default', ''),
    { fn: 'synthesis', title: 'Tổng hợp hai phía' })
  assert.deepEqual(derivedFunctionTitle('body1', 'Hệ quả',
    'Many communities fear that globalisation will erase their '
    + 'distinctive identities.', 'Hệ quả', 'view_a_stronger', ''),
    { fn: 'additional_reason', title: 'Lý do bổ sung' })
  assert.deepEqual(derivedFunctionTitle('body2', 'Hệ quả',
    'The effect depends more on credible enforcement than on '
    + 'assuming that longer prison terms always produce stronger '
    + 'deterrence.', 'Hệ quả', 'completely_disagree', ''),
    { fn: 'limitation', title: 'Giới hạn/điều kiện' })
  assert.equal(rel({ section: 'body2', slot: 'b2s3',
    title: 'Tổng hợp hai phía',
    en: 'Governments should therefore fund science generously.',
    fn: 'synthesis', stanceId: 'largely_agree' }), 'solution')
  assert.equal(rel({ section: 'body1', slot: 'b1_six_p_result',
    title: 'Luận điểm của phía ủng hộ',
    en: 'Supporters therefore argue that only a shared commitment '
      + 'can limit this leakage.',
    fn: 'topic_sentence', stanceId: 'largely_disagree' }), 'topic_view')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'Those who stress background argue that money shapes success.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'contrast')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'Supporters of alternatives argue that they can be better than custody.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'contrast')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'By the same criterion, wider access reduces the need for buildings.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'addition')
  // Chỉ nhượng bộ rõ / người viết tự cân mới đổi nhãn integrated.
  assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
    en: 'Admittedly, costs rise for small towns.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'concession')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'On balance, the benefits outweigh the costs.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'weighing')
  // "Cân trọng lượng" không bằng chứng cân -> fallback theo câu; có
  // bằng chứng thật thì không fallback.
  assert.equal(weighingFallback(
    'Over time, poorer sleep can leave users more anxious.')?.fn,
    'consequence')
  assert.equal(weighingFallback(
    'By contrast, a non-essential flight can simply be postponed.')?.fn,
    'comparison')
  assert.equal(weighingFallback(
    'A sound strategy should address both sectors rather than one.')?.fn,
    'synthesis')
  assert.equal(weighingFallback(
    'Some argue that optional languages let students use their strengths.')?.fn,
    'additional_reason')
  assert.equal(weighingFallback(
    'On balance, the benefits outweigh the disadvantages.'), null)
  assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
    en: 'Admittedly, X.', fn: 'topic_sentence', stanceId: 'largely_disagree' }), 'concession')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'However, Y.', fn: 'topic_sentence', stanceId: 'largely_disagree' }), 'contrast')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'However, the benefits outweigh the costs.',
    fn: 'topic_sentence', stanceId: 'largely_disagree' }), 'weighing')
  // Integrated synthesis/specification: người viết tự tích hợp hai
  // phía là synthesis; "on the ... side" sau câu nêu cả hai mặt là
  // specification, sau thân một phía là contrast.
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'Integrating news into existing lessons captures its benefits '
      + 'without creating a separate subject.',
    fn: 'topic_sentence', stanceId: 'integrated' }), 'synthesis')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'On the positive side, costs fall.',
    fn: 'topic_sentence', stanceId: 'integrated',
    body1HeadEn: 'The effects are mixed for households.' }), 'specification')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'On the positive side, costs fall.',
    fn: 'topic_sentence', stanceId: 'integrated',
    body1HeadEn: 'Costs rise for households.' }), 'contrast')
  assert.equal(rel({ section: 'body1', slot: 'b1s1', title: 'Luận điểm chính',
    en: 'X matters.', fn: 'topic_sentence', stanceId: 'completely_agree' }), 'reason')
  assert.equal(rel({ section: 'body2', slot: 'b2s1', title: 'Luận điểm chính',
    en: 'Y also matters.', fn: 'topic_sentence', stanceId: 'completely_agree' }), 'addition')
}
// Gần nghĩa: false positive bị hạ, mạo từ được sửa, không bịa câu thử thay.
{
  const punished = buildNearSynonym({
    term: 'punished in the same way as adults', near_synonym: 'adult-level penalties',
    near_synonym_conditions: 'Adult-level penalties yếu hơn: mức phạt tương đương, chưa chắc cùng cách phạt.',
  }, 'Young people should not be punished in the same way as adults.')
  assert.notEqual(punished.relation, 'substitutable_in_context')
  assert.equal(punished.substitutionTest, undefined)
  const carbon = buildNearSynonym({
    term: 'carbon footprint', near_synonym: 'carbon emissions',
    near_synonym_conditions: 'Footprint là tổng tác động quy về CO2 tương đương của người/hoạt động.',
  }, "Flying can dominate an individual's carbon footprint.")
  assert.notEqual(carbon.relation, 'substitutable_in_context')
  const article = buildNearSynonym({
    term: 'in-person meeting', near_synonym: 'face-to-face meeting',
    near_synonym_conditions: 'Hai cụm gần như thay thế được.',
  }, 'Conversation after an in-person meeting matters.')
  assert.equal(article.relation, 'substitutable_in_context')
  assert.equal(article.substitutionTest,
    'Conversation after a face-to-face meeting matters.')
  assert.equal(safeSubstitutionTest('Physical books need no device.',
    'physical book', 'printed book'), null,
    'không thay mảnh trong dạng số nhiều')
  const hedged = buildNearSynonym({
    term: 'economic growth', near_synonym: 'economic expansion',
    near_synonym_conditions: 'Thay được khi nói xu hướng chung.',
  }, 'Economic growth can create jobs.')
  assert.notEqual(hedged.relation, 'substitutable_in_context')
  const noExample = buildNearSynonym({
    term: 'boost sales', near_synonym: 'increase sales',
    relation: 'substitutable_in_context',
    near_synonym_conditions: 'Boost nhấn mạnh đẩy tăng mạnh.',
  }, '')
  assert.notEqual(noExample.relation, 'substitutable_in_context')
  assert.equal(noExample.substitutionTest, undefined)
  const deadlines = buildNearSynonym({
    term: 'deadlines', near_synonym: 'due dates',
    near_synonym_conditions: 'Cùng nghĩa; deadlines nhấn hậu quả trễ hạn.',
  }, 'Several deadlines may fall in one week.')
  assert.equal(deadlines.relation, 'substitutable_in_context')
  assert.equal(deadlines.substitutionTest,
    'Several due dates may fall in one week.')
}
// Idea trùng vi / nhãn+vi bị ẩn; idea khác thật vẫn hiện.
{
  assert(isIdeaDuplicate('Trò chơi đồng đội buộc trẻ vận động',
    'Ví dụ, trò chơi đồng đội buộc trẻ vận động, thương lượng luật chơi.'))
  assert(isIdeaDuplicate('Minh họa Trò chơi đồng đội buộc trẻ vận động.',
    'Trò chơi đồng đội buộc trẻ vận động.', 'Minh họa'))
  assert(!isIdeaDuplicate('Lý do chính là chi phí thấp',
    'Trò chơi đồng đội buộc trẻ vận động ngoài trời.'))
}
// Assembly preview: danh từ riêng giữ chữ hoa, từ thông thường hạ sau phẩy;
// đáp án cloze bị che trong mảnh/aria/xem trước trước lần thử đầu tiên.
{
  assert.equal(assembleChunkText(
    ['Although costs rise,', 'London families still benefit'],
    'Although costs rise, London families still benefit.'),
    'Although costs rise, London families still benefit.')
  assert.equal(assembleChunkText(
    ['Although costs rise,', 'The government should act'], 'x.'),
    'Although costs rise, the government should act.')
  for (const [chunk, expected] of [
    ['Children still benefit', 'children still benefit'],
    ['Parents and teachers act', 'parents and teachers act'],
    ['Governments should act', 'governments should act'],
    ['Supporters argue otherwise', 'supporters argue otherwise'],
    ['Removing barriers helps', 'removing barriers helps'],
    ['English lessons help', 'English lessons help'],
    ['January intake grows', 'January intake grows'],
  ]) {
    assert.equal(assembleChunkText(['Although costs rise,', chunk], 'x.'),
      `Although costs rise, ${expected}.`, chunk)
  }
  assert.equal(assembleChunkText(
    ['Costs rise;', 'Supporters argue otherwise'], 'x.'),
    'Costs rise; supporters argue otherwise.')
  {
    const byAssembly = deriveByGerundMovable({
      chunks: [
        { id: 'c1', role: 'adverbial', text: 'By studying global issues,' },
        { id: 'c2', role: 'subject_np', text: 'students' },
        { id: 'c3', role: 'verb_phrase', text: 'learn' },
      ],
      precedence: [['c1', 'c2'], ['c2', 'c3']], movable: [], equivalent: [],
    })
    assert(checkAssemblyOrder(byAssembly, ['c1', 'c2', 'c3']).ok)
    assert(checkAssemblyOrder(byAssembly, ['c2', 'c3', 'c1']).ok,
      'By+V-ing chuyển xuống cuối câu phải được nhận')
    assert(!checkAssemblyOrder(byAssembly, ['c2', 'c1', 'c3']).ok,
      'By+V-ing ở giữa câu vẫn phải bị từ chối')
    assert.equal(byAssembly.movable[0].variants.c1.final,
      'by studying global issues')
    const split = deriveByGerundMovable({
      chunks: [
        { id: 'c1', role: 'adverbial', text: 'By combining ideas and' },
        { id: 'c2', role: 'part', text: 'traditions, contact' },
        { id: 'c3', role: 'verb_phrase', text: 'drives innovation' },
      ],
      precedence: [], movable: [], equivalent: [],
    })
    assert.equal(split.movable.length, 0,
      'mảnh By bị cắt giữa cụm không được suy movable')
    // Whole coordinated gerund list in one chunk (2025/de48 pattern,
    // 3 records) is movable as a whole; only a list cut across
    // chunks is refused.
    const wholeList = deriveByGerundMovable({
      chunks: [
        { id: 'c1', role: 'adverbial',
          text: 'By taxing unhealthy food, subsidising fresh produce, '
            + 'and requiring clear nutritional labelling,' },
        { id: 'c2', role: 'subject_np', text: 'governments' },
        { id: 'c3', role: 'verb_phrase', text: 'can nudge' },
        { id: 'c4', role: 'complement',
          text: 'citizens towards better diets.' },
      ],
      precedence: [['c2', 'c3'], ['c3', 'c4']],
      movable: [{ ids: ['c1'], variants: { c1: {
        initial: 'By taxing unhealthy food, subsidising fresh produce, '
          + 'and requiring clear nutritional labelling,',
        final: ', by taxing unhealthy food, subsidising fresh '
          + 'produce, and requiring clear nutritional labelling' } } }],
      equivalent: [],
    })
    assert(checkAssemblyOrder(wholeList, ['c1', 'c2', 'c3', 'c4']).ok)
    assert(checkAssemblyOrder(wholeList, ['c2', 'c3', 'c4', 'c1']).ok,
      'cụm By chứa trọn danh sách phối hợp chuyển xuống cuối được')
    const finalBy = (rest, last) => deriveByGerundMovable({
      chunks: [
        { id: 'c1', role: 'part', text: rest },
        { id: 'c2', role: 'part', text: 'can help' },
        { id: 'c3', role: 'adverbial', text: last },
      ],
      precedence: [], movable: [], equivalent: [],
    }).movable.length
    assert.equal(finalBy('Tourists', 'by respecting host communities'), 1,
      'by-gerund subject-controlled phải suy movable')
    assert.equal(finalBy(
      'I largely agree that smaller classes offer advantages',
      'by giving pupils more feedback'), 0,
      'by-gerund thuộc mệnh đề that không được suy movable')
    assert.equal(deriveByGerundMovable({ chunks: [
      { id: 'c1', role: 'part', text: 'The disadvantages' },
      { id: 'c2', role: 'part', text: 'caused' },
      { id: 'c3', role: 'adverbial', text: 'by entering work early' },
    ], precedence: [], movable: [], equivalent: [] }).movable.length, 0,
      'by-gerund bổ ngữ caused không được suy movable')
    assert.equal(deriveByGerundMovable({ chunks: [
      { id: 'c1', role: 'part', text: 'Consumers' },
      { id: 'c2', role: 'part', text: 'remain uninfluenced' },
      { id: 'c3', role: 'adverbial', text: 'by advertising' },
    ], precedence: [], movable: [], equivalent: [] }).movable.length, 0,
      'by + danh từ -ing không được suy movable')
  }
  {
    const stance = {
      body1: {
        primary: { b1s1: { idea: 'Luận điểm chung' },
          b1s2: { idea: 'Cơ chế chính riêng' } },
        g7_13_main: { b1s1: { idea: 'Luận điểm chung' },
          b1s2: { idea: 'Cơ chế main khác' } },
        editorial_2026_alternative: { b1s1: { idea: 'Luận điểm chung' },
          b1s2: { idea: 'Hướng thay thế riêng' } },
      },
      route_labels: { body1: {
        editorial_2026_alternative: 'Thay thế (biên tập 2026)' } },
    }
    const entries = routeMenuEntries(stance, 'body1',
      ['primary', 'g7_13_main', 'editorial_2026_alternative'])
    const labels = entries.map(([, label]) => label)
    assert.equal(new Set(labels).size, 3, labels.join(' | '))
    assert(!labels.some(l => /biên tập|editorial/i.test(l)), labels.join(' | '))
    assert(labels[2].includes('hướng thay thế riêng'), labels[2])
  }
  {
    // Gist dài hơn 100 ký tự không bị cắt giữa cụm; nhãn dữ liệu kết thúc
    // bằng dấu ba chấm bị suy lại thành nhãn hoàn chỉnh.
    const longGist = 'học sinh có thể có ít thời gian hơn để phát triển '
      + 'kỹ năng cốt lõi trong toán và khoa học khi chương trình đã kín'
    const stance = {
      body1: {
        primary: { b1s1: { idea: 'Luận điểm chung' },
          b1s2: { idea: `Hệ quả: ${longGist}` } },
        alternative: { b1s1: { idea: 'Luận điểm chung' },
          b1s2: { idea: 'Hướng thay thế riêng hoàn chỉnh' } },
      },
      route_labels: { body1: { primary: 'Chính — học sinh có thể có ít…' } },
    }
    const entries = routeMenuEntries(stance, 'body1', ['primary', 'alternative'])
    assert(entries[0][1].includes(longGist), entries[0][1])
    assert(!entries.some(([, l]) => l.includes('…')), entries.join(' | '))
  }
  const cloze = { span: { start: 11, end: 16, text: 'argue' },
    answers: ['argue', 'contend'] }
  for (const shown of ['Supporters argue that costs rise',
    'Gỡ mảnh: supporters argue that',
    assembleChunkText(['Supporters argue that', 'costs rise'], 'x.')]) {
    const masked = maskClozeAnswers(shown, cloze)
    assert(!/\b(argue|contend)\b/i.test(masked),
      `đáp án cloze lộ trong assembly: ${masked}`)
    assert(masked.includes('____'))
  }
  // Code invariant: tray/chosen/aria/preview/feedback đều đi qua displayText.
  const lab = readFileSync('language-lab.js', 'utf8')
  for (const needle of ['displayText(movableForm(chunkById(id), i))',
    'displayText(chunk.text)', 'displayText(assembledText())',
    'displayText(sentenceEn)', 'displayText(a.text)',
    'assemblySentenceParts(']) {
    assert(lab.includes(needle), `assembly chưa che đáp án cloze: ${needle}`)
  }
}

// Round-5 tab3 derivation: modifier, subject/than NP, wh-, so, fake by,
// multi-sentence marking, cloze hint POS, assembly casing/stranded.
{
  const topic = { function: 'topic_sentence' }
  assert.deepEqual(classifyRecord(
    { section: 'body1', title: 'Luận điểm chính (nhượng bộ)', en: 'Costs rise.' },
    topic).modifiers, ['concession'])
  assert.deepEqual(classifyRecord(
    { section: 'body2', title: 'Luận điểm chính', en: 'However, costs rise.' },
    topic).modifiers, ['contrast'])
  assert.deepEqual(classifyRecord(
    { section: 'body2', title: 'Luận điểm chính (đối lập)', en: 'Costs rise.' },
    topic).modifiers, ['contrast'])
  const types = (pattern, en) => makeFrame(pattern, en).slots.map(x => x.type)
  assert.deepEqual(types('while [chủ thể] can [hành động]',
    'while funding can support schools.'), ['noun_phrase', 'verb_phrase'])
  assert.deepEqual(types('because [thiết bị số] are faster',
    'because digital devices are faster.'), ['noun_phrase'])
  assert.deepEqual(types('[a] + than [đối tượng so sánh]',
    'more effective than prison.'), ['content', 'noun_phrase'])
  assert.deepEqual(types('[a] + than [đối tượng so sánh]',
    'higher than a single diagram would.'), ['content', 'clause'],
    'than + NP + would là mệnh đề tỉnh lược')
  assert.deepEqual(types('[a] + who [mệnh đề quan hệ bổ nghĩa]',
    'deciding who enrols matters.'), ['content', 'indirect_question'])
  assert.deepEqual(types('[a] + which [mệnh đề quan hệ bổ nghĩa]',
    'change which qualities they value.'), ['content', 'indirect_question'])
  assert.deepEqual(types('[a] + which to V [mệnh đề quan hệ rút gọn]',
    'a period in which to rebuild.'), ['content', 'relative_to_infinitive'])
  assert.deepEqual(types('[a] + which to V [mệnh đề quan hệ rút gọn]',
    'a base from which to rebuild.'), ['content', 'relative_to_infinitive'])
  assert.equal(makeFrame('[a] + so [hệ quả] + so that [mục đích]',
    'costs rise so that families can save.').pattern,
    '[a] + so that [mục đích]')
  assert.equal(makeFrame('[a] + so [hệ quả] + so that [mục đích]',
    'taxes rise, so that part of the revenue funds schools.').pattern,
    '[a] + so [hệ quả]')
  assert.equal(makeFrame('[a] + by + V-ing [cách thức]',
    'consumers remain uninfluenced by advertising.').pattern,
    '[a] + by [tác nhân/cụm danh từ sau by]')
  assert.equal(makeFrame('[a] + because [lý do]',
    'Costs rise. However, families adapt because support helps.').pattern,
    'Câu 1: [a]. Câu 2: [mệnh đề chính] + because [lý do]')
  assert.equal(correctClozeHintVi(
    { hintVi: 'Tính từ đứng trước “the”', span: { start: 4, end: 10, text: 'narrow' } },
    'and narrow the results.'),
    'Động từ nguyên mẫu kết hợp với “the” trong câu mẫu.')
  assert.equal(correctClozeHintVi(
    { hintVi: 'Danh từ bổ nghĩa đứng trước “local”',
      span: { start: 0, end: 8, text: 'Learning' } },
    'Learning local customs and traditions can prevent misunderstandings.'),
    'Động từ dạng V-ing làm chủ ngữ, đi với “local” trong câu mẫu.')
  assert.equal(correctClozeHintVi(
    { hintVi: 'Danh từ bổ nghĩa đứng trước “time”',
      span: { start: 0, end: 8, text: 'Teaching' } },
    'Teaching time is limited.'),
    'Danh từ bổ nghĩa đứng trước “time”')
  // however ba vị trí + cloze sau "to": frame/gợi ý hiển thị phải
  // khớp trật tự và loại cụm thật, không theo formula/hint gốc.
  assert.equal(makeFrame(
    '[lập trường + mức độ] + however [vế đối lập] + where [mệnh đề bối cảnh] + who [mệnh đề quan hệ bổ nghĩa]',
    'It is true that databases create risks. However, I believe the advantages outweigh the disadvantages where organisations keep records and limit who can use them, because storage makes services faster.').pattern,
    'Câu 1: [câu riêng, không gộp vào khung câu 2]. Câu 2: However, [lập trường + mức độ] + where [mệnh đề bối cảnh] + who [mệnh đề quan hệ bổ nghĩa] + because [lý do]')
  assert.equal(makeFrame(
    'Admittedly, [lập trường + mức độ] + however [vế đối lập] + because [lý do]',
    'Admittedly, some advertising encourages purchases. However, I largely disagree because advertising informs consumers.').pattern,
    'Câu 1: Admittedly, [mệnh đề nhượng bộ]. Câu 2: However, [lập trường + mức độ] + because [lý do]')
  assert.equal(makeFrame(
    '[lập trường + mức độ] + because [lý do] + however [vế đối lập] + since [mệnh đề đi kèm]',
    'I largely disagree because damage can be reduced; however, growth is not the only way, since people need services.').pattern,
    '[lập trường + mức độ] + because [lý do]; however, [mệnh đề đối lập] + since [mệnh đề đi kèm]')
  const medialFrame = makeFrame(
    '[lý do trực tiếp của luận điểm] + however [vế đối lập] + when [mệnh đề thời gian/điều kiện]',
    'Unchecked ambition, however, can lead to harm when pursued without limits.')
  assert.equal(medialFrame.pattern,
    '[chủ ngữ: lý do trực tiếp của luận điểm], however, [cụm động từ chính đối lập] + when [mệnh đề thời gian/điều kiện]')
  assert.deepEqual(medialFrame.slots.map(x => x.type),
    ['noun_phrase', 'verb_phrase', 'clause'])
  assert.equal(makeFrame(
    '[tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + when [mệnh đề thời gian/điều kiện] + however [vế đối lập]',
    'I largely agree when assessments show gaps. Its importance alone, however, is not enough.').pattern,
    'Câu 1: [tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + when [mệnh đề thời gian/điều kiện]. Câu 2: [chủ ngữ], however, [cụm động từ chính đối lập]')
  const clozeAt = (en, text, hintVi) => correctClozeHintVi(
    { hintVi, span: { start: en.indexOf(text), end: en.indexOf(text) + text.length, text } }, en)
  assert.equal(clozeAt('Developers would need to show that it can solve a problem.',
    'show', 'Động từ chính đi với mệnh đề that ngay sau chỗ trống.'),
    'Động từ nguyên mẫu sau “to”, đi với mệnh đề that ngay sau chỗ trống.')
  assert.equal(clozeAt('Money mainly decides who gets the opportunity to demonstrate that capability.',
    'demonstrate', 'Động từ chính đi với mệnh đề that ngay sau chỗ trống.'),
    'Động từ nguyên mẫu sau “to”, kết hợp với “that capability” trong câu mẫu.')
  assert.equal(clozeAt('Graduates can contribute more effectively to research teams working on problems.',
    'research', 'Động từ kết hợp với “teams working” trong câu mẫu.'),
    'Danh từ bổ nghĩa đứng trước “teams” trong cụm danh từ của câu mẫu.')
  assert.equal(clozeAt('Any penalty should be limited to repeat offending where supervision failed.',
    'repeat', 'Động từ kết hợp với “offending where supervision” trong câu mẫu.'),
    'Tính từ đứng trước “offending” trong cụm danh từ của câu mẫu.')
  assert.equal(clozeAt('I give priority to developing relationships outside work.',
    'developing', 'Động từ dạng V-ing đi với “relationships outside work” trong câu mẫu.'),
    'Động từ dạng V-ing đi với “relationships outside work” trong câu mẫu.')
  assert.equal(assembleChunkText(
    ['Although costs rise,', 'A higher minimum age protects drivers'], 'x.'),
    'Although costs rise, a higher minimum age protects drivers.')
  const stranded = {
    chunks: [
      { id: 'subj', role: 'subject_np', text: 'The scheme' },
      { id: 'verb', role: 'verb_phrase', text: 'seems desirable simply' },
      { id: 'cause', role: 'subordinate_clause', text: 'because costs are low' },
    ],
    precedence: [['subj', 'verb']],
    movable: [{ ids: ['cause'], variants: { cause: {
      initial: 'Because costs are low,', final: 'because costs are low' } } }],
    equivalent: [],
  }
  assert(checkAssemblyOrder(stranded, ['subj', 'verb', 'cause']).ok)
  const strandedResult = checkAssemblyOrder(stranded, ['cause', 'subj', 'verb'])
  assert(!strandedResult.ok && strandedResult.reason === 'stranded_adverb',
    'đưa because lên đầu bỏ rơi simply ở cuối phải bị từ chối')
}

// Round 36 (D/F): guard corpus cho lớp accepted-bad bị từ chối,
// rejected-natural được nhận theo mẫu, chip/nhãn frame theo span
// thật. Đếm trên mọi trật tự plausible (cố định giữ thứ tự, nhóm
// movable liên tục) của academic-v2 như round 35.
{
  const counts36 = {
    origOrderBad: 0,
    howeverInsideNpPpAccepted: 0, phrasalVerbSplitAccepted: 0,
    pronounAttachmentAccepted: 0, duringRatherThanAccepted: 0,
    ifFrontAfterButAccepted: 0, ratherThanDanglingAccepted: 0,
    particularlyStrandedAccepted: 0,
    stackedConcessionBecauseAccepted: 0,
    becauseWhenWhereFrontAccepted: 0, ifAndFrontAccepted: 0,
    withoutParticularlyWhenFrontAccepted: 0,
    whenFrontStanceAccepted: 0, whileSecondClauseAccepted: 0,
    whileGerundCoordinatedAccepted: 0, whenIfMedialAccepted: 0,
    howeverFinalMainlyAccepted: 0,
    determinerOutsideNpChipBad: 0, subjectLabelInPpBad: 0,
    nounModifierHeadBad: 0, farSwallowedBad: 0,
    reciprocalSplitBad: 0, selfStudyAdjectiveBad: 0,
    headNounLabelled: 0, reciprocalMerged: 0, farRestored: 0 }
  const academic36 = readJson('academic-v2.json')
  const plausible36 = part => {
    const ids = part.chunks.map(c => c.id)
    const groups = (part.movable || []).map(g => g.ids || [])
    const movIds = new Set(groups.flat())
    const fixed = ids.filter(id => !movIds.has(id))
    const out = [], seen = new Set()
    const rec = (fi, remaining, acc) => {
      if (fi === fixed.length && !remaining.length) {
        const key = acc.join()
        if (!seen.has(key)) { seen.add(key); out.push([...acc]) }
        return
      }
      if (fi < fixed.length) rec(fi + 1, remaining, [...acc, fixed[fi]])
      remaining.forEach((g, i) => rec(fi,
        remaining.filter((_, j) => j !== i), [...acc, ...g]))
    }
    rec(0, groups, [])
    return out
  }
  const head36 = text => (String(text || '').trim()
    .match(/^(although|even though|even if|while|when|where|if|because|since|unless|whereas|however|admittedly|nevertheless|overall|on balance|rather than|during|without|but)\b/i)
    || [])[1]?.toLowerCase() || ''
  const phrasal36 = {
    take: ['on', 'off', 'over', 'up'], put: ['on', 'off', 'up', 'down'],
    carry: ['out', 'on'], bring: ['about', 'up'],
    set: ['up', 'off'], give: ['up'],
    look: ['after', 'into'] }
  for (const prompt of academic36.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      const slotById36 = new Map((stance.slots || [])
        .map(x => [x.slot, x]))
      for (const t of stance.tab3_sentence_structure || []) {
        // Frame/chip theo span thật.
        const en36 = slotById36.get(t.slot)?.en || ''
        if (en36 && t.formula) {
          const frame36 = normalizeFrame(
            makeFrame(t.formula, en36), en36)
          const aligned36 = alignedSlotTexts(frame36.pattern, en36)
            || []
          const parts36 = frame36.pattern.split(/\[([^\]]*)\]/)
          frame36.slots.forEach((sl, i) => {
            const before36 = parts36.slice(0, i * 2 + 1).join(' ')
              .replace(/\[[^\]]*\]/g, ' SLOT ')
            const seg36 = (parts36[i * 2] || '').trim()
            const after36 = (parts36[i * 2 + 2] || '').trim()
            const actual36 = String(aligned36[i] || '').trim()
            const words36 = actual36 ? actual36.split(/\s+/) : []
            const prec36 = (seg36.toLowerCase()
              .match(/[a-z][a-z'-]*$/) || [''])[0]
            const demonstrative36 = prec36 === 'that'
              && /(^|[.,;]\s*|\b(but|and|along|on|in|at|by|for|with|from|to|of|how|under|over|through)\s+)that$/i
                .test(before36.trim())
            if (sl.type === 'noun_phrase'
                && (['a', 'an', 'the', 'this', 'these', 'those']
                    .includes(prec36) || demonstrative36)
                // Round 40: slot nhiều token sau mạo từ là cả
                // cụm danh từ chủ ngữ/tân ngữ (school leaver,
                // short game, community programme), mạo từ nằm
                // ngoài slot không làm chip sai; guard này chỉ
                // bắt slot một token mang chip cụm danh từ.
                && actual36.trim().split(/\s+/).length < 2
                && actual36
                && !/^(a|an|the|this|that|these|those)\b/i
                  .test(actual36)) {
              counts36.determinerOutsideNpChipBad++
            }
            if (/^danh từ đầu cụm/.test(sl.labelVi)) {
              counts36.headNounLabelled++
            }
            if (sl.labelVi === 'đại từ tương hỗ'
                && /^(one another|each other)$/i.test(actual36)) {
              counts36.reciprocalMerged++
            }
            if (/\bfar$/i.test(actual36) && words36.length >= 2
                && /^(greater|more|less|better|worse|higher|lower|stronger|weaker|faster|slower|bigger|smaller)\b/i
                  .test(after36)) {
              counts36.farSwallowedBad++
            }
            if (/^far\s+(greater|more|less|better|worse)\b/i
                .test(after36) && words36.length === 1) {
              counts36.farRestored++
            }
            if ((actual36.toLowerCase() === 'one'
                  && /^another\b/i.test(after36))
                || (actual36.toLowerCase() === 'each'
                  && /^other\b/i.test(after36))) {
              counts36.reciprocalSplitBad++
            }
            if (actual36.toLowerCase() === 'self-study'
                && sl.labelVi === 'tính từ bổ nghĩa'
                && /^(suits|is|are|can|could|should|will|would|may|might|must|has|have|does|makes|leaves)\b/i
                  .test(after36)) {
              counts36.selfStudyAdjectiveBad++
            }
            if (sl.labelVi === 'cụm danh từ chủ ngữ'
                && words36.length === 1
                && /\b(with|for|in|on|at|from|of|to|by|without|through|during)\s+(SLOT\s+)?[a-z]+(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)\s*$/i
                  .test(before36.trim())
                && /^(is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/i
                  .test(after36)) {
              counts36.subjectLabelInPpBad++
            }
            if (sl.labelVi === 'danh từ bổ nghĩa'
                && prec36 === 'and'
                && /(tion|sion|ness|ment|ity|ance|ence)$/i
                  .test(actual36)
                && /^[a-z]+s\s+(provide|provides|offer|offers|give|gives)\b/i
                  .test(after36)) {
              counts36.nounModifierHeadBad++
            }
          })
        }
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart)
          const byId36 = id => part.chunks.find(c => c.id === id)
          const ids = part.chunks.map(c => c.id)
          const groups36 = (part.movable || []).map(g => g.ids || [])
          const movableIds36 = new Set(groups36.flat())
          const fixedText36 = part.chunks
            .filter(c => !movableIds36.has(c.id))
            .map(c => c.text || '').join(' ')
          if (!checkAssemblyOrder(part, ids).ok) {
            counts36.origOrderBad++
          }
          for (const order of plausible36(part)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            const texts = order.map(id =>
              String(byId36(id)?.text || '').trim())
            const heads = texts.map(head36)
            const groupAt36 = pos => groups36.find(g =>
              g.every((id, i) => order[pos + i] === id))
            // --- accepted-bad phải bằng 0 ---
            order.forEach((id, i) => {
              if (i === 0 || i === order.length - 1) return
              const prev = byId36(order[i - 1])
              const next = byId36(order[i + 1])
              const prevText = texts[i - 1], nextText = texts[i + 1]
              if (['overall', 'on balance', 'however', 'admittedly',
                    'nevertheless'].includes(heads[i])
                  && next?.role === 'prepositional_phrase'
                  && ['main_clause', 'complement', 'that_clause']
                    .includes(prev?.role)
                  && !/[,;]\s*$/.test(prevText)
                  && ids.indexOf(order[i + 1])
                    === ids.indexOf(order[i - 1]) + 1
                  && /,\s*(as|because|although|while|when|if)\b[^.;]*$/i
                    .test(prevText)) {
                counts36.howeverInsideNpPpAccepted++
              }
              const prevWord36 = (prevText.replace(/[,;:]+$/, '')
                .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
              const nextHead36 = (nextText.match(/^[a-z][a-z'-]*/i)
                || [''])[0].toLowerCase()
              if (['overall', 'on balance', 'however', 'admittedly',
                    'nevertheless'].includes(heads[i])
                  && prev?.role === 'verb_phrase'
                  && next?.role === 'prepositional_phrase'
                  && (phrasal36[prevWord36] || [])
                    .includes(nextHead36)) {
                counts36.phrasalVerbSplitAccepted++
              }
            })
            const firstGroup36 = groupAt36(0)
            if (firstGroup36
                && ['although', 'even though', 'while']
                  .includes(heads[0])) {
              const secondGroup36 = groupAt36(firstGroup36.length)
              const concessionSubject36 = (texts[0]
                .match(/^(?:although|even though|while)\s+([a-z][a-z'-]*s)\b/i)
                || [])[1]?.toLowerCase()
              const thatSubject36 = (fixedText36
                .match(/\bI\s+(?:largely\s+|completely\s+|firmly\s+)?(agree|disagree|believe|consider)\s+that\s+([a-z][a-z'-]*s)\b/i)
                || [])[2]?.toLowerCase()
              if (secondGroup36
                  && /^(because|since)\s+(they|them|their)\b/i
                    .test(texts[firstGroup36.length] || '')
                  && concessionSubject36 && thatSubject36
                  && concessionSubject36 !== thatSubject36) {
                counts36.pronounAttachmentAccepted++
              }
              if (secondGroup36
                  && ['because', 'since']
                    .includes(heads[firstGroup36.length])) {
                counts36.stackedConcessionBecauseAccepted++
              }
            }
            if (firstGroup36 && heads[0] === 'because'
                && firstGroup36.length >= 2
                && ['when', 'where'].includes(heads[1])) {
              counts36.becauseWhenWhereFrontAccepted++
            }
            if (firstGroup36 && heads[0] === 'if'
                && firstGroup36.length >= 2
                && /^and\b/i.test(texts[1] || '')) {
              counts36.ifAndFrontAccepted++
            }
            if (firstGroup36 && heads[0] === 'without'
                && firstGroup36.length >= 2
                && /\b(particularly|especially)\s*,?$/i
                  .test(texts[0])
                && ['when', 'where', 'if'].includes(heads[1])) {
              counts36.withoutParticularlyWhenFrontAccepted++
            }
            if (firstGroup36 && heads[0] === 'when'
                && ids.indexOf(order[0]) === ids.length - 1
                && /^\s*I\s+(?:largely\s+|completely\s+|firmly\s+)?(agree|disagree)\s+that\b/i
                  .test(fixedText36)) {
              counts36.whenFrontStanceAccepted++
            }
            if (firstGroup36 && /^while\s+[a-z]+ing\b/i
                  .test(texts[0])
                && part.chunks.some(c => c.role === 'verb_phrase'
                  && /^\s*and\s+[a-z][a-z'-]*\b/i
                    .test(c.text || ''))) {
              counts36.whileGerundCoordinatedAccepted++
            }
            for (const group of groups36) {
              const pos = order.indexOf(group[0])
              const gHead = heads[pos]
              const originalPos = ids.indexOf(group[0])
              const atFront = order.slice(0, pos)
                .every(id => movableIds36.has(id))
              const atEnd = order.slice(pos + group.length)
                .every(id => movableIds36.has(id))
              if (gHead === 'if' && atFront && originalPos > 0
                  && part.chunks.slice(0, originalPos).some(c =>
                    /^\s*but\b/i.test(c.text || '')
                    || /,\s*but\b/i.test(c.text || ''))) {
                counts36.ifFrontAfterButAccepted++
              }
              if (gHead === 'rather than' && atFront
                  && originalPos > 0
                  && /\bI\s+(believe|agree|disagree|consider|think)\s+that\s+(?!I\b|we\b)[a-z]/i
                    .test(fixedText36)) {
                counts36.ratherThanDanglingAccepted++
              }
              if (['during'].includes(gHead)
                  && originalPos === 0 && atEnd) {
                const nextGroup = groupAt36(pos + group.length)
                if (nextGroup
                    && heads[pos + group.length] === 'rather than') {
                  counts36.duringRatherThanAccepted++
                }
              }
              if (['when', 'where', 'if'].includes(gHead)
                  && originalPos > 0) {
                const prevOriginal = part.chunks[originalPos - 1]
                if (!movableIds36.has(prevOriginal.id)
                    && /\b(particularly|especially)\s*,?$/i
                      .test(String(prevOriginal.text || '').trim())
                    && order[pos - 1] !== prevOriginal.id) {
                  counts36.particularlyStrandedAccepted++
                }
              }
              if (group.length === 1 && pos > 0
                  && pos < order.length - 1
                  && /^while\s+I\s+acknowledge\b/i.test(texts[pos])
                  && /;\s*$/.test(texts[pos - 1])
                  && byId36(order[pos + 1])?.role
                    === 'main_clause') {
                counts36.whileSecondClauseAccepted++
              }
              if (group.length === 1 && pos > 0
                  && pos < order.length - 1
                  && ['when', 'if'].includes(gHead)
                  && originalPos <= 1
                  && ['complement', 'main_clause', 'that_clause',
                    'prepositional_phrase']
                    .includes(byId36(order[pos - 1])?.role)
                  && ((byId36(order[pos + 1])?.role
                      === 'main_clause'
                    && /^(and|so|but)\b/i.test(texts[pos + 1]))
                    || ['while', 'although', 'even though']
                      .includes(heads[pos + 1]))) {
                counts36.whenIfMedialAccepted++
              }
            }
            if (heads[heads.length - 1] === 'however'
                && /\bI\s+(consider|regard|see|believe)\b[^.;]*\bmainly\s+(positive|negative)\b/i
                  .test(fixedText36)
                && ['because', 'since']
                  .includes(heads[heads.length - 2])) {
              counts36.howeverFinalMainlyAccepted++
            }
          }
        }
      }
    }
  }
  const bad36 = ['origOrderBad', 'howeverInsideNpPpAccepted',
    'phrasalVerbSplitAccepted', 'pronounAttachmentAccepted',
    'duringRatherThanAccepted', 'ifFrontAfterButAccepted',
    'ratherThanDanglingAccepted', 'particularlyStrandedAccepted',
    'determinerOutsideNpChipBad', 'subjectLabelInPpBad',
    'nounModifierHeadBad', 'farSwallowedBad',
    'reciprocalSplitBad', 'selfStudyAdjectiveBad']
  // withoutParticularlyWhenFrontAccepted: corpus 0 sau khi
  // handoverlay round36 chuyển particularly/especially về đầu
  // mệnh đề when/where/if (không còn chunk kết thúc bằng
  // particularly); ca đặt tên #45 dưới đây giữ chứng cứ nhận
  // trật tự, nên không nằm trong good36 (đếm corpus > 0).
  const good36 = ['stackedConcessionBecauseAccepted',
    'becauseWhenWhereFrontAccepted', 'ifAndFrontAccepted',
    'whenFrontStanceAccepted',
    'whileSecondClauseAccepted', 'whileGerundCoordinatedAccepted',
    'whenIfMedialAccepted', 'howeverFinalMainlyAccepted',
    'headNounLabelled', 'reciprocalMerged', 'farRestored']
  if (bad36.some(k => counts36[k] !== 0)
      || good36.some(k => counts36[k] === 0)) {
    fail(`round36 guards ${JSON.stringify(counts36)}`)
  }
  console.log('round36 guards:', counts36)

  // Ca đặt tên round 36 (audit D #3/#5/#8/#9/#12/#13/#15/#18/#19/
  // #21/#23/#24/#25/#26/#29/#31/#36/#38/#40/#42/#45/#46/#48/#49/
  // #50/#56/#57/#59/#60): trật tự + frame tổng hợp đúng chunk gốc.
  const asm36 = (chunks, movableIds) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,.\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${bare},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }),
    equivalent: [] })
  const accept36 = (asm, order, name) =>
    assert(checkAssemblyOrder(asm, order).ok, name)
  const reject36 = (asm, order, name) =>
    assert(!checkAssemblyOrder(asm, order).ok, name)
  // #3 however trong NP+PP; #48 on balance cắt take on.
  reject36(asm36([
    ['c1', 'linker', 'However,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely disagree'],
    ['c4', 'that_clause', 'that research should be restricted'],
    ['c5', 'main_clause',
      'or that science matters, as it drives scientific innovation'],
    ['c6', 'prepositional_phrase', 'with far-reaching benefits.']],
    ['c1']),
    ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'], '#3 however trong NP+PP')
  reject36(asm36([
    ['c1', 'linker', 'On balance,'], ['c2', 'subject_np', 'The state'],
    ['c3', 'verb_phrase', 'should not take'],
    ['c4', 'prepositional_phrase', 'on a duty'],
    ['c5', 'complement', 'to fund every course.']], ['c1']),
    ['c2', 'c3', 'c1', 'c4', 'c5'], '#48 on balance cắt take on')
  // #19 they dính families; #49 although+because tự nhiên.
  reject36(asm36([
    ['c1', 'concession_clause',
      'Although families remain influential,'],
    ['c2', 'subject_np', 'I'], ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'that_clause', 'that teachers often become role models.'],
    ['c5', 'subordinate_clause',
      'because they organise sustained contact.']], ['c1', 'c5']),
    ['c1', 'c5', 'c2', 'c3', 'c4'], '#19 they dính families')
  accept36(asm36([
    ['c1', 'concession_clause', 'Although funding is limited,'],
    ['c2', 'subject_np', 'I'], ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'that_clause', 'that libraries remain essential.'],
    ['c5', 'subordinate_clause',
      'because they reduce barriers to knowledge.']], []),
    ['c1', 'c5', 'c2', 'c3', 'c4'], '#49 although+because đưa lên đầu')
  // #24 during+rather than; #29 if sau but; #42 rather than treo.
  reject36(asm36([
    ['c1', 'adverbial', 'During a match,'],
    ['c2', 'subject_np', 'players'], ['c3', 'verb_phrase', 'focus on'],
    ['c4', 'complement', 'avoiding mistakes,'],
    ['c5', 'adverbial', 'rather than making decisions.']],
    ['c1', 'c5']),
    ['c2', 'c3', 'c4', 'c1', 'c5'], '#24 during trước rather than')
  reject36(asm36([
    ['c1', 'subject_np', 'Digital exchanges'],
    ['c2', 'verb_phrase', 'can support'],
    ['c3', 'main_clause', 'but these benefits are limited'],
    ['c4', 'condition_clause',
      'if rapid replies replace reflection.']], ['c4']),
    ['c4', 'c1', 'c2', 'c3'], '#29 if sau but đưa lên đầu')
  reject36(asm36([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'believe'],
    ['c3', 'that_clause',
      'that charitable organisations should help local people'],
    ['c4', 'complement', 'first.'],
    ['c5', 'adverbial', 'rather than sending aid abroad.']], ['c5']),
    ['c5', 'c1', 'c2', 'c3', 'c4'], '#42 rather than treo chủ thể')
  // #45 particularly treo / without+particularly+when lên đầu.
  const without36 = asm36([
    ['c1', 'subject_np', 'continuous updates'],
    ['c2', 'verb_phrase', 'can consume'],
    ['c3', 'complement', 'attention'],
    ['c4', 'adverbial',
      'without improving understanding, particularly'],
    ['c5', 'subordinate_clause',
      'when new information arrives constantly.']], [])
  accept36(without36, ['c4', 'c5', 'c1', 'c2', 'c3'],
    '#45 without particularly when đưa lên đầu')
  reject36(without36, ['c5', 'c1', 'c2', 'c3', 'c4'],
    '#45 particularly treo cuối câu')
  // #2/#23/#50/#60 stacked split because; #50 while medial.
  accept36(asm36([
    ['c1', 'concession_clause',
      'While I acknowledge that fewer cars can reduce pollution,'],
    ['c2', 'subject_np', 'I'], ['c3', 'verb_phrase', 'largely oppose'],
    ['c4', 'complement', 'making centres mostly car-free'],
    ['c5', 'subordinate_clause',
      'because broad restrictions can hinder essential journeys even'],
    ['c6', 'subordinate_clause', 'where exemptions exist.']], []),
    ['c1', 'c5', 'c6', 'c2', 'c3', 'c4'],
    '#50 stacked while+because+where')
  // Round 37 (D) supersedes: main > while > because stack cuối
  // bị từ chối (because dính vào mệnh đề nhượng bộ).
  reject36(asm36([
    ['c1', 'concession_clause',
      'While I acknowledge that fewer cars can reduce pollution,'],
    ['c2', 'subject_np', 'I'], ['c3', 'verb_phrase', 'largely oppose'],
    ['c4', 'complement', 'making centres mostly car-free'],
    ['c5', 'subordinate_clause',
      'because broad restrictions can hinder essential journeys even'],
    ['c6', 'subordinate_clause', 'where exemptions exist.']], []),
    ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#50 while medial trước because (round37 reject)')
  // #9 because+when, #25 if+and, #56 when lên đầu.
  accept36(asm36([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'completely disagree'],
    ['c3', 'complement', 'with this proposal'],
    ['c4', 'subordinate_clause', 'because costs rise'],
    ['c5', 'subordinate_clause', 'when demand grows.']], []),
    ['c4', 'c5', 'c1', 'c2', 'c3'], '#9 because+when đưa lên đầu')
  accept36(asm36([
    ['c1', 'subject_np', 'limited flexibility'],
    ['c2', 'verb_phrase', 'can accommodate'],
    ['c3', 'complement', 'family needs'],
    ['c4', 'condition_clause', 'if hours are recorded'],
    ['c5', 'main_clause', 'and the exception stays temporary.']], []),
    ['c4', 'c5', 'c1', 'c2', 'c3'], '#25 if+and đưa lên đầu')
  accept36(asm36([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'largely agree'],
    ['c3', 'that_clause',
      'that fathers should be entitled to leave'],
    ['c4', 'subordinate_clause', 'when a child is born.']], []),
    ['c4', 'c1', 'c2', 'c3'], '#56 when đưa lên đầu')
  // #12 while sau dấu chấm phẩy; #13 while-working + and VP.
  accept36(asm36([
    ['c1', 'concession_clause',
      'While I acknowledge that uniform provision is simpler,'],
    ['c2', 'subject_np', 'the system'], ['c3', 'verb_phrase', 'should avoid'],
    ['c4', 'complement', 'uniform provision;'],
    ['c5', 'main_clause', 'I favour targeted support'],
    ['c6', 'complement', 'where need is greatest.']], []),
    ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#12 while medial sau dấu chấm phẩy')
  accept36(asm36([
    ['c1', 'subject_np', 'a student'], ['c2', 'verb_phrase', 'can pause'],
    ['c3', 'complement', 'a recording'],
    ['c4', 'verb_phrase', 'and return to a previous explanation'],
    ['c5', 'complement', 'at any point'],
    ['c6', 'adverbial', 'while working through difficult material.']],
    []),
    ['c6', 'c1', 'c2', 'c3', 'c4', 'c5'],
    '#13 while-working đưa lên đầu, and VP cùng chủ ngữ')
  // #46 when medial; #57 if medial; #59 however cuối mainly.
  // Round 37 (D #53) supersedes: when medial trước vế and bị
  // từ chối (when dính vào vế gần nhất).
  reject36(asm36([
    ['c1', 'subordinate_clause', 'When employees move home,'],
    ['c2', 'subject_np', 'housing demand'],
    ['c3', 'verb_phrase', 'shifts with them'],
    ['c4', 'prepositional_phrase', 'into one congested centre,'],
    ['c5', 'main_clause', 'and transport pressure grows'],
    ['c6', 'complement', 'quickly.']], ['c1']),
    ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#46 when medial (round37 reject)')
  accept36(asm36([
    ['c1', 'linker', 'For example,'],
    ['c2', 'condition_clause', 'if international shipping is disrupted,'],
    ['c3', 'subject_np', 'a country'],
    ['c4', 'verb_phrase', 'can continue supplying'],
    ['c5', 'complement', 'most staple foods from its own farms'],
    ['c6', 'concession_clause', 'while imports are delayed.']], []),
    ['c1', 'c3', 'c4', 'c5', 'c2', 'c6'], '#57 if medial trước while')
  accept36(asm36([
    ['c1', 'linker', 'However,'], ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'consider'],
    ['c4', 'complement',
      'living without a private car to be mainly positive'],
    ['c5', 'subordinate_clause',
      'because it can reduce emissions and congestion.']],
    ['c1', 'c5']),
    ['c2', 'c3', 'c4', 'c5', 'c1'], '#59 however cuối mainly positive')
  // Frame/chip đặt tên: mạo từ ngoài slot, chủ ngữ trong PP,
  // danh từ đầu bị ghi bổ nghĩa, far/one another/self-study.
  const frame36 = (formula, en) => normalizeFrame(
    makeFrame(formula, en), en)
  const slot36 = (formula, en, i) => frame36(formula, en).slots[i]
  assert.deepEqual(slot36(
    'Once a [cụm danh từ chủ ngữ] leaves the sender, later governments cannot change it.',
    'Once a message leaves the sender, later governments cannot change it.', 0),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    '#8 a + đầu cụm chủ ngữ')
  assert.deepEqual(slot36(
    'relocating companies to the [cụm danh từ sau giới từ] could solve traffic problems.',
    'relocating companies to the countryside could solve traffic problems.', 0),
    { labelVi: 'danh từ đầu cụm sau giới từ', type: 'content' },
    '#15 the + đầu cụm sau giới từ')
  assert.deepEqual(slot36(
    'That [nội dung] makes decisions easier where the [cụm danh từ chủ ngữ] can afford to live.',
    'That predictability makes decisions easier where the household can afford to live.', 0),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    '#18 that + đầu cụm chủ ngữ')
  assert.deepEqual(slot36(
    'That [nội dung] makes decisions easier where the [cụm danh từ chủ ngữ] can afford to live.',
    'That predictability makes decisions easier where the household can afford to live.', 1),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    '#18 the + đầu cụm chủ ngữ')
  assert.deepEqual(slot36(
    'testing a [cụm danh từ tân ngữ] before release is essential.',
    'testing a device before release is essential.', 0),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    '#21 a + đầu cụm tân ngữ')
  assert.deepEqual(slot36(
    'Coaches help the [cụm danh từ tân ngữ] during a match.',
    'Coaches help the team during a match.', 0),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    '#24 the + đầu cụm tân ngữ')
  assert.deepEqual(slot36(
    'but that [nội dung] remains serious.',
    'but that risk remains serious.', 0),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    '#31 but that + đầu cụm chủ ngữ')
  assert.deepEqual(slot36(
    'This may reduce the [cụm danh từ tân ngữ] of services.',
    'This may reduce the capacity of services.', 0),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    '#40 the + đầu cụm tân ngữ')
  assert.deepEqual(slot36(
    'tasks with [tính từ bổ nghĩa] cognitive [cụm danh từ chủ ngữ] can exhaust learners.',
    'tasks with high cognitive ability can exhaust learners.', 1),
    { labelVi: 'danh từ đầu cụm sau giới từ', type: 'content' },
    '#26 nhãn chủ ngữ trong PP')
  assert.deepEqual(slot36(
    'children need the guidance, socialisation and [danh từ bổ nghĩa] schools provide.',
    'children need the guidance, socialisation and supervision schools provide.', 0),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    '#5 supervision là đầu cụm tân ngữ')
  const far36 = frame36(
    'online services give [cụm danh từ bổ nghĩa] greater access and independence.',
    'online services give people far greater access and independence.')
  assert(far36.pattern.includes('far greater'),
    '#23 far khôi phục ngoài slot')
  assert.deepEqual(far36.slots[0],
    { labelVi: 'cụm danh từ tân ngữ gián tiếp', type: 'noun_phrase' },
    '#23 people là tân ngữ gián tiếp')
  assert.deepEqual(alignedSlotTexts(far36.pattern,
    'online services give people far greater access and independence.'),
    ['people'], '#23 aligned chỉ people')
  const recip36 = frame36(
    'countries depend on [nội dung] another to make progress.',
    'countries depend on one another to make progress.')
  assert.deepEqual(recip36.slots[0],
    { labelVi: 'đại từ tương hỗ', type: 'content' },
    '#36 one another gộp một slot')
  assert.deepEqual(alignedSlotTexts(recip36.pattern,
    'countries depend on one another to make progress.'),
    ['one another'], '#36 aligned one another')
  assert.deepEqual(slot36(
    'Overall, [tính từ bổ nghĩa] suits straightforward skills.',
    'Overall, self-study suits straightforward skills.', 0),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    '#38 self-study là đầu cụm chủ ngữ')
}


/* ---------------- Round-37 guards (audit D seed3104) ---------------- */
{
  const counts37 = { origOrderBad: 0,
    stackedConcessionBecauseFinalAccepted: 0,
    stackedConcessionBecauseSwapAccepted: 0,
    onceStackFinalAccepted: 0,
    frontedConcessionBecauseAccepted: 0,
    becauseConcessionFinalAccepted: 0,
    fairnessModifierBad: 0, countrysideSubjectBad: 0,
    clozeInfinitiveToBad: 0,
    moreImportantlyMedialAccepted: 0,
    evenWhenWhereasWhereFrontAccepted: 0,
    evenThoughSplitFrontAccepted: 0,
    whenSplitFrontAccepted: 0,
    discourseVerbObjectAccepted: 0,
    neverthelessVerbObjectAccepted43: 0,
    admittedlyVerbObjectAccepted42: 0,
    neverthelessBeforeBecauseAccepted: 0,
    discourseBeforeSubAccepted: 0,
    ifFinalAfterRelativeAccepted: 0,
    whenMedialFinalAndSoAccepted: 0,
    moreImportantlyFinalAccepted: 0 }
  const academic37 = readJson('academic-v2.json')
  const plausible37 = part => {
    const ids = part.chunks.map(c => c.id)
    const groups = (part.movable || []).map(g => g.ids || [])
    const movIds = new Set(groups.flat())
    const fixed = ids.filter(id => !movIds.has(id))
    const out = [], seen = new Set()
    const rec = (fi, remaining, acc) => {
      if (fi === fixed.length && !remaining.length) {
        const key = acc.join()
        if (!seen.has(key)) { seen.add(key); out.push([...acc]) }
        return
      }
      if (fi < fixed.length) rec(fi + 1, remaining, [...acc, fixed[fi]])
      remaining.forEach((g, i) => rec(fi,
        remaining.filter((_, j) => j !== i), [...acc, ...g]))
    }
    rec(0, groups, [])
    return out
  }
  const head37 = text => (String(text || '').trim()
    .match(/^(although|even though|even if|even when|while|when|where|if|once|because|since|unless|whereas|however|admittedly|nevertheless|more importantly|overall|on balance|for example|for instance|but)\b/i)
    || [])[1]?.toLowerCase() || ''
  for (const prompt of academic37.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      const slotById37 = new Map((stance.slots || [])
        .map(x => [x.slot, x]))
      for (const t of stance.tab3_sentence_structure || []) {
        const en37 = slotById37.get(t.slot)?.en || ''
        if (en37 && t.formula) {
          const frame37 = normalizeFrame(
            makeFrame(t.formula, en37), en37)
          const aligned37 = alignedSlotTexts(frame37.pattern, en37)
            || []
          const parts37 = frame37.pattern.split(/\[([^\]]*)\]/)
          frame37.slots.forEach((sl, i) => {
            const before37 = (parts37[i * 2] || '').trim()
            const after37 = (parts37[i * 2 + 2] || '').trim()
            const actual37 = String(aligned37[i] || '').trim()
            // #10: make that [fairness] real — đầu cụm tân ngữ,
            // không phải danh từ bổ nghĩa cho real.
            if (sl.labelVi === 'danh từ bổ nghĩa'
                && /\b(make|makes|made|keep|keeps|find|finds|consider|considers|render|renders|leave|leaves)\s+(that|this|the|a|an)$/i
                  .test(before37)
                && /^(real|possible|necessary|essential|important|available|accessible|effective|clear|visible|safe|fair|equal|stable|sustainable|affordable|practical|useful|valuable|meaningful)\b/i
                  .test(after37)) {
              counts37.fairnessModifierBad++
            }
            // #30: rather than suburbs or the [countryside] is —
            // đối tượng so sánh, không phải đầu cụm chủ ngữ.
            if (['danh từ đầu cụm chủ ngữ', 'cụm danh từ chủ ngữ']
                  .includes(sl.labelVi)
                && /\brather than\b[^.;]*\b(or|and)\s+(the|a|an|this|that)$/i
                  .test(before37.replace(/\[[^\]]*\]/g, ' '))
                && /^(is|are|was|were|can|could|should|will|would|may|might|must)\b/i
                  .test(after37)) {
              counts37.countrysideSubjectBad++
            }
            void actual37
          })
        }
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart)
          const byId37 = id => part.chunks.find(c => c.id === id)
          const ids = part.chunks.map(c => c.id)
          const groups37 = (part.movable || [])
            .map(g => g.ids || [])
          const movableIds37 = new Set(groups37.flat())
          if (!checkAssemblyOrder(part, ids).ok) {
            counts37.origOrderBad++
          }
          for (const order of plausible37(part)) {
            if (order.join() === ids.join()) continue
            if (!checkAssemblyOrder(part, order).ok) continue
            const texts = order.map(id =>
              String(byId37(id)?.text || '').trim())
            const heads = texts.map(head37)
            const groupAt37 = pos => groups37.find(g =>
              g.every((id, i) => order[pos + i] === id))
            // Stack cuối: hai nhóm movable cuối câu.
            const tailGroups37 = []
            for (let i = order.length - 1; i >= 0;) {
              if (!movableIds37.has(order[i])) break
              const g = groups37.find(x => x.includes(order[i]))
              if (!g || order.indexOf(g[0]) > i) break
              tailGroups37.unshift(g)
              i = order.indexOf(g[0]) - 1
            }
            const tailHeads37 = tailGroups37.map(g =>
              head37(byId37(g[0])?.text))
            for (let i = 0; i + 1 < tailHeads37.length; i++) {
              if (['although', 'even though', 'while']
                    .includes(tailHeads37[i])
                  && ['because', 'since']
                    .includes(tailHeads37[i + 1])) {
                // FULLREAD check18 classification of all 144:
                // every accepted tail stack is the exact swap
                // (because originally before the concession,
                // concession medial with closing comma before
                // because final) that language-lab.js allows;
                // concession-before-because in the original is
                // the blocking stack and stays counted bad.
                if (ids.indexOf(tailGroups37[i + 1][0])
                    < ids.indexOf(tailGroups37[i][0])
                    // CONFIRM10 C26: đuôi while+because đúng thứ tự
                    // gốc liền nhau (de92 although medial) giữ phạm
                    // vi gốc, không phải stack nhượng bộ+because xấu.
                    || ids.indexOf(tailGroups37[i + 1][0])
                      === ids.indexOf(tailGroups37[i][
                        tailGroups37[i].length - 1]) + 1) {
                  counts37.stackedConcessionBecauseSwapAccepted++
                } else {
                  counts37.stackedConcessionBecauseFinalAccepted++
                }
              }
              if (tailHeads37[i] === 'once'
                  && ['even if', 'even though', 'although',
                    'while', 'whereas', 'when', 'if', 'because',
                    'since'].includes(tailHeads37[i + 1])) {
                counts37.onceStackFinalAccepted++
              }
              if (['because', 'since'].includes(tailHeads37[i])
                  && ['although', 'even though', 'while']
                    .includes(tailHeads37[i + 1])) {
                counts37.becauseConcessionFinalAccepted++
              }
            }
            const firstGroup37 = groupAt37(0)
            if (firstGroup37
                && ['although', 'even though', 'while']
                  .includes(heads[0])) {
              const second37 = groupAt37(firstGroup37.length)
              if (second37 && ['because', 'since']
                    .includes(heads[firstGroup37.length])) {
                counts37.frontedConcessionBecauseAccepted++
              }
            }
            if (firstGroup37
                && ['even when', 'even if', 'whereas', 'where']
                  .includes(heads[0])
                && ids.indexOf(order[0]) === ids.length - 1) {
              counts37.evenWhenWhereasWhereFrontAccepted++
            }
            if (firstGroup37 && heads[0] === 'even though'
                && firstGroup37.length >= 2
                && ids.indexOf(order[0]) > 0) {
              counts37.evenThoughSplitFrontAccepted++
            }
            if (firstGroup37 && heads[0] === 'when'
                && firstGroup37.length >= 2
                && ids.indexOf(order[0]) > 0) {
              counts37.whenSplitFrontAccepted++
            }
            order.forEach((id, i) => {
              const head = heads[i]
              if (head === 'more importantly'
                  && i === order.length - 1) {
                counts37.moreImportantlyFinalAccepted++
              }
              if (i === 0 || i === order.length - 1) return
              const prev = byId37(order[i - 1])
              const next = byId37(order[i + 1])
              if (head === 'more importantly'
                  && prev?.role === 'subject_np') {
                counts37.moreImportantlyMedialAccepted++
              }
              // Round 42: admittedly sau động từ trước tân ngữ
              // là parenthetical tự nhiên (đếm good riêng).
              // Class-closure C26: nevertheless cùng lớp
              // parenthetical tự nhiên; more importantly vẫn
              // bad vì phạm vi nhấn mạnh thu hẹp vào tân ngữ.
              if (head === 'admittedly'
                  && prev?.role === 'verb_phrase'
                  && next?.role === 'complement'
                  && !/^(that|to|for|because|although|even though|while|when|if|as|but|and|or|only|each other|one another)\b/i
                    .test(texts[i + 1])) {
                counts37.admittedlyVerbObjectAccepted42++
              }
              if (['nevertheless',
                    'more importantly'].includes(head)
                  && prev?.role === 'verb_phrase'
                  && next?.role === 'complement'
                  && !/^(that|to|for|because|although|even though|while|when|if|as|but|and|or|only|each other|one another)\b/i
                    .test(texts[i + 1])
                  && !/\b(am|is|are|was|were|be|been|being|remain|remains|seem|seems|feel|feels|become|becomes)\s*$/i
                    .test(texts[i - 1].replace(/[,;:]+$/, ''))) {
                if (head === 'nevertheless') {
                  counts37.neverthelessVerbObjectAccepted43++
                } else counts37.discourseVerbObjectAccepted++
              }
              if (head === 'nevertheless'
                  && ['because', 'since'].includes(heads[i + 1])) {
                counts37.neverthelessBeforeBecauseAccepted++
              }
              if (['nevertheless', 'admittedly',
                    'more importantly', 'for example',
                    'for instance'].includes(head)
                  && ['although', 'even though', 'even if',
                    'even when', 'while', 'when', 'where', 'if',
                    'once', 'whereas', 'unless', 'since']
                    .includes(heads[i + 1])
                  && !(['for example', 'for instance']
                      .includes(head)
                    && ['if', 'since'].includes(heads[i + 1]))
                  // Round 39: for example sau tân ngữ/bổ ngữ mệnh
                  // đề chính, trước where, là parenthetical tự
                  // nhiên (de60), không phải for example trước
                  // mệnh đề tương phản.
                  && !(['for example', 'for instance']
                      .includes(head)
                    && heads[i + 1] === 'where'
                    && ['complement', 'main_clause']
                      .includes(prev?.role))) {
                counts37.discourseBeforeSubAccepted++
              }
            })
            for (const group of groups37) {
              const pos = order.indexOf(group[0])
              const gHead = heads[pos]
              const originalPos = ids.indexOf(group[0])
              const atEnd = order.slice(pos + group.length)
                .every(id => movableIds37.has(id))
              if (gHead === 'if' && originalPos === 0 && atEnd
                  && pos > 0
                  && part.chunks.some(c =>
                    !movableIds37.has(c.id)
                    && (c.role === 'relative_clause'
                      || (c.role === 'main_clause'
                        && /^(so|but)\b/i
                          .test(String(c.text || '').trim()))))) {
                counts37.ifFinalAfterRelativeAccepted++
              }
              if (gHead === 'when' && originalPos <= 1 && pos > 0
                  && part.chunks.some(c =>
                    !movableIds37.has(c.id)
                    && c.role === 'main_clause'
                    && (/^so\b/i
                        .test(String(c.text || '').trim())
                      || (/^and\b/i
                          .test(String(c.text || '').trim())
                        && pos + group.length
                          < order.length)))) {
                counts37.whenMedialFinalAndSoAccepted++
              }
            }
          }
        }
      }
    }
  }
  // Cloze #56: overlay đã chuẩn hoá không còn target=preposition
  // cho "to" nguyên thể (derivation đổi verb_pattern + hint).
  if (overlay) {
    for (const rec of Object.values(overlay.records)) {
      if (rec.cloze
          && isInfinitiveToCloze(rec.cloze,
            rec.corrected?.en || rec.cloze.en || '')) {
        counts37.clozeInfinitiveToBad++
      }
    }
  }
  const bad37 = ['origOrderBad',
    'stackedConcessionBecauseFinalAccepted',
    'onceStackFinalAccepted', 'fairnessModifierBad',
    'countrysideSubjectBad', 'clozeInfinitiveToBad',
    'discourseVerbObjectAccepted',
    'neverthelessBeforeBecauseAccepted',
    'discourseBeforeSubAccepted',
    'ifFinalAfterRelativeAccepted',
    'whenMedialFinalAndSoAccepted',
    'moreImportantlyFinalAccepted']
  // Round-38 recount: whenSplitFrontAccepted 1 -> 0 (the sole
  // when-split movable was a severed fragment the round-38
  // movable derivation now rejects; no valid when-split front
  // order remains in the corpus), so it leaves the must-exist
  // list; the other accepted classes recount 182/184/60/253/4.
  const good37 = ['admittedlyVerbObjectAccepted42',
    'neverthelessVerbObjectAccepted43',
    'stackedConcessionBecauseSwapAccepted',
    'frontedConcessionBecauseAccepted',
    'becauseConcessionFinalAccepted',
    'moreImportantlyMedialAccepted',
    'evenWhenWhereasWhereFrontAccepted',
    'evenThoughSplitFrontAccepted']
  if (bad37.some(k => counts37[k] !== 0)
      || good37.some(k => counts37[k] === 0)) {
    fail(`round37 guards ${JSON.stringify(counts37)}`)
  }
  console.log('round37 guards:', counts37)

  // Ca đặt tên round 37 (audit D #2/#7/#8/#9/#10/#11/#14/#20/
  // #24/#25/#29/#30/#31/#43/#47/#51/#53/#54/#56/#60).
  const asm37 = (chunks, movableIds) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,\s]+$/, '').replace(/\.$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${bare},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }),
    equivalent: [] })
  const accept37 = (asm, order, name) =>
    assert(checkAssemblyOrder(asm, order).ok, name)
  const reject37 = (asm, order, name) =>
    assert(!checkAssemblyOrder(asm, order).ok, name)
  // #2/#31/#43/#47 main > concession > because reject; fronted
  // stacks + main > because > concession accept.
  const stacked37 = asm37([
    ['c1', 'concession_clause',
      'While I acknowledge that communication technology makes communication and information more accessible,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'that_clause',
      'that its disadvantages outweigh its advantages'],
    ['c5', 'subordinate_clause',
      'because recurring interruptions can undermine attention and relationships.']],
    ['c1', 'c5'])
  reject37(stacked37, ['c2', 'c3', 'c4', 'c1', 'c5'],
    '#2 main > while > because')
  accept37(stacked37, ['c1', 'c5', 'c2', 'c3', 'c4'],
    '#2 while + because đưa lên đầu')
  accept37(stacked37, ['c5', 'c1', 'c2', 'c3', 'c4'],
    '#2 because + while đưa lên đầu')
  accept37(stacked37, ['c2', 'c3', 'c4', 'c5', 'c1'],
    '#2 main > because > while')
  accept37(stacked37, ['c1', 'c2', 'c3', 'c4', 'c5'],
    '#2 trật tự gốc')
  // #51 main > once > even if reject; fronted/final đảo accept.
  const once37 = asm37([
    ['c1', 'subordinate_clause', 'Once the results are public,'],
    ['c2', 'subject_np', 'many organisations'],
    ['c3', 'verb_phrase', 'can use'],
    ['c4', 'complement', 'them'],
    ['c5', 'concession_clause',
      'even if they contributed nothing to the study.']],
    ['c1', 'c5'])
  reject37(once37, ['c2', 'c3', 'c4', 'c1', 'c5'],
    '#51 main > once > even if')
  accept37(once37, ['c1', 'c5', 'c2', 'c3', 'c4'],
    '#51 once + even if đưa lên đầu')
  accept37(once37, ['c2', 'c3', 'c4', 'c5', 'c1'],
    '#51 main > even if > once')
  // #7 more importantly medial sau chủ ngữ; final/verb-object reject.
  const more37 = asm37([
    ['c1', 'linker', 'More importantly,'],
    ['c2', 'subject_np', 'companies'],
    ['c3', 'verb_phrase', 'should not be burdened'],
    ['c4', 'prepositional_phrase',
      'with responsibilities that traditionally belong to governments.']],
    [])
  accept37(more37, ['c2', 'c1', 'c3', 'c4'],
    '#7 companies, more importantly, should')
  reject37(more37, ['c2', 'c3', 'c4', 'c1'],
    '#7 more importantly cuối câu')
  // #8 even when / #24 where / #29 whereas đưa lên đầu.
  accept37(asm37([
    ['c1', 'subject_np', 'Maintaining a print collection'],
    ['c2', 'verb_phrase', 'can absorb'],
    ['c3', 'complement', 'funds'],
    ['c4', 'subordinate_clause',
      'even when most of its contents are already available online.']],
    []), ['c4', 'c1', 'c2', 'c3'], '#8 even when đưa lên đầu')
  accept37(asm37([
    ['c1', 'subject_np', 'Individuals'],
    ['c2', 'verb_phrase', 'can also reduce'],
    ['c3', 'complement', 'pollution'],
    ['c4', 'subordinate_clause',
      'where their travel and delivery choices allow it.']],
    []), ['c4', 'c1', 'c2', 'c3'], '#24 where đưa lên đầu')
  accept37(asm37([
    ['c1', 'subject_np', 'Messages, forms and documents'],
    ['c2', 'verb_phrase',
      'can now be typed, edited, copied and shared instantly,'],
    ['c3', 'concession_clause',
      'whereas handwriting is slower and harder to search or store.']],
    []), ['c3', 'c1', 'c2'], '#29 whereas đưa lên đầu')
  // #11 even though + that-clause / #20 even though + and NP +
  // where-relative đưa lên đầu theo khối.
  accept37(asm37([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase',
      'regard that greater influence as mainly negative,'],
    ['c3', 'subordinate_clause',
      'because repeated alerts amplify anxiety'],
    ['c4', 'main_clause',
      'and unverified reports can spread before verification catches up,'],
    ['c5', 'concession_clause',
      'even though accurate warnings show'],
    ['c6', 'that_clause',
      'that the same speed can be valuable.']],
    []), ['c5', 'c6', 'c1', 'c2', 'c3', 'c4'],
    '#11 even though + that đưa lên đầu')
  accept37(asm37([
    ['c1', 'main_clause', 'This remains mainly positive'],
    ['c2', 'concession_clause',
      'even though online courses need live discussion'],
    ['c3', 'verb_phrase', 'and supervised practice'],
    ['c4', 'relative_clause',
      'where the course depends on them.']],
    []), ['c2', 'c3', 'c4', 'c1'],
    '#20 even though + and NP + where đưa lên đầu')
  // #25 when + and NP; đưa lên đầu, gốc giữ, cuối sau chấm phẩy reject.
  const whenSplit37 = asm37([
    ['c1', 'subject_np', 'Reducing class size'],
    ['c2', 'verb_phrase', 'pays'],
    ['c3', 'prepositional_phrase', 'off most'],
    ['c4', 'subordinate_clause',
      'when teachers use the extra attention for speaking practice'],
    ['c5', 'verb_phrase', 'and targeted feedback;'],
    ['c6', 'main_clause',
      'simply placing fewer pupils in an unchanged lecture format may offer little advantage.']],
    [])
  // REOPEN2 integrator correction: fronting when + and NP
  // drops the semicolon and run-ons the second independent
  // clause onto the main clause (de75), so C25-rejected.
  reject37(whenSplit37, ['c4', 'c5', 'c1', 'c2', 'c3', 'c6'],
    '#25 when + and NP đưa lên đầu làm mất chấm phẩy, dính mệnh đề độc lập thứ hai')
  accept37(whenSplit37, ['c1', 'c2', 'c3', 'c4', 'c5', 'c6'],
    '#25 trật tự gốc')
  reject37(whenSplit37, ['c1', 'c2', 'c3', 'c6', 'c4', 'c5'],
    '#25 when xuống cuối sau chấm phẩy')
  // #9 if cuối sau relative reject; #53 when medial/final and-so reject.
  const if37 = asm37([
    ['c1', 'condition_clause', 'If demand remains lower,'],
    ['c2', 'subject_np', 'airlines'],
    ['c3', 'verb_phrase', 'may adjust'],
    ['c4', 'complement', 'the capacity they provide,'],
    ['c5', 'relative_clause', 'which is'],
    ['c6', 'relative_clause',
      'where larger emissions savings can arise.']],
    ['c1'])
  reject37(if37, ['c2', 'c3', 'c4', 'c5', 'c6', 'c1'],
    '#9 if cuối sau which/where')
  const whenAndSo37 = asm37([
    ['c1', 'subordinate_clause',
      'When employees move with their jobs to regional towns,'],
    ['c2', 'subject_np', 'fewer workers'],
    ['c3', 'verb_phrase', 'need to commute'],
    ['c4', 'prepositional_phrase', 'into one congested centre'],
    ['c5', 'main_clause', 'and housing demand shifts with them,'],
    ['c6', 'main_clause',
      "so much of the city's traffic and housing pressure is removed."]],
    ['c1'])
  reject37(whenAndSo37, ['c2', 'c3', 'c4', 'c1', 'c5', 'c6'],
    '#53 when medial trước and')
  reject37(whenAndSo37, ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'],
    '#53 when medial trước so')
  reject37(whenAndSo37, ['c2', 'c3', 'c4', 'c5', 'c6', 'c1'],
    '#53 when cuối sau so')
  // #14 nevertheless trước because reject; class-closure C26
  // nevertheless verb/object là parenthetical tự nhiên.
  // #54/#60 admittedly verb/object reject, subject-medial accept.
  const nevertheless37 = asm37([
    ['c1', 'linker', 'Nevertheless,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'believe'],
    ['c4', 'complement',
      'every lawbreaker, including minor offenders, should receive a prison sentence,'],
    ['c5', 'subordinate_clause',
      'because the law must deter offending consistently.']],
    ['c1', 'c5'])
  accept37(nevertheless37, ['c2', 'c3', 'c1', 'c4', 'c5'],
    '#14 believe, nevertheless, every lawbreaker (C26)')
  reject37(nevertheless37, ['c2', 'c3', 'c4', 'c1', 'c5'],
    '#14 nevertheless trước because')
  accept37(nevertheless37, ['c2', 'c1', 'c3', 'c4', 'c5'],
    '#14 I, nevertheless, believe')
  const admittedly37 = asm37([
    ['c1', 'linker', 'Admittedly,'],
    ['c2', 'subject_np', 'advertising'],
    ['c3', 'verb_phrase', 'can influence'],
    ['c4', 'complement', 'brand familiarity'],
    ['c5', 'subordinate_clause',
      'even when viewers do not clearly recognise the effect.']],
    ['c1'])
  // Round 42: admittedly sau động từ trước tân ngữ là
  // parenthetical tự nhiên (supersedes round37 reject).
  accept37(admittedly37, ['c2', 'c3', 'c1', 'c4', 'c5'],
    '#60 can influence, admittedly, brand familiarity')
  accept37(admittedly37, ['c2', 'c1', 'c3', 'c4', 'c5'],
    '#60 advertising, admittedly, can influence')
  // Frame #10/#30 + cloze #56.
  const frame37 = (formula, en) => normalizeFrame(
    makeFrame(formula, en), en)
  assert.deepEqual(frame37(
    'Published criteria and independent oversight can make that [danh từ bổ nghĩa] real in practice.',
    'Published criteria and independent oversight can make that fairness real in practice.')
    .slots[0],
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    '#10 fairness là đầu cụm tân ngữ')
  assert.deepEqual(frame37(
    'I largely agree that encouraging people to live in cities rather than suburbs or the [danh từ đầu cụm chủ ngữ] is the best way to tackle traffic problems.',
    'I largely agree that encouraging people to live in cities rather than suburbs or the countryside is the best way to tackle traffic problems.')
    .slots[0],
    { labelVi: 'danh từ làm đối tượng so sánh', type: 'content' },
    '#30 countryside là đối tượng so sánh')
  const clozeEn37 = 'A scene that models a polite request may give a child a more constructive response to use.'
  const cloze37 = { span: { start: clozeEn37.lastIndexOf(' to ') + 1,
      end: clozeEn37.lastIndexOf(' to ') + 3, text: 'to' },
    target: 'preposition', answers: ['to'],
    hintVi: 'Giới từ cố định đi với “response” trong câu này.' }
  assert(isInfinitiveToCloze(cloze37, clozeEn37),
    '#56 to use là nguyên thể, không phải giới từ')
  assert(!isInfinitiveToCloze({ ...cloze37,
      span: { start: 20, end: 22, text: 'to' } },
    'Consumers have access to further education.'),
    '#56 access to NP là giới từ thật')
}

/* ---------------- Round-38 guards (audit D/F) ---------------- */
{
  // D chip/vai trò + movable lớp mới, F đã assert ở fixture
  // overlay trên; guard severed dưới đây bắt chunk bị cắt/gộp
  // sai lớp trong overlay: complement gộp object+coordinated
  // VP, PP/subject chunk chứa main verb, cắt modal/aux+adverb/
  // phrasal verb, cắt giữa relative clause/main VP, coordinator
  // + adjunct/NP fragment. Guard chỉ quét/báo: record bị bắt
  // phải được overlay/integrator rechunk tay, không nới guard
  // để check xanh trên data chưa rechunk.
  const counts38 = { personObjectBad: 0, personSubjectGood: 0,
    quantifierNpChipBad: 0, quantifierModifierGood: 0,
    programmeModifierBad: 0, programmeHeadGood: 0,
    subordinateAndMainMovableBad: 0,
    reducingFrontAccepted: 0,
    forExampleMedialRelativeAccepted: 0,
    severedA: 0, severedB: 0, severedC: 0, severedD: 0,
    severedE: 0 }
  const severedRecords38 = { A: new Set(), B: new Set(),
    C: new Set(), D: new Set(), E: new Set() }
  const severedSeen38 = new Set()
  const severedHits38 = []
  const VERBS38 = new Set(('abandon accelerate accept achieve acknowledge act adapt add address adjust admire admit adopt advance affect afford aid aim allocate allow amplify analyse analyze annoy apologise apologize appear apply argue arise arrive ask assess attach attempt attend attest attract avoid await balance ban be bear beat became become begin benefit bring broaden build built buy calibrate call cannot carry catch cause change check choose chosen collaborate combine come commute compare compete complete concentrate concern conduct confirm connect consider consume continue contribute control convey cooperate coordinate cope copy cover create cross cut damage decide deepen delay deliver demand demonstrate denied deny depart depend depict describe deserve design detain deter determine develop diagnose differ direct disappear discipline discourage discover discuss displace dispose distinguish distribute diversify divert divide do dominate draw drawn drink drive dry earn ease eat educate eliminate emphasise emphasize employ enable encompass encounter encourage end endanger enforce engage enhance enjoy enrich ensure enter equate equip erode establish evaluate examine exceed exclude exert expand expect experience explain exploit explore expose exposed express extend face fail fall favor favour fear feel fill find fine fit fix focus follow force form free fund gain generate get give given go grow grown guarantee guide handle harden harm have hear help highlight hold house identify imitate implement impose imprison improve include increase incur influence inform inspect instil instill intensify internalise internalize interrupt introduce invest involve join justify keep kept know known lack last lead learn leave lengthen let limit link list listen live look lose lower maintain make manage master match matter maximise mean measure meet mention minimise misunderstand motivate move navigate need negotiate normalise normalize notice obscure observe obtain occur offer omitted open operate organise organize outpace outweigh overwhelm participate pass pay peak perform persist place plan play pollute pose post practice practise prefer prejudice prepare preserve prevent prioritise prioritize proceed process produce prohibit promote protect provide punish purchase pursue push put raise reach read realise realize rebuild receive recognise recognize recommend reconnect record recover recruit recycle redesign reduce refer refine reflect reformulate refuse regard regulate rehabilitate reinforce reject relate relay release rely remain remove reoffend repatriate repeat replace represent require rescue resolve respect respond restore restrict retain retire return reveal review revise reward rise risk run save say search secure see seek seem select sell send sentence separate serve served set shape share shift shorten show showcase shown sit slow solve speak specialise specialize spend sponsor spot spread staff stand start stay stimulate stop store strain strengthen stress struggle study submit subsidise subsidize succeed suffer suggest suit supplement supply support survive sustain switch tackle tailor take taken target teach tell tend test think threaten throw tie tighten trace train transfer transform transmit travel traveled travelled treat trigger trust try undermine understand undertake update use utilise utilize value vary view visit volunteer wait want waste watch weaken wear weigh widen win withdraw witness work write written distinguish collaborate anticipate communicate respond rely import compete adapt connect evaluate judge bridge foster participate enhance promote establish prepare protect monitor discover inspire retain correct adjust revise interpret analyse analyze summarise summarize organise organize prioritise prioritize specialise specialize concentrate negotiate coordinate facilitate accommodate demonstrate illustrate calculate estimate predict fund ensure enable amuse annoy fuel collect upload restrain invite behave sound weaken deteriorate scrutinise scrutinize normalise normalize lengthen broaden deepen strengthen shorten sharpen soften harden loosen brighten darken lighten diversify discipline enrich incur rebuild equip staff store undertake constitute agree disagree mediate prejudice transmit inform highlight operate erode diminish redesign irrigate stabilise stabilize unpick commit talk narrow belong finance turn borrow distract distort').split(' '))
  const stem38 = w => [w, w.replace(/ies$/, 'y'),
    w.replace(/es$/, ''), w.replace(/s$/, ''),
    w.replace(/es$/, 'e'), w.replace(/s$/, 'e')]
  const isVerb38 = w => !!w && (VERBS38.has(w)
    || (/(ise|ize|ify|ate|ish)$/.test(w) && w.length > 4)
    || (/(s|es)$/.test(w)
      && stem38(w).some(z => VERBS38.has(z)))
    // Round-41 de35: reduced relative "shortened and repeated
    // daily" — participle of a listed verb is a verb head.
    || (/ed$/.test(w)
      && [w.replace(/ed$/, ''), w.replace(/ed$/, 'e'),
        w.replace(/ied$/, 'y')]
        .some(z => VERBS38.has(z))))
  const isVerbLex38 = w => !!w && (VERBS38.has(w)
    || (/(s|es)$/.test(w)
      && stem38(w).some(z => VERBS38.has(z))))
  const txt38 = c => String(c?.text || '').trim()
  const words38 = t => String(t || '').toLowerCase()
    .match(/[a-z][a-z'-]*/g) || []
  const MODAL38 = /\b(can|could|should|will|would|may|might|must|shall|cannot)\b/i
  const AUX38 = ['can', 'could', 'should', 'will', 'would',
    'may', 'might', 'must', 'shall', 'cannot', 'is', 'are',
    'was', 'were', 'has', 'have', 'had', 'does', 'did', 'do']
  const NOUN_HEAD38 = new Set(('access travel needs test tests '
    + 'rules support work change use form design plan hope help '
    + 'move approach process report view practice experience '
    + 'influence control cost risk value demand supply benefit '
    + 'spent').split(' '))
  const addSevered38 = (cls, key, en, chunks, idx, why) => {
    severedRecords38[cls].add(key)
    const sig = `${cls}|${en}|${idx}|`
      + chunks.map(z => `${z.role}:${z.text}`).join('|')
    if (severedSeen38.has(sig)) return
    severedSeen38.add(sig)
    counts38[`severed${cls}`]++
    severedHits38.push(`${cls} ${key} :: ${why} :: `
      + chunks.map((c, j) => `${j === idx ? '>>' : ''}`
        + `${c.id}[${c.role}]="${c.text}"`).join(' | '))
  }
  const academic38 = readJson('academic-v2.json')
  for (const prompt of academic38.prompts) {
    for (const [stanceId38, stance] of
        Object.entries(prompt.stances)) {
      const slotById38 = new Map((stance.slots || [])
        .map(x => [x.slot, x]))
      for (const t of stance.tab3_sentence_structure || []) {
        const en38 = slotById38.get(t.slot)?.en || ''
        const key38 = `${prompt.year}/${prompt.id}/${stanceId38}/${t.slot}`
        if (en38 && t.formula) {
          const frame38 = normalizeFrame(
            makeFrame(t.formula, en38), en38)
          const aligned38 = alignedSlotTexts(frame38.pattern,
            en38) || []
          const parts38 = frame38.pattern.split(/\[([^\]]*)\]/)
          frame38.slots.forEach((sl, i) => {
            const before38 = (parts38[i * 2] || '').trim()
            const after38 = (parts38[i * 2 + 2] || '').trim()
            const actual38 = String(aligned38[i] || '').trim()
              .toLowerCase()
            const single38 = /^[a-z][a-z'-]*$/.test(actual38)
            const beforeWords38 = words38(
              before38.replace(/\[[^\]]*\]/g, ' '))
            const det38 = beforeWords38[beforeWords38.length - 1]
            const beforeDet38 =
              beforeWords38[beforeWords38.length - 2] || ''
            const afterWord38 = words38(after38)[0] || ''
            // de31: something a [person] must… là chủ ngữ mệnh
            // đề quan hệ lược, không phải đầu cụm tân ngữ.
            const afterWords38 = words38(after38)
            const subordinateSubject38 =
              ['before', 'after'].includes(beforeDet38)
              && !!afterWords38[1]
              && !/ly$/.test(afterWords38[1])
              && !['still', 'also', 'then', 'now', 'often',
                'already', 'just', 'even', 'only', 'not', 'never']
                .includes(afterWords38[1])
              && (isVerbLex38(afterWords38[1])
                || /(ed|en)$/.test(afterWords38[1]))
            if (single38
                && ['a', 'an', 'the', 'this', 'that'].includes(det38)
                && AUX38.includes(afterWord38)
                && beforeDet38
                && (subordinateSubject38
                  || (!['before', 'after', 'off', 'only']
                      .includes(beforeDet38)
                    && !isVerbLex38(beforeDet38)))
                && !['in', 'on', 'at', 'for', 'with', 'from',
                  'of', 'to', 'by', 'about', 'through', 'during',
                  'under', 'over', 'against', 'between', 'among',
                  'into', 'across', 'without', 'within', 'beyond',
                  'because', 'although', 'while', 'when', 'if',
                  'that', 'which', 'who', 'and', 'or', 'but', 'so',
                  'than', 'as', 'once', 'where', 'since', 'unless',
                  'whereas'].includes(beforeDet38)
                && !/ing$/.test(beforeDet38)
                // REOPEN C18: who misses a [deadline] can… là tân
                // ngữ của động từ quan hệ, không phải chủ ngữ.
                && !/\bwho\s+(?:only\s+|often\s+)?[a-z]+s\s+(?:a|an|the)$/i
                  .test(before38)
                // REOPEN2: resist that [pressure] may… là tân ngữ
                // của resist, không phải chủ ngữ mệnh đề quan hệ.
                && !['resist', 'monitor', 'impersonate', 'label',
                    'prompt', 'absorb', 'acquire', 'retrieve',
                    'answer'].includes(beforeDet38)) {
              if (sl.labelVi === 'danh từ đầu cụm tân ngữ') {
                counts38.personObjectBad++
              }
              if (sl.labelVi === 'danh từ đầu cụm chủ ngữ') {
                counts38.personSubjectGood++
              }
            }
            // de96: slot lượng từ một token + bổ nghĩa/đầu cụm
            // in sẵn sau slot không được mang chip cụm danh từ.
            if (single38 && sl.type === 'noun_phrase'
                && ['one', 'two', 'three', 'four', 'five', 'six',
                  'seven', 'eight', 'nine', 'ten', 'each', 'every',
                  'any', 'some', 'no', 'all', 'both', 'several',
                  'many', 'much', 'more', 'most', 'few', 'little',
                  'first', 'second', 'third', 'only']
                  .includes(actual38)
                && afterWord38 && !isVerb38(afterWord38)
                && !/^[,.;:]/.test(after38)
                && !['in', 'on', 'at', 'for', 'with', 'from',
                  'of', 'to', 'by', 'and', 'or', 'but', 'than',
                  'that', 'which', 'who', 'when', 'where', 'while',
                  'because', 'if', 'without', 'within', 'into',
                  'against', 'between', 'among', 'through',
                  'during', 'under', 'over', 'about', 'across',
                  'beyond'].includes(afterWord38)
                && !AUX38.includes(afterWord38)) {
              counts38.quantifierNpChipBad++
            }
            if (sl.labelVi === 'từ chỉ số lượng bổ nghĩa') {
              counts38.quantifierModifierGood++
            }
            // de131: the [programme] themselves — đầu cụm sau
            // giới từ, không phải danh từ bổ nghĩa.
            if (single38
                && ['a', 'an', 'the', 'this', 'that', 'these',
                  'those'].includes(det38)
                && (['themselves', 'himself', 'herself',
                    'itself', 'myself', 'yourself', 'yourselves',
                    'ourselves'].includes(afterWord38)
                  || AUX38.includes(afterWord38))) {
              if (sl.labelVi === 'danh từ bổ nghĩa') {
                counts38.programmeModifierBad++
              }
              if (['danh từ đầu cụm sau giới từ',
                  'danh từ đầu cụm chủ ngữ',
                  'danh từ đầu cụm tân ngữ'].includes(sl.labelVi)) {
                counts38.programmeHeadGood++
              }
            }
          })
        }
        const rawParts38 = Array.isArray(t.assembly)
          ? t.assembly : t.assembly ? [t.assembly] : []
        rawParts38.forEach((rawPart, partIdx38) => {
          const part = deriveMovableAdjuncts(rawPart)
          const chunks = part.chunks || []
          const ids = chunks.map(c => c.id)
          // de98: mệnh đề phụ gộp vế and-main không movable.
          for (const group of part.movable || []) {
            const gText = (group.ids || []).map(id =>
              chunks.find(c => c.id === id)?.text || '')
              .join(' ').trim()
            if (/^(while|because|although|even though|if|when|since|unless|whereas)\b/i
                  .test(gText)) {
              const m = gText.match(/^(.+?),\s+and\s+((?:[a-z][a-z'-]*\s+){0,3}?)(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had)\b/i)
              if (m && (MODAL38.test(m[1])
                    || /\b(is|are|was|were|has|have|had)\b/i
                      .test(m[1])
                    || /^(while|when|although|though)\s+(?:still\s+|not\s+|only\s+)?[a-z]+ing\b/i
                      .test(m[1].trim()))
                  && m[2].trim()
                  && !/^(also|then|therefore|thus|consequently|however|nevertheless)\b/i
                    .test(m[2].trim())) {
                counts38.subordinateAndMainMovableBad++
              }
            }
          }
          // de22: adjunct V-ing kết quả cuối câu đưa lên đầu.
          const last38 = chunks[chunks.length - 1]
          if (last38?.role === 'adverbial'
              && /^[a-z]+ing\b/i.test(txt38(last38))
              && (part.movable || []).some(g =>
                (g.ids || []).includes(last38.id))
              && checkAssemblyOrder(part,
                [last38.id, ...ids.filter(id => id !== last38.id)])
                .ok) {
            counts38.reducingFrontAccepted++
          }
          // de10: for example medial sau chủ ngữ có mệnh đề
          // quan hệ đã trọn.
          const linker38 = chunks.find(c =>
            /^for (example|instance),?$/i.test(txt38(c)))
          if (linker38) {
            const at38 = ids.indexOf(linker38.id)
            const subj38 = chunks[at38 + 1]
            if (subj38?.role === 'subject_np'
                && /\b(who|which|that)\b/i.test(txt38(subj38))) {
              const medial38 = ids.filter(id => id !== linker38.id)
              medial38.splice(at38 + 1, 0, linker38.id)
              if (checkAssemblyOrder(part, medial38).ok) {
                counts38.forExampleMedialRelativeAccepted++
              }
            }
          }
          // Severed classes A–E trên chunk gốc của overlay.
          const rawChunks = rawPart.chunks || []
          const partKey38 = `${key38}#${partIdx38}`
          rawChunks.forEach((c, i) => {
            const text = txt38(c)
            const prev = rawChunks[i - 1]
            const next = rawChunks[i + 1]
            const w = words38(text)
            // A: complement gộp object + coordinated VP.
            if (c.role === 'complement'
                && prev?.role === 'verb_phrase') {
              const m = text.match(/^(.*?)(?:,\s*|\s+)(and|or)\s+([a-z]+)(-?)(.*)$/i)
              const verb = (m?.[3] || '').toLowerCase()
              if (m && isVerbLex38(verb) && m[4] !== '-') {
                const before = m[1]
                const bw = words38(before)
                const after = m[5] || ''
                const afterW = words38(after)[0] || ''
                const prevT = txt38(prev)
                const badBefore = /\b(to|that|who|which|whose|whether|how|when|where|because|although|while|if|since|unless|whereas)\b/i.test(before)
                  || MODAL38.test(before)
                  || /\b(is|are|was|were|has|have|had)\b/i.test(before)
                const passivePrev = /\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)\b/i.test(prevT)
                  || /\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(taught|made|given|taken|shown|known|built|written|chosen|seen|done|left|kept|held|brought|sold|bought|sent|spent|lost|won|grown|drawn|broken|spoken|driven|hidden|forgotten|born|paid|met|led|read|found|set|put)\b/i.test(prevT)
                  || /^(is|are|was|were)\b/i.test(prevT)
                const helpPrev = /\b(help|helps|helped|allow|allows|allowed|enable|enables|enabled|let|lets|make|makes|made|force|forces|forced|require|requires|required|encourage|encourages|encouraged)\b/i.test(prevT)
                  && bw.slice(1).some(isVerb38)
                const reportPrev = /\b(say|says|said|argue|argues|believe|believes|claim|claims|think|thinks|maintain|maintains|contend|assert|asserts)\b/i.test(prevT)
                  && bw.slice(1).some(isVerb38)
                const haveList = /\b(have|has|had)\b/i.test(prevT)
                  && /^\s+(for|with|from|in|on|at|by|of|to)\b/i.test(after)
                  && before.includes(',')
                const prepPrev = /\b(on|in|at|for|with|from|to|by|of|into|against|over|under|through|between|among|about|towards|toward)\s*$/i.test(prevT)
                const asClause = /,\s*as\s+\w+\s+\w+/i.test(before)
                  && bw.some(isVerb38)
                const nounHomograph = ['staff', 'supply',
                    'needs', 'records'].includes(verb)
                  || (verb === 'support' && afterW === 'services')
                  // REOPEN5 de145: housing and travel costs is
                  // noun coordination, travel is not a VP head.
                  || (verb === 'travel' && afterW === 'costs')
                  || (verb === 'exercise' && ['optional',
                    'available', 'necessary', 'essential',
                    'important', 'possible', 'effective']
                    .includes(afterW))
                const helpBeforeChunk = rawChunks.slice(0, i - 1)
                  .some(z => /\b(help|helps|helped|allow|allows|allowed|enable|enables|enabled)\s+\w+\s*$/i.test(txt38(z)))
                if (!badBefore && !passivePrev && !helpPrev
                    && !reportPrev && !haveList && !prepPrev
                    && !asClause && !nounHomograph
                    && !helpBeforeChunk && afterW !== 'of'
                    && !(verb === 'control'
                      && /(ed|en)$/.test(afterW))
                    && bw.length >= 1
                    && words38(after).length >= 1) {
                  addSevered38('A', partKey38, en38, rawChunks, i,
                    `complement gộp object+coordinated VP: and ${verb}`)
                }
              }
            }
            // B: PP/subject chunk chứa main verb.
            if (c.role === 'subject_np' && MODAL38.test(text)
                && !/^\s*(whether|how)\b/i.test(text)) {
              let nextFinite = false
              if (next?.role === 'verb_phrase') {
                const nw = words38(txt38(next))
                if (AUX38.includes(nw[0])) nextFinite = true
                else if (nw.length >= 2
                    && (/ly$/.test(nw[0]) || ['also', 'now',
                      'still', 'then', 'often', 'already', 'just',
                      'even', 'only'].includes(nw[0]))
                    && (isVerb38(nw[1])
                      || AUX38.includes(nw[1]))) {
                  nextFinite = true
                } else if (isVerb38(nw[0])
                    && !NOUN_HEAD38.has(nw[0])) {
                  nextFinite = true
                }
              }
              if (!nextFinite) {
                addSevered38('B', partKey38, en38, rawChunks, i,
                  'subject chunk chứa modal/main verb, mảnh kế không phải finite VP')
              }
            }
            if (c.role === 'prepositional_phrase'
                && MODAL38.test(text)) {
              const beforeModal = text.split(/\b(?:can|could|should|will|would|may|might|must|shall|cannot)\b/i)[0]
              if (!/\b(that|who|which|whose|when|where|whether|how)\b/i.test(beforeModal)) {
                addSevered38('B', partKey38, en38, rawChunks, i,
                  'PP chunk chứa modal/main verb')
              }
            }
            if (c.role === 'subject_np'
                && /\b(is|are|was|were)\b/i.test(text)
                && !/^\s*(whether|how)\b/i.test(text)
                && (!next || next.role !== 'verb_phrase')) {
              addSevered38('B', partKey38, en38, rawChunks, i,
                'subject chunk chứa is/are, mảnh kế không phải VP')
            }
            // C: cắt modal/aux+adverb / phrasal verb.
            if (c.role === 'verb_phrase' && next) {
              const nw = words38(txt38(next))[0] || ''
              const bare = text.replace(/[,.;]+$/, '')
              if (/^(can|could|should|will|would|may|might|must|shall|cannot)(\s+(then|thereby|also|still|only|even|just|simply|merely|often|sometimes|usually|generally|typically|frequently|rarely|always|actually|mainly|further|now|later|earlier|previously|increasingly|actively|not|never|ever|rather|instead|together|alone|far|much|more|less|most|therefore|thus|consequently|however|nevertheless|admittedly|overall|gradually|directly|effectively))*$/i.test(bare)
                  && (isVerb38(nw) || nw === 'be')) {
                addSevered38('C', partKey38, en38, rawChunks, i,
                  'cắt modal(+adverb) | lexical verb')
              }
              if (/^(has|have|had)$/i.test(bare)
                  && (/(ed|en)$/.test(nw) || ['become', 'gone',
                    'done', 'seen', 'known', 'given', 'taken',
                    'made', 'built', 'written', 'chosen', 'shown',
                    'left', 'kept', 'held', 'brought', 'taught',
                    'sold', 'bought', 'sent', 'spent', 'lost',
                    'won', 'grown', 'drawn', 'broken', 'spoken',
                    'driven', 'hidden', 'forgotten', 'born',
                    'paid', 'met', 'led', 'read', 'found', 'set',
                    'put'].includes(nw))) {
                addSevered38('C', partKey38, en38, rawChunks, i,
                  'cắt has/have | past participle')
              }
              const PHRASAL38 = { take: ['on', 'off', 'over', 'up'],
                put: ['on', 'off', 'up', 'down', 'into'],
                carry: ['out', 'on'], bring: ['about', 'up'],
                set: ['up', 'off'], give: ['up'],
                look: ['after', 'into'],
                turn: ['on', 'off', 'into', 'out'], go: ['on'],
                break: ['down', 'up', 'into'],
                cut: ['down', 'off'], come: ['up', 'back'],
                get: ['over', 'into'], keep: ['up', 'on'],
                hold: ['back', 'on'], make: ['up', 'out'],
                find: ['out'], figure: ['out'], sort: ['out'],
                clear: ['up', 'out'], fill: ['in', 'out'],
                pay: ['off', 'back'], run: ['out', 'into'],
                send: ['back'], show: ['up'],
                stand: ['up', 'out'], tear: ['down'],
                throw: ['away'], wear: ['out'], write: ['down'],
                point: ['out'] }
              const lastW = w[w.length - 1] || ''
              if (PHRASAL38[lastW]?.includes(nw)) {
                addSevered38('C', partKey38, en38, rawChunks, i,
                  `cắt phrasal verb ${lastW} | ${nw}`)
              }
            }
            // D: cắt giữa relative clause/main VP.
            if (/^that,?$/i.test(text)
                && ['complement', 'main_clause'].includes(c.role)
                && next?.role === 'subordinate_clause') {
              addSevered38('D', partKey38, en38, rawChunks, i,
                'that complementizer đứng một mình trước subordinate clause')
            }
            if (c.role === 'relative_clause') {
              if (/\b(can|could|should|will|would|may|might|must|cannot|is|are|was|were|has|have|had)\s*,?$/i.test(text)) {
                addSevered38('D', partKey38, en38, rawChunks, i,
                  'relative clause cắt ở modal/aux')
              } else {
                const hasVerb = w.some(isVerb38)
                  || w.some(v => AUX38.includes(v))
                if (!hasVerb && next) {
                  addSevered38('D', partKey38, en38, rawChunks, i,
                    'relative clause không động từ, mảnh kế tiếp nối')
                } else if (w.length <= 3
                    && ['who', 'which'].includes(w[0])
                    && isVerb38(w[1]) && next
                    && !/^(and|or)\b/i.test(txt38(next))
                    && /^(?:[a-z][a-z'-]*\s+){1,4}(can|could|should|will|would|may|might|must|cannot|is|are|was|were)\b/i.test(txt38(next))) {
                  addSevered38('D', partKey38, en38, rawChunks, i,
                    'relative who/which+verb cắt trước object+main modal')
                }
              }
            }
            if (c.role === 'subject_np'
                && next?.role === 'verb_phrase') {
              const nw = words38(txt38(next))
              const after = rawChunks[i + 2]
              if (nw.length === 1
                  && (NOUN_HEAD38.has(nw[0]) || !isVerb38(nw[0]))
                  && after
                  && /^(can|could|should|will|would|may|might|must|cannot|is|are|was|were|has|have|had)\b/i.test(txt38(after))) {
                addSevered38('D', partKey38, en38, rawChunks, i,
                  'subject | head noun gắn nhãn VP | modal')
              }
            }
            // E: coordinator + adjunct/NP fragment.
            if (['verb_phrase', 'main_clause', 'complement']
                  .includes(c.role)
                && /^(and|or)\b/i.test(text)) {
              const cw = w.slice(1)
              if (cw.length >= 1 && cw.length <= 8
                  && !MODAL38.test(text)
                  && !/\b(is|are|was|were|has|have|had)\b/i.test(text)) {
                let j = 0
                while (j < cw.length && (/ly$/.test(cw[j])
                    || ['also', 'then', 'therefore', 'thus',
                      'however', 'nevertheless', 'often', 'still',
                      'only', 'even', 'just', 'not', 'never',
                      'rather', 'instead', 'together', 'alone',
                      'far', 'much', 'more', 'less', 'most',
                      'further', 'now', 'later', 'earlier',
                      'previously', 'increasingly', 'actively',
                      'undoubtedly', 'clearly'].includes(cw[j]))) {
                  j++
                }
                const first = cw[j] || ''
                const participleVerb = /(ed|en)$/.test(first)
                    && stem38(first.replace(/(ed|en)$/, ''))
                      .some(z => VERBS38.has(z))
                  || ['weakened', 'used', 'taught'].includes(first)
                if (first && !isVerb38(first) && !participleVerb) {
                  const core = cw.slice(j)
                  const toAt = core.indexOf('to')
                  const beforeTo = toAt >= 0
                    ? core.slice(0, toAt) : core
                  if (!beforeTo.some(isVerb38)
                      && !(toAt >= 0 && !(toAt >= 1
                        && isVerb38(core[toAt + 1] || '')))) {
                    // REOPEN4: between X, relative, and Y — the
                    // and-Y chunk is the second between-object
                    // (de42/de80-2025), a legit constituent
                    // conjunct, not a severed fragment.
                    if (!rawChunks.slice(0, i).some(c38 =>
                        /^between\b/i.test(txt38(c38)))) {
                      addSevered38('E', partKey38, en38, rawChunks,
                        i, 'coordinator + NP/PP fragment gắn nhãn VP/main/complement')
                    }
                  }
                }
              }
              if (prev && /\bhow\s+[^,;]+$/i.test(txt38(prev))
                  && cw.length >= 2 && cw.length <= 4
                  && isVerb38(cw[cw.length - 1])
                  && !MODAL38.test(text)
                  && !cw.slice(0, -1).some(isVerb38)) {
                addSevered38('E', partKey38, en38, rawChunks, i,
                  'coordinator + subject+verb fragment của how-clause')
              }
            }
          })
        })
      }
    }
  }
  const bad38 = ['personObjectBad', 'quantifierNpChipBad',
    'programmeModifierBad', 'subordinateAndMainMovableBad']
  const good38 = ['personSubjectGood', 'quantifierModifierGood',
    'programmeHeadGood', 'reducingFrontAccepted',
    'forExampleMedialRelativeAccepted']
  if (bad38.some(k => counts38[k] !== 0)
      || good38.some(k => counts38[k] === 0)) {
    fail(`round38 guards ${JSON.stringify(counts38)}`)
  }
  console.log('round38 guards:', counts38)
  const severedTotal38 = ['A', 'B', 'C', 'D', 'E']
    .reduce((sum, cls) => sum + counts38[`severed${cls}`], 0)
  console.log('round38 severed unique/records:',
    Object.fromEntries(['A', 'B', 'C', 'D', 'E'].map(cls =>
      [cls, `${counts38[`severed${cls}`]}/${severedRecords38[cls].size}`])))
  for (const hit38 of severedHits38) {
    console.log('round38 severed:', hit38)
  }
  if (severedTotal38 > 0) {
    fail(`round38 severed guard bắt ${severedTotal38} chunk `
      + 'unique chưa rechunk (xem round38 severed ở trên): '
      + JSON.stringify(counts38))
  }

  // Ca đặt tên round 38 (D de31/de96/de131/de98/de22/de10)
  // + negative controls cùng lớp.
  const frame38 = (formula, en) => normalizeFrame(
    makeFrame(formula, en), en)
  assert.equal(frame38(
    'A physical [nội dung] is justified when it represents something a [nội dung] must be able to do in the [nội dung].',
    'A physical standard is justified when it represents something a person must be able to do in the role.')
    .slots[1].labelVi, 'danh từ đầu cụm chủ ngữ',
    'de31 person là chủ ngữ mệnh đề quan hệ lược')
  const de96Frame38 = frame38(
    'If a plant depends on [nội dung] locally abundant [nội dung] for [nội dung], a decline in that [nội dung] can reduce the [nội dung] of seeds the plant produces.',
    'If a plant depends on one locally abundant insect for pollination, a decline in that insect can reduce the number of seeds the plant produces.')
  assert.deepEqual(de96Frame38.slots[0],
    { labelVi: 'từ chỉ số lượng bổ nghĩa', type: 'content' },
    'de96 one là lượng từ bổ nghĩa, không phải cụm danh từ')
  assert.equal(slotChipTexts(de96Frame38)[0], null,
    'de96 không chip cụm danh từ cho one')
  assert.equal(frame38(
    '[nội dung] can therefore benefit [nội dung] who never took [nội dung] in the [nội dung] themselves.',
    'Prevention can therefore benefit people who never took part in the programme themselves.')
    .slots[3].labelVi, 'danh từ đầu cụm sau giới từ',
    'de131 programme là đầu cụm sau giới từ')
  assert.notEqual(frame38(
    'Workers can reach the [nội dung] and may divert traffic around it.',
    'Workers can reach the city and may divert traffic around it.')
    .slots[0].labelVi, 'danh từ đầu cụm chủ ngữ',
    'negative: reach the city không phải chủ ngữ quan hệ lược')
  assert.equal(frame38(
    'A plant depends on [nội dung] for pollination.',
    'A plant depends on one for pollination.').slots[0].type,
    'content', 'negative: one đại từ một từ không chip cụm danh từ')
  assert.equal(frame38(
    'The [nội dung] programme can help families.',
    'The health programme can help families.')
    .slots[0].labelVi, 'danh từ bổ nghĩa',
    'negative: health bổ nghĩa programme thật')
  const asm38 = (chunks, movable = []) => ({
    chunks: chunks.map(([id, role, text]) =>
      ({ id, role, text })),
    precedence: [], movable, equivalent: [] })
  const mov38 = (id, text) => ({ ids: [id], variants: { [id]: {
    initial: text.endsWith(',') ? text
      : `${text.replace(/\.$/, '')},`,
    final: text.replace(/,$/, '').replace(/\.$/, '') } } })
  const de98Asm38 = deriveMovableAdjuncts(asm38([
    ['c1', 'subject_np', 'Families'],
    ['c2', 'verb_phrase', 'can consume'],
    ['c3', 'complement', 'fast food occasionally'],
    ['c4', 'adverbial',
      'while continuing to cook traditional dishes, and restaurants may adapt global products to local tastes.']],
    [mov38('c4',
      'while continuing to cook traditional dishes, and restaurants may adapt global products to local tastes.')]))
  assert(!checkAssemblyOrder(de98Asm38,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'de98 while+and-main không đưa lên đầu')
  assert(checkAssemblyOrder(de98Asm38,
    ['c1', 'c2', 'c3', 'c4']).ok, 'de98 trật tự gốc')
  const de22Asm38 = deriveMovableAdjuncts(asm38([
    ['c1', 'subject_np', 'Effective rehabilitation'],
    ['c2', 'verb_phrase', 'can provide'],
    ['c3', 'complement',
      'a more realistic lawful pathway after a sentence,'],
    ['c4', 'adverbial',
      'reducing some pressures that contribute to reoffending.']]))
  assert(checkAssemblyOrder(de22Asm38,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'de22 reducing adjunct đưa lên đầu')
  assert(checkAssemblyOrder(de22Asm38,
    ['c1', 'c2', 'c3', 'c4']).ok, 'de22 trật tự gốc')
  const de10Asm38 = deriveMovableAdjuncts(asm38([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np',
      'a graduate who combines computing with business or design'],
    ['c3', 'verb_phrase',
      'can move between technical, product, and management roles more easily than someone trained for only one narrow task.']],
    [mov38('c1', 'For example,')]))
  assert(checkAssemblyOrder(de10Asm38, ['c2', 'c1', 'c3']).ok,
    'de10 for example medial sau relative clause')
  assert(checkAssemblyOrder(de10Asm38, ['c1', 'c2', 'c3']).ok,
    'de10 trật tự gốc')
  assert(checkAssemblyOrder(de10Asm38, ['c2', 'c3', 'c1']).ok,
    'de10 for example cuối câu')
  const whenList38 = deriveMovableAdjuncts(asm38([
    ['c1', 'subordinate_clause',
      'When forests, wetlands, and coral reefs are destroyed,'],
    ['c2', 'subject_np', 'wildlife'],
    ['c3', 'verb_phrase', 'can lose'],
    ['c4', 'complement', 'essential habitats.']],
    [mov38('c1',
      'When forests, wetlands, and coral reefs are destroyed,')]))
  assert((whenList38.movable || []).some(g =>
    (g.ids || []).includes('c1')),
    'negative: danh sách phối hợp trong when vẫn movable')
  assert(checkAssemblyOrder(whenList38,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'negative: when-list xuống cuối')
  const including38 = deriveMovableAdjuncts(asm38([
    ['c1', 'subject_np', 'The programme'],
    ['c2', 'verb_phrase', 'can support'],
    ['c3', 'complement', 'local families,'],
    ['c4', 'adverbial', 'including single parents and carers.']]))
  assert(!checkAssemblyOrder(including38,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'negative: including adjunct không đưa lên đầu')
  const forexIncomplete38 = deriveMovableAdjuncts(asm38([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a teacher who students'],
    ['c3', 'verb_phrase', 'can help'],
    ['c4', 'complement', 'them.']],
    [mov38('c1', 'For example,')]))
  assert(!checkAssemblyOrder(forexIncomplete38,
    ['c2', 'c1', 'c3', 'c4']).ok,
    'negative: for example medial sau chủ ngữ chưa trọn bị từ chối')
}

/* ---------------- Round-39 guards (D movable/chip/cloze) ---------------- */
{
  const counts39 = { byContrastMedialAccepted: 0,
    byContrastFinalAccepted: 0, byContrastNoMovableBad: 0,
    forExampleRatherWhereAccepted: 0,
    forExampleRatherWhereSubordinateAccepted: 0,
    overallListMedialAccepted: 0,
    overallColonStanceAccepted: 0,
    overallColonPlainAccepted: 0,
    whetherIndirectBad: 0, whetherSubjectGood: 0,
    havingSubjectBad: 0, havingObjectGood: 0,
    zeroDetGenericBad: 0, zeroDetSubjectGood: 0,
    termObjectBad: 0, termSubjectGood: 0,
    clozeHomographVerbBad: 0 }
  const academic39 = readJson('academic-v2.json')
  const bare39 = (text, re) => re.test(String(text || '').trim())
  const listShape39 = (prev, next) => {
    const prevText = String(prev?.text || '').trim()
    const nextText = String(next?.text || '').trim()
    if (!/,\s*$/.test(prevText)
        || !['complement', 'main_clause', 'that_clause',
          'subject_np'].includes(prev?.role)
        || /^(although|even though|even if|even when|while|when|where|if|because|since|unless|whereas|but|and|or|so|yet|provided|especially|particularly|by|with|without)\b/i
          .test(nextText)
        || !(/(?:\b(?:for|of|in|on|with|from|to|by|including|such as)\s+[^,;]{1,70}|\b(?:provide|provides|provided|include|includes|included|offer|offers|fund|funds|funded|support|supports|cover|covers|finance|finances)\b[^.;]*),\s*$/i
            .test(prevText)
          || (prevText.match(/,/g) || []).length >= 2)) return false
    const segment = nextText.split(
      /,|\b(?:although|even though|because|while|when|if|whereas|since|unless)\b/i)[0]
    const words = segment.toLowerCase().match(/[a-z][a-z'-]*/g) || []
    if (words.length >= 2
        && ['the', 'a', 'an', 'this', 'that', 'these', 'those',
          'its', 'their', 'his', 'her', 'our', 'your', 'my', 'it',
          'them', 'him', 'us', 'me'].includes(words[1])
        && /(outweigh|provide|provides|include|includes|offer|offers|support|supports|cover|covers|finance|finances|attract|attracts|make|makes|help|helps|reduce|reduces|increase|increases)$/
          .test(words[0])) return false
    return words.length >= 1
      && !words.some(w => ['is', 'are', 'was', 'were', 'am', 'can',
          'could', 'should', 'will', 'would', 'may', 'might',
          'must', 'shall', 'cannot', 'has', 'have', 'had', 'does',
          'did', 'remain', 'remains', 'seem', 'seems', 'become',
          'becomes'].includes(w))
      && (words.includes('and') || words.includes('or'))
  }
  for (const prompt of academic39.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      const slotEn39 = new Map((stance.slots || [])
        .map(slot => [slot.slot, slot.en]))
      for (const t of stance.tab3_sentence_structure || []) {
        const en39 = slotEn39.get(t.slot) || ''
        // Chip classes trên formula gốc qua makeFrame.
        if (t.formula && en39) {
          const frame39 = makeFrame(t.formula, en39)
          const actuals39 = alignedSlotTexts(frame39.pattern, en39)
          const lits39 = frame39.pattern.split(/\[[^\]]*\]/)
          frame39.slots.forEach((slot, si) => {
            const before = (lits39[si] || '').trim()
            const after = (lits39[si + 1] || '').trim()
            const act = actuals39?.[si] || ''
            const actWords = act.trim().split(/\s+/).filter(Boolean)
            if (/\bwhether\s*$/i.test(before)
                && slot.type === 'indirect_question'
                && actWords.length >= 1
                && !/\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/i
                  .test(act)) counts39.whetherIndirectBad++
            if (/\bwhether\s*$/i.test(before)
                && slot.labelVi === 'cụm danh từ chủ ngữ') {
              counts39.whetherSubjectGood++
            }
            if (/\bhaving\s+(?:(?:little|no|a|an|the|more|less|limited|greater|better|good|poor|strong|weak|or|and)\s+)*$/i
                  .test(before)
                && actWords.length === 1
                && /chủ ngữ/.test(slot.labelVi)) {
              counts39.havingSubjectBad++
            }
            if (/\bhaving\b[^,;]*$/i.test(before)
                && slot.labelVi === 'danh từ đầu cụm tân ngữ') {
              counts39.havingObjectGood++
            }
            if (['noun_phrase', 'content'].includes(slot.type)
                && actWords.length === 1
                && /(^|[,;:]\s*)$/.test(before)
                && /^(is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/i
                  .test(after)) {
              if (slot.labelVi === 'nội dung') {
                counts39.zeroDetGenericBad++
              }
              // FULLREAD C: zero-determiner subject head now
              // labelled danh từ đầu cụm chủ ngữ (content),
              // superseding cụm danh từ chủ ngữ (noun_phrase).
              if (['cụm danh từ chủ ngữ',
                    'danh từ đầu cụm chủ ngữ']
                  .includes(slot.labelVi)) {
                counts39.zeroDetSubjectGood++
              }
            }
            if (/\bsomething\s+(?:a|an|the)\s+(?:[a-z-]+\s+){1,3}$/i
                  .test(before)
                && actWords.length === 1
                && /^(can|could|should|will|would|may|might|must)\b/i
                  .test(after)) {
              if (slot.labelVi === 'danh từ đầu cụm tân ngữ') {
                counts39.termObjectBad++
              }
              if (slot.labelVi === 'danh từ đầu cụm chủ ngữ') {
                counts39.termSubjectGood++
              }
            }
          })
        }
        // Cloze homograph: gợi ý động từ còn sót ở mẫu ép danh từ.
        if (t.cloze && en39 && /^Động từ/.test(t.cloze.hintVi || '')) {
          const corrected39 = correctClozeHintVi(t.cloze, en39)
          const beforeC = en39.slice(0, t.cloze.span.start)
          const afterC = en39.slice(t.cloze.span.end).trim()
          const nextC = (afterC.match(/^[A-Za-z-]+/) || [''])[0]
            .toLowerCase()
          const modalVerbC = beforeC.match(
            /\b(can|could|should|will|would|may|might|must|shall)\s+(?:(?:\w+ly|now|then|therefore|also|still|just|even|only)\s+)*([a-z][a-z'-]*)\s+$/i)
          const afterWordsC = afterC.toLowerCase()
            .match(/[a-z][a-z'-]*/g) || []
          const homographShape =
            (modalVerbC
              && !/ly$/i.test(modalVerbC[2])
              && !['help', 'make', 'let', 'see', 'watch', 'feel',
                'hear', 'notice', 'have', 'keep', 'get', 'now',
                'then', 'therefore', 'also', 'still', 'just',
                'even', 'only'].includes(
                  modalVerbC[2].toLowerCase())
              && ['from', 'for', 'in', 'on', 'at', 'with',
                'without', 'into', 'through', 'during', 'after',
                'before', 'by', 'of'].includes(nextC)
              && !/(ing|ed|s)$/i.test(t.cloze.span.text))
            || (/(^|[.;]\s*)(when|while|if|although|because|since|as)\s+$/i
                  .test(beforeC)
              && !/(ing|ed|s)$/i.test(t.cloze.span.text)
              && /s$/.test(nextC) && !/(ss|us|is)$/.test(nextC)
              && ['and', 'or'].includes(afterWordsC[1] || ''))
          if (homographShape && /^Động từ/.test(corrected39)) {
            counts39.clozeHomographVerbBad++
          }
        }
        // Movable discourse: single-move từ vị trí gốc.
        const parts39 = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts39) {
          const part = deriveMovableAdjuncts(rawPart)
          const chunks = part.chunks || []
          if (chunks.length < 3) continue
          const first = chunks[0]
          const isByContrast = bare39(first.text,
            /^(by contrast|in contrast),?$/i)
          const isForExample = bare39(first.text,
            /^for (example|instance),?$/i)
          const isOverall = bare39(first.text,
            /^(overall|on balance|all things considered),?$/i)
          if (!isByContrast && !isForExample && !isOverall) continue
          if (isByContrast
              && !(part.movable || []).some(g =>
                (g.ids || []).includes(first.id))) {
            counts39.byContrastNoMovableBad++
          }
          const ids = chunks.map(c => c.id)
          for (let pos = 1; pos < ids.length; pos++) {
            const order = [...ids.slice(1, pos + 1), ids[0],
              ...ids.slice(pos + 1)]
            if (!checkAssemblyOrder(part, order).ok) continue
            const prev = chunks[pos]
            const next = chunks[pos + 1]
            if (isByContrast && pos < ids.length - 1) {
              counts39.byContrastMedialAccepted++
            }
            if (isByContrast && pos === ids.length - 1) {
              counts39.byContrastFinalAccepted++
            }
            if (isForExample && next
                && /^(rather than|where)\b/i
                  .test(String(next.text || '').trim())) {
              if (['complement', 'main_clause', 'verb_phrase']
                  .includes(prev.role)) {
                counts39.forExampleRatherWhereAccepted++
              } else {
                counts39
                  .forExampleRatherWhereSubordinateAccepted++
              }
            }
            if (isOverall && next && listShape39(prev, next)) {
              counts39.overallListMedialAccepted++
            }
            if (isOverall && next
                && /:\s*$/.test(String(prev.text || '').trim())) {
              const beforeColon = chunks.slice(1, pos + 1)
                .map(c => c.text || '').join(' ')
              if (/\bI\s+(?:largely\s+|completely\s+|firmly\s+|partly\s+)?(agree|disagree|believe|consider|regard|support|oppose|favour|favor)\b/i
                  .test(beforeColon)) {
                counts39.overallColonStanceAccepted++
              } else {
                counts39.overallColonPlainAccepted++
              }
            }
          }
        }
      }
    }
  }
  const bad39 = ['byContrastNoMovableBad',
    'forExampleRatherWhereSubordinateAccepted',
    'overallListMedialAccepted', 'overallColonPlainAccepted',
    'whetherIndirectBad', 'havingSubjectBad', 'zeroDetGenericBad',
    'termObjectBad', 'clozeHomographVerbBad']
  const good39 = ['byContrastMedialAccepted',
    'byContrastFinalAccepted', 'forExampleRatherWhereAccepted',
    'overallColonStanceAccepted', 'whetherSubjectGood',
    'zeroDetSubjectGood']
  if (bad39.some(k => counts39[k] !== 0)
      || good39.some(k => counts39[k] === 0)) {
    fail(`round39 guards ${JSON.stringify(counts39)}`)
  }
  console.log('round39 guards:', counts39)

  // Ca đặt tên round 39 (D de71/de67/de60/de32 + chip/cloze).
  const asm39 = (chunks, movableIds = []) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${text},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }),
    equivalent: [] })
  const accept39 = (asm, order, name) => assert(
    checkAssemblyOrder(asm, order).ok, `round39 accept: ${name}`)
  const reject39 = (asm, order, name) => assert(
    !checkAssemblyOrder(asm, order).ok, `round39 reject: ${name}`)
  // de71 by contrast medial/final như admittedly/for example.
  const de71Asm39 = asm39([
    ['c1', 'linker', 'By contrast,'],
    ['c2', 'subject_np', 'a non-essential flight'],
    ['c3', 'verb_phrase', 'is'],
    ['c4', 'complement',
      'by definition a trip the traveller can postpone, replace '
      + 'or simply not take.']])
  assert((deriveMovableAdjuncts(de71Asm39).movable || [])
    .some(g => (g.ids || []).includes('c1')),
    'round39: by contrast được suy movable')
  accept39(de71Asm39, ['c1', 'c2', 'c3', 'c4'], 'de71 gốc')
  accept39(de71Asm39, ['c2', 'c1', 'c3', 'c4'],
    'de71 by contrast medial sau chủ ngữ')
  accept39(de71Asm39, ['c2', 'c3', 'c1', 'c4'],
    'de71 by contrast medial sau động từ')
  accept39(de71Asm39, ['c2', 'c3', 'c4', 'c1'],
    'de71 by contrast final')
  reject39(asm39([
    ['c1', 'linker', 'By contrast,'],
    ['c2', 'subject_np', 'a non-essential flight'],
    ['c3', 'subordinate_clause',
      'while essential travel cannot be postponed,'],
    ['c4', 'verb_phrase', 'is easy to replace.']], ['c1']),
    ['c2', 'c1', 'c3', 'c4'],
    'negative: by contrast giữa chủ ngữ và while')
  // de67/de60 for example medial trước rather than/where.
  const de67Asm39 = asm39([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a programme with a limited budget'],
    ['c3', 'verb_phrase', 'can protect'],
    ['c4', 'complement', "a species' last breeding site"],
    ['c5', 'adverbial',
      'rather than divide resources equally among many species.']],
    ['c1'])
  accept39(de67Asm39, ['c2', 'c3', 'c4', 'c1', 'c5'],
    'de67 for example sau tân ngữ trước rather than')
  accept39(de67Asm39, ['c2', 'c1', 'c3', 'c4', 'c5'],
    'de67 for example medial sau chủ ngữ')
  const de60Asm39 = asm39([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a pupil who studies a language'],
    ['c3', 'verb_phrase', 'may reach'],
    ['c4', 'complement', 'the point'],
    ['c5', 'subordinate_clause',
      'where she can hold a simple conversation with a visitor.']],
    ['c1'])
  accept39(de60Asm39, ['c2', 'c3', 'c4', 'c1', 'c5'],
    'de60 for example sau tân ngữ trước where')
  reject39(asm39([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a programme'],
    ['c3', 'verb_phrase', 'can protect'],
    ['c4', 'subordinate_clause',
      'because the endorsement looks commercially forced'],
    ['c5', 'adverbial', 'rather than genuine.']], ['c1']),
    ['c2', 'c3', 'c4', 'c1', 'c5'],
    'negative: for example sau because trước rather than')
  reject39(asm39([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a technician'],
    ['c3', 'verb_phrase', 'can gain'],
    ['c4', 'complement', 'experience'],
    ['c5', 'subordinate_clause',
      'while a classmate is still accumulating debt.']], ['c1']),
    ['c2', 'c3', 'c4', 'c1', 'c5'],
    'negative: for example trước while')
  // de32 overall: không chen giữa list, sau colon lập trường.
  const de32List39 = asm39([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely disagree'],
    ['c4', 'complement',
      'that the use of sports events has a negative impact:'],
    ['c5', 'main_clause',
      'the promotional fees provide important resources for '
      + 'competitions,'],
    ['c6', 'complement',
      'training facilities and young athletes,'],
    ['c7', 'subordinate_clause',
      'although the risks to integrity need safeguards.']], ['c1'])
  reject39(de32List39,
    ['c2', 'c3', 'c4', 'c5', 'c1', 'c6', 'c7'],
    'de32 overall chen giữa list')
  accept39(de32List39,
    ['c2', 'c3', 'c4', 'c1', 'c5', 'c6', 'c7'],
    'de32 overall sau colon lập trường')
  const de32WholeList39 = asm39([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely disagree'],
    ['c4', 'complement',
      'that the use of sports events has a negative impact,'],
    ['c5', 'main_clause',
      'the promotional fees provide resources for competitions, '
      + 'training facilities and young athletes,'],
    ['c6', 'subordinate_clause',
      'although the risks to integrity need safeguards.']], ['c1'])
  accept39(de32WholeList39,
    ['c2', 'c3', 'c4', 'c5', 'c1', 'c6'],
    'overall sau list đã trọn trước although')
  reject39(asm39([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'the fairest system'],
    ['c3', 'verb_phrase', 'shares responsibility broadly evenly:'],
    ['c4', 'main_clause',
      'the state guarantees essential costs through a pension,'],
    ['c5', 'concession_clause',
      'while savings supply a substantial second pillar.']],
    ['c1']),
    ['c2', 'c3', 'c1', 'c4', 'c5'],
    'negative: overall sau colon thường')
  reject39(asm39([
    ['c1', 'linker', 'Overall,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'largely agree'],
    ['c4', 'complement', 'that fees help sport:'],
    ['c5', 'complement', 'competitions and facilities.']],
    ['c1']),
    ['c2', 'c3', 'c4', 'c1', 'c5'],
    'negative: overall sau colon trước list fragment')
  // Chip classes.
  const chip39 = (pattern, en, index = 0) =>
    makeFrame(pattern, en).slots[index]
  assert.deepEqual(chip39(
    'People have different views about whether '
      + '[câu hỏi gián tiếp: nội dung] or having a permanent '
      + '[danh từ đầu cụm tân ngữ] matters more.',
    'People have different views about whether job satisfaction '
      + 'or having a permanent job matters more.'),
    { labelVi: 'cụm danh từ chủ ngữ', type: 'noun_phrase' },
    'round39 chip whether + NP subject')
  assert.deepEqual(chip39(
    'Although having little or no '
      + '[danh từ đầu cụm chủ ngữ] can save time and water, '
      + 'I believe this is mainly a negative development.',
    'Although having little or no garden can save time and '
      + 'water, I believe this is mainly a negative development.'),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    'round39 chip having + NP object head')
  assert.deepEqual(chip39(
    'For someone aiming at those professions, [nội dung] is '
      + 'clearly the necessary path.',
    'For someone aiming at those professions, university is '
      + 'clearly the necessary path.'),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'round39 chip zero determiner subject head')
  assert.deepEqual(chip39(
    'A pupil may reach a point, something a single optional '
      + '[danh từ đầu cụm tân ngữ] could rarely achieve.',
    'A pupil may reach a point, something a single optional '
      + 'term could rarely achieve.'),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'round39 chip single optional term subject')
  // Cloze homograph produce/tax.
  const cloze39 = (en, word) => {
    const start = en.indexOf(word)
    return correctClozeHintVi({
      span: { start, end: start + word.length, text: word },
      hintVi: 'Động từ kết hợp với “x” trong câu mẫu.',
      target: 'collocation_head', answers: [word] }, en)
  }
  assert(/^Danh từ làm tân ngữ của “source”/.test(cloze39(
    'A shop can source produce from a region where the weather '
      + 'suits a crop.', 'produce')),
    'round39 cloze produce là danh từ tân ngữ')
  assert(/^Danh từ bổ nghĩa đứng trước “breaks”/.test(cloze39(
    'When tax breaks and streamlined regulations lower costs, '
      + 'developers can bring forward projects.', 'tax')),
    'round39 cloze tax là danh từ bổ nghĩa')
  assert(/^Động từ/.test(cloze39(
    'A shop can help produce results for local farmers.',
    'produce')),
    'negative: help produce vẫn là động từ')
  assert(/^Động từ/.test(cloze39(
    'An individual car journey may produce relatively little '
      + 'pollution.', 'produce')),
    'negative: may produce vẫn là động từ')
}

/* ---------------- Round-40 guards (E/D slot/movable, F) ---------------- */
{
  const counts40 = { adjModifierBad: 0, adjModifierGood: 0,
    homeOfflineAdverbialBad: 0, homeOfflineAdverbialGood: 0,
    afterObjectSubjectBad: 0, afterObjectGood: 0,
    verbObjectSubjectBad: 0, verbObjectGood: 0,
    howSubjectModifierBad: 0, howSubjectGood: 0,
    multiwordNpModifierBad: 0, multiwordNpGood: 0,
    incomeMeasuresSubjectBad: 0, incomeModifierGood: 0,
    everyWeekdayGenericBad: 0, everyWeekdayTimeGood: 0,
    personHeadModifierBad: 0, personHeadGood: 0,
    openerSubjectBad: 0, openerSubjectGood: 0,
    proneAdjectiveBad: 0, proneAdjectiveGood: 0,
    forExampleAdjunctAccepted: 0,
    forExampleVerbObjectAccepted: 0,
    whileAfterColonAccepted: 0,
    whileFrontedFromColonAccepted: 0,
    ifBeforeSinceAccepted: 0,
    ifInsideSinceAccepted: 0,
    evenThoughBeforeAndAccepted: 0,
    evenThoughBeforeAndNpAccepted: 0,
    variantMedialMissingBad: 0, variantPluralBad: 0,
    variantPluralGood: 0,
    correctedWordsBad: 0, movableGroups40: 0,
    precedencePairs40: 0, recordVocab40: 0, finalForms41: 0,
    initialForms42: 0, medialForms42: 0,
    substitutionTests42: 0, guidedStances42: 0,
    severedCoord41: 0, severedButStill41: 0, chipContra41: 0 }
  const academic40 = readJson('academic-v2.json')
  const modal40 = /^(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had|does|did)\b/i
  for (const prompt of academic40.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      const slotEn40 = new Map((stance.slots || [])
        .map(slot => [slot.slot, slot.en]))
      for (const t of stance.tab3_sentence_structure || []) {
        const en40 = slotEn40.get(t.slot) || ''
        if (t.formula && en40) {
          const frame40 = makeFrame(t.formula, en40)
          const actuals40 = alignedSlotTexts(frame40.pattern, en40)
          const lits40 = frame40.pattern.split(/\[[^\]]*\]/)
          frame40.slots.forEach((slot, si) => {
            const before = (lits40[si] || '').trim()
            const after = (lits40[si + 1] || '').trim()
            const act = (actuals40?.[si] || '').trim()
            const actLow = act.toLowerCase()
            const afterWord = (after.match(/^[A-Za-z][A-Za-z'-]*/)
              || [''])[0].toLowerCase()
            // Tính từ routine/high-quality + tính từ ghép
            // trước danh từ đầu cụm.
            if ((actLow === 'routine'
                || /^(high|low|long|short|mixed|lower|higher)-[a-z]+$/
                  .test(actLow))
                && afterWord
                && !/^(and|or|but|of|for|with|from|in|on|at|to|by|than|because|while|when|if|before|after|where|as|that|who|which)$/
                  .test(afterWord)
                && !modal40.test(after)) {
              if (['danh từ bổ nghĩa', 'nội dung']
                  .includes(slot.labelVi)) {
                counts40.adjModifierBad++
              }
              if (slot.labelVi === 'tính từ bổ nghĩa') {
                counts40.adjModifierGood++
              }
            }
            // home/offline/online trạng ngữ trần. REOPEN3
            // C18/C20: home sau at/from là bổ ngữ của giới từ
            // đứng ngoài slot ("stay at [school]", "work from
            // [home]") — nhãn đầu cụm sau giới từ, không chip
            // trạng ngữ; home trần sau động từ chuyển động
            // ("walk home") và offline/online mới là trạng ngữ.
            if (['home', 'offline', 'online'].includes(actLow)
                && /\b(at|from|while|sent|walk|walks|walking|arriving|leaving|returning|opened|open|stay|staying|work|working|go|going|come|coming)$/i
                  .test(before)
                && (!afterWord || /^(and|or|but|with|for|from|in|on|at|to|by|while|when|if|because)$/
                    .test(afterWord)
                  || /^[,.;:]/.test(after))) {
              const expected40 = actLow === 'home'
                  && /\b(at|from)$/i.test(before)
                ? 'danh từ đầu cụm sau giới từ' : 'trạng ngữ'
              if (slot.labelVi !== expected40) {
                counts40.homeOfflineAdverbialBad++
              } else counts40.homeOfflineAdverbialGood++
            }
            // after/before/without + mạo từ + tính từ + đầu cụm.
            if (/\b(after|before|without)\s+(a|an|the|this|that)\s+[a-z-]+\s*$/i
                  .test(before)
                // Round 41: "before the [project] is approved" /
                // "after the original [fault] has been fixed" là
                // chủ ngữ mệnh đề phụ bị động, không phải tân ngữ
                // của giới từ.
                && !/^(is|are|was|were|has|have)\b[^.;]*\b[a-z]+(ed|en)\b/i
                  .test(after)
                && (modal40.test(after) || /^[,.;:]/.test(after)
                  || /^(and|or|but|for|with|from|in|on|at|to|by)\b/i
                    .test(after))) {
              if (['danh từ đầu cụm chủ ngữ',
                  'cụm danh từ chủ ngữ', 'danh từ bổ nghĩa']
                  .includes(slot.labelVi)) {
                counts40.afterObjectSubjectBad++
              }
              if (slot.labelVi
                  === 'danh từ đầu cụm sau giới từ') {
                counts40.afterObjectGood++
              }
            }
            // Động từ + tính từ + đầu cụm tân ngữ + modal của
            // chủ ngữ chính ("studies public policy might…").
            if (['policy', 'sequence'].includes(actLow)
                && (modal40.test(after)
                  || /^(for|with|from|in|on|at|to|by|through)\b/i
                    .test(after) || /^[,.;:]/.test(after))
                && slot.labelVi === 'danh từ đầu cụm tân ngữ') {
              counts40.verbObjectGood++
            }
            if (['policy', 'sequence'].includes(actLow)
                && /\b(studies|study|understands|understand|regard|regards|consider|considers|support|supports|oppose|opposes|shapes|shape|guides|guide)\s+(public|that|this|the|a|an|young|successful)?\s*$/i
                  .test(before)
                && (modal40.test(after)
                  || /^(for|with|from|in|on|at|to|by|through)\b/i
                    .test(after) || /^[,.;:]/.test(after))) {
              if (['danh từ đầu cụm chủ ngữ',
                  'cụm danh từ chủ ngữ', 'danh từ bổ nghĩa']
                  .includes(slot.labelVi)) {
                counts40.verbObjectSubjectBad++
              }
            }
            // how + mạo từ + đầu cụm chủ ngữ + động từ hữu hạn.
            if (/\bhow\s+(a|an|the)\s*$/i.test(before)
                && /^[a-z]+(ed|s)\b/i.test(after)) {
              if (slot.labelVi === 'danh từ bổ nghĩa') {
                counts40.howSubjectModifierBad++
              }
              if (slot.labelVi === 'danh từ đầu cụm chủ ngữ') {
                counts40.howSubjectGood++
              }
            }
            // Cụm danh từ nhiều token sau mạo từ, từ theo sau
            // là phân từ/trạng từ/modal (không phải đầu cụm).
            if (act.split(/\s+/).filter(Boolean).length >= 2
                && /\b(a|an|the|this|that)\s*$/i.test(before)
                && ((/^[a-z]+(ing|ed)\b/i.test(after)
                    && !/^[a-z]+ing\s+(can|could|should|will|would|may|might|must|is|are|was|were)\b/i
                      .test(after))
                  || /^(outdoors|home|offline|online|away)\b/i
                    .test(after)
                  || modal40.test(after))) {
              if (slot.labelVi === 'cụm danh từ bổ nghĩa') {
                counts40.multiwordNpModifierBad++
              }
              if (['cụm danh từ chủ ngữ', 'cụm danh từ tân ngữ',
                  'cụm danh từ sau giới từ']
                  .includes(slot.labelVi)) {
                counts40.multiwordNpGood++
              }
            }
            // Round-40 formula merge: "conventional [income
            // measures] fail" — cả cụm là một slot, income
            // không còn slot riêng bị ghi đầu cụm chủ ngữ.
            if (actLow === 'income measures'
                && /^fail\b/i.test(after)) {
              if (['danh từ đầu cụm chủ ngữ',
                  'cụm danh từ chủ ngữ'].includes(slot.labelVi)) {
                counts40.incomeMeasuresSubjectBad++
              }
              if (slot.labelVi === 'nội dung') {
                counts40.incomeModifierGood++
              }
            }
            if (/^(monday|tuesday|wednesday|thursday|friday|saturday|sunday)$/
                  .test(actLow)
                && /\b(every|each)\s*$/i.test(before)) {
              if (slot.labelVi === 'nội dung') {
                counts40.everyWeekdayGenericBad++
              }
              if (slot.labelVi
                  === 'danh từ đầu cụm chỉ thời gian') {
                counts40.everyWeekdayTimeGood++
              }
            }
            // Integrator sample: opener không động từ + mạo
            // từ/tính từ + đầu cụm + PP ("For example, a
            // protected lane along…, can…").
            if (/^(for example|for instance),\s+(a|an|the)(\s+[a-z-]+)?$/i
                  .test(before)
                && /^(along|with|in|on|at|who|which)\b/i
                  .test(after)) {
              if (slot.labelVi === 'danh từ đầu cụm tân ngữ') {
                counts40.openerSubjectBad++
              }
              if (slot.labelVi === 'danh từ đầu cụm chủ ngữ') {
                counts40.openerSubjectGood++
              }
            }
            if (['prone', 'abrupt', 'alert'].includes(actLow)
                && /\b(more|less)$/i.test(before)
                && (/^(to|and)\b/i.test(after) || !after)) {
              if (slot.labelVi !== 'tính từ bổ ngữ') {
                counts40.proneAdjectiveBad++
              } else counts40.proneAdjectiveGood++
            }
            if (['person', 'performer', 'people'].includes(actLow)
                && /\b(a|an|the|this|that|young|successful|each|every|some|more|most|many)\s*$/i
                  .test(before)
                && (modal40.test(after)
                  || /^[a-z]+(ed|ing|s)\b/i.test(after)
                  || /^(who|which|that|to|for|with|from|in|on|at|by|through|more|less)\b/i
                    .test(after)
                  || /^[,.;:]/.test(after) || !after)) {
              if (['danh từ bổ nghĩa', 'nội dung']
                  .includes(slot.labelVi)) {
                counts40.personHeadModifierBad++
              }
              if (/^danh từ đầu cụm/.test(slot.labelVi)) {
                counts40.personHeadGood++
              }
            }
          })
        }
        // Movable: chỉ dời mảnh for example/while/if/even
        // though tới vị trí kề lớp đích.
        const parts40 = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts40) {
          const part = deriveMovableAdjuncts(rawPart)
          const chunks = part.chunks || []
          if (chunks.length < 3) continue
          const ids = chunks.map(c => c.id)
          const byId40 = id => chunks.find(c => c.id === id)
          const head40 = id => (String(byId40(id)?.text || '')
            .trim().match(/^(for example|for instance|even while|even though|although|while|without|if|since|because|and)\b/i)
            || [])[1]?.toLowerCase() || ''
          chunks.forEach((chunk, from) => {
            const head = head40(chunk.id)
            if (!['for example', 'for instance', 'while', 'if',
                'even though', 'although'].includes(head)) return
            for (let to = 0; to < ids.length; to++) {
              if (to === from) continue
              const order = [...ids]
              const [moved] = order.splice(from, 1)
              order.splice(to, 0, moved)
              const pos = order.indexOf(chunk.id)
              const prev = byId40(order[pos - 1])
              const next = byId40(order[pos + 1])
              const prevHead = prev ? head40(prev.id) : ''
              const nextHead = next ? head40(next.id) : ''
              const relevant =
                (['for example', 'for instance'].includes(head)
                  && ['even while', 'without'].includes(nextHead))
                || (head === 'while' && pos === 0 && from > 0)
                || (head === 'while' && prev
                  && /:\s*$/.test(String(prev.text || '').trim()))
                || (head === 'if'
                  && ['since', 'because'].includes(nextHead))
                || (head === 'if' && prevHead === 'since')
                || (['even though', 'although'].includes(head)
                  && nextHead === 'and')
                || (['for example', 'for instance'].includes(head)
                  && prev?.role === 'verb_phrase'
                  && next?.role === 'complement')
              if (!relevant) continue
              if (!checkAssemblyOrder(part, order).ok) continue
              // Variant render khớp chunk: dạng medial suy
              // diễn phải tồn tại (hoặc fallback bare discourse
              // của UI) và mang đúng nội dung chunk.
              const group40 = (part.movable || []).find(g =>
                (g.ids || []).includes(chunk.id))
              const form40 = group40?.variants?.[chunk.id]
              const bare40 = /^(for example|for instance),?$/i
                .test(String(chunk.text || '').trim())
              if (pos > 0 && pos < order.length - 1
                  && !form40?.medial && !bare40) {
                counts40.variantMedialMissingBad++
              }
              if (['for example', 'for instance'].includes(head)
                  && ['even while', 'without'].includes(nextHead)
                  && pos > 0) {
                counts40.forExampleAdjunctAccepted++
              }
              if (['for example', 'for instance'].includes(head)
                  && prev?.role === 'verb_phrase'
                  && next?.role === 'complement'
                  && !/^(to|rather than|where|even while|without|because|since|if)\b/i
                    .test(String(next.text || '').trim())) {
                counts40.forExampleVerbObjectAccepted++
              }
              if (head === 'while' && prev
                  && /:\s*$/.test(String(prev.text || '').trim())
                  && next?.role === 'main_clause') {
                counts40.whileAfterColonAccepted++
              }
              if (head === 'while' && pos === 0 && from > 0
                  && chunks.slice(0, from).some(c =>
                    String(c.text || '').includes(':'))) {
                counts40.whileFrontedFromColonAccepted++
              }
              if (head === 'if'
                  && ['since', 'because'].includes(nextHead)
                  && ['complement', 'main_clause', 'that_clause']
                    .includes(prev?.role)) {
                counts40.ifBeforeSinceAccepted++
              }
              if (head === 'if' && prevHead === 'since'
                  && nextHead === 'and') {
                counts40.ifInsideSinceAccepted++
              }
              if (['even though', 'although'].includes(head)
                  && nextHead === 'and'
                  && ['verb_phrase', 'main_clause']
                    .includes(next?.role)
                  && /^and\s+[a-z][a-z'-]*\b/i
                    .test(String(next.text || '').trim())) {
                counts40.evenThoughBeforeAndAccepted++
              }
              if (['even though', 'although'].includes(head)
                  && nextHead === 'and'
                  && !['verb_phrase', 'main_clause']
                    .includes(next?.role)) {
                counts40.evenThoughBeforeAndNpAccepted++
              }
            }
          })
        }
      }
    }
  }
  // F trên overlay nguyên vẹn: corrected.words mọi record,
  // ngưỡng movable/precedence/record-vocab đạt hợp đồng.
  if (overlay) {
    // Round 42 (F): substitutionTest mọi nearSynonym + số lập
    // trường guided đúng hợp đồng (=2).
    const countSub42 = near => {
      if (typeof near?.substitutionTest === 'string'
          && near.substitutionTest.trim()) {
        counts40.substitutionTests42++
      }
    }
    for (const topic of Object.values(overlay.topics)) {
      countSub42(topic?.topicVocab?.nearSynonym)
      for (const item of topic?.vocab || []) {
        countSub42(item?.nearSynonym)
      }
    }
    for (const [key, stance] of Object.entries(overlay.stances)) {
      if (/\/guided-(positive|negative)$/.test(key)) {
        counts40.guidedStances42++
      }
      for (const item of stance?.vocab || []) {
        countSub42(item?.nearSynonym)
      }
    }
    for (const rec of Object.values(overlay.records)) {
      for (const item of rec?.vocab || []) {
        countSub42(item?.nearSynonym)
      }
    }
    for (const rec of Object.values(overlay.records)) {
      const words = rec.corrected?.words
      if (!Array.isArray(words) || !words.length
          || !words.every(w => typeof w === 'string'
            && w.trim())) counts40.correctedWordsBad++
      counts40.recordVocab40 += (rec.vocab || []).length
      const parts = Array.isArray(rec.assembly)
        ? rec.assembly : [rec.assembly]
      for (const part of parts) {
        counts40.movableGroups40 += (part?.movable || []).length
        counts40.precedencePairs40
          += (part?.precedence || []).length
        // Round 41: dạng final movable + severed coordination +
        // chip mâu thuẫn nhãn vai (guard cơ học, baseline 0).
        for (const group of part?.movable || []) {
          for (const form of Object.values(group.variants || {})) {
            if (typeof form?.final === 'string'
                && form.final.trim()) counts40.finalForms41++
            if (typeof form?.initial === 'string'
                && form.initial.trim()) counts40.initialForms42++
            if (typeof form?.medial === 'string'
                && form.medial.trim()) counts40.medialForms42++
          }
        }
        for (const chunk of part?.chunks || []) {
          const text41 = String(chunk.text || '').trim()
          if (/^or\s+[a-z' ]+,\s+or\s+(whether|if)\b/i
              .test(text41)) counts40.severedCoord41++
          if (['complement', 'main_clause'].includes(chunk.role)
              && /\bbut still\s+[a-z]+/i.test(text41)
              && !/^but\b/i.test(text41)) {
            counts40.severedButStill41++
          }
        }
      }
      const frame41 = rec.frame
        ? normalizeFrame(rec.frame, rec.corrected?.en || '') : null
      if (frame41) {
        const chips41 = slotChipTexts(frame41)
        frame41.slots.forEach((slot, i) => {
          if (chips41[i]
              && /: cụm danh từ$/.test(
                chips41[i].replace(/^Ô \d+ · /, ''))
              && (/^danh từ (đầu cụm|bổ nghĩa)/
                    .test(slot.labelVi)
                || /^cụm danh từ bổ nghĩa/.test(slot.labelVi)
                || slot.labelVi === 'trạng ngữ')) {
            counts40.chipContra41++
          }
        })
      }
    }
  }
  // Variant movable suy diễn không được ăn chữ s cuối chunk
  // ("practical choices." -> "practical choice,").
  for (const prompt of academic40.prompts) {
    for (const stance of Object.values(prompt.stances)) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly)
          ? t.assembly : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          const part = deriveMovableAdjuncts(rawPart)
          const byId = new Map((part.chunks || [])
            .map(c => [c.id, c]))
          for (const group of part.movable || []) {
            for (const id of group.ids || []) {
              const chunk = byId.get(id)
              const lastWord = (String(chunk?.text || '')
                .trim().replace(/[.\s]+$/, '')
                .match(/[A-Za-z][A-Za-z'-]*$/) || [''])[0]
                .toLowerCase()
              if (!/s$/.test(lastWord)) continue
              const form = group.variants?.[id] || {}
              for (const variant of Object.values(form)) {
                const vLast = (String(variant || '').trim()
                  .replace(/[.,;\s]+$/, '')
                  .match(/[A-Za-z][A-Za-z'-]*$/) || [''])[0]
                  .toLowerCase()
                if (vLast === lastWord) {
                  counts40.variantPluralGood++
                } else if (vLast
                    && lastWord === `${vLast}s`) {
                  counts40.variantPluralBad++
                }
              }
            }
          }
        }
      }
    }
  }
  const bad40 = ['adjModifierBad', 'homeOfflineAdverbialBad',
    'afterObjectSubjectBad', 'verbObjectSubjectBad',
    'howSubjectModifierBad', 'multiwordNpModifierBad',
    'incomeMeasuresSubjectBad', 'everyWeekdayGenericBad',
    'personHeadModifierBad', 'openerSubjectBad',
    'proneAdjectiveBad',
    'ifInsideSinceAccepted',
    // REOPEN2 integrator: even though before because's
    // and-verb severs coordination (de79), now bad not good.
    'evenThoughBeforeAndAccepted',
    'evenThoughBeforeAndNpAccepted', 'variantMedialMissingBad',
    'variantPluralBad',
    'correctedWordsBad']
  const good40 = ['adjModifierGood',
    'homeOfflineAdverbialGood', 'afterObjectGood',
    'verbObjectGood', 'howSubjectGood', 'multiwordNpGood',
    'incomeModifierGood', 'everyWeekdayTimeGood',
    'personHeadGood', 'openerSubjectGood',
    'proneAdjectiveGood', 'forExampleAdjunctAccepted',
    'forExampleVerbObjectAccepted',
    'whileAfterColonAccepted', 'whileFrontedFromColonAccepted',
    'ifBeforeSinceAccepted']
  if (bad40.some(k => counts40[k] !== 0)
      || good40.some(k => counts40[k] === 0)
      // Round-41 recount on synced data (frozen-base counts
      // 4118/21284/7379/4154 minus sync re-chunk losses).
      // REOPEN C32/C26: pin exact sau derivation (precedence
      // thực base 21310, pin cũ 21308 làm mutation -1 lọt;
      // derivation C26 lọc cặp chạm nhóm movable mới).
      || counts40.movableGroups40 !== 5738 // FINALFIX-B recount exact (5745-2 de71/de113)
      || counts40.precedencePairs40 !== 19053 // FINALFIX-B recount exact (18975+1 de66 split)
      || counts40.recordVocab40 < 7376
      || counts40.finalForms41 !== 5908 // FINALFIX-B recount exact (5916-2)
      || counts40.initialForms42 !== 5980 // FINALFIX-B recount exact (5988-2)
      || counts40.medialForms42 !== 3649 // FINALFIX-B recount exact (3657-2)
      || counts40.substitutionTests42 < 108
      || counts40.guidedStances42 !== 2
      || counts40.severedCoord41 !== 0
      || counts40.severedButStill41 !== 0
      || counts40.chipContra41 !== 0) {
    fail(`round40 guards ${JSON.stringify(counts40)}`)
  }
  console.log('round40 guards:', counts40)

  // CONFIRM11 C22/C25/C26/C27 guards (de57/de59-2025,
  // de49/de127/de3/de113-2026): rather/without cắt khỏi mệnh đề
  // chi phối không movable độc lập (bound cả cụm hoặc ban),
  // reporting parenthetical xuống cuối câu được nhận và render
  // sạch, gerund conjunct chủ ngữ không ghi adverbial, mệnh đề
  // phụ medial trước PP giữ phẩy đóng.
  const asm11 = (chunks, movable, precedence = []) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence, movable, equivalent: [] })
  const mov11 = (id, initial, medial, final) =>
    ({ ids: [id], variants: { [id]: { initial, medial, final } } })
  const de49asm11 = asm11([
    ['c1', 'subject_np', 'Many extreme sports'],
    ['c2', 'verb_phrase', 'can be'],
    ['c3', 'complement', 'made substantially safer through professional instruction and modern equipment, just as other risky activities are regulated'],
    ['c4', 'adverbial', 'rather than prohibited.']],
    [mov11('c4', 'Rather than prohibited,', 'rather than prohibited,',
      'rather than prohibited')], [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de49asm11,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM11 C25 rather than prohibited không đưa lên đầu tách just-as')
  assert(checkAssemblyOrder(de49asm11,
    ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM11 C25 rather than prohibited trật tự gốc được nhận')
  const de127asm11 = asm11([
    ['c1', 'subject_np', 'The cost'], ['c2', 'verb_phrase', 'increases'],
    ['c3', 'complement', 'when a scheme covers people who could pay some or all of their fees'],
    ['c4', 'adverbial', 'without giving up a university place.']],
    [mov11('c4', 'Without giving up a university place,',
      'without giving up a university place,',
      'without giving up a university place')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de127asm11,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM11 C25 without giving up không đưa lên đầu dangling')
  const de3asm11 = asm11([
    ['c1', 'subject_np', 'Employers'], ['c2', 'verb_phrase', 'can protect'],
    ['c3', 'complement', 'meal breaks'],
    ['c4', 'verb_phrase', 'and limit excessive overtime,'],
    ['c5', 'concession_clause', 'while schools and public-health campaigns can teach practical meal planning'],
    ['c6', 'adverbial', 'rather than abstract nutrition advice.']],
    [mov11('c5', 'While schools and public-health campaigns can teach practical meal planning',
      'while schools and public-health campaigns can teach practical meal planning',
      'while schools and public-health campaigns can teach practical meal planning'),
     mov11('c6', 'Rather than abstract nutrition advice,',
      'rather than abstract nutrition advice,',
      'rather than abstract nutrition advice')],
    [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4']])
  assert(!checkAssemblyOrder(de3asm11,
    ['c6', 'c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM11 C25 rather than advice không tách while đưa lên đầu')
  assert(checkAssemblyOrder(de3asm11,
    ['c5', 'c6', 'c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM11 C25 while+rather bound đưa cả cụm lên đầu được nhận')
  const de59asm11 = asm11([
    ['c1', 'subject_np', 'Film and video,'],
    ['c2', 'main_clause', 'some maintain,'],
    ['c3', 'verb_phrase', 'reveal'],
    ['c4', 'complement', 'past ways of life better than written documents do.']],
    [], [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(de59asm11,
    ['c1', 'c3', 'c4', 'c2']).ok,
    'CONFIRM11 C26 reporting parenthetical xuống cuối được nhận')
  assert.strictEqual(assembleChunkText(
    ['Film and video,', 'reveal past ways of life better than written documents do.', ', some maintain'],
    'Film and video, some maintain, reveal past ways of life better than written documents do.'),
    'Film and video reveal past ways of life better than written documents do, some maintain.',
    'CONFIRM11 C26 reporting final render bỏ phẩy chủ ngữ')
  const de57derived11 = deriveMovableAdjuncts(asm11([
    ['c1', 'adverbial', 'Monitoring pollution,'],
    ['c2', 'subject_np', 'protecting ecosystems and adapting to climate change'],
    ['c3', 'verb_phrase', 'can require'],
    ['c4', 'complement', "technical knowledge and funding beyond a low-income government's capacity."]],
    [], [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4']]))
  assert.strictEqual(de57derived11.chunks[0].role, 'subject_np',
    'CONFIRM11 C22 gerund conjunct chủ ngữ ghi subject_np')
  assert.strictEqual(assembleChunkText(
    ['New households compete', 'if workers arrive before housing and services expand,',
      'for the same limited space.'],
    'If workers arrive before housing and services expand, new households compete for the same limited space.'),
    'New households compete if workers arrive before housing and services expand, for the same limited space.',
    'CONFIRM11 C27 if medial giữ phẩy đóng trước PP')


  // CONFIRM12 C25 guards (de117/de14-2026, de43-2025, de141-2026):
  // adjunct/PP cắt khỏi mệnh đề sau colon/mệnh đề quan hệ không
  // movable độc lập (ban), without bound với mệnh đề where chi
  // phối, PP khung during giữ movable.
  const de117asm12 = asm11([
    ['c1', 'subject_np', 'That advantage over training, enforcement and junction design'],
    ['c2', 'complement', 'is'],
    ['c3', 'complement', 'why the age rule can be the best overall measure:'],
    ['c4', 'main_clause', 'it removes the highest-risk combination from independent driving'],
    ['c5', 'adverbial', 'instead of only reducing its effects.']],
    [mov11('c5', 'Instead of only reducing its effects,',
      'instead of only reducing its effects,',
      'instead of only reducing its effects')],
    [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4']])
  assert(!checkAssemblyOrder(de117asm12,
    ['c5', 'c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM12 C25 instead-of sau colon không đưa lên đầu tách mệnh đề chi phối')
  assert(checkAssemblyOrder(de117asm12,
    ['c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM12 C25 instead-of sau colon trật tự gốc được nhận')
  const de14asm12 = asm11([
    ['c1', 'subject_np', 'Texts'], ['c2', 'verb_phrase', 'can explain'],
    ['c3', 'complement', 'history, motives, institutions and statistical patterns that may not be visible'],
    ['c4', 'prepositional_phrase', 'in a short film,'],
    ['c5', 'main_clause', 'and readers can compare multiple sources closely.']],
    [mov11('c4', 'In a short film,', 'in a short film,',
      'in a short film')], [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de14asm12,
    ['c4', 'c1', 'c2', 'c3', 'c5']).ok,
    'CONFIRM12 C25 PP trong mệnh đề quan hệ không đưa lên đầu')
  assert(!checkAssemblyOrder(de14asm12,
    ['c1', 'c2', 'c3', 'c5', 'c4']).ok,
    'CONFIRM12 C25 PP trong mệnh đề quan hệ không xuống cuối gắn vế and')
  assert(checkAssemblyOrder(de14asm12,
    ['c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM12 C25 PP trong mệnh đề quan hệ trật tự gốc được nhận')
  const de43asm12 = asm11([
    ['c1', 'main_clause', 'Cities should use a mixed urban form:'],
    ['c2', 'main_clause', 'high-density development is preferable around transport and employment hubs,'],
    ['c3', 'concession_clause', 'while lower-rise neighbourhoods and open space remain appropriate'],
    ['c4', 'subordinate_clause', 'where land is plentiful and existing roads and local services can support dispersed homes'],
    ['c5', 'adverbial', 'without long car journeys.']],
    [mov11('c4', 'Where land is plentiful and existing roads and local services can support dispersed homes,',
      'where land is plentiful and existing roads and local services can support dispersed homes,',
      'where land is plentiful and existing roads and local services can support dispersed homes'),
     mov11('c5', 'Without long car journeys,',
      'without long car journeys,', 'without long car journeys')],
    [['c1', 'c2']])
  assert(!checkAssemblyOrder(de43asm12,
    ['c5', 'c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM12 C25 without không tách where đưa lên đầu')
  assert(checkAssemblyOrder(de43asm12,
    ['c4', 'c5', 'c1', 'c2', 'c3']).ok,
    'CONFIRM12 C25 where+without bound đưa cả cụm lên đầu được nhận')
  const de141asm12 = asm11([
    ['c1', 'subject_np', 'People'], ['c2', 'verb_phrase', 'can use'],
    ['c3', 'complement', 'the street in ways that would be difficult'],
    ['c4', 'prepositional_phrase', 'during a normal day of through traffic.']],
    [mov11('c4', 'During a normal day of through traffic,',
      'during a normal day of through traffic,',
      'during a normal day of through traffic')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(de141asm12,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM12 C25 PP khung during giữ movable đưa lên đầu')

  // CONFIRM12FIX C25 mở rộng guards (de6-2025 instead-of đổi chủ
  // thể, de50-2025 because-of sau that-clause giữ scope, de73-2025
  // by-gerund trước vế and, de101-2025 PP scope giãn giữ movable).
  const de6asm12b = asm11([
    ['c1', 'subject_np', 'A second cause'], ['c2', 'verb_phrase', 'is'],
    ['c3', 'complement', 'that packaging which local collection systems cannot recycle leaves households discarding more material'],
    ['c4', 'adverbial', 'instead of reusing or recycling it.']],
    [mov11('c4', 'Instead of reusing or recycling it,',
      'instead of reusing or recycling it,',
      'instead of reusing or recycling it')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de6asm12b,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM12FIX C25 instead-of đổi chủ thể không đưa lên đầu')
  assert(checkAssemblyOrder(de6asm12b,
    ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM12FIX C25 instead-of đổi chủ thể trật tự gốc được nhận')
  const de50asm12b = asm11([
    ['c1', 'subject_np', 'Supporters of printed books'],
    ['c2', 'verb_phrase', 'argue'],
    ['c3', 'complement', 'that printed books still play an important role'],
    ['c4', 'adverbial', 'because of their physical reading experience, device-free access and cultural significance.']],
    [mov11('c4', 'Because of their physical reading experience, device-free access and cultural significance,',
      'because of their physical reading experience, device-free access and cultural significance,',
      'because of their physical reading experience, device-free access and cultural significance')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(de50asm12b,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM12FIX C25 because-of sau that-clause giữ scope đưa lên đầu được nhận')
  const de73asm12b = asm11([
    ['c1', 'subject_np', 'Children'], ['c2', 'verb_phrase', 'learn'],
    ['c3', 'complement', 'language, behaviour, and values'],
    ['c4', 'adverbial', 'by observing and copying adults,'],
    ['c5', 'main_clause', 'and this tendency continues throughout life.']],
    [mov11('c4', 'By observing and copying adults,',
      'by observing and copying adults,',
      'by observing and copying adults')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de73asm12b,
    ['c1', 'c2', 'c3', 'c5', 'c4']).ok,
    'CONFIRM12FIX C25 by-gerund trước vế and không xuống cuối gắn vế hai')
  assert(checkAssemblyOrder(de73asm12b,
    ['c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM12FIX C25 by-gerund trước vế and trật tự gốc được nhận')
  const de101asm12b = asm11([
    ['c1', 'subject_np', 'Effort'], ['c2', 'verb_phrase', 'varies'],
    ['c3', 'prepositional_phrase', 'among people in study and work,'],
    ['c4', 'main_clause', 'and both the reasons for that variation and whether hard work is invariably beneficial need to be considered.']],
    [mov11('c3', 'Among people in study and work,',
      'among people in study and work,',
      'among people in study and work')],
    [['c1', 'c2']])
  assert(checkAssemblyOrder(de101asm12b,
    ['c1', 'c2', 'c4', 'c3']).ok,
    'CONFIRM12FIX C25 PP scope giãn trước vế and giữ movable xuống cuối')

  // CONFIRM13 C25 guards (de100-2025 and-that, de62/de64-2026
  // because + vế and độc lập, de53-2025 while+which sentential,
  // de28-2026 rather-than+so-that; giữ de66-2025 and-that trong
  // phạm vi argue, de12-2026 and-because, danh sách Oxford):
  // adjunct gộp complement/vế phối hợp độc lập không movable.
  const de100asm13 = asm11([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'argue'],
    ['c3', 'that_clause', 'that quality of life in large cities is worsening because population growth outpaces housing and services'],
    ['c4', 'concession_clause', 'while car-dependent planning lengthens journeys, and that planning reform, public-service investment and jobs beyond the largest cities can address both causes.']],
    [mov11('c4', 'While car-dependent planning lengthens journeys, and that planning reform, public-service investment and jobs beyond the largest cities can address both causes,',
      'while car-dependent planning lengthens journeys, and that planning reform, public-service investment and jobs beyond the largest cities can address both causes,',
      'while car-dependent planning lengthens journeys, and that planning reform, public-service investment and jobs beyond the largest cities can address both causes')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de100asm13,
    ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM13 C25 while+and-that không đưa lên đầu treo complement của argue')
  assert(checkAssemblyOrder(de100asm13,
    ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM13 C25 while+and-that trật tự gốc được nhận')
  const de62asm13 = asm11([
    ['c1', 'subject_np', 'Free education'],
    ['c2', 'verb_phrase', 'can widen'],
    ['c3', 'complement', 'opportunity'],
    ['c4', 'subordinate_clause', 'because ability is not distributed according to family income,'],
    ['c5', 'main_clause', 'and this principle applies to university as much as to earlier schooling.']],
    [{ ids: ['c4', 'c5'], variants: {
      c4: { initial: 'Because ability is not distributed according to family income,',
        medial: 'because ability is not distributed according to family income,',
        final: 'because ability is not distributed according to family income' },
      c5: { initial: 'And this principle applies to university as much as to earlier schooling,',
        medial: 'and this principle applies to university as much as to earlier schooling,',
        final: 'and this principle applies to university as much as to earlier schooling' } } }],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de62asm13,
    ['c4', 'c5', 'c1', 'c2', 'c3']).ok,
    'CONFIRM13 C25 because+main_clause and không bound đưa lên đầu')
  assert(checkAssemblyOrder(de62asm13,
    ['c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM13 C25 because+main_clause and trật tự gốc được nhận')
  const de64asm13 = asm11([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'largely disagree'],
    ['c3', 'subordinate_clause', 'because children differ in workload, health and educational needs, and some still require additional study to master essential literacy and numeracy.']],
    [mov11('c3', 'Because children differ in workload, health and educational needs, and some still require additional study to master essential literacy and numeracy,',
      'because children differ in workload, health and educational needs, and some still require additional study to master essential literacy and numeracy,',
      'because children differ in workload, health and educational needs, and some still require additional study to master essential literacy and numeracy')],
    [['c1', 'c2']])
  assert(!checkAssemblyOrder(de64asm13, ['c3', 'c1', 'c2']).ok,
    'CONFIRM13 C25 because+vế and động từ từ vựng không đưa lên đầu')
  assert(checkAssemblyOrder(de64asm13, ['c1', 'c2', 'c3']).ok,
    'CONFIRM13 C25 because+vế and trật tự gốc được nhận')
  const de53asm13 = asm11([
    ['c1', 'main_clause', 'Poverty can therefore fall'],
    ['c2', 'concession_clause', 'while total production stays within ecological limits,'],
    ['c3', 'relative_clause', 'which disproves the claim that growth is the only way.']],
    [{ ids: ['c2', 'c3'], variants: {
      c2: { initial: 'While total production stays within ecological limits',
        medial: 'while total production stays within ecological limits',
        final: 'while total production stays within ecological limits' },
      c3: { initial: 'Which disproves the claim that growth is the only way,',
        medial: 'which disproves the claim that growth is the only way,',
        final: 'which disproves the claim that growth is the only way' } } }],
    [])
  assert(!checkAssemblyOrder(de53asm13, ['c2', 'c3', 'c1']).ok,
    'CONFIRM13 C25 while+which sentential không đưa lên đầu mất tiền lệ')
  assert(checkAssemblyOrder(de53asm13, ['c1', 'c2', 'c3']).ok,
    'CONFIRM13 C25 while+which trật tự gốc được nhận')
  const de66asm13 = asm11([
    ['c1', 'concession_clause', 'While some argue that this is no longer true and that alternatives now serve most people as well as or better than university,'],
    ['c2', 'subject_np', 'I'], ['c3', 'verb_phrase', 'believe'],
    ['c4', 'complement', 'a university education remains the best way to become successful in life in general.']],
    [mov11('c1', 'While some argue that this is no longer true and that alternatives now serve most people as well as or better than university,',
      'while some argue that this is no longer true and that alternatives now serve most people as well as or better than university,',
      'while some argue that this is no longer true and that alternatives now serve most people as well as or better than university')],
    [['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(de66asm13,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'CONFIRM13 C25 and-that trong phạm vi argue giữ movable xuống cuối')
  const de12asm13 = asm11([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase', 'completely agree'],
    ['c3', 'that_clause', 'that money spent on developing technology for space exploration is not justified'],
    ['c4', 'subordinate_clause', 'because there are more beneficial ways to spend it, such as improving basic services,'],
    ['c5', 'subordinate_clause', 'and because the benefits of many missions are uncertain and may take years to appear.']],
    [{ ids: ['c4', 'c5'], variants: {
      c4: { initial: 'Because there are more beneficial ways to spend it, such as improving basic services,',
        medial: 'because there are more beneficial ways to spend it, such as improving basic services,',
        final: 'because there are more beneficial ways to spend it, such as improving basic services' },
      c5: { initial: 'And because the benefits of many missions are uncertain and may take years to appear,',
        medial: 'and because the benefits of many missions are uncertain and may take years to appear,',
        final: 'and because the benefits of many missions are uncertain and may take years to appear' } } }],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(de12asm13,
    ['c4', 'c5', 'c1', 'c2', 'c3']).ok,
    'CONFIRM13 C25 because+and-because giữ movable đưa lên đầu')
  const de71asm13 = asm11([
    ['c1', 'adverbial', 'By promoting electric vehicles, public transport, and urban planning that reduces car dependence,'],
    ['c2', 'subject_np', 'governments'],
    ['c3', 'verb_phrase', 'can cut'],
    ['c4', 'complement', 'overall emissions more effectively.']],
    [mov11('c1', 'By promoting electric vehicles, public transport, and urban planning that reduces car dependence,',
      'by promoting electric vehicles, public transport, and urban planning that reduces car dependence,',
      'by promoting electric vehicles, public transport, and urban planning that reduces car dependence')],
    [['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(de71asm13,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'CONFIRM13 C25 danh sách Oxford trong by-gerund giữ movable xuống cuối')

  // CONFIRM14 C25 guards (de4-2026 seed rather-than chủ thể nhúng
  // technician != that information; variant cùng adjunct khác chủ
  // ngữ chính; without lets-traveller; by sau I believe that-clause;
  // with severed sau comparison; giữ rather/instead/without/by
  // cùng chủ thể đưa lên đầu/xuống cuối được nhận):
  const de4asm14 = asm11([
    ['c1', 'subject_np', 'That information'],
    ['c2', 'verb_phrase', 'allows'],
    ['c3', 'complement', 'the technician to choose a repair that addresses the actual fault'],
    ['c4', 'adverbial', 'rather than replacing a part that works properly.']],
    [mov11('c4', 'Rather than replacing a part that works properly,',
      'rather than replacing a part that works properly,',
      'rather than replacing a part that works properly')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de4asm14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 rather-than replacing không đưa lên đầu dangling technician/information')
  assert(!checkAssemblyOrder(de4asm14, ['c1', 'c4', 'c2', 'c3']).ok,
    'CONFIRM14 C25 rather-than replacing không chen giữa chủ ngữ và động từ')
  assert(checkAssemblyOrder(de4asm14, ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM14 C25 rather-than replacing trật tự gốc được nhận')
  const variant14 = asm11([
    ['c1', 'subject_np', 'The report'],
    ['c2', 'verb_phrase', 'allows'],
    ['c3', 'complement', 'the nurse to choose a treatment that addresses the actual cause'],
    ['c4', 'adverbial', 'rather than replacing a part that works properly.']],
    [mov11('c4', 'Rather than replacing a part that works properly,',
      'rather than replacing a part that works properly,',
      'rather than replacing a part that works properly')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(variant14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 variant rather-than replacing chủ ngữ chính khác vẫn không đưa lên đầu')
  assert(checkAssemblyOrder(variant14, ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM14 C25 variant rather-than replacing trật tự gốc được nhận')
  const de137asm14 = asm11([
    ['c1', 'subject_np', 'Clear model information'],
    ['c2', 'verb_phrase', 'lets'],
    ['c3', 'complement', 'the traveller check compatibility'],
    ['c4', 'adverbial', 'without buying an entirely new device.']],
    [mov11('c4', 'Without buying an entirely new device,',
      'without buying an entirely new device,',
      'without buying an entirely new device')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de137asm14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 without buying không đưa lên đầu dangling traveller/information')
  assert(checkAssemblyOrder(de137asm14, ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM14 C25 without buying trật tự gốc được nhận')
  const de137by14 = asm11([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'believe'],
    ['c3', 'complement', 'the same shops and products can benefit consumers'],
    ['c4', 'adverbial', 'by widening access to reliable goods at lower prices.']],
    [mov11('c4', 'By widening access to reliable goods at lower prices,',
      'by widening access to reliable goods at lower prices,',
      'by widening access to reliable goods at lower prices')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de137by14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 by widening sau that-clause không đưa lên đầu gắn I')
  assert(checkAssemblyOrder(de137by14, ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM14 C25 by widening trật tự gốc được nhận')
  const de12with14 = asm11([
    ['c1', 'subject_np', 'money spent on developing technology for a space-exploration mission'],
    ['c2', 'verb_phrase', 'needs'],
    ['c3', 'complement', 'comparison'],
    ['c4', 'prepositional_phrase', 'with direct improvements in living conditions and health.']],
    [mov11('c4', 'With direct improvements in living conditions and health,',
      'with direct improvements in living conditions and health,',
      'with direct improvements in living conditions and health')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de12with14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 with direct improvements không tách comparison đưa lên đầu')
  assert(checkAssemblyOrder(de12with14, ['c1', 'c2', 'c3', 'c4']).ok,
    'CONFIRM14 C25 with direct improvements trật tự gốc được nhận')
  const keepRather14 = asm11([
    ['c1', 'subject_np', 'A comprehensive environmental strategy'],
    ['c2', 'verb_phrase', 'should address'],
    ['c3', 'complement', 'both transport sectors'],
    ['c4', 'adverbial', 'rather than singling out one.']],
    [mov11('c4', 'Rather than singling out one,',
      'rather than singling out one,', 'rather than singling out one')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(keepRather14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 rather-than cùng chủ thể giữ movable đưa lên đầu')
  const keepInstead14 = asm11([
    ['c1', 'subject_np', 'A parent'],
    ['c2', 'verb_phrase', 'can complete'],
    ['c3', 'complement', 'a school form on a phone'],
    ['c4', 'adverbial', 'instead of travelling to an office to fill it in by hand.']],
    [mov11('c4', 'Instead of travelling to an office to fill it in by hand,',
      'instead of travelling to an office to fill it in by hand,',
      'instead of travelling to an office to fill it in by hand')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(keepInstead14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 instead-of cùng chủ thể giữ movable đưa lên đầu')
  const keepWithout14 = asm11([
    ['c1', 'subject_np', 'Ambitious people'],
    ['c2', 'verb_phrase', 'can pursue'],
    ['c3', 'complement', 'achievement'],
    ['c4', 'adverbial', 'without sacrificing ethical standards or social responsibility.']],
    [mov11('c4', 'Without sacrificing ethical standards or social responsibility,',
      'without sacrificing ethical standards or social responsibility,',
      'without sacrificing ethical standards or social responsibility')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(keepWithout14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 C25 without cùng chủ thể giữ movable đưa lên đầu')
  const keepBy14 = asm11([
    ['c1', 'adverbial', 'By promoting electric vehicles, public transport, and urban planning that reduces car dependence,'],
    ['c2', 'subject_np', 'governments'],
    ['c3', 'verb_phrase', 'can cut'],
    ['c4', 'complement', 'overall emissions more effectively.']],
    [mov11('c1', 'By promoting electric vehicles, public transport, and urban planning that reduces car dependence,',
      'by promoting electric vehicles, public transport, and urban planning that reduces car dependence,',
      'by promoting electric vehicles, public transport, and urban planning that reduces car dependence')],
    [['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(keepBy14, ['c2', 'c3', 'c4', 'c1']).ok,
    'CONFIRM14 C25 by-gerund cùng chủ thể giữ movable xuống cuối')

  // CONFIRM14 residual fullread guards (de104-2025 by-agent PP
  // sau passive, de44-2026 when comparing products; variants
  // when making choices/while ensuring; negatives when comparing
  // it = viewer, when shopping = child, by contrast, by+adv+
  // V-ing giữ movable): by-agent/when-while+V-ing đổi chủ thể
  // ngầm không movable, trật tự gốc được nhận.
  const de104asm14 = asm11([
    ['c1', 'subject_np', 'unstructured interviews'],
    ['c2', 'verb_phrase', 'can be influenced'],
    ['c3', 'prepositional_phrase',
      'by personal impressions and rehearsed answers.']],
    [mov11('c3', 'By personal impressions and rehearsed answers,',
      'by personal impressions and rehearsed answers,',
      'by personal impressions and rehearsed answers')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de104asm14, ['c3', 'c1', 'c2']).ok,
    'CONFIRM14 by-agent PP sau passive không đưa lên đầu')
  assert(checkAssemblyOrder(de104asm14, ['c1', 'c2', 'c3']).ok,
    'CONFIRM14 by-agent PP trật tự gốc được nhận')
  const de44asm14 = asm11([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase', 'completely disagree'],
    ['c3', 'that_clause',
      'that shoppers are uninfluenced by advertising:'],
    ['c4', 'main_clause',
      'advertising can influence shopping without prompting an immediate sale,'],
    ['c5', 'subordinate_clause',
      'because it can determine which brands come to mind and which qualities buyers look for'],
    ['c6', 'adverbial', 'when comparing products.']],
    [mov11('c6', 'When comparing products,',
      'when comparing products,', 'when comparing products')],
    [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4'], ['c4', 'c5']])
  assert(!checkAssemblyOrder(de44asm14,
    ['c6', 'c1', 'c2', 'c3', 'c4', 'c5']).ok,
    'CONFIRM14 when comparing products không đưa lên đầu đổi chủ thể buyers thành I')
  assert(checkAssemblyOrder(de44asm14,
    ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']).ok,
    'CONFIRM14 when comparing products trật tự gốc được nhận')
  assert.equal(deriveMovableAdjuncts(de44asm14).movable.length, 0,
    'CONFIRM14 when comparing products không còn movable chết')
  const de99asm14 = asm11([
    ['c1', 'subject_np', 'Fashion and consumer goods'],
    ['c2', 'verb_phrase', 'show'],
    ['c3', 'complement', 'how people use other buyers as examples'],
    ['c4', 'adverbial', 'when making choices.']],
    [mov11('c4', 'When making choices,', 'when making choices,',
      'when making choices')], [['c1', 'c2'], ['c2', 'c3']])
  assert(!checkAssemblyOrder(de99asm14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 when making choices không đưa lên đầu đổi chủ thể people thành goods')
  const viewerAsm14 = asm11([
    ['c1', 'subject_np', 'A viewer'],
    ['c2', 'verb_phrase', 'may later associate'],
    ['c3', 'complement', 'the watch with reliability'],
    ['c4', 'adverbial',
      'when comparing it with alternatives that were shown in less striking settings.']],
    [mov11('c4',
      'When comparing it with alternatives that were shown in less striking settings,',
      'when comparing it with alternatives that were shown in less striking settings,',
      'when comparing it with alternatives that were shown in less striking settings')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(viewerAsm14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 when comparing it đúng chủ thể viewer giữ movable đưa lên đầu')
  const childAsm14 = asm11([
    ['c1', 'subject_np',
      'A child who repeatedly sees the same fast-food brand in videos and games'],
    ['c2', 'verb_phrase', 'may ask for'],
    ['c3', 'complement', 'that brand'],
    ['c4', 'adverbial', 'when shopping with their parents.']],
    [mov11('c4', 'When shopping with their parents,',
      'when shopping with their parents,',
      'when shopping with their parents')],
    [['c1', 'c2'], ['c2', 'c3']])
  assert(checkAssemblyOrder(childAsm14, ['c4', 'c1', 'c2', 'c3']).ok,
    'CONFIRM14 when shopping đúng chủ thể child giữ movable đưa lên đầu')
  const contrastAsm14 = asm11([
    ['c1', 'adverbial', 'By contrast,'],
    ['c2', 'subject_np', 'a non-essential flight'],
    ['c3', 'verb_phrase', 'is'],
    ['c4', 'complement',
      'by definition a trip the traveller can postpone.']],
    [mov11('c1', 'By contrast,', 'by contrast,', ', by contrast')],
    [['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(contrastAsm14,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'CONFIRM14 by contrast giữ movable xuống cuối')
  const transportAsm14 = asm11([
    ['c1', 'adverbial', 'By personally transporting their children,'],
    ['c2', 'subject_np', 'parents'],
    ['c3', 'verb_phrase', 'can respond'],
    ['c4', 'complement', 'immediately to health issues.']],
    [mov11('c1', 'By personally transporting their children,',
      'by personally transporting their children,',
      'by personally transporting their children')],
    [['c2', 'c3'], ['c3', 'c4']])
  assert(checkAssemblyOrder(transportAsm14,
    ['c2', 'c3', 'c4', 'c1']).ok,
    'CONFIRM14 by+adv+V-ing giữ movable xuống cuối')

  // Ca đặt tên round 40 (E/D): slot-label.
  const chip40 = (pattern, en, index = 0) =>
    makeFrame(pattern, en).slots[index]
  assert.deepEqual(chip40(
    'For example, a [nội dung] interested in technical repair '
      + 'might still apply to several universities.',
    'For example, a school leaver interested in technical '
      + 'repair might still apply to several universities.'),
    // REOPEN2 C18: school leaver là bổ nghĩa + đầu cụm trong
    // slot nên nhãn cả cụm chủ ngữ; mạo từ a ngoài slot chặn
    // chip cụm danh từ (guard determinerOutsideNpChipBad).
    { labelVi: 'cụm danh từ chủ ngữ', type: 'noun_phrase' },
    'round40 chip school leaver subject head')
  assert.deepEqual(chip40(
    'an engineering student who studies public [nội dung] '
      + 'might learn to evaluate designs.',
    'an engineering student who studies public policy might '
      + 'learn to evaluate designs.'),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    'round40 chip policy object')
  assert.deepEqual(chip40(
    'Seeing a successful [nội dung] work hard can encourage '
      + 'teenagers.',
    'Seeing a successful person work hard can encourage '
      + 'teenagers.'),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    'round40 chip person head')
  assert.deepEqual(chip40(
    'Hearing how a [nội dung] sought feedback after an '
      + 'unsuccessful [nội dung] can show resilience.',
    'Hearing how a performer sought feedback after an '
      + 'unsuccessful audition can show resilience.', 0),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'round40 chip performer head')
  assert.deepEqual(chip40(
    'Hearing how a [nội dung] sought feedback after an '
      + 'unsuccessful [nội dung] can show resilience.',
    'Hearing how a performer sought feedback after an '
      + 'unsuccessful audition can show resilience.', 1),
    { labelVi: 'danh từ đầu cụm sau giới từ', type: 'content' },
    'round40 chip audition after-object')
  assert.deepEqual(chip40(
    'A viewer who understands that [nội dung] may be more '
      + 'willing to enter a competition.',
    'A viewer who understands that sequence may be more '
      + 'willing to enter a competition.'),
    // REOPEN7: sequence là chủ ngữ mệnh đề that ("understands
    // that sequence may be…"), không phải tân ngữ của
    // understands; assert round40 cũ ghi sai vai.
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'reopen7 chip sequence that-subject')
  assert.deepEqual(chip40(
    'Money sent [nội dung] can cover some expenses.',
    'Money sent home can cover some expenses.'),
    { labelVi: 'trạng ngữ', type: 'adverbial' },
    'round40 chip home adverbial')
  assert.deepEqual(chip40(
    'lessons that can be opened [nội dung].',
    'lessons that can be opened offline.'),
    { labelVi: 'trạng ngữ', type: 'adverbial' },
    'round40 chip offline adverbial')
  assert.deepEqual(chip40(
    '[nội dung] coaching can improve performance.',
    'High-quality coaching can improve performance.'),
    { labelVi: 'tính từ bổ nghĩa', type: 'adjective_phrase' },
    'round40 chip high-quality adjective')
  assert.deepEqual(chip40(
    'devices can extend [nội dung] demands beyond working '
      + 'hours.',
    'devices can extend routine demands beyond working hours.'),
    { labelVi: 'tính từ bổ nghĩa', type: 'adjective_phrase' },
    'round40 chip routine adjective')
  assert.deepEqual(chip40(
    'a child might play a [nội dung] outdoors.',
    'a child might play a short game outdoors.'),
    // REOPEN2 C18: short game bổ nghĩa + đầu cụm trong slot.
    { labelVi: 'cụm danh từ tân ngữ', type: 'noun_phrase' },
    'round40 chip short game object head (C18)')
  assert.deepEqual(chip40(
    'athletes can still inspire young [nội dung] through '
      + 'talent.',
    'athletes can still inspire young people through talent.'),
    { labelVi: 'danh từ đầu cụm tân ngữ', type: 'content' },
    'round40 chip people head')
  assert.deepEqual(chip40(
    'costs that conventional [nội dung] measures fail to '
      + 'capture.',
    'costs that conventional income measures fail to capture.'),
    { labelVi: 'danh từ bổ nghĩa', type: 'content' },
    'round40 chip income modifier, measures head')
  assert.deepEqual(chip40(
    'If they agree to meet every [nội dung] and bring one '
      + 'question each, tasks are clear.',
    'If they agree to meet every Thursday and bring one '
      + 'question each, tasks are clear.'),
    { labelVi: 'danh từ đầu cụm chỉ thời gian', type: 'content' },
    'round40 chip every Thursday time adverbial')
  assert.deepEqual(chip40(
    'For example, a protected [nội dung] along a busy road, '
      + 'separated from traffic by a kerb, can let a commuter '
      + 'cycle to work.',
    'For example, a protected lane along a busy road, '
      + 'separated from traffic by a kerb, can let a commuter '
      + 'cycle to work.'),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'round40 chip opener lane subject')
  assert.deepEqual(chip40(
    'In earlier periods, a [nội dung] in relations could '
      + 'lead directly to war.',
    'In earlier periods, a breakdown in relations could '
      + 'lead directly to war.'),
    { labelVi: 'danh từ đầu cụm chủ ngữ', type: 'content' },
    'round40 chip opener breakdown subject')
  assert.deepEqual(chip40(
    'younger drivers are statistically more [nội dung] to '
      + 'accidents.',
    'younger drivers are statistically more prone to '
      + 'accidents.'),
    { labelVi: 'tính từ bổ ngữ', type: 'adjective_phrase' },
    'round40 chip prone adjective')
  // Negative controls slot: danh từ/tính từ thật giữ nguyên.
  assert.equal(chip40(
    'expenses far higher than in the family [nội dung].',
    'expenses far higher than in the family home.').labelVi,
    'danh từ đầu cụm sau giới từ',
    'negative: family home là đầu cụm, không trạng ngữ')
  assert.equal(chip40(
    'demanding [nội dung] learning can coexist with sleep.',
    'demanding offline learning can coexist with sleep.')
    .labelVi, 'tính từ bổ nghĩa',
    'negative: offline trước danh từ là tính từ bổ nghĩa')
  assert.equal(chip40(
    'The daily [nội dung] of drop-off provides opportunities.',
    'The daily routine of drop-off provides opportunities.')
    .labelVi, 'danh từ đầu cụm chủ ngữ',
    'negative: daily routine là đầu cụm chủ ngữ')
  assert.equal(chip40(
    'fossil-fuel [nội dung] can damage health.',
    'fossil-fuel use can damage health.').labelVi,
    'danh từ đầu cụm chủ ngữ',
    'negative: use sau compound danh-danh là đầu cụm')

  // Ca đặt tên round 42 (D/E): nhãn vai slot.
  const label42 = (pattern, en, index = 0) =>
    makeFrame(pattern, en).slots[index].labelVi
  assert.equal(label42(
    'A single legal [nội dung] covering [nội dung], contracts and intellectual [nội dung] would replace conflicting national rules.',
    'A single legal system covering trade, contracts and intellectual property would replace conflicting national rules.', 2),
    'danh từ đầu cụm tân ngữ', 'round42 property tân ngữ phối hợp')
  assert.equal(label42(
    'suggesting that [nội dung] depends on buying more and newer products.',
    'suggesting that happiness depends on buying more and newer products.'),
    'danh từ đầu cụm chủ ngữ', 'round42 happiness chủ ngữ that')
  assert.equal(label42(
    'because [nội dung] risks and living circumstances differ.',
    'because disease risks and living circumstances differ.'),
    'danh từ bổ nghĩa', 'round42 disease bổ nghĩa cho risks')
  assert.equal(label42(
    'in response to a client [nội dung] within a fixed period.',
    'in response to a client brief within a fixed period.'),
    'danh từ đầu cụm sau giới từ', 'round42 brief đầu cụm')
  assert.equal(label42(
    'consumption of [nội dung] fuels such as gas and oil.',
    'consumption of fossil fuels such as gas and oil.'),
    'danh từ bổ nghĩa', 'round42 fossil danh từ bổ nghĩa')
  assert.equal(label42(
    'continuing local [nội dung] deserve a protected domestic share.',
    'continuing local services deserve a protected domestic share.'),
    'danh từ đầu cụm chủ ngữ', 'round42 services chủ ngữ')
  assert.equal(label42(
    'make routine health and [nội dung] hard to use independently.',
    'make routine health and public-service information hard to use independently.'),
    'cụm danh từ tân ngữ', 'round42 public-service information tân ngữ')
  assert.equal(label42(
    'to interpret private [nội dung] or risk missing an instruction.',
    'to interpret private information or risk missing an instruction.'),
    'danh từ đầu cụm tân ngữ', 'round42 information tân ngữ')
  assert.equal(label42(
    'someone stranded [nội dung] may choose secure lodging.',
    'someone stranded overnight may choose secure lodging.'),
    'trạng ngữ', 'round42 overnight trạng ngữ')
  assert.equal(label42(
    'visitors may spend more [nội dung] outdoors.',
    'visitors may spend more time outdoors.'),
    'danh từ đầu cụm tân ngữ', 'round42 time đầu tân ngữ')
  assert.equal(label42(
    'and that [nội dung] manipulates vulnerable consumers.',
    'and that persuasion manipulates vulnerable consumers.'),
    'danh từ đầu cụm chủ ngữ', 'round42 persuasion chủ ngữ')
  assert.equal(label42(
    '[nội dung] and [nội dung] with limited information may be susceptible.',
    'Children and people with limited information may be susceptible.', 1),
    'danh từ đầu cụm chủ ngữ', 'round42 people chủ ngữ phối hợp')
  assert.equal(label42(
    'something that every [nội dung] owns.',
    'something that every popular child owns.'),
    // REOPEN2 C18: popular child bổ nghĩa + đầu cụm trong slot.
    'cụm danh từ chủ ngữ',
    'round42 popular child đầu cụm chủ ngữ (C18)')
  assert.equal(label42(
    'predict how [tính từ bổ nghĩa] retirement savings will have to last.',
    'predict how long retirement savings will have to last.'),
    'trạng ngữ', 'round42 long thời lượng')
  assert.equal(label42(
    'the amount of [nội dung] thrown away.',
    'the amount of food thrown away.'),
    'danh từ đầu cụm sau giới từ', 'round42 food đầu sau giới từ')
  assert.equal(label42(
    'when the [nội dung] smiles and waits for a reply.',
    'when the speaker smiles and waits for a reply.'),
    'danh từ đầu cụm chủ ngữ', 'round42 speaker chủ ngữ')
  assert.equal(label42(
    'when basic needs go [nội dung] or skills cannot be connected.',
    'when basic needs go unmet or skills cannot be connected.'),
    'tính từ bổ ngữ', 'round42 unmet bổ ngữ')
  // Negative controls round 42: bổ nghĩa/đầu cụm thật giữ nguyên.
  assert.equal(label42(
    'harmful [nội dung] influence can increase offending.',
    'harmful peer influence can increase offending.'),
    'danh từ bổ nghĩa', 'negative: peer bổ nghĩa cho influence')
  assert.equal(label42(
    'because [nội dung] places can be aligned with needs.',
    'because university places can be aligned with needs.'),
    'danh từ bổ nghĩa', 'negative: university bổ nghĩa cho places')
  assert.equal(label42(
    'maintaining that [nội dung] makes it easier.',
    'maintaining that routine makes it easier.'),
    'danh từ đầu cụm tân ngữ', 'negative: routine tân ngữ của maintaining')
  assert.equal(label42(
    'increasing business and cultural [nội dung] should be welcomed.',
    'increasing business and cultural contact should be welcomed.'),
    'danh từ đầu cụm chủ ngữ', 'negative: contact chủ ngữ phối hợp')

  // Ca đặt tên REOPEN6 (confirmation5 D #4/#19, C18/C19): tân ngữ
  // gerund, động từ hữu hạn/nguyên thể và đầu cụm bị ghi bổ nghĩa.
  assert.equal(label42(
    'money spent on developing [nội dung] for a mission needs comparison.',
    'money spent on developing technology for a mission needs comparison.'),
    'danh từ đầu cụm tân ngữ', 'reopen6 technology tân ngữ của developing')
  assert.equal(label42(
    'travel can be useful for developing [nội dung] and understanding.',
    'travel can be useful for developing independence and understanding.'),
    'danh từ đầu cụm tân ngữ', 'reopen6 independence tân ngữ của developing')
  assert.equal(label42(
    'misunderstandings may grow into lasting [nội dung] over time.',
    'misunderstandings may grow into lasting distance over time.'),
    'danh từ đầu cụm sau giới từ',
    'negative reopen6: lasting là tính từ, distance đầu cụm sau giới từ')
  assert.equal(label42(
    'Because journeys over long distances [nội dung] enormous quantities of fuel and pollute, discouraging trips is proposed.',
    'Because journeys over long distances burn enormous quantities of fuel and pollute, discouraging trips is proposed.'),
    'động từ chính', 'reopen6 burn động từ hữu hạn')
  assert.equal(label42(
    'Printed texts [nội dung] pupils, it is claimed.',
    'Printed texts bore pupils, it is claimed.'),
    'động từ chính', 'reopen6 bore động từ hữu hạn')
  assert.equal(label42(
    'traditions should not [nội dung] individual rights.',
    'traditions should not override individual rights.'),
    'động từ chính', 'reopen6 override động từ sau modal')
  assert.equal(label42(
    'children can move on or [nội dung] difficult material.',
    'children can move on or revisit difficult material.'),
    'động từ chính', 'reopen6 revisit động từ phối hợp')
  assert.equal(label42(
    'readers can search and [nội dung] editions locally.',
    'readers can search and download editions locally.'),
    'động từ chính', 'reopen6 download động từ phối hợp')
  assert.equal(label42(
    'Responsibility is genuinely shared: [nội dung] control their everyday diet, while governments must ensure access.',
    'Responsibility is genuinely shared: individuals control their everyday diet, while governments must ensure access.'),
    'danh từ đầu cụm chủ ngữ', 'reopen6 individuals đầu cụm chủ ngữ')
  assert.equal(label42(
    'tools can help [nội dung] connect clues more quickly.',
    'tools can help investigators connect clues more quickly.'),
    'danh từ đầu cụm tân ngữ', 'reopen6 investigators đầu cụm tân ngữ')
  assert.equal(label42(
    'advertising increases demand for [nội dung] people do not really need.',
    'advertising increases demand for products people do not really need.'),
    // CONFIRM9 C18: products là đầu cụm sau for, không tân ngữ
    'danh từ đầu cụm sau giới từ', 'reopen6 products đầu cụm sau giới từ')
  assert.equal(label42(
    'because [nội dung] risks and living circumstances differ.',
    'because disease risks and living circumstances differ.'),
    'danh từ bổ nghĩa',
    'negative reopen6: disease bổ nghĩa thật cho risks')

  // Ca đặt tên REOPEN7 (confirmation6 D #10/#14/#44, C18/C19):
  // động từ phối hợp, đầu cụm chủ ngữ/cụm giới từ bị ghi bổ
  // nghĩa/tân ngữ, bổ nghĩa bị ghi tân ngữ, danh từ thời gian.
  assert.equal(label42(
    'Children who specialise too early may train through [nội dung], [danh từ bổ nghĩa] study and friendships, or feel that [tính từ bổ nghĩa] depends on results.',
    'Children who specialise too early may train through pain, sacrifice study and friendships, or feel that self-worth depends on results.', 1),
    'động từ chính', 'reopen7 sacrifice động từ phối hợp')
  assert.equal(label42(
    'Children who specialise too early may train through [nội dung], [danh từ bổ nghĩa] study and friendships, or feel that [tính từ bổ nghĩa] depends on results.',
    'Children who specialise too early may train through pain, sacrifice study and friendships, or feel that self-worth depends on results.', 2),
    'danh từ đầu cụm chủ ngữ', 'reopen7 self-worth chủ ngữ that')
  assert.equal(label42(
    'when projects are poorly designed, [tính từ bổ nghĩa] existing work or pursue weak questions.',
    'when projects are poorly designed, duplicate existing work or pursue weak questions.'),
    'động từ chính', 'reopen7 duplicate động từ phối hợp')
  assert.equal(label42(
    'For example, a young [danh từ đầu cụm tân ngữ] arranging accommodation abroad may gain confidence.',
    'For example, a young person arranging accommodation abroad may gain confidence.'),
    'danh từ đầu cụm chủ ngữ', 'reopen7 person đầu cụm chủ ngữ')
  assert.equal(label42(
    'For example, an [danh từ đầu cụm tân ngữ] required by a sponsor would face a conflict.',
    'For example, an athlete required by a sponsor would face a conflict.'),
    'danh từ đầu cụm chủ ngữ', 'reopen7 athlete đầu cụm chủ ngữ')
  assert.equal(label42(
    'Feedback on that [danh từ bổ nghĩa] turns a broad expectation into actions.',
    'Feedback on that sequence turns a broad expectation into actions.'),
    'danh từ đầu cụm sau giới từ', 'reopen7 sequence đầu cụm sau giới từ')
  assert.equal(label42(
    'an exhibition on [danh từ bổ nghĩa] combining objects can help visitors.',
    'an exhibition on migration combining objects can help visitors.'),
    'danh từ đầu cụm sau giới từ', 'reopen7 migration đầu cụm sau giới từ')
  assert.equal(label42(
    'The daily routine of drop-off and [tính từ bổ nghĩa] provides opportunities.',
    'The daily routine of drop-off and pick-up provides opportunities.'),
    'danh từ đầu cụm sau giới từ', 'reopen7 pick-up đầu cụm sau giới từ')
  assert.equal(label42(
    'some argue medical [danh từ đầu cụm tân ngữ] should not be run by companies.',
    'some argue medical services should not be run by companies.'),
    'danh từ đầu cụm chủ ngữ', 'reopen7 services chủ ngữ mệnh đề lồng')
  assert.equal(label42(
    'I believe every [danh từ đầu cụm tân ngữ], including minor offenders, should receive a sentence.',
    'I believe every lawbreaker, including minor offenders, should receive a sentence.'),
    'danh từ đầu cụm chủ ngữ', 'reopen7 lawbreaker chủ ngữ mệnh đề lồng')
  assert.equal(label42(
    'they address the [danh từ đầu cụm tân ngữ] causes of criminal behaviour.',
    'they address the root causes of criminal behaviour.'),
    'danh từ bổ nghĩa', 'reopen7 root bổ nghĩa cho causes')
  assert.equal(label42(
    'a worker who practises painting every [danh từ đầu cụm tân ngữ] can learn.',
    'a worker who practises painting every weekend can learn.'),
    'danh từ đầu cụm chỉ thời gian', 'reopen7 weekend chỉ thời gian')
  assert.equal(label42(
    'the number of [danh từ bổ nghĩa] graduates is rising.',
    'the number of university graduates is rising.'),
    'danh từ bổ nghĩa',
    'negative reopen7: university bổ nghĩa thật cho graduates')
  assert.equal(label42(
    'Frequent transport, [tính từ bổ nghĩa] walking routes change convenience.',
    'Frequent transport, safe walking routes change convenience.'),
    'tính từ bổ nghĩa',
    'negative reopen7: safe bổ nghĩa thật cho walking routes')
  assert.equal(label42(
    'Leaders who prioritise empathy and [danh từ đầu cụm tân ngữ] can support others.',
    'Leaders who prioritise empathy and ethics can support others.'),
    'danh từ đầu cụm tân ngữ',
    'negative reopen7: ethics tân ngữ của prioritise')

  // Ca đặt tên REOPEN8 (confirmation7 D #28/#33, C18): đầu cụm
  // PP/tân ngữ bị ghi bổ nghĩa/chủ ngữ, chủ ngữ bị ghi bổ nghĩa,
  // tính từ bổ ngữ bị ghi bổ nghĩa.
  assert.equal(label42(
    'Goodwill is thus neither necessary nor sufficient for the coordinated [danh từ bổ nghĩa] global problems require.',
    'Goodwill is thus neither necessary nor sufficient for the coordinated action global problems require.'),
    'danh từ đầu cụm sau giới từ', 'reopen8 action đầu cụm sau giới từ')
  assert.equal(label42(
    'To use that limited [danh từ đầu cụm chủ ngữ] well, the pupil must decide.',
    'To use that limited time well, the pupil must decide.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 time tân ngữ của use')
  assert.equal(label42(
    'whether [danh từ bổ nghĩa] happens.',
    'whether cooperation happens.'),
    'danh từ đầu cụm chủ ngữ', 'reopen8 cooperation chủ ngữ whether')
  assert.equal(label42(
    'because that [danh từ bổ nghĩa] demands unpredictable performance.',
    'because that role demands unpredictable performance.'),
    'danh từ đầu cụm chủ ngữ', 'reopen8 role chủ ngữ that')
  assert.equal(label42(
    'which sentence a [danh từ bổ nghĩa] happens to choose.',
    'which sentence a court happens to choose.'),
    'danh từ đầu cụm chủ ngữ', 'reopen8 court chủ ngữ mệnh đề rút gọn')
  assert.equal(label42(
    'Excessive exposure is linked to low [tính từ bổ nghĩa], anxiety and patterns.',
    'Excessive exposure is linked to low self-esteem, anxiety and patterns.'),
    'danh từ đầu cụm sau giới từ', 'reopen8 self-esteem đầu cụm sau giới từ')
  assert.equal(label42(
    'In a [danh từ đầu cụm chủ ngữ] setting, parents can tailor lessons.',
    'In a home setting, parents can tailor lessons.'),
    'danh từ bổ nghĩa', 'reopen8 home bổ nghĩa cho setting')
  assert.equal(label42(
    'possible [danh từ đầu cụm chủ ngữ] gains for some retailers.',
    'possible turnover gains for some retailers.'),
    'danh từ bổ nghĩa', 'reopen8 turnover bổ nghĩa cho gains')
  assert.equal(label42(
    'algorithms reward the trend with even more [danh từ đầu cụm chủ ngữ], encouraging copying.',
    'algorithms reward the trend with even more exposure, encouraging copying.'),
    'danh từ đầu cụm sau giới từ', 'reopen8 exposure đầu cụm sau giới từ')
  assert.equal(label42(
    'how much [danh từ đầu cụm chủ ngữ] to use.',
    'how much water to use.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 water tân ngữ của use')
  assert.equal(label42(
    'where they secure [danh từ đầu cụm chủ ngữ], study space and services.',
    'where they secure access, study space and services.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 access tân ngữ của secure')
  assert.equal(label42(
    'who cannot obtain a first [danh từ đầu cụm chủ ngữ] may find it harder.',
    'who cannot obtain a first job may find it harder.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 job tân ngữ của obtain')
  assert.equal(label42(
    'lessons that demand passive [danh từ đầu cụm chủ ngữ] for too long.',
    'lessons that demand passive attention for too long.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 attention tân ngữ của demand')
  assert.equal(label42(
    'even if it detects no [danh từ đầu cụm chủ ngữ] of life.',
    'even if it detects no sign of life.'),
    'danh từ đầu cụm tân ngữ', 'reopen8 sign tân ngữ của detects')
  assert.equal(label42(
    'seen by some as [tính từ bổ nghĩa] for a country.',
    'seen by some as good for a country.'),
    'tính từ bổ ngữ', 'reopen8 good bổ ngữ sau as')
  assert.equal(label42(
    'growing old is entirely [tính từ bổ nghĩa] or better.',
    'growing old is entirely bad or better.'),
    'tính từ bổ ngữ', 'reopen8 bad bổ ngữ sau entirely')
  assert.equal(label42(
    'making centres largely [tính từ bổ nghĩa], because restrictions create problems.',
    'making centres largely car-free, because restrictions create problems.'),
    'tính từ bổ ngữ', 'reopen8 car-free bổ ngữ tân ngữ')
  assert.equal(label42(
    'seem routine and [tính từ bổ nghĩa], lowering the barrier.',
    'seem routine and low-risk, lowering the barrier.'),
    'tính từ bổ ngữ', 'reopen8 low-risk bổ ngữ sau seem')
  assert.equal(label42(
    'leaves basic needs [tính từ bổ nghĩa] is the exception.',
    'leaves basic needs unmet is the exception.'),
    'tính từ bổ ngữ', 'reopen8 unmet bổ ngữ tân ngữ')
  assert.equal(label42(
    'By providing reliable [danh từ bổ nghĩa] buses, governments can reduce traffic.',
    'By providing reliable school buses, governments can reduce traffic.'),
    'danh từ bổ nghĩa',
    'negative reopen8: school bổ nghĩa thật cho buses')
  assert.equal(label42(
    'the number of [danh từ bổ nghĩa] graduates is rising.',
    'the number of university graduates is rising.'),
    'danh từ bổ nghĩa',
    'negative reopen8: university bổ nghĩa thật cho graduates')
  assert.equal(label42(
    'they address the [danh từ bổ nghĩa] causes of behaviour.',
    'they address the root causes of behaviour.'),
    'danh từ bổ nghĩa',
    'negative reopen8: root bổ nghĩa thật cho causes')
  assert.equal(label42(
    'some argue medical [danh từ đầu cụm tân ngữ] should not be run by companies.',
    'some argue medical services should not be run by companies.'),
    'danh từ đầu cụm chủ ngữ',
    'negative reopen8: services chủ ngữ mệnh đề lồng')
  assert.equal(label42(
    'when a [danh từ đầu cụm chủ ngữ] begins to develop problems.',
    'when a teenager begins to develop problems.'),
    'danh từ đầu cụm chủ ngữ',
    'negative reopen8: teenager chủ ngữ mệnh đề when')
  assert.equal(label42(
    'storing a [danh từ bổ nghĩa] address removes the need.',
    'storing a delivery address removes the need.'),
    'danh từ bổ nghĩa',
    'negative reopen8: delivery bổ nghĩa thật cho address')
  // Ca đặt tên REOPEN8 (confirmation7 D #15/#29, C24): gợi ý
  // cloze sai loại từ/chức năng so với đáp án trong khung.
  const hint8 = (spanText, en, hintVi) => {
    const start = en.indexOf(spanText)
    return correctClozeHintVi(
      { span: { start, end: start + spanText.length,
        text: spanText }, hintVi }, en)
  }
  assert.equal(hint8('help',
    'Without that trust, warnings are doubted and help arrives too late.',
    'Động từ kết hợp với “arrives too late” trong câu mẫu.'),
    'Danh từ làm chủ ngữ, đi với “arrives” trong câu mẫu.',
    'reopen8 help danh từ chủ ngữ')
  assert.equal(hint8('delay',
    'emissions accumulate globally and delay increases future climate damage.',
    'Động từ kết hợp với “increases future climate” trong câu mẫu.'),
    'Danh từ làm chủ ngữ, đứng trước động từ “increases” trong câu mẫu.',
    'reopen8 delay danh từ chủ ngữ')
  assert.equal(hint8('decline',
    'A lasting decline in births can eventually leave fewer workers.',
    'Động từ kết hợp với “in births” trong câu mẫu.'),
    'Danh từ làm chủ ngữ, đi với “in” trong câu mẫu.',
    'reopen8 decline danh từ chủ ngữ')
  assert.equal(hint8('demonstrated',
    'people who have recently demonstrated safe driving and show no signs.',
    'Tính từ đứng trước “safe driving” trong cụm danh từ của câu mẫu.'),
    'Phân từ quá khứ trong cấu trúc hoàn thành, đi với “safe driving” trong câu mẫu.',
    'reopen8 demonstrated phân từ hoàn thành')
  assert.equal(hint8('caused',
    'when an activity has previously caused discomfort.',
    'Tính từ đứng trước “discomfort” trong cụm danh từ của câu mẫu.'),
    'Phân từ quá khứ trong cấu trúc hoàn thành, đi với “discomfort” trong câu mẫu.',
    'reopen8 caused phân từ hoàn thành')
  assert.equal(hint8('offered',
    'A parent offered a raise may still leave paid employment.',
    'Động từ kết hợp với “a raise” trong câu mẫu.'),
    'Phân từ bổ nghĩa đi với “a raise” trong câu mẫu.',
    'reopen8 offered phân từ bổ nghĩa')
  assert.equal(hint8('added',
    'A flight added solely for sightseeing requires fuel.',
    'Động từ kết hợp với “solely” trong câu mẫu.'),
    'Phân từ bổ nghĩa đi với “solely” trong câu mẫu.',
    'reopen8 added phân từ bổ nghĩa')
  assert.equal(hint8('sent',
    'may also see a headline sent as a notification.',
    'Động từ kết hợp với “as a notification” trong câu mẫu.'),
    'Phân từ bổ nghĩa đi với “as a notification” trong câu mẫu.',
    'reopen8 sent phân từ bổ nghĩa')
  assert.equal(hint8('caught',
    'including passengers on a bus caught in the queue.',
    'Động từ kết hợp với “in the queue” trong câu mẫu.'),
    'Phân từ bổ nghĩa đi với “in the queue” trong câu mẫu.',
    'reopen8 caught phân từ bổ nghĩa')
  assert.equal(hint8('limited',
    'Teachers have limited time and cannot compensate fully.',
    'Tính từ đứng trước “time” trong cụm danh từ của câu mẫu.'),
    'Tính từ đứng trước “time” trong cụm danh từ của câu mẫu.',
    'negative reopen8: limited tính từ bổ nghĩa thật')
  assert.equal(hint8('disadvantaged',
    'Every country has disadvantaged citizens, including the homeless.',
    'Tính từ đứng trước “citizens” trong cụm danh từ của câu mẫu.'),
    'Tính từ đứng trước “citizens” trong cụm danh từ của câu mẫu.',
    'negative reopen8: disadvantaged tính từ bổ nghĩa thật')
  assert.equal(hint8('generate',
    'Practical science lessons generate costs every time a class uses a laboratory.',
    'Động từ kết hợp với “costs every time” trong câu mẫu.'),
    'Động từ kết hợp với “costs every time” trong câu mẫu.',
    'negative reopen8: generate động từ thật')
  // Ca đặt tên round 40 (D): movable + variant render khớp.
  const asm40 = (chunks, movableIds = [], precedence = []) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence, equivalent: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,.\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${bare},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }) })
  const accept40 = (asm, order, name) => assert(
    checkAssemblyOrder(asm, order).ok, `round40 accept: ${name}`)
  const reject40 = (asm, order, name) => assert(
    !checkAssemblyOrder(asm, order).ok, `round40 reject: ${name}`)
  const forExample40 = asm40([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'a manufacturer'],
    ['c3', 'verb_phrase', 'may leave'],
    ['c4', 'complement', 'machinery idle'],
    ['c5', 'subordinate_clause',
      'even while degree-holders struggle to find work.']],
    ['c1', 'c5'])
  accept40(forExample40, ['c2', 'c3', 'c4', 'c1', 'c5'],
    'for example trước even while')
  // Round 42: for example sau động từ trước tân ngữ là
  // parenthetical tự nhiên ("may leave, for example, machinery
  // idle"); đại từ tân ngữ trần vẫn bị từ chối (guard round42).
  accept40(forExample40, ['c2', 'c3', 'c1', 'c4', 'c5'],
    'for example giữa động từ và tân ngữ')
  assert.equal(assembleChunkText(
    ['I', 'more importantly,', 'regard the trend as positive.'],
    'More importantly, I regard the trend as positive.'),
    'I, more importantly, regard the trend as positive.',
    'round42 more importantly medial có dấu phẩy mở')
  const without40 = asm40([
    ['c1', 'linker', 'For example,'],
    ['c2', 'subject_np', 'nobody'],
    ['c3', 'verb_phrase', 'may practise'],
    ['c4', 'complement', 'as a doctor'],
    ['c5', 'adverbial', 'without completing medical school.']],
    ['c1', 'c5'])
  accept40(without40, ['c2', 'c3', 'c4', 'c1', 'c5'],
    'for example trước without')
  const whileColon40 = asm40([
    ['c1', 'subject_np', 'I'],
    ['c2', 'verb_phrase', 'completely disagree'],
    ['c3', 'that_clause',
      'that traditional ideas are not useful:'],
    ['c4', 'main_clause',
      'enduring principles can guide choices,'],
    ['c5', 'concession_clause',
      'while shared traditions sustain identity.']],
    ['c5'], [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4']])
  accept40(whileColon40, ['c1', 'c2', 'c3', 'c5', 'c4'],
    'while đầu vế sau hai chấm')
  // FULLREAD F12-23: finite while fronted across colon is a
  // natural concession (supersedes round40 negative fixture).
  accept40(whileColon40, ['c5', 'c1', 'c2', 'c3', 'c4'],
    'F12-23 finite while qua hai chấm lên đầu toàn câu')
  reject40(whileColon40, ['c1', 'c2', 'c5', 'c3', 'c4'],
    'negative: while giữa động từ và mệnh đề that')
  const ifSince40 = asm40([
    ['c1', 'subject_np', 'The decision'],
    ['c2', 'verb_phrase', 'affects'],
    ['c3', 'complement', 'others as well,'],
    ['c4', 'subordinate_clause', 'since a group may have to stop'],
    ['c5', 'verb_phrase', 'or seek help'],
    ['c6', 'condition_clause', 'if one member cannot continue.']],
    ['c6'], [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4'],
      ['c4', 'c5']])
  accept40(ifSince40, ['c1', 'c2', 'c3', 'c6', 'c4', 'c5'],
    'if trước since')
  reject40(ifSince40, ['c1', 'c2', 'c3', 'c4', 'c6', 'c5'],
    'negative: if trong mệnh đề since trước vế or')
  const evenThough40 = asm40([
    ['c1', 'subject_np', 'Working-hour limits'],
    ['c2', 'verb_phrase', 'are'],
    ['c3', 'complement', 'mainly negative'],
    ['c4', 'subordinate_clause',
      'because they restrict freedom to earn extra pay'],
    ['c5', 'verb_phrase', 'and make it harder for employers,'],
    ['c6', 'concession_clause',
      'even though they protect employees.']],
    ['c6'], [['c1', 'c2'], ['c2', 'c3'], ['c3', 'c4'],
      ['c4', 'c5']])
  // REOPEN2 integrator correction: even though inserted
  // between because and its and-verb severs the coordination
  // ("...mainly negative because they restrict..., even
  // though..., and make it harder", de79), so C25-rejected.
  reject40(evenThough40, ['c1', 'c2', 'c3', 'c4', 'c6', 'c5'],
    'even though trước and + động từ cắt phối hợp because')
  reject40(evenThough40, ['c1', 'c2', 'c6', 'c3', 'c4', 'c5'],
    'negative: even though giữa chủ ngữ và bổ ngữ')
  // Variant medial render khớp nội dung chunk gốc.
  for (const [asm, id] of [[whileColon40, 'c5'],
      [ifSince40, 'c6'], [evenThough40, 'c6'],
      [forExample40, 'c1']]) {
    const derived = deriveMovableAdjuncts(asm)
    const chunk = derived.chunks.find(c => c.id === id)
    const form = derived.movable
      .find(g => (g.ids || []).includes(id))?.variants?.[id]
    assert(form?.medial
      && form.medial.replace(/,\s*$/, '').toLowerCase()
        === chunk.text.replace(/[,.\s]+$/, '').toLowerCase(),
      `round40 variant medial khớp chunk ${id}`)
  }
}


/* ------------- Class-closure guards C18-C20/C25-C27/C35-C38 ------------- */
{
  const academic43 = readJson('academic-v2.json')
  const counts43 = { slots: 0, enoughNounHead: 0, farNp: 0,
    bareHomeSchoolNp: 0, fixedPhraseNp: 0, detOutsideNpChip: 0,
    redundantAdjChip: 0, singleMainVp: 0, genericNp: 0,
    questionDrift: 0, titleDrift: 0, chainViMissing: 0,
    metaBanned: 0, assemblyReasonPresent: 0, ideaMetaTag: 0 }
  const words43 = text => String(text || '').toLowerCase()
    .match(/[a-z]+(?:[-'][a-z]+)?/g) || []
  for (const prompt of academic43.prompts) {
    const bank43 = banks[prompt.year]?.[prompt.id]
    if (!bank43 || prompt.question !== bank43.question) {
      counts43.questionDrift++
    }
    // C35: một lệch title đã biết, pin tường minh thay vì sửa
    // dữ liệu trong slice JS; lệch mới ngoài pin này là drift.
    const titleException43 = prompt.year === 2026
      && prompt.id === 'de51'
      && prompt.title === 'Full-Time Education Until 18'
      && bank43?.title === 'Should Everyone Stay at School Until 18?'
    if (!bank43 || (prompt.title !== bank43.title
        && !titleException43)) counts43.titleDrift++
    for (const stance of Object.values(prompt.stances || {})) {
      const chain43 = stance.tab4_argument_chain || []
      const sectionIndex43 = { intro: 0, body1: 1, body2: 2,
        conclusion: 3 }
      for (const slot of stance.slots || []) {
        counts43.slots++
        const frame43 = makeFrame(slot.structure, slot.en)
        const chips43 = slotChipTexts(frame43)
        const actuals43 = alignedSlotTexts(frame43.pattern, slot.en)
          || []
        const segments43 = frame43.pattern.split(/\[[^\]]+\]/)
        frame43.slots.forEach((frameSlot, i) => {
          const actual43 = String(actuals43[i] || '').trim()
            .toLowerCase()
          const before43 = words43(segments43[i])
          const prec43 = before43[before43.length - 1] || ''
          const chip43 = String(chips43[i] || '')
            .replace(/^Ô \d+ · /, '')
          if (actual43 === 'enough'
              && /^danh từ đầu cụm/.test(frameSlot.labelVi)) {
            counts43.enoughNounHead++
          }
          if (actual43 === 'far'
              && frameSlot.type === 'noun_phrase') counts43.farNp++
          if (['home', 'school'].includes(actual43)
              && ['at', 'from', 'near', 'outside', 'in']
                .includes(prec43)
              && frameSlot.type === 'noun_phrase') {
            counts43.bareHomeSchoolNp++
          }
          if (frameSlot.type === 'noun_phrase'
              && ((actual43 === 'front' && prec43 === 'in')
                || (actual43 === 'paper' && prec43 === 'on')
                || (actual43 === 'stake' && prec43 === 'at')
                || (actual43 === 'itself' && prec43 === 'by'))) {
            counts43.fixedPhraseNp++
          }
          if (/: cụm danh từ$/.test(chip43)
              && ['a', 'an', 'the', 'their', 'its', 'his', 'her',
                'our', 'your', 'my', 'each', 'every', 'another']
                .includes(prec43)) counts43.detOutsideNpChip++
          if (/^tính từ (bổ nghĩa|bổ ngữ): cụm tính từ$/
              .test(chip43)) counts43.redundantAdjChip++
          if (frameSlot.labelVi === 'cụm động từ chính'
              && words43(actual43).length === 1) {
            counts43.singleMainVp++
          }
          if (frameSlot.labelVi === 'nội dung'
              && frameSlot.type === 'noun_phrase') {
            counts43.genericNp++
          }
        })
        const chainStep43 = chain43[sectionIndex43[slot.section]]
        const viCore43 = String(slot.vi || '').trim()
          .replace(/\.$/, '')
        if (!chainStep43 || !viCore43
            || !chainStep43.includes(viCore43)) {
          counts43.chainViMissing++
        }
        if (/\(ý chính\)/i.test(String(slot.idea || ''))) {
          counts43.ideaMetaTag++
        }
      }
      for (const t of stance.tab3_sentence_structure || []) {
        if (t.assemblyReasonVi) counts43.assemblyReasonPresent++
      }
    }
  }
  // C36: meta bị cấm trong trường học viên của overlay đã
  // chuẩn hoá; clozeReasonVi không render (UI thay bằng câu
  // chung) và idea "(ý chính)" bị strip khi render nên không
  // tính hai lớp đó ở đây.
  if (overlay) {
    const banned43 = /\b(TODO|TBD|FIXME|debug|placeholder|lorem ipsum|undefined|null)\b/
    const scanMeta43 = value => {
      if (typeof value === 'string' && banned43.test(value)) {
        counts43.metaBanned++
      }
    }
    for (const topic of Object.values(overlay.topics)) {
      scanMeta43(topic.taskNoteVi)
      for (const item of topic.vocab || []) {
        scanMeta43(item.term); scanMeta43(item.vi)
        scanMeta43(item.exampleEn); scanMeta43(item.exampleVi)
        scanMeta43(item.nearSynonym?.constraintVi)
      }
    }
    for (const stance of Object.values(overlay.stances)) {
      scanMeta43(stance.label); scanMeta43(stance.positionVi)
      ;(stance.argumentChain || []).forEach(scanMeta43)
      ;(stance.paraphrase?.analysisVi || []).forEach(scanMeta43)
      ;(stance.paraphrase?.pitfallsVi || []).forEach(scanMeta43)
      for (const alt of stance.paraphrase?.alternatives || []) {
        scanMeta43(alt.en); scanMeta43(alt.vi); scanMeta43(alt.noteVi)
      }
    }
    for (const rec of Object.values(overlay.records)) {
      scanMeta43(rec.title)
      scanMeta43(rec.corrected?.en); scanMeta43(rec.corrected?.vi)
      scanMeta43(rec.corrected?.idea)
      scanMeta43(rec.frame?.pattern)
      scanMeta43(rec.cloze?.hintVi)
      scanMeta43(rec.assemblyReasonVi)
    }
  }
  const bad43 = ['enoughNounHead', 'farNp', 'bareHomeSchoolNp',
    'fixedPhraseNp', 'detOutsideNpChip', 'redundantAdjChip',
    'singleMainVp', 'questionDrift', 'titleDrift',
    'chainViMissing', 'metaBanned', 'assemblyReasonPresent']
  if (bad43.some(k => counts43[k] !== 0) || counts43.slots === 0
      || counts43.ideaMetaTag === 0) {
    fail(`class-closure guards ${JSON.stringify(counts43)}`)
  }
  console.log('class-closure guards:', counts43)

  // Ca đặt tên C18/C19/C20.
  const slot43 = (pattern, en, index = 0) => {
    const frame = makeFrame(pattern, en)
    return { ...frame.slots[index], chip: slotChipTexts(frame)[index],
      pattern: frame.pattern }
  }
  assert.equal(slot43(
    'Centres are not convenient [nội dung] for daily use.',
    'Centres are not convenient enough for daily use.').labelVi,
    'trạng từ mức độ bổ nghĩa', 'C19 enough không là đầu danh từ')
  assert.equal(slot43(
    'This can be [nội dung] more damaging than delay.',
    'This can be far more damaging than delay.').labelVi,
    'trạng từ mức độ bổ nghĩa', 'C19 far more không là cụm danh từ')
  assert.equal(slot43(
    'A pupil may arrive at [cụm danh từ sau giới từ] too tired.',
    'A pupil may arrive at school too tired.').labelVi,
    'danh từ đầu cụm sau giới từ',
    'REOPEN3 C18/C20 at school là bổ ngữ của at (D #60), không trạng ngữ/chip')
  assert.equal(slot43(
    'I support remaining in [cụm danh từ sau giới từ] until 18.',
    'I support remaining in school until 18.').labelVi,
    'danh từ đầu cụm sau giới từ',
    'REOPEN3 C18/C20 in school là bổ ngữ của in')
  assert.equal(slot43(
    'Children organise ideas on [nội dung].',
    'Children organise ideas on paper.').labelVi,
    'danh từ đầu cụm sau giới từ',
    'REOPEN3 C18/C20 on paper là bổ ngữ của on')
  const everyMonth43 = slot43(
    'Costs rise every [cụm danh từ chủ ngữ].',
    'Costs rise every month.')
  assert.equal(everyMonth43.labelVi, 'danh từ đầu cụm chỉ thời gian',
    'C18 every month không là chủ ngữ')
  assert(!/cụm danh từ$/.test(String(everyMonth43.chip || '')),
    'C20 every month không chip cụm danh từ trùng hạn định')
  const programme43 = slot43(
    'A [cụm danh từ chủ ngữ] combining work and study can help.',
    'A community programme combining work and study can help.')
  assert.equal(programme43.labelVi, 'cụm danh từ chủ ngữ',
    'REOPEN2 C18 community programme là bổ nghĩa + đầu cụm trong slot')
  assert(!programme43.chip,
    'C20 mạo từ ngoài slot không chip cụm danh từ')
  assert.equal(slot43(
    'Making centres mostly [tính từ bổ nghĩa] because parking is scarce.',
    'Making centres mostly car-free because parking is scarce.')
    .labelVi, 'tính từ bổ ngữ',
    'C19 tính từ vị ngữ không ghi bổ nghĩa')
  assert.equal(slot43(
    'It can reduce emissions and [cụm động từ chính] supplies.',
    'It can reduce emissions and diversify supplies.').labelVi,
    'động từ chính', 'C19 động từ đơn không ghi cụm động từ')
  assert.equal(slot43(
    'Children read words in [nội dung].',
    'Children read words in context.').labelVi,
    'danh từ đầu cụm sau giới từ',
    'C18 nội dung sau giới từ ghi vai đầu cụm')
  assert.equal(slot43(
    'Supporters argue that [nội dung] can harm workers.',
    'Supporters argue that automation can harm workers.').labelVi,
    'danh từ đầu cụm chủ ngữ',
    'C18 nội dung vị trí chủ ngữ ghi vai đầu cụm')
  assert.equal(slot43(
    'A [tính từ bổ nghĩa] launch can attract users.',
    'A popular launch can attract users.').chip,
    'tính từ bổ nghĩa', 'C20 chip tính từ không lặp cụm tính từ')

  // Ca đặt tên C25/C26/C27.
  const asm43 = (chunks, movableIds = [], precedence = []) => ({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence, equivalent: [],
    movable: movableIds.map(id => {
      const text = chunks.find(c => c[0] === id)[2]
      const bare = text.replace(/[,\s]+$/, '')
      const lower = bare.charAt(0).toLowerCase() + bare.slice(1)
      return { ids: [id], variants: { [id]: {
        initial: text.endsWith(',') ? text : `${bare},`,
        medial: `${lower},`, final: `, ${lower}` } } }
    }) })
  const accept43 = (asm, order, name) => assert(
    checkAssemblyOrder(asm, order).ok, `class-closure accept: ${name}`)
  const reject43 = (asm, order, name) => assert(
    !checkAssemblyOrder(asm, order).ok,
    `class-closure reject: ${name}`)
  const nevertheless43 = asm43([
    ['c1', 'linker', 'Nevertheless,'],
    ['c2', 'subject_np', 'Schools'],
    ['c3', 'verb_phrase', 'should teach'],
    ['c4', 'complement', 'financial literacy'],
    ['c5', 'subordinate_clause',
      'because every student will need to manage money.']],
    ['c1', 'c5'], [['c2', 'c3'], ['c3', 'c4']])
  accept43(nevertheless43, ['c2', 'c3', 'c1', 'c4', 'c5'],
    'C26 nevertheless giữa động từ và tân ngữ')
  reject43(nevertheless43, ['c2', 'c3', 'c4', 'c1', 'c5'],
    'C26 nevertheless ngay trước because')
  accept43(nevertheless43, ['c2', 'c3', 'c4', 'c5', 'c1'],
    'C26 nevertheless cuối câu')
  const moreImportant43 = asm43([
    ['c1', 'linker', 'More importantly,'],
    ['c2', 'subject_np', 'Schools'],
    ['c3', 'verb_phrase', 'should teach'],
    ['c4', 'complement', 'financial literacy.']],
    ['c1'], [['c2', 'c3'], ['c3', 'c4']])
  reject43(moreImportant43, ['c2', 'c3', 'c1', 'c4'],
    'C26 more importantly giữa động từ và tân ngữ thu hẹp phạm vi')
  reject43(moreImportant43, ['c2', 'c3', 'c4', 'c1'],
    'C26 more importantly cuối câu treo')
  const however43 = asm43([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np', 'Modern games'],
    ['c3', 'verb_phrase', 'also offer'],
    ['c4', 'complement', 'distinct developmental advantages.']],
    ['c1'], [['c2', 'c3'], ['c3', 'c4']])
  accept43(however43, ['c2', 'c3', 'c4', 'c1'],
    'C26 however cuối mệnh đề chính duy nhất')
  const howeverBecause43 = asm43([
    ['c1', 'linker', 'However,'],
    ['c2', 'subject_np', 'I'],
    ['c3', 'verb_phrase', 'believe'],
    ['c4', 'that_clause', 'that buying more goods is positive'],
    ['c5', 'subordinate_clause',
      'because it can improve living standards.']],
    ['c1', 'c5'], [['c2', 'c3'], ['c3', 'c4']])
  accept43(howeverBecause43, ['c2', 'c3', 'c4', 'c5', 'c1'],
    'REOPEN C26 however cuối sau because lý do tương phản cả lập trường')
  const stacked43 = asm43([
    ['c1', 'linker', 'On balance,'],
    ['c2', 'subject_np', 'The advantages'],
    ['c3', 'verb_phrase', 'outweigh'],
    ['c4', 'complement', 'the disadvantages overall.']],
    ['c1'], [['c2', 'c3'], ['c3', 'c4']])
  reject43(stacked43, ['c2', 'c3', 'c4', 'c1'],
    'C25 overall cố định + on balance cuối xếp chồng')
  const dangling43 = asm43([
    ['c1', 'subject_np', 'Those expenses'],
    ['c2', 'verb_phrase', 'can recur'],
    ['c3', 'adverbial', 'for years'],
    ['c4', 'adverbial',
      'without bringing in enough revenue to offset them.']],
    ['c4'], [['c1', 'c2'], ['c2', 'c3']])
  reject43(dangling43, ['c4', 'c1', 'c2', 'c3'],
    'C25 without bringing treo chủ ngữ expenses')
  const timetable43 = asm43([
    ['c1', 'subject_np', 'A balanced timetable'],
    ['c2', 'verb_phrase', 'can support'],
    ['c3', 'complement', 'learning'],
    ['c4', 'adverbial', 'without treating every subject alike.']],
    ['c4'], [['c1', 'c2'], ['c2', 'c3']])
  accept43(timetable43, ['c4', 'c1', 'c2', 'c3'],
    'C25 without + chủ ngữ tổ chức/lịch trình vẫn tự nhiên')
  assert.equal(assembleChunkText(
    ['Schools', 'should teach,', 'nevertheless,',
      'financial literacy.'],
    'Nevertheless, schools should teach financial literacy.'),
    'Schools should teach, nevertheless, financial literacy.',
    'C27 medial nevertheless đủ cặp dấu phẩy, không phẩy đôi')

  // C37 named classifier cases.
  const admittedly43 = classifyRecord({
    section: 'body1', title: 'Luận điểm chính',
    en: 'Admittedly, grassroots sport can widen participation.',
  }, null)
  assert.equal(admittedly43.fn, 'topic_sentence')
  assert(admittedly43.modifiers.includes('concession'))
  assert.equal(admittedly43.needsReview, false,
    'C37 admittedly topic sentence không needsReview')
  const howeverClass43 = classifyRecord({
    section: 'body2', title: 'Luận điểm chính',
    en: 'However, rapid adoption is a negative development.',
  }, null)
  assert(howeverClass43.modifiers.includes('contrast'))
  assert.equal(howeverClass43.needsReview, false,
    'C37 however topic sentence không needsReview')

  // C36/C38 static render guards.
  const labSource43 = readFileSync('language-lab.js', 'utf8')
  assert(labSource43.includes("replace(/\\s*\\(ý chính\\)\\s*$/i, '')"),
    'C36 idea render strip thẻ meta (ý chính)')
  assert(labSource43.includes('maskClozeAnswers(cloze.hintVi'),
    'C38 hint cloze được che đáp án trước khi thử')
  const indexSource43 = readFileSync('index.html', 'utf8')
  assert(/#notice\{[^}]*overflow-wrap:anywhere/.test(indexSource43),
    'C38 notice không tràn token hash dài')
  assert(/#route-guidance\{[^}]*overflow-wrap:anywhere/
    .test(indexSource43),
    'C38 route guidance không tràn chữ dài')
  assert(indexSource43.includes('shortPart(parts[0])')
    && indexSource43.includes('w.length > 80'),
    'C38 cảnh báo hash cắt token dài')

  // REOPEN C18/C19/C20/C25/C26 ca đặt tên (final-D sample).
  assert.equal(slot43(
    'A student who misses a [nội dung] can see the cost.',
    'A student who misses a deadline can see the cost.').labelVi,
    'danh từ đầu cụm tân ngữ',
    'REOPEN C18 deadline là tân ngữ của misses, không phải chủ ngữ')
  assert.equal(slot43(
    'A town relying on their [nội dung] can grow.',
    'A town relying on their contribution can grow.').labelVi,
    'danh từ đầu cụm sau từ sở hữu',
    'REOPEN C18 contribution sau their, không phải sau giới từ')
  assert.equal(slot43(
    'Regular access to both sporting and social [nội dung] gives pupils choice.',
    'Regular access to both sporting and social space gives pupils choice.')
    .labelVi, 'danh từ đầu cụm sau giới từ',
    'REOPEN C18 space là tân ngữ phối hợp của to')
  assert.equal(slot43(
    'Small differences in tone or [nội dung] can correct the record.',
    'Small differences in tone or colour can correct the record.')
    .labelVi, 'danh từ đầu cụm sau giới từ',
    'REOPEN C18 colour là tân ngữ phối hợp của in')
  const fte44 = slot43(
    'Pupils remain in [cụm danh từ bổ nghĩa] until sixteen.',
    'Pupils remain in full-time education until sixteen.')
  assert.equal(fte44.labelVi, 'cụm danh từ sau giới từ',
    'REOPEN C19 full-time education là cả cụm bổ ngữ của in')
  assert.equal(fte44.chip, 'cụm danh từ sau giới từ',
    'REOPEN C20 chip full-time education khớp nhãn')
  assert(!slot43(
    'Removing that [nội dung] can help.',
    'Removing that upfront barrier can help.').chip,
    'REOPEN C20 that hạn định không chip cụm danh từ')
  assert(slot43(
    'Supporters argue that [nội dung] can help.',
    'Supporters argue that corporate sponsorship can help.').chip,
    'REOPEN C20 that liên từ vẫn chip cụm danh từ')
  const rather44 = asm43([
    ['c1', 'main_clause', 'Shoppers can focus on price'],
    ['c3', 'adjunct', 'rather than brand image,'],
    ['c2', 'adjunct', 'by filtering out irrelevant advertising.']],
    ['c2', 'c3'])
  reject43(rather44, ['c1', 'c2', 'c3'],
    'REOPEN C25 rather than cuối sau by-gerund dính sai')
  const howeverAs44 = asm43([
    ['c1', 'discourse_linker', 'However,'],
    ['c2', 'main_clause', 'the charge should cover all vehicles'],
    ['c3', 'adjunct', 'as cars remain a major source.']], ['c1'])
  reject43(howeverAs44, ['c2', 'c1', 'c3'],
    'REOPEN C25 however giữa trước as dính phạm vi')
  accept43(howeverAs44, ['c2', 'c3', 'c1'],
    'REOPEN C26 however cuối sau as lý do')
  accept43(howeverAs44, ['c1', 'c3', 'c2'],
    'REOPEN C26 however đầu trước as đưa lên đầu vẫn nhận')
  const ifMed44 = asm43([
    ['c1', 'main_clause', 'The learner can unpick the seam,'],
    ['c2', 'adjunct', 'check the measurements'],
    ['c3', 'adjunct', 'if one side is longer,'],
    ['c4', 'adjunct', 'and try again.']], ['c3'])
  accept43(ifMed44, ['c1', 'c2', 'c3', 'c4'],
    'REOPEN C26 if giữa hai cụm động từ phối hợp')
  const itArg44 = asm43([
    ['c1', 'main_clause', 'It is argued that'],
    ['c2', 'main_clause', 'children should learn a foreign language'],
    ['c3', 'adjunct', 'because it widens their horizons.']], ['c1'])
  accept43(itArg44, ['c2', 'c3', 'c1'],
    'REOPEN C26 it is argued that cuối câu')
  const copulaBecause44 = asm43([
    ['c1', 'main_clause', 'This'],
    ['c2', 'verb_phrase', 'is mainly'],
    ['c3', 'subordinate_clause',
      'because study requires independent learning,'],
    ['c4', 'main_clause', 'so schools should ease the transition.']],
    [])
  reject43(copulaBecause44, ['c3', 'c1', 'c2', 'c4'],
    'REOPEN C25 because bổ ngữ copula không đưa lên đầu')
  console.log('reopen named guards: ok')

  // REOPEN guard corpus: đếm mẫu lỗi còn lại phải bằng 0.
  const reopen44 = { possAfterPrep: 0, thatDetChip: 0,
    ratherMisattachAccepted: 0, howeverAsAccepted: 0,
    becauseCopulaFrontAccepted: 0,
    frames: 0, parts: 0 }
  for (const rec of Object.values(overlay.records)) {
    const frame = rec.frame
    if (frame?.pattern && frame.slots) {
      reopen44.frames++
      const lits = frame.pattern.split(/\[[^\]]*\]/)
      const chips = slotChipTexts(frame)
      frame.slots.forEach((slot, si) => {
        const before = (lits[si] || '').trim()
        if (/\b(my|your|his|her|its|our|their)$/i.test(before)
            && slot.labelVi
              === 'danh từ đầu cụm sau giới từ') {
          reopen44.possAfterPrep++
        }
        if (/\bthat$/i.test(before)
            && /cụm danh từ/.test(chips[si] || '')
            && (/\b(where|so)\s+that$/i.test(before)
              || /\b(removing|making|facing|taking|using|keeping|avoiding|reducing|improving|increasing|lowering|raising|changing|closing|opening|building|creating|giving|providing|offering|showing|leaving|bringing|putting|setting|getting|having)\s+that$/i
                .test(before))) {
          reopen44.thatDetChip++
        }
      })
    }
    const parts44 = Array.isArray(rec.assembly)
      ? rec.assembly : [rec.assembly]
    for (const part of parts44) {
      if (!part?.chunks) continue
      reopen44.parts++
      const ids = part.chunks.map(c => c.id)
      const movableIds = new Set((part.movable || [])
        .flatMap(g => g.ids || []))
      const ratherIdx = part.chunks.findIndex(c =>
        /^rather than\b/i.test(c.text.trim()))
      if (ratherIdx >= 0 && ratherIdx < part.chunks.length - 1) {
        const order = ids.filter((_, i) => i !== ratherIdx)
        order.push(ids[ratherIdx])
        const prev = part.chunks.find(c =>
          c.id === order[order.length - 2])
        if (prev && movableIds.has(prev.id)
            && !/^(for example|on balance|however|admittedly|overall|in conclusion|therefore|moreover|furthermore|by contrast|nevertheless|meanwhile|instead|in fact|indeed|clearly|similarly|conversely|alternatively|specifically|particularly|especially|notably|importantly|in short|in summary|in other words|for instance|as a result|in particular|in general|generally|typically|on the other hand)/i
              .test(prev.text.trim())
            && checkAssemblyOrder(part, order).ok) {
          reopen44.ratherMisattachAccepted++
        }
      }
      const howeverIdx = part.chunks.findIndex(c =>
        /^however\b/i.test(c.text.trim()))
      const asIdx = part.chunks.findIndex(c =>
        /^as\s+[a-z]/i.test(c.text.trim()))
      if (howeverIdx >= 0 && asIdx > 0) {
        const order = ids.filter((_, i) => i !== howeverIdx)
        const asPos = order.indexOf(ids[asIdx])
        order.splice(asPos, 0, ids[howeverIdx])
        if (JSON.stringify(order) !== JSON.stringify(ids)
            && checkAssemblyOrder(part, order).ok) {
          reopen44.howeverAsAccepted++
        }
      }
      const becauseIdx = part.chunks.findIndex((c, ci) =>
        /^(because|since)\b/i.test(c.text.trim())
        && /\b(is|are|was|were)\s+(mainly|partly|largely|primarily|mostly|simply)?\s*$/i
          .test(part.chunks.slice(0, ci)
            .map(x => x.text).join(' ').trim()))
      if (becauseIdx > 0) {
        const order = [ids[becauseIdx],
          ...ids.filter((_, i) => i !== becauseIdx)]
        if (checkAssemblyOrder(part, order).ok) {
          reopen44.becauseCopulaFrontAccepted++
        }
      }
    }
  }
  if (reopen44.possAfterPrep !== 0 || reopen44.thatDetChip !== 0
      || reopen44.ratherMisattachAccepted !== 0
      || reopen44.howeverAsAccepted !== 0
      || reopen44.becauseCopulaFrontAccepted !== 0
      || reopen44.frames === 0 || reopen44.parts === 0) {
    fail(`reopen guards ${JSON.stringify(reopen44)}`)
  }
  console.log('reopen corpus guards:', reopen44)

  // REOPEN2 C18/C19 ca đặt tên (confirm-D): nhãn constituent.
  assert.equal(slot43(
    'Social media and [cụm danh từ bổ nghĩa] often amplify trends.',
    'Social media and fan culture often amplify trends.').labelVi,
    'cụm danh từ chủ ngữ', 'REOPEN2 fan culture là vế chủ ngữ phối hợp')
  assert.equal(slot43(
    'Students find a [danh từ đầu cụm tân ngữ] boring.',
    'Students find a textbook chapter boring.').labelVi,
    'cụm danh từ tân ngữ', 'REOPEN2 textbook chapter bổ nghĩa + đầu cụm')
  assert.equal(slot43(
    'They set aside funds to monitor the [danh từ đầu cụm sau giới từ].',
    'They set aside funds to monitor the water.').labelVi,
    'danh từ đầu cụm tân ngữ', 'REOPEN2 water là tân ngữ của monitor')
  assert.equal(slot43(
    'A pupil able to resist that [danh từ đầu cụm sau giới từ] may avoid harm.',
    'A pupil able to resist that pressure may avoid harm.').labelVi,
    'danh từ đầu cụm tân ngữ', 'REOPEN2 pressure là tân ngữ sau that hạn định')
  assert.equal(slot43(
    'Museums make a [danh từ bổ nghĩa] range of people visit.',
    'Museums make a wide range of people visit.').labelVi,
    'tính từ bổ nghĩa', 'REOPEN2 wide là tính từ')
  assert.equal(slot43(
    'Noticing that [từ chỉ số lượng bổ nghĩa] emphasises crop losses.',
    'Noticing that one emphasises crop losses.').labelVi,
    'đại từ làm chủ ngữ', 'REOPEN2 one là đại từ chủ ngữ')
  assert.equal(slot43(
    '[danh từ bổ nghĩa] employers often recruit graduates.',
    'Big employers often recruit graduates.').labelVi,
    'tính từ bổ nghĩa', 'REOPEN2 Big là tính từ')
  assert.equal(slot43(
    'Training can offer young [cụm danh từ bổ nghĩa] alternatives.',
    'Training can offer young people legitimate alternatives.').labelVi,
    'đầu cụm tân ngữ gián tiếp + tính từ bổ nghĩa',
    'REOPEN2 people legitimate bị cắt khỏi hai cụm khác nhau')

  // REOPEN2 C26/C25 ca đặt tên + C27 Or thường.
  accept43(asm43([
    ['c1', 'subject_np', 'Teachers'], ['c2', 'verb_phrase', 'may therefore see'],
    ['c3', 'complement', 'more impatience'],
    ['c4', 'subordinate_clause',
      'even when the programme itself contained nothing aggressive.']]),
    ['c4', 'c1', 'c2', 'c3'], 'REOPEN2 C26 even-when đưa lên đầu')
  accept43(asm43([
    ['c1', 'subject_np', 'Simple games'],
    ['c2', 'verb_phrase', 'can often be played'],
    ['c3', 'prepositional_phrase', 'with common objects or open space'],
    ['c4', 'adverbial', 'rather than specialised devices.']]),
    ['c4', 'c1', 'c2', 'c3'], 'REOPEN2 C26 rather-than NP đưa lên đầu')
  const whenSemi45 = asm43([
    ['c1', 'subject_np', 'Hosting an international sporting event'],
    ['c2', 'verb_phrase', 'can be'], ['c3', 'complement', 'beneficial'],
    ['c4', 'subordinate_clause',
      'when existing infrastructure, realistic budgets and long-term use plans limit the financial risk;'],
    ['c5', 'main_clause',
      'without those conditions, prestige alone does not justify the cost.']])
  // Integrator correction: fronting that when-clause drops the
  // semicolon and run-ons the second independent clause onto
  // the main clause (de75 hand-sample), so it is C25-rejected,
  // not a C26 natural order.
  reject43(whenSemi45, ['c4', 'c1', 'c2', 'c3', 'c5'],
    'REOPEN2 C25 when trước mệnh đề chấm phẩy đưa lên đầu làm mất chấm phẩy, dính mệnh đề độc lập thứ hai')
  reject43(whenSemi45, ['c1', 'c2', 'c3', 'c5', 'c4'],
    'REOPEN2 C25 when xuống cuối sau mệnh đề chấm phẩy dính sai mệnh đề')
  // REOPEN2 integrator C25 named (hand-sample blocking):
  // fragment after coordinated main, severed and-coordination.
  reject43(asm43([
    ['c1', 'subject_np', 'Major cities'], ['c2', 'verb_phrase', 'become'],
    ['c3', 'complement', 'overcrowded'],
    ['c4', 'subordinate_clause',
      'when they concentrate jobs and education'],
    ['c5', 'verb_phrase',
      'but cannot expand housing and services fast enough.']]),
    ['c1', 'c2', 'c3', 'c5', 'c4'],
    'REOPEN2 C25 when xuống cuối sau vế but đã kết thúc câu là fragment')
  reject43(asm43([
    ['c1', 'subject_np', 'I'], ['c2', 'verb_phrase', 'regard'],
    ['c3', 'complement', 'the trend as a negative development'],
    ['c4', 'subordinate_clause',
      'because fame makes poor behaviour seem acceptable to some young fans'],
    ['c5', 'verb_phrase',
      'and makes provocation look like a route to recognition,'],
    ['c6', 'concession_clause',
      "even though a star's talent or persistence can still inspire ambition."]]),
    ['c6', 'c4', 'c1', 'c2', 'c3', 'c5'],
    'REOPEN2 C25 because đưa lên đầu cắt phối hợp and makes khỏi mệnh đề because')
  assert.equal(assembleChunkText([
    'Because neither side has appointed the staff',
    'Or set aside the funds to monitor the water,',
    'two neighbouring countries might sign an agreement'],
    'x or y'),
    'Because neither side has appointed the staff or set aside the funds to monitor the water, two neighbouring countries might sign an agreement',
    'REOPEN2 C27 Or giữa câu hạ thường')

  // REOPEN2 guard corpus nhãn: sáu mẫu confirm-D phải bằng 0.
  const reopen45 = { subjectConjunctModifier: 0, modifierHeadHeadOnly: 0,
    determinerObjectAfterPrep: 0, adjectiveNounModifier: 0,
    pronounSubjectQuantifier: 0, severedModifierNp: 0,
    capitalOrAndMedial: 0, frames: 0, parts: 0 }
  const clearAdj45 = new Set(['big', 'wide', 'modest', 'freelance',
    'explicit', 'vague', 'outward', 'tactile', 'concrete', 'adverse',
    'upward', 'abstract', 'highest', 'proper', 'worldwide',
    'quickest', 'ill', 'faint', 'tougher', 'brisk', 'upfront'])
  for (const rec of Object.values(overlay.records)) {
    const frame = rec.frame
    const en45 = rec.corrected?.en || rec.en || ''
    if (frame?.pattern && frame.slots) {
      reopen45.frames++
      const lits45 = frame.pattern.split(/\[[^\]]*\]/)
      const actuals45 = alignedSlotTexts(frame.pattern, en45) || []
      frame.slots.forEach((slot, si) => {
        const actual = String(actuals45[si] || '').trim()
        const words = actual.toLowerCase().match(/[a-z][a-z'-]*/g) || []
        const before = (lits45[si] || '').trim().toLowerCase()
        const after = (lits45[si + 1] || '').trim().toLowerCase()
        const prec = (before.match(/[a-z][a-z'-]*$/) || [])[0] || ''
        const beforePrec = (before.replace(/\s*[a-z][a-z'-]*$/, '')
          .match(/[a-z][a-z'-]*$/) || [])[0] || ''
        const follow = (after.match(/^[a-z][a-z'-]*/) || [])[0] || ''
        if (slot.labelVi === 'cụm danh từ bổ nghĩa'
            && ['and', 'or'].includes(prec)
            && /^(often|always|usually|can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/
              .test(after)) reopen45.subjectConjunctModifier++
        if (/^danh từ đầu cụm/.test(slot.labelVi)
            && words.length >= 2) reopen45.modifierHeadHeadOnly++
        if (slot.labelVi === 'danh từ đầu cụm sau giới từ'
            && ['a', 'an', 'the', 'that', 'this', 'these', 'those']
              .includes(prec)
            && ['resist', 'monitor', 'impersonate', 'label',
              'prompt', 'absorb', 'acquire', 'retrieve', 'answer']
              .includes(beforePrec)) {
          reopen45.determinerObjectAfterPrep++
        }
        if (slot.labelVi === 'danh từ bổ nghĩa'
            && clearAdj45.has(words[0])) {
          reopen45.adjectiveNounModifier++
        }
        if (/từ chỉ số lượng bổ nghĩa/.test(slot.labelVi)
            && ['one', 'others'].includes(words[0])
            && /^(emphasises|emphasizes|shows|argues|claims|believes|thinks|is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/
              .test(after)) reopen45.pronounSubjectQuantifier++
        if (slot.labelVi === 'cụm danh từ bổ nghĩa'
            && words.length >= 2
            && ['legitimate', 'unsure', 'far'].includes(words[words.length - 1])) {
          reopen45.severedModifierNp++
        }
      })
    }
    const parts45 = Array.isArray(rec.assembly)
      ? rec.assembly : [rec.assembly]
    for (const part of parts45) {
      if (!part?.chunks) continue
      reopen45.parts++
      for (const group of part.movable || []) {
        (group.ids || []).forEach((id, gi) => {
          if (gi === 0) return
          const form = (group.variants || group.forms)?.[id]
          const initial = String(form?.initial || '')
          if (/^(Or|And)\b/.test(initial)) {
            const rendered = assembleChunkText(
              ['Because neither side has appointed the staff', initial],
              'x or y and z')
            if (/\s(Or|And)\b/.test(rendered)) {
              reopen45.capitalOrAndMedial++
            }
          }
        })
      }
    }
  }
  if (Object.entries(reopen45).some(([k, v]) =>
      !['frames', 'parts'].includes(k) && v !== 0)
      || reopen45.frames === 0 || reopen45.parts === 0) {
    fail(`reopen2 guards ${JSON.stringify(reopen45)}`)
  }
  console.log('reopen2 corpus guards:', reopen45)

  // REOPEN2 C32: bảy mutation che giấu (-1 + trùng/giả) phải bị
  // isUsableOverlay từ chối; overlay gốc vẫn dùng được.
  {
    const mutate45 = fn => {
      const ov = structuredClone(overlay)
      return fn(ov) ? isUsableOverlay(ov) : null
    }
    const inAssembly45 = (ov, fn) => {
      for (const r of Object.values(ov.records)) {
        const parts = Array.isArray(r.assembly)
          ? r.assembly : [r.assembly]
        for (const a of parts) if (a && fn(a)) return true
      }
      return false
    }
    const c32 = [
      mutate45(ov => inAssembly45(ov, a => {
        if ((a.precedence || []).length < 2) return false
        a.precedence.splice(0, 1)
        a.precedence.push([...a.precedence[0]]); return true })),
      mutate45(ov => inAssembly45(ov, a => {
        if ((a.movable || []).length < 2) return false
        a.movable.splice(0, 1)
        a.movable.push(structuredClone(a.movable[0])); return true })),
      mutate45(ov => inAssembly45(ov, a => {
        for (const g of a.movable || []) {
          const v = g.variants || g.forms
          for (const id of g.ids || []) {
            if (v?.[id]?.final) {
              delete v[id].final; v.__fake45__ = { final: 'fake' }
              return true
            }
          }
        }
        return false })),
      mutate45(ov => {
        for (const r of Object.values(ov.records)) {
          const c = r.corrected?.words
          if (Array.isArray(c) && c.length >= 2) {
            c.splice(0, 1); c.push(structuredClone(c[0])); return true
          }
        }
        return false }),
      mutate45(ov => {
        for (const s of Object.values(ov.stances || {})) {
          const a = s.paraphrase?.analysisVi
          if (Array.isArray(a) && a.length >= 2) {
            a.splice(0, 1); a.push(structuredClone(a[0])); return true
          }
        }
        for (const r of Object.values(ov.records)) {
          if (Array.isArray(r.analysis) && r.analysis.length >= 2) {
            r.analysis.splice(0, 1)
            r.analysis.push(structuredClone(r.analysis[0])); return true
          }
        }
        return false }),
      mutate45(ov => {
        for (const r of Object.values(ov.records)) {
          for (const c of (Array.isArray(r.cloze) ? r.cloze : r.cloze ? [r.cloze] : [])) {
            const a = c.answers || c.acceptedAnswers
            if (Array.isArray(a) && a.length >= 2) {
              a.splice(0, 1); a.push(a[0]); return true
            }
          }
        }
        return false }),
      mutate45(ov => {
        for (const r of Object.values(ov.records)) {
          const v = r.vocab || r.recordVocab || r.vocabulary
          if (Array.isArray(v) && v.length >= 2) {
            v.splice(0, 1); v.push(structuredClone(v[0])); return true
          }
        }
        return false }),
    ]
    if (!isUsableOverlay(overlay) || c32.some(v => v !== false)) {
      fail(`reopen2 C32 masking mutations: ${JSON.stringify(c32)}`)
    }
    console.log('reopen2 C32 masking mutations rejected:',
      c32.filter(v => v === false).length, '/', c32.length)
  }

  // REOPEN3 guards: C18/C19/C20 label/chip, C23 cloze frame,
  // C25/C27 semicolon medial, C26 movable named orders,
  // C32 năm mutation còn lại của F (seed3906).
  {
    const r3 = { labelBad: 0, clozeBadFrame: 0, clozeAnswers46: 0,
      semiChunks: 0, semiMedialBad: 0, namedOrdersBad: 0 }
    // Nhãn vai đặt tên D #13/#43/#52/#54/#60.
    const label46 = (pattern, en, index = 0) =>
      makeFrame(pattern, en).slots[index]?.labelVi
    const namedLabels46 = [
      [label46('forcing all students to study a foreign [nội dung] can be frustrating.',
        'forcing all students to study a foreign language can be frustrating.'),
        'danh từ đầu cụm tân ngữ'],
      [label46('who carefully compares costs and [nội dung] needs before launching a product.',
        'who carefully compares costs and customer needs before launching a product.'),
        'danh từ bổ nghĩa'],
      [label46('[nội dung] contend that funding work on Mars could do more [nội dung] elsewhere.',
        'Critics contend that funding work on Mars could do more good elsewhere.', 0),
        'danh từ đầu cụm chủ ngữ'],
      [label46('[nội dung] contend that funding work on Mars could do more [nội dung] elsewhere.',
        'Critics contend that funding work on Mars could do more good elsewhere.', 1),
        'danh từ đầu cụm tân ngữ'],
      [label46('students will no longer meet for in-person [nội dung] teaching.',
        'students will no longer meet for in-person classroom teaching.'),
        'danh từ bổ nghĩa'],
      [label46('children should stay at [nội dung] longer.',
        'children should stay at school longer.'),
        'danh từ đầu cụm sau giới từ'],
    ]
    for (const [got46, want46] of namedLabels46) {
      if (got46 !== want46) r3.labelBad++
    }
    // Pin số nhãn theo vai sau REOPEN3 (quét toàn corpus, đọc
    // tay 270 diff): trạng ngữ 322->174, chủ ngữ 2470->2396,
    // tân ngữ 2488->2529, bổ nghĩa 1510->1562, sau giới từ
    // 3096->3229, tính từ bổ ngữ 47->38, tính từ bổ nghĩa
    // 1818->1823.
    const labelCounts46 = {}
    for (const record46 of Object.values(overlay.records)) {
      for (const slot46 of record46.frame?.slots || []) {
        labelCounts46[slot46.labelVi] =
          (labelCounts46[slot46.labelVi] || 0) + 1
      }
      if (record46.cloze) {
        const answers46 = clozeAnswers(record46.cloze,
          record46.corrected?.en || '')
        r3.clozeAnswers46 += answers46.length
        for (const answer46 of answers46) {
          if (!clozeVariantFrameOk(record46.cloze, answer46,
              record46.corrected?.en || '')) r3.clozeBadFrame++
        }
      }
      const parts46 = Array.isArray(record46.assembly)
        ? record46.assembly : [record46.assembly]
      for (const part46 of parts46) {
        for (const group46 of part46?.movable || []) {
          for (const id46 of group46.ids || []) {
            const chunk46 = part46.chunks.find(c => c.id === id46)
            if (chunk46 && /[;:]\s*$/.test(chunk46.text.trim())) {
              r3.semiChunks++
              const medial46 = group46.variants?.[id46]?.medial || ''
              if (!medial46.trim().endsWith(
                  chunk46.text.trim().slice(-1))) {
                r3.semiMedialBad++
              }
            }
          }
        }
      }
    }
    // REOPEN8 recount: PP-head/object nhãn modifier/subject
    // derivation (32 slot diffs normalized-frame, đọc tay
    // toàn bộ): chủ ngữ 2438->2426, tân ngữ 2516->2526,
    // bổ nghĩa 1551->1549, sau giới từ 3225->3232,
    // tính từ bổ nghĩa 1813->1800, tính từ bổ ngữ 38->48.
    // FULLREAD integrator recount exact after C label
    // derivation + 61-record frame-override audit (106 slot
    // label diffs vs pre-audit derivation, stratified sample
    // hand-read; broad 570-diff version rejected for overreach).
    // CONFIRM9 C18 recount: 215 slot diffs hand-read (complement/
    // appositive/subject-object/PP/modifier), đồng vị label mới 3.
    // CONFIRM10 C18 recount: 136 slot diffs hand-read (đầu cụm
    // phối hợp bị nhãn bổ nghĩa: sau giới từ +63, tân ngữ +49,
    // chủ ngữ +24, bổ nghĩa -136; 37 ca shared-head giữ nguyên).
    // CONFIRM11 C18 recount: 14 slot diffs hand-read (đầu cụm PP
    // nhãn tân ngữ: tân ngữ đầu cụm -12, sau giới từ +12;
    // teacher time x2 cụm danh từ tân ngữ -> sau giới từ).
    // CONFIRM13 C18 recount: 73 slot diffs hand-read (nhãn vai
    // lệch mọi hình: chủ ngữ 3055->3071, tân ngữ 2709->2708,
    // bổ nghĩa 1477->1485, sau giới từ 3417->3398, tính từ bổ
    // nghĩa 1809->1807, tính từ bổ ngữ 70->69, bổ ngữ
    // 267->266; chips 2938->2934).
    // CONFIRM14 C18 recount: 46 slot diffs hand-read (bổ nghĩa
    // nhãn đầu cụm 44 + đầu cụm chủ ngữ nhãn bổ nghĩa 2: chủ
    // ngữ 3071->3068, tân ngữ 2708->2691, bổ nghĩa
    // 1485->1523, sau giới từ 3398->3376, tính từ bổ nghĩa
    // 1807->1811; chips 2934->2938).
    const expectedLabels46 = {
      'trạng ngữ': 190, 'danh từ đầu cụm chủ ngữ': 3070,
      'danh từ đầu cụm tân ngữ': 2694, 'danh từ bổ nghĩa': 1522,
      'danh từ đầu cụm sau giới từ': 3373,
      'tính từ bổ ngữ': 68, 'tính từ bổ nghĩa': 1809,
      'danh từ đầu cụm bổ ngữ': 266,
      'danh từ đầu cụm đồng vị': 3,
    }
    for (const [labelName46, count46]
        of Object.entries(expectedLabels46)) {
      if (labelCounts46[labelName46] !== count46) r3.labelBad++
    }
    // Trật tự đặt tên D #30/#34/#44/#49/#56 phải được nhận.
    const order46 = (key46, partIndex46, orderIds46) => {
      const record46 = overlay.records[key46]
      const parts46 = assemblySentenceParts(record46.assembly,
        record46.corrected.en)
      return checkAssemblyOrder(parts46[partIndex46].assembly,
        orderIds46).ok
    }
    const namedOrders46 = [
      order46('2025/de17/completely_disagree/body2/g7_n24_de17_completely_disagree_body2_primary_bridge/b2s1', 0, ['c4', 'c1', 'c2', 'c3', 'c5']),
      order46('2025/de17/completely_disagree/body2/g7_n24_de17_completely_disagree_body2_primary_bridge/b2s1', 0, ['c5', 'c1', 'c2', 'c3', 'c4']),
      order46('2025/de54/integrated/body2/primary/b2s5', 0, ['c1', 'c3', 'c4', 'c5', 'c2']),
      order46('2026/de106/largely_agree/conclusion/-/conclusion', 0, ['c1', 'c5', 'c2', 'c3', 'c4']),
      order46('2026/de106/largely_agree/conclusion/-/conclusion', 1, ['c3', 'c1', 'c2']),
      order46('2026/de106/largely_agree/conclusion/-/conclusion', 2, ['c4', 'c1', 'c2', 'c3']),
      order46('2025/de47/view_b_stronger/intro/-/intro1', 0, ['c4', 'c1', 'c2', 'c3']),
      order46('2026/de84/integrated/body2/primary/b2_six_p_result', 0, ['c1', 'c2', 'c3', 'c4', 'c5', 'c6']),
      // REOPEN7 C25/C26 (confirmation6 D #28/#40/#53): where
      // quan hệ không đưa lên đầu; even-when/when tách nhóm
      // đưa lên đầu từng adjunct; rather-than đưa lên đầu khi
      // while ở cuối; whereas/while tách nhóm tương tự.
      !order46('2026/de153/view_b_stronger/conclusion/-/conclusion', 0, ['c5', 'c1', 'c2', 'c3', 'c4']),
      order46('2026/de153/view_b_stronger/conclusion/-/conclusion', 0, ['c1', 'c2', 'c3', 'c4', 'c5']),
      order46('2025/de63/view_b_stronger/body2/primary/b2s4', 0, ['c5', 'c1', 'c2', 'c3', 'c4']),
      order46('2025/de63/view_b_stronger/body2/primary/b2s4', 0, ['c4', 'c1', 'c2', 'c3', 'c5']),
      order46('2025/de71/completely_agree/conclusion/-/conclusion', 0, ['c4', 'c1', 'c2', 'c3', 'c5']),
      order46('2025/de26/default/body2/primary/b2s4', 0, ['c4', 'c1', 'c2', 'c3', 'c5']),
      order46('2025/de73/largely_agree/body1/primary/b1s5', 0, ['c4', 'c1', 'c2', 'c3']),
      order46('2026/de29/view_a_stronger/body1/primary/b1_six_p_branch', 0, ['c4', 'c1', 'c2', 'c3']),
      order46('2026/de29/view_a_stronger/body1/primary/b1_six_p_branch', 0, ['c3', 'c1', 'c2', 'c4']),
      order46('2025/de45/integrated/intro/-/intro2', 0, ['c4', 'c1', 'c2', 'c3', 'c5', 'c6']),
      order46('2025/de41/view_a_stronger/conclusion/-/conclusion', 0, ['c5', 'c1', 'c2', 'c3', 'c4']),
      !order46('2025/de14/default/intro/-/intro1', 0, ['c3', 'c1', 'c2']),
      !order46('2026/de52/default/body1/primary/b1_six_p_detail', 0, ['c4', 'c1', 'c2', 'c3']),
    ]
    r3.namedOrdersBad = namedOrders46.filter(ok46 => !ok46).length
    // Integrator hand-sample C27: dấu chấm của mảnh chính trước
    // từ nối medial/adjunct final phải thành dấu phẩy khi ghép.
    if (assembleChunkText(['A broadcaster', 'could also cover',
          'the reopening of local schools and homes.',
          'for example,', 'after reporting a destructive storm'],
          'x.')
        !== 'A broadcaster could also cover the reopening of '
          + 'local schools and homes, for example, after '
          + 'reporting a destructive storm.'
        || assembleChunkText(['Parents can devote more '
          + 'resources, attention, and patience to their '
          + 'children.', 'by waiting until they are more '
          + 'established.'], 'x.')
        !== 'Parents can devote more resources, attention, and '
          + 'patience to their children, by waiting until they '
          + 'are more established.') r3.namedOrdersBad++
    if (r3.labelBad !== 0 || r3.clozeBadFrame !== 0
        || r3.clozeAnswers46 !== 9420 // FULLREAD recount exact 9421->9420 || r3.semiChunks !== 32 // REOPEN6 recount: although split +1 (de42) and flag adjunct split +1 semicolon movable chunk, medial keeps ; (semiMedialBad 0)
        || r3.semiMedialBad !== 0 || r3.namedOrdersBad !== 0) {
      fail(`reopen3 guards ${JSON.stringify(r3)}`)
    }
    console.log('reopen3 corpus guards:', r3)
  }
  // FULLFIX-E C32/C18 (confirm8-F I15/I16): nhãn slot lưu trữ
  // phải khớp nhãn derivation makeFrame(pattern, en) suy ra —
  // đổi nhãn thành dup của slot khác / hoán đổi hai nhãn (kèm
  // pattern) từng qua được vì contract chỉ đối chiếu
  // pattern<->labelVi, không đối chiếu vai. Ngoại lệ duy nhất:
  // FULLREAD recount: 61 mismatch ở tích hợp A+B+C+D đã audit
  // tay từng record, sửa derivation lớp hẹp + 20 nhãn lưu trữ;
  // còn đúng 6 record override (de35 one x3, de114 perfect
  // society/what evidence, de66-2025 opposing view: CONFIRM13
  // C18 derivation sửa động từ chính -> đầu cụm tân ngữ, nhãn
  // lưu trữ còn động từ chính) — tập khoá phải khớp đúng 6
  // khoá này; sửa derivation/nội dung
  // làm tập lệch thì cập nhật allowlist tường minh khi recount,
  // không nới thành ngưỡng đếm. Guard đặt ở check.js thay vì
  // isUsableOverlay vì makeFrame toàn corpus tốn ~11s, không
  // đưa vào đường tải học viên (isUsableOverlay ~1,9s).
  {
    const FRAME_LABEL_OVERRIDE_E = new Set([
      '2025/de66/view_a_stronger/body1/primary/b1s1',
      '2026/de35/integrated/body1/primary/b1_six_p_detail',
      '2026/de35/view_a_stronger/body2/primary/b2_six_p_detail',
      '2026/de35/view_b_stronger/body1/primary/b1_six_p_detail',
      '2026/de114/default/intro/-/intro1',
      '2026/de114/default/body2/primary/b2_six_p_detail',
    ])
    const mismatchE = []
    for (const [keyE, recordE] of Object.entries(overlay.records)) {
      const derivedE = makeFrame(recordE.frame.pattern,
        recordE.corrected.en).slots.map(slotE => slotE.labelVi)
      const storedE = recordE.frame.slots.map(slotE => slotE.labelVi)
      if (JSON.stringify(derivedE) !== JSON.stringify(storedE)) {
        mismatchE.push(keyE)
      }
    }
    if (mismatchE.length !== FRAME_LABEL_OVERRIDE_E.size
        || !mismatchE.every(keyE =>
          FRAME_LABEL_OVERRIDE_E.has(keyE))) {
      fail(`fullfix-E frame label derived mismatch: ${
        JSON.stringify(mismatchE)}`)
    }
    console.log('fullfix-E frame label overrides:', mismatchE.length)
  }


  // REOPEN3 C32: năm mutation F còn lại (-1 + trùng/đảo cặp,
  // pin đếm không đổi) phải bị isUsableOverlay từ chối.
  {
    const mutate46 = fn => {
      const ov = structuredClone(overlay)
      return fn(ov) ? isUsableOverlay(ov) : null
    }
    const dup46 = list46 => {
      list46.splice(0, 1)
      list46.push(structuredClone(list46[0]))
      return true
    }
    const c32r3 = [
      // topic vocab 12/đề: xoá 1 + dup 1 term.
      mutate46(ov => dup46(Object.values(ov.topics)[0].vocab)),
      // guided vocab: xoá 1 + dup 1 term.
      mutate46(ov => {
        const guided46 = Object.entries(ov.stances)
          .find(([key46]) => /\/guided-(positive|negative)$/
            .test(key46))?.[1]
        return guided46 ? dup46(guided46.vocab) : false
      }),
      // chain 4 bước/stance: xoá 1 + dup 1 bước.
      mutate46(ov => dup46(
        Object.values(ov.stances)[0].argumentChain)),
      // paraphrase alternatives 2/đề: xoá 1 + dup 1 bản ở mọi
      // lập trường của đề (như mutation F).
      mutate46(ov => {
        const topicKey46 = Object.keys(ov.stances)[0]
          .split('/').slice(0, 2).join('/')
        let done46 = false
        for (const [key46, stance46]
            of Object.entries(ov.stances)) {
          if (key46.split('/').slice(0, 2).join('/')
              === topicKey46) {
            done46 = dup46(stance46.paraphrase.alternatives)
              || done46
          }
        }
        return done46
      }),
      // precedence cycle: xoá 1 cặp + thêm cặp đảo của cặp
      // còn lại ([x>y]+[y>x]), pin cặp không đổi.
      mutate46(ov => {
        for (const record46 of Object.values(ov.records)) {
          const parts46 = Array.isArray(record46.assembly)
            ? record46.assembly : [record46.assembly]
          for (const part46 of parts46) {
            if ((part46.precedence || []).length >= 2) {
              part46.precedence.splice(0, 1)
              const pair46 = part46.precedence[0]
              part46.precedence.push([pair46[1], pair46[0]])
              return true
            }
          }
        }
        return false
      }),
    ]
    if (!isUsableOverlay(overlay)
        || c32r3.some(v => v !== false)) {
      fail(`reopen3 C32 mutations: ${JSON.stringify(c32r3)}`)
    }
    console.log('reopen3 C32 mutations rejected:',
      c32r3.filter(v => v === false).length, '/', c32r3.length)
  }

  // REOPEN4 guards: C18/C19/C20/C21 label/chip, C25 rather
  // qua that, C26 because+and, C27 capitalised subordinator,
  // C32 uniqueness chuẩn hoá + key-set topic/stance.
  {
    const r4 = { namedBad: 0, chipBad: 0, particleBad: 0,
      whBad: 0, partialChipBad: 0, chips: 0, orderBad: 0,
      renderBad: 0 }
    const named47 = [
      ['2026/de86/view_b_stronger/intro/-/intro1', 0,
        'danh từ bổ nghĩa', null],
      ['2026/de114/default/body2/primary/b2_six_p_detail', 0,
        'wh- + cụm danh từ tân ngữ (to V nằm ngoài ô)', null],
      ['2026/de4/largely_disagree/body1/primary/b1s2', 1,
        'động từ chính + danh từ bổ nghĩa '
          + '(đầu cụm tân ngữ nằm ngoài ô)', null],
      ['2026/de97/largely_disagree/body2/primary/b2_six_p_branch',
        2, 'danh từ đầu cụm tân ngữ', null],
    ]
    for (const [key47, index47, label47, chip47] of named47) {
      const record47 = overlay.records[key47]
      if (record47?.frame?.slots?.[index47]?.labelVi !== label47
          || slotChipTexts(record47.frame)[index47] !== chip47) {
        r4.namedBad++
      }
    }
    for (const record47 of Object.values(overlay.records)) {
      const chips47 = slotChipTexts(record47.frame)
      const segments47 = String(record47.frame?.pattern || '')
        .split(/\[[^\]]+\]/)
      ;(record47.frame?.slots || []).forEach((slot47, i47) => {
        if (chips47[i47]) r4.chips++
        if (chips47[i47]
            && /(nằm ngoài ô|chưa trọn)/.test(slot47.labelVi)) {
          r4.partialChipBad++
        }
        if (chips47[i47] && /wh-/.test(chips47[i47])
            && /^\s*to\s+[a-z]/.test(segments47[i47 + 1] || '')) {
          r4.whBad++
        }
        if (slot47.labelVi
              === 'danh từ đầu cụm sau giới từ'
            && /\b(hand|take|taking|give|set|carry|bring|point|pick)\s+(over|up|out|about|aside)\s*$/i
              .test(segments47[i47] || '')) {
          r4.particleBad++
        }
      })
    }
    if (r4.chips !== 2935) r4.chipBad++ // CONFIRM14 C18 recount exact: 2934->2938 (46 label diffs, chip-eligible roles recount; CONFIRM13 was 2938->2934)
    const order47 = (key47, orderIds47) => {
      const record47 = overlay.records[key47]
      const part47 = assemblySentenceParts(record47.assembly,
        record47.corrected.en)[0].assembly
      return checkAssemblyOrder(part47, orderIds47).ok
    }
    const orders47 = [
      // C25: rather-than trong that-clause không lên đầu;
      // rather-than sau mệnh đề quan hệ that vẫn lên đầu.
      order47('2026/de28/largely_disagree/conclusion/-/conclusion',
        ['c4', 'c1', 'c2', 'c3']) === false,
      order47('2025/de35/largely_agree/body1/primary/b1s3',
        ['c5', 'c1', 'c2', 'c3', 'c4']) === true,
      // C26: because trước vế and độc lập lên đầu được nhận
      // (de110 đặt tên + de1 conclusion overall chen giữa);
      // because lồng that quy chiếu chưa đóng vẫn bị từ chối.
      order47('2026/de110/default/conclusion/-/conclusion',
        ['c4', 'c1', 'c2', 'c3', 'c5']) === true,
      order47('2026/de1/guided-positive/conclusion/-/conclusion',
        ['c4', 'c1', 'c2', 'c3', 'c5', 'c6']) === true,
      order47('2026/de75/view_a_stronger/body1/primary/b1s1',
        ['c4', 'c1', 'c2', 'c3', 'c5', 'c6']) === false,
    ]
    r4.orderBad = orders47.filter(ok47 => !ok47).length
    // C27: Where hoa giữa câu hạ thường + dấu phẩy; câu hỏi
    // gián tiếp sau decide chỉ hạ thường, không thêm phẩy.
    if (assembleChunkText([
          'While appearance may influence first impressions '
            + 'in industries',
          'Where image is commercially valuable,',
          'wealth can buy education and networks.'], 'x.')
        !== 'While appearance may influence first impressions '
          + 'in industries, where image is commercially '
          + 'valuable, wealth can buy education and networks.'
        || assembleChunkText([
          'While local officers can use that evidence to decide',
          'Where inspections are needed,',
          'shared monitoring systems reduce costs.'], 'x.')
        !== 'While local officers can use that evidence to '
          + 'decide where inspections are needed, shared '
          + 'monitoring systems reduce costs.') {
      r4.renderBad++
    }
    if (Object.values(r4).some((v47, i47) =>
        i47 !== 5 && v47 !== 0)) {
      fail(`reopen4 guards ${JSON.stringify(r4)}`)
    }
    console.log('reopen4 corpus guards:', r4)

    const mutate47 = fn47 => {
      const ov47 = structuredClone(overlay)
      return fn47(ov47) ? isUsableOverlay(ov47) : null
    }
    const disguise47 = (text47, kind47) => kind47 === 'space'
      ? String(text47).replace(/ /, '  ')
      : kind47 === 'zero'
        ? `${String(text47).slice(0, 2)}\u200B`
          + String(text47).slice(2)
        : String(text47).normalize('NFD')
    const dupDisguised47 = (list47, kind47, field47) => {
      if (!Array.isArray(list47) || list47.length < 2) {
        return false
      }
      list47.splice(0, 1)
      const copy47 = structuredClone(list47[0])
      if (field47) {
        copy47[field47] = disguise47(copy47[field47], kind47)
      } else if (typeof copy47 === 'string') {
        list47.push(disguise47(copy47, kind47)); return true
      }
      list47.push(copy47); return true
    }
    const c32r4 = [
      // double-space: topic vocab, analysis, chain, cue.
      mutate47(ov47 => dupDisguised47(
        Object.values(ov47.topics)[0].vocab, 'space', 'term')),
      mutate47(ov47 => dupDisguised47(
        Object.values(ov47.stances)[0]
          .paraphrase.analysisVi, 'space')),
      mutate47(ov47 => dupDisguised47(
        Object.values(ov47.stances)[0].argumentChain,
        'space')),
      mutate47(ov47 => {
        for (const record47 of Object.values(ov47.records)) {
          if (record47.corrected?.words?.length >= 2
              && record47.corrected.words.some(w47 =>
                w47.includes(' '))) {
            const words47 = record47.corrected.words
            const multi47 = words47.find(w47 =>
              w47.includes(' '))
            words47.splice(words47.indexOf(multi47), 1)
            words47.push(disguise47(multi47, 'space'))
            return true
          }
        }
        return false
      }),
      // zero-width: guided vocab, pitfalls, cloze answers.
      mutate47(ov47 => {
        const guided47 = Object.entries(ov47.stances)
          .find(([key47]) => /\/guided-(positive|negative)$/
            .test(key47))?.[1]
        return guided47
          ? dupDisguised47(guided47.vocab, 'zero', 'term')
          : false
      }),
      mutate47(ov47 => dupDisguised47(
        Object.values(ov47.stances)[0]
          .paraphrase.pitfallsVi, 'zero')),
      mutate47(ov47 => {
        for (const record47 of Object.values(ov47.records)) {
          if (record47.cloze?.answers?.length >= 2) {
            return dupDisguised47(
              record47.cloze.answers, 'zero')
          }
        }
        return false
      }),
      // NFD vi + double-space en: paraphrase mọi stance của đề.
      mutate47(ov47 => {
        const topicKey47 = Object.keys(ov47.stances)[0]
          .split('/').slice(0, 2).join('/')
        let done47 = false
        for (const [key47, stance47]
            of Object.entries(ov47.stances)) {
          if (key47.split('/').slice(0, 2).join('/')
              !== topicKey47) continue
          const alternatives47 =
            stance47.paraphrase.alternatives
          alternatives47.splice(0, 1)
          const copy47 = structuredClone(alternatives47[0])
          copy47.en = disguise47(copy47.en, 'space')
          copy47.vi = disguise47(copy47.vi, 'nfd')
          alternatives47.push(copy47); done47 = true
        }
        return done47
      }),
      // Record vocab key lemma|span: vi giả + pos hoa vẫn trùng.
      mutate47(ov47 => {
        for (const record47 of Object.values(ov47.records)) {
          if (record47.vocab?.length >= 2) {
            const copy47 = structuredClone(record47.vocab[0])
            copy47.vi = 'nghĩa giả '
            copy47.pos = String(copy47.pos).toUpperCase()
            record47.vocab.splice(1, 1, copy47); return true
          }
        }
        return false
      }),
      // Topic copy sang khoá giả + xoá topic khác; copy đè
      // topic khác (toàn-object trùng).
      mutate47(ov47 => {
        const keys47 = Object.keys(ov47.topics)
        ov47.topics['2099/de999'] =
          structuredClone(ov47.topics[keys47[0]])
        delete ov47.topics[keys47[1]]; return true
      }),
      mutate47(ov47 => {
        const keys47 = Object.keys(ov47.topics)
        ov47.topics[keys47[1]] =
          structuredClone(ov47.topics[keys47[0]]); return true
      }),
      // Stance copy sang topic giả + xoá stance khác; copy đè
      // stance khác (toàn-object trùng).
      mutate47(ov47 => {
        const keys47 = Object.keys(ov47.stances)
        ov47.stances['2099/de999/default'] =
          structuredClone(ov47.stances[keys47[0]])
        delete ov47.stances[keys47[1]]; return true
      }),
      mutate47(ov47 => {
        const keys47 = Object.keys(ov47.stances)
        ov47.stances[keys47[1]] =
          structuredClone(ov47.stances[keys47[0]]); return true
      }),
    ]
    if (!isUsableOverlay(overlay)
        || c32r4.some(v47 => v47 !== false)) {
      fail(`reopen4 C32 mutations: ${JSON.stringify(c32r4)}`)
    }
    console.log('reopen4 C32 mutations rejected:',
      c32r4.filter(v47 => v47 === false).length, '/',
      c32r4.length)
  }

  // REOPEN5 guards C32: (1) uniqueness chuẩn hoá nuốt mọi
  // invisible/format/variation-selector/fullwidth/space-trước-
  // dấu-câu; (2) stance key-set exact 630 suy từ banks
  // (289+339+2 guided) + record key-set exact 8294 theo cấu
  // trúc banks/handwriting, cả hai khớp digest pin runtime;
  // (3) equivalent pin exact 0, nhóm giả không nới precedence.
  {
    const stanceKeys48 = [
      ...Object.entries(banks).flatMap(([year, data]) =>
        Object.entries(data).flatMap(([id, t]) =>
          Object.keys(t.stances).map(stanceId =>
            `${year}/${id}/${stanceId}`))),
      '2026/de1/guided-positive', '2026/de1/guided-negative',
    ]
    const recordKeys48 = Object.keys(overlay.records)
    let keyBad48 = 0
    if (stanceKeys48.length !== 630
        || new Set(stanceKeys48).size !== 630
        || stanceKeys48.some(key48 => !overlay.stances[key48])
        || overlayKeySetDigest(stanceKeys48)
          !== EXPECTED_OVERLAY_STANCE_KEY_DIGEST
        || overlayKeySetDigest(Object.keys(overlay.stances))
          !== EXPECTED_OVERLAY_STANCE_KEY_DIGEST
        || recordKeys48.length !== 8294
        || overlayKeySetDigest(recordKeys48)
          !== EXPECTED_OVERLAY_RECORD_KEY_DIGEST) keyBad48++
    // Record key theo banks: intro/conclusion đúng slot của
    // bank, mỗi body đúng một route và slot-set khớp route đó
    // trong bank; guided khớp handwriting. Route được chọn là
    // dữ kiện biên tập, digest pin chốt exact route đó.
    const rowsByStance48 = new Map()
    for (const key48 of recordKeys48) {
      const parts48 = key48.split('/')
      const stanceKey48 = parts48.slice(0, 3).join('/')
      if (!rowsByStance48.has(stanceKey48)) {
        rowsByStance48.set(stanceKey48, [])
      }
      rowsByStance48.get(stanceKey48).push(parts48)
    }
    if (rowsByStance48.size !== 630) keyBad48++
    for (const stanceKey48 of stanceKeys48) {
      const rows48 = rowsByStance48.get(stanceKey48)
      if (!rows48) { keyBad48++; continue }
      const [year48, id48, stanceId48] = stanceKey48.split('/')
      const slots48 = section48 => rows48
        .filter(p48 => p48[3] === section48)
        .map(p48 => p48[5]).sort().join(',')
      const guided48 = /^guided-(positive|negative)$/
        .exec(stanceId48)
      if (guided48) {
        const expected48 = {}
        for (const [slot48, r48]
            of Object.entries(handwriting[guided48[1]])) {
          (expected48[r48.section] ||= []).push(slot48)
        }
        for (const section48 of Object.keys(expected48)) {
          if (slots48(section48)
              !== expected48[section48].sort().join(',')) {
            keyBad48++
          }
        }
        continue
      }
      const bankStance48 = banks[year48][id48].stances[stanceId48]
      if (slots48('intro')
            !== Object.keys(bankStance48.intro).sort().join(',')
          || slots48('conclusion') !== Object.keys(
            bankStance48.conclusion).sort().join(',')) {
        keyBad48++
      }
      for (const section48 of ['body1', 'body2']) {
        const routes48 = [...new Set(rows48
          .filter(p48 => p48[3] === section48)
          .map(p48 => p48[4]))]
        if (routes48.length !== 1
            || !bankStance48[section48][routes48[0]]
            || slots48(section48) !== Object.keys(
              bankStance48[section48][routes48[0]])
              .sort().join(',')) keyBad48++
      }
    }
    let equivalentGroups48 = 0, assemblyParts48 = 0
    for (const record48 of Object.values(overlay.records)) {
      const parts48 = Array.isArray(record48.assembly)
        ? record48.assembly : [record48.assembly]
      assemblyParts48 += parts48.length
      for (const part48 of parts48) {
        equivalentGroups48 += part48.equivalent?.length || 0
      }
    }
    if (equivalentGroups48
        !== EXPECTED_OVERLAY_EQUIVALENT_GROUPS) keyBad48++
    if (keyBad48) fail(`reopen5 C32 key-set guards: ${keyBad48}`)
    console.log('reopen5 C32 key-sets:', {
      stances: stanceKeys48.length, records: recordKeys48.length,
      equivalentGroups: equivalentGroups48,
      assemblyParts: assemblyParts48 })

    const mutate48 = fn48 => {
      const ov48 = structuredClone(overlay)
      return fn48(ov48) ? isUsableOverlay(ov48) : null
    }
    const insert48 = ch48 => text48 =>
      `${String(text48).slice(0, 2)}${ch48}`
      + String(text48).slice(2)
    const append48 = ch48 => text48 => `${text48}${ch48}`
    const fullwidth48 = text48 => String(text48)
      .replace(/[!-~]/g, c48 =>
        String.fromCharCode(c48.charCodeAt(0) + 0xFEE0))
      .replace(/ /g, '\u3000')
    const spacePunct48 = text48 =>
      String(text48).replace(/([.,;:!?])/, ' $1')
    const dup48 = (list48, transform48, field48) => {
      if (!Array.isArray(list48) || list48.length < 2) {
        return false
      }
      list48.splice(0, 1)
      const copy48 = structuredClone(list48[0])
      if (field48) {
        copy48[field48] = transform48(copy48[field48])
      } else if (typeof copy48 === 'string') {
        list48.push(transform48(copy48)); return true
      }
      list48.push(copy48); return true
    }
    const firstPart48 = ov48 => {
      const record48 = Object.values(ov48.records)[0]
      return Array.isArray(record48.assembly)
        ? record48.assembly[0] : record48.assembly
    }
    const c32r5 = [
      // Fullwidth fold: topic vocab term.
      mutate48(ov48 => dup48(
        Object.values(ov48.topics)[0].vocab,
        fullwidth48, 'term')),
      // U+2060 word joiner: analysis; U+00AD soft hyphen:
      // chain (append để giữ tiền tố đoạn); U+180E: pitfalls.
      mutate48(ov48 => dup48(
        Object.values(ov48.stances)[0]
          .paraphrase.analysisVi, insert48('\u2060'))),
      mutate48(ov48 => dup48(
        Object.values(ov48.stances)[0].argumentChain,
        append48('\u00AD'))),
      mutate48(ov48 => dup48(
        Object.values(ov48.stances)[0]
          .paraphrase.pitfallsVi, insert48('\u180E'))),
      // Variation selector supplement U+E0101: guided vocab;
      // U+FE0F: cloze answers (normalizeAnswer cùng chuẩn hoá).
      mutate48(ov48 => {
        const guided48 = Object.entries(ov48.stances)
          .find(([key48]) => /\/guided-(positive|negative)$/
            .test(key48))?.[1]
        return guided48
          ? dup48(guided48.vocab, append48('\u{E0101}'), 'term')
          : false
      }),
      mutate48(ov48 => {
        for (const record48 of Object.values(ov48.records)) {
          if (record48.cloze?.answers?.length >= 2) {
            return dup48(record48.cloze.answers,
              append48('\uFE0F'))
          }
        }
        return false
      }),
      // Space trước dấu câu (en) + U+2060 (vi): paraphrase.
      mutate48(ov48 => {
        const alternatives48 = Object.values(ov48.stances)[0]
          .paraphrase.alternatives
        alternatives48.splice(0, 1)
        const copy48 = structuredClone(alternatives48[0])
        copy48.en = spacePunct48(copy48.en)
        copy48.vi = insert48('\u2060')(copy48.vi)
        alternatives48.push(copy48); return true
      }),
      // U+180E: cue words; U+2060: record vocab lemma|span.
      mutate48(ov48 => {
        for (const record48 of Object.values(ov48.records)) {
          const words48 = record48.corrected?.words
          if (words48?.length >= 2) {
            words48.splice(1, 1, `${words48[0]}\u180E`)
            return true
          }
        }
        return false
      }),
      mutate48(ov48 => {
        for (const record48 of Object.values(ov48.records)) {
          if (record48.vocab?.length >= 2) {
            const copy48 = structuredClone(record48.vocab[0])
            copy48.lemma = `${copy48.lemma}\u2060`
            record48.vocab.splice(1, 1, copy48); return true
          }
        }
        return false
      }),
      // Toàn-object trùng trá hình: topic fullwidth
      // taskNoteVi, stance U+00AD trong analysis.
      mutate48(ov48 => {
        const keys48 = Object.keys(ov48.topics)
        const copy48 = structuredClone(ov48.topics[keys48[0]])
        copy48.taskNoteVi = fullwidth48(copy48.taskNoteVi)
        ov48.topics[keys48[1]] = copy48; return true
      }),
      mutate48(ov48 => {
        const keys48 = Object.keys(ov48.stances)
          .filter(key48 => !key48.includes('guided'))
        const copy48 = structuredClone(ov48.stances[keys48[0]])
        copy48.paraphrase.analysisVi[0] += '\u00AD'
        ov48.stances[keys48[1]] = copy48; return true
      }),
      // Key-set exact: stance/record đổi sang khoá giả (cùng
      // tiền tố topic / cùng stance) + xoá khoá thật, số lượng
      // giữ nguyên 630/8294.
      mutate48(ov48 => {
        const key48 = Object.keys(ov48.stances)[0]
        const fake48 = `${key48.split('/').slice(0, 2)
          .join('/')}/fake-stance-48`
        ov48.stances[fake48] = ov48.stances[key48]
        delete ov48.stances[key48]; return true
      }),
      mutate48(ov48 => {
        const key48 = Object.keys(ov48.records)[0]
        const fake48 = `${key48.split('/').slice(0, 5)
          .join('/')}/fake-slot-48`
        ov48.records[fake48] = ov48.records[key48]
        delete ov48.records[key48]; return true
      }),
      mutate48(ov48 => {
        const key48 = Object.keys(ov48.records)[0]
        ov48.records[`2099/de999/${key48.split('/')
          .slice(2).join('/')}`] = ov48.records[key48]
        delete ov48.records[key48]; return true
      }),
      // Equivalent giả: id thật khác text, id lạ, và bất kỳ
      // nhóm nào (pin exact 0) đều reject.
      mutate48(ov48 => {
        const part48 = firstPart48(ov48)
        part48.equivalent = [[part48.chunks[0].id,
          part48.chunks[1].id]]
        return true
      }),
      mutate48(ov48 => {
        const part48 = firstPart48(ov48)
        part48.equivalent = [[part48.chunks[0].id, 'c9-fake']]
        return true
      }),
      mutate48(ov48 => {
        const part48 = firstPart48(ov48)
        part48.equivalent = [[part48.chunks[0].id,
          part48.chunks[0].id]]
        return true
      }),
    ]
    // Equivalent giả không nới precedence/thứ tự: swap chunk
    // khác text vẫn false; chunk giống hệt sau chuẩn hoá
    // (the / the+U+2060) hoán đổi vẫn true. normalizeAnswer
    // nuốt fullwidth/invisible/space-trước-dấu-câu.
    const fakeEquivalent48 = {
      chunks: [
        { id: 'a', role: 'subject_np', text: 'Cats' },
        { id: 'b', role: 'verb_phrase', text: 'sleep' },
        { id: 'c', role: 'adverbial', text: 'well.' },
      ],
      precedence: [['a', 'b']], movable: [],
      equivalent: [['a', 'b']],
    }
    const realEquivalent48 = {
      chunks: [
        { id: 'a1', role: 'subject_np', text: 'the' },
        { id: 'v', role: 'verb_phrase', text: 'works' },
        { id: 'a2', role: 'object_np', text: 'the\u2060' },
      ],
      precedence: [['a1', 'v']], movable: [],
      equivalent: [['a1', 'a2']],
    }
    const directBad48 = [
      checkAssemblyOrder(fakeEquivalent48, ['b', 'a', 'c']).ok
        !== false,
      checkAssemblyOrder(fakeEquivalent48, ['a', 'b', 'c']).ok
        !== true,
      checkAssemblyOrder(realEquivalent48, ['a2', 'v', 'a1']).ok
        !== true,
      normalizeAnswer('Ｗｏｒｄ\u2060 .') !== 'word',
      normalizeAnswer('word\uFE0F') !== 'word',
      normalizeAnswer('wo\u00ADrd\u180E') !== 'word',
    ].filter(Boolean).length
    if (!isUsableOverlay(overlay)
        || c32r5.some(v48 => v48 !== false) || directBad48) {
      fail(`reopen5 C32 mutations: ${JSON.stringify(c32r5)}`
        + ` directBad=${directBad48}`)
    }
    console.log('reopen5 C32 mutations rejected:',
      c32r5.filter(v48 => v48 === false).length, '/',
      c32r5.length, 'directBad', directBad48)
  }
}


/* ---- Class-closure slice guards (C01-C17/C21-C24/C28-C31/C34) ----
   Each closure slice script carries its per-class guards in
   --check mode (no writes; exit 1 on regression).  Wired here
   so `node check.js` is the single gate: S25/S26 source
   classes C01-C10 + C28-C31 (+C34 guided in S26), OV-A
   C11-C17, OV-B C21-C24.  C18-C20/C25-C27/C32/C35-C38
   guards are the JS counters above; C33 docs, C39 stance
   levels are documented residuals, not mechanical guards. */
for (const [script, args] of [
  ['fix/closure_s25.py', ['--check']],
  ['fix/closure_s26.py', ['--check']],
  ['fix/closure_ova.py', ['--check']],
  ['fix/closure_ovb.py', ['--check', 'academic-v2.json']],
  // REOPEN guards: C03/C07 de86 + C28/C29/C30 old strings
  // (reopen_sync --check, incl. source guards) and C22
  // severed signatures (reopen_ovb --check).
  ['fix/reopen_sync.py', ['--check']],
  ['fix/reopen_ovb.py', ['--check', 'academic-v2.json']],
  // REOPEN2 guards: C03/C11 task_type + C31 de113 pairing
  // (reopen2_source --check), C21/C22 signatures
  // (reopen2_ovb --check), source<->overlay formula mirror +
  // de113 guidance parity (reopen2_sync --check).
  ['fix/reopen2_source.py', ['--check']],
  ['fix/reopen2_ovb.py', ['--check', 'academic-v2.json']],
  ['fix/reopen2_sync.py', ['--check']],
  // REOPEN3 guards: C28/C29 alt cue/idea old strings + exact
  // copy counts + reject-pool pins (reopen3_source --check),
  // C22 severed signatures (reopen3_ovb --check), overlay +
  // fragment cue/idea mirror parity (reopen3_sync --check).
  ['fix/reopen3_source.py', ['--check']],
  ['fix/reopen3_ovb.py', ['--check', 'academic-v2.json']],
  ['fix/reopen3_sync.py', ['--check']],
  // REOPEN4 guards: C28 alt cue old strings + exact copy
  // counts + reject-pool pins incl. object_cut
  // (reopen4_source --check), C22 severed signatures
  // (reopen4_ovb --check), overlay + fragment cue mirror
  // parity (reopen4_sync --check).
  ['fix/reopen4_source.py', ['--check']],
  ['fix/reopen4_ovb.py', ['--check', 'academic-v2.json']],
  ['fix/reopen4_sync.py', ['--check']],
  // REOPEN5 guards: C28 alt cue old strings + exact copy
  // counts + reject-pool pins incl. transitive_final
  // (reopen5_source --check), C22 severed signatures
  // (reopen5_ovb --check), overlay + fragment cue mirror
  // parity (reopen5_sync --check).
  ['fix/reopen5_source.py', ['--check']],
  ['fix/reopen5_ovb.py', ['--check', 'academic-v2.json']],
  ['fix/reopen5_sync.py', ['--check']],
  // REOPEN6 guards: C28 gerund-cut cue old strings + exact
  // copy counts + reject-pool pins (reopen6_source --check),
  // C22 severed/merged signatures + narrowed
  // participle/contrastive/that detectors (reopen6_ovb --check),
  // overlay + fragment cue mirror parity (reopen6_sync --check).
  // C18/C19 label derivation named guards live in round42 block.
  ['fix/reopen6_source.py', ['--check']],
  ['fix/reopen6_ovb.py', ['--check', 'academic-v2.json']],
  ['fix/reopen6_sync.py', ['--check']],
  // REOPEN7 guards: C28/C31 alt cue old strings + exact copy
  // counts + candidate-pool pins + de48 record pins
  // (reopen7_source --check), overlay + fragment cue mirror
  // parity + de48 primary-copy pins (reopen7_sync --check).
  // No ovb slice this round; C18/C19 label + C25/C26 movable
  // derivation named guards/pins live in the JS blocks above.
  ['fix/reopen7_source.py', ['--check']],
  ['fix/reopen7_sync.py', ['--check']],
  // REOPEN8 guards: C28 alt cue old strings + exact copy
  // counts + candidate-pool pins (reopen8_source --check),
  // overlay + fragment cue mirror parity (reopen8_sync
  // --check). C18 label + C24 cloze-hint derivation named
  // guards/pins live in the JS blocks above.
  ['fix/reopen8_source.py', ['--check']],
  ['fix/reopen8_sync.py', ['--check']],
  // CONFIRM9FIX C28 guards: cue fragment (transitive object cut
  // + quantified-time/constituent cut) 48 edits/153 copies, old
  // cue absent at anchor, new cue copy pins, candidate pool pin.
  ['fix/confirm9_c28.py', ['--check']],
  // CONFIRM10FIX C28 guards: cue fragment expanded pool
  // (coordination/dangling clause, cannot, ing/adj/function
  // final, fragments-only universe) 335 edits/541 copies +
  // 84 bracket syncs, old cue absent, new copy pins, pool pin.
  ['fix/confirm10_c28.py', ['--check']],
  // CONFIRM11FIX C15 guards: device-free access ở câu mẫu
  // 2025 de50 + 2026 de58 mọi lớp (source/overlay/fragments),
  // device-independent chỉ còn trong điều kiện phân biệt Tab 2.
  ['fix/confirm11_c15.py', ['--check']],
  // CONFIRM12FIX C01/C08/C11 guards: Tab 1 định nghĩa integrated
  // khớp stance integrated (de94-2026/de41-2025 ngang phần, không
  // phân cấp mục tiêu/phương tiện; de63-2025 không bên nào mạnh
  // hơn nói chung + phân vai), 65 đề/70 dòng pin, fragments sync.
  ['fix/confirm12_c01.py', ['--check']],
]) {
  try {
    const pyBin = process.platform === 'win32' ? 'python' : 'python3'
    const out = execFileSync(pyBin, [script, ...args],
      { encoding: 'utf8', env: { ...process.env, PYTHONUTF8: '1' } })
    console.log(`class-closure guard ${script}:`,
      out.trim().split('\n').pop())
  } catch (e) {
    fail(`class-closure guard ${script} failed: ` +
      `${(e.stdout || '') + (e.stderr || '')}`.slice(0, 2000))
  }
}


/* FULLREAD HT-06 lát C guards: C18/C19/C20/C21/C24/C09 + confirm8-F */
{
const frame=(pat,en)=>{const f=makeFrame(pat,en);return{pattern:f.pattern,slots:f.slots,chips:slotChipTexts(f),aligned:alignedSlotTexts(f.pattern,en)}}
const label=(pat,en,i=0)=>frame(pat,en).slots[i]?.labelVi
const hint=(en,spanText,hintVi)=>{const start=en.indexOf(spanText);return correctClozeHintVi({span:{start,end:start+spanText.length,text:spanText},hintVi,answers:[spanText]},en)}
// confirm8-F L01/L03/H01/H03/H06/H07
assert.equal(label('sufficient for the rapid [danh từ bổ nghĩa] cities need.','sufficient for the rapid action cities need.'),'danh từ đầu cụm sau giới từ','L01')
assert.equal(label('To save enough [danh từ đầu cụm chủ ngữ] for retirement is essential.','To save enough money for retirement is essential.'),'danh từ đầu cụm tân ngữ','L03')
assert.match(hint('When support disappears, families struggle.','support','Động từ kết hợp với “disappears” trong câu mẫu.'),/Danh từ làm chủ ngữ/,'H01')
assert.match(hint('A sharp fall in prices can help buyers.','fall','Động từ kết hợp với “in prices” trong câu mẫu.'),/Danh từ làm chủ ngữ/,'H03')
assert.match(hint('Homes built near stations cost more.','built','Động từ kết hợp với “near stations” trong câu mẫu.'),/Phân từ bổ nghĩa/,'H06')
assert.match(hint('Users receive a message delivered as a notification.','delivered','Động từ kết hợp với “as a notification” trong câu mẫu.'),/Phân từ bổ nghĩa/,'H07')
// C24 hint POS/function
assert.match(hint('Parents may absorb an interruption without immediately changing housing or care arrangements.','changing','Tính từ đứng trước “housing” trong cụm danh từ của câu mẫu.'),/V-ing sau “without”/)
assert.match(hint('A family whose evening plans change unexpectedly may buy a quick meal.','plans','Động từ kết hợp với “change unexpectedly” trong câu mẫu.'),/Danh từ làm chủ ngữ/)
assert.match(hint('Autonomous systems can reproduce design errors at large scale.','design','Động từ kết hợp với “errors at large” trong câu mẫu.'),/Danh từ bổ nghĩa/)
assert.match(hint('Searching for life beyond Earth deserves protected funding.','protected','Động từ quá khứ kết hợp với “funding” trong câu mẫu.'),/Phân từ quá khứ bổ nghĩa/)
assert.match(hint('Resources can compensate for the limited individual teacher time available.','limited','Phân từ quá khứ bổ nghĩa cho “individual teacher” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “time”/)
// C09 medial however is not automatically comparison
assert.equal(derivedFunctionTitle('body2','Lý do trực tiếp','Unchecked ambition, however, can lead to ruthless behaviour.','Lý do trực tiếp','default','').fn,'reason')
assert.equal(derivedFunctionTitle('body1','Lý do trực tiếp','That capacity, however, is only a delivery tool.','Lý do trực tiếp','largely_agree','').fn,'reason')
// C21 wh garble / aligned null
assert.deepEqual(frame('Applicants can then check what + danh từ + to V [câu hỏi gián tiếp rút gọn: wh- + cụm danh từ tân ngữ (to V nằm ngoài ô)] to submit and compare the eventual [nội dung] with the stated rules.','Applicants can then check what evidence to submit and compare the eventual decision with the stated rules.').aligned,['evidence','decision'])
assert.deepEqual(frame('Positive reporting can also help people understand which + danh từ [cụm danh từ chủ ngữ của câu hỏi gián tiếp] to social problems have worked in practice.','Positive reporting can also help people understand which responses to social problems have worked in practice.').aligned,['responses'])
// C24 partial masking leak
const mask=(text,en,ans)=>maskClozeAnswers(text,{span:{start:en.indexOf(ans),end:en.indexOf(ans)+ans.length,text:ans},answers:[ans]},{en})
assert.equal(mask('[nội dung] to reliable [danh từ đầu cụm sau giới từ] enables people.','Access to reliable information enables people.','reliable information'),'[nội dung] to ____ enables people.')
assert.equal(mask('More [trạng ngữ], traditional games offer benefits.','More importantly, traditional games offer benefits.','More importantly'),'____, traditional games offer benefits.')
assert.equal(mask('At the same [danh từ đầu cụm sau giới từ], reading lists are longer.','At the same time, reading lists are longer.','At the same time'),'____, reading lists are longer.')
// REOPEN C24 (confirm9-D): partial/ordinal từng che sai span, lộ đáp
// án khi phần của biến thể đứng cạnh placeholder không thuộc span.
const maskVar=(text,en,ans,answers)=>maskClozeAnswers(text,{span:{start:en.indexOf(ans),end:en.indexOf(ans)+ans.length,text:ans},answers},{en,targetOrdinal:true})
assert.equal(maskVar('Admittedly, competent adults should have some [danh từ đầu cụm tân ngữ · ô 1] to accept informed personal [nội dung · ô 2].','Admittedly, competent adults should have some freedom to accept informed personal risk.','Admittedly',['Admittedly','To be fair','Granted']),'____, competent adults should have some [danh từ đầu cụm tân ngữ · ô 1] to accept informed personal [nội dung · ô 2].','C24 de49 variant-to')
assert.equal(maskVar('Schools should build awareness embedded within existing [danh từ đầu cụm sau giới từ · ô 2] rather than a separate subject.','Schools should build awareness embedded within existing lessons rather than a separate subject.','rather than',['rather than','instead of']),'Schools should build awareness embedded within existing [danh từ đầu cụm sau giới từ · ô 2] ____ a separate subject.','C24 de138 placeholder-rather')
assert.equal(maskVar('The child can come to regard a problem as a threat rather than a normal [nội dung · ô 4] of training.','The child can come to regard a problem as a threat rather than a normal part of training.','rather than',['rather than','instead of']),'The child can come to regard a problem as a threat ____ a normal [nội dung · ô 4] of training.','C24 de33 variant-of')
assert.equal(maskVar('For example, a [nội dung · ô 1] given separate bins for [danh từ đầu cụm sau giới từ · ô 2], plastic and waste can sort its rubbish.','For example, a school given separate bins for paper, plastic and waste can sort its rubbish.','For example',['For example','For instance','To illustrate']),'____, a [nội dung · ô 1] given separate bins for [danh từ đầu cụm sau giới từ · ô 2], plastic and waste can sort its rubbish.','C24 for-placeholder spurious')
assert.equal(maskVar('Prisons often focus on punishment rather than [nội dung · ô 1].','Prisons often focus on punishment rather than rehabilitation.','rather than',['rather than','instead of']),'Prisons often focus on punishment ____ [nội dung · ô 1].','C24 than-placeholder')
assert.equal(maskVar('Some [nội dung] that people should keep everything they earn.','Some argue that people should keep everything they earn.','argue',['argue','contend','maintain','claim']),'Some [nội dung] that people should keep everything they earn.','C24 span inside placeholder: no leak, no blank')
// Guard toàn corpus: khung learner thấy (normalizeFrame + đánh số ô)
// che đúng vùng span — vùng che là nguyên đáp án, hoặc placeholder +
// phần đầu/cuối của span khi span bị ô cắt; không đáp án/biến thể
// nào còn nguyên văn trong khung đã che; 0 chỗ trống chỉ khi span
// nằm trọn trong placeholder.
if (overlay) {
  const countsC24 = { clozeFrame: 0, exact: 0, placeholderLiteral: 0,
    insidePlaceholder: 0, unaligned: 0, wrongRegion: 0, leak: 0,
    blankBad: 0 }
  const normC24 = s => String(s || '').toLowerCase()
    .replace(/\s+/g, ' ').trim().replace(/[.,;:!?]+$/, '')
  for (const rec of Object.values(overlay.records)) {
    const en = rec.corrected?.en || ''
    const cloze = rec.cloze && spanIsSafe(en, rec.cloze.span)
      && !/[.!?]$/.test(rec.cloze.span?.text || '') ? rec.cloze : null
    if (!cloze || !rec.frame) continue
    const frame = normalizeFrame(rec.frame, en)
    if (!frame?.pattern) continue
    countsC24.clozeFrame++
    const frameText = numberedFramePattern(frame)
    const masked = maskClozeAnswers(frameText, cloze,
      { en, targetOrdinal: true })
    const info = clozeFrameMaskInfo(frameText, cloze, en)
    if (!info || info.masked !== masked) { countsC24.unaligned++; continue }
    const blanks = (masked.match(/____/g) || []).length
    const answers = clozeAnswers(cloze, en)
    if (!info.region) {
      if (info.insidePlaceholder && blanks === 0) {
        countsC24.insidePlaceholder++
      } else countsC24.blankBad++
    } else if (blanks !== 1) countsC24.blankBad++
    else if (answers.some(a => normC24(a) === normC24(info.region))) {
      countsC24.exact++
    } else if (/\[[^\]]+\]/.test(info.region)) {
      const lit = info.region.replace(/\[[^\]]+\]/g, ' ').trim()
        .split(/\s+/).filter(Boolean).map(w => w.toLowerCase())
      const sw = normC24(cloze.span.text).split(' ')
      const isPrefix = lit.every((w, i) => sw[i] === w)
      const isSuffix = lit.every((w, i) => sw[sw.length - lit.length + i] === w)
      const phFirst = /^\s*\[/.test(info.region)
      const phLast = /\]\s*$/.test(info.region)
      if ((isPrefix && phLast) || (isSuffix && phFirst) || !lit.length) {
        countsC24.placeholderLiteral++
      } else countsC24.wrongRegion++
    } else countsC24.wrongRegion++
    for (const a of answers) {
      const escA = a.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
      if (new RegExp(`(?<![\\p{L}'’-])${escA}(?![\\p{L}'’-])`, 'iu')
          .test(masked)) { countsC24.leak++; break }
    }
  }
  if (countsC24.unaligned || countsC24.wrongRegion || countsC24.leak
      || countsC24.blankBad
      || countsC24.exact + countsC24.placeholderLiteral
        + countsC24.insidePlaceholder !== countsC24.clozeFrame) {
    fail(`reopen C24 masked-frame guard ${JSON.stringify(countsC24)}`)
  }
  console.log('reopen C24 masked-frame guard:', countsC24)
}
// C18/C19/C20 positive + negative overreach guards
assert.equal(label('However, I believe [nội dung] and [danh từ bổ nghĩa] trends reflect imitation.','However, I believe consumer and fashion trends reflect imitation.'),'danh từ bổ nghĩa')
assert.equal(label('Many people now feel [nội dung] or anxious during communication.','Many people now feel awkward or anxious during communication.'),'tính từ bổ ngữ')
assert.equal(label('Policy should limit car [nội dung].','Policy should limit car use.'),'danh từ đầu cụm tân ngữ')
assert.equal(label('Governments should not ensure what citizens [nội dung].','Governments should not ensure what citizens eat.'),'động từ chính')
assert.equal(label('Producing lasting privacy and [danh từ bổ nghĩa] risks that individuals cannot control.','Producing lasting privacy and security risks that individuals cannot control.'),'danh từ bổ nghĩa')
assert.equal(label('Improvements in [danh từ đầu cụm sau giới từ] of life matter.','Improvements in quality of life matter.'),'danh từ đầu cụm sau giới từ')
assert.equal(label('A shopper may act without remembering a particular [danh từ đầu cụm tân ngữ].','A shopper may act without remembering a particular advert.'),'danh từ đầu cụm tân ngữ')
assert.equal(label('Subjects such as [nội dung], history, and philosophy develop thinking.','Subjects such as literature, history, and philosophy develop thinking.'),'danh từ đầu cụm sau giới từ')
assert.equal(label('The policy helps [tính từ bổ nghĩa] managers decide.','The policy helps senior managers decide.'),'tính từ bổ nghĩa')
assert.equal(label('Schools teach young [danh từ đầu cụm tân ngữ] ways to cope.','Schools teach young people ways to cope.'),'danh từ đầu cụm tân ngữ')
assert.equal(label('Even when the content [danh từ đầu cụm chủ ngữ] is harmless, sleep matters.','Even when the content itself is harmless, sleep matters.'),'nội dung')
assert.notEqual(label('Those who hold the second [nội dung] maintain the policy.','Those who hold the second view maintain the policy.'),'động từ chính')
// CONFIRM9 C18 reopen guards: subject complement / appositive /
// subject-object label (de84 responsibility, de14 access,
// de111 authority + same-shape corpus positives/negatives)
assert.equal(label('Some parents believe [nội dung] management is a family [nội dung] because spending habits are closely connected to household values.','Some parents believe money management is a family responsibility because spending habits are closely connected to household values.',1),'danh từ đầu cụm bổ ngữ','CONFIRM9 C18 responsibility subject complement')
assert.equal(label('However, I believe the benefits of [nội dung] gardens, especially better [nội dung] to fresh [nội dung] and stronger social [nội dung], outweigh these drawbacks.','However, I believe the benefits of community gardens, especially better access to fresh food and stronger social cohesion, outweigh these drawbacks.',1),'danh từ đầu cụm đồng vị','CONFIRM9 C18 access appositive')
assert.equal(label('A transport [nội dung] can coordinate routes and timetables so that several neighbourhoods have a usable [nội dung].','A transport authority can coordinate routes and timetables so that several neighbourhoods have a usable connection.',0),'danh từ đầu cụm chủ ngữ','CONFIRM9 C18 authority subject')
assert.equal(label('Subjects such as [nội dung], history, and [nội dung] develop critical thinking.','Subjects such as literature, history, and philosophy develop critical thinking.',1),'danh từ đầu cụm sau giới từ','CONFIRM9 C18 such-as list head PP')
assert.equal(label('Messages, forms and [nội dung] can now be typed, edited, copied and shared instantly.','Messages, forms and documents can now be typed, edited, copied and shared instantly.',0),'danh từ đầu cụm chủ ngữ','CONFIRM9 C18 coordinated subject documents')
assert.equal(label('Changes in [nội dung] and [nội dung] can disrupt breeding seasons.','Changes in rainfall and temperature can disrupt breeding seasons.',1),'danh từ đầu cụm sau giới từ','CONFIRM9 C18 coordinated PP temperature')
assert.equal(label('[nội dung] as the [nội dung] protects the public from violent offenders.','Custody as the default protects the public from violent offenders.',1),'danh từ đầu cụm bổ ngữ','CONFIRM9 C18 as-complement default')
assert.equal(label('This makes traditional games a stronger [nội dung] for development.','This makes traditional games a stronger foundation for development.',0),'danh từ đầu cụm bổ ngữ','CONFIRM9 C18 object complement foundation')
assert.equal(label('For news publishers, advertising [nội dung] may help cover reporting and [nội dung] costs.','For news publishers, advertising revenue may help cover reporting and website costs.',1),'danh từ bổ nghĩa','CONFIRM9 C18 modifier website costs')
assert.equal(label('A [nội dung] may discover that homes near a growing employment [nội dung] are becoming too expensive to rent.','A worker may discover that homes near a growing employment centre are becoming too expensive to rent.',1),'danh từ đầu cụm sau giới từ','CONFIRM9 C18 PP centre')
assert.equal(label('Although sharing personal [nội dung] makes online services convenient, I consider the current trend mainly negative.','Although sharing personal data makes online services convenient, I consider the current trend mainly negative.',0),'danh từ đầu cụm tân ngữ','CONFIRM9 C18 gerund object data stays object')
assert.equal(label('On balance, better [nội dung] to fresh [nội dung] and stronger community bonding outweigh the drawbacks.','On balance, better access to fresh food and stronger community bonding outweigh the drawbacks.',0),'danh từ đầu cụm chủ ngữ','CONFIRM9 C18 sentence-initial access stays subject')
assert.equal(label('It is argued that, as more and more [nội dung] use mobile phones and computers, they are losing the ability to communicate.','It is argued that, as more and more people use mobile phones and computers, they are losing the ability to communicate.',0),'danh từ đầu cụm chủ ngữ','CONFIRM9 C18 people use stays subject')
assert.equal(label('It is indispensable because expanding [nội dung] creates employment.','It is indispensable because expanding production creates employment.',0),'danh từ đầu cụm tân ngữ','CONFIRM9 C18 expanding production stays object')
assert.equal(label('Whether everyone owned a [nội dung], a television and a [nội dung] would outweigh the advantages remains a subject of debate.','Whether everyone owned a car, a television and a refrigerator would outweigh the advantages remains a subject of debate.',1),'danh từ đầu cụm tân ngữ','CONFIRM9 C18 owned refrigerator stays object')
// CONFIRM10 C18 (de26 agriculture): đầu cụm phối hợp sau giới từ
// không phải danh từ bổ nghĩa cho conjunct thứ hai; shared-head
// thật giữ bổ nghĩa. Quét toàn corpus 173 ứng viên, đọc tay:
// 136 đầu cụm phối hợp sửa vai, 37 shared-head giữ nguyên.
assert.equal(label('As forests and wetlands are cleared for [nội dung] and housing, countless species lose homes.','As forests and wetlands are cleared for agriculture and housing, countless species lose homes.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 agriculture PP head')
assert.equal(label('Libraries serve as hubs for [nội dung] and social connection.','Libraries serve as hubs for education and social connection.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 education PP head')
assert.equal(label('A graduate combines computing with [nội dung] or design can move easily.','A graduate combines computing with business or design can move easily.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 business PP head')
assert.equal(label('Functions such as [nội dung] and rainfall management matter.','Functions such as shade and rainfall management matter.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 shade such-as PP head')
assert.equal(label('Put health promotion first in [nội dung] and design services around people.','Put health promotion first in importance and design services around people.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 importance PP head')
assert.equal(label('Digital writing widens access to education, [nội dung] and public services.','Digital writing widens access to education, administration and public services.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 administration list PP head')
assert.equal(label('Children differ in workload, [nội dung] and educational needs.','Children differ in workload, health and educational needs.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 health list PP head, not modifier of needs')
assert.equal(label('Regular collaboration creates opportunities for trust, [nội dung] and mutual support to develop naturally.','Regular collaboration creates opportunities for trust, friendship and mutual support to develop naturally.'),'danh từ đầu cụm sau giới từ','CONFIRM10 C18 friendship list PP head')
assert.equal(label('The arts provide insights that [nội dung] and technology cannot replicate.','The arts provide insights that science and technology cannot replicate.'),'danh từ đầu cụm chủ ngữ','CONFIRM10 C18 science coordinated subject')
assert.equal(label('Dedicated bike lanes, better [nội dung] and driver education are also needed.','Dedicated bike lanes, better signage and driver education are also needed.'),'danh từ đầu cụm chủ ngữ','CONFIRM10 C18 signage list subject')
assert.equal(label('I disagree with spending money on it until essential [nội dung] and public services are adequately funded.','I disagree with spending money on it until essential infrastructure and public services are adequately funded.'),'danh từ đầu cụm chủ ngữ','CONFIRM10 C18 infrastructure until-clause subject')
assert.equal(label('Crimes are justified, and any [nội dung] or rehabilitative support in custody should not reduce the penalty itself.','Crimes are justified, and any education or rehabilitative support in custody should not reduce the penalty itself.'),'danh từ đầu cụm chủ ngữ','CONFIRM10 C18 education clause subject')
assert.equal(label('Advertising performs functions by informing consumers about products and funding [nội dung] and online services.','Advertising performs functions by informing consumers about products and funding media and online services.'),'danh từ đầu cụm tân ngữ','CONFIRM10 C18 media gerund object')
assert.equal(label('Face-to-face interaction retains value for learners who need [nội dung] and personal support.','Face-to-face interaction retains value for learners who need supervision and personal support.'),'danh từ đầu cụm tân ngữ','CONFIRM10 C18 supervision object')
assert.equal(label('However, I believe [nội dung] and fashion trends reflect imitation.','However, I believe consumer and fashion trends reflect imitation.'),'danh từ bổ nghĩa','CONFIRM10 C18 consumer shared-head modifier stays')
assert.equal(label('Cycling offers significant [nội dung] and environmental benefits.','Cycling offers significant health and environmental benefits.'),'danh từ bổ nghĩa','CONFIRM10 C18 health shared-head modifier stays')
assert.equal(label('Heavy dependence creates large demands for [nội dung] and parking space.','Heavy dependence creates large demands for road and parking space.'),'danh từ bổ nghĩa','CONFIRM10 C18 road shared-head modifier stays')
assert.equal(label('Extra capacity cuts journey times, including the [nội dung] and service vehicles that keep cities supplied.','Extra capacity cuts journey times, including the freight and service vehicles that keep cities supplied.'),'danh từ bổ nghĩa','CONFIRM10 C18 freight shared-head modifier stays')
assert.equal(label('Higher density makes frequent [nội dung] and rail services more practical.','Higher density makes frequent bus and rail services more practical.'),'danh từ bổ nghĩa','CONFIRM10 C18 bus shared-head modifier stays')
assert.equal(label('Large databases create privacy, [nội dung] and security risks that individuals cannot easily control.','Large databases create privacy, surveillance and security risks that individuals cannot easily control.'),'danh từ bổ nghĩa','CONFIRM10 C18 surveillance shared-head modifier stays')
// CONFIRM10 C24 (de29 supervised): gợi ý phân từ/tính từ nêu đầu
// cụm thật của compound NP, không nêu danh từ bổ nghĩa đầu tiên.
// Quét toàn corpus 43 ứng viên, đọc tay: 13 sai đầu cụm sửa,
// 30 quoted là đầu cụm thật giữ nguyên.
assert.match(hint('A young offender receives supervised job training and a clearer route.','supervised','Tính từ đứng trước “job” trong cụm danh từ của câu mẫu.'),/Phân từ quá khứ bổ nghĩa cho “training”/,'CONFIRM10 C24 supervised job training head')
assert.match(hint('A child may experience reduced day-to-day parental guidance.','reduced','Tính từ đứng trước “day-to-day” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “guidance”/,'CONFIRM10 C24 reduced guidance head')
assert.match(hint('Orders arrive within their promised time windows, the business can plan.','promised','Tính từ đứng trước “time” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “windows”/,'CONFIRM10 C24 promised windows head')
assert.match(hint('Parks serve as vital gathering places for exercise.','vital','Tính từ đứng trước “gathering” trong cụm danh từ của câu mẫu.'),/Tính từ bổ nghĩa cho “places”/,'CONFIRM10 C24 vital places head')
assert.match(hint('Cyclists verify knowledge of essential traffic rules.','essential','Tính từ đứng trước “traffic” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “rules”/,'CONFIRM10 C24 essential rules head')
assert.match(hint('A lower approach speed gives drivers more time.','lower','Tính từ đứng trước “approach” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “speed”/,'CONFIRM10 C24 lower speed head')
assert.match(hint('Penalties are the most effective general measure because behaviour is a choice.','effective','Tính từ đứng trước “general” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “measure”/,'CONFIRM10 C24 effective measure head')
assert.match(hint('Focused study gives learners technical depth.','Focused','Tính từ đứng trước “study” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “study”/,'CONFIRM10 C24 focused study head stays')
assert.match(hint('Competition for limited rentals force workers to live far away.','limited','Tính từ đứng trước “rentals” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “rentals”/,'CONFIRM10 C24 limited rentals head stays')
assert.match(hint('Reducing repeated tests makes it easier for a small retailer.','repeated','Tính từ đứng trước “tests” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “tests”/,'CONFIRM10 C24 repeated tests head stays')
assert.match(hint('Supervised paid employment combined with study should be available.','Supervised','Tính từ đứng trước “paid employment” trong cụm danh từ của câu mẫu.'),/bổ nghĩa cho “paid employment”/,'CONFIRM10 C24 supervised employment NP stays')
// CONFIRM11 C18 (de49 level): giới từ + mạo từ + tính từ ngay
// trước slot thì slot là đầu cụm sau giới từ, không tân ngữ.
// Quét toàn corpus 731 ứng viên -> 32 hình mạo từ, đọc tay:
// 14 ca thật sửa, phrasal verb/mệnh đề giữ nguyên.
assert.equal(label('For example, a selective [nội dung] can set [nội dung] work at a demanding [nội dung] for pupils admitted with [tính từ bổ nghĩa] results, instead of pitching every [nội dung] at the [nội dung] of a [nội dung] range.','For example, a selective school can set mathematics work at a demanding level for pupils admitted with strong results, instead of pitching every lesson at the middle of a wide ability range.',2),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 level at-PP head')
assert.equal(label('Each [nội dung] interrupts the mental [nội dung] needed for a demanding [nội dung], so repeated checking can slow progress.','Each switch interrupts the mental context needed for a demanding task, so repeated checking can slow progress.',2),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 task for-PP head')
assert.equal(label('A printed book can make it easier to stay with a demanding [nội dung] without switching between applications.','A printed book can make it easier to stay with a demanding passage without switching between applications.'),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 passage with-PP head')
assert.equal(label('However, I firmly believe that [nội dung] is indispensable for any functioning modern [nội dung].','However, I firmly believe that taxation is indispensable for any functioning modern society.',1),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 society for-PP head')
assert.equal(label('Whether the [nội dung] would benefit from a single unified legal [nội dung] or whether each [nội dung] should retain its own laws remains a [nội dung] of debate.','Whether the world would benefit from a single unified legal system or whether each nation should retain its own laws remains a subject of debate.',1),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 system from-PP head')
assert.equal(label('Independent resources can compensate for the limited individual [nội dung] available in a [nội dung].','Independent resources can compensate for the limited individual teacher time available in a large class.'),'cụm danh từ sau giới từ','CONFIRM11 C18 teacher time for-PP NP')
assert.equal(label('Someone checking a [nội dung] for a work [nội dung] may also see a [nội dung] sent as a [nội dung].','Someone checking a phone for a work message may also see a headline sent as a notification.',1),'danh từ đầu cụm sau giới từ','CONFIRM11 C18 message for-PP head')
assert.equal(label('A [nội dung] can take on the first [nội dung] of a [nội dung] when entering an [nội dung] would expose a [nội dung] to danger.','A robot can take on the first stage of a task when entering an area would expose a worker to danger.',1),'danh từ đầu cụm tân ngữ','CONFIRM11 C18 take on stage phrasal object stays')
assert.equal(label('I disagree with spending government [nội dung] on public art until essential infrastructure is funded.','I disagree with spending government money on public art until essential infrastructure is funded.'),'danh từ đầu cụm tân ngữ','CONFIRM11 C18 spending money gerund object stays')
// CONFIRM13 C18 (de38 daytime / de86 retailer / de38 session):
// nhãn vai lệch mọi hình. Quét toàn corpus 23.644 slot, 743
// slot ứng viên (531 unique) + 204 unique pool bổ sung đọc tay:
// 73 slot thật (62 unique) sửa, còn lại giữ nguyên (gerund
// object, mệnh đề before/after/since/as/than, phrasal verb,
// conjunct thừa hưởng chi phối, shared-head, ditransitive
// recipient, danh từ đầu đồng hình động từ).
assert.equal(label('A learner could begin with supervised [danh từ đầu cụm sau giới từ] journeys before being allowed to drive alone.','A learner could begin with supervised daytime journeys before being allowed to drive alone.'),'tính từ bổ nghĩa','CONFIRM13 C18 daytime modifier journeys')
assert.equal(label('If the system reduces the amount of stock a [danh từ đầu cụm sau giới từ] has to replace, the retailer has a reason.','If the system reduces the amount of stock a retailer has to replace, the retailer has a reason.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 retailer relative subject')
assert.equal(label('A reminder may make one more [danh từ đầu cụm chủ ngữ] seem worthwhile.','A reminder may make one more session seem worthwhile.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 session causative object')
assert.equal(label('It can weaken [danh từ đầu cụm tân ngữ] ties.','It can weaken community ties.'),'danh từ bổ nghĩa','CONFIRM13 C18 community modifier ties')
assert.equal(label('Supporters of increasing [danh từ đầu cụm sau giới từ] and cultural contact argue.','Supporters of increasing business and cultural contact argue.'),'danh từ bổ nghĩa','CONFIRM13 C18 business modifier contact')
assert.equal(label('Protected [danh từ đầu cụm sau giới từ] study leads to the same goal.','Protected part-time study leads to the same goal.'),'tính từ bổ nghĩa','CONFIRM13 C18 part-time modifier study')
assert.equal(label('Loss of [tính từ bổ nghĩa], and isolation.','Loss of routine, and isolation.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 routine PP head')
assert.equal(label('Children practise the [tính từ bổ nghĩa] where waste is produced.','Children practise the routine where waste is produced.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 routine object head')
assert.equal(label('Learning how [danh từ bổ nghĩa] live chiefly requires practice.','Learning how people live chiefly requires practice.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 people subject head')
assert.equal(label('Price, availability and [danh từ bổ nghĩa] encourage imported purchases.','Price, availability and variety encourage imported purchases.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 variety subject head')
assert.equal(label('The period after [danh từ đầu cụm chủ ngữ] creates care needs.','The period after birth creates care needs.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 birth PP head')
assert.equal(label('Trees planted along that [danh từ đầu cụm chủ ngữ] can shade the pavement.','Trees planted along that route can shade the pavement.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 route along PP head')
assert.equal(label('Gains, such as useful [danh từ đầu cụm chủ ngữ] or additional tourism, justify the cost.','Gains, such as useful infrastructure or additional tourism, justify the cost.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 infrastructure such-as PP head')
assert.equal(label('Students do not have ability for languages and [danh từ đầu cụm sau giới từ] can damage confidence.','Students do not have ability for languages and compulsion can damage confidence.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 compulsion coordinated subject')
assert.equal(label('In some countries, men and [danh từ đầu cụm sau giới từ] are waiting longer.','In some countries, men and women are waiting longer.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 women coordinated subject')
assert.equal(label('Hazards affect drivers of all ages and [danh từ đầu cụm sau giới từ] alone does not measure experience.','Hazards affect drivers of all ages and age alone does not measure experience.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 age alone subject')
assert.equal(label('Informed [danh từ đầu cụm tân ngữ] routinely accept risk.','Informed people routinely accept risk.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 people subject before adverb')
assert.equal(label('Tax [danh từ đầu cụm tân ngữ] also enables governments to build roads.','Tax revenue also enables governments to build roads.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 revenue subject before also')
assert.equal(label('Students adapt to rapidly changing job [danh từ đầu cụm tân ngữ] and emerging industries.','Students adapt to rapidly changing job markets and emerging industries.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 markets adapt-to PP head')
assert.equal(label('A point from which to explore the [danh từ đầu cụm sau giới từ].','A point from which to explore the area.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 area object head')
assert.equal(label('The claim therefore [danh từ đầu cụm sau giới từ] a real change.','The claim therefore exaggerates a real change.'),'động từ chính','CONFIRM13 C18 exaggerates finite verb')
assert.equal(label('Pressures reduce the [danh từ đầu cụm chủ ngữ] and freedom people have.','Pressures reduce the time and freedom people have.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 time object head')
assert.equal(label('Advertisements are less effective and [tính từ bổ ngữ] products are easier to expose.','Advertisements are less effective and poor products are easier to expose.'),'tính từ bổ nghĩa','CONFIRM13 C18 poor attributive modifier')
assert.equal(label('Threats make [danh từ bổ nghĩa] vital today.','Threats make cooperation vital today.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 cooperation make object')
assert.equal(label('Those who hold the opposing [động từ chính] argue that university is no longer best.','Those who hold the opposing view argue that university is no longer best.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 view object head')
assert.equal(label('Schools teach young [danh từ đầu cụm tân ngữ] ways to cope.','Schools teach young people ways to cope.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 young people recipient stays object')
assert.equal(label('Testing is the best [danh từ bổ nghĩa] measure.','Testing is the best road-safety measure.'),'danh từ bổ nghĩa','CONFIRM13 C18 road-safety shared-head modifier stays')
assert.equal(label('After [danh từ đầu cụm chủ ngữ] begins, I disagree.','After school begins, I disagree.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 after-clause subject stays')
assert.equal(label('Use of mobile phones and [danh từ đầu cụm sau giới từ] is causing harm.','Use of mobile phones and computers is causing harm.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 coordinated PP computers stays')
assert.equal(label('Spending to prevent [danh từ đầu cụm tân ngữ] is important.','Spending to prevent illness is important.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 infinitive object illness stays')
assert.equal(label('Streets are pedestrian-only during the [danh từ đầu cụm sau giới từ].','Streets are pedestrian-only during the day.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 during day PP head stays')
assert.equal(label('It can look like the [danh từ đầu cụm sau giới từ] of an opportunity.','It can look like the loss of an opportunity.'),'danh từ đầu cụm sau giới từ','CONFIRM13 C18 look-like loss stays PP')
assert.equal(label('Sharing data can make [tính từ bổ nghĩa] banking faster.','Sharing data can make online banking faster.'),'tính từ bổ nghĩa','CONFIRM13 C18 online modifier banking stays')
assert.equal(label('Platforms both [động từ chính] visible trends.','Platforms both amplify visible trends.'),'động từ chính','CONFIRM13 C18 amplify verb stays')
assert.equal(label('Libraries remain [tính từ bổ ngữ] funding.','Libraries remain worth funding.'),'tính từ bổ ngữ','CONFIRM13 C18 worth predicative stays')
assert.equal(label('Removing trips each [danh từ đầu cụm chỉ thời gian] can reduce traffic.','Removing trips each week can reduce traffic.'),'danh từ đầu cụm chỉ thời gian','CONFIRM13 C18 each week time stays')
assert.equal(label('A student drafting an [danh từ đầu cụm tân ngữ] may need minutes.','A student drafting an essay may need minutes.'),'danh từ đầu cụm tân ngữ','CONFIRM13 C18 gerund object essay stays')
assert.equal(label('Continuing local [danh từ đầu cụm chủ ngữ] deserve a protected share.','Continuing local services deserve a protected share.'),'danh từ đầu cụm chủ ngữ','CONFIRM13 C18 continuing services subject stays')
// CONFIRM14 C18 (de112 art / de95 persuasion): bổ nghĩa nhãn đầu
// cụm + đầu cụm nhãn bổ nghĩa hai chiều. Quét toàn corpus
// 23.644 slot bằng pool hình ngữ cảnh hai chiều + pool bổ sung
// tính từ nhãn đầu cụm/ditransitive: 1.591 slot ứng viên đọc
// tay theo 1.118 unique-context, 46 slot thật sửa (44 bổ nghĩa nhãn
// đầu cụm: cặp bổ nghĩa + đầu cụm ngoài ô và triple dùng chung
// đầu cụm sau and/or; 2 đầu cụm chủ ngữ nhãn bổ nghĩa: tính từ
// trần trước ô + động từ hữu hạn đồng hình + tân ngữ nội dung),
// còn lại giữ nguyên (đầu cụm đồng hình động từ, conjunct đầu
// cụm, shared-head bổ nghĩa đúng, ditransitive recipient, phân
// từ hậu bổ nghĩa, quan hệ bỏ that).
assert.equal(label('while commercial [danh từ bổ nghĩa] causes harm through manipulation.','while commercial persuasion causes harm through manipulation.'),'danh từ đầu cụm chủ ngữ','CONFIRM14 C18 persuasion subject head')
assert.equal(label('although uncertain or sensitive [danh từ bổ nghĩa] needs careful handling.','although uncertain or sensitive information needs careful handling.'),'danh từ đầu cụm chủ ngữ','CONFIRM14 C18 information subject head')
assert.equal(label('while digital [danh từ bổ nghĩa] causes harm through pressure.','while digital advertising causes harm through pressure.'),'danh từ đầu cụm chủ ngữ','CONFIRM14 C18 bare-adj subject head shape')
assert.equal(label('because they address the [danh từ bổ nghĩa] causes of crime.','because they address the root causes of crime.'),'danh từ bổ nghĩa','CONFIRM14 C18 root causes modifier stays')
assert.equal(label('unrestricted [danh từ bổ nghĩa] use imposes delays.','unrestricted car use imposes delays.'),'danh từ bổ nghĩa','CONFIRM14 C18 car use modifier stays')
assert.equal(label('lets clear [danh từ bổ nghĩa] labels show shoppers.','lets clear origin labels show shoppers.'),'danh từ bổ nghĩa','CONFIRM14 C18 origin labels modifier stays')
assert.equal(label('because [tính từ bổ nghĩa] study enables people.','because online study enables people.'),'tính từ bổ nghĩa','CONFIRM14 C18 online modifier stays')
assert.equal(label('although [danh từ bổ nghĩa] change creates risks.','although climate change creates risks.'),'danh từ bổ nghĩa','CONFIRM14 C18 climate modifier stays')
assert.equal(label('increasing [danh từ đầu cụm tân ngữ] traffic for businesses.','increasing foot traffic for businesses.'),'danh từ bổ nghĩa','CONFIRM14 C18 foot modifier traffic')
assert.equal(label('classes for [danh từ đầu cụm sau giới từ] learning because they help.','classes for language learning because they help.'),'danh từ bổ nghĩa','CONFIRM14 C18 language modifier learning')
assert.equal(label('or [danh từ đầu cụm tân ngữ] overseas suppliers can displace farms.','or large overseas suppliers can displace farms.'),'tính từ bổ nghĩa','CONFIRM14 C18 large modifier suppliers')
assert.equal(label('teach young [danh từ đầu cụm tân ngữ] ways to cope.','teach young people ways to cope.'),'danh từ đầu cụm tân ngữ','CONFIRM14 C18 ditransitive recipient stays')
assert.equal(label('reduce the [danh từ đầu cụm tân ngữ] available for rent.','reduce the money available for rent.'),'danh từ đầu cụm tân ngữ','CONFIRM14 C18 postmod adjective head stays')
assert.equal(label('keeping its [danh từ đầu cụm tân ngữ] and humanities timetable intact.','keeping its art and humanities timetable intact.'),'danh từ bổ nghĩa','CONFIRM14 C18 art shared-head modifier')
assert.equal(label('such as [danh từ đầu cụm sau giới từ] and wind power can reduce emissions.','such as solar and wind power can reduce emissions.'),'tính từ bổ nghĩa','CONFIRM14 C18 solar shared-head modifier')
assert.equal(label('[danh từ đầu cụm chủ ngữ] and strategy games require planning.','Puzzle and strategy games require planning.'),'danh từ bổ nghĩa','CONFIRM14 C18 puzzle shared-head modifier')
assert.equal(label('during a period of [danh từ đầu cụm sau giới từ] or workplace closure devices distract.','during a period of school or workplace closure devices distract.'),'danh từ bổ nghĩa','CONFIRM14 C18 school shared-head modifier')
assert.equal(label('when [danh từ đầu cụm chủ ngữ] or membership income is insufficient.','when ticket or membership income is insufficient.'),'danh từ bổ nghĩa','CONFIRM14 C18 ticket shared-head modifier')
assert.equal(label('alongside [danh từ đầu cụm sau giới từ] and history classes.','alongside literature and history classes.'),'danh từ bổ nghĩa','CONFIRM14 C18 literature shared-head modifier')
assert.equal(label('enter a [danh từ đầu cụm tân ngữ] or technical occupation.','enter a trade or technical occupation.'),'danh từ đầu cụm tân ngữ','CONFIRM14 C18 trade conjunct head stays')
assert.equal(label('cleared for [danh từ đầu cụm sau giới từ] and housing, species lose homes.','cleared for agriculture and housing, species lose homes.'),'danh từ đầu cụm sau giới từ','CONFIRM14 C18 agriculture conjunct head stays')
assert.equal(label('funding [danh từ đầu cụm tân ngữ] and online services.','funding media and online services.'),'danh từ đầu cụm tân ngữ','CONFIRM14 C18 media conjunct head stays')
assert.equal(label('popularity of [danh từ đầu cụm sau giới từ] and consumer goods demonstrates imitation.','popularity of fashion and consumer goods demonstrates imitation.'),'danh từ đầu cụm sau giới từ','CONFIRM14 C18 fashion conjunct head stays')
assert.equal(label('offers significant [danh từ bổ nghĩa] and environmental benefits.','offers significant health and environmental benefits.'),'danh từ bổ nghĩa','CONFIRM14 C18 health shared-head modifier stays')
// CONFIRM11 C24 (de83 moved): động từ quá khứ hữu hạn của mệnh
// đề how không phải phân từ bổ nghĩa; trợ động từ mệnh đề chính
// trước wh-word không chi phối span. Quét 222 hint phân từ +
// 104 span -ed/-en, đọc tay: chỉ moved x2 sai.
assert.match(hint('Visitors can see how artistic styles, technologies and ideas moved across borders and can challenge the assumption that cultures developed in isolation.','moved','Phân từ bổ nghĩa đi với “across borders” trong câu mẫu.'),/^Động từ quá khứ/,'CONFIRM11 C24 moved finite verb')
assert.match(hint('A parent offered a raise may still leave paid employment.','offered','Phân từ bổ nghĩa đi với “a raise” trong câu mẫu.'),/^Phân từ bổ nghĩa/,'CONFIRM11 C24 offered reduced participle stays')
assert.match(hint('Waste released into a river upstream can reach farms.','released','Phân từ bổ nghĩa đi với “into a river” trong câu mẫu.'),/^Phân từ bổ nghĩa/,'CONFIRM11 C24 released reduced participle stays')
assert.match(hint('Most offenders released from prison go on to commit further crimes.','released','Phân từ quá khứ bổ nghĩa cho offenders, đi với “from prison” trong câu mẫu.'),/^Phân từ quá khứ bổ nghĩa/,'CONFIRM11 C24 offenders released stays')
// CONFIRM11 C15 corpus: câu kết printed books dùng device-free
// access (2025 de50 + 2026 de58), khớp điều kiện Tab 2.
if (overlay) {
  for (const key11 of [
    '2025/de50/view_b_stronger/conclusion/-/conclusion',
    '2026/de58/view_b_stronger/conclusion/-/conclusion']) {
    assert.match(overlay.records[key11].corrected.en,
      /need device-free access/, `CONFIRM11 C15 ${key11}`)
  }
  const de83 = overlay.records[
    '2026/de83/largely_agree/body1/primary/b1s2']
  assert.match(correctClozeHintVi(de83.cloze, de83.corrected.en),
    /^Động từ quá khứ/, 'CONFIRM11 C24 de83 corpus hint')
}
// Guard toàn corpus CONFIRM10: đúng 37 slot bổ nghĩa + and/or
// còn lại (shared-head đã đọc tay) và 13 gợi ý compound-head đã
// sửa nêu đúng đầu cụm; de26 agriculture là đầu cụm sau giới từ.
if (overlay) {
  let nmodCoord10 = 0
  for (const rec10 of Object.values(overlay.records)) {
    const en10 = rec10.corrected?.en || ''
    const frame10 = rec10.frame
      ? normalizeFrame(rec10.frame, en10) : null
    if (!frame10?.pattern) continue
    const aligned10 = alignedSlotTexts(frame10.pattern, en10) || []
    const lits10 = frame10.pattern.split(/\[[^\]]+\]/)
    frame10.slots.forEach((slot10, i10) => {
      if (slot10.labelVi !== 'danh từ bổ nghĩa') return
      const after10 = (lits10[i10 + 1] || '').trimStart()
      if (/^(and|or)\b/.test(after10) && aligned10[i10]) {
        nmodCoord10++
      }
    })
  }
  // CONFIRM13 C18 recount exact 37->41: increasing [business]
  // and cultural contact x4 là bổ nghĩa shared-head thật.
  // CONFIRM14 C18 recount exact 41->53: +12 triple dùng chung
  // đầu cụm nhãn bổ nghĩa (art/film/literature/puzzle x2/
  // school-office/television/ticket/promotion/school-closure
  // x3; solar là tính từ bổ nghĩa nên không vào đếm này).
  assert.equal(nmodCoord10, 53,
    'CONFIRM10 C18 corpus nmod+coordination recount')
  const de26 = overlay.records['2025/de26/default/body1/primary/b1s2']
  assert.equal(normalizeFrame(de26.frame, de26.corrected.en)
    .slots[0].labelVi, 'danh từ đầu cụm sau giới từ',
    'CONFIRM10 C18 de26 agriculture corpus')
  const hintHeads10 = [
    ['2025/de29/default/body2/primary/b2s5', 'training'],
    ['2025/de28/default/body2/primary/b2s5', 'guidance'],
    ['2026/de77/largely_disagree/body1/primary/b1_six_p_detail',
      'windows'],
    ['2026/de77/largely_agree/body2/primary/b2_six_p_detail',
      'windows'],
    ['2025/de14/default/body1/primary/b1s2', 'places'],
    ['2025/de39/completely_agree/body1/primary/b1s1', 'rules'],
    ['2026/de63/largely_disagree/body2/primary/b2_six_p_detail',
      'speed'],
    ['2026/de63/largely_agree/body1/primary/b1_six_p_detail',
      'speed'],
    ['2026/de117/largely_agree/body1/primary/b1_six_p_detail',
      'speed'],
    ['2026/de117/largely_disagree/body2/primary/b2_six_p_detail',
      'speed'],
    ['2026/de117/completely_disagree/body1/primary/b1_six_p_detail',
      'speed'],
    ['2026/de63/largely_agree/body2/primary/b2s1', 'measure'],
    ['2026/de77/largely_agree/body2/primary/b2s1', 'measure'],
  ]
  for (const [key10, head10] of hintHeads10) {
    assert.match(overlay.records[key10].cloze.hintVi,
      new RegExp(`bổ nghĩa cho “${head10}”`),
      `CONFIRM10 C24 corpus hint head ${key10}`)
  }
  console.log('confirm10 C18/C24 corpus guard:',
    { nmodCoord: nmodCoord10, hintHeads: hintHeads10.length })
}
}

/* CONFIRM9 C25 guards: rather-than/so-that tách động từ khỏi bổ ngữ.
   Ca đặt tên confirmation9 D #31/#33/#41 + quét toàn corpus cùng hình;
   negative control fronting rather/so tự nhiên phải giữ nguyên (C26). */
{
  const asmC25 = (pairs, groups = []) => ({
    chunks: pairs.map(([role, text], i) =>
      ({ id: `c${i + 1}`, role, text })),
    precedence: [],
    movable: groups.map(ids => ({ ids, variants:
      Object.fromEntries(ids.map(id => {
        const t = pairs[Number(id.slice(1)) - 1][1]
          .replace(/[.,;]\s*$/, '')
        return [id, {
          initial: `${t.charAt(0).toUpperCase()}${t.slice(1)},`,
          medial: `${t.charAt(0).toLowerCase()}${t.slice(1)},`,
          final: `${t.charAt(0).toLowerCase()}${t.slice(1)}` }]
      })) })),
    equivalent: [] })
  const okC25 = (name, a, order, exp) =>
    assert.equal(checkAssemblyOrder(a, order).ok, exp, name)
  // de128-2026: displace treo khi rather-than lên đầu.
  let a = asmC25([['subject_np', 'technology'],
    ['verb_phrase', 'also creates'],
    ['complement', 'new forms of crime'],
    ['verb_phrase', 'and can displace'],
    ['adverbial', 'rather than eliminate offending.']], [['c5']])
  okC25('C25 de128 rather fronted strands displace', a,
    ['c5', 'c1', 'c2', 'c3', 'c4'], false)
  okC25('C25 de128 original', a,
    ['c1', 'c2', 'c3', 'c4', 'c5'], true)
  // de33-2026: come + to-regard bổ ngữ + rather-than tương phản.
  a = asmC25([['subject_np', 'The child'],
    ['verb_phrase', 'can then come'],
    ['adverbial',
      'to regard reporting a problem as a threat to participation'],
    ['adverbial', 'rather than a normal part of training.']],
    [['c3'], ['c4']])
  okC25('C25 de33 rather wedged come/to-regard', a,
    ['c1', 'c2', 'c4', 'c3'], false)
  okC25('C25 de33 to-regard fronted strands come', a,
    ['c3', 'c4', 'c1', 'c2'], false)
  okC25('C25 de33 rather fronted natural', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  // de3-2026: so-that workers know + when bổ ngữ phải bound.
  a = asmC25([['subject_np', 'A supervisor'],
    ['verb_phrase', 'can arrange'], ['complement', 'cover'],
    ['subordinate_clause', 'so that workers know'],
    ['subordinate_clause',
      'when they will be able to take a meal break.']], [['c5']])
  okC25('C25 de3 bound so-that+when fronted', a,
    ['c4', 'c5', 'c1', 'c2', 'c3'], true)
  okC25('C25 de3 when alone strands know', a,
    ['c5', 'c1', 'c2', 'c3', 'c4'], false)
  okC25('C25 de3 when medial strands know', a,
    ['c1', 'c2', 'c3', 'c5', 'c4'], false)
  // de22-2025/de98-2025: rather-than + chunk tiếp nối bound.
  a = asmC25([['subject_np', 'A custodial sentence'],
    ['verb_phrase', 'also gives'],
    ['complement', "authorities time to assess each offender's risk"],
    ['verb_phrase', 'and plan supervised release,'],
    ['adverbial', 'rather than returning any offender,'],
    ['adverbial',
      'including a dangerous one, to the community with no controls in place.']],
    [['c5'], ['c6']])
  // CONFIRM14 C25: bound rather+including vẫn dangling khi đưa
  // lên đầu (chủ thể returning là authorities, không phải a
  // custodial sentence) nên fronted bị từ chối; bound chỉ còn
  // ý nghĩa không tách c5/c6 ở trật tự gốc.
  okC25('C25 de22 bound rather+including fronted dangling', a,
    ['c5', 'c6', 'c1', 'c2', 'c3', 'c4'], false)
  okC25('C25 de22 rather alone strands including', a,
    ['c5', 'c1', 'c2', 'c3', 'c4', 'c6'], false)
  okC25('C25 de22 including alone', a,
    ['c6', 'c1', 'c2', 'c3', 'c4', 'c5'], false)
  // de46-2025/de96-2026: rather-than nuốt mệnh đề chính so/and.
  a = asmC25([['subject_np', 'Technology'],
    ['verb_phrase', 'has changed'],
    ['adverbial',
      'rather than simply reduced crime, so effective policy must preserve its preventive benefits'],
    ['adverbial',
      'while strengthening protection and enforcement against cybercrime.']],
    [['c3'], ['c4']])
  okC25('C25 de46 rather+so-main fronted', a,
    ['c3', 'c1', 'c2', 'c4'], false)
  okC25('C25 de46 while fronted natural', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  a = asmC25([['subject_np', 'Species loss'],
    ['verb_phrase', 'is'],
    ['complement', 'the main environmental problem'],
    ['subordinate_clause',
      'because ecosystems depend on interacting organisms'],
    ['adverbial',
      'rather than isolated species, and extinction permanently removes part of that web.']],
    [['c4'], ['c5']])
  okC25('C25 de96 rather+and-main fronted', a,
    ['c5', 'c1', 'c2', 'c3', 'c4'], false)
  // de57-2025: rather-than chen giữa rest và with-bổ ngữ.
  a = asmC25([
    ['subject_np', 'Responsibility for solving environmental problems'],
    ['verb_phrase', 'should rest'],
    ['prepositional_phrase', 'with a single international organisation'],
    ['adverbial', 'rather than with each national government,'],
    ['subordinate_clause',
      'because cross-border problems need one body to coordinate action.']],
    [['c3'], ['c4'], ['c5']])
  okC25('C25 de57 rather wedged rest/with', a,
    ['c1', 'c2', 'c4', 'c3', 'c5'], false)
  okC25('C25 de57 rather fronted natural', a,
    ['c4', 'c5', 'c1', 'c2', 'c3'], true)
  // de61-2026: it is suggested + so-that kề nhau treo that.
  a = asmC25([['subject_np', 'Parents,'],
    ['main_clause', 'it is suggested,'],
    ['verb_phrase', 'should attend a parenting course every year'],
    ['subordinate_clause',
      'so that family life remains happy for children.']],
    [['c2'], ['c4']])
  okC25('C25 de61 suggested that so-that', a,
    ['c2', 'c4', 'c1', 'c3'], false)
  okC25('C25 de61 suggested before so-that final', a,
    ['c1', 'c3', 'c2', 'c4'], false)
  okC25('C25 de61 so-that fronted natural', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  okC25('C25 de61 suggested fronted natural', a,
    ['c2', 'c1', 'c3', 'c4'], true)
  // de82-2026: because chen trước rather-than mang động từ chính.
  a = asmC25([
    ['concession_clause',
      'Although unmanaged growth can worsen congestion,'],
    ['subject_np', 'I'],
    ['verb_phrase',
      'largely agree that encouraging people to live in cities'],
    ['adverbial',
      'rather than suburbs or the countryside is the best way to tackle traffic and transport problems,'],
    ['subordinate_clause',
      'because shorter distances and higher density make walking, cycling and frequent services practical for more people than any alternative.']],
    [['c1'], ['c4'], ['c5']])
  okC25('C25 de82 because wedged before rather+is', a,
    ['c2', 'c3', 'c5', 'c4', 'c1'], false)
  okC25('C25 de82 because fronted natural', a,
    ['c5', 'c1', 'c2', 'c3', 'c4'], true)
  // de56-2025: because nuốt mệnh đề chính trước argue that.
  a = asmC25([['main_clause', 'Some people argue that,'],
    ['subordinate_clause',
      'because postgraduate research budgets are limited, governments should fund only scientific research'],
    ['adverbial',
      'rather than disciplines they consider less useful.']],
    [['c2']])
  okC25('C25 de56 because-main before argue that', a,
    ['c2', 'c1', 'c3'], false)
  okC25('C25 de56 rather fronted in that-clause natural', a,
    ['c1', 'c3', 'c2'], true)
  // Negative control C26: fronting rather/so tự nhiên giữ nguyên.
  a = asmC25([
    ['subject_np', 'A comprehensive environmental strategy'],
    ['verb_phrase', 'should address'],
    ['complement', 'both transport sectors'],
    ['adverbial', 'rather than singling out one.']], [['c4']])
  okC25('C25 neg rather-Ving fronted', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  a = asmC25([['subject_np', 'Local growers'],
    ['verb_phrase', 'could combine'],
    ['complement', 'their deliveries'],
    ['subordinate_clause',
      'so that a supermarket receives a regular quantity through a single distribution point.']],
    [['c4']])
  okC25('C25 neg so-that complete fronted', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  a = asmC25([['subject_np', 'Sport'], ['verb_phrase', 'is'],
    ['complement', 'sometimes viewed as a distraction'],
    ['adverbial',
      'rather than a meaningful contribution to societal progress.']],
    [['c4']])
  okC25('C25 neg rather-NP viewed-as fronted', a,
    ['c4', 'c1', 'c2', 'c3'], true)
  // CONFIRM9 C25 mở rộng: 59 part to-infinitive sau VP không
  // rather/so đọc tay — 53 bổ ngữ catenative ban movable +
  // giữ kề VP–to, 6 adjunct mục đích giữ fronting tự nhiên.
  a = asmC25([['subject_np', 'people in large cities nowadays'],
    ['verb_phrase', 'tend'],
    ['adverbial', 'to live alone or in small family units,'],
    ['adverbial',
      'instead of sharing a home with several generations.']],
    [['c3'], ['c4']])
  okC25('C25-59 tend to-complement fronted strands tend', a,
    ['c3', 'c1', 'c2', 'c4'], false)
  okC25('C25-59 tend original', a,
    ['c1', 'c2', 'c3', 'c4'], true)
  a = asmC25([['subject_np', 'individuals'],
    ['verb_phrase', 'struggle'],
    ['adverbial', 'to meet basic needs such as housing,'],
    ['relative_clause',
      'which can be far more damaging than job dissatisfaction.']],
    [['c3']])
  okC25('C25-59 which-relative wedged struggle|which|to-meet', a,
    ['c1', 'c2', 'c4', 'c3'], false)
  a = asmC25([['linker', 'For example,'],
    ['subject_np', 'one household'],
    ['verb_phrase', 'may want'],
    ['adverbial', 'to travel frequently.']], [['c1']])
  okC25('C25-59 neg for-example parenthetical want|for example|to',
    a, ['c2', 'c3', 'c1', 'c4'], true)
  a = asmC25([['subject_np', 'students'],
    ['verb_phrase', 'learn'],
    ['adverbial', 'to analyse information'],
    ['verb_phrase', 'and distinguish between facts and fake news.']],
    [['c3']])
  okC25('C25-59 learn to-complement fronted changes scope', a,
    ['c3', 'c1', 'c2', 'c4'], false)
  a = asmC25([['subject_np', 'Several organisations'],
    ['verb_phrase', 'may compete'],
    ['adverbial', 'to recruit someone with experience.']],
    [['c3']])
  okC25('C25-59 neg compete purpose fronted natural', a,
    ['c3', 'c1', 'c2'], true)
  a = asmC25([['linker', 'For example,'],
    ['subject_np',
      'a student who spends a year travelling'],
    ['verb_phrase', 'may return'],
    ['adverbial',
      'to find former classmates already in their second year,'],
    ['adverbial', 'while still facing a full degree ahead.']],
    [['c1'], ['c4'], ['c5']])
  okC25('C25-59 neg return purpose fronted natural', a,
    ['c1', 'c4', 'c5', 'c2', 'c3'], true)
  console.log('confirm9 C25 guards: OK')
}

/* CONFIRM10 C25+C26 guards (confirm10 D #31/#53/#59 + quét toàn
   corpus cùng hình): medial subordinate phẩy cặp giữa chủ ngữ và
   động từ phải được nhận; at-a-time|when bound, when hạn định
   danh từ thời gian và chủ ngữ gerund duy nhất không movable tách. */
{
  const asm50 = pairs => ({
    chunks: pairs.map(([role, text], i) =>
      ({ id: `c${i + 1}`, role, text })),
    precedence: pairs.slice(1).map((_, i) => [`c${i + 1}`, `c${i + 2}`]),
    movable: [], equivalent: [] })
  const ok50 = (name, a, order, exp) =>
    assert.equal(checkAssemblyOrder(a, order).ok, exp, name)
  // C26 de1-2026: once medial giữa chủ ngữ và động từ.
  let a = asm50([['condition_clause',
      'Once the school stores its records in the portal,'],
    ['subject_np', 'it'], ['verb_phrase', 'can send'],
    ['complement',
      'the next round of forms through the same system with little additional work.']])
  ok50('C26 de1 once medial subject-verb', a,
    ['c2', 'c1', 'c3', 'c4'], true)
  ok50('C26 de1 once initial', a, ['c1', 'c2', 'c3', 'c4'], true)
  ok50('C26 de1 once final', a, ['c2', 'c3', 'c4', 'c1'], true)
  ok50('C26 de1 once verb-object split stays rejected', a,
    ['c2', 'c3', 'c1', 'c4'], false)
  // C26 although medial + while cuối câu gốc (de72-2025).
  a = asm50([['concession_clause',
      'Although some admired figures set a poor example,'],
    ['subject_np', 'I'], ['verb_phrase', 'believe'],
    ['complement', 'this trend is largely positive'],
    ['linker', 'overall,'],
    ['subordinate_clause',
      'because young people mainly admire visible achievement and skill,'],
    ['concession_clause',
      'while misconduct by a minority of celebrities is usually criticised publicly rather than simply copied.']])
  ok50('C26 de72 although medial, while final original', a,
    ['c2', 'c1', 'c3', 'c4', 'c5', 'c6', 'c7'], true)
  // C25 de64-2026: at a time | when bound một nhóm.
  a = asm50([['main_clause',
      'Replacing the least productive part of that session with a brisk walk adds movement'],
    ['prepositional_phrase', 'at a time'],
    ['subordinate_clause', 'when further study yields little.']])
  ok50('C25 de64 original', a, ['c1', 'c2', 'c3'], true)
  ok50('C25 de64 bound fronted', a, ['c2', 'c3', 'c1'], true)
  ok50('C25 de64 when detached final', a, ['c1', 'c3', 'c2'], false)
  ok50('C25 de64 at-a-time fronted alone', a,
    ['c2', 'c3', 'c1'].filter((_, i) => i !== 1).concat('c3'), false)
  // C25 de69/de111: when hạn định at the moment/on days.
  a = asm50([['subject_np', 'Delayed intervention'],
    ['verb_phrase', 'can leave'],
    ['complement', 'the teenager without guidance at the moment'],
    ['subordinate_clause',
      'when professional support would be especially valuable.']])
  ok50('C25 de69 original', a, ['c1', 'c2', 'c3', 'c4'], true)
  ok50('C25 de69 when fronted strands at-the-moment', a,
    ['c4', 'c1', 'c2', 'c3'], false)
  a = asm50([['subject_np',
      'A commuter who already has a reliable train nearby'],
    ['verb_phrase', 'can use'], ['complement', 'it on days'],
    ['subordinate_clause',
      'when there is no need to carry equipment by car.']])
  ok50('C25 de111 when fronted strands on-days', a,
    ['c4', 'c1', 'c2', 'c3'], false)
  // Negative control de153: allow extra time when = adjunct thật.
  a = asm50([['subject_np',
      'A parent accompanying a young child to a nearby school'],
    ['verb_phrase', 'can choose'],
    ['complement', 'a quieter crossing'],
    ['verb_phrase', 'and allow extra time'],
    ['subordinate_clause', 'when the child needs it.']])
  ok50('C25 de153 extra-time when fronted natural', a,
    ['c5', 'c1', 'c2', 'c3', 'c4'], true)
  // C25 de85-2026: chủ ngữ gerund duy nhất không movable cuối.
  a = asm50([['adverbial',
      'Adapting to a warming climate, rather than trying to halt it,'],
    ['verb_phrase', 'is proposed'],
    ['complement', 'as the wiser course.']])
  ok50('C25 de85 original', a, ['c1', 'c2', 'c3'], true)
  ok50('C25 de85 gerund subject final fragment', a,
    ['c2', 'c3', 'c1'], false)
  console.log('confirm10 C25+C26 guards: OK')
}

/* CONFIRM14 C27 guards (confirm14 D #30 de61-2025 + quét toàn
   corpus 8.294 record/8.592 part): parenthetical diễn ngôn
   medial phải render đủ cặp phẩy — phẩy đóng không bị quy tắc
   bỏ phẩy cắt mệnh đề hạn định/PP xoá, dạng final ", it is
   argued" trước since/while được chèn phẩy đóng, phẩy mở
   không bị chặn bởi dạng cuối mệnh đề cùng từ nối ở chỗ khác
   hay từ trước kết thúc bằng số. Negative: overall cuối mệnh
   đề gốc, where hạn định và if+and tích hợp vẫn bỏ phẩy. */
{
  const seed14 = overlay.records[
    '2025/de61/largely_agree/conclusion/-/conclusion']
  const seedPart14 = Array.isArray(seed14.assembly)
    ? seed14.assembly[0] : seed14.assembly
  const seedIds14 = seedPart14.chunks.map(c => c.id)
  assert(checkAssemblyOrder(seedPart14,
    ['c2', 'c3', 'c4', 'c1', 'c5', 'c6']).ok,
    'CONFIRM14 C27 seed on balance medial trước where được nhận')
  assert(checkAssemblyOrder(seedPart14, seedIds14).ok,
    'CONFIRM14 C27 seed trật tự gốc được nhận')
  assert.equal(assembleChunkText([
    'I largely agree that being unemployed is better than staying in a job one does not enjoy',
    'on balance,',
    'where essential living costs can still be met:',
    'lost income is a real cost.'],
    'On balance, I largely agree that being unemployed is better than staying in a job one does not enjoy where essential living costs can still be met: lost income is a real cost.'),
    'I largely agree that being unemployed is better than staying in a job one does not enjoy, on balance, where essential living costs can still be met: lost income is a real cost.',
    'CONFIRM14 C27 seed render đủ cặp phẩy on balance')
  // Variants phẩy đóng: for example+PP, on balance+to-PP,
  // it is argued dạng final+since, in my view+because,
  // therefore/as a result+where.
  assert.equal(assembleChunkText([
    'A pupil may struggle', 'for example,',
    'with an additional subject.'],
    'For example, a pupil may struggle with an additional subject.'),
    'A pupil may struggle, for example, with an additional subject.',
    'CONFIRM14 C27 for example giữ phẩy đóng trước with-PP')
  assert.equal(assembleChunkText([
    'Its benefits do not amount', 'on balance,',
    'to an important role in society.'],
    'On balance, its benefits do not amount to an important role in society.'),
    'Its benefits do not amount, on balance, to an important role in society.',
    'CONFIRM14 C27 on balance giữ phẩy đóng trước to-PP')
  assert.equal(assembleChunkText([
    'Children should not be forced to learn a foreign language at school,',
    ', it is argued',
    'since not every pupil has a natural aptitude for languages.'],
    'Children should not be forced to learn a foreign language at school, it is argued, since not every pupil has a natural aptitude for languages.'),
    'Children should not be forced to learn a foreign language at school, it is argued, since not every pupil has a natural aptitude for languages.',
    'CONFIRM14 C27 it is argued final chèn phẩy đóng trước since')
  assert.equal(assembleChunkText([
    'Workplace relationships complement each other,',
    ', in my view',
    'because colleagues provide daily contact.'],
    'In my view, workplace relationships complement each other because colleagues provide daily contact.'),
    'Workplace relationships complement each other, in my view, because colleagues provide daily contact.',
    'CONFIRM14 C27 in my view chèn phẩy đóng trước because')
  assert.equal(assembleChunkText([
    'Costs fall', 'therefore,', 'where supply is plentiful.'],
    'Therefore, costs fall where supply is plentiful.'),
    'Costs fall, therefore, where supply is plentiful.',
    'CONFIRM14 C27 therefore giữ phẩy đóng trước where')
  assert.equal(assembleChunkText([
    'Costs fall', 'as a result,', 'where supply is plentiful.'],
    'As a result, costs fall where supply is plentiful.'),
    'Costs fall, as a result, where supply is plentiful.',
    'CONFIRM14 C27 as a result giữ phẩy đóng trước where')
  // Variants phẩy mở: số đứng trước, overall chen chủ ngữ-động
  // từ khi câu gốc có overall cuối mệnh đề ở chỗ khác, it is
  // claimed/quy chiếu chen chủ ngữ-động từ.
  assert.equal(assembleChunkText([
    'Remaining in school until 18', 'more importantly,',
    'can give young people more time.'],
    'More importantly, remaining in school until 18 can give young people more time.'),
    'Remaining in school until 18, more importantly, can give young people more time.',
    'CONFIRM14 C27 phẩy mở sau số 18')
  assert.equal(assembleChunkText([
    'Although some admired figures set a poor example,', 'I',
    'overall,',
    'believe this trend is largely positive overall,',
    'because young people admire achievement.'],
    'Although some admired figures set a poor example, I believe this trend is largely positive overall, because young people admire achievement.'),
    'Although some admired figures set a poor example, I, overall, believe this trend is largely positive overall, because young people admire achievement.',
    'CONFIRM14 C27 I overall chèn phẩy mở, positive overall giữ nguyên')
  assert.equal(assembleChunkText([
    'Intelligence', 'it is claimed,',
    'is the most important quality.'],
    'Intelligence it is claimed, is the most important quality.'),
    'Intelligence, it is claimed, is the most important quality.',
    'CONFIRM14 C27 it is claimed chèn phẩy mở')
  assert.equal(assembleChunkText([
    'Film and video', 'some maintain,',
    'reveal more than written documents do.'],
    'Film and video some maintain, reveal more than written documents do.'),
    'Film and video, some maintain, reveal more than written documents do.',
    'CONFIRM14 C27 quy chiếu some maintain chèn phẩy mở')
  // Negatives: overall cuối mệnh đề gốc không chèn phẩy mở;
  // where hạn định / if+and tích hợp vẫn bỏ phẩy cắt.
  assert.equal(assembleChunkText([
    'I believe this trend is largely positive', 'overall,',
    'because young people admire achievement.'],
    'I believe this trend is largely positive overall, because young people admire achievement.'),
    'I believe this trend is largely positive overall, because young people admire achievement.',
    'CONFIRM14 C27 negative positive overall cuối mệnh đề giữ nguyên')
  assert.equal(assembleChunkText([
    'industries', 'Where image is commercially valuable,',
    'wealth can grow.'], 'x'),
    'Industries, where image is commercially valuable, wealth can grow.',
    'CONFIRM14 C27 negative where xếp chồng giữ phẩy tách mệnh đề')
  assert.equal(assembleChunkText([
    'A company may select a poor fit',
    'if presentation is valued above job-related ability,',
    'and incur the cost of recruiting again.'],
    'A company may select a poor fit if presentation is valued above job-related ability and incur the cost of recruiting again.'),
    'A company may select a poor fit if presentation is valued above job-related ability and incur the cost of recruiting again.',
    'CONFIRM14 C27 negative if+and tích hợp vẫn bỏ phẩy')
  // Corpus guard: mọi parenthetical movable chen medial trước
  // trigger (where/which/PP/subordinate/and-or), sau số, hoặc
  // giữa chủ ngữ-động từ mà trật tự được nhận thì render không
  // thiếu phẩy đóng/mở. Pin recount exact 1796/1368/0.
  const bare14 = /^(overall|on balance|all things considered|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance|in my view|therefore|consequently|as a result|in other words|in fact|moreover|furthermore|it is (?:argued|claimed|said|suggested|believed)|(?:some|many|others|critics|supporters|opponents|proponents|advocates|detractors|some people|many people)(?:\s+\w+ly)?\s+(?:maintain|maintains|argue|argues|claim|claims|contend|contends|assert|asserts|believe|believes|say|says|suggest|suggests|hold|holds|stress|stresses)),?$/i
  const trig14 = /^(where|which|who|when|since|because|while|although|with|on|to|in|for|and|or)\b/i
  let checked14 = 0, accepted14 = 0, bad14 = 0
  for (const rec of Object.values(overlay.records)) {
    const parts14 = Array.isArray(rec.assembly)
      ? rec.assembly : [rec.assembly]
    for (const part of parts14) {
      if (!part?.chunks) continue
      const movable14 = new Set(
        (part.movable || []).flatMap(g => g.ids || []))
      for (const target of part.chunks.filter(c =>
          movable14.has(c.id) && bare14.test(c.text.trim()))) {
        const rest14 = part.chunks.map(c => c.id)
          .filter(id => id !== target.id)
        for (let pos = 1; pos < rest14.length; pos++) {
          const prev14 = part.chunks.find(
            c => c.id === rest14[pos - 1])
          const next14 = part.chunks.find(c => c.id === rest14[pos])
          if (!trig14.test(next14.text.trim())
              && !/\d\s*$/.test(prev14.text.trim())
              && !(prev14.role === 'subject_np'
                && next14.role === 'verb_phrase')) continue
          const order14 = [...rest14.slice(0, pos), target.id,
            ...rest14.slice(pos)]
          checked14++
          if (!checkAssemblyOrder(part, order14).ok) continue
          accepted14++
          const group14 = (part.movable || []).find(g =>
            (g.ids || []).includes(target.id))
          const form14 = (group14?.variants
            || group14?.forms)?.[target.id]
          const disc14 = target.text.trim()
            .replace(/,$/, '').toLowerCase()
          const rendered14 = assembleChunkText(order14.map(id =>
            id === target.id
              ? (form14?.medial || `${disc14},`)
              : part.chunks.find(c => c.id === id).text),
            part.chunks.map(c => c.text).join(' '))
          const esc14 = disc14
            .replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
          if (new RegExp(`[,;:]\\s*${esc14}\\s+(where|which|who|when|since|because|while|although|with|on|to|in|for|and|or)\\b`, 'i')
                .test(rendered14)
              || new RegExp(`\\d\\s+${esc14},`, 'i')
                .test(rendered14)) bad14++
        }
      }
    }
  }
  assert.equal(checked14, 1800,
    'CONFIRM14 C27 corpus pool recount exact')
  assert.equal(accepted14, 1379,
    'CONFIRM15A C27 corpus accepted recount exact (1368->1378 parenthetical trước bổ ngữ nguyên mẫu)')
  assert.equal(bad14, 0,
    'CONFIRM14 C27 corpus parenthetical thiếu cặp phẩy')
  console.log('confirm14 C27 guards: OK',
    { checked14, accepted14, bad14 })
}


// CONFIRM15 slice A guards: bổ ngữ nguyên mẫu bắt buộc không ghi
// adverbial và không movable; mục đích thật/to giới từ giữ nguyên.
{
  const asm15 = (prev, target, tail = 'in practice.') =>
    deriveMovableAdjuncts({
      chunks: [
        { id: 'c1', role: 'main_clause', text: prev },
        { id: 'c2', role: 'adverbial', text: target },
        { id: 'c3', role: 'prepositional_phrase', text: tail },
      ],
      precedence: [['c1', 'c2'], ['c2', 'c3']],
      movable: [{ ids: ['c2'], variants: { c2: {
        initial: `${target.charAt(0).toUpperCase()}${target.slice(1).replace(/[.,]$/, '')},`,
        medial: `${target.replace(/[.,]$/, '')},`,
        final: target.replace(/[.,]$/, ''),
      } } }],
      equivalent: [],
    })
  const role15 = part => part.chunks.find(c => c.id === 'c2').role
  const movable15 = part => (part.movable || [])
    .some(g => (g.ids || []).includes('c2'))
  const complement15 = [
    // seed de2-2026 require + tân ngữ + to-V
    ['Painting and drawing require students',
      'to make choices, revise work and express ideas',
      'through factual subjects alone.'],
    // seed de82-2025 tend to-V
    ['Children raised in eco-conscious families tend',
      'to develop strong personal responsibility',
      'towards the environment.'],
    ['Students need', 'to practise regularly', 'before the test.'],
    ['Many graduates want', 'to work abroad', 'after university.'],
    ['Learners are able', 'to check their own answers', 'with a key.'],
    ['Prices are likely', 'to rise further', 'next year.'],
    ['The council made a decision', 'to close the library',
      'at weekends.'],
    ['The new rules force employers', 'to record every shift',
      'in writing.'],
    ['Selection allows schools', 'to deliver challenging lessons',
      'for each group.'],
    ['The app makes it easier', 'to compare prices', 'before buying.'],
    ['A designer could be asked', 'to revise a layout', 'for a client.'],
    ['Visitors have a chance', 'to explain their practices',
      'to residents.'],
    ['The main purpose of advertising is', 'to increase sales',
      'in the marketplace.'],
    ['Small shops may struggle', 'to sustain long hours',
      'without staff.'],
    ['Games are designed', 'to enhance cognitive skills',
      'through play.'],
  ]
  for (const [prev, target, tail] of complement15) {
    const part = asm15(prev, target, tail)
    assert.equal(role15(part), 'complement',
      `CONFIRM15A complement role: ${prev} | ${target}`)
    assert.equal(movable15(part), false,
      `CONFIRM15A complement not movable: ${prev} | ${target}`)
  }
  const purpose15 = [
    ['Science should receive more investment than other subjects',
      'to promote national development.', 'in the long term.'],
    ['Engineers can use this information', 'to revise components',
      'and plan maintenance.'],
    ['A graduate can walk', 'to work and save part of each pay.',
      'every month.'],
    ['A student may return', 'to find former classmates ahead,',
      'after a year abroad.'],
    ['A shop can combine pricing and return-customer offers',
      'to attract new buyers.', 'in a competitive market.'],
    ['Residents travel to a town simply', 'to ask about a form.',
      'at the public office.'],
    ['They do not need the same level of investment',
      'to be taught well.', 'in other subjects.'],
    ['Several organisations may compete',
      'to recruit someone with experience.', 'for a rare role.'],
  ]
  for (const [prev, target, tail] of purpose15) {
    const part = asm15(prev, target, tail)
    assert.equal(role15(part), 'adverbial',
      `CONFIRM15A purpose stays adverbial: ${prev} | ${target}`)
    assert.equal(movable15(part), true,
      `CONFIRM15A purpose stays movable: ${prev} | ${target}`)
  }
  // Mục đích thật ở đầu câu giữ adverbial + movable.
  const initial15 = deriveMovableAdjuncts({
    chunks: [
      { id: 'c1', role: 'adverbial', text: 'To tackle this issue,' },
      { id: 'c2', role: 'subject_np', text: 'governments' },
      { id: 'c3', role: 'verb_phrase', text: 'should act now.' },
    ],
    precedence: [['c2', 'c3']],
    movable: [{ ids: ['c1'], variants: { c1: {
      initial: 'To tackle this issue,',
      final: ', to tackle this issue',
    } } }],
    equivalent: [],
  })
  assert.equal(initial15.chunks[0].role, 'adverbial',
    'CONFIRM15A initial purpose stays adverbial')
  assert((initial15.movable || []).some(g => (g.ids || []).includes('c1')),
    'CONFIRM15A initial purpose stays movable')
  // FINALFIX shape A adjacent: bổ ngữ nguyên mẫu bị ghi
  // prepositional_phrase (lát Bright 13 ID; refuse đã có ở guard
  // lát Poet bên dưới nên khử trùng tại đây) phải render
  // complement; "to" giới từ thật giữ prepositional_phrase.
  const asmPP = (prev, target) => deriveMovableAdjuncts({
    chunks: [
      { id: 'c1', role: 'main_clause', text: prev },
      { id: 'c2', role: 'prepositional_phrase', text: target },
      { id: 'c3', role: 'adverbial', text: 'in practice.' },
    ],
    precedence: [['c1', 'c2'], ['c2', 'c3']],
    movable: [{ ids: ['c2'], variants: { c2: {
      initial: `${target.charAt(0).toUpperCase()}${target.slice(1).replace(/[.,]$/, '')},`,
      final: target.replace(/[.,]$/, ''),
    } } }],
    equivalent: [],
  })
  const ppComplement = [
    ['An operator may need', 'to check equipment under pressure.'],
    ['A teenager may learn', 'to focus on one movement at a time.'],
    ['People often want', 'to look younger.'],
    ['Several ordinary tasks can begin', 'to fill most of the day.'],
    ['It will be possible', 'to sit down and eat it.'],
    ['Increasing fuel prices is the best way',
      "to tackle the world's environmental problems."],
    ['It preserves the ability', 'to tell local stories.'],
    ['Harm that is much harder', 'to undo than a missed opportunity.'],
  ]
  for (const [prev, target] of ppComplement) {
    assert.equal(role15(asmPP(prev, target)), 'complement',
      `FINAL-A PP-render complement role: ${prev} | ${target}`)
    assert.equal(movable15(asmPP(prev, target)), false,
      `FINAL-A PP-render complement not movable: ${prev} | ${target}`)
  }
  const ppTrue = [
    ['Parents should be entitled', 'to time off work.'],
    ['This can lead', 'to success just as reliably.'],
    ['Workers may return', 'to crime out of desperation.'],
  ]
  for (const [prev, target] of ppTrue) {
    assert.equal(role15(asmPP(prev, target)), 'prepositional_phrase',
      `FINAL-A true PP stays PP: ${prev} | ${target}`)
  }
  console.log('final-A PP-render guards: OK', {
    complement: ppComplement.length, truePP: ppTrue.length })
  console.log('confirm15A guards: OK', {
    complement: complement15.length, purpose: purpose15.length + 1 })
}

// FINALFIX shape A guards (tích hợp lát Poet A01-A13 + lát Bright
// nửa sau 13 ID, overlap de68-2025 refuse; integrator khử trùng
// guard/pin pending): bổ ngữ nguyên mẫu bắt buộc từng ghi
// adverbial (de148-2026 sót) hoặc prepositional_phrase kề đầu bổ
// ngữ phải render complement và không movable; de91-2025 "just
// to reach" mục đích thật render adverbial, không complement,
// không movable; mục đích đầu câu và to giới từ + NP giữ nguyên.
// Corpus guard quét normalized toàn bộ academic-v2: đúng 27 ca =
// 26 complement (13 lát Poet + 13 lát Bright ngoài overlap, gồm
// de29-2025 "encouraged to progress" integrator bắt bằng diff
// render vs HEAD) + 1 adverbial de91, pending 0.
{
  const normFA = text => String(text || '').toLowerCase()
    .replace(/[’]/g, "'").replace(/[^a-z0-9' -]+/g, ' ')
    .replace(/\s+/g, ' ').trim()
  const asmFA = (prev, target, role = 'prepositional_phrase') =>
    deriveMovableAdjuncts({
      chunks: [
        { id: 'c1', role: 'main_clause', text: prev },
        { id: 'c2', role, text: target },
        { id: 'c3', role: 'adverbial', text: 'in practice.' },
      ],
      precedence: [['c1', 'c2'], ['c2', 'c3']],
      movable: [{ ids: ['c2'], variants: { c2: {
        initial: `${target.charAt(0).toUpperCase()}${target.slice(1).replace(/[.,]$/, '')},`,
        final: target.replace(/[.,]$/, ''),
      } } }],
      equivalent: [],
    })
  const roleFA = part => part.chunks.find(c => c.id === 'c2').role
  const movableFA = part => (part.movable || [])
    .some(g => (g.ids || []).includes('c2'))
  // 9 signature duy nhất phủ 13 ca (de42 x3, de45 x3).
  const fixedFA = [
    ['Campaigns can make a working product feel inadequate or '
      + 'create reasons for existing customers',
      'to buy again sooner or in larger quantities.', 'adverbial'],
    ['For example, during a homestay, a student may need',
      'to clarify an unfamiliar custom'],
    ['A rule inherited from elders asks', 'to be obeyed'],
    ['For example, a retired shop worker who practises painting '
      + 'every weekend can gradually learn', 'to mix colours'],
    ['Many working parents struggle',
      'to balance demanding jobs with school drop-off and '
      + 'pick-up schedules,'],
    ['Readers who cannot afford a recurring fee can therefore '
      + 'continue',
      'to consult reporting on local decisions and public services.'],
    ['For instance, a programmer interrupted by a message halfway '
      + 'through a difficult problem may need',
      'to reread several lines of code before the logic comes back.'],
    ['National action tends',
      'to be more directly effective and responsive than distant '
      + 'international mandates.'],
    ['Many employers refuse',
      'to hire people with criminal convictions, and communities '
      + 'often reject those with criminal records,'],
  ]
  for (const [prev, target, role] of fixedFA) {
    const part = asmFA(prev, target, role)
    assert.equal(roleFA(part), 'complement',
      `FINALFIX-A complement role: ${prev} | ${target}`)
    assert.equal(movableFA(part), false,
      `FINALFIX-A complement not movable: ${prev} | ${target}`)
  }
  // Âm tính: to giới từ + NP giữ PP; de91 mục đích thật thành
  // adverbial (không complement) và không movable.
  const keptFA = [
    ['This can lead', 'to financial strain on households,'],
  ]
  for (const [prev, target] of keptFA) {
    assert.equal(roleFA(asmFA(prev, target)), 'prepositional_phrase',
      `FINALFIX-A kept PP (prepositional): ${target}`)
  }
  const purposeFA = asmFA(
    'An elderly man might ask a neighbour to drive him in a loop '
      + 'around the restricted zone just',
    'to reach a pharmacy a few minutes from his home.')
  assert.equal(roleFA(purposeFA), 'adverbial',
    'FINALFIX-A de91 purpose adverbial, not complement')
  assert.equal(movableFA(purposeFA), false,
    'FINALFIX-A de91 purpose not movable')
  const initialFA = deriveMovableAdjuncts({
    chunks: [
      { id: 'c1', role: 'prepositional_phrase',
        text: 'To address this crisis,' },
      { id: 'c2', role: 'subject_np', text: 'governments' },
      { id: 'c3', role: 'verb_phrase', text: 'should act now.' },
    ],
    precedence: [['c2', 'c3']],
    movable: [{ ids: ['c1'], variants: { c1: {
      initial: 'To address this crisis,',
      final: ', to address this crisis',
    } } }],
    equivalent: [],
  })
  assert.equal(initialFA.chunks[0].role, 'prepositional_phrase',
    'FINALFIX-A initial purpose stays prepositional_phrase')
  // Corpus: liệt kê ứng viên từ chunk gốc normalized, chỉ derive
  // các part ứng viên (27 ca: 26 complement + de91 adverbial).
  const poolVerbsFA = new Set(('buy clarify be mix balance consult '
    + 'reread hire reach sit undo check focus tackle look fill tell '
    + 'progress')
    .split(' '))
  const fixedSigFA = new Set(fixedFA.map(([prev, target]) =>
    `${normFA(prev)}|${normFA(target)}`))
  let fixedCorpusFA = 0, brightCorpusFA = 0, purposeCorpusFA = 0
  const avFA = readJson('academic-v2.json')
  for (const prompt of avFA.prompts) {
    for (const stance of Object.values(prompt.stances || {})) {
      for (const t of stance.tab3_sentence_structure || []) {
        const parts = Array.isArray(t.assembly) ? t.assembly
          : t.assembly ? [t.assembly] : []
        for (const rawPart of parts) {
          ;(rawPart.chunks || []).forEach((chunk, idx) => {
            if (idx === 0) return
            if (!['adverbial', 'prepositional_phrase']
              .includes(chunk.role)) return
            const wordsFA = normFA(chunk.text).split(' ')
            if (wordsFA[0] !== 'to' || !poolVerbsFA.has(wordsFA[1])) {
              return
            }
            const prevFA = normFA((rawPart.chunks || [])
              .slice(0, idx).map(c => c.text).join(' '))
            const isFixedFA = [...fixedSigFA].some(sig => {
              const [prevSig, chunkSig] = sig.split('|')
              return normFA(chunk.text) === chunkSig
                && prevFA.endsWith(prevSig.split(' ').slice(-6).join(' '))
            })
            const derivedFA = deriveMovableAdjuncts(rawPart)
            const renderedFA = derivedFA.chunks
              .find(c => c.id === chunk.id)
            const renderedMovableFA = (derivedFA.movable || [])
              .some(g => (g.ids || []).includes(chunk.id))
            const isPurposeFA = normFA(chunk.text)
              === 'to reach a pharmacy a few minutes from his home'
            // adverbial ngoài signature Poet (de112 "to be taught
            // well" mục đích thật, de35/de57-2026 đã complement từ
            // CONFIRM15) không thuộc pool shape A này.
            if (!isPurposeFA && !isFixedFA
                && chunk.role !== 'prepositional_phrase') return
            if (isPurposeFA) {
              purposeCorpusFA++
              assert.equal(renderedFA.role, 'adverbial',
                `FINALFIX-A corpus de91 adverbial: ${prompt.year}/`
                + `${prompt.id} | ${chunk.text}`)
            } else {
              if (isFixedFA) fixedCorpusFA++
              else brightCorpusFA++
              assert.equal(renderedFA.role, 'complement',
                `FINALFIX-A corpus complement: ${prompt.year}/`
                + `${prompt.id} | ${chunk.text}`)
            }
            assert.equal(renderedMovableFA, false,
              `FINALFIX-A corpus not movable: ${prompt.year}/`
              + `${prompt.id} | ${chunk.text}`)
          })
        }
      }
    }
  }
  assert.equal(fixedCorpusFA, 13,
    'FINALFIX-A corpus fixed A01-A13 recount exact')
  assert.equal(brightCorpusFA, 13,
    'FINALFIX-A corpus Bright half minus de68 overlap + de29 recount')
  assert.equal(purposeCorpusFA, 1,
    'FINALFIX-A corpus de91 purpose recount exact')
  console.log('finalfixA guards: OK', {
    signatures: fixedFA.length, fixedCorpusFA, brightCorpusFA,
    purposeCorpusFA, total27: fixedCorpusFA + brightCorpusFA
      + purposeCorpusFA })
}

// HT-08 9 blocking (Nam BAN-SUA-9-BLOCKING-HT08, 24/12/2026):
// named guards so B1-B9 cannot regress silently.
{
  const av9 = readJson('academic-v2.json')
  const prompt9 = (y, id) => av9.prompts.find(p => p.year === y && p.id === id)
  const vocab9 = (y, id, n) => prompt9(y, id).tab2_vocabulary[n - 1]
  const concl9 = prompt9(2026, 'de144').stances.view_a_stronger.slots
    .find(s => s.slot === 'conclusion')
  assert(!/review or special tax/.test(concl9.en)
    && /government cap would also restrict rewards/.test(concl9.en),
    'HT08 B1 de144 conclusion cap-only scope')
  assert.equal(vocab9(2025, 'de73', 10).pos,
    'noun [singular, usually the mainstream]', 'HT08 B2 mainstream pos')
  assert(/Không phân biệt hai cụm bằng quy mô/.test(
    vocab9(2025, 'de14', 4).near_synonym_conditions), 'HT08 B3 food security cond')
  assert(/không thay hai thuật ngữ cho nhau/.test(
    vocab9(2025, 'de16', 6).near_synonym_conditions), 'HT08 B4 cross/intercultural cond')
  assert(!/bền vững/.test(vocab9(2026, 'de91', 7).vi), 'HT08 B5 viable gloss')
  assert(/không hàm ý họ thích vì cùng một lý do/.test(
    vocab9(2026, 'de99', 8).near_synonym_conditions), 'HT08 B6 shared preference cond')
  assert.equal(vocab9(2026, 'de28', 8).pos, 'verb [I, T]', 'HT08 B7 retrain pos')
  assert(/collocation trung tính/.test(
    vocab9(2026, 'de147', 9).near_synonym_conditions), 'HT08 B8 attract attention cond')
  assert(/ISO 31000/.test(
    vocab9(2026, 'de29', 7).near_synonym_conditions), 'HT08 B9 risk assessment cond')
  console.log('ht08-9blocking guards: OK', { items: 9 })
}

// FINALFIX shape B guards (Nam, HT-06): chủ ngữ gerund / mệnh đề
// chính ghi sai role phải render đúng và không movable; 6 ca âm
// tính đã chốt giữ nguyên. Fixture + corpus pin đúng số bản sao.
{
  const asmB = (chunks, movable = []) => deriveMovableAdjuncts({
    chunks: chunks.map(([id, role, text]) => ({ id, role, text })),
    precedence: chunks.slice(1).map((c, i) => [chunks[i][0], c[0]]),
    movable, equivalent: [],
  })
  const rolesB = part => part.chunks.map(c => c.role).join(',')
  const movableB = (part, id) => (part.movable || [])
    .some(g => (g.ids || []).includes(id))
  const movableFixtureB = (id, text) => [{ ids: [id], variants: {
    [id]: { initial: text, medial: text, final: text } } }]

  // de71-2025 g7 s3
  const de71B = asmB([
    ['c1', 'main_clause', 'Even where a flight is discretionary,'],
    ['c2', 'adverbial', 'discouraging it does little to shift demand'],
    ['c3', 'condition_clause',
      'if the train alternative is too slow or infrequent to be usable.'],
  ], movableFixtureB('c2', 'discouraging it does little to shift demand'))
  assert.equal(rolesB(de71B), 'concession_clause,main_clause,condition_clause',
    'FINALFIX-B de71 roles')
  assert.equal(movableB(de71B, 'c2'), false, 'FINALFIX-B de71 main not movable')
  // de79-2025 b2s1
  const de79B = asmB([
    ['c1', 'main_clause', 'For short urban journeys where cycling is safe,'],
    ['c2', 'adverbial', 'replacing car trips'],
    ['c3', 'prepositional_phrase', 'with bicycle travel'],
    ['c4', 'verb_phrase', 'is'],
    ['c5', 'complement', 'generally the better development.'],
  ])
  assert.equal(rolesB(de79B),
    'prepositional_phrase,subject_np,prepositional_phrase,verb_phrase,complement',
    'FINALFIX-B de79 roles')
  assert.equal(movableB(de79B, 'c2'), false, 'FINALFIX-B de79 subject not movable')
  // de85-2026 intro1
  const de85B = asmB([
    ['c1', 'adverbial',
      'Adapting to a warming climate, rather than trying to halt it,'],
    ['c2', 'verb_phrase', 'is proposed'],
    ['c3', 'complement', 'as the wiser course.'],
  ], movableFixtureB('c1',
    'Adapting to a warming climate, rather than trying to halt it,'))
  assert.equal(rolesB(de85B), 'subject_np,verb_phrase,complement',
    'FINALFIX-B de85 intro1 roles')
  assert.equal(movableB(de85B, 'c1'), false,
    'FINALFIX-B de85 subject not movable')
  // de113-2026 b2s1
  const de113B = asmB([
    ['c1', 'adverbial', 'Relocating large companies,'],
    ['c2', 'subject_np', 'factories and their employees to the countryside'],
    ['c3', 'verb_phrase', 'can solve'],
    ['c4', 'complement', 'much of the traffic and housing pressure on '
      + 'major cities by distributing jobs and housing demand more widely.'],
  ], movableFixtureB('c1', 'Relocating large companies,'))
  assert.equal(rolesB(de113B), 'subject_np,subject_np,verb_phrase,complement',
    'FINALFIX-B de113 roles')
  assert.equal(movableB(de113B, 'c1'), false,
    'FINALFIX-B de113 subject not movable')
  // de66-2025 b2s1: tách PP + subject
  const de66B = asmB([
    ['c1', 'main_clause', 'For fields where a degree is not essential, '
      + 'vocational education, entrepreneurship and workplace progression'],
    ['c2', 'verb_phrase', 'can lead'],
    ['c3', 'prepositional_phrase', 'to success just as reliably.'],
  ])
  assert.equal(rolesB(de66B),
    'prepositional_phrase,subject_np,verb_phrase,prepositional_phrase',
    'FINALFIX-B de66 split roles')
  assert.equal(de66B.chunks.map(c => c.text).join(' '),
    'For fields where a degree is not essential, vocational education, '
      + 'entrepreneurship and workplace progression can lead '
      + 'to success just as reliably.',
    'FINALFIX-B de66 split reconstructs sentence')
  assert((de66B.precedence || []).some(([a, b]) => a === 'c1' && b === 'c1b')
    && (de66B.precedence || []).some(([a, b]) => a === 'c1b' && b === 'c2'),
    'FINALFIX-B de66 split precedence')
  // Trật tự gốc theo id chưa tách vẫn được nhận (mở rộng c1b),
  // đảo PP/chủ ngữ bị từ chối.
  const de66RawB = {
    chunks: [
      { id: 'c1', role: 'main_clause',
        text: 'For fields where a degree is not essential, '
          + 'vocational education, entrepreneurship and '
          + 'workplace progression' },
      { id: 'c2', role: 'verb_phrase', text: 'can lead' },
      { id: 'c3', role: 'prepositional_phrase',
        text: 'to success just as reliably.' },
    ],
    precedence: [['c1', 'c2'], ['c2', 'c3']],
    movable: [], equivalent: [],
  }
  assert(checkAssemblyOrder(de66RawB, ['c1', 'c2', 'c3']).ok,
    'FINALFIX-B de66 raw original order accepted')
  assert(checkAssemblyOrder(de66RawB, ['c1', 'c1b', 'c2', 'c3']).ok,
    'FINALFIX-B de66 derived order accepted')
  assert(!checkAssemblyOrder(de66RawB, ['c1b', 'c1', 'c2', 'c3']).ok,
    'FINALFIX-B de66 subject-before-PP rejected')
  // de35-2026 x3: complement -> main_clause
  const de35B = asmB([
    ['c1', 'complement', 'Checking that fact early gives the student time'],
    ['c2', 'adverbial', 'to compare a recognised route'],
    ['c3', 'prepositional_phrase', 'with the one they first considered.'],
  ])
  assert.equal(rolesB(de35B), 'main_clause,complement,prepositional_phrase',
    'FINALFIX-B de35 roles')
  assert.equal(movableB(de35B, 'c1'), false, 'FINALFIX-B de35 main not movable')

  // Âm tính giữ nguyên: de85 result, de102 Working/Banning, de22 Living.
  const negativeB = [
    [['c1', 'main_clause',
      'At some point the town may have to relocate buildings'],
     ['c2', 'subject_np', 'that earlier defences'],
     ['c3', 'verb_phrase', 'were designed to protect.']],
    [['c1', 'subject_np', 'Working on that decision in training'],
     ['c2', 'verb_phrase', 'gives'],
     ['c3', 'complement',
      'the players something concrete to do with their disappointment.']],
    [['c1', 'subject_np', 'Banning competitions'],
     ['c2', 'verb_phrase', 'removes'],
     ['c3', 'complement', 'that public judgement']],
    [['c1', 'subject_np', 'Living together'],
     ['c2', 'verb_phrase', 'allows'],
     ['c3', 'complement', 'relatives to notice small needs that might '
      + 'never justify arranging a separate visit.']],
  ]
  for (const chunks of negativeB) {
    const part = asmB(chunks)
    assert.equal(rolesB(part), chunks.map(c => c[1]).join(','),
      `FINALFIX-B negative unchanged: ${chunks[0][2]}`)
    assert.equal(movableB(part, 'c1'), false,
      `FINALFIX-B negative not movable: ${chunks[0][2]}`)
  }

  // Corpus pin: đúng số bản sao đã quét, render đúng role/movable.
  const avB = readJson('academic-v2.json')
  const corpusB = {
    de71: [/discouraging it does little/,
      'concession_clause,main_clause,condition_clause', 'c2', 1],
    de79: [/replacing car trips with bicycle travel/,
      'prepositional_phrase,subject_np,prepositional_phrase,verb_phrase,complement',
      'c2', 1],
    de85intro: [/Adapting to a warming climate/,
      'subject_np,verb_phrase,complement', 'c1', 1],
    de113: [/Relocating large companies/,
      'subject_np,subject_np,verb_phrase,complement', 'c1', 1],
    de66: [/For fields where a degree is not essential/,
      'prepositional_phrase,subject_np,verb_phrase,prepositional_phrase',
      'c1b', 1],
    de35: [/Checking that fact early/,
      'main_clause,complement,prepositional_phrase', 'c1', 3],
    de85result: [/At some point the town/,
      'main_clause,subject_np,verb_phrase', 'c1', 1],
    de102working: [/Working on that decision in training/,
      'subject_np,verb_phrase,complement', 'c1', 2],
    de102banning: [/Banning competitions/,
      'subject_np,verb_phrase,complement,adverbial', 'c1', 1],
    de22: [/Living together allows/,
      'subject_np,verb_phrase,complement', 'c1', 2],
  }
  const countsB = Object.fromEntries(
    Object.keys(corpusB).map(k => [k, 0]))
  for (const prompt of avB.prompts) {
    for (const stance of Object.values(prompt.stances || {})) {
      for (const t of stance.tab3_sentence_structure || []) {
        for (const [key, [re, roles, id]] of Object.entries(corpusB)) {
          if (!re.test(t.example_en || '')) continue
          const parts = Array.isArray(t.assembly)
            ? t.assembly : [t.assembly]
          for (const raw of parts) {
            const part = deriveMovableAdjuncts(raw, t.example_en)
            assert.equal(rolesB(part), roles,
              `FINALFIX-B corpus ${key} roles: ${t.example_en}`)
            assert.equal(movableB(part, id), false,
              `FINALFIX-B corpus ${key} not movable: ${t.example_en}`)
            countsB[key]++
          }
        }
      }
    }
  }
  for (const [key, [, , , expected]] of Object.entries(corpusB)) {
    assert.equal(countsB[key], expected,
      `FINALFIX-B corpus ${key} count recount exact`)
  }
  console.log('finalfix-nam-b guards: OK', { fixtures: 6, negatives: 4,
    corpus: countsB })
}

// G2G3 INTEGRATED GUARDS (HT-06: Bright + Nam + Poet + 11 IDs)
{
  const rOf = key => {
    const r = overlay?.records?.[key]
    assert(r, `G2G3 missing record ${key}`)
    return r
  }
  const partsOf = (r, en) => assemblySentenceParts(r.assembly, en || r.corrected?.en || '')
    .map(p => deriveMovableAdjuncts(p.assembly, p.en))
  // 11 blocking IDs of Nam: all 11 must pass on integrated corpus
  assert.equal(partsOf(rOf('2026/de141/advantages_outweigh/body1/primary/b1s2'))[0].chunks.map(c => c.role).join(','),
    'subject_np,verb_phrase,complement,verb_phrase,main_clause', 'G2G3 ID1 de141')
  assert.equal(partsOf(rOf('2026/de26/largely_agree/body1/primary/b1s2'))[0].chunks[2].text,
    'narrow income gaps', 'G2G3 ID2 de26')
  assert.equal(partsOf(rOf('2026/de108/largely_agree/body1/primary/b1_six_p_detail'))[0].chunks
    .find(c => c.text.includes('while the offender is unable'))?.role, 'subordinate_clause', 'G2G3 ID3 de108')
  assert.equal(partsOf(rOf('2025/de63/integrated/body2/primary/b2s5'))[0].chunks[3].role,
    'verb_phrase', 'G2G3 ID4 de63 VP2')
  assert(correctClozeHintVi(rOf('2025/de63/integrated/body2/primary/b2s5').cloze,
    rOf('2025/de63/integrated/body2/primary/b2s5').corrected?.en || '').includes('spends most evenings'),
    'G2G3 ID4 de63 hint')
  assert.equal(partsOf(rOf('2025/de101/default/body2/primary/b2s3'))[0].chunks[3].text,
    'family, friendships, and personal well-being.', 'G2G3 ID5 de101')
  assert(partsOf(rOf('2026/de98/largely_disagree/intro/-/intro2')).at(-1).chunks
    .some(c => c.role === 'main_clause' && c.text.startsWith('wider choice')), 'G2G3 ID6 de98')
  assert.equal(partsOf(rOf('2026/de121/largely_disagree/body1/primary/b1_six_p_branch'))[0].chunks
    .find(c => c.text.includes('while water passes through it'))?.role, 'subordinate_clause', 'G2G3 ID7 de121')
  assert.equal(partsOf(rOf('2026/de23/view_b_stronger/body2/primary/b2s2'))[0].chunks.map(c => c.role).join(','),
    'subject_np,verb_phrase,complement,main_clause', 'G2G3 ID8 de23')
  assert.equal(partsOf(rOf('2026/de1/guided-positive/body2/sample/b2s3'))[0].chunks
    .find(c => c.text.includes('while an office team updates'))?.role, 'subordinate_clause', 'G2G3 ID9 de1 guided')
  assert.equal(rOf('2026/de154/advantages_outweigh/body1/primary/b1_six_p_branch').assembly.chunks
    .find(c => c.text.startsWith('to use the same roads'))?.role, 'complement', 'G2G3 ID10 de154 stored+derived')
  const raw2026Str = JSON.stringify(readJson('2026.json'))
  assert(raw2026Str.includes('as well as learn that it happened') && !raw2026Str.includes('as well as learning that it happened'),
    'G2G3 ID11 de130 parallelism')
  assert(raw2026Str.includes('as well as provide the stories') && !raw2026Str.includes('as well as providing the stories'),
    'G2G3 de133 parallelism')
  assert(!raw2026Str.includes('face extra time'), 'G2G3 de141 non-native phrase absent')
  console.log('g2g3-integrated guards: OK (11/11 IDs + Bright 447 + Nam + Poet)')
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
