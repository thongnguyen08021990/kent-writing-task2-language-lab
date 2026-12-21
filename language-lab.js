// KENT English · IELTS Writing Task 2 Language Lab (academic-v2 logic).
//
// Nguyên tắc (pilot/TAB-LOGIC-SPEC.md): render không bịa nội dung học thuật.
// Mọi khẳng định dạy học đến từ overlay academic-v2 (tuỳ chọn) hoặc từ chính
// câu đã chốt (span nguyên văn, cue kiểm chứng biên từ). Thiếu overlay thì
// hiện trạng thái thiếu trung thực, không lấp bằng mẫu chung.
//
// Overlay: academic-v2.json đặt cạnh module này (fragments được merge thành
// file đó). Caller có thể truyền sẵn qua options.overlay; nếu không, module
// tự fetch tương đối theo import.meta.url và lặng lẽ suy giảm khi file chưa
// có / không đọc được. options.overlay === null tắt hẳn việc fetch.
import { topics } from './lab-topics.js'

/* ------------------------------------------------------------------ */
/* Bảng tra chức năng: (section, title nguyên chuỗi) -> function      */
/* ------------------------------------------------------------------ */
export const FUNCTION_TABLE = {
  'intro|Diễn đạt lại đề': 'paraphrase',
  'intro|Lập trường của bài': 'stance',
  'body1|Luận điểm chính': 'topic_sentence',
  'body2|Luận điểm chính': 'topic_sentence',
  'body1|Lý do trực tiếp': 'reason',
  'body2|Lý do trực tiếp': 'reason',
  'body1|Lý do bổ sung': 'additional_reason',
  'body2|Lý do bổ sung': 'additional_reason',
  'body1|Cơ chế': 'mechanism',
  'body2|Cơ chế': 'mechanism',
  'body1|Cụ thể hóa': 'specification',
  'body2|Cụ thể hóa': 'specification',
  'body1|Minh họa': 'example',
  'body2|Minh họa': 'example',
  'body1|Bằng chứng': 'evidence',
  'body2|Bằng chứng': 'evidence',
  'body1|Hệ quả': 'consequence',
  'body2|Hệ quả': 'consequence',
  'body1|So sánh': 'comparison',
  'body2|So sánh': 'comparison',
  'body1|Nhượng bộ': 'concession',
  'body2|Nhượng bộ': 'concession',
  'body1|Cân trọng lượng': 'weighing',
  'body2|Cân trọng lượng': 'weighing',
  'body1|Giới hạn/điều kiện': 'limitation',
  'body2|Giới hạn/điều kiện': 'limitation',
  'body1|Khía cạnh bổ sung': 'additional_aspect',
  'body2|Khía cạnh bổ sung': 'additional_aspect',
  'body1|Ý nghĩa rộng hơn': 'wider_significance',
  'body2|Ý nghĩa rộng hơn': 'wider_significance',
  'body1|Làm rõ ý': 'clarification',
  'body2|Làm rõ ý': 'clarification',
  'body1|Nối về đề bài': 'link_back',
  'body2|Nối về đề bài': 'link_back',
  'body1|Tổng hợp hai phía': 'synthesis',
  'body2|Tổng hợp hai phía': 'synthesis',
  'body1|evaluation': 'weighing',
  'body2|evaluation': 'weighing',
  'conclusion|Khép lập luận': 'conclusion',
  'conclusion|Kết luận': 'conclusion',
}
// Title lạ đã biết: vẫn gắn nhãn nhưng bắt buộc review, không đoán lặng lẽ.
export const REVIEW_TITLES = new Set(['evaluation'])

export const FUNCTION_LABELS = {
  paraphrase: 'Diễn đạt lại đề', stance: 'Lập trường của bài',
  topic_sentence: 'Luận điểm chính của đoạn', reason: 'Lý do trực tiếp',
  additional_reason: 'Lý do bổ sung', mechanism: 'Cơ chế / cách vận hành',
  specification: 'Cụ thể hóa', example: 'Minh họa', evidence: 'Bằng chứng',
  consequence: 'Hệ quả', comparison: 'So sánh', concession: 'Nhượng bộ',
  weighing: 'Cân trọng lượng', limitation: 'Giới hạn / điều kiện',
  additional_aspect: 'Khía cạnh bổ sung', wider_significance: 'Ý nghĩa rộng hơn',
  clarification: 'Làm rõ ý', link_back: 'Nối về đề bài',
  synthesis: 'Tổng hợp', conclusion: 'Kết luận', unknown: 'Chưa phân loại',
}
export const MODIFIER_LABELS = {
  concession: 'có nhượng bộ', comparison: 'có so sánh', condition: 'có điều kiện',
  contrast: 'có tương phản', addition: 'có bổ sung',
}
export const RELATION_LABELS = {
  restatement: 'Diễn đạt lại ý trước', stance_forecast: 'Báo trước lập trường',
  reason: 'Đưa lý do', mechanism: 'Giải thích cơ chế', specification: 'Cụ thể hóa',
  example: 'Đưa ví dụ', evidence: 'Đưa bằng chứng', consequence: 'Nêu hệ quả',
  addition: 'Bổ sung ý', contrast: 'Tương phản với ý trước',
  concession: 'Nhượng bộ', comparison: 'So sánh', weighing: 'Cân trọng lượng',
  limitation: 'Nêu giới hạn / điều kiện', synthesis: 'Tổng hợp',
  conclusion: 'Khép lập luận', sequence: 'Tiếp nối trình tự',
}
export const TRANSFORM_LABELS = {
  lexical_substitution: 'Thay từ vựng', voice_change: 'Đổi thể chủ động/bị động',
  nominalisation: 'Danh từ hóa', clause_restructure: 'Đổi cấu trúc mệnh đề',
  word_class_change: 'Đổi loại từ', quantifier_preserved: 'Giữ nguyên lượng từ',
  attribution_change: 'Đổi cách quy chiếu quan điểm', scope_preserved: 'Giữ nguyên phạm vi',
}
export const NEAR_SYNONYM_LABELS = {
  substitutable_in_context: 'Thay được trong ngữ cảnh này (đã thử thay)',
  narrower: 'Nghĩa hẹp hơn', broader: 'Nghĩa rộng hơn',
  related_not_substitutable: 'Liên quan nhưng không thay trực tiếp được',
  register_variant: 'Khác sắc thái / văn phong',
}
export const SLOT_TYPE_LABELS = {
  noun_phrase: 'cụm danh từ', clause: 'mệnh đề đầy đủ (S + V)',
  verb_ing: 'V-ing', bare_infinitive: 'động từ nguyên mẫu không to',
  to_infinitive: 'to + động từ', adjective_phrase: 'cụm tính từ',
  adverbial: 'trạng ngữ', prepositional_phrase: 'cụm giới từ',
}
export const ROLE_LABELS = {
  subject_np: 'cụm danh từ chủ ngữ', verb_phrase: 'cụm động từ chính',
  that_clause: 'mệnh đề that', main_clause: 'mệnh đề chính',
  subordinate_clause: 'mệnh đề phụ', concession_clause: 'mệnh đề nhượng bộ',
  condition_clause: 'mệnh đề điều kiện', relative_clause: 'mệnh đề quan hệ',
  linker: 'từ nối', adverbial: 'trạng ngữ', prepositional_phrase: 'cụm giới từ',
  object_np: 'cụm danh từ tân ngữ', complement: 'bổ ngữ', example_phrase: 'cụm ví dụ', part: 'mảnh câu',
}

/* ------------------------------------------------------------------ */
/* Lexicon từ nối đóng: chỉ PHÁT HIỆN trong câu, không gán chức năng  */
/* ------------------------------------------------------------------ */
export const LINKER_LEXICON = [
  'on the other hand', 'more importantly', 'in contrast', 'for example',
  'for instance', 'as a result', 'in addition', 'in conclusion', 'in practice',
  'on balance', 'this means that', 'one reason is that', 'admittedly',
  'however', 'nevertheless', 'furthermore', 'moreover', 'consequently',
  'therefore', 'overall', 'thus',
].sort((a, b) => b.length - a.length)

const isWordChar = ch => !!ch && /[A-Za-z0-9'’-]/u.test(ch)

// Span an toàn: offset khớp nguyên văn + biên từ hai phía (spec §6.1).
export function spanIsSafe(text, span) {
  if (!text || !span || typeof span.text !== 'string' || !span.text) return false
  const { start, end } = span
  if (!Number.isInteger(start) || !Number.isInteger(end)) return false
  if (start < 0 || end > text.length || end <= start) return false
  if (text.slice(start, end) !== span.text) return false
  if (isWordChar(text[start - 1]) || isWordChar(text[end])) return false
  return true
}

// Mọi vị trí cue khớp nguyên văn theo biên từ (không phân biệt hoa/thường).
export function findCueOccurrences(text, cue) {
  const out = []
  if (!text || !cue || !String(cue).trim()) return out
  const hay = text.toLowerCase(), needle = String(cue).trim().toLowerCase()
  let i = hay.indexOf(needle)
  while (i !== -1) {
    const end = i + needle.length
    if (!isWordChar(text[i - 1]) && !isWordChar(text[end])) {
      out.push({ start: i, end, text: text.slice(i, end) })
    }
    i = hay.indexOf(needle, i + 1)
  }
  return out
}

// Từ nối thật ở đầu câu hoặc sau dấu . / ; trong record hai câu.
export function detectLinker(en) {
  if (!en) return null
  const starts = [0]
  for (let i = 0; i < en.length; i++) {
    if ((en[i] === '.' || en[i] === ';') && en[i + 1] === ' ') starts.push(i + 2)
  }
  for (const start of starts) {
    const rest = en.slice(start).toLowerCase()
    for (const phrase of LINKER_LEXICON) {
      if (rest.startsWith(phrase) && !isWordChar(en[start + phrase.length])) {
        return { start, end: start + phrase.length, text: en.slice(start, start + phrase.length) }
      }
    }
  }
  return null
}

/* ------------------------------------------------------------------ */
/* Classifier: overlay > bảng chính xác (section,title) > unknown     */
/* ------------------------------------------------------------------ */
// Title biên tập chi tiết (vd "Luận điểm chính (nhượng bộ)", "Báo trước hai
// phần", "Cơ chế / lý do bổ sung") ánh xạ về chức năng chuẩn theo tiền tố;
// chi tiết trong ngoặc thành modifier, không rơi xuống unknown/fallback.
const TITLE_PREFIX_FUNCTIONS = [
  ['Luận điểm chính', 'topic_sentence'], ['Quan điểm đối lập', 'topic_sentence'],
  ['Cơ chế', 'mechanism'], ['Hệ quả', 'consequence'], ['Minh họa', 'example'],
  ['So sánh', 'comparison'], ['Nhượng bộ', 'concession'],
  ['Báo trước', 'stance'], ['Nêu lập trường', 'stance'],
  ['Diễn đạt lại đề', 'paraphrase'],
]
export function functionForTitle(section, title) {
  const t = String(title || '').trim()
  const exact = FUNCTION_TABLE[`${section}|${t}`]
  if (exact) return exact
  for (const [prefix, fn] of TITLE_PREFIX_FUNCTIONS) {
    if (t.startsWith(prefix)) {
      // intro/conclusion không suy diễn chéo section
      if (section === 'intro' && !['paraphrase', 'stance'].includes(fn)) return undefined
      if (section === 'conclusion' && fn !== 'conclusion') return undefined
      if ((section === 'body1' || section === 'body2') && ['paraphrase', 'stance'].includes(fn)) return undefined
      return fn
    }
  }
  return undefined
}
export function classifyRecord(record, overlayRecord) {
  const detected = detectLinker(record?.en || '')
  if (overlayRecord?.function) {
    return {
      fn: overlayRecord.function, source: 'overlay',
      modifiers: Array.isArray(overlayRecord.modifiers) ? overlayRecord.modifiers : [],
      needsReview: false, detectedLinker: detected,
    }
  }
  const title = String(record?.title || '').trim()
  const fn = functionForTitle(record?.section, title)
  if (!fn) return { fn: 'unknown', source: 'unknown', modifiers: [], needsReview: true, detectedLinker: detected }
  const modifiers = []
  if (/nhượng bộ/i.test(title) && fn === 'topic_sentence') modifiers.push('concession')
  if (/đối lập|tương phản/i.test(title) && fn === 'topic_sentence') modifiers.push('contrast')
  let needsReview = REVIEW_TITLES.has(title)
  // Xung đột bề mặt (vd Luận điểm chính mở đầu bằng từ nhượng bộ/tương phản):
  // gắn modifier ứng viên + review, không tự đổi chức năng/frame/linker.
  const head = detected?.text.toLowerCase()
  if (fn === 'topic_sentence' && head === 'admittedly') { modifiers.push('concession'); needsReview = true }
  if (fn === 'topic_sentence' && ['however', 'nevertheless', 'in contrast', 'on the other hand'].includes(head)) {
    modifiers.push('contrast'); needsReview = true
  }
  return { fn, source: 'table', modifiers, needsReview, detectedLinker: detected }
}

export function canonicalRecordKey(year, topicId, stanceId, section, routeId, slotId) {
  const route = (section === 'body1' || section === 'body2') ? (routeId || '-') : '-'
  return `${year}/${topicId}/${stanceId || '-'}/${section}/${route}/${slotId}`
}

// Chuẩn hoá overlay: nhận object đơn, mảng fragments, {fragments:[...]},
// hoặc schema pilot của fragments ({prompts:[...]} với tab1..tab4 + slots
// đã sửa) — schema pilot được chuyển sang overlay academic-v2 tại đây để
// academic-v2.json merge từ fragments render được ngay, không cần bước
// chuyển đổi riêng. Route của slots pilot là route chính nên khoá dùng '*'
// (chỉ áp cho route chính/mẫu, xem lookupRecordOverlay).
const FUNCTION_RELATION = {
  paraphrase: 'restatement', stance: 'stance_forecast', topic_sentence: 'sequence',
  reason: 'reason', additional_reason: 'addition', mechanism: 'mechanism',
  specification: 'specification', example: 'example', evidence: 'evidence',
  consequence: 'consequence', comparison: 'comparison', concession: 'concession',
  weighing: 'weighing', limitation: 'limitation', additional_aspect: 'addition',
  wider_significance: 'consequence', clarification: 'specification',
  link_back: 'addition', synthesis: 'synthesis', conclusion: 'conclusion',
}
function makeFrame(pattern) {
  const markers = [...String(pattern || '').matchAll(/\[([^\]]+)\]/g)].map(m => m[1])
  const slots = markers.map(label => ({
    labelVi: label,
    type: /mệnh đề|clause/i.test(label) ? 'clause'
      : /V-ing/i.test(label) ? 'verb_ing'
      : /^to\b|to \+/i.test(label) ? 'to_infinitive'
      : /tính từ/i.test(label) ? 'adjective_phrase'
      : /trạng/i.test(label) ? 'adverbial'
      : /giới từ/i.test(label) ? 'prepositional_phrase'
      : label.split(/\s+/).length > 6 ? 'clause' : 'noun_phrase',
  }))
  return { pattern, slots, noteVi: '' }
}
function deriveRelation(item) {
  const rel = item?.relation || item?.near_synonym_relation
  if (rel && NEAR_SYNONYM_LABELS[rel]) return rel
  const c = String(item?.near_synonym_conditions || item?.constraintVi || '')
  if (/không tương đương|không thay|không thể thay|chưa.*kiểm chứng/i.test(c)) return 'related_not_substitutable'
  if (/thay được|thay nhau được|tương đương|cùng nghĩa|gần như thay/i.test(c)) return 'substitutable_in_context'
  const term = String(item?.term || '').toLowerCase(), near = String(item?.near_synonym || '').toLowerCase()
  const cl = c.toLowerCase()
  if (/hẹp hơn/.test(cl)) return (near && cl.indexOf(near) >= 0 && cl.indexOf(near) < cl.indexOf('hẹp hơn')) ? 'narrower' : 'broader'
  if (/rộng hơn/.test(cl)) return (near && cl.indexOf(near) >= 0 && cl.indexOf(near) < cl.indexOf('rộng hơn')) ? 'broader' : 'narrower'
  if (/sắc thái|văn phong|trang trọng/i.test(c)) return 'register_variant'
  return 'related_not_substitutable'
}
function convertPilotPrompt(prompt, out) {
  if (!prompt?.id || !prompt?.year) return false
  // Mẫu guided của de1 được đặt tên de1-guided, stance positive/negative.
  const guided = String(prompt.id).endsWith('-guided')
  const topicId = guided ? String(prompt.id).slice(0, -'-guided'.length) : prompt.id
  const topicKey = `${prompt.year}/${topicId}`
  const mapStance = stanceId => (guided && ['positive', 'negative'].includes(stanceId)
    ? `guided-${stanceId}` : stanceId)
  const vocabItems = (prompt.tab2_vocabulary || []).filter(v => v?.term).map(v => ({
    term: v.term,
    ipa: String(v.ipa_br || v.ipa || '').replace(/^\/|\/$/g, ''),
    pos: v.pos || '', vi: v.vi || '', usageKind: v.usage_kind || '',
    exampleEn: v.example_en || '', exampleVi: v.example_vi || '',
    nearSynonym: v.near_synonym ? {
      term: v.near_synonym, relation: deriveRelation(v),
      constraintVi: v.near_synonym_conditions
        || 'Chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.',
      ...(deriveRelation(v) === 'substitutable_in_context' && v.example_en && v.term
        && v.example_en.toLowerCase().includes(v.term.toLowerCase())
        ? { substitutionTest: (v.example_en.replace(new RegExp(v.term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i'), v.near_synonym)).replace(/^./, ch => ch.toUpperCase()) }
        : {}),
    } : null,
  }))
  const cardPatch = prompt.topic_card_patch || prompt.topic_pair_patch || prompt.topic_pair_correction
  out.topics[topicKey] = {
    ...(out.topics[topicKey] || {}),
    taskNoteVi: prompt.task_type || '',
    vocab: vocabItems,
    ...(cardPatch?.term ? {
      topicVocab: {
        term: cardPatch.term,
        ipa: String(cardPatch.ipa_br || cardPatch.ipa || '').replace(/^\/|\/$/g, ''),
        pos: cardPatch.pos || '', vi: cardPatch.vi || '',
        nearSynonym: cardPatch.near_synonym ? {
          term: cardPatch.near_synonym,
          ipa: String(cardPatch.near_synonym_ipa_br || '').replace(/^\/|\/$/g, ''),
          relation: deriveRelation(cardPatch),
          constraintVi: cardPatch.near_synonym_conditions
            || 'Chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.',
          ...(deriveRelation(cardPatch) === 'substitutable_in_context' && prompt.question && cardPatch.term
            && prompt.question.toLowerCase().includes(cardPatch.term.toLowerCase())
            ? { substitutionTest: prompt.question.replace(new RegExp(cardPatch.term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i'), cardPatch.near_synonym) }
            : deriveRelation(cardPatch) === 'substitutable_in_context'
              ? { substitutionTest: `In this context, “${cardPatch.near_synonym}” can replace “${cardPatch.term}” without changing the claim.` }
              : {}),
        } : null,
      },
    } : {}),
  }
  const para = prompt.tab1_paraphrase || {}
  const paraphrase = {
    alternatives: (para.paraphrases || []).filter(a => a?.en)
      .map(a => ({ en: a.en, vi: a.vi || '', noteVi: a.note || '' })),
    analysisVi: Array.isArray(para.analysis) ? para.analysis : [],
    pitfallsVi: Array.isArray(para.pitfalls) ? para.pitfalls : [],
  }
  const ensureStance = stanceId => {
    const key = `${topicKey}/${mapStance(stanceId)}`
    if (!out.stances[key]) out.stances[key] = { argumentChain: [], paraphrase }
    return out.stances[key]
  }
  for (const [rawStanceId, stance] of Object.entries(prompt.stances || {})) {
    const stanceId = mapStance(rawStanceId)
    out.stances[`${topicKey}/${stanceId}`] = {
      label: stance.label || '', positionVi: stance.position || '',
      argumentChain: Array.isArray(stance.tab4_argument_chain) ? stance.tab4_argument_chain : [],
      paraphrase,
    }
    const tab3 = new Map((stance.tab3_sentence_structure || []).map(x => [x.slot, x]))
    for (const slot of stance.slots || []) {
      if (!slot?.slot || !slot?.en || !slot?.section) continue
      const route = (slot.section === 'body1' || slot.section === 'body2') ? (slot.route || '*') : '-'
      const key = `${topicKey}/${stanceId}/${slot.section}/${route}/${slot.slot}`
      const structure = tab3.get(slot.slot)
      const fn = functionForTitle(slot.section, structure?.function || slot.title || '')
      const vocab = []
      for (const item of vocabItems) {
        if (LINKER_LEXICON.includes(item.term.trim().toLowerCase())) continue
        const hit = findCueOccurrences(slot.en, item.term)[0]
        if (hit) {
          vocab.push({
            span: hit, lemma: item.term, ipa: item.ipa, pos: item.pos, vi: item.vi,
            nearSynonym: item.nearSynonym,
          })
        }
      }
      out.records[key] = {
        ...(fn ? { function: fn, relationToPrev: /^\s*(admittedly|it is true that|granted)\b/i.test(slot.en) ? 'concession' : /^\s*(more importantly|most importantly|above all)\b/i.test(slot.en) ? 'weighing' : /^\s*(however|nevertheless|nonetheless|in contrast|by contrast|on the other hand)\b/i.test(slot.en) ? 'contrast' : (fn==='link_back' && slot.section!=='conclusion' ? 'addition' : FUNCTION_RELATION[fn]) } : {}),
        mark: slot.mark || '', title: slot.title || '',
        corrected: {
          en: slot.en, vi: slot.vi || '', idea: slot.idea || '',
          words: Array.isArray(slot.words) ? slot.words : [],
          ...(slot.title ? { title: slot.title } : {}),
          ...(slot.mark ? { mark: slot.mark } : {}),
        },
        ...(structure?.formula
          ? { frame: makeFrame(structure.formula) } : {}),
        ...('cloze' in (structure || {}) ? { cloze: structure.cloze } : {}),
        ...(structure?.clozeReasonVi ? { clozeReasonVi: structure.clozeReasonVi } : {}),
        ...('assembly' in (structure || {}) ? { assembly: structure.assembly } : {}),
        ...(structure?.assemblyReasonVi ? { assemblyReasonVi: structure.assemblyReasonVi } : {}),
        ...(vocab.length ? { vocab } : {}),
      }
    }
  }
  // Stance-level slot_patches (batch D/E/F): cùng cách chuyển như top-level.
  for (const [rawStanceId, stance] of Object.entries(prompt.stances || {})) {
    for (const patch of stance.slot_patches || []) {
      const data = patch.fields || patch
      if (!data.en || !patch.section || !patch.slot) continue
      const key = `${topicKey}/${mapStance(rawStanceId)}/${patch.section}/${patch.route || '-'}/${patch.slot}`
      const fn = functionForTitle(patch.section, data.title || '')
      out.records[key] = {
        ...(out.records[key] || {}), ...(fn ? { function: fn } : {}),
        corrected: { en: data.en, vi: data.vi || '', idea: data.idea || '',
          words: Array.isArray(data.words) ? data.words : [],
          ...(data.title ? { title: data.title } : {}) },
        ...(data.structure ? { frame: makeFrame(data.structure) } : {}),
      }
    }
  }
  // Biến thể slot_patches: patch từng slot theo khoá chuẩn, kèm tab4 chains.
  const RELATIONS = new Set(Object.keys(RELATION_LABELS))
  for (const patch of prompt.slot_patches || []) {
    const data = patch.patched || patch.patch || patch.fields || patch
    if (!data.en) continue
    const targets = patch.applies_to?.length ? patch.applies_to
      : patch.anchor ? [patch.anchor]
      : patch.key ? [(() => {
          const [, , stance, section, route, slot] = patch.key.split('/')
          return { stance, section, route, slot }
        })()]
      : [{ stance: patch.stance, section: patch.section, route: patch.route, slot: patch.slot }]
    for (const target of targets) {
      if (!target?.stance || !target?.section || !target?.slot) continue
      ensureStance(target.stance)
      const key = `${topicKey}/${mapStance(target.stance)}/${target.section}/${target.route || '-'}/${target.slot}`
      const fn = functionForTitle(target.section, data.tab3?.function || data.title || '')
      const vocab = []
      for (const item of vocabItems) {
        if (LINKER_LEXICON.includes(item.term.trim().toLowerCase())) continue
        const hit = findCueOccurrences(data.en, item.term)[0]
        if (hit) vocab.push({ span: hit, lemma: item.term, ipa: item.ipa, pos: item.pos, vi: item.vi, nearSynonym: item.nearSynonym })
      }
      out.records[key] = {
        ...(out.records[key] || {}),
        ...(fn ? { function: fn } : {}),
        mark: patch.mark || data.mark || '',
        corrected: {
          en: data.en, vi: data.vi || '', idea: data.idea || '',
          words: Array.isArray(data.words) ? data.words : [],
          ...(data.title ? { title: data.title } : {}),
        },
        ...((data.tab3?.formula || data.structure)
          ? { frame: makeFrame(data.tab3?.formula || data.structure) } : {}),
        ...('cloze' in (data.tab3 || {}) ? { cloze: data.tab3.cloze } : {}),
        ...('assembly' in (data.tab3 || {}) ? { assembly: data.tab3.assembly } : {}),
        ...(vocab.length ? { vocab } : {}),
      }
    }
  }
  const chains = prompt.tab4_argument_chains || prompt.tab4_chains || []
  const chainEntries = Array.isArray(chains)
    ? chains.map(c => [c.stance, c.chain || c.steps || []])
    : Object.entries(chains).map(([stance, c]) => [stance, c.steps || c.chain || []])
  for (const [stanceId, steps] of chainEntries) {
    if (!stanceId) continue
    const stanceOv = ensureStance(stanceId)
    for (const step of steps || []) {
      if (typeof step === 'string') { stanceOv.argumentChain.push(step); continue }
      if (!step?.to) continue
      const [section, route, slot] = String(step.to).split('/')
      if (!section || !slot) continue
      const key = `${topicKey}/${mapStance(stanceId)}/${section}/${route || '-'}/${slot}`
      const record = out.records[key] ||= {}
      if (RELATIONS.has(step.relation)) record.relationToPrev = step.relation
      else if (step.relation) record.relationNoteVi = step.note_vi || step.relation
      if (step.note_vi && !record.relationNoteVi) record.relationNoteVi = step.note_vi
      if (step.linker_or_reference && record.corrected?.en) {
        const hit = findCueOccurrences(record.corrected.en, step.linker_or_reference)[0]
        if (hit) record.linker = { span: hit, kind: 'linker', vi: '' }
      } else if (step.linker_or_reference === null && !('linker' in record)) {
        record.linker = null
      }
    }
  }
  return true
}
export function normalizeOverlay(raw) {
  if (!raw || typeof raw !== 'object') return null
  const flatten = value => Array.isArray(value) ? value.flatMap(flatten)
    : Array.isArray(value?.fragments) ? value.fragments.flatMap(flatten) : [value]
  const parts = flatten(raw)
  const out = { version: 'academic-v2', topics: {}, stances: {}, records: {} }
  let seen = false
  for (const part of parts) {
    if (!part || typeof part !== 'object') continue
    for (const bucket of ['topics', 'stances', 'records']) {
      if (part[bucket] && typeof part[bucket] === 'object') {
        Object.assign(out[bucket], part[bucket]); seen = true
      }
    }
    if (Array.isArray(part.prompts)) {
      for (const prompt of part.prompts) if (convertPilotPrompt(prompt, out)) seen = true
      out.convertedFrom = 'pilot-prompts'
    }
    if (part.generatedFrom) out.generatedFrom = part.generatedFrom
  }
  return seen ? out : null
}

/* ------------------------------------------------------------------ */
/* Cloze + assembly: chấm thuần, dùng chung cho UI và check.js        */
/* ------------------------------------------------------------------ */
export function normalizeAnswer(value) {
  return String(value ?? '').trim().replace(/\s+/g, ' ').replace(/\.+$/, '').toLowerCase()
}
// Che mọi đáp án được chấp nhận khỏi văn bản hiển thị trước bài tập
// (frame/ghi chú/ý), để đáp án không lộ trước lần thử đầu tiên.
export function maskClozeAnswers(text, cloze) {
  let out = String(text || '')
  const answers = [...(cloze?.answers || [cloze?.span?.text])]
    .filter(Boolean).sort((a, b) => b.length - a.length)
  for (const answer of answers) {
    const escaped = String(answer).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    out = out.replace(new RegExp(`(?<![A-Za-z'’-])${escaped}(?![A-Za-z'’-])`, 'gi'), '____')
  }
  return out
}
export function clozeAccepts(cloze, value) {
  if (!normalizeAnswer(value)) return false
  const answers = Array.isArray(cloze?.answers) && cloze.answers.length
    ? cloze.answers : [cloze?.span?.text]
  return answers.some(a => normalizeAnswer(a) === normalizeAnswer(value))
}

function equivalentClasses(assembly) {
  const parent = new Map((assembly?.chunks || []).map(c => [c.id, c.id]))
  const find = x => { while (parent.get(x) !== x) { parent.set(x, parent.get(parent.get(x))); x = parent.get(x) } return x }
  for (const group of assembly?.equivalent || []) {
    const ids = (Array.isArray(group) ? group : group?.ids || []).filter(id => parent.has(id))
    for (let i = 1; i < ids.length; i++) parent.set(find(ids[i]), find(ids[0]))
  }
  return id => find(id)
}

// Trả {ok, violated:[beforeId,afterId]|null, reason}. Một trật tự chỉ đúng khi
// ĐỒNG THỜI: (1) mọi cặp precedence được thoả; (2) các chunk không movable
// giữ nguyên thứ tự tương đối như câu gốc (kể cả khi precedence không ghi đủ
// mọi cặp); (3) mỗi chunk movable chỉ đứng ở đầu câu hoặc cuối câu — không
// bao giờ ở giữa. Với hai chunk movable, điều này buộc đúng một chunk ở đầu
// (một mệnh đề được đưa lên đầu) và chunk còn lại ở cuối; hai mệnh đề movable
// xếp chồng ở đầu, hoặc cả hai dồn về cuối, đều bị từ chối vì dạng initial/
// final của chúng không ghép được ở vị trí đó. Xét tương đương chunk giống hệt
// nhau (thử mọi cách gán id trong cùng nhóm equivalent, tối đa 6 chunk nên
// brute force an toàn).
export function checkAssemblyOrder(assembly, chosenIds) {
  const chunks = assembly?.chunks || []
  const ids = chunks.map(c => c.id)
  if (!Array.isArray(chosenIds) || chosenIds.length !== ids.length
      || new Set(chosenIds).size !== ids.length
      || chosenIds.some(id => !ids.includes(id))) {
    return { ok: false, violated: null, incomplete: true }
  }
  const cls = equivalentClasses(assembly)
  const precedence = (assembly.precedence || []).filter(
    p => Array.isArray(p) && ids.includes(p[0]) && ids.includes(p[1]) && cls(p[0]) !== cls(p[1]))
  const movable = new Set()
  for (const group of assembly.movable || []) {
    for (const id of (Array.isArray(group) ? group : group?.ids || [])) {
      if (ids.includes(id)) movable.add(id)
    }
  }
  const fixedOriginal = ids.filter(id => !movable.has(id))
  const assignments = []
  const used = new Set(), current = []
  ;(function build(pos) {
    if (pos === chosenIds.length) { assignments.push([...current]); return }
    for (const id of ids) {
      if (used.has(id) || cls(id) !== cls(chosenIds[pos])) continue
      used.add(id); current.push(id); build(pos + 1); current.pop(); used.delete(id)
    }
  })(0)
  const violatedIn = order => precedence.filter(([a, b]) => order.indexOf(a) > order.indexOf(b))
  const fixedOrderOk = order => {
    const fixed = order.filter(id => !movable.has(id))
    return fixed.length === fixedOriginal.length
      && fixed.every((id, i) => id === fixedOriginal[i])
  }
  const movableEndsOk = order => {
    let initial = 0, final = 0
    for (const id of movable) {
      const pos = order.indexOf(id)
      if (pos === 0) initial++
      else if (pos === order.length - 1) final++
      else return false
    }
    // At most one fronted movable and at most one final movable.
    return initial <= 1 && final <= 1
  }
  if (assignments.some(order => violatedIn(order).length === 0
      && fixedOrderOk(order) && movableEndsOk(order))) {
    return { ok: true, violated: null }
  }
  const always = precedence.find(pair => assignments.every(order => violatedIn(order).includes(pair)))
  if (always) return { ok: false, violated: always, reason: 'precedence' }
  if (assignments.every(order => !movableEndsOk(order))) {
    return { ok: false, violated: null, reason: 'movable_position' }
  }
  if (assignments.every(order => !fixedOrderOk(order))) {
    // First inverted pair of non-movable chunks, for the feedback line.
    const fixed = chosenIds.filter(id => !movable.has(id))
    for (let i = 0; i < fixed.length; i++) {
      for (let j = i + 1; j < fixed.length; j++) {
        if (fixedOriginal.indexOf(fixed[i]) > fixedOriginal.indexOf(fixed[j])) {
          return { ok: false, violated: [fixed[j], fixed[i]], reason: 'fixed_order' }
        }
      }
    }
    return { ok: false, violated: null, reason: 'fixed_order' }
  }
  return { ok: false, violated: precedence[0] || null, reason: 'precedence' }
}

function hashSeed(text) {
  let h = 2166136261
  for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 16777619) }
  return h >>> 0
}
// Xáo trộn có seed theo record; tránh mọi trật tự hợp lệ nếu tồn tại trật tự sai.
export function shuffleChunks(assembly, seedText, attempt = 0) {
  const chunks = [...(assembly?.chunks || [])]
  let state = hashSeed(`${seedText}#${attempt}`) || 1
  const rand = () => { state = (Math.imul(state, 1103515245) + 12345) >>> 0; return state / 4294967296 }
  let best = chunks
  for (let tries = 0; tries < 60; tries++) {
    const arr = [...chunks]
    for (let i = arr.length - 1; i > 0; i--) {
      const j = Math.floor(rand() * (i + 1));[arr[i], arr[j]] = [arr[j], arr[i]]
    }
    best = arr
    if (!checkAssemblyOrder(assembly, arr.map(c => c.id)).ok) return arr
  }
  return best
}

/* ------------------------------------------------------------------ */
/* CSS: giữ palette KENT (navy #09233F, cam #E14530), container query */
/* ------------------------------------------------------------------ */
const css = `
dialog[open]:has(.t2lab){width:min(980px,96vw)!important;max-width:96vw;max-height:92dvh;padding:0!important;border:none;border-radius:15px;overflow:auto}
#panel:has(.t2lab)>.row,dialog:has(.gw-dialog-body .t2lab)>header{display:none}
#panel:has(.t2lab) #content{padding:0;overflow:visible;max-height:none}
.t2lab{font:16px/1.55 Arial,sans-serif;color:#142e47;background:#f4f7fa;overflow-wrap:anywhere;container-type:inline-size;text-align:left}
.t2lab *{box-sizing:border-box}
.t2lab .bar,.t2lab .tabs,.t2lab .strip{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.t2lab .bar{background:#09233f;color:white;padding:14px 18px;justify-content:space-between;position:sticky;top:0;z-index:2}
.t2lab .bar strong{font-size:19px}
.t2lab button,.t2lab select,.t2lab input{border:1px solid #cedae6!important;background:white!important;color:#17344e!important;margin:0!important;padding:9px 12px!important;font:bold 14px/1.35 Arial,sans-serif!important;border-radius:8px!important;min-height:44px;max-width:100%}
.t2lab button{cursor:pointer}
.t2lab button:focus-visible,.t2lab select:focus-visible,.t2lab input:focus-visible,.t2lab summary:focus-visible{outline:3px solid #e14530;outline-offset:2px}
.t2lab .tabs button{background:transparent!important;color:#edf6ff!important;border-color:transparent!important}
.t2lab .tabs button:is(:hover,[aria-selected=true]){background:white!important;color:#09233f!important}
.t2lab .sheet{padding:20px;display:grid;gap:12px}
.t2lab .strip{justify-content:space-between}
.t2lab .strip strong{font-size:18px;flex:1;min-width:160px}
.t2lab .grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.t2lab .tile{background:white;border:1px solid #d6e1eb;padding:16px;border-radius:12px;min-width:0}
.t2lab .tag{color:#126567;font-size:13px;font-weight:bold;letter-spacing:.3px;display:block;margin-bottom:6px}
.t2lab .layer{display:inline-block;font-size:11px;font-weight:bold;letter-spacing:.6px;padding:2px 8px;border-radius:999px;margin-bottom:8px;background:#ecf4fa;color:#125877}
.t2lab .layer.suggest{background:#fdeeea;color:#b02a1a}
.t2lab .layer.missing{background:#f1f4f8;color:#536880}
.t2lab .en{font-size:17px;font-weight:600}
.t2lab .vi{color:#536880;margin-top:6px;font-size:15px}
.t2lab .hint{background:#ecf4fa;padding:10px 13px;border-radius:8px;margin:10px 0}
.t2lab .warn{background:#fdeeea;color:#8f2113;padding:10px 13px;border-radius:8px;margin:10px 0;font-weight:bold}
.t2lab .okbox{background:#e7f4ee;color:#14532d;padding:10px 13px;border-radius:8px;margin:10px 0;font-weight:bold}
.t2lab .coverage{color:#536880;font-size:13px}
.t2lab details{margin-top:10px}
.t2lab summary{font-weight:bold;cursor:pointer;color:#125877;min-height:44px;display:flex;align-items:center}
.t2lab button:hover{background:#edf4fa!important}
.t2lab .pieces{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.t2lab .pieces button{white-space:normal;text-align:left;height:auto}
.t2lab .chosen{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0;min-height:44px;border:1px dashed #9db8cf;border-radius:8px;padding:6px}
.t2lab .chosen:empty::after{content:"Bấm các mảnh bên dưới để ghép; bấm mảnh đã chọn để gỡ ra.";color:#536880;font-size:14px;align-self:center}
.t2lab .chosen button{background:#09233f!important;color:white!important}
.t2lab mark{padding:0 2px;border-radius:3px;color:inherit}
.t2lab mark.hl0{background:#ffe3b3}.t2lab mark.hl1{background:#c9ecdf}
.t2lab mark.hl2{background:#d7e6fb}.t2lab mark.hl3{background:#fbd9d3}
.t2lab .connector{border-left:4px solid #e14530;background:white;border-radius:0 10px 10px 0;padding:10px 14px;margin:2px 0 2px 14px}
.t2lab .connector.cross{border-left-width:7px;background:#fdf3f1}
.t2lab .chain-head{font-weight:bold;color:#09233f;margin-top:8px}
.t2lab .muted-card{opacity:.82}
.t2lab .current-card{border-color:#e14530;box-shadow:0 0 0 1px #e14530 inset}
.t2lab .slot-chip{display:inline-block;background:#ecf4fa;border-radius:999px;padding:2px 10px;margin:2px 4px 2px 0;font-size:13px;font-weight:bold;color:#125877}
.t2lab .checklist{margin:8px 0;padding-left:20px}
.t2lab .checklist li.bad{color:#8f2113;font-weight:bold}
.t2lab .cloze-input{width:14ch;display:inline-block;vertical-align:baseline}
.t2lab .row-actions{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.t2lab button:disabled{opacity:.45;cursor:not-allowed}
@container(max-width:810px){.t2lab .tabs{order:3;width:100%;display:grid;grid-template-columns:1fr 1fr;gap:2px}.t2lab .grid{grid-template-columns:1fr}.t2lab .bar{padding:9px 12px}.t2lab .sheet{padding:12px}.t2lab .tile{padding:12px}.t2lab .tabs button{padding:6px!important;font-size:13px!important}.t2lab .strip{flex-direction:column;align-items:stretch}}
`

/* ------------------------------------------------------------------ */
/* languageLab(root, topic, records, sections, current, year[, opts]) */
/* opts: {overlay, stanceId, routeIds:{body1,body2}, initialTab,      */
/*        onStateChange(tabIndex, section), overlayUrl}               */
/* ------------------------------------------------------------------ */
export function languageLab(root, topic, records, sections, current, year, options = {}) {
  const doc = root?.ownerDocument
  if (!root || !doc || !topic || !records) {
    if (root && doc) {
      const alert = doc.createElement('div')
      alert.setAttribute('role', 'alert')
      alert.textContent = 'Chưa tải được dữ liệu Language Lab cho đề này. Hãy chọn lại năm/đề hoặc tải lại trang.'
      root.replaceChildren(alert)
    }
    return
  }
  const make = (tag, cls = '', text = '') => {
    const el = doc.createElement(tag); el.className = cls; el.textContent = text; return el
  }
  const box = (cls, text) => make('div', cls, text)
  const enBox = (text, cls = 'en') => { const el = box(cls, text); el.setAttribute('lang', 'en'); return el }
  const btn = (text, fn) => { const b = make('button', '', text); b.type = 'button'; b.onclick = fn; return b }
  const layer = (kind, text) => box(`layer ${kind}`, text)
  const tile = (title, layerKind, layerText, ...parts) => {
    const t = box('tile')
    if (layerText) t.append(layer(layerKind, layerText))
    if (title) t.append(box('tag', title))
    t.append(...parts.filter(Boolean))
    return t
  }
  // Văn bản EN có highlight span đã validate; span lệch bị bỏ, không render sai.
  const richEn = (text, spans = [], cls = 'en') => {
    const el = box(cls); el.setAttribute('lang', 'en')
    const valid = spans
      .map((span, i) => ({ ...span, cls: span?.cls || `hl${i % 4}` }))
      .filter(span => spanIsSafe(text, span))
      .sort((a, b) => a.start - b.start)
    let pos = 0
    for (const span of valid) {
      if (span.start < pos) continue
      if (span.start > pos) el.append(doc.createTextNode(text.slice(pos, span.start)))
      el.append(make('mark', span.cls, span.text)); pos = span.end
    }
    if (pos < text.length) el.append(doc.createTextNode(text.slice(pos)))
    return el
  }
  const ideaVi = r => {
    const parts = []
    const vi = String(r.vi || '').trim(), idea = String(r.idea || '').trim()
    if (idea && idea !== vi) parts.push(box('vi', `Ý: ${idea}`))
    if (vi) parts.push(box('vi', vi))
    else if (idea && !parts.length) parts.push(box('vi', idea))
    return parts
  }

  let overlay = options.overlay === undefined ? null : normalizeOverlay(options.overlay)
  const stanceId = options.stanceId || topic.stanceId || null
  const routeIds = options.routeIds || topic.routeIds || {}

  const lookupRecordOverlay = (section, slot, record) => {
    if (!overlay) return null
    const exact = canonicalRecordKey(year, topic.id, stanceId, section, routeIds[section], slot)
    if (overlay.records[exact]) return overlay.records[exact]
    // Khớp mềm có thứ tự ưu tiên: đúng stance + đúng slot; route '*' của
    // fragments pilot chỉ áp cho route chính/mẫu (không áp sang route thay
    // thế); slot pilot đặt tên chung (b1s4…) khớp theo mark trong cùng đoạn.
    // Caller cũ không truyền stance/route: chỉ nhận khi khớp duy nhất.
    const routeId = routeIds[section]
    const primaryRoute = !routeId || routeId === 'primary' || routeId === 'sample'
    const candidates = []
    for (const [key, value] of Object.entries(overlay.records)) {
      const parts = key.split('/')
      if (parts.length !== 6) continue
      const [y, id, stance, sec, route, slotId] = parts
      if (String(y) !== String(year) || id !== topic.id || sec !== section) continue
      if (stanceId && stance !== stanceId) continue
      const routeOk = route === routeId || route === '-'
        || (route === '*' && primaryRoute)
      if (!routeOk) continue
      const slotOk = slotId === slot
      const markOk = !slotOk && value.mark && record?.mark && value.mark === record.mark
      if (!slotOk && !markOk) continue
      candidates.push({ value, score: (slotOk ? 2 : 0) + (route === routeId ? 1 : 0) })
    }
    if (!candidates.length) return null
    candidates.sort((a, b) => b.score - a.score)
    if (!stanceId && candidates.length > 1
        && candidates[0].score === candidates[1].score) return null
    return candidates[0].value
  }
  const lookupStanceOverlay = () => {
    if (!overlay) return null
    if (stanceId && overlay.stances[`${year}/${topic.id}/${stanceId}`]) {
      return overlay.stances[`${year}/${topic.id}/${stanceId}`]
    }
    const matches = Object.entries(overlay.stances)
      .filter(([key]) => key.startsWith(`${year}/${topic.id}/`))
    return matches.length === 1 ? matches[0][1] : null
  }

  const sectionOrder = { intro: 0, body1: 1, body2: 2, conclusion: 3 }
  const buildEntries = () => {
    const raw = records instanceof Map ? [...records.entries()] : Object.entries(records)
    return raw
      .filter(([, r]) => r && (r.en || r.section))
      .map(([slot, record], index) => {
        const ov = lookupRecordOverlay(record.section, slot, record)
        // Overlay được phép mang bản sửa câu (corrected) cho fragments merge;
        // span khi đó bám theo câu đã sửa. Không có thì dùng dữ liệu đã chốt.
        const corrected = ov?.corrected && typeof ov.corrected === 'object' ? ov.corrected : {}
        const effective = { ...record }
        for (const field of ['en', 'vi', 'idea', 'words', 'title', 'mark']) {
          if (corrected[field] !== undefined) effective[field] = corrected[field]
        }
        return {
          slot, record: effective, overlay: ov, index,
          section: effective.section,
          key: canonicalRecordKey(year, topic.id, stanceId, effective.section, routeIds[effective.section], slot),
          classification: classifyRecord(effective, ov),
        }
      })
      .filter(e => e.record.en)
      .sort((a, b) => (sectionOrder[a.section] ?? 9) - (sectionOrder[b.section] ?? 9)
        || (parseInt(String(a.record.mark).replace(/\D/g, ''), 10) || 99)
         - (parseInt(String(b.record.mark).replace(/\D/g, ''), 10) || 99)
        || a.index - b.index)
  }
  let entries = buildEntries()
  const bySlot = slot => entries.find(e => e.slot === slot)

  const sectionLabels = sections && typeof sections === 'object' ? sections
    : { intro: 'Introduction', body1: 'Body 1', body2: 'Body 2', conclusion: 'Conclusion' }
  const availableSections = Object.keys(sectionLabels)
    .filter(key => entries.some(e => e.section === key))
  let section = availableSections.includes(current) ? current
    : availableSections.includes('body1') ? 'body1' : availableSections[0] || 'body1'
  const names = ['Diễn đạt lại', 'Từ vựng', 'Cấu trúc câu', 'Liên kết lập luận']
  let active = Number.isInteger(options.initialTab)
    ? Math.min(3, Math.max(0, options.initialTab)) : 0

  const bar = box('bar'), tabs = box('tabs'), sheet = box('sheet')
  tabs.setAttribute('role', 'tablist')
  tabs.setAttribute('aria-label', 'Bốn tab Language Lab')
  root.classList.add('t2lab')
  root.replaceChildren(make('style', '', css), bar, sheet)
  bar.append(make('strong', '', 'Language Lab'), tabs)
  if (!root.classList.contains('gw-lab')) bar.append(btn('Đóng', () => root.closest('dialog')?.close()))

  const select = make('select')
  select.setAttribute('aria-label', 'Đoạn đang xem')
  for (const key of availableSections) {
    const opt = make('option', '', sectionLabels[key]); opt.value = key; select.append(opt)
  }
  select.value = section
  select.onchange = () => { section = select.value; notify(); draw() }

  const notify = () => { try { options.onStateChange?.(active, section) } catch { /* caller tự xử lý */ } }
  const tabButtons = names.map((name, i) => {
    const b = btn(name, () => { active = i; notify(); draw(); tabButtons[i].focus() })
    b.setAttribute('role', 'tab')
    b.id = `t2lab-tab-${i}`
    b.setAttribute('aria-controls', 't2lab-panel')
    b.addEventListener('keydown', event => {
      let next = null
      if (event.key === 'ArrowRight') next = (i + 1) % names.length
      else if (event.key === 'ArrowLeft') next = (i + names.length - 1) % names.length
      else if (event.key === 'Home') next = 0
      else if (event.key === 'End') next = names.length - 1
      if (next !== null) { event.preventDefault(); active = next; notify(); draw(); tabButtons[next].focus() }
    })
    tabs.append(b)
    return b
  })

  const nearSynonymParts = ns => {
    if (!ns?.term) return []
    const parts = [enBox(`Gần nghĩa: ${ns.term}${ns.ipa ? ` /${ns.ipa}/` : ''}`, 'vi')]
    if (ns.relation && ['substitutable_in_context','related_not_substitutable'].includes(ns.relation)) parts.push(box('vi', NEAR_SYNONYM_LABELS[ns.relation]))
    if (ns.relation === 'related_not_substitutable') {
      parts.push(box('warn', 'Không thay trực tiếp vào câu — chỉ liên quan về nghĩa.'))
    }
    if (ns.constraintVi) parts.push(box('vi', `Điều kiện dùng: ${ns.constraintVi}`))
    if (ns.substitutionTest) parts.push(box('vi', 'Câu thử thay:'), enBox(ns.substitutionTest, 'hint'))
    return parts
  }
  const topicVocabCard = () => {
    const ovTopic = overlay?.topics[`${year}/${topic.id}`]?.topicVocab
    if (ovTopic?.term) {
      return tile(`Cụm theo chủ đề${ovTopic.vi ? ` · ${ovTopic.vi}` : ''}`, '', 'TRONG ĐỀ / CHỦ ĐỀ',
        enBox(`${ovTopic.term}${ovTopic.ipa ? ` /${ovTopic.ipa}/` : ''}`),
        ovTopic.pos ? box('vi', ovTopic.pos) : null,
        ...nearSynonymParts(ovTopic.nearSynonym))
    }
    const pair = topics?.[`${year}-${topic.id}`]
    if (!Array.isArray(pair) || !pair[0]) {
      return tile('Cụm theo chủ đề', 'missing', 'CHƯA CÓ PHÂN TÍCH',
        box('vi', 'Chưa có cụm chủ đề đã kiểm chứng cho đề này.'))
    }
    const [term, , meaning, alt] = pair
    return tile(`Cụm theo chủ đề · ${meaning || ''}`, 'missing', 'CHƯA KIỂM CHỨNG IPA',
      enBox(term),
      box('vi', 'IPA chưa kiểm chứng nên không hiển thị.'),
      alt ? enBox(`Cụm liên quan: ${alt}`, 'vi') : null,
      alt ? box('warn', 'Cụm liên quan chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.') : null)
  }
  const coverageLine = rows => {
    const withOverlay = rows.filter(e => e.overlay).length
    return box('coverage', overlay
      ? `Phân tích từng câu: ${withOverlay}/${rows.length} câu trong đoạn này. Câu chưa có phân tích được ghi rõ, không dùng mẫu chung.`
      : 'Chưa có phân tích từng câu cho đề này: chỉ hiện câu mẫu và cụm từ then chốt trong câu.')
  }

  /* ---------------- Tab 1: Diễn đạt lại ---------------- */
  function drawParaphrase(grid) {
    const intro1 = bySlot('intro1'), intro2 = bySlot('intro2')
    const para = lookupStanceOverlay()?.paraphrase
    const transforms = Array.isArray(para?.transforms) ? para.transforms : []
    const fromSpans = transforms.map((t, i) => ({ ...t.from, cls: `hl${i % 4}` }))
    const toSpans = transforms.map((t, i) => ({ ...t.to, cls: `hl${i % 4}` }))
    grid.append(
      tile('ĐỀ GỐC', '', 'TRONG ĐỀ', richEn(topic.question || '', fromSpans, '')),
      tile('DIỄN ĐẠT LẠI (Introduction, câu 1)', '', 'TRONG CÂU',
        intro1 ? richEn(intro1.record.en, toSpans) : box('vi', 'Chưa chốt câu diễn đạt lại.'),
        ...(intro1 ? ideaVi(intro1.record) : [])),
    )
    sheet.append(grid)
    sheet.append(box('coverage', 'Tab này cố định ở Introduction; bộ chọn đoạn vẫn giữ nguyên vị trí đang học ở các tab khác.'))
    if (transforms.length) {
      sheet.append(tile('Từng phép biến đổi', '', 'TRONG CÂU', ...transforms.map((t, i) => {
        const row = box('hint')
        row.append(
          box('tag', TRANSFORM_LABELS[t.type] || t.type || `Biến đổi ${i + 1}`),
          richEn(t.from?.text || '', [], ''),
          box('vi', '→'),
          richEn(t.to?.text || '', [], ''),
          t.noteVi ? box('vi', t.noteVi) : box('vi', ''),
        )
        return row
      })))
    } else if (!para?.analysisVi?.length && !para?.pitfallsVi?.length) {
      sheet.append(tile('Phân tích biến đổi', 'missing', 'CHƯA CÓ PHÂN TÍCH',
        box('vi', 'Chưa có phân tích biến đổi cho đề này. Hãy đối chiếu đề gốc với câu diễn đạt lại ở trên: chủ thể, lượng từ, mức chắc chắn, phạm vi và cả hai phía (nếu đề có) phải được giữ nguyên.')))
    }
    const taskNote = overlay?.topics[`${year}/${topic.id}`]?.taskNoteVi
    if (taskNote || para?.analysisVi?.length || para?.pitfallsVi?.length) {
      const list = make('ul', 'checklist')
      for (const line of para?.analysisVi || []) list.append(make('li', '', line))
      for (const line of para?.pitfallsVi || []) list.append(make('li', 'bad', `Tránh: ${line}`))
      sheet.append(tile('Phân tích yêu cầu đề', '', 'TRONG ĐỀ',
        taskNote ? box('vi', taskNote) : null, list))
    }
    if (para?.preserved) {
      const labels = {
        subject: 'Chủ thể', quantifier: 'Lượng từ', certainty: 'Mức chắc chắn',
        scope: 'Phạm vi', bothSides: 'Cả hai phía của đề', taskDemand: 'Yêu cầu của đề',
      }
      const list = make('ul', 'checklist')
      for (const [key, label] of Object.entries(labels)) {
        if (para.preserved[key] === undefined) continue
        list.append(make('li', para.preserved[key] ? '' : 'bad',
          `${para.preserved[key] ? '✓' : '⚠'} ${label}${para.preserved[key] ? ' được giữ nguyên' : ' KHÔNG được giữ nguyên — cần sửa câu diễn đạt lại'}`))
      }
      sheet.append(tile('Checklist giữ nguyên', '', 'TRONG CÂU', list,
        para.preserved.notesVi ? box('vi', para.preserved.notesVi) : null))
    }
    if (intro2) {
      sheet.append(tile('Lập trường đã chọn (Introduction, câu 2) — ý kiến của người viết, không phải phát biểu của đề',
        '', 'TRONG CÂU', enBox(intro2.record.en), ...ideaVi(intro2.record)))
    }
    const alternatives = Array.isArray(para?.alternatives)
      ? para.alternatives.filter(a => a?.en && a.en !== intro1?.record.en) : []
    alternatives.slice(0, 2).forEach(alt => {
      sheet.append(tile('Cách viết khác', 'suggest', 'GỢI Ý VIẾT LẠI',
        enBox(alt.en), alt.vi ? box('vi', alt.vi) : null,
        alt.noteVi ? box('vi', alt.noteVi) : null))
    })
    if (alternatives.length > 2) {
      sheet.append(box('coverage', `Còn ${alternatives.length - 2} cách viết khác đã biên tập chưa hiển thị ở đây.`))
    }
    sheet.append(topicVocabCard())
  }

  /* ---------------- Tab 2: Từ vựng ---------------- */
  function drawVocab(grid) {
    const rows = entries.filter(e => e.section === section)
    sheet.append(topicVocabCard(), coverageLine(rows))
    const groups = new Map()
    let rejectedCues = 0, markerCues = 0
    for (const entry of rows) {
      const vocab = entry.overlay?.vocab
      const covered = new Set()
      if (Array.isArray(vocab)) {
        for (const item of vocab) {
          if (!item?.span || !spanIsSafe(entry.record.en, item.span)) continue
          covered.add(String(item.lemma || item.span.text).toLowerCase())
          const key = `ov:${String(item.lemma || item.span.text).toLowerCase()}`
          if (!groups.has(key)) groups.set(key, { kind: 'overlay', item, occurrences: [] })
          groups.get(key).occurrences.push({ entry, span: item.span })
        }
      }
      // Overlay spec đầy đủ thì vocab là nguồn duy nhất; overlay chuyển từ
      // fragments pilot chỉ phủ một phần nên vẫn hiện cue nguyên văn còn lại.
      if (!Array.isArray(vocab) || overlay?.convertedFrom) {
        for (const cue of entry.record.words || []) {
          if (covered.has(String(cue).trim().toLowerCase())) continue
          if (LINKER_LEXICON.includes(String(cue).trim().toLowerCase())) { markerCues++; continue }
          const occurrences = findCueOccurrences(entry.record.en, cue)
          if (!occurrences.length) { rejectedCues++; continue }
          const key = `cue:${String(cue).trim().toLowerCase()}`
          if (!groups.has(key)) groups.set(key, { kind: 'cue', item: { lemma: cue }, occurrences: [] })
          for (const span of occurrences) groups.get(key).occurrences.push({ entry, span })
        }
      }
    }
    for (const group of groups.values()) {
      const { item } = group
      const first = group.occurrences[0]
      const card = group.kind === 'overlay'
        ? tile(`${first.entry.record.mark || ''} · ${first.entry.record.title || ''}`, '', 'TRONG CÂU',
            enBox(`${item.lemma || item.span.text}${item.ipa ? ` /${item.ipa}/` : ''}`),
            item.pos ? box('vi', item.pos) : null,
            item.vi ? box('vi', item.vi) : null,
            item.collocationVi ? box('vi', `Kết hợp thường gặp: ${item.collocationVi}`) : null,
            ...nearSynonymParts(item.nearSynonym))
        : tile(`${first.entry.record.mark || ''} · ${first.entry.record.title || ''}`, 'missing', 'TRONG CÂU — CHƯA KIỂM CHỨNG',
            enBox(item.lemma),
            box('vi', 'Cụm nguyên văn trong câu; chưa có IPA/nghĩa đã kiểm chứng.'))
      for (const occ of group.occurrences) {
        card.append(
          box('tag', `${occ.entry.record.mark || ''} · ${occ.entry.record.title || ''}`),
          richEn(occ.entry.record.en, [occ.span], 'hint'),
          ...ideaVi(occ.entry.record),
        )
      }
      grid.append(card)
    }
    if (!groups.size) {
      grid.append(tile('Từ vựng trong đoạn', 'missing', 'CHƯA CÓ PHÂN TÍCH',
        box('vi', 'Đoạn này chưa có cụm từ vựng nguyên văn đã kiểm chứng để hiển thị.')))
    }
    sheet.append(grid)
    // Từ vựng chủ đề đã biên tập nhưng không attested trong đoạn đang xem
    // (kể cả mục mở rộng): thẻ riêng, không giả vờ là trong câu.
    const shownTerms = new Set([...groups.values()].map(g => String(g.item.lemma || '').toLowerCase()))
    const topicVocab = (overlay?.topics[`${year}/${topic.id}`]?.vocab || [])
      .filter(item => item.term && !shownTerms.has(item.term.toLowerCase()))
    if (topicVocab.length) {
      const extraGrid = box('grid')
      for (const item of topicVocab) {
        extraGrid.append(tile(
          item.usageKind === 'expansion' ? 'Từ vựng mở rộng theo chủ đề' : 'Từ vựng theo chủ đề (ở đoạn khác)',
          'suggest', 'GỢI Ý VIẾT LẠI',
          enBox(`${item.term}${item.ipa ? ` /${item.ipa}/` : ''}`),
          item.pos ? box('vi', item.pos) : null,
          item.vi ? box('vi', item.vi) : null,
          item.exampleEn ? enBox(item.exampleEn, 'hint') : null,
          item.exampleVi ? box('vi', item.exampleVi) : null,
          ...nearSynonymParts(item.nearSynonym)))
      }
      sheet.append(box('chain-head', 'Từ vựng theo chủ đề'), extraGrid)
    }
    if (markerCues) {
      sheet.append(box('coverage',
        'Từ nối được học ở phần Liên kết lập luận.'))
    }
    for (const entry of rows) {
      const suggestion = entry.overlay?.rewriteSuggestion
      if (suggestion && suggestion.kind !== 'linking') {
        const text = typeof suggestion === 'string' ? suggestion : suggestion.text
        if (text) sheet.append(tile(`Gợi ý viết lại · ${entry.record.mark || ''}`, 'suggest', 'GỢI Ý VIẾT LẠI',
          enBox(text),
          suggestion.frame ? enBox(suggestion.frame, 'hint') : null,
          suggestion.constraintVi ? box('vi', `Điều kiện dùng: ${suggestion.constraintVi}`) : null))
      }
    }
  }

  /* ---------------- Tab 3: Cấu trúc + ghép câu ---------------- */
  function clozeExercise(entry, onAttempt) {
    const cloze = entry.overlay?.cloze
    if (!cloze) return null
    const wrap = box('')
    wrap.append(box('tag', 'Điền vào chỗ trống — nhớ lại câu mẫu'))
    if (!spanIsSafe(entry.record.en, cloze.span) || /[.!?]$/.test(cloze.span.text)) {
      wrap.append(box('vi', 'Chỗ trống không còn khớp câu mẫu hiện tại nên không hiển thị bài tập.'))
      return wrap
    }
    wrap.append(box('vi', 'Bài này kiểm tra khả năng nhớ lại chính xác từ/cụm trong câu mẫu, không phải mọi cách diễn đạt tương đương đều được chấm đúng. Một số biến thể đồng nghĩa an toàn đã liệt kê sẵn cũng được chấp nhận.'))
    const line = box('hint'); line.setAttribute('lang', 'en')
    const input = make('input', 'cloze-input')
    input.type = 'text'
    input.setAttribute('aria-label', `Chỗ trống: ${cloze.hintVi || cloze.target || 'yếu tố cấu trúc trong câu'}`)
    input.setAttribute('autocomplete', 'off')
    line.append(
      doc.createTextNode(entry.record.en.slice(0, cloze.span.start)),
      input,
      doc.createTextNode(entry.record.en.slice(cloze.span.end)),
    )
    const feedback = box('vi'); feedback.setAttribute('aria-live', 'polite')
    const revealBtn = btn('Xem đáp án', () => {
      feedback.className = 'hint'
      const variants = (cloze.answers || [cloze.span.text]).filter(a => normalizeAnswer(a) !== normalizeAnswer(cloze.span.text))
      feedback.textContent = `Đáp án trong câu mẫu: ${cloze.span.text}.${variants.length ? ` Biến thể cũng được chấp nhận trong bài nhớ lại này: ${variants.join(' · ')}.` : ' Bài nhớ lại này chỉ chấp nhận đúng từ/cụm trong câu mẫu.'}${cloze.hintVi ? ` ${cloze.hintVi}` : ''}`
    })
    revealBtn.disabled = true
    revealBtn.title = 'Hãy thử điền và bấm Kiểm tra trước khi xem đáp án.'
    const check = () => {
      if (!normalizeAnswer(input.value)) {
        feedback.className = 'warn'
        feedback.textContent = 'Hãy điền một đáp án trước khi kiểm tra.'
        input.focus()
        return
      }
      onAttempt()
      revealBtn.disabled = false
      if (clozeAccepts(cloze, input.value)) {
        feedback.className = 'okbox'
        feedback.textContent = `✓ Đúng với câu mẫu. Đáp án được chấp nhận trong bài nhớ lại này: ${(cloze.answers || [cloze.span.text]).join(' · ')}`
      } else {
        feedback.className = 'warn'
        feedback.textContent = `Chưa khớp câu mẫu. ${cloze.hintVi || 'Hãy xét yếu tố cấu trúc mà chỗ trống yêu cầu.'} Một từ đồng nghĩa khác có thể đúng về nghĩa nhưng không phải đáp án nhớ lại của bài này. Bạn có thể thử lại, hoặc xem đáp án.`
      }
    }
    input.addEventListener('keydown', event => {
      if (event.key === 'Enter') { event.preventDefault(); check() }
    })
    const actions = box('row-actions')
    actions.append(btn('Kiểm tra', check), revealBtn)
    if (cloze.hintVi) wrap.append(box('vi', `Gợi ý: ${cloze.hintVi}`))
    wrap.append(line, actions, feedback)
    return wrap
  }

  function assemblyExercise(entry, assembly, partIndex, onAttempt) {
    const chunks = assembly?.chunks || []
    if (chunks.length < 3 || chunks.length > 6) return null
    if (new Set(chunks.map(c => c.id)).size !== chunks.length) return null
    const wrap = box('')
    wrap.append(box('tag', partIndex ? `Luyện ghép câu (phần ${partIndex + 1})` : 'Luyện ghép câu'))
    const chosenBox = box('chosen'), tray = box('pieces')
    const feedback = box('vi'); feedback.setAttribute('aria-live', 'polite')
    let attempt = 0
    let chosen = []
    const chunkById = id => chunks.find(c => c.id === id)
    const movableForm = (chunk, position) => {
      for (const group of assembly.movable || []) {
        const form = (group?.variants || group?.forms)?.[chunk.id]
        if (!form) continue
        if (position === 0 && (form.initial || form.start)) return form.initial || form.start
        if (position === chosen.length - 1 && (form.final || form.end)) return form.final || form.end
      }
      return chunk.text
    }
    const assembledText = () => {
      let text = chosen.map((id, i) => movableForm(chunkById(id), i)).join(' ')
        .replace(/\s+([,.;!?])/g, '$1').replace(/,\s*,/g, ',').replace(/,([.!?])/g, '$1')
        .replace(/,\s+(A|An|The|[A-Z][a-z]+)\b/g, (m,w)=>/^(I|English|British|Cambridge|Oxford)$/.test(w)?m:', '+w.toLowerCase()).trim()
      text = text.charAt(0).toUpperCase() + text.slice(1)
      text = text.replace(/,+$/,''); if (/[.!?]$/.test(entry.record.en.trim()) && !/[.!?]$/.test(text)) text += '.'
      return text
    }
    const renderPieces = () => {
      chosenBox.replaceChildren(...chosen.map(id => {
        const b = btn(chunkById(id).text, () => {
          chosen = chosen.filter(x => x !== id); feedback.textContent = ''; renderPieces()
        })
        b.setAttribute('lang', 'en')
        b.setAttribute('aria-label', `Gỡ mảnh: ${chunkById(id).text}`)
        return b
      }))
      const trayOrder = shuffleChunks(assembly, entry.key, attempt)
        .filter(c => !chosen.includes(c.id))
      tray.replaceChildren(...trayOrder.map(chunk => {
        const b = btn(chunk.text, () => { chosen.push(chunk.id); feedback.textContent = ''; renderPieces() })
        b.setAttribute('lang', 'en')
        return b
      }))
      if (chosen.length) feedback.replaceChildren(enBox(assembledText(), 'hint'))
    }
    const actions = box('row-actions')
    actions.append(
      btn('Kiểm tra', () => {
        if (chosen.length !== chunks.length) {
          feedback.className = 'warn'; feedback.textContent = 'Hãy chọn đủ các mảnh trước khi kiểm tra.'
          return
        }
        onAttempt()
        const result = checkAssemblyOrder(assembly, chosen)
        if (result.ok) {
          const original = chunks.map(c => c.id).join('|') === chosen.join('|')
          feedback.className = 'okbox'
          feedback.textContent = original
            ? `✓ Đúng thứ tự. ${assembledText()}`
            : `✓ Đúng — trật tự này cũng tự nhiên: ${assembledText()} Cách viết gốc: ${entry.record.en}`
        } else {
          feedback.className = 'warn'
          if (result.reason === 'movable_position') {
            feedback.textContent = 'Chưa đúng: mảnh đổi vị trí được (từ nối/mệnh đề phụ) chỉ đứng ở đầu câu hoặc cuối câu, không đứng ở giữa; nếu có hai mảnh như vậy thì một mảnh ở đầu và mảnh còn lại ở cuối.'
          } else if (result.violated) {
            const [a, b] = result.violated.map(chunkById)
            feedback.textContent = `Chưa đúng: mảnh “${a.text}” phải đứng trước mảnh “${b.text}”. Các mảnh cố định giữ nguyên thứ tự tương đối; mảnh đổi vị trí được chỉ chuyển giữa đầu câu và cuối câu.`
          } else {
            feedback.textContent = 'Chưa đúng thứ tự ràng buộc. Hãy xét chủ ngữ, động từ chính và mệnh đề phụ thuộc.'
          }
        }
      }),
      btn('Làm lại', () => { attempt++; chosen = []; feedback.className = 'vi'; feedback.textContent = ''; renderPieces() }),
    )
    renderPieces()
    wrap.append(chosenBox, tray, actions, feedback)
    return wrap
  }

  function drawStructure() {
    const rows = entries.filter(e => e.section === section)
    sheet.append(coverageLine(rows))
    for (const entry of rows) {
      const { fn, modifiers, needsReview } = entry.classification
      const card = tile(
        `${entry.record.mark || ''} · ${entry.record.title || ''} — ${FUNCTION_LABELS[fn] || fn}`
          + (modifiers.length ? ` (${modifiers.map(m => MODIFIER_LABELS[m] || m).join(', ')})` : ''),
        entry.overlay ? '' : 'missing',
        entry.overlay ? 'TRONG CÂU' : 'CHƯA CÓ PHÂN TÍCH')
      const clozeData = entry.overlay?.cloze || null
      for (const part of ideaVi(entry.record)) {
        if (clozeData) part.textContent = maskClozeAnswers(part.textContent, clozeData)
        card.append(part)
      }
      if (fn === 'unknown') card.append(box('warn', 'Chưa phân loại chức năng câu này.'))
      else if (needsReview && !entry.overlay && REVIEW_TITLES.has(String(entry.record.title || '').trim())) {
        card.append(box('coverage', 'Nhãn chức năng suy từ tiêu đề câu; hãy đối chiếu với nội dung câu mẫu.'))
      }
      const frame = entry.overlay?.frame
      if (frame?.pattern) {
        card.append(box('tag', 'Khung cấu trúc của chính câu này'),
          enBox(maskClozeAnswers(frame.pattern, clozeData), 'hint'))
        for (const slot of frame.slots || []) {
          card.append(make('span', 'slot-chip',
            `${slot.labelVi || ''}: ${SLOT_TYPE_LABELS[slot.type] || slot.type || ''}`))
        }
        if (frame.noteVi) card.append(box('vi', maskClozeAnswers(frame.noteVi, clozeData)))
      } else if (entry.overlay) {
        card.append(box('vi', 'Chưa có khung cấu trúc cho câu này.'))
      }
      // Đáp án/câu minh họa chỉ mở sau lần thử đầu tiên (cloze hoặc ghép câu).
      let attempted = false
      const exampleBtn = btn('Xem câu minh họa', () => {
        exampleBtn.replaceWith(enBox(entry.record.en))
      })
      exampleBtn.disabled = true
      exampleBtn.title = 'Hãy thử làm bài tập và bấm Kiểm tra trước khi xem câu minh họa.'
      const onAttempt = () => {
        if (attempted) return
        attempted = true
        exampleBtn.disabled = false
        exampleBtn.textContent = 'Xem câu minh họa'
      }
      const cloze = clozeExercise(entry, onAttempt)
      if (cloze) card.append(cloze)
      else if (entry.overlay?.clozeReasonVi) {
        card.append(box('coverage', `Không có bài điền chỗ trống cho câu này: ${entry.overlay.clozeReasonVi}`))
      }
      const assemblies = Array.isArray(entry.overlay?.assembly)
        ? entry.overlay.assembly : entry.overlay?.assembly ? [entry.overlay.assembly] : []
      assemblies.forEach((assembly, i) => {
        const exercise = assemblyExercise(entry, assembly, assemblies.length > 1 ? i : 0, onAttempt)
        if (exercise) card.append(exercise)
      })
      if (!assemblies.length && entry.overlay?.assemblyReasonVi) {
        card.append(box('coverage', `Không có bài ghép câu cho câu này: ${entry.overlay.assemblyReasonVi}`))
      }
      if (cloze || assemblies.length) {
        const actions = box('row-actions')
        actions.append(exampleBtn)
        card.append(actions)
      } else {
        card.append(enBox(entry.record.en))
        if (!entry.overlay) {
          card.append(box('vi', 'Chưa có phân tích cấu trúc/bài tập cho câu này; không dùng khung mẫu chung.'))
        }
      }
      sheet.append(card)
    }
    if (!rows.length) sheet.append(box('vi', 'Đoạn này chưa có câu đã chốt.'))
  }

  /* ---------------- Tab 4: Liên kết lập luận ---------------- */
  function drawLinking() {
    sheet.append(box('coverage',
      'Chuỗi đầy đủ theo thứ tự bài viết; đoạn đang chọn được viền cam, các nút nối qua đoạn được nhấn mạnh.'))
    const chain = lookupStanceOverlay()?.argumentChain || []
    if (chain.length) {
      const list = make('ul', 'checklist')
      for (const line of chain) list.append(make('li', '', line))
      sheet.append(tile('Chuỗi lập luận của bài mẫu', '', 'TRONG CÂU', list))
    }
    let lastSection = null
    entries.forEach((entry, i) => {
      if (entry.section !== lastSection) {
        lastSection = entry.section
        sheet.append(box('chain-head', sectionLabels[entry.section] || entry.section))
      }
      const prev = entries[i - 1]
      if (prev) {
        const cross = prev.section !== entry.section
        const connector = box(`connector${cross ? ' cross' : ''}`)
        const relation = entry.overlay?.relationToPrev
        connector.append(box('tag',
          `${prev.record.mark || ''} (${sectionLabels[prev.section] || prev.section}) → ${entry.record.mark || ''} (${sectionLabels[entry.section] || entry.section})`
          + (cross ? ' · nối qua đoạn' : '')))
        connector.append(box('', relation
          ? `Quan hệ: ${RELATION_LABELS[relation] || relation}`
          : entry.overlay?.relationNoteVi
            ? `Quan hệ: ${entry.overlay.relationNoteVi}`
            : 'Quan hệ: chưa xác định (chưa có phân tích)'))
        if (entry.overlay && 'linker' in entry.overlay) {
          if (entry.overlay.linker?.span && spanIsSafe(entry.record.en, entry.overlay.linker.span)) {
            connector.append(box('vi', `Từ nối trong câu: ${entry.overlay.linker.span.text}`
              + (entry.overlay.linker.vi ? ` — ${entry.overlay.linker.vi}` : '')))
          } else if (entry.overlay.linker === null) {
            connector.append(box('vi', entry.overlay.noLinkerNoteVi
              || 'Không có từ nối trong câu này; liên kết nằm ở quan hệ lập luận nêu trên.'))
          }
        } else if (entry.classification.detectedLinker) {
          connector.append(box('vi',
            `Câu có từ nối “${entry.classification.detectedLinker.text}” (chưa có phân tích quan hệ).`))
        }
        for (const ref of entry.overlay?.reference || []) {
          if (ref?.span && spanIsSafe(entry.record.en, ref.span)) {
            connector.append(box('vi', `Tham chiếu “${ref.span.text}”${ref.refersToVi ? ` → ${ref.refersToVi}` : ''}`))
          }
        }
        sheet.append(connector)
      }
      if (entry.section === 'conclusion') {
        const bodyHeads = ['body1', 'body2']
          .map(sec => entries.find(e => e.section === sec)).filter(Boolean)
        if (bodyHeads.length === 2) {
          sheet.append(tile('Kết luận tổng hợp cả hai thân bài', '', 'TRONG CÂU',
            ...bodyHeads.flatMap(head => [
              box('tag', `${sectionLabels[head.section]} · ${head.record.mark || ''}`),
              enBox(head.record.en, 'hint'),
            ])))
        }
      }
      const spans = []
      if (entry.overlay?.linker?.span) spans.push(entry.overlay.linker.span)
      for (const ref of entry.overlay?.reference || []) if (ref?.span) spans.push(ref.span)
      if (!spans.length && entry.classification.detectedLinker) spans.push(entry.classification.detectedLinker)
      const card = tile(`${entry.record.mark || ''} · ${entry.record.title || ''} — ${FUNCTION_LABELS[entry.classification.fn] || ''}`,
        entry.overlay ? '' : 'missing', entry.overlay ? 'TRONG CÂU' : 'CHƯA CÓ PHÂN TÍCH',
        richEn(entry.record.en, spans), ...ideaVi(entry.record))
      if (entry.section === section) card.classList.add('current-card')
      else card.classList.add('muted-card')
      const suggestion = entry.overlay?.linkingSuggestion
        || (entry.overlay?.rewriteSuggestion?.kind === 'linking' ? entry.overlay.rewriteSuggestion : null)
      if (suggestion) {
        const text = typeof suggestion === 'string' ? suggestion : suggestion.text
        if (text) card.append(layer('suggest', 'GỢI Ý VIẾT LẠI'), enBox(text, 'hint'),
          suggestion.constraintVi ? box('vi', `Điều kiện dùng: ${suggestion.constraintVi}`) : box('vi', ''))
      }
      sheet.append(card)
    })
    if (!entries.length) sheet.append(box('vi', 'Chưa có câu đã chốt để nối chuỗi lập luận.'))
  }

  function draw() {
    tabButtons.forEach((b, i) => {
      b.setAttribute('aria-selected', String(active === i))
      b.tabIndex = active === i ? 0 : -1
    })
    select.value = section
    const strip = box('strip'), grid = box('grid')
    strip.append(make('strong', '', topic.title || topic.id || 'Language Lab'), select)
    sheet.replaceChildren(strip)
    sheet.id = 't2lab-panel'
    sheet.setAttribute('role', 'tabpanel')
    sheet.setAttribute('aria-labelledby', `t2lab-tab-${active}`)
    if (active === 0) drawParaphrase(grid)
    else if (active === 1) drawVocab(grid)
    else if (active === 2) drawStructure()
    else drawLinking()
    if (!entries.length) {
      sheet.append(box('vi', 'Chốt thêm ý trong Guided Writing để mở ví dụ cho từng đoạn.'))
    }
  }
  draw()

  // Overlay tuỳ chọn: chưa có file thì giữ nguyên bản suy giảm trung thực.
  if (options.overlay === undefined && typeof fetch === 'function') {
    const url = options.overlayUrl || new URL('./academic-v2.json', import.meta.url).href
    fetch(url)
      .then(res => (res.ok ? res.json() : null))
      .then(raw => {
        const loaded = normalizeOverlay(raw)
        if (loaded) { overlay = loaded; entries = buildEntries(); draw() }
      })
      .catch(() => { /* suy giảm: không có overlay */ })
  }
}
