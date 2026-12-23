// KENT English · IELTS Writing Task 2 Language Lab (academic-v2 logic).
//
// Nguyên tắc (pilot/TAB-LOGIC-SPEC.md): render không bịa nội dung học thuật.
// Mọi khẳng định dạy học đến từ overlay academic-v2 (tuỳ chọn) hoặc từ chính
// câu đã chốt (span nguyên văn, cue kiểm chứng biên từ). Thiếu overlay thì
// hiện trạng thái thiếu trung thực, không lấp bằng mẫu chung.
//
// Overlay: academic-v2.json đặt cạnh module này (fragments được merge thành
// file đó). Caller có thể truyền sẵn qua options.overlay; nếu không, module
// vẽ ngay bản suy giảm, tự fetch tương đối theo import.meta.url qua
// promise dùng chung có timeout, rồi nâng cấp tại chỗ giữ trạng thái
// bài tập/focus; file chưa có / không đọc được thì giữ bản suy giảm.
// options.overlay === null tắt hẳn việc fetch.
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
  // Round-26 titles: Đối chiếu is a comparison of the two sides
  // (whereas/transmitting-vs-listening), Luận điểm bổ sung an
  // additional attributed reason, Luận điểm của phía ủng hộ the
  // supporters' topic sentence (relation topic_view, see
  // deriveRelationToPrev) -- none falls back to unknown.
  'body1|Đối chiếu': 'comparison',
  'body2|Đối chiếu': 'comparison',
  'body1|Luận điểm bổ sung': 'additional_reason',
  'body2|Luận điểm bổ sung': 'additional_reason',
  'body1|Luận điểm của phía ủng hộ': 'topic_sentence',
  'body2|Luận điểm của phía ủng hộ': 'topic_sentence',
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
  // Round-29: Khuyến nghị là câu đề xuất hành động ("should
  // therefore report…", "Editors should instead give…"), chức
  // năng recommendation với quan hệ solution (deriveRelationToPrev),
  // không phải hệ quả và không rơi xuống unknown.
  'body1|Khuyến nghị': 'recommendation',
  'body2|Khuyến nghị': 'recommendation',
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
  synthesis: 'Tổng hợp', recommendation: 'Khuyến nghị',
  conclusion: 'Kết luận', unknown: 'Chưa phân loại',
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
  topic_view: 'Mở quan điểm thứ nhất', solution: 'Đưa giải pháp',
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
  verb_phrase: 'cụm động từ', content: 'nội dung theo ngữ cảnh',
  indirect_question: 'câu hỏi gián tiếp (wh- + S + V)',
  reduced_indirect_question: 'câu hỏi gián tiếp rút gọn (wh- + to V)',
  relative_to_infinitive: 'mệnh đề quan hệ rút gọn (giới từ + which + to V)',
}
/* ------------------------------------------------------------------ */
/* Lexicon từ nối đóng: chỉ PHÁT HIỆN trong câu, không gán chức năng  */
/* ------------------------------------------------------------------ */
export const LINKER_LEXICON = [
  'on the other hand', 'on the positive side', 'on the negative side',
  'more importantly', 'in contrast', 'for example',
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
// "for example/for instance" chen giữa câu dạng parenthetical
// ("Medicine and engineering, for instance, require…", "A patient
// with limited mobility, for example, may miss…") cũng là từ nối
// minh họa thật: Tab 4 phải hiện/highlight nó, không ghi "không có
// từ nối". "for instance by V-ing" là minh họa cách thức trong câu
// hệ quả, vẫn là từ nối nhưng quan hệ câu giữ hệ quả (xem
// deriveRelationToPrev).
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
  const medial = String(en).match(/,\s*(for example|for instance)(?=\s*,|\s+by\b|\s*[.!?]\s*$)/i)
  if (medial) {
    const start = medial.index + medial[0].indexOf(medial[1])
    return { start, end: start + medial[1].length,
      text: en.slice(start, start + medial[1].length) }
  }
  // Round 32: nevertheless/however/nonetheless chen giữa câu là từ
  // nối tương phản thật ("Public museums and galleries nevertheless
  // offer…", de105; "Treatment nevertheless cannot…", "This,
  // however, is different", "can nevertheless…"): Tab 4 phải hiện
  // nó, không ghi không có từ nối. "however + tính từ" nhượng bộ
  // (however severe the problem is) không phải từ nối này.
  const medialContrast = String(en).match(
    /(?:^|[,;]\s*|\b(?:can|could|should|will|would|may|might|must|shall|is|are|was|were|has|have|had|do|does|did)\s+|\b[A-Za-z][A-Za-z'-]*(?:\s+[A-Za-z][A-Za-z'-]*){0,5}\s+)(nevertheless|however|nonetheless)(?=\s*,|\s+(?:can|could|should|will|would|may|might|must|shall|is|are|was|were|has|have|had|do|does|did|cannot|be|offer|offers|provide|provides|remain|remains|matter|matters|help|helps|allow|allows|create|creates|support|supports|require|requires|need|needs|give|gives|make|makes|take|takes|keep|keeps|show|shows|lead|leads|cause|causes|reduce|reduces|increase|increases|improve|improves|protect|protects|ensure|ensures|serve|serves|work|works|live|lives|depend|depends|belong|belongs|exist|exists|occur|occurs|seem|seems|appear|appears|become|becomes|grow|grows|rise|rises|fall|falls|spend|spends|invest|invests|fund|funds|prioritise|prioritize|focus|focuses|continue|continues|begin|begins|start|starts|change|changes|develop|develops|build|builds|raise|raises|lower|lowers|cut|cuts|open|opens|close|closes|pay|pays|save|saves|use|uses|choose|chooses|decide|decides|consider|considers|regard|regards|believe|believes|agree|agrees|disagree|disagrees|support|oppose|opposes|favour|favor|prefer|prefers|[a-z]+s)\b)/i)
  if (medialContrast) {
    const word = medialContrast[1]
    const start = medialContrast.index
      + medialContrast[0].toLowerCase().lastIndexOf(word.toLowerCase())
    // however + tính từ/trạng từ nhượng bộ: từ sau however là tính
    // từ và chủ ngữ + động từ nối đứng sau nữa.
    const after = String(en).slice(start + word.length).trim()
    if (!(/^(however|nonetheless)$/i.test(word)
        && /^[a-z-]+\s+(?:the|a|an|this|that|it|they|he|she|we)\b[^.!?]*\b(?:is|are|was|were|seems|seem|remains|remain)\b/i
          .test(after))) {
      return { start, end: start + word.length,
        text: en.slice(start, start + word.length) }
    }
  }
  return null
}
export const hasMedialExampleLinker = en =>
  /,\s*for (example|instance)\s*,/i.test(String(en || ''))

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
// Quan điểm được quy chiếu cho phía khác ở đầu câu ("Supporters of X
// argue that…", "Critics argue…", "Those who stress… argue…"): trong
// bài integrated đây là một thành phần của tổng hợp, trong bài
// agree/disagree/default đây là phía được nhượng bộ — không phải lý do
// của chính người viết và không phải tiếng nói cân trọng lượng của
// người viết dù mệnh đề được quy chiếu chứa outweigh/more significant.
const ATTRIBUTED_HEAD_RE = /^\s*(supporters|critics|opponents|proponents|advocates|detractors|those who|some people|many people|others)\b[^.;]{0,90}?\b(argue|argues|believe|believes|think|claim|claims|stress|see|raise|maintain|contend|regard|favour|favor|prefer|support|oppose)\b/i
export const isAttributedHead = en => ATTRIBUTED_HEAD_RE.test(String(en || ''))
// Bằng chứng cân trọng lượng thật trong câu: outweigh, so sánh đánh
// giá/phân bổ + than (xem hasHeadWeighingEvidence), cấp nhất phân bổ
// (greatest return), on balance, bù đắp được (compensate for), giá
// trị so với chi phí, hoặc cả hai phía cùng hiện diện
// (advantages…disadvantages, whereas đối chiếu hai phía). Chỉ "more
// anxious / less money / more likely / weaker" là hệ quả/xu hướng
// một phía, không phải cân trọng lượng.
export function hasWeighingEvidence(en, promptContext = '') {
  const text = String(en || '')
  if (hasHeadWeighingEvidence(text, promptContext)) return true
  if (/\b(greatest|strongest)\b/i.test(text)) return true
  if (/\bcompensate for\b/i.test(text)) return true
  if (/\b(good value for|value for (?:the )?money)\b/i.test(text)) return true
  if (/\bwhereas\b/i.test(text)) return true
  const positive = /\b(advantages?|benefits?|positive|gains?)\b/i.test(text)
  const negative = /\b(disadvantages?|drawbacks?|costs?|harm|negative|risks?)\b/i.test(text)
  return positive && negative
}
// Bằng chứng cân trọng lượng NGHIÊM NGẶT cho đầu thân bài (Tab 4):
// chỉ khi chính câu đầu đoạn tự cân hai phía/lựa chọn của đề —
// outweigh; so sánh ĐÁNH GIÁ + than (more important/effective/
// useful/fundamental… than, better/stronger choice than, matter
// more than); phân bổ nguồn lực cho lựa chọn đối chiếu (spend/give
// more money/time/priority on X than Y); chọn cấp nhất (most
// effective/best/strongest/main argument… among/of these);
// more/most importantly; on balance; greater weight;
// preferable/prefer/favour của người viết; best/better option.
// So sánh tốc độ/kích thước/chi phí/mức độ thuần tuý KHÔNG phải cân
// trọng lượng dù vế than là phía đối lập của đề: "a faster route
// into employment than lengthy degrees" và "faster environmental
// gains than restricting cars alone" là lợi thế so sánh của một
// phía (lý do/hệ quả), không phải người viết cân hai phía. Chỉ khi
// promptContext được truyền và vế than khớp lựa chọn trong đề KÈM
// từ vựng đánh giá/phân bổ ở trên mới tính; faster/shorter/larger/
// more expensive/cost less/more easily đứng một mình không tính.
// Cấu trúc lập trường (discuss/largely/outweigh stance) tự nó KHÔNG
// phải bằng chứng. whereas/hai phía cùng hiện diện/bù đắp là đối
// chiếu hai phía, không đủ để ghi cân trọng lượng ở đầu đoạn.
export function hasHeadWeighingEvidence(en, promptContext = '') {
  const text = String(en || '')
  if (/\boutweigh\w*\b/i.test(text)) return true
  if (/^\s*(more importantly|most importantly|above all)\b/i.test(text)) {
    return true
  }
  if (/\b(on balance|greater weight|more weight|most weight|weightier|carries greater weight|carry greater weight|matter more|matters more|matters most|matter most|mattered more)\b/i
      .test(text)) return true
  if (/\b(preferable|prefer|prefers|preferred option|favour|favor)\b/i
      .test(text)) return true
  if (/\bmore harm than good\b/i.test(text)) return true
  // Round 32: phán quyết tổng thể của người viết ("However, I
  // believe this trend is largely negative because…", de25) là cân
  // trọng lượng hai mặt của xu hướng, không chỉ tương phản với thân
  // nguyên nhân trước đó.
  if (/\b(?:largely|mainly|mostly|overall|on balance)\s+(?:a\s+)?(?:negative|positive)\b/i
        .test(text)
      || /\bI\s+(?:believe|regard|consider|see|view)\b[^.;]*\b(?:largely|mainly|mostly)\s+(?:a\s+)?(?:negative|positive)\b/i
        .test(text)) return true
  // So sánh hơn + than, trừ rather than/other than và thành ngữ
  // nothing/no/more than simple/merely (="chỉ là").
  const comparative = text.match(
    /\b(more|less|greater|better|worse|stronger|weaker)\b[^.;]{0,80}?\b(?<!rather )than\b([^.;]*)/i)
  if (comparative
      && !/\b(nothing|no|not) more than\b/i.test(text)
      && !/\bmore than (simple|merely|just|only)\b/i.test(text)) {
    const evaluative = /\b(more|less)\s+(?:\w+ly\s+)?(important|effective|effectively|beneficial|valuable|significant|useful|practical|suitable|appropriate|efficient|reliable|harmful|damaging|desirable|preferable|fundamental|sensible|consistent|responsive|tangible|lasting|comprehensive|serious)\b/i
        .test(text)
      || /\b(more|less)\s+(?:[a-z-]+\s+){0,2}?(advantages?|benefits?|harm|good|value|priority|weight)\b[^.;]{0,60}?\b(?<!rather )than\b/i
        .test(text)
      || /\b(better|worse|stronger|weaker)\s+(choice|option|argument|case|approach|method|way|solution|strategy)\b[^.;]{0,50}?\b(?<!rather )than\b/i
        .test(text)
      // Kết quả đánh giá so với biện pháp thay thế ("improves safety
      // more than any single programme"), không phải tốc độ thuần.
      || /\b(improves?|improved|reduces?|reduced|protects?|saves?|delivers?|achieves?)\b[^.;]{0,50}?\bmore than\b/i
        .test(text)
    // Phân bổ nguồn lực/sự ưu tiên giữa hai lựa chọn của đề.
    // Phân bổ chỉ tính khi đối tượng phân bổ là nguồn lực/quyền ưu
    // tiên (money/funding/time/priority/weight/support/value/use…)
    // hoặc spend more on X than Y. "give English greater rewards
    // than local languages receive" là cơ chế gây bất lợi cho phía
    // kia, không phải người viết cân phân bổ giữa hai lựa chọn.
    const allocation = /\b(spend|spends|spending|give|gives|given|allocate|allocates|devote|devotes|receive|receives|get|gets|deserve|deserves|direct|directs)\b[^.;]{0,50}?\b(more|less|greater)\s+(money|funding|investment|budget|time|priority|weight|attention|resources?|support|value|use|places|effort|space)\b[^.;]{0,50}?\b(?<!rather )than\b/i
        .test(text)
      || /\b(spend|spends|spending)\s+(more|less)\s+on\b[^.;]{0,60}?\b(?<!rather )than\b/i
        .test(text)
      || /\b(more|less|greater)\s+(money|funding|time|priority|weight|attention|resources?|support)\b[^.;]{0,60}?\b(?<!rather )than\b/i
        .test(text)
    if (evaluative || allocation) {
      // Vế than là mệnh đề hữu hạn chỉ người/hệ quả ("more useful
      // than workers can…") không phải lựa chọn đối chiếu; vế than
      // khớp promptContext (lựa chọn của đề) thì giữ bằng chứng.
      const complement = String(comparative[2] || '')
        .split(/,|\bbecause\b|\bas\b|\balthough\b/i)[0]
      const complementWords = complement.trim().toLowerCase()
        .match(/[a-z][a-z'-]*/g) || []
      const finiteClause = complementWords.slice(0, 5).some(w =>
        ['can', 'could', 'will', 'would', 'shall', 'should', 'may',
          'might', 'must', 'is', 'are', 'was', 'were', 'has', 'have',
          'does', 'did'].includes(w))
      const promptWords = new Set(String(promptContext || '')
        .toLowerCase().match(/[a-z][a-z'-]*/g) || [])
      const thanIsPromptSide = complementWords
        .some(w => w.length > 3 && promptWords.has(w))
      if (!finiteClause || thanIsPromptSide) return true
    }
  }
  // Chọn cấp nhất trong một tập lựa chọn.
  if (/\b(most|least)\s+(effective|important|significant|valuable|beneficial|useful|practical|suitable|appropriate|efficient|reliable)\b/i
      .test(text)) return true
  if (/\b(more|most)\s+(important|significant|valuable)\b/i.test(text)) {
    return true
  }
  // Một phía được cân trực tiếp với phía còn lại dù vế than bị lược:
  // "the advantages are greater…", "the disadvantages … are more
  // serious, which is why the trend is mainly negative". Chủ ngữ
  // phải là phía lợi/hại của đề và vị ngữ là so sánh đánh giá; "less
  // likely / more anxious" (hệ quả một phía) không thuộc mẫu này.
  if (/\b(advantages?|disadvantages?|drawbacks?|benefits?)\b[^.;]{0,60}?\b(are|is|seem|seems|remain|remains)\s+(?:greater|more\s+(?:serious|important|significant|valuable|beneficial)|less\s+(?:serious|important|significant|harmful|damaging))\b/i
      .test(text)) return true
  if (/\b(best|better|preferred|preferable)\s+(option|choice|approach|method|way|solution|strategy|use)\b/i
      .test(text)) return true
  if (/\b(strongest|greatest|main|primary|principal|leading)\s+(argument|reason|benefit|advantage|factor|consideration|case)\b/i
      .test(text)) return true
  if (/\b(greatest|strongest|highest|largest)\s+(?:[a-z-]+\s+){0,2}?(return|benefit|advantage|impact|effect|value|gain)\b/i
      .test(text)) return true
  if (/\bamong\b[^.;]{0,70}?\b(most|best|strongest|greatest)\b/i.test(text)
      || /\b(most|best|strongest|greatest)\b[^.;]{0,40}?\b(among|of these|of those)\b/i
        .test(text)) return true
  return false
}
// Mệnh đề quy chiếu cho phía khác (Supporters/Critics/Those who…
// argue/believe/think that…; Some people believe…): dấu hiệu cân
// nằm TRONG mệnh đề đó là cân của phía được quy chiếu, không phải
// của người viết — kể cả khi quy chiếu không ở đầu câu ("While some
// argue that X is more important than Y, …"). Người viết tự cân ở
// vế riêng sau dấu chấm phẩy / however / I believe… thì tính.
const ATTRIBUTED_CLAUSE_RE = /\b(supporters|critics|opponents|proponents|advocates|detractors|those who|some people|many people|others|some|people)\b[^.;]{0,90}?\b(argue|argues|believe|believes|think|claim|claims|stress|see|raise|maintain|contend|regard|favour|favor|prefer|support|oppose)\b/i
export function hasAuthorHeadWeighing(en, promptContext = '') {
  const text = String(en || '')
  if (!hasHeadWeighingEvidence(text, promptContext)) return false
  if (!isAttributedHead(text) && !ATTRIBUTED_CLAUSE_RE.test(text)) {
    return true
  }
  return /[.;]\s*(however|nevertheless|on balance|overall|i believe|i consider|in my view)\b[^.]*\b(outweigh\w*|more important|greater weight|most effective|prefer\w*)\b/i
    .test(text)
    || /^\s*i\b[^.;]*\b(believe|consider|regard|agree|disagree)\b[^.;]*\b(outweigh\w*|more important|greater weight|prefer\w*)\b/i
      .test(text)
}
// Cân trọng lượng theo tiếng nói người viết (không chỉ đầu đoạn):
// outweigh/so sánh đánh giá nằm trong mệnh đề quy chiếu cho
// Critics/Supporters không biến câu thành câu cân trọng lượng của
// bài; so sánh tốc độ của phía được nhượng bộ cũng vậy.
export function hasAuthorWeighing(en, promptContext = '') {
  const text = String(en || '')
  if (!hasWeighingEvidence(text, promptContext)) return false
  if (!isAttributedHead(text) && !ATTRIBUTED_CLAUSE_RE.test(text)) {
    return true
  }
  return /[.;]\s*(however|nevertheless|on balance|overall|i believe|i consider|in my view)\b[^.]*\b(outweigh\w*|more important|greater weight)\b/i
    .test(text)
}
// Title "Cân trọng lượng" không có bằng chứng cân CỦA NGƯỜI VIẾT
// trong câu thì chức năng thật suy từ chính câu: tương phản (By
// contrast…), tổng hợp hai phía (both…rather than / alongside), lý
// do bổ sung được quy chiếu (Some argue…), còn lại là hệ quả thuần.
// Trả null khi câu thật sự cân.
export function weighingFallback(en, promptContext = '') {
  const text = String(en || '')
  // Câu quá ngắn/trống không đủ bằng chứng để ghi đè title dữ liệu.
  if (text.trim().split(/\s+/).filter(Boolean).length < 5) return null
  if (hasAuthorWeighing(text, promptContext)) return null
  if (/^\s*(by contrast|in contrast|however|nevertheless|on the other hand)\b/i
      .test(text)) return { fn: 'comparison', relation: 'contrast', title: 'So sánh' }
  if (/\b(both\b[^.;]{0,80}?\brather than\b|alongside\b|instead of simply)\b/i
      .test(text)) return { fn: 'synthesis', relation: 'synthesis', title: 'Tổng hợp hai phía' }
  if (/^\s*some (people )?(argue|believe|think)\b/i.test(text)) {
    return { fn: 'additional_reason', relation: 'addition', title: 'Lý do bổ sung' }
  }
  return { fn: 'consequence', relation: 'consequence', title: 'Hệ quả' }
}
// Round 30: title dữ liệu lệch chức năng thật của câu thì derivation
// ghi đè cả title hiển thị, function và relation cho khớp nhau:
// - Khuyến nghị: "should/must therefore + hành động" (Governments
//   should therefore fund…, system must therefore treat…, Imports
//   should therefore be confined…, Policy should therefore spend…)
//   và "can therefore prioritise" (quyết định phân bổ) là đề xuất
//   hành động, không phải hệ quả/tổng hợp hai phía/cơ chế. "can/
//   could therefore + kết quả" thuần (can therefore widen/reach/
//   support…) vẫn là hệ quả. Luận điểm chính đầu đoạn giữ nguyên.
// - Tổng hợp: "Together, X and Y show whether/how…" hai chỉ báo
//   cùng cho thấy một điều là tổng hợp, không phải hệ quả; "Together,
//   <nguyên nhân> leave/can reduce…" vẫn là hệ quả của nguyên nhân
//   gộp nên không lật.
// - Nỗi lo được quy chiếu: "Many communities fear that…" là lý do
//   bổ sung của phía đó (lo ngại được nêu), không phải hệ quả của
//   cơ chế ngay trước nó.
// - Giới hạn: "The effect depends more on X than on assuming Y"
//   (và Success/benefit depends on…) nêu điều kiện của tác động,
//   không phải hệ quả; "although benefits depend on…" trong câu hệ
//   quả và "cost thus depends on…" giữ nguyên hệ quả.
// Round 32: câu ghi Minh họa chỉ là minh họa khi có từ nối minh họa
// hoặc một trường hợp cụ thể (người/vật đơn lẻ trong tình huống,
// tên riêng, Consider/Suppose…). Khẳng định chung về một lớp đối
// tượng ("Hospitals recruit…", "Solar and wind electricity
// reduces…", "Replication is valuable when…") là cụ thể hóa cơ
// chế/ý trước, không phải ví dụ.
export function hasExampleInstance(en) {
  const text = String(en || '')
  if (/\bfor (example|instance)\b|\bsuch as\b|\bincluding\b|\be\.g\./i
      .test(text)) return true
  if (/^\s*(consider|suppose|imagine|take)\b/i.test(text)) return true
  if (/\blike\s+(?:[A-Z][A-Za-z]+|Médecins|UNICEF|NASA)/.test(text)) return true
  // Tên riêng/tổ chức cụ thể giữa câu (NASA, Jamaica and Kenya,
  // Médecins Sans Frontières and UNICEF).
  if (/\b[A-Z]{2,}\b/.test(text.slice(1))
      || /\b(?:in|from|like|and)\s+[A-Z][a-z]+(?:\s+(?:and|or)\s+[A-Z][a-z]+)?\b/
        .test(text)) return true
  // Tình huống đơn lẻ: a/an/someone + danh từ + modal/mệnh đề quan
  // hệ/điều kiện, hoặc bối cảnh cụ thể mở đầu.
  if (/^\s*(a|an|someone|somebody|one)\b[^.;]*\b(can|could|may|might|would|who|that|which|when|if|facing|working|living|struggling|waiting|reviewing|comparing)\b/i
      .test(text)) return true
  if (/^\s*(in|at|during|when|if)\s+(a|an|the)\b[^.;]*\b(can|could|may|might|would)\b/i
      .test(text)) return true
  return false
}
export function isGeneralClaimExample(en) {
  const text = String(en || '').trim()
  if (!text || hasExampleInstance(text)) return false
  // Chủ ngữ lớp chung số nhiều / trừu tượng + hiện tại đơn khẳng
  // định chung, không modal tình huống đơn lẻ.
  if (/^(hospitals|schools|governments|companies|employers|parents|students|teachers|workers|residents|consumers|people|many|most|some of the|urban|solar|replication|throwing|the environmental|the effect|the cost|the return)\b/i
      .test(text)
      && !/\b(can|could|may|might|would)\b/i.test(text)) return true
  if (/^[A-Z][A-Za-z-]+(?:\s+(?:and|or)\s+[a-z-]+)?\s+(?:electricity|pollution|energy|power|technology|education|training|research|development|growth|change|use|access|support|care|health|work|study|learning|teaching|spending|housing|transport|food|water|information|communication|advertising|tourism|trade|investment|funding)\b[^.;]*\b(?:is|are|reduces|increases|creates|provides|offers|helps|allows|leads|causes|shows|means|matters|depends|requires|illustrates|goes|comes|works|plays|serves|acts)\b/i
      .test(text)
      && !/\b(can|could|may|might|would)\b/i.test(text)) return true
  return false
}
export function semanticFunctionOverride(en, fn) {
  const text = String(en || '')
  if (!text || !fn || fn === 'topic_sentence'
      || fn === 'conclusion' || fn === 'stance'
      || fn === 'paraphrase') return null
  if (['consequence', 'synthesis', 'mechanism', 'additional_reason',
      'reason', 'limitation', 'weighing'].includes(fn)
      && (/\b(should|must)\s+therefore\b/i.test(text)
        || /\bcan\s+therefore\s+(prioritise|prioritize)\b/i.test(text))) {
    return { fn: 'recommendation', title: 'Khuyến nghị',
      relation: 'solution' }
  }
  // Round 32: title Nhượng bộ nhưng câu là cơ chế vận hành thuần,
  // không dấu hiệu nhượng bộ ("Minimum training, licensing… and
  // equipment standards reduce preventable risk and stop…", de49):
  // chức năng thật là cơ chế. Nhượng bộ thật có Admittedly/although/
  // still need… giữ nguyên.
  if (fn === 'concession'
      && !/^\s*(admittedly|although|even though|while|it is true that|granted)\b/i
        .test(text)
      && !/\bstill\s+(need|needs|require|requires|matter|matters)\b/i
        .test(text)
      && /\b(reduce|reduces|prevent|prevents|stop|stops|allow|allows|enable|enables|help|helps|protect|protects|ensure|ensures|provide|provides|create|creates|support|supports)\b/i
        .test(text)) {
    return { fn: 'mechanism', title: 'Cơ chế', relation: 'mechanism' }
  }
  // Round 32: Minh họa là khẳng định chung không trường hợp cụ thể
  // thì hạ xuống cụ thể hóa (xem isGeneralClaimExample).
  if (fn === 'example' && isGeneralClaimExample(text)) {
    return { fn: 'specification', title: 'Cụ thể hóa',
      relation: 'specification' }
  }
  if (fn !== 'consequence') return null
  if (/^\s*together,[^.;]*\b(show|shows|demonstrate|demonstrates|reveal|reveals)\s+(whether|how|what)\b/i
      .test(text)) {
    return { fn: 'synthesis', title: 'Tổng hợp hai phía',
      relation: 'synthesis' }
  }
  if (/^\s*(many|some|most)?\s*(communities|people|residents|parents|workers|students|families|voters|consumers)\s+fear\s+that\b/i
      .test(text)) {
    return { fn: 'additional_reason', title: 'Lý do bổ sung',
      relation: 'addition' }
  }
  if (/^\s*(the\s+(effect|result|outcome)|success|this\s+(wider\s+)?benefit)\b[^.;]*\bdepends\s+(more\s+)?on\b/i
      .test(text)) {
    return { fn: 'limitation', title: 'Giới hạn/điều kiện',
      relation: 'limitation' }
  }
  return null
}
export function classifyRecord(record, overlayRecord, stanceId) {
  const detected = detectLinker(record?.en || '')
  const title = String(record?.title || '').trim()
  let fn = overlayRecord?.function
    || functionForTitle(record?.section, title)
  // Không overlay: minh họa chen giữa câu và tổng hợp ngoài
  // integrated vẫn suy như đường overlay, không hiện nhãn lệch.
  let alignedTitle = null
  // Round 30: khuyến nghị/tổng hợp/nỗi lo/giới hạn suy từ chính câu
  // thắng title Hệ quả/Tổng hợp hai phía lệch (xem
  // semanticFunctionOverride); title hiển thị đi cùng function.
  const semantic = semanticFunctionOverride(record?.en || '', fn)
  if (semantic) { fn = semantic.fn; alignedTitle = semantic.title }
  // Round 32 (B): "For example/For instance" mở đầu câu là minh
  // họa ở MỌI đường render, kể cả record nhánh thay thế không có
  // overlay mà title gốc ghi Cụ thể hóa (derivedFunctionTitle chỉ
  // chạy khi dựng overlay nên classifyRecord từng giữ nguyên
  // specification cho các record đó).
  if (/^\s*for (example|instance)\b/i.test(record?.en || '')) {
    fn = 'example'; alignedTitle = 'Minh họa'
  }
  if (!semantic && !overlayRecord?.function && hasMedialExampleLinker(record?.en)
      && ['reason', 'additional_reason', 'specification',
        'consequence', 'mechanism'].includes(fn)) {
    fn = 'example'; alignedTitle = 'Minh họa'
  }
  if (!semantic && fn === 'synthesis' && stanceId
      && !/^(integrated|balanced)$/.test(String(stanceId))) {
    const text = String(record?.en || '')
    if (/,\s*but\b/i.test(text)
        && !/\b(therefore|from this perspective)\b/i.test(text)) {
      fn = 'limitation'; alignedTitle = 'Giới hạn/điều kiện'
    } else {
      fn = 'consequence'; alignedTitle = 'Hệ quả'
    }
  }
  // Nhãn cân trọng lượng không bằng chứng trong câu bị hạ xuống chức
  // năng thật của câu (hệ quả/tương phản/tổng hợp) kèm title hiển thị
  // khớp, kể cả khi overlay/title dữ liệu vẫn ghi "Cân trọng lượng".
  const fallback = fn === 'weighing' ? weighingFallback(record?.en || '') : null
  if (fallback) fn = fallback.fn
  if (!fn) return { fn: 'unknown', source: 'unknown', modifiers: [], needsReview: true, detectedLinker: detected }
  // Modifier nhượng bộ/tương phản của luận điểm chính phải hiện cùng
  // chức năng kể cả khi overlay đã khai function: overlay không khai
  // modifiers thì suy từ title ("Luận điểm chính (nhượng bộ/đối lập)")
  // và từ nối mở đầu câu (Admittedly/However…), không bỏ rơi chúng.
  const modifiers = [...new Set(
    Array.isArray(overlayRecord?.modifiers) ? overlayRecord.modifiers : [])]
  const head = detected?.text.toLowerCase()
  if (fn === 'topic_sentence'
      && (/nhượng bộ/i.test(title) || head === 'admittedly'
        // Round 32: nhượng bộ rồi phản bác trong chính luận điểm
        // chính ("Some advertising undoubtedly creates…, but this
        // does not show…", de12; "Other subjects remain valuable,
        // but…"; "This system has real benefits…, but I regard…")
        // mang modifier nhượng bộ dù không mở đầu bằng Admittedly.
        || /\b(undoubtedly|certainly|of course)\b[^.;]*,\s*but\b/i
          .test(record?.en || '')
        || /\b(remains?|still)\b[^.;]{0,60}?\b(valuable|necessary|important|essential|need|needs)\b[^.;]*,\s*but\b/i
          .test(record?.en || '')
        || /\bhas real (benefits|advantages|value)\b[^.;]*,\s*but\b/i
          .test(record?.en || '')
        || /^\s*(formal institutions|other [a-z]+ subjects|treatment)\b[^.;]*,\s*but\b/i
          .test(record?.en || ''))
      && !modifiers.includes('concession')) modifiers.push('concession')
  if (fn === 'topic_sentence'
      && (/đối lập|tương phản/i.test(title)
        || ['however', 'nevertheless', 'in contrast', 'on the other hand']
          .includes(head)
        || /^\s*on the (positive|negative) side\b/i.test(record?.en || '')
        || /\bnevertheless\b/i.test(record?.en || ''))
      && !modifiers.includes('contrast')) modifiers.push('contrast')
  // However/nevertheless tương phản không biến câu thành chỉ "giới hạn":
  // câu giới hạn/điều kiện mở đầu hoặc chen however vẫn mang quan hệ
  // tương phản với ý trước, hiện cả hai lớp thay vì nuốt mất however
  // vào nhãn limitation. "however + tính từ" nhượng bộ (không dấu phẩy
  // sau however) không tính.
  if (fn !== 'topic_sentence' && !modifiers.includes('contrast')
      && (/^\s*(however|nevertheless|nonetheless|in contrast|by contrast|on the other hand|on the positive side|on the negative side)\b/i
          .test(record?.en || '')
        || /[,;]\s*(however|nevertheless|nonetheless),/i
          .test(record?.en || '')
        || /\bnevertheless\b/i.test(record?.en || ''))) {
    modifiers.push('contrast')
  }
  // Class-closure C37: luận điểm chính mở đầu bằng từ nhượng
  // bộ/tương phản không còn là needsReview — phân loại toàn bộ
  // 649 record cũ cho thấy cả 649 đều là b1s1/b2s1, title Luận
  // điểm chính, fn topic_sentence và modifier concession/
  // contrast đã được gắn ở trên, nên chức năng đã xác định,
  // không phải chưa kiểm chứng. Chỉ title lạ (evaluation) khi
  // chưa có overlay mới cần review thật.
  const needsReview = !overlayRecord?.function
    && REVIEW_TITLES.has(title)
  return {
    fn, source: overlayRecord?.function ? 'overlay' : 'table',
    modifiers, needsReview, detectedLinker: detected,
    ...(fallback ? { displayTitle: fallback.title, weighingFallback: fallback }
      : alignedTitle ? { displayTitle: alignedTitle } : {}),
  }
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
  link_back: 'addition', synthesis: 'synthesis',
  recommendation: 'solution', conclusion: 'conclusion',
}
// Frame slot typing: nhãn trong [] là nhãn NỘI DUNG (ý gì đặt vào đó),
// không phải loại cụm. Chỉ gán loại ngữ pháp khi nhãn tự nó nói rõ
// (mệnh đề/cụm giới từ/V-ing…) hoặc ngữ cảnh trong pattern ép loại đó
// (because/If/so/but + mệnh đề; because of/without/rather than + cụm;
// therefore/modal + cụm động từ). Còn lại là 'content' và UI không hiện
// chip loại cụm — không bao giờ mặc định noun_phrase cho placeholder nội dung.
const DETERMINER_WORDS = new Set(['a', 'an', 'the', 'this', 'that', 'these',
  'those', 'their', 'its', 'his', 'her', 'our', 'your', 'my', 'each', 'every',
  'any', 'some', 'no', 'other', 'another', 'one', 'two', 'three', 'more',
  'most', 'much', 'many', 'several', 'all', 'both', 'such'])
const PREPOSITION_WORDS = new Set(['of', 'for', 'with', 'from', 'in', 'on',
  'at', 'by', 'under', 'over', 'against', 'between', 'among', 'through',
  'during', 'about', 'into', 'across', 'after', 'before', 'behind', 'below',
  'beyond', 'despite', 'except', 'like', 'near', 'off', 'onto', 'outside',
  'per', 'toward', 'towards', 'upon', 'via', 'within', 'without'])
const SUBJECT_PRONOUNS = new Set(['i', 'you', 'he', 'she', 'it', 'we', 'they',
  'there'])
const AUXILIARY_WORDS = new Set(['am', 'is', 'are', 'was', 'were', 'be',
  'been', 'being', 'has', 'have', 'had', 'do', 'does', 'did', 'can', 'could',
  'may', 'might', 'must', 'should', 'will', 'would', 'shall', 'cannot'])
const ADVERB_WORDS = new Set(['also', 'still', 'only', 'even', 'merely',
  'simply', 'just', 'not', 'never', 'ever', 'rather', 'instead', 'later',
  'earlier', 'previously', 'increasingly', 'actively', 'away', 'downstream',
  'alone', 'together', 'enough', 'more', 'less', 'most', 'far', 'much'])
// Động từ nguyên thể thường gặp sau to / rather than / but trong ngân hàng;
// danh từ đồng hình (change, work, travel…) chỉ tính là động từ khi ngữ cảnh
// ép (anchor to-infinitive hoặc tân ngữ theo sau), xem classifyComplement.
const BASE_VERBS = new Set(['be', 'have', 'do', 'make', 'take', 'give', 'keep',
  'bring', 'build', 'raise', 'reduce', 'improve', 'support', 'provide',
  'allow', 'help', 'lead', 'cause', 'increase', 'develop', 'protect',
  'ensure', 'avoid', 'prevent', 'promote', 'encourage', 'require', 'need',
  'use', 'work', 'live', 'study', 'learn', 'teach', 'pay', 'spend', 'save',
  'cut', 'open', 'create', 'attend', 'educate', 'manage', 'discover',
  'target', 'become', 'carry', 'obtain', 'organise', 'organize', 'fall',
  'prepare', 'dispose', 'stimulate', 'inform', 'sell', 'maintain', 'end',
  'redesign', 'treat', 'decide', 'reformulate', 'read', 'feel', 'wait',
  'lose', 'divide', 'respond', 'accept', 'abandon', 'broaden', 'require',
  'recruit', 'solve', 'adapt', 'collaborate', 'analyse', 'analyze',
  'distinguish', 'invest', 'concentrate', 'master', 'promote', 'drive',
  'expose', 'encounter', 'explain', 'describe', 'assess', 'check', 'choose',
  'consider', 'continue', 'contribute', 'depend', 'earn', 'enable', 'enter',
  'expand', 'expect', 'face', 'find', 'focus', 'gain', 'generate', 'grow',
  'handle', 'identify', 'introduce', 'join', 'limit', 'meet', 'move',
  'offer', 'participate', 'produce', 'protect', 'receive', 'recognise',
  'recognize', 'remain', 'remove', 'replace', 'rely', 'seek', 'serve',
  'share', 'spend', 'start', 'struggle', 'succeed', 'suffer', 'travel',
  'understand', 'visit', 'win', 'achieve', 'act', 'add', 'affect', 'afford',
  'apply', 'argue', 'ask', 'attempt', 'attract', 'benefit', 'change',
  'compete', 'complete', 'control', 'cope', 'deliver', 'demonstrate',
  'design', 'determine', 'discourage', 'discuss', 'eliminate', 'employ',
  'engage', 'enhance', 'enjoy', 'establish', 'evaluate', 'examine',
  'experience', 'extend', 'fail', 'follow', 'form', 'fund', 'guarantee',
  'implement', 'impose', 'include', 'influence', 'introduce', 'involve',
  'lack', 'last', 'listen', 'matter', 'measure', 'obtain', 'operate',
  'participate', 'perform', 'plan', 'practise', 'practice', 'prefer',
  'preserve', 'prevent', 'prioritise', 'prioritize', 'process', 'prohibit',
  'purchase', 'pursue', 'reach', 'realise', 'realize', 'reduce', 'refer',
  'reflect', 'refuse', 'regulate', 'reinforce', 'reject', 'relate',
  'release', 'replace', 'represent', 'resolve', 'restrict', 'retain',
  'retire', 'rise', 'risk', 'run', 'secure', 'select', 'separate', 'set',
  'shape', 'shift', 'show', 'solve', 'specialise', 'specialize', 'stay',
  'strengthen', 'submit', 'suggest', 'supply', 'survive', 'sustain',
  'switch', 'tackle', 'tend', 'train', 'transfer', 'transform', 'treat',
  'trust', 'try', 'undertake', 'use', 'value', 'vary', 'view', 'volunteer',
  'waste', 'watch', 'wear', 'weigh', 'widen', 'punish', 'imprison', 'fine',
  'ban', 'subsidise', 'subsidize', 'emphasise', 'emphasize', 'minimise', 'leave',
  'search', 'staff', 'equip', 'store', 'lower', 'deserve', 'address',
  'regard', 'fear', 'stress', 'favour', 'favor', 'damage', 'threaten',
  'accelerate', 'tighten', 'contribute',
  'speak', 'await', 'write', 'begin', 'repeat', 'play', 'continue',
  'maximise', 'utilise', 'utilize', 'detain', 'rehabilitate', 'sentence',
  'arrive', 'inspect', 'come', 'suit', 'update', 'look', 'recover',
  'think', 'outweigh', 'lack', 'exert', 'determine', 'justify', 'peak',
  'undermine', 'catch', 'harden', 'become', 'hear', 'fix', 'exclude',
  'delay', 'direct', 'depict', 'shift', 'handle', 'differ', 'enjoy',
  'know', 'allocate', 'draw', 'repeat', 'bring',
  // Động từ phối hợp sau and/or từng bị chip cụm danh từ vì ngoài
  // lexicon ("can cause injuries and [endanger] rescuers",
  // "can test and [refine] ideas", "should protect and [restore]
  // habitats"): bổ sung đúng các động từ nguyên thể này.
  'endanger', 'refine', 'restore', 'prejudice', 'deter', 'respect',
  'rebuild', 'advance', 'discipline', 'enrich', 'incur', 'record',
  'diversify', 'post', 'highlight', 'rescue', 'relay', 'withdraw',
  // navigate/amplify/annoy từng bị chip danh từ bổ nghĩa vì ngoài
  // lexicon; acknowledge/stop là nguyên thể đầu trong cấu trúc
  // watch + tân ngữ + nguyên thể trần và have to stop or seek.
  'navigate', 'amplify', 'annoy', 'acknowledge', 'apologise',
  'apologize', 'stop', 'observe', 'notice', 'witness', 'spot', 'let',
  'misunderstand',
  // Round 30: động từ chính/hữu hạn ngoài lexicon từng làm slot đầu
  // cụm bị nhãn danh từ bổ nghĩa ("movements each [express] distinct
  // values", "meaningful [life] encompasses…", "medical [evidence]
  // links…", "when the worker returns", "when television
  // displaces…"): bổ sung các động từ nguyên thể này để
  // isFiniteVerb/hasFinite nhận đúng dạng -s của chúng.
  'express', 'encompass', 'link', 'weaken', 'attest', 'depart',
  'arise', 'erode', 'intensify', 'return', 'reward', 'displace',
  'disappear', 'spread', 'fill', 'match', 'seem', 'deepen',
  'reveal', 'proceed'])
// "to" là giới từ (không phải to-infinitive) sau các anchor này:
// linked/related/connected to, contribute to, respond to, suited to,
// access to, led to, according to… Complement là NP hoặc V-ing.
const PREPOSITIONAL_TO_ANCHORS = new Set(['linked', 'related', 'connected',
  'contribute', 'contributes', 'contributing', 'contributed', 'respond',
  'responds', 'responded', 'suited', 'access', 'addition', 'according',
  'led', 'leads', 'lead', 'susceptible', 'adapted', 'matched', 'exposed',
  'committed', 'devoted', 'opposed', 'accustomed', 'addicted', 'attached',
  'attributed', 'confined', 'dedicated', 'limited', 'restricted',
  'sensitive', 'similar', 'subject', 'vulnerable', 'weight', 'objection',
  'alternative', 'answer', 'answers', 'approach', 'barrier', 'challenge',
  'damage', 'exception', 'key', 'reaction', 'reference', 'resistance',
  'response', 'solution', 'threat', 'visit'])
const NOUN_SUFFIX = /(tion|sion|ness|ment|ity|ance|ence|ship|dom|hood|ism|age|ure|sis|ics|ist|ists|er|ers|or|ors)$/
const ADJECTIVE_SUFFIX = /(al|ic|ical|ous|ive|ary|ory|ful|less|able|ible|ant|ent|ed)$/
const KNOWN_ADJECTIVES = new Set(['strong', 'weak', 'better', 'worse', 'best',
  'worst', 'good', 'bad', 'free', 'safe', 'essential', 'important',
  'practical', 'compulsory', 'specialised', 'specialized', 'isolated',
  'prohibited', 'predetermined', 'gendered', 'personal', 'physical',
  'modern', 'public', 'private', 'local', 'global', 'economic', 'social',
  'cognitive', 'simple', 'clear', 'effective', 'efficient', 'available',
  'necessary', 'possible', 'likely', 'difficult', 'easy', 'hard', 'young',
  'old', 'new', 'full', 'empty', 'ready', 'aware', 'responsible', 'similar',
  'different', 'same', 'own', 'certain', 'serious', 'severe', 'strict',
  'uncomfortable', 'unsatisfying', 'identical', 'manipulative', 'tighter',
  'nutritionally', 'deliberate', 'persistent', 'targeted', 'shared',
  'underused', 'repeated', 'vocational', 'conservation', 'expanding', 'fair',
  'punitive', 'harsh', 'lenient', 'maximum', 'minimum', 'mere', 'main',
  'major', 'minor', 'whole', 'entire', 'particular', 'specific', 'general',
  'various', 'numerous', 'outdoor', 'indoor', 'online', 'digital',
  'traditional', 'conventional', 'formal', 'informal', 'professional', 'brief',
  'written', 'selected', 'verified', 'identical', 'underused',
  'academic', 'voluntary', 'mandatory', 'optional', 'cognitive', 'local',
  'realistic', 'positive', 'negative', 'manageable', 'dangerous',
  'affordable', 'accessible', 'visible', 'worthless', 'easier', 'potential',
  'beautiful', 'legitimate', 'sufficient', 'indispensable', 'powerful',
  'growing', 'rising', 'falling', 'existing', 'remaining', 'following',
  // Tính từ bổ nghĩa từng bị chip cụm danh từ chủ ngữ/cụm danh từ
  // ("because [moderate] play can…", "[fake] news", "[broad]
  // restrictions", "[vast] collections", "[marine] sanctuaries").
  'moderate', 'fake', 'perfect', 'broad', 'vast', 'adequate',
  'fast', 'risky',
  'inadequate', 'marine', 'reputational', 'influential', 'underground',
  'unmet', 'postgraduate', 'former', 'uncertain', 'proven',
  'specialist', 'western', 'deep', 'lengthy', 'quiet', 'scarce',
  // Tính từ bổ nghĩa từng bị fallback thành danh từ bổ nghĩa
  // (round 26: compact/unsafe/widespread/dense/clean/irregular/
  // lifelong/solar/handheld/intense/subtle/cold/wealthy/unpaid/
  // unhealthy/delicate/insecure/concise/huge/overnight/great).
  'compact', 'unsafe', 'widespread', 'dense', 'clean', 'irregular',
  'lifelong', 'solar', 'handheld', 'intense', 'subtle', 'cold',
  'wealthy', 'unpaid', 'unhealthy', 'delicate', 'insecure',
  'concise', 'huge', 'overnight', 'great',
  // precise/dry/considerate/unhappy/duplicate từng bị nhãn danh từ
  // bổ nghĩa ("ask precise questions", "unusually dry seasons",
  // "Considerate conduct", "unhappy work", "duplicate print").
  'precise', 'dry', 'considerate', 'unhappy', 'duplicate'])
// Compound gạch nối danh–danh bổ nghĩa cho danh từ đầu cụm
// ("work-life balance", "fossil-fuel use", "labour-market
// policies"): danh từ bổ nghĩa, không phải tính từ ghép như
// family-run/well-rounded/low-income/long-term/face-to-face.
const NOUN_NOUN_COMPOUNDS = new Set(['work-life', 'fossil-fuel',
  'labour-market', 'labor-market', 'secondary-school',
  'foreign-language', 'public-transport', 'road-safety',
  'public-interest', 'resource-allocation', 'social-media',
  'land-use', 'local-market', 'social-purpose', 'data-analysis',
  'corporate-responsibility', 'crime-prevention', 'social-science',
  'air-raid', 'bicycle-repair', 'blood-pressure', 'blood-sugar',
  'public-service', 'health-promotion', 'public-health',
  'equipment-maintenance', 'international-news', 'living-cost',
  'health-care', 'child-care', 'tax-revenue', 'energy-use',
  'water-use', 'land-ownership', 'job-market', 'housing-market',
  'food-production', 'waste-management', 'traffic-flow',
  'air-quality', 'water-quality', 'school-education'])
function complementTokens(text) {
  return (String(text || '').toLowerCase().match(/[a-z][a-z'-]*/g) || [])
}
// Phân loại complement thật trong câu mẫu (đoạn sau anchor, cắt ở dấu
// phẩy/chấm phẩy đầu tiên để không nuốt mệnh đề chính theo sau).
// verbForm: loại trả về khi complement mở đầu bằng động từ nguyên thể
// ('bare_infinitive' sau rather than, 'to_infinitive' sau to,
// 'verb_phrase' sau but/than). Không chắc -> null (caller hạ xuống
// 'content', không hiện chip sai).
function isFiniteVerb(word) {
  if (!word) return false
  if (AUXILIARY_WORDS.has(word)) return true
  const stems = [word.replace(/ies$/, 'y'), word.replace(/es$/, ''),
    word.replace(/s$/, '')]
  return /(s|es)$/.test(word) && stems.some(stem => BASE_VERBS.has(stem))
}
const HOMOGRAPH_NOUNS = new Set(['travel', 'work', 'benefit', 'change',
  'support', 'use', 'exercise', 'study', 'research', 'form', 'present',
  'demand', 'supply', 'cost', 'risk', 'value', 'view', 'practice',
  'experience', 'influence', 'control', 'design', 'plan', 'hope', 'need',
  'help', 'answer', 'visit', 'move', 'approach', 'process', 'report',
  'people', 'war', 'prison', 'homework', 'sport', 'judgement', 'judgment'])
function classifyComplement(rawComplement, verbForm) {
  const segment = String(rawComplement || '').split(/[,;:]/)[0]
  const words = complementTokens(segment)
  if (!words.length) return null
  const [first, second] = words
  if (first === 'to' && words[1]) {
    return BASE_VERBS.has(words[1]) ? 'to_infinitive' : 'prepositional_phrase'
  }
  if (PREPOSITION_WORDS.has(first)) return 'prepositional_phrase'
  if (SUBJECT_PRONOUNS.has(first)) return 'clause'
  if (first === 'ever') return 'adverbial'
  if (ADVERB_WORDS.has(first) || /ly$/.test(first)) {
    if (words.length === 1) return 'adverbial'
    const rest = classifyComplement(words.slice(1).join(' '), verbForm)
    // "rather than simply punish" / "but also require" / "but also creates":
    // trạng từ + động từ vẫn là cụm động từ đó, kể cả động từ ngoài danh
    // sách BASE_VERBS hoặc dạng ngôi thứ ba.
    if (rest && rest !== 'noun_phrase') return rest
    if (rest === 'noun_phrase' && verbForm === 'verb_phrase'
        && isFiniteVerb(words[1])) return 'verb_phrase'
    if (rest) return rest
    return verbForm || 'adverbial'
  }
  if (first.endsWith('ing') && first.length > 4
      && !['morning', 'evening', 'thing', 'king', 'ring', 'string']
        .includes(first)) {
    const nounIng = ['funding', 'housing', 'training', 'learning',
      'teaching', 'spending', 'advertising', 'recycling', 'building']
    // "while struggling learners receive…" là mệnh đề (V-ing bổ nghĩa cho
    // chủ ngữ); "while continuing to use…" / "while protecting children
    // from…" là V-ing. "than funding for schools" là NP.
    if (verbForm === 'verb_phrase' && second && /s$/.test(second)
        && words[2] && (isFiniteVerb(words[2]) || BASE_VERBS.has(words[2]))) {
      return 'clause'
    }
    if (!(nounIng.includes(first) && second
        && (PREPOSITION_WORDS.has(second) || isFiniteVerb(second)))) {
      return 'verb_ing'
    }
  }
  // Chủ ngữ + động từ trong complement là mệnh đề, kể cả chủ ngữ là danh
  // từ trần/đồng hình: "while visitors ask", "but support helps",
  // "while local families benefit" — không phải NP/VP.
  if (verbForm === 'verb_phrase' && words.length >= 2) {
    const isThirdPersonVerb = isFiniteVerb
    if (AUXILIARY_WORDS.has(second) || isThirdPersonVerb(second)
        || (/s$/.test(first) && BASE_VERBS.has(second))
        // Động từ nguyên thể ở vị trí thứ ba chỉ là động từ của chủ ngữ
        // số nhiều đứng trước nó ("local families benefit"); tính từ +
        // danh từ đồng hình ("essential daily travel") là cụm danh từ.
        || (words.length >= 3 && (AUXILIARY_WORDS.has(words[2])
          || isThirdPersonVerb(words[2])
          || (BASE_VERBS.has(words[2]) && /s$/.test(second)))
          && !DETERMINER_WORDS.has(first))) return 'clause'
  }
  if (DETERMINER_WORDS.has(first)) {
    // "while the scheme helps" / "than a single diagram would" là mệnh
    // đề (chủ ngữ + động từ hữu hạn). Nhưng động từ nằm sau mệnh đề
    // quan hệ rút gọn/liên hệ ("than the materials most subjects need",
    // "than other subjects to promote…", "than one who is punished",
    // "than other workers in a company remains…") thuộc cấu trúc khác:
    // complement vẫn là cụm danh từ, không gán cả slot thành mệnh đề.
    if (verbForm !== 'verb_phrase') return 'noun_phrase'
    const verbAt = words.findIndex((w, i) => i >= 2
      && (AUXILIARY_WORDS.has(w) || w === 'cannot' || isFiniteVerb(w)
        // Động từ nguyên thể chỉ tính khi chủ ngữ số nhiều đứng ngay
        // trước ("languages receive"); danh từ đồng hình ở cuối cụm
        // ("a simple age ban", "public-interest work and…") không phải
        // động từ của mệnh đề.
        || (BASE_VERBS.has(w) && /s$/.test(words[i - 1]))))
    if (verbAt === -1) return 'noun_phrase'
    // "but the support that families can reach is more likely…": động từ
    // hữu hạn thứ hai sau mệnh đề quan hệ là động từ chính của chủ ngữ
    // xác định, nên complement là mệnh đề, không phải cụm danh từ.
    if (words.slice(1, verbAt + 1)
        .some(w => ['who', 'which', 'that'].includes(w))) {
      const finiteCount = words.filter((w, i) => i >= 2
        && (AUXILIARY_WORDS.has(w) || w === 'cannot'
          || isFiniteVerb(w))).length
      if (finiteCount >= 2) return 'clause'
    }
    const beforeVerb = words.slice(1, verbAt)
    if (['to', 'who', 'which', 'that', 'because'].includes(words[verbAt - 1])
        || beforeVerb.some(w => DETERMINER_WORDS.has(w)
          || ['who', 'which', 'that', 'people', 'because', 'since',
            'although', 'when', 'while'].includes(w)
          || PREPOSITION_WORDS.has(w))) return 'noun_phrase'
    return 'clause'
  }
  if (AUXILIARY_WORDS.has(first)) return verbForm || 'verb_phrase'
  // Chủ ngữ danh từ + mệnh đề quan hệ + động từ chính là mệnh đề đầy đủ,
  // không phải cụm động từ dùng chung chủ ngữ: "but support that families
  // can reach when a difficulty arises is more likely…". Chỉ một động từ
  // hữu hạn (của mệnh đề quan hệ: "than support that families receive")
  // thì complement vẫn là cụm danh từ.
  if (verbForm === 'verb_phrase'
      && ['who', 'which', 'that'].includes(second)) {
    const finiteMarkers = words.slice(2).filter((w, i) => {
      const prev = words[i + 1] || ''
      return AUXILIARY_WORDS.has(w) || w === 'cannot' || isFiniteVerb(w)
        || /(s|es)$/.test(w) && ['arise', 'arises'].includes(w)
        || (BASE_VERBS.has(w) && (SUBJECT_PRONOUNS.has(prev)
          || /s$/.test(prev)))
    }).length
    return finiteMarkers >= 2 ? 'clause' : 'noun_phrase'
  }
  if (verbForm === 'verb_phrase' && HOMOGRAPH_NOUNS.has(first)
      && !DETERMINER_WORDS.has(second)) return 'noun_phrase'
  if (verbForm === 'to_infinitive' && HOMOGRAPH_NOUNS.has(first)
      && (!second || ['who', 'which', 'that'].includes(second)
        || PREPOSITION_WORDS.has(second))) return 'noun_phrase'
  if (BASE_VERBS.has(first) || /(ise|ize|ify)$/.test(first)) {
    return verbForm || 'verb_phrase'
  }
  const isAdjective = KNOWN_ADJECTIVES.has(first)
    || (ADJECTIVE_SUFFIX.test(first) && !NOUN_SUFFIX.test(first))
  if (isAdjective) {
    // Tính từ + danh từ theo sau là cụm danh từ ("rather than specialised
    // devices"); tính từ đứng một mình / + giới từ / + enough là cụm tính từ.
    if (second && !PREPOSITION_WORDS.has(second)
        && !ADVERB_WORDS.has(second) && !AUXILIARY_WORDS.has(second)
        && !['and', 'or', 'but', 'than', 'alone', 'when', 'where', 'while',
        'because', 'if'].includes(second)) {
      return 'noun_phrase'
    }
    return 'adjective_phrase'
  }
  if (words.length === 1 && verbForm === 'verb_phrase'
      && !AUXILIARY_WORDS.has(first)) {
    // "not punishment but support", "than prison": một từ trần sau
    // but/than là cụm danh từ, không phải cụm động từ dùng chung chủ ngữ.
    return 'noun_phrase'
  }
  if (second && /s$/.test(second) && !AUXILIARY_WORDS.has(second)) {
    // Từ bổ nghĩa chưa biết + danh từ số nhiều: "but fair rules",
    // "rather than maximum sentences" là cụm danh từ.
    return 'noun_phrase'
  }
  if (NOUN_SUFFIX.test(first) || /s$/.test(first)) return 'noun_phrase'
  return null
}
// Complement trong câu mẫu sau anchor tiếng Anh ngay trước slot. Anchor
// dài nhất (tối đa 3 từ, vd "is linked to") được tìm từ cursor để các slot
// lặp lại cùng anchor (to/than/but…) khớp đúng lần xuất hiện theo thứ tự,
// không lấy lần đầu tiên trong câu như wordsAfter cũ.
function complementAfterAnchor(en, preceding, cursor) {
  const anchorWords = complementTokens(preceding).slice(-3)
  if (!anchorWords.length || !en) return { complement: '', cursor, start: cursor }
  for (let len = anchorWords.length; len >= 1; len--) {
    const anchor = anchorWords.slice(-len).join(' ')
    const re = new RegExp(`\\b${anchor.replace(/ /g, '\\s+')}\\b`, 'gi')
    let m, fallback = null
    while ((m = re.exec(en))) {
      const hit = { complement: en.slice(m.index + m[0].length),
        cursor: m.index + m[0].length, start: m.index }
      if (m.index >= cursor) return hit
      if (!fallback) fallback = hit
    }
    if (fallback) return fallback
  }
  return { complement: '', cursor, start: cursor }
}
function hasFiniteClause(segment) {
  const words = complementTokens(String(segment || '').split(/[;:]/)[0])
  return words.some((w, i) => i > 0 && (AUXILIARY_WORDS.has(w)
    || isFiniteVerb(w)
    || (BASE_VERBS.has(w) && (/s$/.test(words[i - 1])
      || SUBJECT_PRONOUNS.has(words[i - 1])
      || ADVERB_WORDS.has(words[i - 1])))))
}
function slotTypeFor(label, preceding, fullBefore, en, complement = '',
  following = '', complementStart = 0) {
  const lab = String(label || '').trim()
  const low = lab.toLowerCase()
  const prec = String(preceding || '').trim().toLowerCase()
    .replace(/[\s+]+$/, '')
  const precWords = complementTokens(prec)
  const lastWord = precWords[precWords.length - 1] || ''
  const compWords = complementTokens(complement)
  const next = compWords[0] || ''
  // Slot tự khai là chủ thể/chủ ngữ thì là cụm danh từ, kể cả khi đứng
  // sau while/when/but/so ("while [chủ thể] can [động từ]"): động từ
  // hữu hạn nằm ở slot/trường ngoài, không gán cả slot thành mệnh đề.
  if (/^(chủ thể|chủ ngữ)(?=\s|:|\d|$)/.test(low)) return 'noun_phrase'
  if (/^cụm danh từ/.test(low)) return 'noun_phrase'
  // Nhãn tự khai tính từ bổ nghĩa/bổ ngữ là cụm tính từ, kể cả khi slot
  // đứng ở vị trí chủ ngữ của động từ theo sau ("and [tính từ bổ nghĩa]
  // experience", "[tính từ bổ nghĩa] training can help…"): chip không
  // bao giờ ghi cụm danh từ cho nhãn tính từ.
  if (/^tính từ($|\s)/.test(low)) return 'adjective_phrase'
  // Nhãn danh từ bổ nghĩa (token đơn trước đầu cụm nằm ngoài slot,
  // "why [danh từ bổ nghĩa] scraps…") không chip cụm danh từ/chủ ngữ
  // khi khung được suy lại lần hai lúc render (normalizeFrame).
  if (/^danh từ bổ nghĩa/.test(low)) return 'content'
  // Bổ ngữ sau be + therefore ("is therefore [bổ ngữ: ...]") là cụm
  // danh từ/tính từ tuỳ câu, nhãn tự nó đã dạy đúng nên không hiện chip
  // cụm động từ của quy tắc therefore bên dưới.
  if (/^bổ ngữ/.test(low)) return 'content'
  // Nhãn tự khai cụm động từ chính (kể cả sau "therefore largely +")
  // là cụm động từ, không rơi xuống content vì trạng từ chen giữa.
  if (/^cụm động từ/.test(low)) return 'verb_phrase'
  // Nhãn câu hỏi gián tiếp / quan hệ rút gọn do makeFrame suy từ câu mẫu.
  if (/câu hỏi gián tiếp rút gọn/.test(low)) return 'reduced_indirect_question'
  if (/câu hỏi gián tiếp/.test(low)) return 'indirect_question'
  if (/mệnh đề quan hệ rút gọn/.test(low)) return 'relative_to_infinitive'
  if (/^tác nhân\/cụm danh từ/.test(low)) return 'noun_phrase'
  // Slot đứng ngay trước động từ hữu hạn/modal trong pattern là cụm danh
  // từ chủ ngữ của động từ đó, kể cả khi liên từ đứng trước slot
  // ("because [thiết bị số] are faster", "while [tài trợ] can support",
  // "However, [nhóm] are…", "more than [B] do"): không gán cả slot
  // thành mệnh đề đầy đủ S + V. Nhãn tiếng Anh chứa sẵn modal/động từ
  // ("learning … can", "work long shifts") không thuộc trường hợp này.
  // Động từ phải là từ đầu tiên ngay sau slot trong pattern: dấu câu
  // hoặc slot kế tiếp chen giữa ("because [mệnh đề lý do: ba lý do song
  // song]; [view B] can support…") thì động từ thuộc mệnh đề của slot
  // kế tiếp, không phải của slot này — đọc xuyên qua "; [view B]" sẽ
  // lấy "view" làm động từ hữu hạn và hạ mệnh đề lý do thành cụm danh từ.
  const followingTrimmed = String(following || '').trimStart()
  const followingWords = /^[A-Za-z]/.test(followingTrimmed)
    ? complementTokens(followingTrimmed) : []
  const followingWord = followingWords[0] || ''
  // Nhãn [view A]/[view B] là nhãn nội dung: chữ "view" trong nhãn không
  // biến slot thành cụm động từ. Loại thật do ngữ cảnh quyết định —
  // regard/see/help + [view] là cụm danh từ tân ngữ, whether [view A] or
  // [view B] matter / [View B] often matter là cụm danh từ chủ ngữ,
  // whether/that/argue/think + [view] + hết vế là mệnh đề đầy đủ, và chỉ
  // modal + [view A] ("should [view A]") mới là cụm động từ.
  if (/^view [ab]$/i.test(lab)) {
    if (['should', 'can', 'could', 'may', 'might', 'must', 'will',
      'would', 'shall'].includes(lastWord)) return 'verb_phrase'
    if (/^or\s*\[[^\]]+\]\s+[A-Za-z]/.test(followingTrimmed)) {
      return 'noun_phrase'
    }
    const verbAfter = ADVERB_WORDS.has(followingWord)
      || ['often', 'sometimes', 'usually', 'generally', 'typically',
        'frequently', 'rarely', 'always'].includes(followingWord)
      || /ly$/.test(followingWord) ? followingWords[1] || '' : followingWord
    if (verbAfter && (AUXILIARY_WORDS.has(verbAfter)
        || verbAfter === 'cannot' || isFiniteVerb(verbAfter)
        || BASE_VERBS.has(verbAfter)
        || ['matter', 'matters'].includes(verbAfter))) {
      return 'noun_phrase'
    }
    if (followingWord === 'as' || lastWord === 'to'
        || ['regard', 'see', 'help', 'support', 'oppose', 'favour',
          'favor', 'prefer', 'only'].includes(lastWord)
        || precWords.some(w => ['regard', 'see', 'help'].includes(w))) {
      return 'noun_phrase'
    }
    if (['whether', 'that', 'argue', 'think', 'believe', 'feel',
      'consider', 'although', 'while', 'if', 'when', 'because', 'since']
      .includes(lastWord)) return 'clause'
    return 'content'
  }
  // Nhãn tiếng Anh dạng danh từ đồng hình + giới từ đứng sau từ hạn định/
  // tính từ/động từ có tân ngữ là cụm danh từ ("a less common [form of
  // transport]", "less [influence on consumers]", "gives the class
  // [practice in balancing…]"), không phải cụm động từ chỉ vì từ đầu
  // nhãn (form/influence/practice) cũng là động từ. Sau slot chủ ngữ
  // hoặc modal thì vẫn là cụm động từ ("[the parts] [move in sequence]").
  if (/^[A-Za-z][A-Za-z' -]+$/.test(lab)) {
    const labelWords = low.split(/\s+/)
    if (HOMOGRAPH_NOUNS.has(labelWords[0])
        && PREPOSITION_WORDS.has(labelWords[1] || '')
        && !labelWords.some(w => AUXILIARY_WORDS.has(w))
        && lastWord && !['should', 'can', 'could', 'may', 'might',
          'must', 'will', 'would', 'shall', 'then', 'who', 'which',
          'that'].includes(lastWord)
        && !prec.endsWith(']')) return 'noun_phrase'
  }
  // Slot phối hợp thứ hai dùng chung to/modal với slot trước
  // ("to [prevent and solve crimes]" là một slot VP phối hợp;
  // "to [động từ nguyên thể] and [động từ nguyên thể]",
  // "can [confirm parts] or [rule out a suspect]"): slot sau and/or
  // là cụm động từ trần dưới cùng to/modal đó, không phải cụm danh từ
  // chủ ngữ của từ theo sau và không rơi xuống content. To giới từ
  // ("contribute to [hệ quả 1] and [hệ quả 2]") thì complement là cụm
  // danh từ nên không thuộc trường hợp này.
  if (['and', 'or'].includes(lastWord)) {
    const governing = String(fullBefore || '').trim().toLowerCase()
      .match(/\b(to|should|can|could|may|might|must|will|would|shall|cannot)\s*\[[^\]]+\]\s*(?:and|or)$/)
    if (governing) {
      const labelFirst = low.split(/\s+/)[0] || ''
      if (governing[1] !== 'to') {
        if (!SUBJECT_PRONOUNS.has(next) && !DETERMINER_WORDS.has(next)) {
          return 'verb_phrase'
        }
      } else if (BASE_VERBS.has(next) || BASE_VERBS.has(labelFirst)
          || /nguyên thể/.test(low)) {
        return 'verb_phrase'
      }
    }
  }
  const subjectPosition = !prec || /[,;:]$/.test(prec)
    || ['because', 'while', 'although', 'if', 'when', 'whereas', 'unless',
      'so', 'but', 'yet', 'that', 'however', 'admittedly', 'nevertheless',
      'moreover', 'furthermore', 'than', 'since', 'as', 'once', 'where',
      'provided', 'importantly', 'overall', 'finally', 'instead',
      'meanwhile', 'and', 'or', 'therefore', 'thus', 'consequently']
      .includes(lastWord)
    || /(even though|even if|so that|more importantly)$/.test(prec)
  // Động từ hữu hạn ngay sau slot chủ ngữ không chỉ là động từ trong
  // lexicon: "because [mở rộng] destroys…", "while [cơ chế] means…",
  // "so [tăng sản lượng] claims…", "Because [vấn đề] cross…" — destroys/
  // means/claims/cross ngoài BASE_VERBS nên slot chủ ngữ từng bị gán
  // mệnh đề đầy đủ. Ở vị trí chủ ngữ (sau liên từ/đầu câu), từ -s/-es
  // hoặc động từ nguyên thể số nhiều ngay sau slot (có thể qua một trạng
  // từ: "[chủ ngữ] often matter") là động từ của slot đó.
  const verbWord = (ADVERB_WORDS.has(followingWord)
    || ['often', 'sometimes', 'usually', 'generally', 'typically',
      'frequently', 'rarely', 'always'].includes(followingWord)
    || /ly$/.test(followingWord)) && followingWords[1]
    ? followingWords[1] : followingWord
  const finiteNext = AUXILIARY_WORDS.has(verbWord)
    || verbWord === 'cannot' || isFiniteVerb(verbWord)
    || BASE_VERBS.has(verbWord)
    || (subjectPosition && verbWord.length > 2
      && (/(s|es)$/.test(verbWord)
        && !['this', 'its', 'always', 'perhaps', 'sometimes']
          .includes(verbWord)
        || ['cross', 'mean', 'destroy', 'claim', 'arise', 'aim',
          'threaten', 'dominate', 'expand', 'go', 'come', 'become',
          'harm', 'force', 'matter', 'stall', 'encourage']
          .includes(verbWord)))
  const labelHasVerb = /^[A-Za-z][A-Za-z' -]+$/.test(lab)
    && low.split(/\s+/).some(w => AUXILIARY_WORDS.has(w) || w === 'cannot')
  if (finiteNext && subjectPosition && !labelHasVerb
      // Động từ phải đứng trực tiếp sau slot trong pattern, không phải
      // anchor của segment tiếp theo ("because [lý do] + change which…"
      // slot lý do vẫn là mệnh đề, change thuộc segment sau). Nhãn tự
      // khai cụm V-ing làm chủ ngữ thì giữ loại V-ing, không hạ thành
      // cụm danh từ chủ ngữ.
      && !String(following || '').trimStart().startsWith('+')
      && !/v-ing/.test(low)
      // Slot cuối của chủ ngữ phối hợp ("[lý do 1] and [lý do 2] make…")
      // là cụm danh từ dù nhãn là lý do; nhãn vế vẫn giữ loại mệnh đề.
      && (!/^(vế|lý do|hệ quả|nhượng bộ)/.test(low)
        || (['and', 'or'].includes(lastWord)
          && /\[[^\]]+\]\s+(?:and|or)$/
            .test(String(fullBefore || '').trim())
          && !/^vế/.test(low)))) {
    return 'noun_phrase'
  }
  // Chủ ngữ phối hợp: "because [cơ chế 1] and [cơ chế 2] harm…",
  // "[Áp lực 1], [áp lực 2] and [áp lực 3] leave…" — slot đầu/giữa là
  // cụm danh từ chủ ngữ dùng chung động từ hữu hạn sau slot cuối, không
  // phải mệnh đề đầy đủ chỉ vì đứng sau because/although. Động từ phải
  // đứng ngay sau slot phối hợp cuối (qua một trạng từ được); nhãn tự
  // khai mệnh đề/vế và nhãn [A]/[B] (mệnh đề wh- làm chủ ngữ) giữ nguyên.
  // "because [lý do 1] and [lý do 2]." không có động từ sau slot cuối
  // nên không thuộc trường hợp này (hai mệnh đề/vế lý do).
  const coordVerb = followingTrimmed.match(
    /^(?:,\s*\[[^\]]+\]\s*)*and\s*\[[^\]]+\]\s+(?:often\s+|also\s+|still\s+)?([A-Za-z][A-Za-z'-]*)/i)
  if (coordVerb && subjectPosition && !labelHasVerb
      && !/^(mệnh đề|vế)\b/.test(low) && !/^[AB]$/.test(lab)
      && !/v-ing/.test(low)
      // Chủ ngữ gerund phối hợp ("Coordinating…, reducing… and
      // supporting… can…") không gán chip cụm danh từ.
      && !(next.endsWith('ing') && next.length > 4)
      && !((complementTokens(en)[0] || '').endsWith('ing')
        && !/[A-Za-z]/.test(String(fullBefore || '')
          .replace(/\[[^\]]*\]/g, '').replace(/\b(and|or)\b/gi, '')))) {
    const v = coordVerb[1].toLowerCase()
    if (AUXILIARY_WORDS.has(v) || v === 'cannot' || isFiniteVerb(v)
        || BASE_VERBS.has(v)
        || ['harm', 'force', 'matter', 'stall', 'encourage', 'lead',
          'leave', 'give', 'make', 'get', 'protect'].includes(v)) {
      return 'noun_phrase'
    }
  }
  // Cụm cố định đứng ngay trước slot ép loại ngữ pháp.
  if (/(^|\s)v-ing$/.test(prec)) return 'verb_ing'
  if (/(because of|instead of|in spite of)( both)?$/.test(prec)) {
    if (!next) return 'noun_phrase'
    // "instead of simply wearing..." trạng từ + V-ing vẫn là gerund.
    if (next.endsWith('ing')
        || ((ADVERB_WORDS.has(next) || /ly$/.test(next))
          && (compWords[1] || '').endsWith('ing'))) return 'verb_ing'
    return 'noun_phrase'
  }
  if (lastWord === 'without') {
    if (!next) return 'content'
    return classifyComplement(complement, 'verb_ing') || 'noun_phrase'
  }
  if (/\brather than\b/.test(prec)) {
    // rather than + NP / PP / V-ing / tính từ / trạng ngữ / bare infinitive:
    // phân loại theo complement thật, không mặc định bare infinitive cho
    // danh từ không mạo từ ("rather than homework") hay PP ("rather than
    // in classrooms"). Trạng từ/to/động từ/tính từ chen giữa rather than
    // và slot không làm mất loại thật: "rather than merely [covering…]"
    // là V-ing, "rather than simply to [inform…]" là cụm động từ trần
    // sau to (to nằm ngoài slot), "rather than justify [removing…]" là
    // V-ing tân ngữ của justify, "rather than abstract [advice]" là
    // cụm danh từ, "rather than to [the community's rhythms]" vẫn là NP.
    if (!next) return 'content'
    if (/rather than\s+(?:simply\s+|merely\s+|just\s+)?to$/.test(prec)) {
      const classified = classifyComplement(complement, 'to_infinitive')
      return classified === 'to_infinitive' ? 'verb_phrase'
        : classified || 'content'
    }
    return classifyComplement(complement, 'bare_infinitive') || 'noun_phrase'
  }
  if (lastWord === 'while' || lastWord === 'before') {
    // while/before + mệnh đề đầy đủ, nhưng + V-ing / tính từ / PP là
    // dạng rút gọn ("while protecting time", "before having a child");
    // before + cụm danh từ là mốc thời gian ("before a crisis").
    // Nhãn tự khai "mệnh đề" + complement có chủ ngữ/động từ hữu hạn
    // là mệnh đề, kể cả khi động từ ngoài lexicon ("while shoppers
    // arrive…", "while the worker looks…", "before they are allowed…").
    if (!next) return 'clause'
    const classified = classifyComplement(complement, 'verb_phrase')
    if (['verb_ing', 'adjective_phrase', 'prepositional_phrase',
      'adverbial'].includes(classified)) return classified
    if (hasFiniteClause(complement) || SUBJECT_PRONOUNS.has(next)
        || /mệnh đề/.test(low)) return 'clause'
    return classified || (lastWord === 'before' ? 'noun_phrase' : 'clause')
  }
  if (lastWord === 'but') {
    // but + mệnh đề, nhưng "not X but Y" (NP/PP/tính từ), "but also +
    // cụm động từ dùng chung chủ ngữ", "but + V-ing" không phải mệnh đề.
    // Chủ ngữ dài + động từ hữu hạn/modal là mệnh đề ("but vocational
    // education … can lead…", "but improvements … have given…"), trừ
    // phối hợp NP trong chủ ngữ chưa có động từ ("a country with
    // modest incomes but free schooling and local clinics can…").
    if (!next) return 'clause'
    const classified = classifyComplement(complement, 'verb_phrase')
    if (classified === 'noun_phrase' && hasFiniteClause(complement)) {
      const segment = complementTokens(String(complement).split(/[;:]/)[0])
      const verbAt = segment.findIndex((w, i) => i > 0
        && (AUXILIARY_WORDS.has(w) || isFiniteVerb(w)
          || BASE_VERBS.has(w)))
      const beforeBut = String(en || '').slice(0, complementStart)
      const clauseBefore = /,\s*$/.test(beforeBut.trimEnd().slice(-2))
        || hasFiniteClause(beforeBut.split(/[;.]/).pop())
        || /\b(can|could|may|might|must|should|will|would|is|are|was|were|has|have|had)\b/i
          .test(beforeBut)
      if (verbAt > 0 && (!segment.slice(0, verbAt).includes('and')
          || clauseBefore)) return 'clause'
    }
    return classified || 'clause'
  }
  if (['think', 'believe', 'feel', 'argue', 'consider'].includes(lastWord)
      && !prec.endsWith('argue that')) {
    // think/believe + mệnh đề quan điểm (that bị lược: "Some people
    // think [quan điểm A]"), trừ khi slot là chủ ngữ của động từ ngay
    // sau trong formula ("I believe [chủ thể] should…", "I believe
    // [xu hướng] is…") thì slot là cụm danh từ chủ ngữ. followingWord ở
    // trên chỉ lấy từ ngay sau slot, không đọc xuyên slot kế tiếp.
    if (AUXILIARY_WORDS.has(followingWord)
        || ['should', 'can', 'could', 'may', 'might', 'must', 'will',
          'would', 'shall', 'remain', 'remains', 'matter', 'matters',
          'is', 'are'].includes(followingWord)) return 'noun_phrase'
    return 'clause'
  }
  if (lastWord === 'however') {
    // however + mệnh đề đối lập; "however severe," là tính từ nhượng bộ.
    if (next && (KNOWN_ADJECTIVES.has(next)
        || ADJECTIVE_SUFFIX.test(next))
        && /^\s*[a-z-]+\s*,/i.test(String(complement || ''))) {
      return 'adjective_phrase'
    }
    return 'clause'
  }
  if (['because', 'since', 'although', 'if', 'when', 'whereas',
    'unless', 'so', 'yet'].includes(lastWord)
      || /(even though|even if|so that)$/.test(prec)) return 'clause'
  if (['and', 'or'].includes(lastWord)) {
    // "because of both [A] and [B]" / "by [A] and by [B]": vế sau vẫn là cụm.
    if (/(because of|instead of|in spite of|by|for|with)\s+(?:both\s+)?\[[^\]]+\]\s*(?:\+|,)?\s*(and|or)$/
        .test(String(fullBefore || '').trim().toLowerCase())) return 'noun_phrase'
    if (/mệnh đề|^vế\b/.test(low)) return 'clause'
    return 'content'
  }
  // therefore/modal đứng ngay trước slot: slot là cụm động từ của mệnh đề
  // chính (chủ ngữ + modal nằm ở khối trước), không phải mệnh đề/cụm danh từ.
  if (lastWord === 'therefore'
      || ['should', 'can', 'could', 'may', 'might', 'must', 'will', 'would',
        'shall'].includes(lastWord)) return 'verb_phrase'
  if (prec.endsWith('such as')) {
    return next.endsWith('ing') ? 'verb_ing' : 'noun_phrase'
  }
  if (lastWord === 'than') {
    // than + NP / PP ("than in previous generations") / mệnh đề ("than it
    // was") / V-ing / trạng ngữ ("than ever before"): không mặc định NP.
    // "more than 20 million inhabitants" là lượng từ + cụm danh từ, và
    // "than one/those/someone who…" là cụm danh từ + mệnh đề quan hệ:
    // cả hai không phải mệnh đề so sánh đầy đủ.
    if (/^\s*\d/.test(String(complement || ''))) return 'noun_phrase'
    if (/^\s*(one|those|someone|anyone|everyone)\s+(who|which|that)\b/i
        .test(String(complement || ''))) return 'noun_phrase'
    if (!next) return 'content'
    if (/(ed|en)$/.test(next) && !KNOWN_ADJECTIVES.has(next)
        && (compWords.length === 1 || PREPOSITION_WORDS.has(compWords[1]))) {
      return 'adverbial'
    }
    return classifyComplement(complement, 'verb_phrase') || 'noun_phrase'
  }
  if (lastWord === 'to') {
    // Phân biệt to-infinitive ("learn to solve", "way to end poverty") với
    // giới từ to ("linked to addiction", "access to information",
    // "contribute to reducing"): anchor trước to + complement thật quyết
    // định, không chỉ nhãn nội dung chứa "mục đích/hành động". Chip mô
    // tả nội dung trong ngoặc: to đã nằm ngoài ngoặc ("to [attend
    // university]", "to [prevent and solve crimes]") nên slot là cụm
    // động từ trần (kể cả VP phối hợp), không phải "to + động từ" —
    // chip đó chỉ đúng khi chính nhãn slot chứa to ("[to reduce…]").
    const anchor = precWords.slice(-4, -1)
      .find(w => PREPOSITIONAL_TO_ANCHORS.has(w)) || ''
    if (anchor) {
      return next.endsWith('ing') ? 'verb_ing' : 'noun_phrase'
    }
    if (/mục đích|hành động|động từ/.test(low)) return 'verb_phrase'
    if (!next) return 'content'
    const classified = classifyComplement(complement, 'to_infinitive')
    if (classified) {
      return classified === 'to_infinitive' ? 'verb_phrase' : classified
    }
    // Danh từ trần không mạo từ sau to giới từ ("to evidence", "to people")
    // và động từ đồng hình chưa rõ: không hiện chip sai.
    return 'content'
  }
  if (PREPOSITION_WORDS.has(lastWord)) {
    // Giới từ đã có trong pattern (kể cả At): slot là tân ngữ của giới từ
    // đó. Nhãn "cụm giới từ…" ở vị trí này sẽ thành giới từ kép nên đổi
    // nhãn ở makeFrame; loại đúng là cụm danh từ, hoặc cụm V-ing khi
    // complement thật là gerund ("disagree with punishing...",
    // "by removing...") chứ không phải danh từ -ing ("with housing").
    if (next.endsWith('ing') && next.length > 4) {
      // Danh từ/tính từ -ing bổ nghĩa cho danh từ đầu ("in training
      // facilities", "for developing countries", "with growing urban
      // populations", "through packaging that...") là cụm danh từ,
      // không phải gerund tân ngữ của giới từ.
      const second = compWords[1] || '', third = compWords[2] || ''
      const nounIng = ['funding', 'housing', 'training', 'learning',
        'teaching', 'spending', 'advertising', 'recycling', 'building',
        'packaging', 'staffing', 'shopping', 'cooking']
      const adjIng = ['developing', 'growing', 'demanding', 'polluting',
        'existing', 'remaining', 'following']
      if (['who', 'which', 'that'].includes(second)) return 'noun_phrase'
      if ((nounIng.includes(next) || adjIng.includes(next))
          && second && (/s$/.test(second)
            || PREPOSITION_WORDS.has(second))) return 'noun_phrase'
      if (adjIng.includes(next) && /s$/.test(third)) return 'noun_phrase'
      return classifyComplement(complement, 'verb_ing') || 'noun_phrase'
    }
    return 'noun_phrase'
  }
  // Nhãn tự khai loại ngữ pháp.
  if (/mệnh đề|clause/i.test(lab)) return 'clause'
  if (/^cụm giới từ/i.test(lab)) return 'prepositional_phrase'
  if (/^cụm danh từ/i.test(lab)) return 'noun_phrase'
  if (/^cụm tính từ|tính từ/i.test(lab)) return 'adjective_phrase'
  if (/trạng ngữ/i.test(lab)) return 'adverbial'
  if (/v-ing/i.test(lab)) return 'verb_ing'
  if (/^to\b|to \+/i.test(lab)) return 'to_infinitive'
  if (/nguyên mẫu/i.test(lab)) return 'bare_infinitive'
  // Nhãn tiếng Anh dạng cụm/mệnh đề động từ (vd "could create alone",
  // "demand can grow", "open a new branch") không phải cụm danh từ.
  if (/^[A-Za-z][A-Za-z' -]+$/.test(lab) && lab.split(/\s+/).length >= 2) {
    const words = low.split(/\s+/)
    if (AUXILIARY_WORDS.has(words[0])) return 'verb_phrase'
    if (words.some(w => AUXILIARY_WORDS.has(w))) return 'clause'
    if (BASE_VERBS.has(words[0])) return 'verb_phrase'
  }
  return 'content'
}
// Khung ghi "+ which/who [mệnh đề quan hệ]" cho mọi cấu trúc wh- trong
// câu mẫu, kể cả câu hỏi gián tiếp ("deciding who enrols", "change
// which qualities they value"), giới từ + which ("period in which",
// "base from which to rebuild") và lượng từ + of which ("many of
// which"). Đối chiếu từng cấu trúc wh- thật trong câu mẫu và sửa
// anchor/nhãn hiển thị: câu hỏi gián tiếp không phải mệnh đề quan hệ,
// giới từ trước which không được bỏ, which/whom + to V là dạng rút gọn.
const GOVERNING_WH_VERBS = 'decide|decides|deciding|consider|considering|change|changes|affect|affects|determine|determines|determining|show|shows|showing|check|checks|checking|ask|asks|asking|tell|tells|telling|reveal|reveals|revealing|understand|understands|understanding|explain|explains|explaining|choose|chooses|choosing|know|knows|knowing|express|expressing|identify|identifies|identifying|suggest|suggests|suggesting|see|seeing|learn|learns|judge|judging|assess|assessing|remember|remembering|wonder|wondering|recognise|recognize|recognising|recognizing|debate|discuss|discussing|mistaken|distort|distorts|distorting'
function whConstructions(en) {
  const out = []
  const re = /\b(who|which|whom|where|when|what|how|whether|why)\b/gi
  let m, governingSentence = -1
  const sentenceAt = pos => (en.slice(0, pos).match(/[.!?]\s/g) || []).length
  while ((m = re.exec(en))) {
    const wh = m[1].toLowerCase()
    const before = en.slice(0, m.index)
    const prevWords = complementTokens(before).slice(-4)
    const prev = prevWords[prevWords.length - 1] || ''
    const prev2 = prevWords[prevWords.length - 2] || ''
    const after = en.slice(m.index + m[0].length)
    const afterWords = complementTokens(after).slice(0, 5)
    const toAt = afterWords.indexOf('to')
    // Rút gọn thật: which/whom + to V hoặc which + danh từ + to V.
    // which + danh từ + động từ + to ("which brands come to mind",
    // "which companies use to advertise") là mệnh đề đầy đủ.
    const reduced = toAt >= 0 && toAt <= 1
      && afterWords.slice(0, toAt).every(w => !AUXILIARY_WORDS.has(w)
        && !isFiniteVerb(w)
        && !['respond', 'reflect', 'come', 'arise', 'matter', 'depend',
          'remain', 'deserve', 'live', 'lose', 'cross', 'mean'].includes(w))
      && !!afterWords[toAt + 1]
      && (BASE_VERBS.has(afterWords[toAt + 1])
        || ['be', 'have', 'do', 'test', 'take', 'use', 'seek', 'yield',
          'employ', 'work', 'stop', 'concentrate', 'ask', 'contact']
          .includes(afterWords[toAt + 1])
        // Động từ ngoài lexicon ("in which to rebuild") vẫn là rút gọn;
        // tính từ/danh từ sau to giới từ ("responses to social
        // problems") thì không.
        || !/(s|al|ic|ical|ous|ive|ary|ory|ful|less|able|ible|ant|ent|ed|tion|sion|ness|ment|ity|ance|ence)$/
          .test(afterWords[toAt + 1]))
    let kind = 'plain', anchor = wh
    // which/what + danh từ + chủ ngữ đại từ là từ hạn định trong câu hỏi
    // gián tiếp ("about which activities they…", "under what terms",
    // "depends on which option they choose"), không phải đại từ quan hệ.
    const determinerNoun = ['which', 'what'].includes(wh)
      && afterWords[0] && !AUXILIARY_WORDS.has(afterWords[0])
      && !PREPOSITION_WORDS.has(afterWords[0]) && afterWords[0] !== 'to'
      && !DETERMINER_WORDS.has(afterWords[0])
      && !SUBJECT_PRONOUNS.has(afterWords[0])
      && (afterWords.length === 1
        || (/s$/.test(afterWords[0])
          && (PREPOSITION_WORDS.has(afterWords[1] || '')
            || afterWords[1] === 'to'))
        || SUBJECT_PRONOUNS.has(afterWords[1] || '')
        || isFiniteVerb(afterWords[1] || '')
        || BASE_VERBS.has(afterWords[1] || '')
        || ['reflect', 'respond', 'arise', 'aim', 'threaten', 'dominate',
          'expand', 'cross', 'mean', 'destroy', 'claim', 'live', 'lose',
          'matter', 'depend', 'remain', 'deserve'].includes(afterWords[1]))
    if (['where', 'when', 'why', 'how', 'what'].includes(wh)
        && ['is', 'are', 'was', 'were', 'be', 'been'].includes(prev)) {
      // Bổ ngữ của be trong mệnh đề which/that ("which is where larger
      // savings can arise"), không phải mệnh đề bối cảnh ngang hàng.
      kind = 'complement'
      anchor = prev2 === 'which' ? `which is ${wh}` : `${prev} ${wh}`
    } else if (wh === 'which' && prev === 'of'
        && ['many', 'none', 'all', 'both', 'some', 'most', 'few',
          'several', 'each', 'neither', 'either'].includes(prev2)) {
      kind = 'quant'; anchor = `${prev2} of which`
    } else if (wh === 'which' && ['in', 'from', 'on', 'at', 'for', 'with',
      'through', 'under', 'against', 'between'].includes(prev)
        && !(determinerNoun
          && SUBJECT_PRONOUNS.has(afterWords[1] || ''))) {
      kind = 'prep'; anchor = `${prev} which`
    } else if (['about', 'over', 'regarding', 'concerning', 'of', 'on',
      'for', 'with', 'into', 'under'].includes(prev)
        && (['who', 'what', 'how', 'whether', 'why'].includes(wh)
          || (wh === 'where' && prev === 'about')
          || (['which', 'what'].includes(wh) && determinerNoun))) {
      // Giới từ + wh- là tân ngữ của giới từ: câu hỏi gián tiếp, không
      // phải mệnh đề quan hệ ("evidence about who had…", "choices about
      // which activities they…", "accounts of who was present",
      // "dissatisfied with who they are", "choice about where to work").
      // Riêng "of which + động từ" (phần của tổng thể) giữ quan hệ.
      if (!(wh === 'which' && prev === 'of'
          && (AUXILIARY_WORDS.has(afterWords[0])
            || isFiniteVerb(afterWords[0] || '')))) {
        kind = 'indirect'; anchor = `${prev} ${wh}`
        governingSentence = sentenceAt(m.index)
      }
    }
    if (kind === 'plain') {
      const direct = before.match(new RegExp(
        `\\b(${GOVERNING_WH_VERBS})(\\s+(?:others|people|readers?|a reader|them|us|you|newcomers|students?|in advance))?\\s*$`, 'i'))
      // "affects people who…" là mệnh đề quan hệ bổ nghĩa cho people,
      // không phải câu hỏi gián tiếp sau affects.
      const relativeObject = direct && /\bpeople\s*$/i.test(before)
        && wh === 'who'
        && /^(affect|affects|influence|shape|help)$/i.test(direct[1])
      if (direct && !relativeObject) {
        kind = 'indirect'; anchor = `${direct[0].trim().toLowerCase()} ${wh}`
        governingSentence = sentenceAt(m.index)
      } else if (governingSentence === sentenceAt(m.index)
          && (['and', 'or'].includes(prev)
            || (['and', 'or'].includes(prev2)
              && PREPOSITION_WORDS.has(prev))
            || /,\s*$/.test(before))) {
        // Câu hỏi gián tiếp phối hợp: "show who…, how… and which…",
        // "decide which… and which…", "about who… and whether…",
        // "showing who… and under what terms".
        kind = 'indirect'
        anchor = PREPOSITION_WORDS.has(prev) && prev !== 'and'
          && prev !== 'or' ? `${prev} ${wh}` : wh
      }
    }
    // "where appropriate" là mệnh đề bối cảnh rút gọn và "show [evidence]
    // when applying…" là mệnh đề thời gian, không phải câu hỏi gián tiếp
    // phối hợp/sau động từ chi phối.
    if (kind === 'indirect' && wh === 'where'
        && ['appropriate', 'possible', 'necessary', 'relevant']
          .includes(afterWords[0])) kind = 'plain'
    if (kind === 'indirect' && wh === 'when'
        && /ing$/.test(afterWords[0] || '')
        && /\b(show|shows|showing)\s*$/i.test(before)) kind = 'plain'
    if (kind === 'indirect') governingSentence = sentenceAt(m.index)
    out.push({
      wh, kind, anchor, reduced, pos: m.index, determinerNoun,
      prev, prev2,
      coordinator: ['and', 'or'].includes(prev) ? prev
        : ['and', 'or'].includes(prev2) ? prev2 : 'and',
      coordinated: ['and', 'or'].includes(prev)
        || (['and', 'or'].includes(prev2) && PREPOSITION_WORDS.has(prev)),
      nounBeforeTo: reduced ? toAt : 0,
    })
  }
  return out
}
function fixWhSegments(display, en) {
  if (!en) return display
  // Segment rút gọn đã bị ghi cứng vào dữ liệu nhưng câu mẫu không có
  // wh + (danh từ) + to V ("determine which brands come to mind" bị
  // ghi "determine which + danh từ + to V [rút gọn]"): hạ xuống câu
  // hỏi gián tiếp đầy đủ. "decide when and where to seek" gộp một
  // segment when/where + to V.
  if (/\bwhen and where to \w+/i.test(en)) {
    display = display.replace(
      /\+\s*decide when\s*(?:\+ danh từ)?\s*\+ to V \[câu hỏi gián tiếp rút gọn\]\s*\+\s*where\s*\+ to V \[câu hỏi gián tiếp rút gọn\]/,
      '+ decide when/where + to V [câu hỏi gián tiếp rút gọn]')
  }
  display = display.replace(
    /\+\s*([^+[\]]*?\b(who|which|whom|when|where))\s*(?:\+ danh từ)?\s*\+ to V \[câu hỏi gián tiếp rút gọn\]/g,
    (m, anchor, wh) => new RegExp(
      `\\b${wh}\\s+(?:\\w+\\s+)?to\\s+\\w+`, 'i').test(en)
      ? m : `+ ${anchor.trim()} [câu hỏi gián tiếp]`)
  // "which is where…" là một mệnh đề quan hệ với bổ ngữ where, không
  // phải which quan hệ + where bối cảnh ngang hàng: gộp hai segment.
  display = display.replace(
    /\s*\+\s*which\s*\[[^\]]+\]\s*\+\s*(where|when)\s*\[[^\]]+\]/g,
    (m, wh) => new RegExp(`\\bwhich is ${wh}\\b`, 'i').test(en)
      ? ` + which is ${wh} [mệnh đề quan hệ, bổ ngữ là mệnh đề ${wh}]`
      : m)
  // Segment wh- có thể đã bị ghi cứng anchor/nhãn sai vào dữ liệu
  // ("learning where [câu hỏi gián tiếp]", "under which + danh từ [câu
  // hỏi gián tiếp]", "on which + to V [câu hỏi gián tiếp rút gọn]"):
  // nhận cả dạng anchor + wh- (+ danh từ) (+ to V) để đối chiếu lại
  // với cấu trúc thật trong câu mẫu và sửa nhãn tại renderer.
  const constructions = whConstructions(en)
  // Khung ghi slot nội dung ngay sau giới từ/động từ chi phối, nuốt mất
  // cấu trúc wh- thật ("evidence about [thẩm quyền…]" = about who… and
  // whether…, "depends on [số giờ…]" = on how… and which…, "decide
  // [tiếp cận]" = decide who…, "showing [người…]" = showing who… and
  // under what terms): khôi phục anchor wh- + nhãn câu hỏi gián tiếp,
  // giữ nhãn nội dung trong ngoặc. Giới từ phải khớp từ đứng trước nó
  // trong câu mẫu (evidence/idea/accounts/depends… about/of/on) để
  // không biến "instead of [lựa chọn]" thành câu hỏi gián tiếp.
  // Slot chỉ là mảnh bổ nghĩa/trạng ngữ/động từ bên trong mệnh đề
  // wh- ("why [danh từ bổ nghĩa] scraps and … belong", "whether
  // [danh từ bổ nghĩa] classes … should…", "how [trạng ngữ] they
  // watch") không phải cả câu hỏi gián tiếp: không gắn nhãn gián
  // tiếp lên mảnh đó khi khung được suy lại lúc render.
  const fragmentLabel = label =>
    /^(danh từ bổ nghĩa|tính từ bổ nghĩa|tính từ bổ ngữ|trạng ngữ|cụm động từ chính|sở hữu cách bổ nghĩa|từ chỉ số lượng bổ nghĩa|từ chỉ lượng bổ nghĩa)/i
      .test(String(label || ''))
  const indirectLabel = (c, label) => {
    const clean = String(label || '').replace(/^mệnh đề\s+/i, '').trim()
    return `câu hỏi gián tiếp${c.reduced ? ' rút gọn' : ''}`
      + (clean && !/^(how|what|who|which|when|where|why)(\/(how|what|who|which|when|where|why))?$/.test(clean)
        ? `: ${clean}` : '')
  }
  for (const c of constructions) {
    if (c.kind !== 'indirect' || c.coordinated) continue
    const anchorWords = c.anchor.split(' ')
    const prefix = anchorWords.slice(0, -1).join(' ')
    if (!prefix) continue
    const noun = c.determinerNoun && !c.reduced ? ' + danh từ'
      : c.reduced && c.nounBeforeTo ? ' + danh từ' : ''
    const toV = c.reduced ? ' + to V' : ''
    const isPrep = PREPOSITION_WORDS.has(anchorWords[0])
    const beforeWord = isPrep ? c.prev2 : ''
    const slotRe = new RegExp(
      `\\b(${beforeWord ? `${beforeWord}\\s+` : ''}${prefix.replace(/ /g, '\\s+')})\\s+\\[([^\\]]+)\\]`, 'i')
    if (slotRe.test(display)) {
      display = display.replace(slotRe, (m, head, label) =>
        /câu hỏi gián tiếp|mệnh đề quan hệ/.test(label) || fragmentLabel(label) ? m
          : `${head} ${c.wh}${noun}${toV} [${indirectLabel(c, label)}]`)
      continue
    }
    // Anchor wh- đã có trong khung nhưng nhãn là nội dung trơn
    // ("explain why [khác biệt]"): gắn nhãn câu hỏi gián tiếp.
    const anchorSlotRe = new RegExp(
      `\\b(${c.anchor.replace(/ /g, '\\s+')})\\s+\\[([^\\]]+)\\]`, 'i')
    if (anchorSlotRe.test(display)) {
      display = display.replace(anchorSlotRe, (m, head, label) =>
        /câu hỏi gián tiếp|mệnh đề quan hệ/.test(label) || fragmentLabel(label) ? m
          : `${head}${noun}${toV} [${indirectLabel(c, label)}]`)
    }
  }
  // Slot nội dung phối hợp ("measures of how… and [tiêu chí 2]" = and
  // what…): đổi slot sau and/or thành segment wh- phối hợp tương ứng.
  if (/\[câu hỏi gián tiếp/.test(display)) {
    for (const c of constructions) {
      if (c.kind !== 'indirect' || !c.coordinated) continue
      const noun = c.determinerNoun && !c.reduced ? ' + danh từ' : ''
      const coordSlotRe = new RegExp(
        `\\b(${c.coordinator})\\s+\\[([^\\]]+)\\]`, 'i')
      if (coordSlotRe.test(display)
          && !new RegExp(`\\b${c.wh}\\b`).test(
            display.replace(/— cụm then chốt:.*$/, '')
              .replace(/\[[^\]]*\]/g, ' '))) {
        display = display.replace(coordSlotRe, (m, coord, label) =>
          /câu hỏi gián tiếp|mệnh đề quan hệ/.test(label) || fragmentLabel(label) ? m
            : `${coord} ${c.anchor}${noun} [${indirectLabel(c, label)}]`)
      }
    }
  }
  const segmentRe = /(\s*\+\s*)((?:[A-Za-z][A-Za-z' -]*?\s+)?(who|which|whom|where|when))(\s*\+\s*danh từ)?(\s*\+\s*to V)?\s*\[([^\]]+)\]/g
  const segments = [...display.matchAll(segmentRe)].map(m => ({
    start: m.index, end: m.index + m[0].length, wh: m[3].toLowerCase(),
    label: m[6], text: m[0],
  }))
  if (!en) return display
  const defaultLabel = wh => wh === 'where' ? 'mệnh đề bối cảnh'
    : wh === 'when' ? 'mệnh đề thời gian/điều kiện'
    : 'mệnh đề quan hệ bổ nghĩa'
  const segmentText = (c, original, originalLabel = '') => {
    if (c.kind === 'plain') {
      // Nhãn gián tiếp ghi cứng nhưng cấu trúc thật là quan hệ/bối cảnh/
      // thời gian thường: hạ nhãn xuống loại thật, không giữ chip sai.
      if (/câu hỏi gián tiếp/.test(originalLabel)) {
        return ` + ${c.wh} [${defaultLabel(c.wh)}]`
      }
      return original || ` + ${c.wh} [${defaultLabel(c.wh)}]`
    }
    if (c.kind === 'prep' || c.kind === 'quant') {
      return c.reduced
        ? ` + ${c.anchor} to V [mệnh đề quan hệ rút gọn]`
        : ` + ${c.anchor} [mệnh đề quan hệ bổ nghĩa]`
    }
    if (c.kind === 'complement') {
      return c.anchor.startsWith('which is')
        ? ` + ${c.anchor} [mệnh đề quan hệ, bổ ngữ là mệnh đề ${c.wh}]`
        : ` + ${c.anchor} [bổ ngữ mệnh đề ${c.wh}]`
    }
    // Segment đã đúng anchor + nhãn gián tiếp (kèm nội dung) thì giữ
    // nguyên, không đánh mất nhãn nội dung khi chạy lại.
    if (/câu hỏi gián tiếp/.test(originalLabel) && original
        && original.toLowerCase().includes(c.anchor)) return original
    if (c.reduced) {
      const noun = c.nounBeforeTo ? ' + danh từ' : ''
      return ` + ${c.anchor}${noun} + to V [câu hỏi gián tiếp rút gọn]`
    }
    const noun = c.determinerNoun ? ' + danh từ' : ''
    return ` + ${c.anchor}${noun} [câu hỏi gián tiếp]`
  }
  const replacements = new Map()
  for (const wh of [...new Set(segments.map(s => s.wh))]) {
    const segs = segments.filter(s => s.wh === wh)
    const cons = constructions.filter(c => c.wh === wh)
    if (!cons.length) continue
    // Không bỏ qua khung đã biến đổi: segmentText xác định theo cấu
    // trúc thật nên chạy lại cho cùng kết quả (idempotent), đồng thời
    // sửa được anchor/nhãn sai đã ghi cứng vào dữ liệu.
    if (cons.length <= segs.length) {
      cons.forEach((c, i) => replacements.set(segs[i],
        segmentText(c, segs[i].text, segs[i].label)))
    } else {
      // Nhiều cấu trúc thật hơn slot trong khung (vd which quan hệ +
      // for which, hoặc hai câu hỏi gián tiếp which): hiện đủ cả hai,
      // không gộp thành một nhãn quan hệ duy nhất.
      replacements.set(segs[0],
        cons.map(c => segmentText(c, null)).join(''))
      segs.slice(1).forEach(s => replacements.set(s, ''))
    }
  }
  let out = display
  if (replacements.size) {
    out = ''
    let pos = 0
    for (const seg of segments) {
      out += display.slice(pos, seg.start)
      out += replacements.has(seg) ? replacements.get(seg) : seg.text
      pos = seg.end
    }
    out += display.slice(pos)
  }
  // Câu hỏi gián tiếp phối hợp bị bỏ khỏi khung ("about who… and
  // whether…", "with who they are and what they have", "showing who…
  // and under what terms"): khôi phục segment whether/what/how phối
  // hợp ngay sau segment gián tiếp đã có, không bịa khung cho câu
  // không có segment wh- nào.
  if (/\[câu hỏi gián tiếp/.test(out)) {
    const outside = out.replace(/— cụm then chốt:.*$/, '')
      .replace(/\[[^\]]*\]/g, ' ')
    const representedPos = Math.max(-1, ...constructions
      .filter(x => x.kind === 'indirect' && !x.coordinated
        && outside.toLowerCase().includes(x.anchor))
      .map(x => x.pos))
    for (const c of constructions) {
      if (c.kind !== 'indirect' || !c.coordinated
          || c.pos < representedPos) continue
      const represented = (outside.match(
        new RegExp(`\\b${c.wh}\\b`, 'g')) || []).length
      const total = constructions.filter(x => x.wh === c.wh).length
      if (represented >= total) continue
      const noun = c.determinerNoun && !c.reduced ? ' + danh từ' : ''
      const toV = c.reduced ? ' + to V' : ''
      out = out.replace(
        /(\[câu hỏi gián tiếp[^\]]*\])(?![\s\S]*\[câu hỏi gián tiếp)/,
        `$1 + ${c.coordinator} ${c.anchor}${noun}${toV} [câu hỏi gián tiếp${c.reduced ? ' rút gọn' : ''}]`)
    }
  }
  return out
}
// "+ so [hệ quả] + so that [mục đích]" trùng lặp khi câu mẫu chỉ có
// một trong hai: "so that" mục đích duy nhất thì bỏ so; "so that part
// of…" (that là từ chỉ định trong hệ quả) thì bỏ so that.
function fixSoDuplicate(display, en) {
  if (!/\bso\s*\[/.test(display) || !/\bso that\s*\[/.test(display)) {
    return display
  }
  if (/\bso that (?:part|portion|share) of\b/i.test(en)) {
    return display.replace(/\s*\+\s*so that\s*\[[^\]]+\]/, '')
  }
  if (/\bso that\b/i.test(en)
      && !/,\s*so\s+(?!that\b)/i.test(en)) {
    return display.replace(/\s*\+\s*so\s*\[[^\]]+\]/, '')
  }
  return display
}
// "by + V-ing [cách thức]" giả: (1) tác nhân bị động "uninfluenced/
// shaped/caused by advertising/marketing", "usable by recycling
// facilities", "chosen by growing numbers", "divided by moving
// traffic" — by + cụm danh từ tác nhân; (2) cụm by bổ nghĩa cho phân
// từ/danh từ trong mệnh đề chính chứ không phải cách thức của cả câu
// ("disadvantages caused by entering…", "skills gained by living…",
// "what an employer means by completing…"); (3) khung ghi By + V-ing
// ở đầu câu nhưng câu mẫu không mở đầu bằng by + V-ing — cách thức
// thật (nếu có) nằm cuối câu, hoặc câu chỉ có cụm phân từ chỉ kết quả
// ở cuối (", reducing disputes and facilitating cooperation"), không
// có by nào cả. Đối chiếu vị trí thật trong câu mẫu rồi sửa khung:
// chuyển segment by xuống sau mệnh đề chính, đổi thành V-ing kết quả,
// hoặc bỏ segment bịa.
function fixFakeByGerund(display, en) {
  if (!/by \+ V-ing \[cách thức\]/i.test(display) || !en) return display
  const byGerunds = [...en.matchAll(/\bby\s+(?:[a-z]+ly\s+)?([a-z]+ing)\b/gi)]
  // Segment by ở giữa/cuối khung nhưng gắn sai chỗ trong câu mẫu.
  if (/\+\s*by \+ V-ing \[cách thức\]/.test(display)
      && byGerunds.length === 1) {
    const attach = en.match(
      /\b(means|caused|gained|earned|obtained|acquired|chosen|divided)\s+by\s+(?:[a-z]+ly\s+)?([a-z]+ing)\b(\s+[a-z]+)?/i)
    if (attach) {
      const [, head, gerund, nextWord] = attach
      const segment = /\s*\+\s*by \+ V-ing \[cách thức\]/
      if (/^means$/i.test(head)) {
        return display.replace(segment,
          ' + means by [cụm V-ing được giải thích]')
      }
      if (/^caused$/i.test(head)) {
        return display.replace(segment,
          ' + by [cụm V-ing chỉ nguyên nhân]')
      }
      if (/^(gained|earned|obtained|acquired)$/i.test(head)) {
        return display.replace(segment,
          ' + by [cụm V-ing bổ nghĩa cho phân từ trước by]')
      }
      // chosen/divided by growing numbers / moving traffic: -ing là
      // tính từ bổ nghĩa cho danh từ tác nhân, không phải gerund.
      if (['growing', 'moving', 'recycling', 'advertising', 'marketing']
        .includes(gerund.toLowerCase()) && nextWord) {
        return display.replace(segment,
          ' + by [tác nhân/cụm danh từ sau by]')
      }
    }
  }
  const fake = /\b(?:uninfluenced|shaped|caused|manipulation|usable|influenced)\b[^.]*\bby\s+(?:advertising|marketing|recycling facilities)\b/i
    .test(en)
  if (fake) {
    const trueMeans = /\bby\s+(?:repeatedly\s+)?[a-z]+ing\s+(?:the|a|an|their|its|people|students|consumers|children|workers|drivers|jobs|sales|demand|competent)\b/i
      .test(en.replace(/\bby\s+(?:advertising|marketing)\b[^.]*/i, ''))
    if (!trueMeans) {
      return display.replace(/by \+ V-ing \[cách thức\]/i,
        'by [tác nhân/cụm danh từ sau by]')
    }
  }
  const sentenceInitialBy = /(^|[.!?]\s+)by\s+(?:[a-z]+ly\s+)?[a-z]+ing\b/i
    .test(en)
  const anyBy = byGerunds.length > 0
  // Cụm phân từ ở cuối câu chỉ kết quả (", reducing… and
  // facilitating…"), trừ including/depending/considering là liệt kê/
  // điều kiện chứ không phải kết quả.
  const resultParticiple = /,\s+(?:thereby\s+|thus\s+)?(?!including\b|depending\b|considering\b|regarding\b)[a-z]+ing\b[^.!?]*[.!?](\s|$)/i
    .test(en)
  const [core, suffix] = splitKeyPhrase(display)
  const initial = core.match(
    /^(Câu \d+:\s*)?By \+ V-ing \[cách thức\]\s*,\s*(.*)$/i)
  if (initial) {
    if (sentenceInitialBy) return display
    const prefix = initial[1] || ''
    const rest = initial[2]
    if (anyBy) {
      // Cách thức by + V-ing thật nằm sau mệnh đề chính: chuyển
      // segment xuống ngay sau slot mệnh đề chính đầu tiên, trước
      // các segment tiếp theo (rather than/while…).
      let depth = 0, insert = -1
      for (let i = 0; i < rest.length; i++) {
        if (rest[i] === '[') depth++
        else if (rest[i] === ']') {
          depth--
          if (depth === 0) { insert = i + 1; break }
        }
      }
      if (insert < 0) {
        return `${prefix}${rest} + by + V-ing [cách thức]${suffix}`
      }
      return `${prefix}${rest.slice(0, insert)} + by + V-ing [cách thức]`
        + `${rest.slice(insert)}${suffix}`
    }
    if (resultParticiple) {
      const sentenceEnd = rest.search(/\.\s+Câu \d+:/)
      if (sentenceEnd >= 0) {
        return `${prefix}${rest.slice(0, sentenceEnd)} + V-ing [kết quả]`
          + `${rest.slice(sentenceEnd)}${suffix}`
      }
      return `${prefix}${rest.replace(/\.\s*$/, '')} + V-ing [kết quả]${suffix}`
    }
    return `${prefix}${rest}${suffix}`
  }
  if (anyBy) return display
  // Segment by ở giữa/cuối khung nhưng câu mẫu không có by + V-ing nào.
  if (resultParticiple) {
    return display.replace(/\s*\+\s*by \+ V-ing \[cách thức\]/i,
      ' + V-ing [kết quả]')
  }
  return display.replace(/\s*\+\s*by \+ V-ing \[cách thức\]/i, '')
}
// Câu mẫu hai/ba câu: khung dàn ý + các anchor nối bằng "+" gộp cả hai
// câu thành một cấu trúc. Gắn nhãn Câu 1/Câu 2 theo vị trí thật của
// từng anchor trong câu mẫu; câu không có anchor nào cũng được ghi rõ
// là câu riêng, không nuốt vào khung của câu trước.
function markMultiSentenceFrame(display, en) {
  const boundaries = [...en.matchAll(/[.!?]\s+(?=[A-Z])/g)]
    .map(m => m.index + 1)
  if (!boundaries.length) return display
  const core = display.replace(/\s*— cụm then chốt:.*$/, '')
  if (/\.\s/.test(core) || /Câu [123]:/.test(display)) return display
  const sentenceAt = pos => boundaries.filter(b => b < pos).length + 1
  const total = boundaries.length + 1
  const segments = [...display.matchAll(
    /\s\+\s+([A-Za-z][A-Za-z\s+'-]*?)\s*\[([^\]]+)\]/g)]
  if (!segments.length) {
    if (/;\s/.test(display)) {
      return `Câu 1: ${display.replace(/;\s+/, '. Câu 2: ')}`
    }
    return `Câu 1: ${display.replace(/\s*— cụm then chốt:/,
      `. Câu 2: [câu riêng, không gộp vào khung câu 1] — cụm then chốt:`)}`
  }
  let cursor = 0, prevSentence = 1, maxSentence = 1
  const replacements = []
  for (const seg of segments) {
    const anchor = seg[1].trim().toLowerCase()
    let found = -1
    const phrases = []
    if (/by \+ v-ing/.test(anchor)) phrases.push(/by\s+[a-z]+ing/i)
    else if (/to v/.test(anchor)) {
      phrases.push(new RegExp(anchor.replace(/\s*\+\s*danh từ/, '')
        .replace(/\s*\+\s*to v/, '').replace(/ /g, '\\s+'), 'i'))
    } else phrases.push(new RegExp(
      `\\b${anchor.replace(/[^a-z ]/g, '').trim().replace(/ /g, '\\s+')}\\b`, 'i'))
    for (const re of phrases) {
      const rest = en.slice(cursor)
      const hit = rest.match(re)
      if (hit) { found = cursor + hit.index; break }
      const anywhere = en.match(re)
      if (anywhere) found = anywhere.index
    }
    const sentence = found >= 0 ? sentenceAt(found) : prevSentence
    if (found >= 0) cursor = found + 1
    maxSentence = Math.max(maxSentence, sentence)
    if (sentence > prevSentence) {
      replacements.push([seg.index, seg[0].length,
        `. Câu ${sentence}: ${seg[0].replace(/^\s*\+\s*/, '')}`])
      prevSentence = sentence
    }
  }
  let out = display
  for (const [index, length, text] of replacements.reverse()) {
    out = out.slice(0, index) + text + out.slice(index + length)
  }
  if (maxSentence < total) {
    out = out.replace(/\s*— cụm then chốt:/,
      `. Câu ${total}: [câu riêng, không gộp vào khung câu trước] — cụm then chốt:`)
    if (!/Câu \d:/.test(out)) out += `. Câu ${total}: [câu riêng]`
  }
  return `Câu 1: ${out}`
}
// Tách đuôi "— cụm then chốt: ..." (chứa nguyên văn câu mẫu) khỏi lõi
// khung trước khi biến đổi, để các anchor/therefore/even trong đuôi
// không bị đếm nhầm là segment của khung.
function splitKeyPhrase(display) {
  const m = String(display).match(/\s*— cụm then chốt:.*$/)
  return m ? [display.slice(0, m.index), m[0]] : [display, '']
}
// Slot lồng nhau "[build ... without [sacrificing ...]]": parser regex
// [^\]]+ cắt ở dấu ] đầu tiên nên slot trong bị nuốt vào nhãn slot
// ngoài. Làm phẳng thành hai slot ngang hàng, từ nối/giới từ đưa ra
// ngoài ngoặc: "[build global awareness] without [sacrificing ...]".
function flattenNestedSlots(display) {
  let out = String(display)
  const connector = '(?:without|instead of|rather than|by|with|for|to|and|or|but|than|while|when|because|if|although)'
  const renderText = text => {
    const t = text.trim()
    if (!t) return ''
    const tail = t.match(new RegExp(`^(.*?)\\s+(${connector})$`, 'i'))
    if (tail && tail[1].trim()) return `[${tail[1].trim()}] ${tail[2].toLowerCase()}`
    if (new RegExp(`^${connector}$`, 'i').test(t)) return t.toLowerCase()
    return `[${t}]`
  }
  for (let guard = 0; guard < 10; guard++) {
    let changed = false
    for (let i = 0; i < out.length && !changed; i++) {
      if (out[i] !== '[') continue
      let depth = 0, end = -1, nestedAt = -1
      for (let j = i; j < out.length; j++) {
        if (out[j] === '[') { depth++; if (depth === 2 && nestedAt < 0) nestedAt = j }
        else if (out[j] === ']') { depth--; if (depth === 0) { end = j; break } }
      }
      if (end < 0 || nestedAt < 0) continue
      const inner = out.slice(i + 1, end)
      const parts = []
      let pos = 0
      while (pos < inner.length) {
        const open = inner.indexOf('[', pos)
        if (open < 0) { parts.push(renderText(inner.slice(pos))); break }
        parts.push(renderText(inner.slice(pos, open)))
        let d = 0, close = -1
        for (let j = open; j < inner.length; j++) {
          if (inner[j] === '[') d++
          else if (inner[j] === ']') { d--; if (d === 0) { close = j; break } }
        }
        if (close < 0) { parts.push(inner.slice(open)); break }
        parts.push(inner.slice(open, close + 1))
        pos = close + 1
      }
      out = out.slice(0, i) + parts.filter(Boolean).join(' ')
        + out.slice(end + 1)
      changed = true
    }
    if (!changed) break
  }
  return out
}
// however có ba vị trí thật trong ngân hàng, formula gốc đều ghi
// "+ however [vế đối lập]" nên dạy sai trật tự/loại cụm nếu hiện nguyên:
// (1) đầu câu 2 ("... . However, I largely disagree because/where..."):
// lập trường thuộc câu 2, câu 1 là nhượng bộ riêng — kể cả khi segment
// sau however là where/who chứ không phải because, và khi câu 1 mở đầu
// bằng Admittedly; (2) sau dấu chấm phẩy ("; however, growth is..."):
// mệnh đề độc lập đối lập, giữ dấu ; trong khung; (3) giữa câu sau chủ
// ngữ ("Unchecked ambition, however, can lead...", "This supplement,
// however, does not replace...", "Deterrence, however, depends..."):
// slot trước là chủ ngữ, slot sau là cụm động từ chính dùng chung chủ
// ngữ đó, không phải mệnh đề đầy đủ.
function fixHoweverFrame(display, en) {
  if (!/\bhowever\b/i.test(en) || !/\+\s*however\s*\[/i.test(display)) {
    return display
  }
  const [core, suffix] = splitKeyPhrase(display)
  const initial = core.match(
    /^(Admittedly,\s*)?\[([^\]]+)\]\s*\+\s*however\s*\[vế đối lập\]\s*(.*)$/i)
  if (initial && /lập trường/.test(initial[2])
      && /(^|\.\s+)However,\s+I\b/.test(en)) {
    let rest = (initial[3] || '').trim()
    const howeverSentence = en.split(/(?<=[.!?])\s+(?=[A-Z])/)
      .find(s => /^However,/.test(s)) || ''
    if (/\bbecause\b/i.test(howeverSentence)
        && !/\bbecause\s*\[/i.test(rest)) {
      rest = `${rest} + because [lý do]`.trim()
    }
    const first = initial[1]
      ? 'Admittedly, [mệnh đề nhượng bộ]'
      : '[câu riêng, không gộp vào khung câu 2]'
    return `Câu 1: ${first}. Câu 2: However, [${initial[2]}]`
      + `${rest ? ` ${rest}` : ''}${suffix}`
  }
  // "however + tính từ + chủ ngữ + động từ" là mệnh đề nhượng bộ
  // ("…, however good the teaching is"), không phải từ nối tương
  // phản mở vế đối lập.
  if (/,\s*however\s+[a-z-]+\s+(?:the|a|an|this|that|it|they|he|she|we)\b[^.!?]*\b(is|are|was|were|seems|seem|remains|remain)\b/i
    .test(en)) {
    return core.replace(/\s*\+\s*however\s*\[vế đối lập\]/i,
      ', however + tính từ [mệnh đề nhượng bộ: chủ ngữ + động từ]') + suffix
  }
  if (/;\s*however,/i.test(en)) {
    return core.replace(/\s*\+\s*however\s*\[vế đối lập\]/i,
      '; however, [mệnh đề đối lập]') + suffix
  }
  const medial = en.match(/^([^,;.]+),\s*however,\s*([A-Za-z][A-Za-z'-]*)/i)
  if (medial && !hasFiniteClause(medial[1])) {
    const verb = medial[2].toLowerCase()
    if (AUXILIARY_WORDS.has(verb) || isFiniteVerb(verb)
        || BASE_VERBS.has(verb)) {
      return core.replace(
        /^\[([^\]]+)\]\s*\+\s*however\s*\[vế đối lập\]/i,
        (m, label) => `[chủ ngữ: ${label}], however, `
          + '[cụm động từ chính đối lập]') + suffix
    }
  }
  return display
}
// Câu 2 mở đầu bằng chủ ngữ + however giữa câu ("Its importance alone,
// however, is not enough...") từng bị markMultiSentenceFrame rút thành
// "Câu 2: However, [mệnh đề chính đối lập]" — however bị đưa lên đầu
// câu và chủ ngữ/cụm động từ bị nuốt vào một slot mệnh đề. Viết lại
// đúng vị trí giữa câu như trường hợp một câu ở fixHoweverFrame.
function fixMedialHoweverSentence(display, en) {
  const sentences = en.split(/(?<=[.!?])\s+(?=[A-Z])/)
  if (sentences.length < 2) return display
  const [core, suffix] = splitKeyPhrase(display)
  const out = core.replace(
    /(Câu (\d+):\s*)However,\s*\[mệnh đề chính đối lập\]/g,
    (m, prefix, no) => {
      const sentence = sentences[Number(no) - 1] || ''
      const medial = sentence.match(
        /^([^,;.]+),\s*however,\s*([A-Za-z][A-Za-z'-]*)/i)
      if (!medial || hasFiniteClause(medial[1])) return m
      const verb = medial[2].toLowerCase()
      if (!AUXILIARY_WORDS.has(verb) && !isFiniteVerb(verb)
          && !BASE_VERBS.has(verb)) return m
      return `${prefix}[chủ ngữ], however, [cụm động từ chính đối lập]`
    })
  return out + suffix
}
// therefore luôn đứng giữa câu trong ngân hàng (chủ ngữ + modal/be +
// therefore + cụm động từ/bổ ngữ, hoặc chủ ngữ + therefore + động từ
// hữu hạn). Khung "+ therefore [hệ quả]" sau một slot dàn ý cả câu dạy
// sai vị trí ([hệ quả] + therefore + [hệ quả]) và nuốt modal/chủ ngữ:
// viết lại thành [chủ ngữ] (+ modal/be) therefore + [cụm động từ
// chính/bổ ngữ: chức năng câu], giữ segment bổ nghĩa cho chủ ngữ
// (who/which/such as) và segment theo sau (when/without/...). therefore
// ở mệnh đề độc lập sau dấu ; thì chủ ngữ mới đứng sau dấu ;, không
// lấy slot dàn ý của mệnh đề trước làm chủ ngữ. Khung cụ thể đã có
// modal/động từ chính nhưng thiếu therefore thì chèn đúng vị trí;
// khung dàn ý thuần (không slot/modal/động từ khớp) giữ nguyên.
function fixThereforeFrame(display, en) {
  if (!/\btherefore\b/i.test(en)) return display
  const ther = en.match(
    /\b(?:([A-Za-z][A-Za-z'-]*)\s*,?\s+)?therefore\s+([A-Za-z][A-Za-z'-]*)(?:\s+([A-Za-z][A-Za-z'-]*))?/i)
  if (!ther) return display
  const [core, suffix] = splitKeyPhrase(display)
  const prev = (ther[1] || '').toLowerCase(), next = ther[2].toLowerCase()
  const afterAdv = (ther[3] || '').toLowerCase()
  const modal = ['can', 'could', 'may', 'might', 'must', 'should', 'will',
    'would', 'shall'].includes(prev) ? prev : ''
  const auxBe = ['is', 'are', 'was', 'were'].includes(prev) ? prev : ''
  const adv = ['still', 'also', 'largely', 'mainly', 'only'].includes(next)
    ? next : ''
  const vpLabel = auxBe ? 'bổ ngữ' : 'cụm động từ chính'
  const therPhrase = (modal || auxBe)
    ? ` + ${modal || auxBe} therefore${adv ? ` ${adv}` : ''}`
    : ` therefore${adv ? ` ${adv}` : ''}`
  const segmentStart = core.replace(
    /(Câu [23]:\s*)therefore\s*\[([^\]]+)\]/i,
    (m, prefix, label) => `${prefix}[chủ ngữ]${therPhrase} + [${vpLabel}: ${label}]`)
  if (segmentStart !== core) return segmentStart + suffix
  const plus = core.match(/\s*\+\s*therefore\s*\[([^\]]+)\]/)
  if (plus) {
    const before = core.slice(0, plus.index)
    const after = core.slice(plus.index + plus[0].length)
    const therAt = en.toLowerCase().indexOf('therefore')
    const semiClause = en.lastIndexOf(';', therAt) > en.lastIndexOf('.', therAt)
    if (semiClause && /\+\s*(but|because|although)\s*\[/.test(before)) {
      return `${before}; [chủ ngữ]${therPhrase} + [${vpLabel}: ${plus[1]}]${after}${suffix}`
    }
    // Segment động từ chi phối câu hỏi gián tiếp ("express who [...]")
    // là cụm động từ chính sau therefore, không phải bổ nghĩa chủ ngữ
    // đứng trước modal: "[chủ ngữ] + who [...] + can therefore express
    // who [câu hỏi gián tiếp]".
    const governing = before.match(
      /^(.*?)(\[([^\]]+)\])((?:\s*\+\s*(?:who|which|such as)\s*\[[^\]]+\])*)\s*\+\s*([A-Za-z]+ (?:who|which|what|how|whether))\s*(\[[^\]]+\])\s*$/)
    if (governing) {
      return `${governing[1]}[chủ ngữ]${governing[4]}${therPhrase} ${governing[5]} ${governing[6]}${after}${suffix}`
    }
    const main = before.match(
      /^(.*?)(\[([^\]]+)\])((?:\s*\+\s*(?:who|which|such as|express who)\s*\[[^\]]+\])*)\s*$/)
    if (main) {
      return `${main[1]}[chủ ngữ]${main[4]}${therPhrase} + [${vpLabel}: ${main[3]}]${after}${suffix}`
    }
    return `${before} + [chủ ngữ]${therPhrase} + [${vpLabel}: ${plus[1]}]${after}${suffix}`
  }
  if (/\btherefore\b/i.test(core)) return display
  // Chèn therefore vào khung cụ thể: tìm modal/be + từ theo sau, hoặc
  // động từ chính, ở ngoài ngoặc slot (nhãn slot không tính).
  const masked = core.replace(/\[[^\]]*\]/g, m => ' '.repeat(m.length))
  if (modal || auxBe) {
    const hit = masked.match(new RegExp(
      `\\b(${modal || auxBe})\\s+(${adv && afterAdv ? `${next}|${afterAdv}` : next})\\b`, 'i'))
    if (hit) {
      const at = hit.index + hit[1].length
      return `${core.slice(0, at)} therefore${core.slice(at)}${suffix}`
    }
    return display
  }
  const verb = masked.match(new RegExp(`\\b(${next})\\b`, 'i'))
  if (verb && verb.index > 0) {
    return `${core.slice(0, verb.index)}therefore ${core.slice(verb.index)}${suffix}`
  }
  return display
}
// Khung nhiều câu mà Câu 2/3 chỉ còn segment phụ thuộc (where/while/
// but/by + V-ing/...) thì mệnh đề chính của câu đó bị bỏ mất: học viên
// thấy mảnh phụ thuộc như thể cả câu. Anchor ở giữa/cuối câu mẫu ->
// thêm [mệnh đề chính] đứng trước; anchor phụ thuộc mở đầu câu mẫu ->
// [mệnh đề chính] đứng sau segment phụ thuộc đầu tiên; however/
// nevertheless mở đầu thì slot của nó chính là mệnh đề chính, đổi nhãn
// cho rõ. Trường hợp nhãn Câu 1/2 bị lệch (However + lập trường của
// câu 2 bị ghi Câu 1, because của câu 2 bị ghi Câu 2) thì xếp lại.
const ANCHOR_SEGMENT_RE = /^(by \+ V-ing|even though|rather than|for which|affect which|deciding who|but|where|while|when|because|if|although|who|which|without|than|so|however|nevertheless|therefore|since|as|once|unless|whereas)\s*\[[^\]]+\]/i
function parseAnchorSegments(body) {
  const segs = []
  let rest = body, offset = 0
  while (rest) {
    const m = rest.match(ANCHOR_SEGMENT_RE)
    if (!m) return null
    segs.push({ anchor: m[1].toLowerCase(), end: offset + m[0].length })
    offset += m[0].length
    rest = rest.slice(m[0].length)
    if (!rest) break
    const joiner = rest.match(/^\s*\+\s*/)
    if (!joiner) return null
    offset += joiner[0].length
    rest = rest.slice(joiner[0].length)
    if (!rest) return null
  }
  return segs.length ? segs : null
}
function fixMultiSentenceMainClause(display, en) {
  if (!/Câu [23]:/.test(display)) return display
  const [core0, suffix] = splitKeyPhrase(display)
  let core = core0
  const sentences = en.split(/(?<=[.!?])\s+(?=[A-Z])/)
  const mislabelled = core.match(
    /^Câu 1:\s*(However|Nevertheless),\s*(\[[^\]]+\])\.\s*Câu 2:\s*(.+)$/)
  if (mislabelled && sentences[1]
      && new RegExp(`^${mislabelled[1]}\\b`, 'i').test(sentences[1])
      && !new RegExp(`\\b${mislabelled[1]}\\b`, 'i').test(sentences[0])) {
    core = `Câu 1: [câu riêng, không gộp vào khung câu 2]. `
      + `Câu 2: ${mislabelled[1]}, ${mislabelled[2]} + ${mislabelled[3]}`
  }
  const parts = core.split(/(Câu [23]:\s*)/)
  for (let i = 1; i < parts.length; i += 2) {
    const sentenceNo = Number(parts[i].match(/\d/)[0])
    const raw = parts[i + 1] || ''
    const trimmed = raw.trim()
    const period = trimmed.endsWith('.') ? '.' : ''
    let body = period ? trimmed.slice(0, -1).trim() : trimmed
    if (!body || body.startsWith('[') || /\[mệnh đề chính/.test(body)) continue
    const segs = parseAnchorSegments(body)
    if (!segs) continue
    const first = segs[0].anchor
    if (first === 'however' || first === 'nevertheless') {
      body = body.replace(/^(however|nevertheless)\s*\[([^\]]+)\]/i,
        (m, linker, label) => `${linker[0].toUpperCase()}${linker.slice(1)}, [${label
          .replace(/^mệnh đề(?! chính)/i, 'mệnh đề chính')
          .replace(/^vế/i, 'mệnh đề chính')}]`)
    } else {
      const sentence = sentences[sentenceNo - 1] || ''
      const anchorRe = first === 'by + v-ing'
        ? /^\s*by\s+[a-z]+ing\b/i
        : new RegExp(`^\\s*${first.replace(/ /g, '\\s+')}\\b`, 'i')
      if (anchorRe.test(sentence) && first !== 'but' && first !== 'so') {
        body = `${body.slice(0, segs[0].end)} + [mệnh đề chính]${body.slice(segs[0].end)}`
      } else {
        body = `[mệnh đề chính] + ${body}`
      }
    }
    parts[i + 1] = `${body}${period}${raw.endsWith(' ') ? ' ' : ''}`
  }
  return parts.join('') + suffix
}
// "even when/if/though" trong câu mẫu bị khung rút thành when/if/though
// trơn thì mất nghĩa nhượng bộ "ngay cả khi". Chỉ khôi phục even khi số
// lần anchor trong câu mẫu khớp số segment anchor trong khung (khớp
// theo thứ tự), tránh gán even cho segment when thường khi câu có cả
// when thường lẫn even when mà khung chỉ giữ một segment.
function fixEvenAnchors(display, en) {
  if (!/\beven (when|if|though)\b/i.test(en)) return display
  const [core0, suffix] = splitKeyPhrase(display)
  let core = core0
  for (const anchor of ['when', 'if', 'though']) {
    const enOcc = [...en.matchAll(new RegExp(`\\b(even\\s+)?${anchor}\\b`, 'gi'))]
    if (!enOcc.some(m => m[1])) continue
    const frOcc = [...core.matchAll(
      new RegExp(`(^|[\\s+,;:])(even\\s+)?(${anchor})(\\s*\\[)`, 'gi'))]
    if (!frOcc.length || frOcc.length !== enOcc.length) continue
    for (let i = frOcc.length - 1; i >= 0; i--) {
      if (!enOcc[i][1] || frOcc[i][2]) continue
      const m = frOcc[i]
      const at = m.index + m[0].indexOf(m[3])
      const word = m[3]
      const replacement = /^[A-Z]/.test(word)
        ? `Even ${word.toLowerCase()}` : `even ${word}`
      core = core.slice(0, at) + replacement + core.slice(at + word.length)
    }
  }
  return core + suffix
}
// Formula không slot là chỉ dẫn biên tập tiếng Việt ("Nêu rõ sự phản
// đối và chỉ ra hướng lập luận…", "Hệ quả trực tiếp → ý nghĩa rộng
// hơn"): hiện nguyên văn thì học viên thấy chỉ dẫn làm bài, không thấy
// khung cấu trúc. Suy khung từ chính câu mẫu theo cùng quy ước của
// ngân hàng (khối chính + segment anchor theo thứ tự bề mặt; mệnh đề
// nhượng bộ mở đầu đứng trước khối chính), anchor nằm trong mệnh đề
// mở đầu được ghi lồng trong nhãn của mệnh đề đó. Segment lồng trong
// chủ ngữ (who/such as) được fixNestedSegments xếp lại đúng vị trí.
const META_ANCHORS = [
  [/^rather than\b/i, 'rather than', 'lựa chọn bị loại trừ'],
  [/^instead of\b/i, 'instead of', 'lựa chọn bị thay thế'],
  [/^even though\b/i, 'even though', 'mệnh đề nhượng bộ'],
  [/^even when\b/i, 'even when', 'mệnh đề thời gian/điều kiện'],
  [/^even if\b/i, 'even if', 'điều kiện nhượng bộ'],
  [/^such as\b/i, 'such as', 'ví dụ cụ thể'],
  [/^so that\b/i, 'so that', 'mục đích'],
  [/^because of\b/i, 'because of', 'lý do'],
  [/^because\b/i, 'because', 'lý do'],
  [/^although\b/i, 'although', 'mệnh đề nhượng bộ'],
  [/^while\b/i, 'while', 'mệnh đề đối chiếu/đồng thời'],
  [/^whereas\b/i, 'whereas', 'mệnh đề đối chiếu'],
  [/^when\b/i, 'when', 'mệnh đề thời gian/điều kiện'],
  [/^where\b/i, 'where', 'mệnh đề bối cảnh'],
  [/^since\b/i, 'since', 'mệnh đề đi kèm'],
  [/^without\b/i, 'without', 'điều kiện thiếu vắng'],
  [/^unless\b/i, 'unless', 'điều kiện'],
  [/^though\b/i, 'though', 'mệnh đề nhượng bộ'],
  [/^if\b/i, 'if', 'điều kiện'],
  [/^therefore\b/i, 'therefore', 'hệ quả'],
  [/^but\b/i, 'but', 'vế đối lập hoặc bổ sung'],
  [/^so\b/i, 'so', 'hệ quả'],
  [/^than\b/i, 'than', 'đối tượng so sánh'],
  [/^(who|which|whose)\b/i, null, 'mệnh đề quan hệ bổ nghĩa'],
  [/^by\s+[a-z]+ing\b/i, 'by + V-ing', 'cách thức'],
]
const LINKER_PREFIX_RE = /^(Admittedly|Overall|However|Nevertheless|In conclusion|On balance|More importantly|Most importantly|In contrast|By contrast|For example|For instance|In practice|As a result|Therefore|Thus|Consequently|Furthermore|Moreover|In addition|In other words),?\s+/i
function fixMetaFormula(display, en) {
  if (!en || display.includes('[')) return display
  if (!/[àáâãèéêìíòóôõùúýăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]|→|↔/i
    .test(display)) return display
  const [, suffix] = splitKeyPhrase(display)
  const tokens = [...en.matchAll(/[A-Za-z][A-Za-z'-]*/g)]
  const anchors = []
  for (let i = 0; i < tokens.length; i++) {
    const pos = tokens[i].index
    const rest = en.slice(pos)
    for (const [re, anchor, label] of META_ANCHORS) {
      const m = rest.match(re)
      if (!m) continue
      const name = anchor || m[1].toLowerCase()
      // since trạng từ ("has since changed") không mở mệnh đề.
      if (name === 'since' && /\b(has|have|had)\s+$/i.test(en.slice(0, pos))) break
      anchors.push({ pos, name, label, words: m[0].split(/\s+/).length })
      i += m[0].split(/\s+/).length - 1
      break
    }
  }
  // Dấu chấm phẩy / hai chấm mở mệnh đề riêng mà khung phải ghi rõ,
  // không nuốt vào khối chính.
  const semi = en.indexOf(';')
  if (semi >= 0) anchors.push({ pos: semi, name: ';', label: 'mệnh đề độc lập sau dấu chấm phẩy' })
  const colon = en.indexOf(':')
  if (colon >= 0) anchors.push({ pos: colon, name: ':', label: 'giải thích sau dấu hai chấm' })
  anchors.sort((a, b) => a.pos - b.pos)
  const stance = /\bI\s+(?:completely\s+|largely\s+|firmly\s+|strongly\s+)?(?:agree|disagree|believe|consider|support|oppose|favour|favor|regard|find)\b/i
    .test(en)
  const outline = stance ? '[lập trường + mức độ]' : '[phần chính của câu]'
  const fronted = anchors[0] && anchors[0].pos <= 2
    && ['while', 'although', 'even though', 'instead of', 'by + V-ing']
      .includes(anchors[0].name)
  let body
  if (fronted) {
    const head = anchors.shift()
    // Anchor nằm trong mệnh đề mở đầu (trước dấu phẩy mở mệnh đề chính)
    // ghi lồng trong nhãn, không xếp sau khối chính.
    const mainAt = en.search(/,\s+(?:I|it|this|that|they|he|she|we)\b/)
    const nested = []
    const restAnchors = []
    for (const a of anchors) {
      if (mainAt > 0 && a.pos < mainAt && a.name !== ';' && a.name !== ':') nested.push(a)
      else restAnchors.push(a)
    }
    const baseLabel = head.name === 'while'
      ? 'mệnh đề nhượng bộ/đối chiếu' : head.label
    const headLabel = nested.length
      ? `${baseLabel}, gồm ${nested.map(a => `${a.name} + ${a.label}`).join(', ')} bên trong`
      : baseLabel
    const headName = head.name[0].toUpperCase() + head.name.slice(1)
    body = `${headName} [${headLabel}], ${outline}`
      + restAnchors.map(a => (a.name === ';' || a.name === ':')
        ? `${a.name} [${a.label}]` : ` + ${a.name} [${a.label}]`).join('')
  } else {
    body = outline + anchors.map(a => (a.name === ';' || a.name === ':')
      ? `${a.name} [${a.label}]` : ` + ${a.name} [${a.label}]`).join('')
  }
  return body + suffix
}
// Segment anchor lồng trong slot chứa nó mà bị nối sau slot chứa thì
// dạy sai thứ tự/phạm vi: who/such as trong chủ ngữ đứng trước động từ
// chính, than trong mệnh đề because, since trạng từ trong mệnh đề
// when, mệnh đề phối hợp and bị bỏ sau segment lồng. Tách slot chứa
// thành phần trước/phần sau để segment đứng đúng vị trí bề mặt, hoặc
// ghi lồng trong nhãn khi segment không tách được (since trạng từ).
function hasVerbBefore(words, clauseStart = false) {
  return words.some((w, i) => {
    const prev = words[i - 1] || ''
    // Câu mệnh lệnh ("Consider a clinician who…"): động từ nguyên thể
    // đầu câu + mạo từ là động từ chính, who bổ nghĩa cho tân ngữ.
    if (i === 0 && BASE_VERBS.has(w) && DETERMINER_WORDS.has(words[1])) {
      return true
    }
    if (AUXILIARY_WORDS.has(w) || w === 'cannot') return true
    if (i > 0 && ['believe', 'think', 'consider', 'argue', 'feel',
      'find', 'regard'].includes(w)) return true
    // V-ing mở đầu mệnh đề rút gọn ("while still supporting people
    // who…", "while expecting people who…") là động từ của mệnh đề;
    // V-ing đầu câu mẫu là chủ ngữ gerund ("Discussing items such
    // as…") thì không.
    if (/ing$/.test(w) && w.length > 5
        && (clauseStart && i === 0 || ADVERB_WORDS.has(prev)
          || /ly$/.test(prev))) return true
    const extraFinite = /(s|es)$/.test(w)
      && ['cover', 'reach', 'attract', 'address', 'expose', 'handle',
        'charge', 'earn', 'gain', 'lack', 'miss', 'notice', 'prefer',
        'receive', 'remain', 'require', 'serve', 'struggle', 'tend',
        'value', 'view'].includes(w.replace(/ies$/, 'y').replace(/es$/, '')
          .replace(/s$/, ''))
    if ((isFiniteVerb(w) || extraFinite) && prev && !DETERMINER_WORDS.has(prev)
        && !PREPOSITION_WORDS.has(prev) && !prev.includes('-')
        && !ADJECTIVE_SUFFIX.test(prev)) return true
    if (BASE_VERBS.has(w) && i > 0 && !DETERMINER_WORDS.has(prev)
        && !PREPOSITION_WORDS.has(prev) && !prev.includes('-')
        && !ADJECTIVE_SUFFIX.test(prev)
        && !KNOWN_ADJECTIVES.has(prev)) return true
    return false
  })
}
function verbCountAfter(words) {
  return words.filter(w => AUXILIARY_WORDS.has(w) || w === 'cannot'
    || isFiniteVerb(w) || BASE_VERBS.has(w)).length
}
function andClauseAfter(en, afterIndex = 0) {
  const patterns = [
    /,\s+and\s+(?:it|they|he|she|we|this|that|these|those)\s+(?:is|are|was|were|can|could|may|might|must|should|will|would|has|have)\b/i,
    /,\s+and\s+both\s+[a-z]+\s+[a-z]+\b/i,
    /,\s+and\s+(?:a|an|the|this|that)\s+[a-z]+\s+(?:can|could|may|might|must|should|will|would|is|are|was|were)\b/i,
    /,\s+and\s+[a-z]+\s+(?:often|also|still|then)\s+[a-z]+\b/i,
  ]
  return patterns.some(re => {
    const m = en.match(re)
    return m && m.index > afterIndex
  })
}
function fixNestedSegments(display, en) {
  if (!en) return display
  let [core, suffix] = splitKeyPhrase(display)
  // when nằm trong chủ ngữ của mệnh đề but và than là bổ ngữ so sánh của
  // chính mệnh đề but đó ("but support that families can reach when a
  // difficulty arises is more likely… than attendance…"): ghi when/than
  // lồng trong nhãn but, không xếp ngang hàng với mệnh đề chính.
  if (/\bbut\b[^.!?]*\bwhen\b[^.!?]*\b(?:is|are|was|were)\b[^.!?]*\bthan\b/i
      .test(en)) {
    core = core.replace(
      /\s*\+\s*but\s*\[[^\]]+\]\s*\+\s*when\s*\[[^\]]+\]\s*\+\s*than\s*\[[^\]]+\]/,
      ' + but [mệnh đề đối lập, gồm when + mệnh đề thời gian/điều kiện'
        + ' và than + đối tượng so sánh bên trong]')
  }
  // Khung cụ thể "grow faster than subsidies [nguồn bù]" xoá mất phối
  // hợp "and passenger revenue" sau danh từ nguyên văn: slot phải bao
  // cả hai vế phối hợp.
  core = core.replace(/\bthan ([a-z][a-z-]*) \[([^\]]+)\]/,
    (m, noun, label) => new RegExp(`\\bthan ${noun} and\\b`, 'i').test(en)
      ? `than [${label} phối hợp bằng and]` : m)
  // since trạng từ ("what has since changed") không phải mệnh đề
  // since: bỏ segment, ghi lồng vào slot chứa nó.
  const sinceAdv = en.match(/\b(?:has|have|had) since [a-z]+(?:ed|en)\b/i)
    || en.match(/\bsince then\b/i)
  if (sinceAdv && /\+\s*since\s*\[/.test(core)) {
    core = core.replace(/\[([^\]]+)\]\s*\+\s*since\s*\[[^\]]+\]/,
      (m, label) => `[${label} (gồm “${sinceAdv[0]}”: since là trạng từ “kể từ đó”, không mở mệnh đề)]`)
  }
  // "more … than ever" là cụm cố định, than không có đối tượng so
  // sánh riêng để điền vào slot.
  const thanEverCount = (en.match(/\bthan ever\b/gi) || []).length
  if (thanEverCount) {
    let replaced = 0
    core = core.replace(/\+\s*than\s*\[đối tượng so sánh\]/g, m => {
      if (replaced >= thanEverCount) return m
      replaced++
      return '+ than ever [cụm cố định: hơn bao giờ hết, không có đối tượng so sánh riêng]'
    })
  }
  // So sánh + mệnh đề sau dấu hai chấm bị bỏ ("more effective than
  // imprisonment: its effects…", "nothing more than a leisure
  // activity: its benefits are real but…"): khôi phục đầu so sánh
  // nguyên văn và ghi mệnh đề hai chấm đúng vị trí; segment theo sau
  // (but/while/by + V-ing) nằm trong mệnh đề hai chấm đó.
  if (/\+\s*than\s*\[/.test(core) && /\bthan\b[^.!?]*:/i.test(en)
      && !/\+\s*than\s*\[[^\]]+\]\s*:\s*\[/.test(core)) {
    const comp = en.match(
      /\b(nothing more|no more|more [a-z]+|less [a-z]+|better|worse|[a-z]+er)\s+than\b/i)
    if (comp) {
      core = core.replace(/\s*\+\s*than\s*\[([^\]]+)\](.*)$/s,
        (m, label, rest) => {
          const colonLabel = /\+\s*[A-Za-z]/.test(rest)
            ? 'phần đầu của mệnh đề giải thích sau dấu hai chấm'
            : 'mệnh đề giải thích sau dấu hai chấm'
          return ` + ${comp[1].toLowerCase()} than [${label}]: [${colonLabel}]${rest}`
        })
    }
  }
  // than lồng trong mệnh đề because và mệnh đề phối hợp and theo sau
  // bị bỏ ("because reports can spread faster than corrections, and
  // readers often judge…"): tách phần đầu lý do, ghi cả and.
  if (/\+\s*because\s*\[[^\]]+\]\s*\+\s*than\s*\[/.test(core)
      && !/\+\s*and\s*\[mệnh đề phối hợp\]/.test(core)
      && andClauseAfter(en, en.toLowerCase().indexOf('than'))) {
    core = core.replace(
      /\s*\+\s*because\s*\[[^\]]+\]\s*\+\s*than\s*\[([^\]]+)\]/,
      (m, label) => ` + because [phần đầu của lý do, gồm cụm so sánh trước than] + than [${label}] + and [mệnh đề phối hợp]`)
  }
  // such as / who / whose lồng trong chủ ngữ của mệnh đề when/so/
  // because/although… ("when gains, such as …, justify…", "so
  // routines such as … build…", "so people who rely on them get…"):
  // tách slot mệnh đề thành chủ ngữ + segment lồng + động từ chính.
  const clauseNoun = {
    when: 'mệnh đề when', because: 'mệnh đề lý do',
    although: 'mệnh đề nhượng bộ', 'even though': 'mệnh đề nhượng bộ',
    'even when': 'mệnh đề even when', while: 'mệnh đề while',
    if: 'mệnh đề điều kiện', so: 'hệ quả',
  }
  core = core.replace(
    /\s*\+\s*(when|because|although|while|if|so|even though|even when)\s*\[([^\]]+)\]\s*\+\s*(such as|who|whose)\s*\[([^\]]+)\]/g,
    (m, clause, clauseLabel, nested, label) => {
      if (/^chủ ngữ/i.test(clauseLabel)) return m
      const lower = en.toLowerCase()
      const nestedAt = lower.indexOf(nested)
      if (nestedAt < 0) return m
      const clauseAt = lower.lastIndexOf(clause === 'so' ? ' so ' : clause,
        nestedAt)
      if (clauseAt < 0) return m
      const between = complementTokens(
        en.slice(clauseAt + clause.length, nestedAt))
      if (!between.length || between.length > 8
          || hasVerbBefore(between, true)) return m
      const after = complementTokens(en.slice(nestedAt + nested.length))
      if (verbCountAfter(after) < (nested === 'such as' ? 1 : 2)) return m
      const noun = clauseNoun[clause]
      return ` + ${clause} [chủ ngữ của ${noun}] + ${nested} [${label}]`
        + ` + [động từ chính + phần còn lại của ${noun}]`
    })
  // who/which/whose/such as lồng trong chủ ngữ câu chính ("Those who
  // stress … argue…", "Careers such as … require…"): khối dàn ý nối
  // segment sau cả câu dạy sai vị trí; tách chủ ngữ ra trước segment.
  const subjectMatch = core.match(
    /^((?:Câu 1:\s*)?(?:[A-Z][A-Za-z ]+,\s*)?)\[([^\]]+)\]\s*\+\s*(who|which|whose|such as)\s*\[([^\]]+)\](.*)$/s)
  if (subjectMatch && !/^(chủ ngữ|chủ thể)/i.test(subjectMatch[2])
      && !/động từ chính \+ phần còn lại/.test(core)) {
    const [, prefix, , anchor, label, rest] = subjectMatch
    const firstSentence = en.split(/(?<=[.!?])\s+(?=[A-Z])/)[0]
      .replace(LINKER_PREFIX_RE, '')
    const words = complementTokens(firstSentence)
    const anchorWords = anchor.split(' ')
    let idx = -1
    for (let i = 0; i + anchorWords.length <= words.length; i++) {
      if (anchorWords.every((w, j) => words[i + j] === w)) { idx = i; break }
    }
    if (idx >= 1 && idx <= 7 && !hasVerbBefore(words.slice(0, idx))
        && verbCountAfter(words.slice(idx + anchorWords.length))
          >= (anchor === 'such as' ? 1 : 2)) {
      core = `${prefix}[chủ ngữ] + ${anchor} [${label}]`
        + ` + [động từ chính + phần còn lại của câu]${rest}`
      if (!rest.trim() && andClauseAfter(en, en.toLowerCase().indexOf(anchor))
          && !/\+\s*and\s*\[mệnh đề phối hợp\]/.test(core)) {
        core += ' + and [mệnh đề phối hợp]'
      }
    }
  }
  // Mệnh đề phối hợp and sau mệnh đề quan hệ ở giữa câu bị bỏ ("…,
  // whose … create the highest crash risk, and it is easy…"): ghi
  // segment and đúng thứ tự bề mặt sau segment quan hệ.
  if (!/\+\s*and\s*\[mệnh đề phối hợp\]/.test(core)) {
    core = core.replace(
      /(\+\s*(who|which|whose)\s*\[[^\]]+\])(\s*(?:\. Câu \d+:.*)?)$/s,
      (m, segment, pronoun, rest) => andClauseAfter(
        en, en.toLowerCase().indexOf(pronoun))
        ? `${segment} + and [mệnh đề phối hợp]${rest}` : m)
  }
  return core + suffix
}
// Khung mở đầu bằng cụm quy chiếu quan điểm không có trong câu mẫu
// ("It is often argued that…" trong khi câu là "Some people argue
// that…", "A common argument is that…" trong khi câu là "Some people
// think that…") dạy một cấu trúc quy chiếu khác hẳn câu đã chốt, kể cả
// đổi "some" thành hàm ý tần suất "often/widely". Thay cụm quy chiếu
// của khung bằng cụm nguyên văn mở đầu câu mẫu. Hai literal đi kèm
// cùng lớp bịa trong ngân hàng cũng đối chiếu lại: ", for road safety,"
// (câu: ", to improve road safety,") và "should be required to"
// (câu: "should have to").
const ATTRIBUTION_RE = /^(It is (?:often |widely |sometimes )?(?:argued|claimed|believed|suggested|said) that|A common argument is that|(?:Some|Many) (?:people|experts|critics|supporters) (?:argue|think|believe|claim) that)\b/i
function fixInventedAttribution(display, en) {
  const frameAttr = display.match(ATTRIBUTION_RE)
  const enAttr = String(en || '').match(ATTRIBUTION_RE)
  if (!frameAttr || !enAttr) return display
  if (frameAttr[1].toLowerCase() === enAttr[1].toLowerCase()) return display
  let out = enAttr[1] + display.slice(frameAttr[1].length)
  // "A common argument is that + [hành vi] + has…" -> câu liền mạch
  // "Some people think that [hành vi] has…", bỏ dấu + segment quanh slot.
  out = out.replace(/^(.+? that)\s*\+\s*\[/i, '$1 [')
    .replace(/\]\s*\+\s+(has|have|is|are|was|were)\b/, '] $1')
    .replace(/\b(on|to|for|with)\s*\+\s*\[/g, '$1 [')
  const purpose = out.match(/, for ([a-z][a-z ]*),/i)
  if (purpose && !en.toLowerCase().includes(purpose[0].toLowerCase())) {
    const enPurpose = en.match(
      new RegExp(`, to (?:improve|protect|promote) ${purpose[1].trim()},`, 'i'))
    if (enPurpose) out = out.replace(purpose[0], enPurpose[0])
  }
  if (/\bshould be required to\b/i.test(out)
      && !/\bshould be required to\b/i.test(en)
      && /\bshould have to\b/i.test(en)) {
    out = out.replace(/\bshould be required to\b/i, 'should have to')
  }
  return out
}
// Mệnh đề phụ phối hợp cụm động từ: "because [truy cập] and study…"
// (câu: "because children can access … and study…") — nhãn slot chỉ
// nêu nội dung nên chủ ngữ + động từ hữu hạn của mệnh đề because bị
// bỏ rơi, học viên điền cụm danh từ vào là hỏng câu. Ghi rõ slot là
// mệnh đề đầy đủ chủ ngữ + động từ; vế and dùng chung chủ ngữ đó.
const SUBORDINATE_LABEL_VI = {
  because: 'lý do', although: 'nhượng bộ', while: 'đối chiếu/đồng thời',
  when: 'thời gian/điều kiện', if: 'điều kiện', since: 'đi kèm',
  whereas: 'đối chiếu', unless: 'điều kiện',
}
function fixCoordinatedSubordinateClause(display, en) {
  const [core, suffix] = splitKeyPhrase(display)
  const out = core.replace(
    /\b(because|although|while|when|if|since|whereas|unless)\s*\[([^\]]+)\](\s+and\s+)([A-Za-z][A-Za-z'-]*)/gi,
    (m, anchor, label, joiner, verb) => {
      if (/^mệnh đề/i.test(label.trim())) return m
      // Nhãn đã được bọc "… đầy đủ (chủ ngữ + động từ): …" ở lần suy
      // trước (render suy lại khung đã suy): không bọc thêm lớp nữa,
      // tránh nhãn phình mỗi lần normalizeFrame chạy lại.
      if (/đầy đủ \(chủ ngữ \+ động từ\)/.test(label)) return m
      // Chỉ sửa khi câu mẫu thật có anchor + … + and + động từ đó.
      const enRe = new RegExp(
        `\\b${anchor}\\b[^.!?]*\\band\\s+${verb}\\b`, 'i')
      if (!enRe.test(en)) return m
      const kind = SUBORDINATE_LABEL_VI[anchor.toLowerCase()] || anchor
      return `${anchor} [mệnh đề ${kind} đầy đủ (chủ ngữ + động từ): ${label.trim()}]${joiner}${verb}`
    })
  return out + suffix
}
// "for example/for instance" chen giữa câu (chủ ngữ, for example,
// động từ chính) bị khung dàn ý ghi thành segment cuối "+ for example
// [ví dụ minh họa]" sau cả câu: vị trí bị dời và ví dụ bị nhân đôi
// (slot dàn ý đã là cả trường hợp). Viết lại đúng vị trí chen giữa:
// chủ ngữ + ", for example," + cụm động từ chính, giữ segment anchor
// theo sau (who/where/if/while). Bối cảnh mở đầu ("In a history
// lesson, for example, a pupil…") thì for example đứng sau cụm bối
// cảnh, trước mệnh đề chính. Khung bỏ hẳn parenthetical thì chèn lại
// trước động từ chính nguyên văn của câu mẫu.
function fixParentheticalExample(display, en) {
  const m = String(en || '').match(/^(.+?),\s*(for example|for instance),\s*(.+)$/i)
  if (!m) return display
  const phrase = m[2].toLowerCase()
  const [core, suffix] = splitKeyPhrase(display)
  if (new RegExp(`, ${phrase},`, 'i').test(core)) return display
  const relocated = core.match(
    /^(.*?)\s*\+\s*(?:for example|for instance)\s*\[[^\]]+\](.*)$/i)
  if (relocated) {
    const [, before, rest] = relocated
    const context = before.match(
      /^((?:In|At|During|On|Within)\s+\[[^\]]+\],)\s*\[([^\]]+)\]$/i)
    if (context && /^(in|at|during|on|within)\b/i.test(m[1])) {
      return `${context[1]} ${phrase}, `
        + `[mệnh đề chính của trường hợp cụ thể: ${context[2]}]${rest}${suffix}`
    }
    if (/^\[[^\]]+\]$/.test(before.trim())) {
      return `[chủ ngữ của trường hợp cụ thể], ${phrase}, `
        + `[cụm động từ chính + phần còn lại của mệnh đề chính]${rest}${suffix}`
    }
    return display
  }
  if (!/for (example|instance)/i.test(core)) {
    const afterWords = complementTokens(m[3]).slice(0, 3)
    const verb = afterWords.find(w => AUXILIARY_WORDS.has(w)
      || w === 'cannot' || isFiniteVerb(w) || BASE_VERBS.has(w)
      || ['stall', 'matter', 'harm', 'force'].includes(w))
    if (!verb) return display
    const masked = core.replace(/\[[^\]]*\]/g, s => ' '.repeat(s.length))
    const hit = masked.match(new RegExp(`\\b${verb}\\b`, 'i'))
    if (!hit || hit.index === 0) return display
    return `${core.slice(0, hit.index).trimEnd()}, ${phrase}, `
      + `${core.slice(hit.index)}${suffix}`
  }
  return display
}
// even when nằm TRONG chủ ngữ gerund ("Admiring stars even when they
// behave badly can weaken…") bị khung dàn ý ghi thành segment when ở
// cuối, sau cả mệnh đề chính: mất even và dạy sai điểm gắn (tưởng
// trạng ngữ cuối câu). Ghi lồng even when vào nhãn chủ ngữ V-ing và
// tách động từ chính ra sau. even when sau động từ chính ("Maintaining
// a collection can absorb funds even when…") là trạng ngữ cuối câu
// thật, giữ segment riêng.
function fixEvenWhenGerundSubject(display, en) {
  const sentence = String(en || '')
  const gerund = sentence.match(/^\s*([A-Z][a-z]+ing)\b/)
  const evenWhenAt = sentence.toLowerCase().indexOf(' even when ')
  if (!gerund || evenWhenAt < 0) return display
  const beforeEvenWhen = complementTokens(sentence.slice(0, evenWhenAt))
  if (beforeEvenWhen.some(w => AUXILIARY_WORDS.has(w) || w === 'cannot'
      || isFiniteVerb(w))) return display
  const [core, suffix] = splitKeyPhrase(display)
  const out = core.replace(
    /\[([^\]]+)\]\s*\+\s*(?:even\s+)?when\s*\[([^\]]+)\](.*)$/is,
    (m, outline, label, rest) => {
      if (/chủ ngữ|động từ chính/.test(outline)) return m
      return `[cụm V-ing làm chủ ngữ (${outline}), gồm even when + ${label} bên trong]`
        + ` + [động từ chính + phần còn lại của câu]${rest}`
    })
  return out + suffix
}
// "while + V-ing … + động từ hữu hạn" không phải mệnh đề rút gọn bổ
// nghĩa cho mệnh đề chính khi cụm V-ing là chủ ngữ của động từ hữu hạn
// đó ("while reaching a remote island may require a flight", "while
// asking a question helps…", "while working hard is beneficial"):
// while nối một mệnh đề đối chiếu đầy đủ. Động từ hữu hạn nằm trong
// mệnh đề that/wh- lồng nhau ("while recognising that species need…",
// "while overlooking how it interacts…") thì cụm V-ing vẫn là trạng
// ngữ rút gọn, giữ nguyên nhãn.
function fixWhileGerundSubject(display, en) {
  if (!en || !/while\s*\[cụm V-ing rút gọn/i.test(display)) return display
  const finite = new Set(['may', 'can', 'could', 'will', 'would',
    'should', 'must', 'is', 'are', 'was', 'were', 'has', 'have',
    'helps', 'requires', 'means', 'involves', 'creates', 'offers',
    'provides', 'allows', 'leads', 'gives', 'makes', 'takes',
    'remains', 'seems', 'require', 'help', 'mean'])
  for (const m of en.matchAll(/\bwhile\s+([A-Za-z]+ing)\b([^.;:]*)/gi)) {
    const rest = m[2]
    const words = complementTokens(rest)
    const verbAt = words.findIndex(w => finite.has(w))
    if (verbAt < 0 || verbAt > 9) continue
    const beforeVerb = words.slice(0, verbAt)
    if (beforeVerb.some(w => ['that', 'how', 'what', 'when', 'where',
      'who', 'which', 'because', 'although', 'if'].includes(w))) continue
    if (rest.slice(0, rest.toLowerCase().indexOf(words[verbAt]))
      .includes(',')) continue
    // require/help/mean dạng nguyên thể chỉ là động từ chính khi chủ
    // ngữ số nhiều hoặc có still ngay trước ("demanding situations
    // still require…"); "consulting residents' needs" không tính.
    if (['require', 'help', 'mean'].includes(words[verbAt])
        && !(beforeVerb[beforeVerb.length - 1] === 'still'
          || /s$/.test(beforeVerb[beforeVerb.length - 1] || ''))) continue
    const nounIng = ['funding', 'housing', 'training', 'learning',
      'teaching', 'spending', 'advertising', 'recycling', 'building',
      'demanding']
    const label = nounIng.includes(m[1].toLowerCase())
      ? 'mệnh đề đối chiếu có chủ ngữ riêng + động từ chính'
      : 'mệnh đề đối chiếu: cụm V-ing làm chủ ngữ + động từ chính'
    return display.replace(/while\s*\[cụm V-ing rút gọn[^\]]*\]/i,
      `while [${label}]`)
  }
  return display
}
// by + V-ing nằm TRONG mệnh đề quan hệ thì bổ nghĩa cho động từ của
// mệnh đề quan hệ, không phải trạng ngữ cách thức của mệnh đề chính:
// "a basic need that governments should meet by providing…", "a
// shopper who mutes … and then chooses a kettle by comparing … is
// deciding…". Khung ghi by thành segment ngang hàng sau mệnh đề chính
// là dạy sai điểm gắn; ghi lồng vào nhãn mệnh đề quan hệ.
function fixRelativeByGerund(display, en) {
  if (!en || !/by \+ V-ing \[cách thức\]/.test(display)) return display
  const [core, suffix] = splitKeyPhrase(display)
  // who + V1 and (then) V2 by V-ing … is/are V-ing: cả hai động từ
  // phối hợp đều trong mệnh đề quan hệ, động từ chính đứng sau cụm by.
  if (/\bwho\s+[a-z]+s\b[^.;]*\band\s+(?:then\s+)?[a-z]+s\b[^.;]*\bby\s+[a-z]+ing\b[^.;]*\b(?:is|are|was|were)\s+[a-z]+ing\b/i
      .test(en)) {
    const out = core.replace(
      /(\+\s*who\s*\[)[^\]]+(\])\s*\+\s*\[[^\]]*động từ chính[^\]]*\]\s*\+\s*by \+ V-ing \[cách thức\]/i,
      '$1mệnh đề quan hệ bổ nghĩa, gồm by + V-ing chỉ cách thức bên trong$2'
        + ' + [động từ chính + phần còn lại của câu]')
    if (out !== core) return out + suffix
  }
  // that/who/which + chủ ngữ + modal + động từ + by V-ing, khung chưa
  // có segment mệnh đề quan hệ nào: segment by phải thành segment
  // mệnh đề quan hệ chứa nó.
  const rel = en.match(
    /\b(that|who|which)\s+(?:[a-z]+\s+){0,3}?(?:should|can|could|may|might|must|will|would)\s+[a-z]+\s+by\s+[a-z]+ing\b/i)
  if (rel && !/\+\s*(that|who|which|whose)\s*\[/i.test(core)) {
    return core.replace(/\s*\+\s*by \+ V-ing \[cách thức\]/i,
      ` + ${rel[1].toLowerCase()} [mệnh đề quan hệ: chủ ngữ + động từ`
        + ' + by + V-ing chỉ cách thức bên trong]') + suffix
  }
  return display
}
// "I completely disagree that [mệnh đề] merely because [lý do]: [vế
// giải thích] whose [mệnh đề quan hệ]": because nằm trong mệnh đề bị
// bác bỏ (không phải lý do của người viết) và whose nằm trong vế sau
// dấu hai chấm. Khung "[lập trường] + because [lý do] + whose […]"
// dạy ngược cả hai điểm gắn; viết lại đúng cấu trúc câu mẫu.
function fixRejectedBecauseColon(display, en) {
  const stance = String(en || '').match(
    /\b(I\s+(?:completely\s+|largely\s+)?disagree\s+that)\b/i)
  if (!stance) return display
  const lower = String(en).toLowerCase()
  const becauseAt = lower.indexOf(' because ')
  const colonAt = String(en).indexOf(':')
  const whoseAt = lower.indexOf(' whose ')
  if (!(becauseAt > stance.index && colonAt > becauseAt
      && whoseAt > colonAt)) return display
  const [core, suffix] = splitKeyPhrase(display)
  const out = core.replace(
    /^\[[^\]]+\]\s*\+\s*because\s*\[[^\]]+\]\s*\+\s*whose\s*\[([^\]]+)\]/i,
    (m, whoseLabel) => `${stance[1]} [mệnh đề bị bác bỏ, gồm because + lý do bên trong]: `
      + `[mệnh đề giải thích sau dấu hai chấm, gồm whose + ${whoseLabel} bên trong]`)
  return out + suffix
}
// Khung bịa cụm phân từ "retaining only a limited role where […]"
// trong khi câu mẫu nhượng bộ bằng even though và không có retaining/
// where (de88): thay cụm bịa bằng anchor nhượng bộ nguyên văn của câu.
function fixInventedRetaining(display, en) {
  if (!/\bretaining\b/i.test(display) || /\bretaining\b/i.test(en)) {
    return display
  }
  const concession = String(en || '').match(
    /\b(even though|although|while)\b/i)
  if (!concession) return display
  return display.replace(
    /,\s*retaining\b[^[]*\bwhere\s*\[([^\]]+)\]/i,
    (m, label) => `, ${concession[1].toLowerCase()} [mệnh đề nhượng bộ: ${label}]`)
}
// Anchor which/where bịa trong khung khi câu mẫu không có từ đó:
// "should create conditions in which [lựa chọn lành mạnh] are
// affordable…" (de48: câu thật là ensure that citizens have access
// … by making healthy choices affordable) và "mainly positive where
// [giới hạn]" (de1: câu thật nối bằng because … without …). Đối
// chiếu anchor với câu mẫu và viết lại theo cấu trúc thật, không
// dạy mệnh đề quan hệ/bối cảnh không tồn tại trong câu đã chốt.
function fixInventedWhAnchor(display, en) {
  const sentence = String(en || '')
  let out = display
  if (/\bwhere\s*\[/i.test(out) && !/\bwhere\b/i.test(sentence)
      && /\bbecause\b/i.test(sentence)) {
    out = out.replace(/\bwhere\s*\[([^\]]+)\]/i,
      (m, label) => `because [mệnh đề lý do: ${label}]`)
  }
  if (/\bin which\s*\[/i.test(out) && !/\bwhich\b/i.test(sentence)
      && /\bensure that\b[^.!?]*\bby making\b/i.test(sentence)) {
    out = out.replace(
      /\bcreate conditions in which\s*\[([^\]]+)\]\s+(?:are|is)\b/i,
      (m, label) => 'ensure that [công dân] have access to '
        + `[thực phẩm và lối sống lành mạnh] by making [cụm danh từ tân ngữ] [tính từ bổ ngữ]`)
  }
  return out
}
// Khung chi tiết (formula là câu mẫu với một số span thay bằng slot)
// căn chỉnh được nguyên văn với câu mẫu: phần chữ ngoài slot xuất hiện
// theo đúng thứ tự trong en, nên span thật của từng slot suy ra được.
// Chỉ khi mọi đoạn chữ ngoài slot khớp theo thứ tự mới dùng span thật
// để gán loại/nhãn slot; khung dàn ý ("[lập trường] + because [lý do]",
// "Câu 1: …") không căn chỉnh được thì trả null và giữ logic cũ.
export function alignedSlotTexts(display, en) {
  if (!en || display.includes('[[')) return null
  const parts = String(display).split(/\[([^\]]*)\]/)
  const literals = parts.filter((_, i) => i % 2 === 0)
  const labels = parts.filter((_, i) => i % 2 === 1)
  if (!labels.length) return null
  const hay = String(en).replace(/’/g, "'").replace(/–/g, '-')
  const literalRe = literal => {
    const clean = literal.trim().replace(/’/g, "'").replace(/–/g, '-')
    if (!clean) return null
    // Round 34: literal phải khớp ở biên từ, không cắt giữa một từ
    // của câu mẫu. Thiếu biên từ, literal "in" khớp hai chữ đầu của
    // "innovation" (slot trước rỗng, slot sau thành "novation in
    // medicine"), "at" khớp đầu "attendance", "a" khớp đầu "away".
    const body = clean.split(/\s+/)
      .map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('\\s+')
    const lead = /^[A-Za-z]/.test(clean) ? "(?<![A-Za-z'-])" : ''
    const tail = /[A-Za-z]$/.test(clean) ? "(?![A-Za-z'-])" : ''
    return new RegExp(`${lead}${body}${tail}`, 'i')
  }
  let cursor = 0
  const actuals = []
  if (literals[0].trim()) {
    const lead = hay.length - hay.trimStart().length
    const m = hay.trimStart().match(literalRe(literals[0]))
    if (!m || m.index !== 0) return null
    cursor = lead + m[0].length
  }
  for (let i = 0; i < labels.length; i++) {
    const literal = literals[i + 1]
    if (!literal.trim()) {
      if (i !== labels.length - 1) return null
      actuals.push(hay.slice(cursor).trim())
      cursor = hay.length
    } else {
      const re = literalRe(literal)
      re.lastIndex = cursor
      const m = re.exec(hay.slice(cursor))
      if (!m) return null
      actuals.push(hay.slice(cursor, cursor + m.index).trim())
      cursor = cursor + m.index + m[0].length
    }
  }
  if (hay.slice(cursor).trim().replace(/^[.!?]+$/, '').trim()) return null
  // Slot rỗng ở cuối khung (formula ghi thừa slot sau động từ cuối
  // câu) không làm mất căn chỉnh của các slot còn lại: span của
  // chúng vẫn xác định duy nhất bởi chữ nguyên văn hai phía.
  if (actuals.every(a => !a)) return null
  return actuals
}
// Từ nối cố định bị formula cắt thành giới từ + slot danh từ:
// "For [nội dung], …" (en: For example/instance, …), "On [nội dung], …"
// (en: On balance, …), kể cả chen giữa câu ", for [nội dung],".
// Khôi phục nguyên văn từ nối, bỏ slot — học viên không điền danh từ
// vào "For ___," / "On ___,", đó là cụm cố định.
function fixFixedLinkerSlots(display, en) {
  let out = String(display)
  const sentence = String(en || '')
  const initial = sentence.match(/^(For (?:example|instance)|On balance),/i)
  if (initial) {
    const head = initial[1].split(' ')[0]
    out = out.replace(new RegExp(`^${head}\\s*\\[[^\\]]+\\],`, 'i'),
      `${initial[1][0].toUpperCase()}${initial[1].slice(1)},`)
    out = out.replace(new RegExp(`([.!?]\\s+)${head}\\s*\\[[^\\]]+\\],`, 'gi'),
      `$1${initial[1][0].toUpperCase()}${initial[1].slice(1)},`)
  }
  const medial = sentence.match(/,\s*for (example|instance),/i)
  if (medial) {
    out = out.replace(/,\s*for\s*\[[^\]]+\],/i,
      `, for ${medial[1].toLowerCase()},`)
    // fixParentheticalExample có thể đã chèn thêm ", for example,"
    // sau chủ ngữ trong khi slot "for [nội dung]," gốc vẫn còn:
    // câu mẫu chỉ có một từ nối nên bỏ bản chèn trùng, giữ vị trí
    // gốc trước chủ ngữ ("At [sự kiện], for instance, [chủ ngữ]
    // can…", không phải "for [nội dung], [chủ ngữ], for instance,").
    const enCount = (sentence.match(/\bfor (?:example|instance)\b/gi)
      || []).length
    const outCount = (out.match(/\bfor (?:example|instance)\b/gi)
      || []).length
    if (enCount === 1 && outCount > 1) {
      let seen = 0
      out = out.replace(/,\s*for (?:example|instance),/gi, m =>
        ++seen === 1 ? m : '')
      out = out.replace(/,,/g, ',')
    }
  }
  const balance = sentence.match(/[.!?]\s+(On balance),/i)
  if (balance) {
    out = out.replace(/([.!?]\s+)On\s*\[[^\]]+\],/i, `$1${balance[1]},`)
  }
  return out
}
// "[disadvantages/advantages] greater than the
// [advantages/disadvantages]" ghi cả hai thứ tự cho cả hai lập trường:
// thứ tự đúng do câu mẫu/lập trường đã chốt quyết định (advantages
// outweigh thì advantages đứng trước, và ngược lại), không để học
// viên tự chọn thứ tự ngược lập trường.
function fixAdvantagesOrder(display, en) {
  const m = String(en || '').match(
    /\bthe (advantages|disadvantages) greater than the (advantages|disadvantages)\b/i)
  if (!m) return display
  return String(display).replace(
    /\[(?:disadvantages\/advantages|advantages\/disadvantages)\](\s+greater than the\s+)\[(?:disadvantages\/advantages|advantages\/disadvantages)\]/i,
    `[${m[1].toLowerCase()}]$1[${m[2].toLowerCase()}]`)
}
// "that [mệnh đề] [nội dung] before…" trong khi câu mẫu là "that
// reaches their workplace before…": slot đầu là động từ reaches,
// không phải mệnh đề; slot sau là tân ngữ. Tương tự "before [nội
// dung] its own…" (en: before the illness reaches its own…) là chủ
// ngữ + reaches bị nuốt vào một slot nội dung.
function fixReachesSlots(display, en) {
  let out = String(display)
  if (/\bthat reaches\b/i.test(en)) {
    out = out.replace(/\bthat\s*\[mệnh đề\]/i, 'that reaches')
  }
  if (/\bbefore\s+(?:the\s+)?[a-z]+\s+reaches its own\b/i.test(en)) {
    out = out.replace(/\bbefore\s*\[[^\]]+\](\s+its own\b)/i,
      'before [cụm danh từ chủ ngữ] reaches$1')
  }
  return out
}
const MAKE_ADJECTIVES = new Set(['affordable', 'accessible', 'available',
  'difficult', 'easier', 'essential', 'possible', 'visible', 'worthless',
  'compulsory', 'necessary', 'effective', 'useful', 'harmful',
  'beneficial', 'important', 'significant', 'realistic', 'safe', 'free',
  'stronger', 'better', 'worse', 'clear', 'simple', 'practical',
  'legitimate', 'positive', 'negative', 'healthy', 'manageable',
  'sufficient', 'indispensable', 'powerful', 'meaningful', 'genuine',
  'unpleasant', 'responsible', 'aware', 'ready', 'full', 'empty',
  'similar', 'different', 'serious', 'severe', 'strict', 'fair',
  'harsh', 'lenient', 'specific', 'general', 'voluntary', 'mandatory',
  'optional', 'isolated', 'public', 'private', 'local', 'global',
  'modern', 'traditional', 'formal', 'informal', 'professional',
  'personal', 'physical', 'academic', 'social', 'economic', 'cognitive',
  'efficient', 'identical', 'deliberate', 'persistent', 'targeted',
  'shared', 'underused', 'repeated', 'vocational', 'expanding',
  'punitive', 'particular', 'outdoor', 'indoor', 'digital',
  'conventional', 'brief', 'written', 'selected', 'verified', 'growing',
  'rising', 'falling', 'existing', 'remaining', 'following', 'worthwhile',
  'unsuitable', 'alive', 'hard', 'strong', 'weak', 'good', 'bad',
  'young', 'old', 'new', 'certain', 'likely', 'easy'])
// Tách slot nuốt cả cấu trúc make + NP + tính từ bổ ngữ ("make
// [healthy choices difficult]", "making [languages optional]") và
// slot nuốt chủ ngữ + reaches / reaches + tân ngữ thành hai phần
// đúng loại, dựa trên span thật căn chỉnh với câu mẫu.
function splitMakeAndReachesSlots(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const slotIndex = (i - 1) / 2
    const label = parts[i]
    const actual = actuals[slotIndex] || ''
    const words = complementTokens(actual)
    const before = parts[i - 1] || ''
    const after = parts[i + 1] || ''
    if (/\b(make|makes|making|made)\s*$/i.test(before)
        && words.length >= 2
        && MAKE_ADJECTIVES.has(words[words.length - 1])
        && !DETERMINER_WORDS.has(words[words.length - 2])
        && !PREPOSITION_WORDS.has(words[words.length - 2])
        && /^\s*([.,;:!?]|$|to\b|for\b|and\b|that\b|would\b|in\b)/i
          .test(after)) {
      out.push('[cụm danh từ tân ngữ] [tính từ bổ ngữ]')
      changed = true
    } else if (words[words.length - 1] === 'reaches'
        && words.length >= 2 && words.length <= 7
        && !words.slice(0, -1).some(w => AUXILIARY_WORDS.has(w))) {
      out.push('[cụm danh từ chủ ngữ] reaches')
      changed = true
    } else if (words[0] === 'reaches' && words.length <= 5) {
      out.push(words.length > 1
        ? '[cụm động từ chính: reaches + tân ngữ]'
        : '[cụm động từ chính: reaches]')
      changed = true
    } else {
      out.push(`[${label}]`)
    }
  }
  return changed ? out.join('') : display
}
// Frame làm rơi then/today: slot nuốt cả danh từ chính + trạng từ
// ("in that [city then] reduces…", "the [custom then] have…",
// "a better [life today] than…", "[car ownership today], …") nên
// khung in ra thiếu then/today và chip cụm danh từ phủ cả trạng
// từ. Khôi phục then/today thành chữ in sẵn sau slot, slot chỉ còn
// danh từ chính. Then/today đứng một mình trong slot được gán nhãn
// trạng ngữ ở khối round 28 trong makeFrame.
function restoreThenToday(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const actual = String(actuals[(i - 1) / 2] || '').trim()
    const words = complementTokens(actual)
    const last = words[words.length - 1] || ''
    const after = parts[i + 1] || ''
    if (words.length >= 2 && words.length <= 4
        && ['then', 'today'].includes(last)
        && !actual.includes(',')
        && !DETERMINER_WORDS.has(words[0])
        && !AUXILIARY_WORDS.has(words[0])
        && /^\s*([.,;:!?]|$|than\b|and\b|or\b|but\b|because\b|when\b|while\b|if\b|[a-z]+s\b|can\b|could\b|should\b|will\b|would\b|may\b|might\b|must\b|has\b|have\b|is\b|are\b)/i
          .test(after)) {
      out.push(`[${parts[i]}] ${last}`)
      changed = true
    } else {
      out.push(`[${parts[i]}]`)
    }
  }
  return changed ? out.join('') : display
}
// Round 34 (E): particle/giới từ cố định bị slot nuốt mất khỏi
// pattern hiển thị: "drawing [attention away] from the person"
// in ra "drawing [ ] from…" dạy sai mẫu draw attention away from;
// "combine [images with] narration", "adapt [dishes to] tastes",
// "protect [children from] harm" cũng vậy. Khôi phục
// away/back/from/with/to thành chữ in sẵn sau slot khi nó là
// particle/giới từ cố định của cấu trúc và bổ ngữ của nó nằm
// ngoài slot (literal theo sau). Slot chỉ gồm đúng particle
// ("Throwing [away] a fan") thì particle thành chữ in sẵn, bỏ
// slot. "straight away" là cụm trạng ngữ trọn vẹn nên không tách.
function restoreEssentialParticles(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const actual = String(actuals[(i - 1) / 2] || '').trim()
    const words = complementTokens(actual)
    const last = words[words.length - 1] || ''
    const after = parts[i + 1] || ''
    const afterWord = (after.trimStart()
      .match(/^[A-Za-z][A-Za-z'-]*/) || [''])[0].toLowerCase()
    if (words.length === 1 && ['away', 'back'].includes(last)
        && afterWord && !AUXILIARY_WORDS.has(afterWord)) {
      out.push(last)
      changed = true
    } else if (words.length >= 2 && words.length <= 5
        && !actual.includes(',')
        && ((['away', 'back'].includes(last)
            && (['from', 'into', 'to', 'towards', 'toward']
                .includes(afterWord)
              || /^\s*[.,;:!?]/.test(after) || !after.trim())
            && words[words.length - 2] !== 'straight')
          || (['from', 'with', 'to'].includes(last)
            && afterWord
            && !AUXILIARY_WORDS.has(afterWord)
            && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
              'when', 'while', 'because', 'if'].includes(afterWord)
            && !DETERMINER_WORDS.has(words[0])))) {
      out.push(`[${parts[i]}] ${last}`)
      changed = true
    } else {
      out.push(`[${parts[i]}]`)
    }
  }
  return changed ? out.join('') : display
}
// Round 34 (E): mục liệt kê thứ hai bị slot nuốt mất khỏi pattern:
// "experience [burnout, depression], and a persistent sense…"
// in ra "experience [ ], and…" như thể danh sách chỉ có hai mục
// và depression bị xoá. Khôi phục mục thứ hai thành chữ in sẵn:
// "experience [ ], depression, and…". Chỉ khi slot căn chỉnh là
// đúng hai mục ngăn bằng dấu phẩy và literal theo sau mở bằng
// ", and" (Oxford list ba mục trở lên).
function restoreListItem(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const actual = String(actuals[(i - 1) / 2] || '').trim()
    const after = parts[i + 1] || ''
    const list = actual.match(
      /^([^,]{2,60}?),\s+([A-Za-z][A-Za-z'-]*(?:\s+[A-Za-z][A-Za-z'-]*){0,2})$/)
    if (list && /^\s*,\s+and\b/i.test(after)
        && complementTokens(list[1]).length <= 4
        && !/\b(and|or|but|because|although|while|when|if|that|which|who)\b/i
          .test(list[1])) {
      out.push(`[${parts[i]}], ${list[2]}`)
      changed = true
    } else {
      out.push(`[${parts[i]}]`)
    }
  }
  return changed ? out.join('') : display
}
// Round 34: slot căn chỉnh rỗng (formula ghi thừa slot, hai
// literal hai phía khớp nhau trong câu mẫu mà không có chữ nào
// ở giữa: "enlarge [ ] images", "does not fully offset [ ].")
// là slot ma — học viên không điền gì vào đó. Bỏ slot, giữ
// nguyên literal/punctuation hai phía. Slot dàn ý không căn
// chỉnh được (alignedSlotTexts null) không thuộc lớp này.
// Final integrator: slot ĐẦU rỗng không bỏ — corpus không có ca
// nào (0 empty-first, 3 ghost đều ở slot sau), và pattern dàn ý
// "[a] rather than [b]" với câu mẫu mở đầu "rather than…" thì
// slot a là mệnh đề chính đứng sau dấu phẩy, bỏ đi mất slot.
function dropEmptyAlignedSlots(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals || !actuals.slice(1)
      .some(a => !String(a || '').trim())) {
    return display
  }
  const parts = String(display).split(/\[([^\]]*)\]/)
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    if (i > 1 && !String(actuals[(i - 1) / 2] || '').trim()) {
      continue
    }
    out.push(`[${parts[i]}]`)
  }
  return out.join('').replace(/\s+([.,;:!?])/g, '$1')
    .replace(/([A-Za-z])\s{2,}([A-Za-z])/g, '$1 $2')
}
// Round 36 (D): trạng từ mức độ far bị slot nuốt trước so sánh
// ("give [people far] greater access"): far bổ nghĩa cho greater,
// không thuộc cụm danh từ tân ngữ gián tiếp. Khôi phục far thành
// chữ in sẵn sau slot, slot chỉ còn tân ngữ thật. Tương tự
// "worth far more" trong slot nội dung dài.
function restoreDegreeFar(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const actual = String(actuals[(i - 1) / 2] || '').trim()
    const words = complementTokens(actual)
    const after = parts[i + 1] || ''
    if (words.length >= 2 && words[words.length - 1] === 'far'
        && !actual.includes(',')
        && /^\s*(greater|more|less|better|worse|higher|lower|stronger|weaker|faster|slower|bigger|smaller)\b/i
          .test(after)) {
      out.push(`[${parts[i]}] far`)
      changed = true
    } else {
      out.push(`[${parts[i]}]`)
    }
  }
  return changed ? out.join('') : display
}
// Round 36 (D): đại từ tương hỗ bị cắt đôi bởi slot
// ("depend on [one] another"): one không phải cụm danh từ, cả
// cụm one another/each other mới là một đơn vị. Gộp thành một
// slot đại từ tương hỗ, bỏ another/other in sẵn sau slot.
function mergeReciprocalSlot(display, en) {
  const actuals = alignedSlotTexts(display, en)
  if (!actuals) return display
  const parts = String(display).split(/\[([^\]]*)\]/)
  let changed = false
  const out = []
  for (let i = 0; i < parts.length; i++) {
    if (i % 2 === 0) { out.push(parts[i]); continue }
    const actual = String(actuals[(i - 1) / 2] || '').trim()
      .toLowerCase()
    const after = parts[i + 1] || ''
    const pair = (actual === 'one' && /^\s+another\b/i.test(after))
      ? 'another'
      : (actual === 'each' && /^\s+other\b/i.test(after)) ? 'other'
      : null
    if (pair) {
      out.push('[đại từ tương hỗ]')
      parts[i + 1] = after.replace(
        new RegExp(`^\\s+${pair}\\b`, 'i'), '')
      changed = true
    } else {
      out.push(`[${parts[i]}]`)
    }
  }
  return changed ? out.join('') : display
}
// Tính từ bổ nghĩa đơn đứng trong cụm danh từ (đầu cụm nằm ngoài
// slot): "[large] companies", "in [nearby] cafes", "[Safer]
// junctions", "of [suburban] areas", "[accurate] warnings". Chip
// cụm danh từ cho riêng từ bổ nghĩa này dạy sai loại cụm; danh từ
// bổ nghĩa thật ("[school] games", "[climate] pressures") không
// nằm trong danh sách nên giữ chip cụm danh từ.
const MODIFIER_ADJECTIVES = new Set(['large', 'small', 'long', 'short',
  'high', 'low', 'nearby', 'suburban', 'urban', 'rural', 'accurate',
  'safer', 'safe', 'older', 'younger', 'smaller', 'larger', 'wider',
  'broader', 'shorter', 'longer', 'weaker', 'stronger', 'newer',
  'poorer', 'richer', 'earlier', 'later', 'everyday', 'elite',
  'extreme', 'fresh', 'poor', 'busy', 'senior', 'junior', 'human',
  'mobile', 'diverse', 'familiar', 'unfamiliar', 'complex', 'popular',
  'remote', 'heavy', 'rigid', 'extra', 'further', 'online', 'offline',
  'digital', 'local', 'global', 'public', 'private', 'modern',
  'traditional', 'formal', 'informal', 'professional', 'personal',
  'physical', 'academic', 'social', 'economic', 'cognitive',
  'efficient', 'effective', 'essential', 'important', 'significant',
  'practical', 'suitable', 'appropriate', 'necessary', 'possible',
  'available', 'accessible', 'affordable', 'dangerous', 'serious',
  'severe', 'strict', 'fair', 'harsh', 'lenient', 'specific',
  'general', 'particular', 'voluntary', 'mandatory', 'optional',
  'isolated', 'outdoor', 'indoor', 'conventional', 'brief', 'written',
  'selected', 'verified', 'identical', 'underused', 'repeated',
  'targeted', 'shared', 'expanding', 'growing', 'rising', 'falling',
  'existing', 'remaining', 'following', 'developing', 'demanding',
  'polluting', 'realistic', 'positive', 'negative', 'manageable',
  'sufficient', 'indispensable', 'powerful', 'meaningful', 'genuine',
  'unpleasant', 'responsible', 'aware', 'ready', 'full', 'empty',
  'similar', 'different', 'certain', 'likely', 'easy', 'difficult',
  'hard', 'strong', 'weak', 'good', 'bad', 'young', 'old', 'new',
  'free', 'clear', 'simple', 'compulsory', 'specialised', 'specialized',
  'prohibited', 'predetermined', 'gendered', 'vocational', 'punitive',
  'deliberate', 'persistent', 'maximum', 'minimum', 'mere', 'main',
  'major', 'minor', 'whole', 'entire', 'various', 'numerous',
  'beautiful', 'legitimate', 'worthless', 'easier', 'potential',
  'visible', 'worthwhile', 'unsuitable', 'alive', 'healthy',
  'beneficial', 'harmful', 'useful', 'valuable', 'reliable',
  'consistent', 'responsive', 'tangible', 'lasting', 'comprehensive',
  'fundamental', 'sensible', 'immediate', 'prior', 'previous',
  'current', 'recent', 'future', 'past', 'present', 'absent',
  'fossil', 'peak', 'core', 'top', 'key', 'central', 'basic',
  'advanced', 'technical', 'clinical', 'corporate', 'commercial',
  'industrial', 'agricultural', 'environmental', 'international',
  'national', 'regional', 'domestic', 'foreign', 'native', 'elderly',
  'teenage', 'adult', 'childish', 'mature', 'skilled', 'trained',
  'qualified', 'experienced', 'independent', 'dependent', 'separate',
  'single', 'double', 'total', 'overall', 'average', 'typical',
  'common', 'rare', 'usual', 'normal', 'regular', 'frequent',
  'constant', 'continuous', 'gradual', 'rapid', 'sudden', 'steady',
  'stable', 'secure', 'vulnerable', 'sensitive', 'flexible',
  'creative', 'active', 'passive', 'direct', 'indirect', 'equal',
  'unequal', 'balanced', 'mixed', 'pure', 'raw', 'processed',
  'natural', 'artificial', 'synthetic', 'organic', 'chemical',
  'electric', 'electronic', 'mechanical', 'automatic', 'manual',
  'visual', 'audio', 'written', 'spoken', 'verbal', 'nonverbal',
  'first', 'second', 'third', 'fourth', 'fifth', 'final', 'initial',
  'primary', 'secondary', 'higher', 'lower', 'upper', 'inner',
  'outer', 'front', 'back', 'left', 'right', 'central',
  'moderate', 'fake', 'perfect', 'broad', 'vast', 'adequate',
  'fast', 'risky',
  'inadequate', 'marine', 'reputational', 'influential', 'underground',
  'unmet', 'postgraduate', 'former', 'uncertain', 'proven',
  'specialist', 'western', 'deep', 'lengthy', 'quiet', 'scarce',
  // Standard đứng trước danh từ đầu cụm là tính từ bổ nghĩa
  // ("[Standard] products make…"), không phải danh từ bổ nghĩa;
  // standard làm danh từ chính ("a clear [standard] against…")
  // không qua guard bổ nghĩa vì từ theo sau không phải đầu cụm.
  'standard'])
const CARDINAL_NUMERALS = new Set(['one', 'two', 'three', 'four',
  'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve',
  'twenty', 'thirty', 'forty', 'fifty', 'hundred', 'thousand',
  'million', 'billion', 'trillion'])
const QUANTIFIER_MODIFIERS = new Set(['little', 'enough', 'much',
  'many', 'few', 'several', 'some', 'any', 'no', 'each', 'every',
  'all', 'both', 'other', 'another', 'more', 'most', 'less', 'least'])
export function makeFrame(pattern, en = '') {
  let display = flattenNestedSlots(String(pattern || ''))
  const sentence = String(en || '')
  display = fixMetaFormula(display, sentence)
  // Quy chiếu quan điểm bịa, mệnh đề phụ bỏ chủ ngữ trước vế and, và
  // for example/for instance chen giữa bị dời xuống cuối khung: đối
  // chiếu cả ba với câu mẫu trước các biến đổi segment khác.
  display = fixInventedAttribution(display, sentence)
  display = fixRejectedBecauseColon(display, sentence)
  display = fixInventedRetaining(display, sentence)
  display = fixInventedWhAnchor(display, sentence)
  display = fixCoordinatedSubordinateClause(display, sentence)
  display = fixParentheticalExample(display, sentence)
  // Đối chiếu because/because of với câu mẫu: frame ghi "because [lý do]"
  // nhưng câu là "because of + cụm danh từ" (hoặc ngược lại) thì sửa
  // pattern hiển thị và loại slot theo câu thật, không dạy sai cấu trúc.
  if (/\bbecause\s*\[/i.test(display) && !/\bbecause of\s*\[/i.test(display)
      && /\bbecause of\b/i.test(sentence)
      && !/\bbecause\s+(?!of\b)[a-z]/i.test(sentence)) {
    display = display.replace(/\bbecause(\s*)\[/i, 'because of$1[')
  } else if (/\bbecause of\s*\[/i.test(display)
      && /\bbecause\s+(?!of\b)[a-z]/i.test(sentence)
      && !/\bbecause of\b/i.test(sentence)) {
    display = display.replace(/\bbecause of(\s*)\[/i, 'because$1[')
  }
  // Vị trí however (đầu câu 2 / sau dấu chấm phẩy / giữa câu sau chủ
  // ngữ): formula gốc ghi "+ however [vế đối lập]" cho cả ba, sửa
  // pattern hiển thị theo trật tự và loại cụm thật của câu mẫu.
  display = fixHoweverFrame(display, sentence)
  // Sửa các lớp suy diễn sai đối chiếu với câu mẫu thật: wh- gián
  // tiếp/giới từ + which, so/so that trùng, by + V-ing giả, lượng từ
  // "more than + số", và khung gộp hai câu thành một cấu trúc.
  display = fixWhSegments(display, sentence)
  display = fixSoDuplicate(display, sentence)
  display = fixFakeByGerund(display, sentence)
  if (/\bmore than\s+(?:\d|half\b|a quarter\b)/i.test(sentence)
      && /\bthan\s*\[đối tượng so sánh\]/.test(display)) {
    display = display.replace(/\bthan(\s*)\[đối tượng so sánh\]/,
      'more than$1[số lượng]')
  }
  display = markMultiSentenceFrame(display, sentence)
  // therefore giữa câu, mệnh đề chính của Câu 2/3, và even when/if:
  // ba lớp khung dạy thiếu/sai vị trí so với câu mẫu (xem từng helper).
  display = fixThereforeFrame(display, sentence)
  display = fixMultiSentenceMainClause(display, sentence)
  display = fixMedialHoweverSentence(display, sentence)
  display = fixEvenAnchors(display, sentence)
  display = fixEvenWhenGerundSubject(display, sentence)
  display = fixNestedSegments(display, sentence)
  display = fixWhileGerundSubject(display, sentence)
  display = fixRelativeByGerund(display, sentence)
  // Từ nối cố định For example/On balance, thứ tự
  // advantages/disadvantages theo lập trường, động từ reaches và
  // cấu trúc make + NP + tính từ bổ ngữ: đối chiếu span thật trong
  // câu mẫu, không để slot danh từ/nội dung nuốt các cấu trúc này.
  display = fixFixedLinkerSlots(display, sentence)
  display = fixAdvantagesOrder(display, sentence)
  display = fixReachesSlots(display, sentence)
  display = splitMakeAndReachesSlots(display, sentence)
  display = restoreThenToday(display, sentence)
  // Round 34: particle/giới từ cố định và mục liệt kê bị slot
  // nuốt, slot ma căn chỉnh rỗng (xem từng helper).
  display = restoreEssentialParticles(display, sentence)
  display = restoreListItem(display, sentence)
  // Round 36 (D): far trước so sánh và đại từ tương hỗ bị slot
  // nuốt/cắt đôi (xem từng helper).
  display = restoreDegreeFar(display, sentence)
  display = mergeReciprocalSlot(display, sentence)
  display = dropEmptyAlignedSlots(display, sentence)
  let alignedActuals = alignedSlotTexts(display, sentence)
  if (alignedActuals
      && alignedActuals.length !== (display.match(/\[/g) || []).length) {
    alignedActuals = null
  }
  const slots = []
  let prevEnd = 0
  let enCursor = 0
  // Parser ngoặc cân bằng thay regex [^\]]+: slot lồng nhau còn sót
  // (nếu flatten chưa tách được) không bị cắt cụt ở dấu ] đầu tiên.
  let rebuilt = ''
  for (let offset = 0; offset < display.length;) {
    if (display[offset] !== '[') { rebuilt += display[offset++]; continue }
    let depth = 0, end = -1
    for (let j = offset; j < display.length; j++) {
      if (display[j] === '[') depth++
      else if (display[j] === ']') { depth--; if (depth === 0) { end = j; break } }
    }
    if (end < 0) { rebuilt += display[offset++]; continue }
    const label = display.slice(offset + 1, end)
    const preceding = display.slice(prevEnd, offset)
    const fullBefore = display.slice(0, offset)
    prevEnd = end + 1
    let labelVi = label
    const precWord = (preceding.trim().toLowerCase()
      .match(/[a-z][a-z'-]*$/) || [''])[0]
    // Giới từ kép: "At [cụm giới từ chỉ bối cảnh]" / "From [cụm giới từ…]"
    // -> slot sau giới từ là cụm danh từ; đổi nhãn trong pattern hiển thị
    // cho khớp (At từng bị sót khỏi danh sách nên còn nguyên giới từ kép).
    if ((PREPOSITION_WORDS.has(precWord) || precWord === 'to')
        && /^cụm giới từ/i.test(labelVi)) {
      labelVi = labelVi.replace(/^cụm giới từ/i, 'cụm danh từ')
    }
    const found = complementAfterAnchor(sentence, preceding, enCursor)
    enCursor = found.cursor
    const following = display.slice(end + 1)
    let type = slotTypeFor(labelVi, preceding, fullBefore, sentence,
      found.complement, following, found.start)
    // Nhãn rỗng sau dấu hai chấm ("[cụm danh từ chủ ngữ: ]"): complement
    // thật là cụm V-ing tân ngữ của disagree/agree with, hoặc cụm V-ing
    // làm chủ ngữ sau that — không phải cụm danh từ chủ ngữ trống.
    if (!labelVi.trim() || /:\s*$/.test(labelVi)) {
      const compFirst = complementTokens(found.complement)[0] || ''
      const gerund = compFirst.endsWith('ing') && compFirst.length > 4
      const precLow = preceding.trim().toLowerCase()
      if (gerund && /disagree with$/.test(precLow)) {
        labelVi = 'hành động bị phản đối'; type = 'verb_ing'
      } else if (gerund && /agree with$/.test(precLow)) {
        labelVi = 'hành động được ủng hộ'; type = 'verb_ing'
      } else if (gerund && /\bthat$/.test(precLow)) {
        labelVi = 'cụm V-ing làm chủ ngữ: hành động được nêu'
        type = 'verb_ing'
      } else if (gerund) {
        labelVi = 'hành động (V-ing)'; type = 'verb_ing'
      } else {
        labelVi = labelVi.replace(/:\s*$/, '').trim() || 'nội dung được nêu'
      }
    }
    // than + mệnh đề/V-ing/cụm động từ không phải "đối tượng so
    // sánh" dạng cụm danh từ ("than offenders can…", "than it really
    // is", "better than having…", "would rather … than do…"): nhãn
    // slot phải nói đúng loại complement thật đã phân loại ở trên.
    if (precWord === 'than' && /^đối tượng so sánh$/i.test(labelVi.trim())) {
      if (type === 'clause') {
        labelVi = 'mệnh đề so sánh: chủ ngữ + động từ'
      } else if (type === 'verb_ing') {
        labelVi = 'cụm V-ing làm đối tượng so sánh'
      } else if (type === 'verb_phrase' || type === 'bare_infinitive') {
        labelVi = 'cụm động từ nguyên thể làm đối tượng so sánh'
      } else if (type === 'prepositional_phrase') {
        labelVi = 'cụm giới từ làm đối tượng so sánh'
      } else if (type === 'adverbial') {
        labelVi = 'trạng ngữ so sánh'
      }
    }
    // while + V-ing/tính từ/cụm giới từ là dạng rút gọn dùng chung
    // chủ ngữ, không phải mệnh đề đầy đủ ("while protecting…",
    // "while still experiencing…"): nhãn slot ghi rõ dạng rút gọn
    // kể cả khi nhãn gốc chỉ là nhãn nội dung.
    if (precWord === 'while' && type === 'verb_ing'
        && !/v-ing/i.test(labelVi)) {
      labelVi = `cụm V-ing rút gọn: ${labelVi.replace(/^mệnh đề\s*/i, '')}`
    } else if (precWord === 'while'
        && ['adjective_phrase', 'prepositional_phrase'].includes(type)
        && /^mệnh đề/i.test(labelVi)) {
      labelVi = `cụm rút gọn: ${labelVi.replace(/^mệnh đề\s*/i, '')}`
    }
    // Nhãn slot phải khớp loại thật: but + NP không phải "vế",
    // while + V-ing rút gọn không phải mệnh đề đầy đủ, think/believe
    // + quan điểm là mệnh đề, however + tính từ là nhượng bộ.
    if (/^mệnh đề đối chiếu/.test(labelVi)
        && /(làm chủ ngữ|chủ ngữ riêng)/.test(labelVi)) {
      // while + cụm V-ing làm chủ ngữ + động từ chính là mệnh đề đầy
      // đủ, chip loại cụm không được ghi V-ing rút gọn.
      type = 'clause'
    } else if (type === 'noun_phrase' && /^mệnh đề/i.test(labelVi)) {
      // Span thật căn chỉnh chỉ là bổ nghĩa/tân ngữ thì không ghi
      // chủ ngữ: "argue that [government] support for [retirees] is…"
      // — government bổ nghĩa cho danh từ support (động từ is đứng
      // sau cả cụm), không phải chủ ngữ của mệnh đề that. Dấu hiệu:
      // từ ngay sau slot là danh từ đầu cụm, rồi tới (giới từ + slot)
      // + động từ hữu hạn/trợ động từ. Slot đứng ngay sau động từ
      // chuyển tiếp hữu hạn là tân ngữ của động từ đó.
      const modifierHead = following.trimStart().match(
        /^([a-z][a-z'-]*)\s+(?:(?:for|of|in|on|to|with|from)\s+\[[^\]]+\]\s+)?(is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/i)
      // Căn chỉnh toàn khung có thể hỏng vì một literal cuối lệch
      // ("…savings working [nội dung]." vs "during working life"):
      // span dự phòng là các từ trong complement sau anchor đứng
      // ngay trước danh từ đầu cụm ở phía sau slot.
      let actual = alignedActuals ? alignedActuals[slots.length] : null
      if (!actual && modifierHead) {
        const compWords = complementTokens(found.complement || '')
        const headAt = compWords.slice(0, 3).indexOf(modifierHead[1])
        if (headAt >= 1) actual = compWords.slice(0, headAt).join(' ')
      }
      const actualWords = complementTokens(actual || '')
      const precTransitive = isFiniteVerb(precWord)
        && !AUXILIARY_WORDS.has(precWord)
        && [precWord, precWord.replace(/ies$/, 'y'),
          precWord.replace(/es$/, ''), precWord.replace(/s$/, '')]
          .some(stem => BASE_VERBS.has(stem))
      if (actual && actualWords.length >= 1 && actualWords.length <= 2
          && !DETERMINER_WORDS.has(actualWords[0])
          && modifierHead && !AUXILIARY_WORDS.has(modifierHead[1])
          && !PREPOSITION_WORDS.has(modifierHead[1])
          && !ADVERB_WORDS.has(modifierHead[1])
          && !/(ly)$/.test(modifierHead[1])
          && !['generally', 'never', 'still', 'also', 'often', 'always',
            'usually', 'rarely', 'frequently', 'typically']
            .includes(modifierHead[1])) {
        const lastActual = actualWords[actualWords.length - 1]
        if (KNOWN_ADJECTIVES.has(lastActual) || MAKE_ADJECTIVES.has(lastActual)
            || ['common', 'past', 'broader', 'wider', 'basic', 'local',
              'public', 'social', 'general', 'special', 'main']
              .includes(lastActual)
            || /(ous|ive|al|ic|able|ible|ful|less|ary)$/
              .test(lastActual)
            || lastActual.includes('-')) {
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ nghĩa'
        } else {
          labelVi = 'cụm danh từ bổ nghĩa'
        }
      } else if (precTransitive && actual) {
        labelVi = 'cụm danh từ tân ngữ'
      } else {
        // Slot chủ ngữ đứng trước động từ hữu hạn không phải mệnh đề:
        // "that [mệnh đề gốc] is…" -> chủ ngữ là cụm danh từ. Nhãn chỉ
        // có "mệnh đề" thì không để lại đuôi rỗng sau dấu hai chấm.
        const rest = labelVi.replace(/^mệnh đề\s*/i, '').trim()
        labelVi = rest ? `cụm danh từ chủ ngữ: ${rest}` : 'cụm danh từ chủ ngữ'
      }
    } else if (type === 'noun_phrase' && /^vế đối lập/i.test(labelVi)) {
      labelVi = labelVi.replace(/^vế đối lập/i,
        'cụm danh từ đối lập')
    } else if (type === 'verb_ing' && /mệnh đề/i.test(labelVi)) {
      labelVi = labelVi.replace(/mệnh đề/i, 'cụm V-ing rút gọn')
    } else if (type === 'clause' && /^vế đối lập/i.test(labelVi)) {
      labelVi = labelVi.replace(/^vế đối lập/i, 'mệnh đề đối lập')
    } else if (type === 'clause' && /^quan điểm/i.test(labelVi)) {
      labelVi = `mệnh đề ${labelVi}`
    } else if (type === 'adjective_phrase'
        && /^vế đối lập/i.test(labelVi)) {
      labelVi = 'tính từ nhượng bộ'
    }
    // Loại slot theo span thật căn chỉnh với câu mẫu + ngữ cảnh
    // trong pattern. Các lớp từng bị gán sai: whether/although/wh-
    // + chủ ngữ NP bị ghi mệnh đề/câu hỏi gián tiếp, tính từ bị ghi
    // chủ ngữ, tân ngữ của giới từ bị ghi chủ ngữ, tân ngữ
    // tasks/methods/materials và tính từ realistic bị ghi nội dung.
    {
      const actual = alignedActuals ? alignedActuals[slots.length] : null
      const actualWords = complementTokens(actual || '')
      const followTrim = following.trimStart()
      const followWords = /^[A-Za-z]/.test(followTrim)
        ? complementTokens(followTrim) : []
      const followWord = followWords[0] || ''
      const isVerbWord = w => !!w && (AUXILIARY_WORDS.has(w)
        || ['should', 'can', 'could', 'may', 'might', 'must', 'will',
          'would', 'shall', 'cannot'].includes(w)
        || isFiniteVerb(w) || BASE_VERBS.has(w)
        || ['allocated', 'brings', 'reduces', 'directs', 'depicts',
          'shifts', 'handles', 'differ', 'favours', 'favors', 'knows',
          'suits', 'benefits', 'serves', 'remains', 'outweighs',
          'understands', 'enjoy', 'enjoys', 'become', 'becomes',
          'lack', 'lacks'].includes(w))
      const verbAfterAdv = (ADVERB_WORDS.has(followWord)
        || ['often', 'sometimes', 'usually', 'generally', 'typically',
          'frequently', 'rarely', 'always', 'still', 'actually',
          'mainly'].includes(followWord) || /ly$/.test(followWord))
        ? followWords[1] || '' : followWord
      const isAdjectiveWord = w => !!w && (KNOWN_ADJECTIVES.has(w)
        || MAKE_ADJECTIVES.has(w))
        && !DETERMINER_WORDS.has(w)
      const subjectLabel = /^(chủ ngữ|chủ thể)(?=\s|:|\d|$)/i.test(labelVi)
      const corePrep = ['in', 'on', 'at', 'for', 'with', 'from', 'of',
        'to', 'by', 'about', 'through', 'during', 'under', 'over',
        'against', 'between', 'among', 'into', 'across', 'without',
        'within', 'beyond'].includes(precWord)
      // whether/although/how/what/when/where/why + slot + động từ
      // (hoặc danh từ đầu, phối hợp or/and, such as, who, cụm giới
      // từ) ở ngoài slot: slot chỉ là chủ ngữ NP/tính từ của mệnh
      // đề đó, không phải cả mệnh đề/câu hỏi gián tiếp. Slot là cả
      // mệnh đề thật thì phần theo sau là dấu chấm/phẩy mệnh đề
      // chính, không khớp các mẫu này.
      const subordinateHead = ['whether', 'although', 'how', 'what',
        'when', 'where', 'why', 'who'].includes(precWord)
      const followSegment = followTrim.split(/[.;]/)[0]
      const subjectTrigger = subordinateHead && (
        isVerbWord(verbAfterAdv)
        || /^or\s+\[[^\]]+\]\s+[A-Za-z]/.test(followTrim)
          && isVerbWord(complementTokens(
            followTrim.replace(/^or\s+\[[^\]]+\]\s+/, ''))[0])
        || /^or\s+[a-z-]+(?:\s+[a-z-]+)?\s+(?:should|can|could|may|might|must|will|would|is|are|was|were)\b/i
          .test(followTrim)
        || /^,\s*\[[^\]]+\]\s+or\s+\[[^\]]+\]\s+[A-Za-z]/.test(followTrim)
        || /^and\s+[a-z-]+\s+(?:depend|depends|remain|remains|are|is|was|were|can|could|should|will|would)\b/i
          .test(followTrim)
        || /^such as\b[^.;]*\b(?:remain|remains|are|is|was|were|can|could|should|will|would)\b/i
          .test(followSegment)
        || /^who\b[^.;]*\b(?:benefit|benefits|need|needs|are|is|can|could|should|will|would)\b/i
          .test(followSegment)
        || /^,\s*(?:which|who)\b[^.;]*,\s*(?:is|are|was|were|can|could|should|will|would)\b/i
          .test(followSegment)
        || (/^(?:of|in)\b/i.test(followTrim)
          && (!actual || (actualWords.length >= 1
            && actualWords.length <= 4))
          && /\b(?:is|are|was|were|will|would|can|could|should)\b/i
            .test(followSegment))
        || (/^(mệnh đề|câu hỏi gián tiếp)/i.test(labelVi)
          && /^[a-z-]+\s+(?:is|are|was|were|should|can|could|may|might|must|will|would|proceeds|proceed)\b/i
            .test(followTrim))
        || (actualWords.length >= 1 && actualWords.length <= 2
          && followWord && !PREPOSITION_WORDS.has(followWord)
          && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'when', 'where', 'while', 'because', 'if'].includes(followWord)
          && !isVerbWord(followWord)
          && (isAdjectiveWord(actualWords[actualWords.length - 1])
            || actualWords.length === 1)))
      // Span thật (hoặc complement sau anchor khi căn chỉnh toàn khung
      // hỏng) để sửa các nhãn không thể đúng theo ngữ cảnh:
      // - nhãn tính từ bổ nghĩa/bổ ngữ luôn chip cụm tính từ;
      // - sau đại từ chủ ngữ/who, slot bắt đầu bằng động từ là cụm động
      //   từ chính của mệnh đề đó ("they [feed] can…", "who [misses a
      //   deadline] can…"), không bao giờ là cụm danh từ chủ ngữ;
      // - ngay sau động từ chuyển tiếp hữu hạn/V-ing ("that damages
      //   [the environment]", "because reducing [financial barriers]
      //   can…"), slot NP là tân ngữ, không phải chủ ngữ;
      // - [nội dung] chỉ chip mệnh đề đầy đủ khi chính span có bằng
      //   chứng mệnh đề (that/wh-/liên từ phụ thuộc, đại từ chủ ngữ +
      //   động từ, hoặc S + V nằm trong span); động từ nằm ngoài slot
      //   trong pattern ("believe [their future] depends…", "consider
      //   [the communication] and…", "before [university]") thì slot
      //   là cụm danh từ/tính từ/nội dung theo span thật.
      const spanText = actual || found.complement || ''
      const spanWords = complementTokens(spanText)
      const spanVerbAt = (ADVERB_WORDS.has(spanWords[0])
        || ['once', 'later', 'still', 'often', 'already', 'just']
          .includes(spanWords[0]) || /ly$/.test(spanWords[0] || '')) ? 1 : 0
      const spanVerb = spanWords[spanVerbAt] || ''
      const spanStartsVerb = !!spanVerb && (isVerbWord(spanVerb)
        || ['excel', 'stress', 'arrange', 'sort', 'rents', 'fears',
          'chose', 'earns', 'assigns', 'misses', 'feed', 'checks',
          'viewed', 'spend', 'spends'].includes(spanVerb))
      const subjectLabelish = /^(chủ ngữ|chủ thể|cụm danh từ chủ ngữ)(?=\s|:|$)/i
        .test(labelVi)
      const afterPronounOrWho = SUBJECT_PRONOUNS.has(precWord)
        || precWord === 'who'
      const stemCandidates = w => [w, w.replace(/ies$/, 'y'),
        w.replace(/es$/, ''), w.replace(/s$/, ''), w.replace(/ing$/, ''),
        w.replace(/ing$/, 'e'), w.replace(/([a-z])\1ing$/, '$1')]
      const precFiniteTransitive = isFiniteVerb(precWord)
        && !AUXILIARY_WORDS.has(precWord)
        && stemCandidates(precWord).some(stem => BASE_VERBS.has(stem))
      const GERUND_TRANSITIVE = new Set(['reducing', 'changing', 'adding',
        'maintaining', 'sponsoring', 'testing', 'receiving', 'using',
        'avoiding', 'solving', 'raising', 'choosing', 'helping',
        'promoting', 'allowing', 'considering', 'moving', 'entering',
        'increasing', 'lacking', 'taxing', 'spending', 'sharing',
        'facing', 'sending', 'seeking', 'watching', 'protecting',
        'carrying', 'replacing', 'leaving', 'taking', 'diverting',
        'extending', 'assuming', 'learning', 'keeping', 'making',
        'creating', 'providing', 'supporting', 'improving', 'enforcing',
        'investing', 'meeting', 'shifting', 'tracing', 'requiring',
        'allowing', 'encouraging', 'preventing', 'developing'])
      const precGerundTransitive = GERUND_TRANSITIVE.has(precWord)
      const gerundObjectContext = DETERMINER_WORDS.has(spanWords[0])
        || /(?:^|[\s,;:])(?:because|although|while|when|and|but|that)\s+[a-z-]+ing\s*$/i
          .test(preceding.trim())
        || preceding.trim().toLowerCase() === precWord
      const spanIsNP = spanWords.length > 0 && !spanStartsVerb
        && !SUBJECT_PRONOUNS.has(spanWords[0])
        && !PREPOSITION_WORDS.has(spanWords[0])
      const contentClause = labelVi.trim() === 'nội dung' && type === 'clause'
      const clauseEvidence = (() => {
        if (!actual || !actualWords.length) return false
        const w = actualWords
        if (['that', 'whether', 'who', 'which', 'what', 'when', 'where',
          'why', 'how', 'because', 'although', 'if', 'while', 'since',
          'unless', 'whereas'].includes(w[0])) {
          return w.length >= 3 && (isVerbWord(w[1])
            || SUBJECT_PRONOUNS.has(w[1]) || DETERMINER_WORDS.has(w[1]))
        }
        if (SUBJECT_PRONOUNS.has(w[0])) {
          return isVerbWord(w[1]) || isVerbWord(w[2])
        }
        const verbAt = w.findIndex((word, i) => i >= 1 && i <= 6
          && (AUXILIARY_WORDS.has(word)
            || ['should', 'can', 'could', 'may', 'might', 'must', 'will',
              'would', 'shall', 'cannot'].includes(word)
            || isFiniteVerb(word)
            || (BASE_VERBS.has(word) && /s$/.test(w[i - 1]))))
        return verbAt >= 1 && !isVerbWord(verbAfterAdv)
          && !/^(and|or)\s+\[/.test(followTrim)
      })()
      if (/^tính từ (bổ nghĩa|bổ ngữ)/i.test(labelVi)) {
        type = 'adjective_phrase'
      } else if (subjectLabelish && afterPronounOrWho
          && spanWords.length === 1
          && (ADVERB_WORDS.has(spanWords[0])
            || ['once', 'later', 'still', 'often'].includes(spanWords[0]))
          && (isVerbWord(followWord) || /(ed|en)$/.test(followWord)
            || ['chose', 'took', 'went', 'came', 'gave', 'made']
              .includes(followWord))) {
        // who [once] viewed… / who [later] earns…: slot chỉ là trạng
        // từ, động từ nằm ngoài slot — không phải chủ ngữ.
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if ((subjectLabelish || /^mệnh đề/i.test(labelVi))
          && afterPronounOrWho && spanStartsVerb
          && (subjectLabelish || isVerbWord(verbAfterAdv)
            || /^[.,;:]/.test(followTrim) || !followTrim)) {
        type = 'verb_phrase'
        const content = labelVi.split(':').slice(1).join(':').trim()
          .replace(/^cụm danh từ chủ ngữ:\s*/i, '')
        labelVi = /^[A-Za-z][A-Za-z' -]+$/.test(content)
          ? `cụm động từ chính: ${content}` : 'cụm động từ chính'
      } else if (subjectLabelish && spanIsNP
          && (precFiniteTransitive
            || (precGerundTransitive && gerundObjectContext))) {
        type = 'noun_phrase'
        labelVi = precGerundTransitive && !precFiniteTransitive
          ? 'cụm danh từ tân ngữ của cụm V-ing' : 'cụm danh từ tân ngữ'
      } else if (contentClause && !clauseEvidence) {
        const first = spanWords[0] || ''
        if (spanWords.length === 1 && (isAdjectiveWord(first)
            || /(ed|en|er|est)$/.test(first)
            || ['trapped', 'wider', 'better', 'worse'].includes(first))) {
          type = 'adjective_phrase'
        } else if (first.endsWith('ing') && first.length > 4) {
          type = 'verb_ing'
        } else if (spanIsNP && actual) {
          type = 'noun_phrase'
        } else {
          type = 'content'
        }
      } else if (subjectTrigger && !/bổ nghĩa|tân ngữ/.test(labelVi)
          && !(actualWords.length <= 3 && actualWords.length >= 2
            && isVerbWord(actualWords[1])
            && !isVerbWord(verbAfterAdv))) {
        const lastActual = actualWords[actualWords.length - 1] || ''
        if (actual && actualWords.length <= 2
            && isAdjectiveWord(lastActual)
            && (actualWords.length === 1
              || DETERMINER_WORDS.has(actualWords[0]))
            && !isVerbWord(verbAfterAdv)) {
          // whether [dangerous] or extreme sports should…,
          // whether [a potential] offender…, how [beautiful] they…
          type = 'adjective_phrase'
          labelVi = precWord === 'how'
            ? 'tính từ bổ ngữ' : 'tính từ bổ nghĩa'
        } else if (actual && actualWords[0]
            && actualWords[0].endsWith('ing')
            && actualWords[0].length > 4
            && !['morning', 'evening', 'thing'].includes(actualWords[0])) {
          type = 'verb_ing'
          labelVi = 'cụm V-ing làm chủ ngữ'
        } else {
          type = 'noun_phrase'
          const content = labelVi
            .replace(/^câu hỏi gián tiếp:\s*/i, '')
            .replace(/^mệnh đề\s*/i, '').trim()
          labelVi = !content || /^(chủ ngữ|chủ thể|nội dung|cụm danh từ chủ ngữ)$/i
            .test(content)
            ? 'cụm danh từ chủ ngữ'
            : `cụm danh từ chủ ngữ: ${content}`
        }
      } else if (subjectLabel && corePrep) {
        // Tân ngữ của giới từ không phải chủ ngữ, kể cả khi động từ
        // của mệnh đề chính đứng ngay sau slot ("in [secondary
        // schools] is worthwhile", "to [school] might notice…").
        type = 'noun_phrase'
        labelVi = 'cụm danh từ sau giới từ'
      } else if (subjectLabel && precWord === 'as' && actual
          && DETERMINER_WORDS.has(actualWords[0])) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ bổ ngữ sau as'
      } else if (actual && actualWords.length === 1
          && (isAdjectiveWord(actualWords[0])
            || ['alone', 'online', 'hard'].includes(actualWords[0]))
          && (subjectLabel || actualWords[0] === 'realistic'
            || /^(nội dung|mệnh đề)$/i.test(labelVi.trim())
            || /chủ ngữ|chủ thể/i.test(labelVi)
            || /\b(make|makes|making|made|is|are|was|were|be|been|become|becomes|remain|remains|seem|seems|find|finds|more|less|most|least)\b[^.;]*$/i
              .test(preceding))) {
        // Tính từ/trạng từ đơn bị ghi chủ ngữ hoặc nội dung:
        // making the test [compulsory], borrow books [online],
        // grants [alone] may…, make choices more [realistic],
        // [different] views, is [worthwhile].
        const word = actualWords[0]
        const adverbial = ['alone', 'online', 'hard'].includes(word)
          && !followWord
          || ['alone', 'online'].includes(word)
          || (word === 'hard' && /\bworking\s*$/i.test(preceding))
        if (adverbial) {
          type = 'adverbial'
          labelVi = 'trạng ngữ'
        } else {
          type = 'adjective_phrase'
          const complementContext = /\b(make|makes|making|made|is|are|was|were|be|been|become|becomes|remain|remains|seem|seems|find|finds|more|less|most|least)(?:\s+(?:generally|usually|often|typically|frequently|rarely|always|still|actually|mainly|increasingly|relatively))?\s*$/i
            .test(preceding.trim())
            || /\b(make|makes|making|made)\b[^[\].;]*$/i
              .test(fullBefore.replace(/\[[^\]]*\]/g, ' '))
          // Sau liên từ phụ thuộc, tính từ đứng trước đầu cụm chủ
          // ngữ là bổ nghĩa ("because [broad] restrictions can…"),
          // không phải bổ ngữ của make/is ở mệnh đề trước.
          labelVi = complementContext
              && !/^(because|when|while|although|if|since|unless|whereas)$/
                .test(precWord)
            ? 'tính từ bổ ngữ'
            : followWord ? 'tính từ bổ nghĩa' : 'tính từ'
        }
      } else if (actual && /^realistic\s+[a-z-]+$/i.test(actual.trim())
          && type === 'content') {
        // realistic + danh từ là cụm danh từ; realistic post-event
        // + use plans là hai tính từ bổ nghĩa cho danh từ theo sau.
        if (/post-event|long-term|short-term/i.test(actual)) {
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ nghĩa'
        } else {
          type = 'noun_phrase'
          labelVi = corePrep
            ? 'cụm danh từ sau giới từ' : 'cụm danh từ tân ngữ'
        }
      } else if (actual
          && /^(?:the\s+|a\s+|an\s+|their\s+|its\s+|these\s+|those\s+|digital\s+|eco-friendly\s+)?(tasks|methods|materials)$/i
            .test(actual.trim())
          && type === 'content') {
        // Tân ngữ tasks/methods/materials sau động từ/giới từ/phối
        // hợp (repeat [tasks], use eco-friendly [materials],
        // concepts and [methods]) là cụm danh từ, không phải nội
        // dung không loại.
        type = 'noun_phrase'
        labelVi = corePrep || precWord === 'among'
          ? 'cụm danh từ sau giới từ' : 'cụm danh từ tân ngữ'
      }
    }
    // Span thật một token: loại chip phải theo chính token đó và đầu
    // cụm nằm ngoài slot, không theo vị trí cú pháp của cả cụm chứa
    // nó. Lớp từng sai hàng loạt trong corpus:
    // - tính từ/số từ bổ nghĩa đơn trong cụm danh từ bị chip cụm danh
    //   từ ("in [nearby] cafes", "[large] companies", "[seven] days",
    //   "for [late-shift] workers", "[vehicle-free] days");
    // - động từ phối hợp đơn bị chip cụm danh từ ("check…, distinguish…
    //   and [relay] instructions");
    // - slot mệnh đề mà span chỉ là một token chủ ngữ phối hợp
    //   ("when [transmission] and balancing capacity keep…") không
    //   phải mệnh đề đầy đủ S + V;
    // - danh từ chủ ngữ đơn bị chip tính từ vì đuôi -en ("because
    //   [children] observe…") là cụm danh từ chủ ngữ;
    // - tính từ bổ nghĩa bị ghi trạng ngữ ("[online] study/courses").
    {
      const actual = alignedActuals ? alignedActuals[slots.length] : null
      const actualTrim = String(actual || '').trim()
      const single = /^[A-Za-z][A-Za-z'-]*$/.test(actualTrim)
        ? actualTrim.toLowerCase() : ''
      if (single) {
        const followTrim = following.trimStart()
        const followWords = /^[A-Za-z]/.test(followTrim)
          ? complementTokens(followTrim) : []
        const followWord = followWords[0] || ''
        const followStop = !followWord
          || PREPOSITION_WORDS.has(followWord)
          || AUXILIARY_WORDS.has(followWord)
          || DETERMINER_WORDS.has(followWord)
          || SUBJECT_PRONOUNS.has(followWord)
          || ['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'when', 'where', 'while', 'because', 'if', 'although',
            'since', 'unless', 'whereas', 'to', 'as', 'so', 'yet',
            'however', 'therefore', 'thus', 'nevertheless',
            'moreover', 'furthermore', 'instead', 'also', 'still',
            'only', 'even', 'rather', 'then', 'now', 'today',
            // Hậu bổ nghĩa/động từ sau đầu cụm thật, không phải đầu
            // cụm đứng sau slot bổ nghĩa: "[school] until 18",
            // "[children] whose families…", "[pollution] continues
            // to rise", "[people] unable to afford…", "[water] used
            // beyond…", "[intelligence] cannot be assessed".
            'until', 'whose', 'continues', 'unable', 'used']
            .includes(followWord)
          || (/ly$/.test(followWord)
            && !['family', 'supply', 'reply', 'assembly', 'anomaly',
              'monopoly', 'belly', 'ally', 'july'].includes(followWord))
        // Đầu cụm danh từ nằm ngoài slot: từ theo sau là danh từ
        // (thường số nhiều) hoặc danh từ đồng hình động từ mà động từ
        // thật đứng ngay sau nó ("online study enables…").
        const nounHeadAfter = !followStop
          && !(BASE_VERBS.has(followWord)
            && (DETERMINER_WORDS.has(followWords[1] || '')
              || SUBJECT_PRONOUNS.has(followWords[1] || '')))
          && !(isFiniteVerb(followWord) && !/s$/.test(followWord))
        const isModifierAdjective = MODIFIER_ADJECTIVES.has(single)
          || KNOWN_ADJECTIVES.has(single) || MAKE_ADJECTIVES.has(single)
          || single.includes('-')
          || (/(ous|ive|ical|ful|less|able|ible|al|ic|ary|ory|ant|ent)$/
            .test(single) && !NOUN_SUFFIX.test(single))
          || /(ed|en)$/.test(single) && nounHeadAfter
            && !['children', 'women', 'men', 'people'].includes(single)
        const verbAfter = !!followWord
          && (AUXILIARY_WORDS.has(followWord) || isFiniteVerb(followWord)
            || BASE_VERBS.has(followWord)
            || ['observe', 'learn', 'watch', 'lack', 'practise',
              'practice', 'start', 'spend', 'want', 'manage',
              'encounter', 'argue', 'raise', 'depend', 'depends',
              'matter', 'matters', 'remain', 'remains'].includes(followWord))
        // --- Round 25: token đơn trước đầu cụm / động từ phối hợp ---
        // Slot chỉ chứa từ bổ nghĩa đứng trước danh từ đầu cụm nằm
        // NGOÀI slot ("why [food] scraps and … belong", "because
        // [cross-border] risks now spread", "because [moderate] play
        // can…", "whether [art] classes such as… should…",
        // "[climate] change creates…") không phải cụm danh từ chủ
        // ngữ và không chip cụm danh từ: đầu cụm là từ cố định ngay
        // sau slot, động từ/modal/dấu phẩy/phối hợp đứng sau đầu cụm
        // đó mới là của cả cụm. Ngược lại "[education] opens a…",
        // "[sponsorship] helps fund…", "[income] limits what…",
        // "[suitability] depends on…" là chủ ngữ + động từ hữu hạn:
        // từ sau slot là động từ, tân ngữ/bổ ngữ của nó đứng tiếp
        // theo, nên không lật thành bổ nghĩa.
        const follow2 = followWords[1] || ''
        const afterHead = followWord
          ? followTrim.slice(followWord.length).trimStart() : ''
        const modalAux = ['can', 'could', 'should', 'will', 'would',
          'may', 'might', 'must', 'shall', 'is', 'are', 'was', 'were',
          'has', 'have', 'had', 'does', 'did', 'cannot']
        const headNextStrong = !follow2 || /^[,;.\[]/.test(afterHead)
          || ['and', 'or', 'such', 'who', 'which', 'that', 'now',
            'often', 'usually', 'generally', 'typically', 'frequently',
            'rarely', 'always', 'still', 'also', 'mainly', 'to',
            'before', 'after', 'when', 'while', 'because', 'if',
            'although', 'than', 'online', 'themselves', 'itself',
            ...modalAux].includes(follow2)
          || PREPOSITION_WORDS.has(follow2)
        const headNextBaseVerb = !!follow2 && (BASE_VERBS.has(follow2)
          || ['need', 'change', 'belong', 'spread', 'make', 'rise',
            'remain', 'reach', 'do', 'become', 'matter', 'depend',
            'give', 'keep', 'allow', 'create', 'provide', 'require',
            'support', 'help', 'lead', 'cause', 'ensure', 'avoid',
            'prevent', 'promote', 'encourage', 'observe', 'learn',
            'watch', 'practise', 'practice', 'want', 'manage',
            'encounter', 'raise'].includes(follow2))
        const finiteOnlyFollow = ['depends', 'falls', 'improves',
          'matters', 'happens', 'shifts', 'creates', 'prevents',
          'allows', 'makes', 'gives', 'affects', 'develops', 'opens',
          'helps', 'displaces', 'damages', 'orders', 'strains',
          'serves', 'remains', 'becomes', 'has', 'does']
          .includes(followWord)
        const followPluralHead = /s$/.test(followWord)
          && !/(ss|us|is)$/.test(followWord)
          && !['has', 'does', 'is', 'was', 'across', 'this', 'its',
            'always', 'perhaps', 'sometimes'].includes(followWord)
        const headHomograph = ['change', 'use', 'study', 'practice',
          'support', 'design', 'work', 'travel', 'play', 'form',
          'demand', 'supply', 'risk', 'value', 'view', 'experience',
          'influence', 'control', 'plan', 'hope', 'need', 'help',
          'answer', 'visit', 'move', 'approach', 'process', 'report',
          'benefit', 'exercise', 'research', 'care', 'news', 'waste',
          'trust', 'damage', 'funding', 'equipment', 'clothing',
          'size', 'table', 'transport', 'development', 'displacement',
          'local', 'theoretical', 'coaching', 'knowledge', 'training',
          'learning', 'teaching', 'spending', 'housing', 'building',
          'packaging', 'staffing', 'shopping', 'cooking', 'meaning',
          'space', 'session', 'book', 'resources', 'systems']
          .includes(followWord)
        const chainHead = /s$/.test(follow2)
          && (modalAux.includes(followWords[2] || '')
            || ['and', 'or'].includes(followWords[2] || '')
            || BASE_VERBS.has(followWords[2] || '')
            || isFiniteVerb(followWords[2] || ''))
        let preHeadModifier = false
        if (followWord && !followStop && !finiteOnlyFollow
            && !DETERMINER_WORDS.has(single)
            && !SUBJECT_PRONOUNS.has(single)
            && !AUXILIARY_WORDS.has(single)
            && !PREPOSITION_WORDS.has(single)
            // Đại từ phản thân/tân ngữ là đầu cụm, không bổ nghĩa
            // cho động từ theo sau ("by [itself] guarantee success").
            && !['itself', 'themselves', 'himself', 'herself',
              'myself', 'yourself', 'yourselves', 'ourselves', 'me',
              'him', 'her', 'us', 'them'].includes(single)) {
          if (followPluralHead) {
            preHeadModifier = headNextStrong
              || (headNextBaseVerb
                && !['helps', 'makes', 'lets'].includes(followWord))
          } else if (chainHead || /^[,;.\[]/.test(afterHead)) {
            preHeadModifier = true
          } else if (!BASE_VERBS.has(followWord) || headHomograph) {
            // Đầu cụm số ít: modal/động từ hữu hạn/phối hợp/dấu phẩy
            // ngay sau đầu cụm ("[moderate] play can", "[climate]
            // change creates/mainly/and", "[class] size makes",
            // "[road] design and", "[device] use displaces").
            // Chủ ngữ + động từ nguyên thể ("supporters argue that",
            // "students learn to", "families benefit from") không
            // thuộc mẫu này vì từ sau đầu cụm là that/to/giới từ.
            preHeadModifier = modalAux.includes(follow2)
              || isFiniteVerb(follow2)
              || ['and', 'or', 'mainly', 'now', 'often', 'still',
                'also', 'when', 'while', 'than'].includes(follow2)
              || (!BASE_VERBS.has(followWord) && headNextStrong)
              || (['support', 'practice'].includes(followWord)
                && headNextBaseVerb
                && ['and', 'or'].includes(precWord))
          }
        }
        let singleHandled = false
        if (precWord === 'how'
            && ['long', 'far', 'well', 'soon', 'often', 'much',
              'many', 'early', 'late'].includes(single)
            && (SUBJECT_PRONOUNS.has(followWord)
              || DETERMINER_WORDS.has(followWord)
              || followPluralHead || followWord === 'people')) {
          // "how [long] they watch", "how [far] individuals
          // progress", "how [well] people live": trạng từ mức độ,
          // không phải cụm danh từ chủ ngữ của mệnh đề how.
          type = 'adverbial'
          labelVi = 'trạng ngữ'
          singleHandled = true
        } else if ((['and', 'or'].includes(precWord)
              || (precWord === 'then'
                && /\b(can|could|may|might|must|should|will|would)\b/i
                  .test(fullBefore)))
            && BASE_VERBS.has(single) && !isModifierAdjective
            && !HOMOGRAPH_NOUNS.has(single)
            && followWord
            && (DETERMINER_WORDS.has(followWord)
              || SUBJECT_PRONOUNS.has(followWord)
              || followPluralHead
              || (!followStop && !BASE_VERBS.has(followWord))
              // Tân ngữ là danh từ đồng hình động từ + mệnh đề/giới
              // từ theo sau: "can reduce or [withdraw] support when
              // its priorities change" — withdraw là động từ phối
              // hợp, không phải danh từ bổ nghĩa cho support.
              || (headHomograph
                && ['when', 'while', 'if', 'because', 'although',
                  'unless', 'whereas'].includes(follow2)))
            && /,|\b(can|could|may|might|must|should|will|would|to)\b/i
              .test(fullBefore)
            && ['noun_phrase', 'content'].includes(type)) {
          // Động từ phối hợp dùng chung modal/to với động từ trước
          // ("can cause injuries and [endanger] rescuers", "can test
          // and [refine] ideas", "can then [refine] the design"):
          // cụm động từ chính, không chip cụm danh từ/nội dung.
          type = 'verb_phrase'
          labelVi = 'cụm động từ chính'
          singleHandled = true
        } else if (isModifierAdjective && type === 'noun_phrase'
            && (/^,\s+[A-Za-z][A-Za-z-]*\s+[A-Za-z]+s\b/.test(followTrim)
              || /^or\s+[A-Za-z][A-Za-z-]*\s+[A-Za-z]+s\b/i
                .test(followTrim))) {
          // Tính từ phối hợp dùng chung đầu cụm số nhiều ở cuối
          // ("without [long], crowded journeys", "whereas [complex]
          // or safety-critical skills justify…"): tính từ bổ nghĩa,
          // không chip cụm danh từ.
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ nghĩa'
          singleHandled = true
        } else if (preHeadModifier && type === 'noun_phrase'
            && !CARDINAL_NUMERALS.has(single)
            && !QUANTIFIER_MODIFIERS.has(single)
            && !/(?:'s|s')$/.test(single)
            && !isModifierAdjective
            && precWord !== 'at'
            && (['someone', 'everyone', 'anyone', 'somebody',
                'everybody', 'anybody', 'nobody'].includes(single)
              // Từ ngay sau slot không phải danh từ đầu cụm: slot là
              // đầu cụm thật, từ sau là động từ hữu hạn/nguyên thể,
              // phân từ, trạng từ/giới từ, tính từ bổ ngữ hoặc đại
              // từ ("[Taxation] contributes…", "[prison] reserved
              // for…", "[congestion] often depends…", "[penalty]
              // easy to…", "[someone] else/intended…", "[products]
              // people do not…", "[supervision] schools provide").
              // Gán "danh từ bổ nghĩa" ở đây dạy ngược cấu trúc; hạ
              // xuống nội dung / cụm danh từ chủ ngữ theo ngữ cảnh.
              || ['else', 'regardless', 'according', 'often',
                'usually', 'generally', 'typically', 'frequently',
                'rarely', 'always', 'still', 'also', 'mainly', 'now',
                'then', 'today', 'overall', 'better', 'themselves',
                'itself', 'himself', 'herself', 'myself', 'yourself',
                'yourselves', 'ourselves'].includes(followWord)
              || (followWord === 'people'
                && (AUXILIARY_WORDS.has(follow2)
                  || BASE_VERBS.has(follow2)))
              || (followWord === 'schools' && follow2 === 'provide'
                && precWord === 'and')
              || ['contributes', 'avoids', 'requires', 'seems',
                'feels', 'spreads', 'declines', 'passes', 'begins',
                'starts', 'eases', 'go', 'deteriorate', 'seem',
                'spread', 'decline', 'pass', 'ease', 'taught']
                .includes(followWord)
              || (BASE_VERBS.has(followWord) && !headHomograph
                && !['run', 'reform', 'hire', 'damage'].includes(
                  followWord))
              || (/(?:ed|en)$/.test(followWord)
                && (!follow2 || follow2 === 'to'
                  || PREPOSITION_WORDS.has(follow2)
                  || AUXILIARY_WORDS.has(follow2)
                  || BASE_VERBS.has(follow2)
                  || isFiniteVerb(follow2)
                  || /^[,;.]/.test(afterHead)))
              || (['showing', 'watching'].includes(followWord)
                && follow2)
              || ((KNOWN_ADJECTIVES.has(followWord)
                  || MODIFIER_ADJECTIVES.has(followWord)
                  || ['recognisable', 'recognizable'].includes(
                    followWord))
                && (!follow2 || follow2 === 'enough'
                  || follow2 === 'to'
                  || PREPOSITION_WORDS.has(follow2)
                  // "choice important [nội dung] to…": enough bị
                  // slot nuốt, tính từ vẫn là bổ ngữ sau đầu cụm.
                  || (['important', 'easy', 'recognisable',
                      'recognizable'].includes(followWord)
                    && new RegExp(`^${followWord}\\s*\\[`, 'i')
                      .test(followTrim)))))) {
          const subjectContext = !precWord
            || ['because', 'while', 'although', 'if', 'when',
              'whereas', 'unless', 'since', 'as', 'once', 'after', 'though',
              'before', 'that', 'so', 'but', 'yet'].includes(precWord)
            || (['someone', 'everyone', 'anyone'].includes(single)
              && (isFiniteVerb(followWord)
                || (followWord === 'else'
                  && (AUXILIARY_WORDS.has(follow2)
                    || isFiniteVerb(follow2)))))
          if (subjectContext
              && !['someone', 'everyone', 'anyone', 'somebody',
                'everybody', 'anybody', 'nobody'].includes(single)
              || (['someone', 'everyone', 'anyone'].includes(single)
                && subjectContext
                && !PREPOSITION_WORDS.has(precWord))) {
            type = 'noun_phrase'
            labelVi = 'cụm danh từ chủ ngữ'
          } else {
            type = 'content'
            labelVi = 'nội dung'
          }
          singleHandled = true
        } else if (preHeadModifier && type === 'noun_phrase') {
          if (CARDINAL_NUMERALS.has(single)) {
            type = 'content'
            labelVi = 'từ chỉ số lượng bổ nghĩa'
          } else if (QUANTIFIER_MODIFIERS.has(single)) {
            type = 'content'
            labelVi = 'từ chỉ lượng bổ nghĩa'
          } else if (/(?:'s|s')$/.test(single)) {
            type = 'content'
            labelVi = 'sở hữu cách bổ nghĩa'
          } else if (isModifierAdjective) {
            type = 'adjective_phrase'
            labelVi = 'tính từ bổ nghĩa'
          } else if (precWord === 'at') {
            // Tương tự guard at + NP trong check.js (chỉ cho phép
            // tính từ/sở hữu/số lượng bổ nghĩa sau at): giữ nguyên
            // nhãn/chip hiện tại cho danh từ bổ nghĩa sau at.
            // Residual này được báo cáo riêng.
          } else {
            // Gồm cả danh từ bổ nghĩa sau because ("because
            // [university] funding supports…", "because [art]
            // classes … should…"): slot chỉ là danh từ bổ nghĩa
            // của đầu cụm chủ ngữ nằm ngoài slot, chip content +
            // nhãn danh từ bổ nghĩa mới đúng; guard because trong
            // check.js nhận dạng này khi động từ hữu hạn của mệnh
            // đề lý do đứng sau trong pattern.
            type = 'content'
            labelVi = 'danh từ bổ nghĩa'
          }
          singleHandled = true
        }
        if (singleHandled) {
          // Đã xử lý ở khối round 25 trên.
        } else if (type === 'clause') {
          // Một token không bao giờ là mệnh đề đầy đủ S + V.
          if (/^(and|or)\b/i.test(followTrim)) {
            type = 'content'
            labelVi = 'chủ ngữ phối hợp: nội dung'
          } else if (verbAfter && !isModifierAdjective) {
            type = 'noun_phrase'
            labelVi = 'cụm danh từ chủ ngữ'
          } else {
            type = 'content'
            if (/mệnh đề/i.test(labelVi)) labelVi = 'nội dung'
          }
        } else if (type === 'adjective_phrase'
            && (verbAfter
              || ['children', 'women', 'men', 'people', 'genetics',
                'staff'].includes(single))
            && !isModifierAdjective
            && ['because', 'although', 'if', 'when', 'while', 'that',
              'since', 'unless', 'whereas', ''].includes(precWord)) {
          // "because [children] observe…": children là chủ ngữ, đuôi
          // -en không biến nó thành tính từ.
          type = 'noun_phrase'
          labelVi = 'cụm danh từ chủ ngữ'
        } else if (type === 'adverbial' && nounHeadAfter
            && isModifierAdjective) {
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ nghĩa'
        } else if (type === 'noun_phrase' && nounHeadAfter) {
          if (CARDINAL_NUMERALS.has(single)) {
            type = 'content'
            labelVi = 'từ chỉ số lượng bổ nghĩa'
          } else if (QUANTIFIER_MODIFIERS.has(single)) {
            type = 'content'
            labelVi = 'từ chỉ lượng bổ nghĩa'
          } else if (/(?:'s|s')$/.test(single)) {
            type = 'content'
            labelVi = 'sở hữu cách bổ nghĩa'
          } else if (['and', 'or'].includes(precWord)
              && (BASE_VERBS.has(single) || single === 'relay')
              && !isModifierAdjective
              && !HOMOGRAPH_NOUNS.has(single)
              && /,|\b(can|could|may|might|must|should|will|would|to)\b/i
                .test(fullBefore)) {
            type = 'verb_phrase'
            labelVi = 'cụm động từ chính'
          } else if (isModifierAdjective) {
            type = 'adjective_phrase'
            labelVi = 'tính từ bổ nghĩa'
          }
        } else if (type === 'noun_phrase' && isModifierAdjective
            && ['as', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
              'become', 'becomes', 'remain', 'remains', 'seem', 'seems',
              'feel', 'feels', 'more', 'less', 'most', 'least', 'very',
              'so', 'too', 'quite', 'rather'].includes(precWord)
            && (!followWord || AUXILIARY_WORDS.has(followWord)
              || /^[.,;:)]/.test(followTrim)
              || ['and', 'or', 'but', 'than', 'to', 'for', 'in', 'on',
                'at', 'with', 'from', 'because', 'although', 'while',
                'when', 'if'].includes(followWord))) {
          // Tính từ bổ ngữ đơn bị chip cụm danh từ ("classified as
          // [large] can have…", "is [online]").
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ ngữ'
        } else if (type === 'noun_phrase' && verbAfter
            && (ADVERB_WORDS.has(single)
              || ['then', 'now', 'today', 'often', 'sometimes',
                'usually', 'generally', 'typically', 'frequently',
                'rarely', 'always', 'once', 'later', 'earlier']
                .includes(single))) {
          type = 'adverbial'
          labelVi = 'trạng ngữ'
        }
      }
    }
    // Round 27: loại slot theo span thật cho các lớp còn sót.
    // - Trạng từ trần abroad/elsewhere (và overseas khi không bổ
    //   nghĩa cho danh từ theo sau) là trạng ngữ, không phải cụm
    //   danh từ/nội dung: "sending aid [abroad]", "shipments from
    //   [abroad]", "travel [abroad] because…", "live [elsewhere]".
    //   Overseas đứng trước danh từ đầu cụm ("[overseas] journeys")
    //   là tính từ bổ nghĩa.
    // - Sở hữu cách đơn đứng trước đầu cụm ("broaden [students']
    //   horizons", "a [country's] ability") là sở hữu cách bổ
    //   nghĩa, không phải [nội dung] chung chung.
    // - Tính từ ghép gạch nối trước danh từ ("[well-rounded]
    //   citizens", "[mixed-ability] classrooms") là tính từ bổ
    //   nghĩa kể cả khi slot gốc ghi nội dung.
    // - Tân ngữ của foster ("foster [community pride]") và cụm
    //   lượng từ sau too phối hợp với danh từ sau and ("receive too
    //   [little company] and help") là cụm danh từ tân ngữ.
    {
      const actual27 = alignedActuals ? alignedActuals[slots.length] : null
      const actualTrim27 = String(actual27 || '').trim()
        .replace(/[.,;:]+$/, '')
      const words27 = complementTokens(actualTrim27)
      const followWord27 = complementTokens(following.trimStart())[0] || ''
      const single27 = words27.length === 1 ? words27[0] : ''
      if (['abroad', 'elsewhere'].includes(single27)) {
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if (single27 === 'overseas') {
        if (followWord27 && !PREPOSITION_WORDS.has(followWord27)
            && !AUXILIARY_WORDS.has(followWord27)
            && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
              'when', 'while', 'because', 'if', 'although', 'to']
              .includes(followWord27)
            && !isFiniteVerb(followWord27)) {
          type = 'adjective_phrase'
          labelVi = 'tính từ bổ nghĩa'
        } else {
          type = 'adverbial'
          labelVi = 'trạng ngữ'
        }
      } else if (single27 && /(?:'s|s')$/.test(single27)
          && followWord27 && !AUXILIARY_WORDS.has(followWord27)
          && !PREPOSITION_WORDS.has(followWord27)) {
        type = 'content'
        labelVi = 'sở hữu cách bổ nghĩa'
      } else if (single27 && single27.includes('-')
          && followWord27 && !PREPOSITION_WORDS.has(followWord27)
          && !AUXILIARY_WORDS.has(followWord27)
          && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'when', 'while', 'because', 'if', 'although', 'to', 'as']
            .includes(followWord27)
          && !isFiniteVerb(followWord27)
          && (['content', 'noun_phrase'].includes(type)
            || (type === 'adjective_phrase'
              && labelVi === 'danh từ bổ nghĩa'))) {
        type = 'adjective_phrase'
        labelVi = 'tính từ bổ nghĩa'
      } else if (['foster', 'fosters', 'fostered'].includes(precWord)
          && actualTrim27 && words27.length <= 4
          && !PREPOSITION_WORDS.has(words27[0])
          && !SUBJECT_PRONOUNS.has(words27[0])) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ tân ngữ'
      } else if (precWord === 'too' && words27.length >= 2
          && ['little', 'much', 'many', 'few'].includes(words27[0])
          && /^and\s+[a-z]/i.test(following.trimStart())) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ tân ngữ'
      }
    }
    // Round 28: slot một token đứng ngay trước danh từ đầu cụm in
    // sẵn trong pattern là từ bổ nghĩa của đầu cụm đó, không phải
    // cụm danh từ/nội dung và không phải tính từ bổ ngữ:
    // "assess personality and [communication] skills directly"
    // (de104, chip cụm danh từ), "without harming [core]
    // operations, as…" (de17, nội dung), "both aviation and [car]
    // travel need…" (de15, chip cụm danh từ), "make [healthy]
    // choices difficult" / "their [genuine] strengths" (tính từ
    // bổ ngữ nhưng đứng trước đầu cụm nên là bổ nghĩa), "[Standard]
    // products make…" (tính từ, không phải danh từ bổ nghĩa),
    // "[school] transport" / "a [home] setting" (danh từ bổ nghĩa).
    // Guard chặt: đầu cụm là chữ in sẵn ngay sau slot (hoặc chuỗi
    // bổ nghĩa + đầu cụm: "[compact] urban living can…", "[broad]
    // public [slot]", "[scarce] research funding for…", phối hợp
    // "[specialist] or lower-priced products easier…"), sau đầu cụm
    // là động từ/modal/giới từ/phối hợp/dấu câu/slot; slot không
    // phải động từ nguyên thể/hữu hạn, từ hạn định, đại từ, lượng
    // từ hay sở hữu cách. Chủ ngữ + động từ ("[children] observe…",
    // "[critics] argue…") và động từ + tân ngữ ("can [reduce]
    // emissions") không lật vì từ theo sau là động từ hoặc chính
    // slot là động từ. Then/today một mình là trạng ngữ ("[Today],
    // more and more people…", "The patient [then] knows…"), và
    // at/from + home/school là cụm danh từ sau giới từ, không để
    // nhãn nội dung chung chung phủ chip cụm danh từ.
    {
      const actual28 = alignedActuals ? alignedActuals[slots.length] : null
      const single28 = /^[A-Za-z][A-Za-z'-]*$/
        .test(String(actual28 || '').trim())
        ? String(actual28).trim().toLowerCase() : ''
      if (['then', 'today'].includes(single28)) {
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if (single28 && ['home', 'school'].includes(single28)
          && ['at', 'from', 'in', 'outside', 'between', 'before',
            'after', 'of'].includes(precWord)
          && type === 'noun_phrase' && labelVi === 'nội dung') {
        labelVi = 'cụm danh từ sau giới từ'
      } else if (single28
          && ['content', 'noun_phrase', 'adjective_phrase'].includes(type)
          && ['nội dung', 'tính từ bổ ngữ', 'danh từ bổ nghĩa',
            'tính từ bổ nghĩa', 'cụm danh từ bổ nghĩa',
            'cụm danh từ chủ ngữ'].includes(labelVi)
          && !DETERMINER_WORDS.has(single28)
          && !SUBJECT_PRONOUNS.has(single28)
          && !AUXILIARY_WORDS.has(single28)
          && !PREPOSITION_WORDS.has(single28)
          && !ADVERB_WORDS.has(single28)
          && !CARDINAL_NUMERALS.has(single28)
          && !QUANTIFIER_MODIFIERS.has(single28)
          && !['someone', 'everyone', 'anyone', 'somebody',
            'everybody', 'anybody', 'nobody', 'itself', 'themselves',
            'himself', 'herself', 'myself', 'yourself', 'yourselves',
            'ourselves', 'me', 'him', 'her', 'us', 'them']
            .includes(single28)
          // Trạng từ -ly một mình ("becoming [unnecessarily]
          // hopeless") không bổ nghĩa cho tính từ theo sau.
          && !(/ly$/.test(single28) && !['family', 'supply', 'reply',
            'assembly', 'anomaly', 'monopoly', 'belly', 'ally',
            'july', 'monthly', 'weekly', 'daily', 'yearly', 'hourly',
            'early', 'likely', 'friendly', 'costly', 'deadly',
            'lively', 'lonely', 'lovely', 'silly', 'ugly']
            .includes(single28))
          && !/(?:'s|s')$/.test(single28)) {
        const followTrim28 = following.trimStart()
        // Chỉ chữ in sẵn trước slot kế tiếp mới là đầu cụm/đuôi đầu
        // cụm; đọc xuyên qua slot sẽ lấy chữ trong slot kế làm đầu
        // cụm giả ("[Critics] raise [two] main objections").
        const followLiteral28 = followTrim28.split('[')[0]
        const followWords28 = /^[A-Za-z]/.test(followLiteral28)
          ? complementTokens(followLiteral28) : []
        const stop28 = w => !w || PREPOSITION_WORDS.has(w)
          || AUXILIARY_WORDS.has(w) || DETERMINER_WORDS.has(w)
          || SUBJECT_PRONOUNS.has(w)
          || ['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'whom', 'whose', 'when', 'where', 'while', 'because',
            'if', 'although', 'since', 'unless', 'whereas', 'as',
            'so', 'yet', 'however', 'therefore', 'thus',
            'nevertheless', 'moreover', 'furthermore', 'instead',
            'also', 'still', 'only', 'even', 'rather', 'then',
            'now', 'today', 'once', 'later', 'earlier', 'often',
            'usually', 'generally', 'typically', 'frequently',
            'rarely', 'always', 'mainly', 'directly', 'especially',
            'particularly', 'merely', 'simply', 'just', 'not',
            'never', 'ever', 'alone', 'together', 'enough', 'more',
            'less', 'most', 'far', 'much', 'very', 'too', 'quite',
            'away', 'abroad', 'elsewhere', 'to', 'until', 'such',
            'per', 'via', 'upon', 'toward', 'towards', 'already',
            'better', 'worse', 'best', 'worst', 'faster', 'further',
            'farther', 'increasingly', 'actually', 'generally',
            'typically', 'frequently', 'rarely', 'sometimes',
            'usually', 'around', 'how', 'what', 'why', 'beside',
            'behind', 'near', 'throughout', 'overall', 'whether',
            'regardless', 'irrespective', 'according', 'else',
            'meanwhile', 'otherwise', 'consequently', 'subsequently',
            'eventually', 'recently', 'currently', 'previously',
            'initially', 'finally', 'hence', 'accordingly', 'besides',
            'indeed', 'specifically', 'normally', 'least', 'inside',
            'outside', 'within', 'without', 'across', 'through',
            'during', 'before', 'after', 'between', 'among',
            'against', 'under', 'over', 'into', 'onto', 'beyond']
            .includes(w)
          || (/ly$/.test(w) && !['family', 'supply', 'reply',
            'assembly', 'anomaly', 'monopoly', 'belly', 'ally',
            'july'].includes(w))
        const headHomograph28 = ['change', 'use', 'study',
          'practice', 'support', 'design', 'work', 'travel', 'play',
          'form', 'demand', 'supply', 'risk', 'value', 'view',
          'experience', 'influence', 'control', 'plan', 'hope',
          'need', 'help', 'answer', 'visit', 'move', 'approach',
          'process', 'report', 'benefit', 'exercise', 'research',
          'care', 'news', 'waste', 'trust', 'damage', 'funding',
          'equipment', 'clothing', 'size', 'table', 'transport',
          'development', 'displacement', 'knowledge', 'training',
          'learning', 'teaching', 'spending', 'housing', 'building',
          'packaging', 'staffing', 'shopping', 'cooking', 'meaning',
          'space', 'session', 'book', 'resources', 'systems',
          'living', 'setting', 'viewing', 'suffering', 'networks',
          'costs']
        const participle28 = w => (/(ed|ing)$/.test(w || '')
            || ['spent', 'given', 'chosen', 'written', 'known',
              'shown', 'built', 'sent', 'paid', 'held', 'found',
              'thought', 'brought', 'taught', 'left', 'kept', 'made',
              'done', 'seen', 'taken', 'grown', 'drawn', 'driven',
              'spoken', 'broken', 'forgotten', 'hidden', 'beaten',
              'become', 'begun', 'born', 'risen', 'fallen', 'shaken',
              'stolen', 'woken', 'sold', 'told', 'understood', 'worn',
              'torn', 'bought', 'caught', 'lost', 'met', 'read']
              .includes(w))
          && !headHomograph28.includes(w)
          && !['morning', 'evening', 'thing', 'king', 'ring',
            'string'].includes(w)
        const afterHeadOk28 = (word, next, rawAfter) => {
          if (!word || stop28(word) || participle28(word)) return false
          // Tính từ bổ ngữ đứng sau danh từ chính ("[difficulty]
          // unrelated to…", "[people] unable to…") không phải đầu
          // cụm; tính từ chỉ là mắt xích chuỗi khi danh từ đầu cụm
          // đứng ngay sau nó (chainHead28).
          if ((KNOWN_ADJECTIVES.has(word)
              || MODIFIER_ADJECTIVES.has(word)
              || MAKE_ADJECTIVES.has(word)
              || ['late', 'early', 'unique', 'borderline', 'unable',
                'unrelated', 'available', 'essential', 'responsible',
                'aware', 'ready', 'willing', 'likely', 'certain',
                'sure', 'afraid', 'alive', 'asleep', 'awake', 'alone',
                'overall', 'inconsistent', 'consistent', 'hopeless',
                'inappropriate', 'appropriate', 'innate', 'happy']
                .includes(word))
              && (!next || stop28(next))) return false
          if ((isFiniteVerb(word)
              || ['displaces', 'threatens', 'argues', 'deserves',
                'reflects', 'destroys', 'outweighs', 'undermines',
                'goes', 'returns', 'stops', 'occurs', 'seems',
                'appears', 'works', 'lives', 'grows', 'rises',
                'falls', 'exists', 'belongs', 'consists', 'involves',
                'includes', 'contains', 'represents', 'indicates',
                'tests', 'emerges', 'proves', 'covers', 'means',
                'spends', 'watches', 'checks', 'guides', 'takes',
                'brings', 'keeps', 'leaves', 'shows', 'leads',
                'causes', 'creates', 'supports', 'requires',
                'depends', 'remains', 'becomes', 'affects',
                'develops', 'opens', 'serves', 'clears', 'compares', 'spreads']
                .includes(word))
              && !headHomograph28.includes(word)) {
            return false
          }
          if ((BASE_VERBS.has(word)
              || ['compare', 'spread', 'clear', 'test', 'erode']
                .includes(word))
              && !headHomograph28.includes(word)) {
            return false
          }
          if (!next) return true
          if (/^[,;.\[]/.test(rawAfter.trimStart()
            .slice(word.length).trimStart())) return true
          return stop28(next) || isFiniteVerb(next)
            || participle28(next)
            || (BASE_VERBS.has(next)
              && !['helps', 'makes', 'lets'].includes(word))
            || KNOWN_ADJECTIVES.has(next)
            || MODIFIER_ADJECTIVES.has(next)
            || ['need', 'change', 'belong', 'spread', 'make',
              'rise', 'remain', 'reach', 'do', 'become', 'matter',
              'depend', 'give', 'keep', 'allow', 'create', 'provide',
              'require', 'support', 'help', 'lead', 'cause', 'ensure',
              'avoid', 'prevent', 'promote', 'encourage', 'observe',
              'learn', 'watch', 'want', 'manage', 'encounter',
              'raise', 'cost', 'costs', 'directly'].includes(next)
        }
        const [fw28, fw2_28, fw3_28] = followWords28
        const directHead28 = afterHeadOk28(fw28, fw2_28, followTrim28)
        // Chuỗi bổ nghĩa in sẵn + đầu cụm, hoặc đầu cụm nằm trong
        // slot kế tiếp ("[broad] public [audience]").
        const chainHead28 = !directHead28 && fw28 && !stop28(fw28)
          && !isFiniteVerb(fw28) && !participle28(fw28)
          // Mắt xích đầu chuỗi không phải động từ hữu hạn/nguyên thể
          // của danh từ chính trong slot ("[application] tests
          // whether…", "[reason] appears inconsistent…",
          // "[organisation] test new approaches…"): chain chỉ gồm
          // bổ nghĩa in sẵn + đầu cụm.
          && !['displaces', 'threatens', 'argues', 'deserves',
            'reflects', 'destroys', 'outweighs', 'undermines',
            'goes', 'returns', 'stops', 'occurs', 'seems', 'appears',
            'works', 'lives', 'grows', 'rises', 'falls', 'exists',
            'belongs', 'consists', 'involves', 'includes', 'contains',
            'represents', 'indicates', 'tests', 'emerges', 'proves',
            'covers', 'means', 'spends', 'watches', 'checks',
            'guides', 'takes', 'brings', 'keeps', 'leaves', 'shows',
            'leads', 'causes', 'creates', 'supports', 'requires',
            'depends', 'remains', 'becomes', 'affects', 'develops',
            'opens', 'serves', 'clears', 'compares', 'spreads',
            'test', 'erode', 'compare', 'spread', 'clear']
            .includes(fw28)
          && !(BASE_VERBS.has(fw28)
            && !headHomograph28.includes(fw28))
          && ((fw2_28 && afterHeadOk28(fw2_28, fw3_28,
              followLiteral28.slice(fw28.length).trimStart()))
            || (!fw2_28 && /^[A-Za-z][A-Za-z'-]*\s*\[/.test(followTrim28)
              && ['public', 'social', 'economic', 'political',
                'national', 'local', 'global', 'international',
                'environmental', 'cultural', 'educational',
                'financial', 'commercial', 'industrial',
                'agricultural', 'technical', 'medical', 'legal',
                'general', 'special', 'main', 'major', 'core',
                'urban', 'rural', 'modern', 'traditional']
                .includes(fw28)))
        // Tính từ phối hợp dùng chung đầu cụm: "[specialist] or
        // lower-priced products easier to find". Chỉ khi từ sau or
        // là tính từ bổ nghĩa, không phải động từ ("[sport] or has
        // disadvantages" là danh từ chính + vế phối hợp).
        const coordinatedHead28 = /^or\s+[a-z][a-z'-]*\s+[a-z][a-z'-]*\b/i
          .test(followLiteral28)
          && (followWords28[1]?.includes('-')
            || KNOWN_ADJECTIVES.has(followWords28[1])
            || MODIFIER_ADJECTIVES.has(followWords28[1]))
          && afterHeadOk28(followWords28[2], followWords28[3],
            followLiteral28.replace(/^or\s+[a-z][a-z'-]*\s+/i, ''))
        const nounSuffix28 = /(tion|sion|ness|ment|ity|ance|ence|ship|ism|ics)$/
          .test(single28)
        const adjective28 = !nounSuffix28
          && (MODIFIER_ADJECTIVES.has(single28)
            || KNOWN_ADJECTIVES.has(single28)
            || MAKE_ADJECTIVES.has(single28)
            || ['quick', 'multipurpose', 'distinct', 'plain',
              'wild', 'next', 'unique', 'borderline', 'innate',
              'inappropriate', 'appropriate', 'accurate', 'adequate',
              'separate', 'private', 'deliberate', 'immediate',
              'ultimate', 'corporate', 'happy', 'healthy', 'wealthy',
              'guilty', 'ready', 'easy', 'busy', 'likely', 'friendly',
              'costly', 'deadly', 'lively', 'lonely', 'lovely',
              'silly', 'ugly', 'dirty', 'empty', 'heavy', 'noisy',
              'pretty', 'tidy', 'angry', 'hungry', 'thirsty',
              'sleepy', 'sunny', 'rainy', 'windy', 'cloudy', 'foggy',
              'snowy', 'icy', 'spicy', 'juicy', 'salty']
              .includes(single28)
            || (single28.includes('-')
              && !NOUN_NOUN_COMPOUNDS.has(single28))
            || (/(ous|ive|ical|ful|less|able|ible|al|ic|ary|ory|ant|ent|ed|en)$/
              .test(single28) && !NOUN_SUFFIX.test(single28)
              && !['children', 'women', 'men', 'people']
                .includes(single28)))
        const verbActual28 = !adjective28
          && (['erode', 'corrode', 'undermine', 'weaken',
              'strengthen', 'worsen', 'enhance', 'boost', 'fuel',
              'test'].includes(single28)
            || (BASE_VERBS.has(single28)
              && !HOMOGRAPH_NOUNS.has(single28)
              && !headHomograph28.includes(single28))
            || (isFiniteVerb(single28)
              && !/s$/.test(single28.replace(/ies$/, 'y')) === false
              && ['supports', 'creates', 'helps', 'makes', 'gives',
                'allows', 'requires', 'needs', 'depends', 'remains',
                'becomes', 'affects', 'develops', 'opens', 'serves',
                'costs', 'threatens', 'argues', 'believes', 'thinks',
                'claims', 'shows', 'means', 'leads', 'causes']
                .includes(single28)))
        // Danh từ đầu mệnh đề quan hệ rút gọn ("the amount of
        // [time] children spend…", "a [reason] instruction does
        // not…") và danh từ chính sau mạo từ + động từ đồng hình +
        // tân ngữ slot ("helps the [body] use [energy]") không
        // phải từ bổ nghĩa của chữ theo sau.
        const relativeHead28 = (['time', 'way', 'reason', 'place',
            'day', 'year', 'moment', 'period', 'age', 'stage',
            'point'].includes(single28) && fw28 && fw2_28
            && (AUXILIARY_WORDS.has(fw2_28) || isFiniteVerb(fw2_28)
              || BASE_VERBS.has(fw2_28)))
          // Đầu cụm + chủ ngữ mệnh đề quan hệ rút gọn ("through a
          // [service] people already use…"): chữ theo sau là chủ
          // ngữ của mệnh đề, không phải đầu cụm của slot.
          || (['service', 'system', 'programme', 'program', 'course',
              'book', 'report', 'study', 'approach', 'method',
              'policy', 'scheme', 'project', 'product', 'device',
              'tool', 'platform', 'website', 'application']
              .includes(single28)
            && ['people', 'children', 'students', 'teachers',
              'parents', 'families', 'workers', 'residents', 'users',
              'customers', 'patients', 'pupils', 'schools',
              'governments', 'firms', 'companies', 'authorities',
              'individuals', 'adults', 'teenagers', 'employees',
              'employers', 'consumers', 'citizens', 'voters',
              'drivers', 'passengers', 'visitors', 'tourists',
              'farmers', 'tenants', 'owners', 'managers', 'leaders',
              'officials', 'experts', 'researchers', 'scientists',
              'doctors', 'nurses'].includes(fw28)
            && fw2_28
            && (AUXILIARY_WORDS.has(fw2_28) || isFiniteVerb(fw2_28)
              || BASE_VERBS.has(fw2_28)
              || ['already', 'often', 'usually', 'generally',
                'typically', 'frequently', 'rarely', 'always',
                'still', 'also', 'mainly', 'now', 'then', 'today']
                .includes(fw2_28)))
        const determinerHeadVerb28 = DETERMINER_WORDS.has(precWord)
          && ((followWords28.length === 1
              && headHomograph28.includes(fw28)
              && /^[A-Za-z][A-Za-z'-]*\s*\[/.test(followTrim28))
            // Danh từ chính sau mạo từ + động từ đồng hình + tân ngữ
            // ("help an [organisation] test new approaches…",
            // "outside the [home] play a bigger role…", "gives the
            // [class] practice in balancing…") không phải bổ nghĩa
            // của động từ đó. Đầu cụm thật sau slot bổ nghĩa
            // ("[school] transport", "[climate] change creates…")
            // không khớp mẫu tân ngữ này.
            || (['test', 'play', 'practice', 'use', 'work', 'study',
                'support', 'design', 'form', 'move', 'visit',
                'answer', 'help', 'need', 'change', 'control',
                'influence', 'experience', 'view', 'value', 'risk',
                'demand', 'supply', 'process', 'report', 'benefit',
                'exercise', 'research', 'care', 'waste', 'trust',
                'damage', 'approach'].includes(fw28)
              && fw2_28
              && (DETERMINER_WORDS.has(fw2_28)
                || PREPOSITION_WORDS.has(fw2_28)
                || ((KNOWN_ADJECTIVES.has(fw2_28)
                    || MODIFIER_ADJECTIVES.has(fw2_28)
                    || ['new', 'bigger', 'greater', 'more', 'less']
                      .includes(fw2_28))
                  && fw3_28 && !stop28(fw3_28)))))
        // Tân ngữ gián tiếp + tân ngữ trực tiếp ("gives young
        // [people] time to qualify…", "offers [students] support
        // for…") không phải bổ nghĩa của danh từ theo sau.
        const ditransitiveObject28 = ['people', 'children',
            'students', 'teachers', 'parents', 'families', 'workers',
            'residents', 'users', 'customers', 'patients', 'pupils',
            'individuals', 'adults', 'teenagers', 'employees',
            'consumers', 'citizens', 'drivers', 'passengers',
            'visitors', 'tourists', 'farmers', 'tenants', 'owners',
            'managers', 'leaders', 'officials', 'experts',
            'researchers', 'doctors', 'nurses'].includes(single28)
          && ['time', 'chance', 'opportunity', 'access', 'support',
            'help', 'reason', 'choice', 'voice', 'space', 'room',
            'money', 'information', 'advice', 'guidance', 'training',
            'education', 'healthcare', 'housing', 'transport',
            'food', 'water', 'energy'].includes(fw28)
          && (!fw2_28 || stop28(fw2_28))
        if ((directHead28 || chainHead28 || coordinatedHead28)
            && !verbActual28 && !relativeHead28
            && !determinerHeadVerb28 && !ditransitiveObject28) {
          if (single28 === 'zero') {
            type = 'content'
            labelVi = 'từ chỉ lượng bổ nghĩa'
          } else if (adjective28
              || (labelVi === 'tính từ bổ nghĩa'
                && !NOUN_NOUN_COMPOUNDS.has(single28))) {
            // Nhãn tính từ bổ nghĩa đã đúng (kể cả tính từ ghép
            // gạch nối) thì giữ, không hạ thành danh từ bổ nghĩa;
            // compound danh–danh (work-life) thì hạ đúng loại.
            type = 'adjective_phrase'
            labelVi = 'tính từ bổ nghĩa'
          } else if (labelVi !== 'danh từ bổ nghĩa') {
            type = 'content'
            labelVi = 'danh từ bổ nghĩa'
          }
        }
      }
    }
    // Round 29: (a) động từ nguyên thể phối hợp bị nhãn danh từ bổ
    // nghĩa/nội dung ("build trust, and [navigate] interpersonal
    // conflicts", "both [amplify] visible trends", "amuse or
    // [annoy] them") là cụm động từ chính; (b) slot nhiều token
    // đứng trước danh từ đầu cụm in sẵn mà không chứa đầu cụm
    // ("[family-run food] store", "[enough specialist] lecturers",
    // "[food delivery] services", "[volatile world] prices",
    // "[core business] operations", "[In-person group] work")
    // là cụm bổ nghĩa, không chip cụm danh từ hoàn chỉnh. Guard:
    // slot không mở đầu bằng từ hạn định/đại từ, không chứa động
    // từ hữu hạn/modal/mệnh đề, đầu cụm in sẵn ngay sau slot và
    // sau đầu cụm là động từ/modal/giới từ/phối hợp/dấu câu/slot
    // — cụm danh từ chủ ngữ/tân ngữ hoàn chỉnh đứng trước động từ
    // hoặc giới từ không lật.
    {
      const actual29 = alignedActuals ? alignedActuals[slots.length] : null
      const actualText29 = String(actual29 || '').trim()
      const words29 = complementTokens(actualText29)
      const followLiteral29 = following.trimStart().split('[')[0]
      const followWords29 = /^[A-Za-z]/.test(followLiteral29.trimStart())
        ? complementTokens(followLiteral29) : []
      if (NOUN_NOUN_COMPOUNDS.has(actualText29.toLowerCase())
          && followWords29.length
          && ['adjective_phrase', 'content', 'noun_phrase'].includes(type)) {
        // Compound danh–danh trước đầu cụm demand/measure/screening
        // mà round 28 không nhận đầu cụm: vẫn là danh từ bổ nghĩa.
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (words29.length === 1 && BASE_VERBS.has(words29[0])
          && !HOMOGRAPH_NOUNS.has(words29[0])
          && ['and', 'or', 'both'].includes(precWord)
          && ['content', 'noun_phrase', 'adjective_phrase'].includes(type)
          && followWords29.length
          && !AUXILIARY_WORDS.has(followWords29[0])
          && !PREPOSITION_WORDS.has(followWords29[0])
          && !isFiniteVerb(followWords29[0])) {
        type = 'verb_phrase'
        labelVi = 'cụm động từ chính'
      } else if (words29.length >= 2 && words29.length <= 4
          && ['content', 'noun_phrase'].includes(type)
          && ['nội dung', 'cụm danh từ chủ ngữ', 'cụm danh từ tân ngữ',
            'cụm danh từ', 'cụm danh từ bổ nghĩa'].includes(labelVi)
          && (!DETERMINER_WORDS.has(words29[0])
            || /'s$/i.test(actualText29)
            || (['one', 'two', 'enough'].includes(words29[0])
              && (KNOWN_ADJECTIVES.has(words29[1])
                || MODIFIER_ADJECTIVES.has(words29[1]))))
          && !SUBJECT_PRONOUNS.has(words29[0])
          && !PREPOSITION_WORDS.has(words29[0])
          && !words29.some(w => AUXILIARY_WORDS.has(w)
            || PREPOSITION_WORDS.has(w)
            || ['that', 'which', 'who', 'because', 'although', 'while',
              'when', 'if', 'and', 'or', 'but'].includes(w)
            || isFiniteVerb(w))
          && followWords29.length) {
        const head29 = followWords29[0]
        const afterHead29 = followWords29[1] || ''
        const headIsNoun29 = !PREPOSITION_WORDS.has(head29)
          && !AUXILIARY_WORDS.has(head29)
          && !DETERMINER_WORDS.has(head29)
          && !SUBJECT_PRONOUNS.has(head29)
          && !ADVERB_WORDS.has(head29)
          && (!isFiniteVerb(head29)
            // "needs" là đầu cụm danh từ sau động từ + bổ nghĩa
            // ("[misunderstand customer] needs") hoặc compound bổ
            // nghĩa ("[genuine labour-market] needs"), không phải
            // động từ hữu hạn của chủ ngữ trong slot.
            || (head29 === 'needs'
              && (BASE_VERBS.has(words29[0])
                || actualText29.includes('-'))))
          && !(BASE_VERBS.has(head29) && !HOMOGRAPH_NOUNS.has(head29)
            && !['store', 'shop', 'centre', 'center', 'school',
              'home', 'care', 'help', 'need', 'visit', 'move',
              'answer', 'report', 'process', 'approach', 'benefit',
              'exercise', 'research', 'demand', 'supply', 'risk',
              'value', 'view', 'experience', 'influence', 'control',
              'plan', 'hope', 'change', 'use', 'support', 'design',
              'practice', 'study', 'travel', 'work', 'play', 'form',
              'rise', 'fall', 'increase', 'decrease']
              .includes(head29))
          && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'when', 'where', 'while', 'because', 'if', 'although',
            'as', 'so', 'to'].includes(head29)
          && !/ly$/.test(head29)
        const afterHeadOk29 = !afterHead29
          || /^[,;.\[]/.test(followLiteral29.trimStart()
            .slice(head29.length).trimStart())
          || PREPOSITION_WORDS.has(afterHead29)
          || AUXILIARY_WORDS.has(afterHead29)
          || isFiniteVerb(afterHead29)
          || BASE_VERBS.has(afterHead29)
          || ['and', 'or', 'but', 'than', 'that', 'which', 'who',
            'when', 'where', 'while', 'because', 'if', 'although',
            'as', 'so', 'to', 'directly', 'alone', 'together']
            .includes(afterHead29)
        if (headIsNoun29 && afterHeadOk29) {
          // Động từ + từ bổ nghĩa của đầu cụm tân ngữ ngoài slot
          // ("[misunderstand customer] needs"): cụm động từ, không
          // phải cụm danh từ.
          if (/'s$/i.test(actualText29)) {
            type = 'content'
            labelVi = 'sở hữu cách bổ nghĩa'
          } else if (BASE_VERBS.has(words29[0])
              && !HOMOGRAPH_NOUNS.has(words29[0])) {
            type = 'verb_phrase'
            labelVi = 'cụm động từ chính'
          } else {
          const pureAdjective29 = words29.every(w =>
            KNOWN_ADJECTIVES.has(w) || MODIFIER_ADJECTIVES.has(w)
            || MAKE_ADJECTIVES.has(w)
            || ['more', 'most', 'very', 'highly', 'increasingly',
              'particularly', 'especially', 'relatively', 'fairly',
              'quite', 'rather', 'too', 'so', 'such'].includes(w)
            || (w.includes('-') && !NOUN_NOUN_COMPOUNDS.has(w)))
          if (pureAdjective29) {
            type = 'adjective_phrase'
            labelVi = 'tính từ bổ nghĩa'
          } else {
            type = 'content'
            labelVi = 'cụm danh từ bổ nghĩa'
          }
          }
        }
      }
    }
    // Round 30: slot typing theo span thật cho các lớp còn sót mà
    // round 25/28/29 nhận nhầm đầu cụm:
    // - Trạng từ -ly đơn bị chip cụm danh từ ("through
    //   [predominantly] academic lessons") và cụm trạng ngữ mức độ
    //   "for [long enough] to…" là trạng ngữ, không phải cụm danh từ.
    // - Tính từ vị ngữ sau be + trạng từ bị nhãn danh từ bổ nghĩa
    //   ("who are already [ill] need help", "remain [worth]
    //   funding"): tính từ bổ ngữ, đầu cụm không nằm sau slot.
    // - Động từ chính/phối hợp bị nhãn danh từ bổ nghĩa ("movements
    //   each [express] distinct values", "practise writing and
    //   [process] information actively" — process đồng hình danh từ
    //   nhưng tân ngữ + trạng từ theo sau và to ở vế trước ép động
    //   từ phối hợp): cụm động từ chính.
    // - Danh từ đầu cụm bị nhãn danh từ bổ nghĩa vì động từ hữu hạn
    //   theo sau bị đọc thành đầu cụm ("meaningful [life]
    //   encompasses family", "medical [evidence] links healthy…",
    //   "financial [dependence] weakens safeguards", "and [health]
    //   reveal dimensions", "make physical [activity] seem risky",
    //   "particular [crop] impossible", "young [people] tangible
    //   ways"): slot là đầu cụm chủ ngữ/tân ngữ. Đầu cụm danh từ
    //   thật ("[climate] change creates", "[school] transport can",
    //   "[labour-market] needs", "[health] problems and…") không lật
    //   vì từ theo sau là danh từ đồng hình + động từ/modal/phối hợp.
    {
      const actual30 = alignedActuals ? alignedActuals[slots.length] : null
      const words30 = complementTokens(actual30)
      const single30 = words30.length === 1 ? words30[0] : ''
      const followLiteral30 = following.trimStart().split('[')[0]
      const followWords30 = /^[A-Za-z]/.test(followLiteral30.trimStart())
        ? complementTokens(followLiteral30) : []
      const [fw30, fw2_30] = followWords30
      const precWords30 = complementTokens(preceding)
      const lyAdjective30 = ['family', 'supply', 'reply', 'assembly',
        'anomaly', 'monopoly', 'belly', 'ally', 'july', 'monthly',
        'weekly', 'daily', 'yearly', 'hourly', 'early', 'likely',
        'friendly', 'costly', 'deadly', 'lively', 'lonely', 'lovely',
        'silly', 'ugly']
      if (single30 && /ly$/.test(single30)
          && !lyAdjective30.includes(single30)
          && ['noun_phrase', 'content'].includes(type)
          && ['nội dung', 'danh từ bổ nghĩa', 'cụm danh từ',
            'cụm danh từ sau giới từ', 'cụm danh từ tân ngữ']
            .includes(labelVi)
          && fw30 && !AUXILIARY_WORDS.has(fw30)) {
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if (words30.length >= 2 && words30.length <= 3
          && words30[words30.length - 1] === 'enough'
          && type === 'noun_phrase'
          && ['for', 'with', 'in', 'at', 'on'].includes(precWord)) {
        // "receive help for [long enough] to address…": cụm trạng
        // ngữ chỉ thời lượng, giới từ for không biến nó thành NP.
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if (single30 && labelVi === 'danh từ bổ nghĩa'
          && (['is', 'are', 'was', 'were', 'be', 'been', 'being',
              'remain', 'remains', 'become', 'becomes', 'seem',
              'seems', 'feel', 'feels'].includes(precWord)
            || (['already', 'still', 'also', 'now', 'often',
                'usually', 'generally', 'mainly'].includes(precWord)
              && precWords30.slice(-3).some(w =>
                ['is', 'are', 'was', 'were', 'remain', 'remains']
                  .includes(w))))) {
        type = 'adjective_phrase'
        labelVi = 'tính từ bổ ngữ'
      } else if (single30
          && (BASE_VERBS.has(single30)
            || ['process'].includes(single30))
          && ['content', 'noun_phrase'].includes(type)
          && ['danh từ bổ nghĩa', 'cụm danh từ bổ nghĩa', 'nội dung']
            .includes(labelVi)
          && fw30 && !AUXILIARY_WORDS.has(fw30)
          && !PREPOSITION_WORDS.has(fw30)
          && !['and', 'or', 'but', 'that', 'which', 'who', 'when',
            'while', 'because', 'if', 'although', 'to'].includes(fw30)
          && ((['each', 'both', 'all'].includes(precWord)
              && !isFiniteVerb(fw30))
            || (['and', 'or'].includes(precWord)
              && /\b(to|can|could|should|will|would|may|might|must)\b/i
                .test(fullBefore)
              && !AUXILIARY_WORDS.has(fw2_30 || '')
              && !isFiniteVerb(fw2_30 || '')
              && !['can', 'could', 'should', 'will', 'would', 'may',
                'might', 'must'].includes(fw2_30 || '')))) {
        type = 'verb_phrase'
        labelVi = 'cụm động từ chính'
      } else if (single30 && fw30
          && (labelVi === 'danh từ bổ nghĩa'
            || (labelVi === 'nội dung' && type === 'content'
              && (DETERMINER_WORDS.has(precWord)
                || KNOWN_ADJECTIVES.has(precWord)
                || MODIFIER_ADJECTIVES.has(precWord)
                || MAKE_ADJECTIVES.has(precWord)
                || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
                  .test(precWord))))) {
        const stem30 = fw30.replace(/ies$/, 'y').replace(/es$/, '')
          .replace(/s$/, '')
        const homographHead30 = HOMOGRAPH_NOUNS.has(fw30)
          || HOMOGRAPH_NOUNS.has(stem30)
          || ['needs', 'demands', 'costs', 'benefits', 'changes',
            'works', 'means', 'lives', 'states', 'rules', 'forms',
            'levels', 'groups', 'points', 'cases', 'places']
            .includes(fw30)
        const followFinite30 = AUXILIARY_WORDS.has(fw30)
          || ['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'cannot'].includes(fw30)
          || (isFiniteVerb(fw30) && !homographHead30
            && !['and', 'or', 'but', 'that', 'which', 'who']
              .includes(fw2_30 || '')
            && !AUXILIARY_WORDS.has(fw2_30 || '')
            && !isFiniteVerb(fw2_30 || ''))
          || (['need', 'seem', 'mean', 'intensify', 'reveal',
              'depend', 'belong', 'spread', 'arise', 'slows',
              'sounds', 'matches', 'deepens'].includes(fw30)
            && !['and', 'or', 'but', 'that', 'which', 'who',
              'because', 'although', 'while', 'when', 'if']
              .includes(fw2_30 || ''))
        const predicativeFollow30 = ['impossible', 'harder',
          'visible', 'unworkable', 'distinctive', 'usable',
          'dependable', 'unrelated', 'unable', 'available',
          'essential', 'responsible', 'aware', 'ready', 'willing',
          'likely', 'certain', 'sure', 'afraid', 'alive', 'asleep',
          'awake', 'alone'].includes(fw30)
          && (!fw2_30 || PREPOSITION_WORDS.has(fw2_30)
            || fw2_30 === 'to' || fw2_30 === 'enough'
            || ['and', 'or', 'but'].includes(fw2_30))
        const personObject30 = ['people', 'children', 'students',
          'teachers', 'parents', 'families', 'workers', 'residents',
          'users', 'customers', 'patients', 'pupils', 'individuals',
          'adults', 'teenagers', 'employees', 'consumers', 'citizens']
          .includes(single30)
          && !AUXILIARY_WORDS.has(fw30)
          && !PREPOSITION_WORDS.has(fw30)
          && !isFiniteVerb(fw30)
          && (KNOWN_ADJECTIVES.has(fw30)
            || MODIFIER_ADJECTIVES.has(fw30)
            || ['tangible', 'constructive', 'alternatives', 'ways',
              'examples', 'routines', 'time', 'chance', 'opportunity',
              'access', 'support', 'help', 'reason', 'choice']
              .includes(fw30))
        const headStop30 = ['or', 'nor', 'onwards', 'along',
          'whenever', 'else', 'regardless'].includes(fw30)
        if (followFinite30 || predicativeFollow30 || personObject30
            || headStop30) {
          type = 'noun_phrase'
          const objectContext30 = predicativeFollow30
            || personObject30 || headStop30
            || /\b(make|makes|made|let|lets|help|helps|helped)\s+(?:[a-z-]+\s+)?$/i
              .test(preceding.trim())
            || (PREPOSITION_WORDS.has(precWords30[precWords30.length - 2] || '')
              && !['because', 'although', 'while', 'when', 'if',
                'that'].includes(precWord))
          labelVi = objectContext30
            ? 'cụm danh từ tân ngữ' : 'cụm danh từ chủ ngữ'
        }
      }
    }
    // Round 31: chip chủ ngữ chỉ đúng ở vị trí chủ ngữ đầu mệnh đề.
    // Slot một token đứng sau mạo từ/từ hạn định (+ tính từ bổ nghĩa)
    // mà từ trước mạo từ là giới từ chi phối ("for a first
    // [offence] may…", "responding to an investment [advert] may…")
    // hoặc động từ chuyển tiếp/danh động từ ("reach the [city] may
    // divert…", "opens a technical [college] can train…", "Weakening
    // this [capacity] could…") là tân ngữ của giới từ/động từ đó;
    // động từ/modal theo sau thuộc chủ ngữ thật ở trước, không biến
    // tân ngữ thành chủ ngữ. "once a [week] can plan…" là cụm thời
    // gian. Không lật chủ ngữ của mệnh đề phụ/bổ ngữ thật: liên từ
    // phụ thuộc (before/until/than/provided/once + the…), động từ
    // quy chiếu (believe/argue + NP + modal) và chủ ngữ mệnh đề quan
    // hệ lược that sau danh từ (opportunities a person can…) không
    // thuộc lớp này vì từ trước mạo từ không phải giới từ/động từ
    // chuyển tiếp chi phối slot.
    // Ngược lại, danh từ đầu cụm đứng sau mạo từ/tính từ bổ nghĩa ở
    // đầu mệnh đề và trước động từ hữu hạn ("Digital
    // [communication] has…", "even though the [operation] costs far
    // more", "medical [evidence] links…") là đầu cụm chủ ngữ, không
    // phải cả cụm danh từ chủ ngữ và không phải danh từ bổ nghĩa cho
    // động từ theo sau (costs ở đây là động từ: costs far more).
    {
      const actual31 = alignedActuals ? alignedActuals[slots.length] : null
      const words31 = complementTokens(actual31)
      const single31 = words31.length === 1 ? words31[0] : ''
      const follow31 = complementTokens(following.trimStart())[0] || ''
      const follow2_31 = complementTokens(following.trimStart())[1] || ''
      const toks31 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const low31 = toks31.map(t => t.toLowerCase())
      const DET31 = ['the', 'a', 'an', 'this', 'these', 'those',
        'every', 'each', 'any', 'no', 'some', 'all', 'both', 'either',
        'neither', 'another', 'its', 'their', 'his', 'her', 'our',
        'your', 'my']
      let detAt31 = -1
      for (let i = low31.length - 1;
        i >= Math.max(0, low31.length - 3); i--) {
        if (DET31.includes(low31[i])) { detAt31 = i; break }
      }
      const beforeDet31 = detAt31 > 0 ? low31[detAt31 - 1] : ''
      const between31 = detAt31 >= 0 ? low31.slice(detAt31 + 1) : []
      const betweenClean31 = between31.every(w =>
        !PREPOSITION_WORDS.has(w) && w !== ',' && w !== 'slot')
      const GOV_PREP31 = ['for', 'in', 'on', 'at', 'with', 'from',
        'of', 'to', 'by', 'about', 'through', 'during', 'under',
        'over', 'against', 'between', 'among', 'into', 'across',
        'without', 'within', 'beyond', 'outside', 'inside', 'around',
        'near', 'behind', 'upon', 'towards', 'toward', 'per', 'via']
      const REPORT31 = ['agree', 'disagree', 'argue', 'argues',
        'believe', 'believes', 'think', 'thinks', 'claim', 'claims',
        'acknowledge', 'acknowledges', 'consider', 'considers',
        'regard', 'regards', 'see', 'sees', 'find', 'finds',
        'maintain', 'contend', 'assert', 'say', 'says', 'stress',
        'stresses', 'show', 'shows', 'demonstrate', 'prove', 'reveal',
        'indicate', 'suggest', 'suggests', 'ensure', 'ensures']
      const verbStem31 = w => [w, w.replace(/ies$/, 'y'),
        w.replace(/es$/, ''), w.replace(/s$/, ''),
        w.replace(/ing$/, ''), w.replace(/ing$/, 'e'),
        w.replace(/([a-z])\1ing$/, '$1'), w.replace(/ed$/, ''),
        w.replace(/ed$/, 'e')]
      const governingVerb31 = !!beforeDet31
        && !REPORT31.includes(beforeDet31)
        && !AUXILIARY_WORDS.has(beforeDet31)
        && (verbStem31(beforeDet31).some(stem => BASE_VERBS.has(stem))
          // Danh động từ chuyển tiếp ngoài lexicon (assuming/
          // launching/drafting/testing/reviewing/buying + NP):
          // NP sau nó là tân ngữ, không phải chủ ngữ.
          || (/ing$/.test(beforeDet31)
            && !['during', 'following'].includes(beforeDet31))
          || ['taught', 'followed', 'brought', 'kept', 'left', 'made',
            'took', 'gave', 'found', 'built', 'sent', 'paid', 'held',
            'chosen', 'written'].includes(beforeDet31))
      const subjectLabel31 = /^(cụm danh từ chủ ngữ|chủ ngữ|chủ thể)(?=\s|:|$)/i
        .test(labelVi)
      const timeNoun31 = ['week', 'month', 'year', 'day', 'weekday',
        'weekend', 'morning', 'afternoon', 'evening', 'night',
        'hour', 'term', 'semester', 'season'].includes(single31)
      if (subjectLabel31 && single31 && detAt31 > 0 && betweenClean31
          && beforeDet31 === 'once'
          && ['a', 'an'].includes(low31[detAt31]) && timeNoun31) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chỉ thời gian'
      } else if (subjectLabel31 && single31 && detAt31 > 0
          && betweenClean31 && GOV_PREP31.includes(beforeDet31)) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ sau giới từ'
      } else if (subjectLabel31 && single31 && detAt31 > 0
          && betweenClean31 && governingVerb31) {
        type = 'noun_phrase'
        labelVi = beforeDet31 === 'being'
          ? 'cụm danh từ bổ ngữ' : 'cụm danh từ tân ngữ'
      } else if (subjectLabel31 && single31 && detAt31 > 0
          && betweenClean31 && beforeDet31 === 'it') {
        // "making it a separate [subject] may consume…": bổ ngữ của
        // it, động từ may thuộc cụm making.
        type = 'noun_phrase'
        labelVi = 'cụm danh từ bổ ngữ'
      } else if (single31
          && (subjectLabel31 || labelVi === 'danh từ bổ nghĩa')
          && follow31
          && (AUXILIARY_WORDS.has(follow31)
            || ['can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must', 'cannot'].includes(follow31)
            || ((isFiniteVerb(follow31)
                || ['costs', 'needs', 'demands', 'benefits', 'changes',
                  'works', 'means', 'lives', 'states', 'rules', 'forms',
                  'levels', 'groups', 'points', 'cases', 'places']
                  .includes(follow31))
              && (labelVi === 'danh từ bổ nghĩa'
                ? (['far', 'more', 'less', 'well', 'better', 'worse',
                    'to', 'that', 'than'].includes(follow2_31)
                  || /ly$/.test(follow2_31)
                  || !['costs', 'needs', 'demands', 'benefits',
                    'changes', 'works', 'means', 'lives', 'states',
                    'rules', 'forms', 'levels', 'groups', 'points',
                    'cases', 'places'].includes(follow31))
                : true)))) {
        // Đầu cụm: từ ngay trước slot là mạo từ/tính từ bổ nghĩa và
        // cụm bắt đầu ở đầu mệnh đề (trước đó là đầu câu, dấu phẩy
        // của cụm mở đầu, liên từ phụ thuộc/phối hợp hoặc từ nối).
        const precAdj31 = KNOWN_ADJECTIVES.has(precWord)
          || MODIFIER_ADJECTIVES.has(precWord)
          || MAKE_ADJECTIVES.has(precWord)
          || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
            .test(precWord)
        const beforePrec31 = low31.length >= 2
          ? low31[low31.length - 2] : ''
        const clauseInitial31 = low31.length <= 1
          || [',', ';', '.', ':'].includes(beforePrec31)
          || ['because', 'although', 'while', 'when', 'if', 'that',
            'though', 'whereas', 'unless', 'since', 'as', 'whether',
            'who', 'which', 'and', 'or', 'but', 'so', 'yet',
            'admittedly', 'however', 'nevertheless', 'overall',
            'example', 'instance', 'balance', 'moreover',
            'furthermore', 'finally', 'even'].includes(beforePrec31)
          || DETERMINER_WORDS.has(beforePrec31)
        if ((DETERMINER_WORDS.has(precWord) || precAdj31)
            && clauseInitial31) {
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        }
      }
    }
    // Round 32: danh từ bổ nghĩa trước đầu cụm số nhiều trong danh
    // sách tân ngữ ("provide company, meals and basic [health]
    // checks", de109) không phải đầu cụm chủ ngữ — checks là đầu
    // cụm tân ngữ, health bổ nghĩa cho nó. Ngược lại danh từ đầu
    // cụm tân ngữ sau tính từ + động từ chuyển tiếp ("reduce
    // financial [anxiety] is necessary" / "remove financial
    // [anxiety],", de8) là tân ngữ của reduce/remove, không phải
    // chủ ngữ của is ở phía sau.
    {
      const actual32 = alignedActuals ? alignedActuals[slots.length] : null
      const words32 = complementTokens(actual32)
      const single32 = words32.length === 1 ? words32[0] : ''
      const followWords32 = complementTokens(following.trimStart())
      const follow32 = followWords32[0] || ''
      const precAdj32 = KNOWN_ADJECTIVES.has(precWord)
        || MODIFIER_ADJECTIVES.has(precWord)
        || MAKE_ADJECTIVES.has(precWord)
        || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
          .test(precWord)
        || ['basic', 'financial', 'public', 'private', 'social',
          'economic', 'general', 'special', 'main', 'major', 'core',
          'local', 'national', 'global', 'modern', 'traditional',
          'physical', 'mental', 'personal', 'professional',
          'academic', 'scientific', 'historical', 'natural',
          'human', 'international', 'domestic', 'central', 'key',
          'real', 'true', 'full', 'free', 'open', 'common',
          'serious', 'significant', 'substantial', 'rapid',
          'steady', 'regular', 'daily', 'annual', 'recent',
          'current', 'future', 'early', 'late', 'new', 'other',
          'same', 'similar', 'certain', 'particular', 'specific',
          'individual', 'shared', 'overall', 'total', 'complete']
          .includes(precWord)
      const beforePrec32 = complementTokens(fullBefore)
      const governing32 = beforePrec32[beforePrec32.length - 2] || ''
      if (single32 && precAdj32 && follow32
          && ['checks', 'plans', 'requirements', 'problems',
            'services', 'systems', 'standards', 'rules', 'costs',
            'benefits', 'needs', 'demands', 'levels', 'rates',
            'prices', 'skills', 'jobs', 'places', 'areas', 'groups',
            'classes', 'courses', 'lessons', 'tests', 'chains']
            .includes(follow32)
          && /\b(provide|provides|offer|offers|give|gives|include|includes|and|or)\b[^.;]*$/i
            .test(fullBefore)) {
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (single32 && precAdj32
          && ['reduce', 'reduces', 'remove', 'removes', 'relieve',
            'relieves', 'ease', 'eases', 'lower', 'lowers', 'cut',
            'cuts', 'prevent', 'prevents', 'avoid', 'avoids',
            'increase', 'increases', 'raise', 'raises', 'create',
            'creates', 'cause', 'causes', 'support', 'supports',
            'provide', 'provides', 'offer', 'offers', 'need',
            'needs', 'require', 'requires', 'affect', 'affects']
            .includes(governing32)
          && (['is', 'are', 'was', 'were', 'can', 'could', 'should',
              'will', 'would', 'may', 'might', 'must', 'remains',
              'remain', 'seems', 'seem', 'becomes', 'become']
              .includes(follow32)
            || /^[,.;:]/.test(following.trimStart())
            || !follow32)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm tân ngữ'
      }
    }
    // Round 33: chip chủ ngữ cho token đơn còn sai hai lớp:
    // - "testing every driver each [year] creates…" / "requiring
    //   drivers to take a test every [year] is…" (de74): chủ ngữ
    //   là cụm V-ing, each/every + year là cụm thời gian trạng
    //   ngữ, không phải cụm danh từ chủ ngữ của creates/is.
    // - "increasing global [contact] threatens…" / "expanding
    //   international [contact] can weaken…": slot chỉ là danh
    //   từ đầu cụm, phân từ + tính từ bổ nghĩa nằm ngoài slot,
    //   không phải cả cụm danh từ chủ ngữ.
    {
      const actual33 = alignedActuals ? alignedActuals[slots.length] : null
      const words33 = complementTokens(actual33)
      const single33 = words33.length === 1 ? words33[0] : ''
      const follow33 = complementTokens(following.trimStart())[0] || ''
      const followFinite33 = AUXILIARY_WORDS.has(follow33)
        || ['can', 'could', 'should', 'will', 'would', 'may',
          'might', 'must', 'cannot'].includes(follow33)
        || isFiniteVerb(follow33)
      const beforeToks33 = fullBefore.replace(/\[[^\]]+\]/g, ' ')
        .match(/[A-Za-z][A-Za-z'-]*/g) || []
      const beforeLow33 = beforeToks33.map(t => t.toLowerCase())
      if (single33 && labelVi === 'cụm danh từ chủ ngữ'
          && followFinite33
          && ['year', 'week', 'month', 'day', 'term', 'semester',
            'season', 'morning', 'evening', 'night', 'hour']
            .includes(single33)
          && ['each', 'every'].includes(precWord)
          && (() => {
            const gerundAt = beforeLow33.map((w, i) =>
              /ing$/.test(w) && !['during', 'following'].includes(w)
                ? i : -1).filter(i => i >= 0).at(-1)
            return gerundAt !== undefined && gerundAt < beforeLow33.length - 1
              && !beforeLow33.slice(gerundAt + 1).some(w =>
                AUXILIARY_WORDS.has(w)
                || ['can', 'could', 'should', 'will', 'would', 'may',
                  'might', 'must', 'cannot'].includes(w))
          })()) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chỉ thời gian'
      } else if (single33 && labelVi === 'cụm danh từ chủ ngữ'
          && followFinite33
          && (KNOWN_ADJECTIVES.has(precWord)
            || MODIFIER_ADJECTIVES.has(precWord)
            || MAKE_ADJECTIVES.has(precWord)
            || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
              .test(precWord))
          && beforeLow33.length >= 2
          && /(ing|ed|en)$/.test(beforeLow33[beforeLow33.length - 2])
          && !['during', 'following']
            .includes(beforeLow33[beforeLow33.length - 2])) {
        type = 'content'
        labelVi = 'danh từ đầu cụm chủ ngữ'
      }
    }
    // Round 34 (D): chip/nhãn slot một token còn sai các lớp:
    // - "more harm than [good] in…" good là danh từ làm đối tượng
    //   so sánh, không phải tính từ bổ nghĩa (không có danh từ đầu
    //   cụm theo sau).
    // - "[peak] periods" peak là danh từ bổ nghĩa, không phải tính
    //   từ; "plant [conservation] and…", "focusing [conservation]
    //   on…", "trained [specialist] for…", "demonstrating
    //   [self-awareness],…" token đuôi danh từ (-tion/-ist/-ness)
    //   đứng trước and/giới từ/dấu phẩy là danh từ đầu cụm, không
    //   phải tính từ bổ nghĩa cho đầu cụm không tồn tại.
    // - "what [people] buy" people là chủ ngữ của buy, không phải
    //   danh từ bổ nghĩa cho buy.
    // - "A comprehensive environmental [strategy] should…",
    //   "with clear [criteria] can…" slot chỉ là danh từ đầu cụm,
    //   bổ nghĩa nằm ngoài slot, không phải cả cụm danh từ
    //   chủ ngữ/tân ngữ.
    // - "[manager's] proposal" sở hữu cách bổ nghĩa, không phải
    //   nội dung trần.
    {
      const actual34 = alignedActuals ? alignedActuals[slots.length] : null
      const words34 = complementTokens(actual34)
      const single34 = words34.length === 1 ? words34[0] : ''
      const follow34 = complementTokens(following.trimStart())[0] || ''
      const followLiteral34 = following.trimStart()
      const beforeToks34 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const beforeLow34 = beforeToks34.map(t => t.toLowerCase())
      const nounSuffix34 = /(tion|sion|ness|ment|ity|ance|ence|ist|ism|ship|hood)$/
        .test(single34)
      if (single34 && /'s$/.test(single34)
          && ['nội dung', 'danh từ bổ nghĩa'].includes(labelVi)
          && follow34 && !AUXILIARY_WORDS.has(follow34)
          && !PREPOSITION_WORDS.has(follow34)) {
        type = 'content'
        labelVi = 'sở hữu cách bổ nghĩa'
      } else if (single34 && labelVi === 'tính từ bổ nghĩa'
          && precWord === 'than'
          && (PREPOSITION_WORDS.has(follow34)
            || /^[,.;:]/.test(followLiteral34) || !follow34)) {
        type = 'noun_phrase'
        labelVi = 'danh từ làm đối tượng so sánh'
      } else if (single34 === 'peak'
          && labelVi === 'tính từ bổ nghĩa'
          && ['periods', 'period', 'hours', 'hour', 'times', 'time',
            'season', 'demand', 'rates', 'rate', 'years', 'year']
            .includes(follow34)) {
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (single34 && labelVi === 'tính từ bổ nghĩa'
          && nounSuffix34
          && (['and', 'or', 'but'].includes(follow34)
            || PREPOSITION_WORDS.has(follow34)
            || /^[,.;:]/.test(followLiteral34) || !follow34)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm tân ngữ'
      } else if (single34 && labelVi === 'tính từ bổ nghĩa'
          && nounSuffix34
          && ['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'is', 'are', 'was', 'were', 'has',
            'have'].includes(follow34)) {
        // "[Conservation] may not be feasible…": danh từ đầu cụm
        // chủ ngữ, không phải tính từ bổ nghĩa.
        type = 'content'
        labelVi = 'danh từ đầu cụm chủ ngữ'
      } else if (single34 && labelVi === 'tính từ bổ nghĩa'
          && nounSuffix34 && follow34
          && !AUXILIARY_WORDS.has(follow34)
          && !PREPOSITION_WORDS.has(follow34)) {
        // "conservation efforts/resources/programmes": danh từ bổ
        // nghĩa cho đầu cụm theo sau, không phải tính từ.
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (single34 && labelVi === 'danh từ bổ nghĩa'
          && ['what', 'who', 'which', 'how', 'when', 'where', 'why',
            'because', 'although', 'while', 'if', 'that']
            .includes(precWord)
          && follow34
          && (BASE_VERBS.has(follow34) || isFiniteVerb(follow34)
            || AUXILIARY_WORDS.has(follow34)
            || ['can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must', 'cannot', 'buy', 'shop', 'choose',
              'eat', 'drink', 'read', 'write', 'watch', 'visit',
              'travel', 'move', 'stay', 'leave', 'arrive', 'return',
              'earn', 'receive', 'expect', 'prefer', 'tend', 'want']
              .includes(follow34))
          // Chỉ danh từ chỉ người mới chắc là chủ ngữ ở vị trí này:
          // "that [home] study cannot…" / "that [career] plans
          // need…" home/career vẫn là danh từ bổ nghĩa cho đầu cụm
          // study/plans, không phải chủ ngữ.
          && ['people', 'children', 'students', 'teachers',
              'parents', 'families', 'workers', 'residents', 'users',
              'customers', 'patients', 'pupils', 'individuals',
              'adults', 'teenagers', 'employees', 'consumers',
              'citizens', 'men', 'women', 'drivers', 'visitors']
              .includes(single34)) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chủ ngữ'
      } else if (single34
          && ['cụm danh từ chủ ngữ', 'cụm danh từ tân ngữ',
            'cụm danh từ sau giới từ'].includes(labelVi)) {
        // Bổ nghĩa ngay trước slot (tính từ/danh từ bổ nghĩa/mạo từ
        // + tính từ) nằm ngoài slot: slot chỉ là đầu cụm. Cần ít
        // nhất hai token bổ nghĩa/hạn định liên tiếp trước slot
        // trong cùng đoạn (không qua dấu câu/slot khác), để slot
        // là cả cụm danh từ một token ("[Taxation] contributes",
        // "a [person] has") không bị hạ thành đầu cụm.
        const precAdj34 = KNOWN_ADJECTIVES.has(precWord)
          || MODIFIER_ADJECTIVES.has(precWord)
          || MAKE_ADJECTIVES.has(precWord)
          || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
            .test(precWord)
          || ['comprehensive', 'clear', 'environmental', 'financial',
            'public', 'private', 'social', 'economic', 'general',
            'special', 'main', 'major', 'local', 'national', 'global',
            'modern', 'traditional', 'physical', 'mental', 'personal',
            'professional', 'academic', 'scientific', 'historical',
            'natural', 'human', 'international', 'domestic',
            'central', 'basic', 'essential', 'important',
            'significant', 'particular', 'specific', 'individual',
            'shared', 'overall', 'total', 'complete', 'strong',
            'weak', 'large', 'small', 'high', 'low', 'good', 'bad',
            'new', 'old', 'young', 'free', 'full', 'open', 'common',
            'serious', 'rapid', 'steady', 'regular', 'daily',
            'annual', 'recent', 'current', 'future', 'early', 'late',
            'other', 'same', 'similar', 'certain', 'key', 'core',
            'real', 'true', 'vocational', 'technical', 'medical',
            'legal', 'political', 'cultural', 'religious']
            .includes(precWord)
        const beforePrec34 = beforeLow34[beforeLow34.length - 2] || ''
        const modifierChain34 = precAdj34 && beforePrec34
          && !['slot', ',', ';', '.', ':'].includes(beforePrec34)
          && !AUXILIARY_WORDS.has(beforePrec34)
          && !['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'because', 'although', 'while', 'when',
            'if', 'that', 'which', 'who', 'and', 'or', 'but', 'so',
            'yet', 'than', 'as'].includes(beforePrec34)
        if (modifierChain34) {
          const governingPrep34 = PREPOSITION_WORDS.has(beforePrec34)
            || ['with', 'in', 'on', 'at', 'for', 'from', 'of', 'to',
              'by', 'about', 'through', 'during', 'under', 'over',
              'against', 'between', 'among', 'into', 'without',
              'within', 'beyond', 'outside', 'inside', 'around',
              'near', 'behind', 'upon', 'towards', 'toward', 'per',
              'via'].includes(beforePrec34)
          type = 'content'
          labelVi = governingPrep34
            ? 'danh từ đầu cụm sau giới từ'
            : labelVi === 'cụm danh từ chủ ngữ'
              ? 'danh từ đầu cụm chủ ngữ'
              : labelVi === 'cụm danh từ sau giới từ'
                ? 'danh từ đầu cụm sau giới từ'
                : 'danh từ đầu cụm tân ngữ'
        }
      }
    }
    // Round 36 (D): chip/nhãn slot theo span thật, các lớp mẫu
    // #5/#8/#15/#18/#21/#23/#24/#26/#31/#36/#38/#40/#57:
    // - Mạo từ/từ hạn định nằm NGOÀI slot mà chip ghi cả cụm danh
    //   từ ("Once a [cụm danh từ chủ ngữ]=message", "to the [cụm
    //   danh từ sau giới từ]=countryside", "help the [nội
    //   dung]=team"): điền cả cụm danh từ sẽ trùng mạo từ. Slot
    //   một token chỉ là danh từ đầu cụm; vai trò lấy từ nhãn cũ
    //   hoặc từ chi phối trước mạo từ (giới từ/động từ) và động
    //   từ theo sau. Slot nhiều token là phần còn lại của cụm.
    // - Nhãn chủ ngữ nằm trong cụm giới từ ("with high cognitive
    //   [cụm danh từ chủ ngữ]=ability", "with strong domestic
    //   [..]=production"): slot là đầu cụm sau giới từ, bổ nghĩa
    //   nằm ngoài slot (một phần là slot khác nên modifierChain
    //   round 34 không nhận).
    // - Danh từ đầu cụm bị ghi bổ nghĩa ("need the guidance,
    //   socialisation and [danh từ bổ nghĩa]=supervision schools
    //   provide"): supervision là mục cuối của danh sách tân ngữ,
    //   schools provide là mệnh đề quan hệ rút gọn bổ nghĩa cho
    //   nó, không phải đầu cụm của nó.
    // - Danh từ ghép self-study làm chủ ngữ bị ghi tính từ bổ
    //   nghĩa ("Overall, [tính từ bổ nghĩa]=self-study suits…"):
    //   động từ hữu hạn theo sau và không có đầu cụm nào sau nó.
    // - Tân ngữ gián tiếp sau give ("give [people] far greater
    //   access") và đại từ tương hỗ gộp ở mergeReciprocalSlot.
    {
      const actual36 = alignedActuals ? alignedActuals[slots.length] : null
      const actualTrim36 = String(actual36 || '').trim()
      const words36 = complementTokens(actualTrim36)
      const single36 = words36.length === 1 ? words36[0] : ''
      const follow36 = complementTokens(following.trimStart())[0] || ''
      const follow2_36 = complementTokens(following.trimStart())[1] || ''
      const toks36 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const low36 = toks36.map(t => t.toLowerCase())
      const beforePrec36 = low36[low36.length - 2] || ''
      const demonstrativeThat36 = precWord === 'that'
        && (low36.length <= 1
          || [',', ';', '.', 'but', 'and', 'along', 'on', 'in',
            'at', 'by', 'for', 'with', 'from', 'to', 'of', 'how',
            'under', 'over', 'through'].includes(beforePrec36))
      const determiner36 = ['a', 'an', 'the', 'this', 'these',
        'those'].includes(precWord) || demonstrativeThat36
      const followFinite36 = AUXILIARY_WORDS.has(follow36)
        || ['can', 'could', 'should', 'will', 'would', 'may',
          'might', 'must', 'cannot'].includes(follow36)
        || isFiniteVerb(follow36)
        || ['leaves', 'makes', 'suits', 'does', 'has', 'is', 'are']
          .includes(follow36)
      if (labelVi === 'đại từ tương hỗ') {
        type = 'content'
      } else if (single36 === 'self-study'
          && labelVi === 'tính từ bổ nghĩa' && followFinite36) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chủ ngữ'
      } else if (single36 && labelVi === 'danh từ bổ nghĩa'
          && precWord === 'and'
          && /(tion|sion|ness|ment|ity|ance|ence)$/.test(single36)
          && /^[a-z]+s\s+(provide|provides|offer|offers|give|gives|make|makes|need|needs|require|requires|deliver|delivers)\b/i
            .test(following.trimStart())
          && /,/.test(fullBefore)
          && /\b(need|needs|require|requires|provide|provides|offer|offers|give|gives)\b/i
            .test(fullBefore)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm tân ngữ'
      } else if (single36 && labelVi === 'cụm danh từ chủ ngữ'
          && followFinite36
          && (() => {
            // with/for/in/… + (slot bổ nghĩa | tính từ) + tính từ
            // ngay trước slot: đầu cụm của cụm giới từ đó.
            const tail = low36.slice(-4)
            const prepAt = tail.findIndex(w =>
              ['with', 'for', 'in', 'on', 'at', 'from', 'of', 'to',
                'by', 'without', 'through', 'during'].includes(w))
            if (prepAt < 0 || prepAt === tail.length - 1) return false
            return tail.slice(prepAt + 1).every(w => w === 'slot'
              || KNOWN_ADJECTIVES.has(w) || MODIFIER_ADJECTIVES.has(w)
              || MAKE_ADJECTIVES.has(w)
              || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
                .test(w))
          })()) {
        type = 'content'
        labelVi = 'danh từ đầu cụm sau giới từ'
      } else if (determiner36 && type === 'noun_phrase'
          && actualTrim36
          && !DETERMINER_WORDS.has(words36[0])) {
        if (words36.length >= 2) {
          type = 'content'
          labelVi = 'phần còn lại của cụm danh từ sau từ hạn định'
        } else if (labelVi === 'cụm danh từ chỉ thời gian') {
          type = 'content'
          labelVi = 'danh từ đầu cụm chỉ thời gian'
        } else {
          type = 'content'
          const govPrep36 = ['for', 'in', 'on', 'at', 'with',
            'from', 'of', 'to', 'by', 'about', 'through', 'during',
            'under', 'over', 'against', 'between', 'among', 'into',
            'across', 'without', 'within', 'beyond', 'outside',
            'inside', 'around', 'near', 'behind', 'upon', 'towards',
            'toward', 'per', 'via'].includes(beforePrec36)
          const govVerb36 = !!beforePrec36
            && !['because', 'although', 'while', 'when', 'if',
              'that', 'which', 'who', 'and', 'or', 'but', 'so',
              'yet', 'than', 'as', 'once', 'where', 'since',
              'unless', 'whereas', 'slot', ',', ';', '.', ':']
              .includes(beforePrec36)
            && !AUXILIARY_WORDS.has(beforePrec36)
            && (BASE_VERBS.has(beforePrec36)
              || isFiniteVerb(beforePrec36)
              || /ing$/.test(beforePrec36)
              || ['help', 'helps', 'reduce', 'reduces', 'testing',
                'weakening', 'changing', 'enter', 'enters']
                .includes(beforePrec36))
          labelVi = labelVi === 'cụm danh từ sau giới từ'
              || govPrep36
            ? 'danh từ đầu cụm sau giới từ'
            : labelVi === 'cụm danh từ tân ngữ' || govVerb36
              ? 'danh từ đầu cụm tân ngữ'
              : labelVi === 'cụm danh từ chủ ngữ' || followFinite36
                ? 'danh từ đầu cụm chủ ngữ'
                : 'danh từ đầu cụm tân ngữ'
        }
      } else if (single36
          && ['give', 'gives', 'gave', 'offer', 'offers', 'provide',
            'provides'].includes(precWord)
          && ['people', 'students', 'children', 'teachers',
            'parents', 'families', 'workers', 'residents',
            'users', 'customers', 'patients', 'pupils',
            'individuals', 'adults', 'teenagers', 'employees',
            'consumers', 'citizens'].includes(single36)
          && follow36 === 'far'
          && ['greater', 'more', 'less', 'better', 'worse']
            .includes(follow2_36)) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ tân ngữ gián tiếp'
      }
    }
    // Round 37 (D #10/#30): đầu cụm tân ngữ / đối tượng so sánh
    // bị ghi bổ nghĩa/chủ ngữ.
    // - "can make that [fairness] real in practice": fairness là
    //   danh từ đầu cụm tân ngữ của make, real là bổ ngữ tính từ
    //   vị ngữ cho tân ngữ đó, không phải đầu cụm mà fairness bổ
    //   nghĩa. Mẫu chặt: make/keep/find/consider/render/leave +
    //   that/this/the/a/an + slot một token + tính từ vị ngữ
    //   (real/possible/necessary/…) rồi giới từ/dấu câu/hết câu.
    // - "encouraging people to live in cities rather than suburbs
    //   or the [countryside] is the best way": countryside là đối
    //   tượng của rather than/or, is thuộc chủ ngữ gerund
    //   encouraging…, không phải đầu cụm chủ ngữ. Mẫu chặt:
    //   rather than … or/and + mạo từ + slot + động từ hữu hạn,
    //   và trước rather than có gerund/that-clause làm chủ ngữ.
    {
      const actual37 = alignedActuals ? alignedActuals[slots.length] : null
      const words37 = complementTokens(actual37)
      const single37 = words37.length === 1 ? words37[0] : ''
      const followWords37 = complementTokens(following.trimStart())
      const follow37 = followWords37[0] || ''
      const follow2_37 = followWords37[1] || ''
      const toks37 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const low37 = toks37.map(t => t.toLowerCase())
      const beforePrec37 = low37[low37.length - 2] || ''
      const predicativeAdj37 = ['real', 'possible', 'necessary',
        'essential', 'important', 'available', 'accessible',
        'effective', 'clear', 'visible', 'safe', 'fair', 'equal',
        'stable', 'sustainable', 'affordable', 'practical',
        'useful', 'valuable', 'meaningful', 'credible',
        'legitimate', 'transparent', 'accountable', 'inclusive',
        'difficult', 'easier', 'harder', 'better', 'worse',
        'stronger', 'weaker', 'greater', 'lower', 'higher']
        .includes(follow37)
        || ((KNOWN_ADJECTIVES.has(follow37)
            || MODIFIER_ADJECTIVES.has(follow37)
            || MAKE_ADJECTIVES.has(follow37))
          && (!follow2_37 || PREPOSITION_WORDS.has(follow2_37)
            || ['in', 'on', 'at', 'for', 'to', 'with', 'by', 'from',
              'and', 'or', 'but'].includes(follow2_37)))
      if (single37 && labelVi === 'danh từ bổ nghĩa'
          && ['that', 'this', 'the', 'a', 'an'].includes(precWord)
          && ['make', 'makes', 'made', 'keep', 'keeps', 'kept',
            'find', 'finds', 'consider', 'considers', 'render',
            'renders', 'leave', 'leaves'].includes(beforePrec37)
          && predicativeAdj37
          && !/(ing|ed)$/.test(single37)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm tân ngữ'
      } else if (single37
          && ['danh từ đầu cụm chủ ngữ', 'cụm danh từ chủ ngữ',
            'danh từ bổ nghĩa', 'nội dung'].includes(labelVi)
          && ['the', 'a', 'an', 'this', 'that', 'these', 'those']
            .includes(precWord)
          && ['or', 'and'].includes(beforePrec37)
          && ['is', 'are', 'was', 'were', 'can', 'could', 'should',
            'will', 'would', 'may', 'might', 'must', 'remains',
            'remain', 'seems', 'seem', 'becomes', 'become']
            .includes(follow37)
          && /\brather than\b[^.;]*\b(or|and)\s+(the|a|an|this|that|these|those)\s*$/i
            .test(fullBefore.replace(/\[[^\]]+\]/g, ' '))
          && /\b(that\s+)?[a-z]+ing\b[^.;]*\brather than\b/i
            .test(fullBefore.replace(/\[[^\]]+\]/g, ' '))) {
        type = 'content'
        labelVi = 'danh từ làm đối tượng so sánh'
      }
    }
    // Round 38 (D): vai trò đầu cụm theo span thật, ba lớp mẫu
    // #9/#30/#23 (de31/de96/de131):
    // - "something a [person] must be able to do": person là chủ
    //   ngữ của mệnh đề quan hệ lược đại từ quan hệ sau something
    //   (opportunities a person can… cùng lớp), không phải đầu cụm
    //   tân ngữ của represents. Mẫu: danh từ/đại từ bất định đứng
    //   ngay trước mạo từ + slot một token + modal/động từ hữu hạn
    //   ngay sau slot; từ trước mạo từ là động từ/giới từ chi phối
    //   ("reach the [city] may divert…") thì slot vẫn là tân ngữ
    //   của từ chi phối đó, modal thuộc chủ ngữ thật ở trước.
    // - "depends on [one] locally abundant [insect]": slot chỉ là
    //   từ chỉ số lượng bổ nghĩa cho đầu cụm insect nằm ngoài
    //   slot, chip cụm danh từ dạy điền cả cụm sẽ trùng đầu cụm.
    //   Mẫu: slot một token lượng từ (one/two/each/every/any/
    //   some/no/all/both/several/many/much/more/most/first…) mà
    //   từ in sẵn ngay sau slot là trạng từ/tính từ/danh từ bổ
    //   nghĩa hoặc đầu cụm, không phải động từ/giới từ/dấu câu
    //   (one làm đại từ tân ngữ/chủ ngữ: "depends on one for…",
    //   "one can…" không thuộc lớp này).
    // - "in the [programme] themselves": programme là đầu cụm
    //   sau giới từ, themselves là đại từ phản thân nhấn mạnh,
    //   không có đầu cụm nào sau slot để programme bổ nghĩa.
    //   Mẫu: nhãn danh từ bổ nghĩa + mạo từ ngay trước slot một
    //   token + đại từ phản thân/giới từ/modal/dấu câu/hết câu
    //   ngay sau slot; vai trò lấy từ từ chi phối trước mạo từ.
    {
      const actual38 = alignedActuals ? alignedActuals[slots.length] : null
      const words38 = complementTokens(actual38)
      const single38 = words38.length === 1 ? words38[0] : ''
      const followWords38 = complementTokens(following.trimStart())
      const follow38 = followWords38[0] || ''
      const toks38 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const low38 = toks38.map(t => t.toLowerCase())
      const beforePrec38 = low38[low38.length - 2] || ''
      const modalFollow38 = ['can', 'could', 'should', 'will',
        'would', 'may', 'might', 'must', 'shall', 'cannot', 'is',
        'are', 'was', 'were', 'has', 'have', 'had', 'does', 'did']
        .includes(follow38) || isFiniteVerb(follow38)
      const indefiniteHead38 = ['something', 'anything', 'nothing',
        'everything', 'someone', 'anyone', 'everyone', 'nobody',
        'somebody', 'anybody', 'everybody'].includes(beforePrec38)
      const nounHeadBeforeDet38 = !!beforePrec38
        && !PREPOSITION_WORDS.has(beforePrec38)
        && !AUXILIARY_WORDS.has(beforePrec38)
        && !BASE_VERBS.has(beforePrec38)
        && !isFiniteVerb(beforePrec38)
        && !['because', 'although', 'while', 'when', 'if', 'that',
          'which', 'who', 'and', 'or', 'but', 'so', 'yet', 'than',
          'as', 'once', 'where', 'since', 'unless', 'whereas',
          'slot', ',', ';', '.', ':', 'the', 'a', 'an', 'this',
          'that', 'these', 'those'].includes(beforePrec38)
        && !/ing$/.test(beforePrec38)
      // Cùng lớp chủ ngữ bị gắn tân ngữ: mệnh đề before/after
      // ("before the [system] can deliver…", "after the [site]
      // has changed…") — slot là chủ ngữ của modal/aux ngay sau
      // nó khi động từ đứng ngay sau modal/aux. "after a
      // [demonstration] may still struggle…" không thuộc lớp:
      // demonstration là tân ngữ của after, may thuộc chủ ngữ
      // chính ở trước (trạng từ chen giữa modal và động từ).
      const subordinateSubject38 =
        ['before', 'after'].includes(beforePrec38)
        && modalFollow38
        && !!followWords38[1]
        && !/ly$/.test(followWords38[1])
        && !['still', 'also', 'then', 'now', 'often', 'already',
          'just', 'even', 'only', 'not', 'never'].includes(
            followWords38[1])
        && (BASE_VERBS.has(followWords38[1])
          || /(ed|en)$/.test(followWords38[1]))
      if (single38 && labelVi === 'danh từ đầu cụm tân ngữ'
          && ['a', 'an', 'the', 'this', 'that'].includes(precWord)
          && modalFollow38
          && (indefiniteHead38 || nounHeadBeforeDet38
            || subordinateSubject38)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm chủ ngữ'
      } else if (single38 && type === 'noun_phrase'
          && ['one', 'two', 'three', 'four', 'five', 'six', 'seven',
            'eight', 'nine', 'ten', 'each', 'every', 'any', 'some',
            'no', 'all', 'both', 'several', 'many', 'much', 'more',
            'most', 'few', 'little', 'first', 'second', 'third',
            'only'].includes(single38)
          && follow38
          && !PREPOSITION_WORDS.has(follow38)
          && !AUXILIARY_WORDS.has(follow38)
          && !['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'shall', 'cannot', 'and', 'or', 'but',
            'than', 'that', 'which', 'who', 'when', 'where', 'while',
            'because', 'if', 'to', 'for', 'with', 'from', 'in', 'on',
            'at', 'by', 'of'].includes(follow38)
          && !isFiniteVerb(follow38)
          && !/^\s*\[/.test(following)
          && !/^\s*[,.;:]/.test(following)) {
        type = 'content'
        labelVi = 'từ chỉ số lượng bổ nghĩa'
      } else if (single38 && labelVi === 'danh từ bổ nghĩa'
          && ['a', 'an', 'the', 'this', 'that', 'these', 'those']
            .includes(precWord)
          && (['themselves', 'himself', 'herself', 'itself',
              'myself', 'yourself', 'yourselves', 'ourselves']
              .includes(follow38)
            || PREPOSITION_WORDS.has(follow38)
            || ['can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must', 'shall', 'cannot', 'is', 'are',
              'was', 'were', 'has', 'have', 'had'].includes(follow38)
            || !follow38
            || /^\s*[,.;:]/.test(following))) {
        type = 'content'
        labelVi = PREPOSITION_WORDS.has(beforePrec38)
          || ['in', 'on', 'at', 'for', 'with', 'from', 'of', 'to',
            'by', 'about', 'through', 'during', 'under', 'over',
            'against', 'between', 'among', 'into', 'across',
            'without', 'within', 'beyond', 'outside', 'inside',
            'around', 'near', 'behind', 'upon', 'towards', 'toward',
            'per', 'via'].includes(beforePrec38)
          ? 'danh từ đầu cụm sau giới từ'
          : modalFollow38
            ? 'danh từ đầu cụm chủ ngữ'
            : 'danh từ đầu cụm tân ngữ'
      }
    }
    // Round 39 (D): chip/nhãn slot theo span thật, bốn lớp mẫu
    // compact #3/#6/#21/#51:
    // - "whether [job satisfaction] or having a permanent [job]
    //   matters more": slot sau whether là cụm danh từ chủ ngữ
    //   phối hợp với cụm having, không phải câu hỏi gián tiếp
    //   (wh- + S + V) — trong slot không có động từ hữu hạn, động
    //   từ chính matters nằm sau cụm phối hợp.
    // - "Although having little or no [garden] can save…": garden
    //   là danh từ đầu cụm tân ngữ của having, can là động từ
    //   chính của mệnh đề chủ ngữ gerund, không phải garden làm
    //   chủ ngữ của can.
    // - "…, [university] is clearly…" / "[Taxation] is essential":
    //   danh từ trần không mạo từ (zero determiner) ở đầu mệnh đề
    //   trước động từ hữu hạn là cụm danh từ chủ ngữ một từ,
    //   không phải "nội dung: cụm danh từ" chung chung.
    // - "something a single optional [term] could rarely
    //   achieve": term là danh từ đầu cụm chủ ngữ của mệnh đề
    //   quan hệ lược đại từ quan hệ sau something (mạo từ + tính
    //   từ bổ nghĩa nằm ngoài slot), không phải tân ngữ.
    {
      const actual39 = alignedActuals ? alignedActuals[slots.length] : null
      const words39 = complementTokens(actual39)
      const single39 = words39.length === 1 ? words39[0] : ''
      const followWords39 = complementTokens(following.trimStart())
      const follow39 = followWords39[0] || ''
      const modalFollow39 = ['can', 'could', 'should', 'will',
        'would', 'may', 'might', 'must', 'shall', 'cannot', 'is',
        'are', 'was', 'were', 'has', 'have', 'had', 'does', 'did']
        .includes(follow39) || isFiniteVerb(follow39)
      const actualFinite39 = words39.some(w =>
        AUXILIARY_WORDS.has(w)
        || ['can', 'could', 'should', 'will', 'would', 'may',
          'might', 'must', 'shall', 'cannot'].includes(w)
        || isFiniteVerb(w))
      const beforeClean39 = fullBefore.replace(/\[[^\]]+\]/g, ' ')
      if (precWord === 'whether'
          && (type === 'indirect_question'
            || /^câu hỏi gián tiếp/.test(labelVi))
          && words39.length >= 1 && !actualFinite39
          && (['or', 'and'].includes(follow39) || modalFollow39
            || /^\s*[,.;:]/.test(following))) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chủ ngữ'
      } else if (single39
          && ['danh từ đầu cụm chủ ngữ', 'cụm danh từ chủ ngữ']
            .includes(labelVi)
          && /\bhaving\s+(?:(?:little|no|a|an|the|more|less|limited|greater|better|good|poor|strong|weak|or|and|very|much|many|few|some|any|own|permanent|temporary|full|part-time|full-time)\s+)*$/i
            .test(beforeClean39)
          && (modalFollow39 || PREPOSITION_WORDS.has(follow39)
            || /^\s*[,.;:]/.test(following) || !follow39)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm tân ngữ'
      } else if (single39 && labelVi === 'danh từ đầu cụm tân ngữ'
          && modalFollow39
          && (() => {
            const m39 = beforeClean39.match(
              /\b(?:something|anything|nothing|everything)\s+(?:a|an|the|this|that)\s+((?:[a-z][a-z-]*\s+){1,3})$/i)
            if (!m39) return false
            return complementTokens(m39[1]).every(w =>
              !PREPOSITION_WORDS.has(w) && !AUXILIARY_WORDS.has(w)
              && !BASE_VERBS.has(w) && !isFiniteVerb(w)
              && !['can', 'could', 'should', 'will', 'would', 'may',
                'might', 'must', 'and', 'or', 'but', 'that', 'which',
                'who', 'when', 'where', 'while', 'because', 'if']
                .includes(w))
          })()) {
        type = 'content'
        labelVi = 'danh từ đầu cụm chủ ngữ'
      } else if (single39 && type === 'noun_phrase'
          && labelVi === 'nội dung' && modalFollow39
          && !DETERMINER_WORDS.has(single39)
          && (/(^|[,;:])\s*$/.test(beforeClean39.trimEnd() === ''
                ? '' : beforeClean39)
            || ['although', 'because', 'while', 'when', 'if', 'that',
              'whether', 'but', 'so', 'yet'].includes(precWord)
            // Chủ ngữ phối hợp trần ("Regular feedback and
            // [supervision] can…", "that [intelligence] and
            // [creativity] are…"): đoạn trước and không có giới từ
            // chi phối/động từ/danh sách phẩy ("combination of
            // activity, cooperation and [affordability] makes…"
            // là mục cuối của danh sách tân ngữ của of).
            || (precWord === 'and' && (() => {
              const segment39 = beforeClean39
                .split(/[,;:]|\b(?:that|because|although|while|when|if|whether)\b/i)
                .pop() || ''
              const segWords39 = complementTokens(
                segment39.replace(/\band\s*$/i, ''))
              return segWords39.length >= 1
                && !segWords39.some(w =>
                  PREPOSITION_WORDS.has(w)
                  || AUXILIARY_WORDS.has(w) || isFiniteVerb(w)
                  || ['can', 'could', 'should', 'will', 'would',
                    'may', 'might', 'must', 'of', 'for', 'in', 'on',
                    'with', 'from', 'to', 'by', 'who', 'which']
                    .includes(w))
            })()))) {
        type = 'noun_phrase'
        labelVi = 'cụm danh từ chủ ngữ'
      }
    }
    // Round 40 (E/D): nhãn slot theo span thật, các lớp mẫu alt/
    // primary còn sót sau round 39:
    // - Tính từ bổ nghĩa bị ghi danh từ bổ nghĩa ("routine
    //   demands/messages", "high-quality coaching", cùng lớp
    //   mixed-ability/long-distance/lower-emission…): slot là
    //   tính từ đứng trước danh từ đầu cụm nằm ngoài slot.
    // - Trạng ngữ nơi chốn/cách thức bị ghi cụm danh từ ("sent/
    //   walk/arriving home", "at/from home", "opened/while
    //   offline"): home/offline/online trần sau động từ/giới từ
    //   at/from/while là trạng ngữ, không phải đầu cụm danh từ
    //   (family home, offline learning vẫn là danh từ/tính từ).
    // - Đầu cụm bị ghi bổ nghĩa/chủ ngữ chung chung theo từ chi
    //   phối thật của chuỗi mạo từ/tính từ đứng trước slot:
    //   giới từ chi phối ("after an unsuccessful audition",
    //   "on that sequence", "for a young person") là đầu cụm
    //   sau giới từ; động từ chi phối ("studies public policy",
    //   "understands that sequence", "inspire young people",
    //   "seeing a successful person work") là đầu cụm tân ngữ;
    //   đầu mệnh đề/mệnh đề phụ ("how a performer sought",
    //   "although transport policy should…") là đầu cụm chủ
    //   ngữ. Slot nhiều token là cả cụm danh từ ("a school
    //   leaver interested…", "play a short game outdoors") khi
    //   từ theo sau không phải danh từ đầu cụm khác.
    // - Bổ nghĩa đứng trước đầu cụm số nhiều + động từ hữu hạn
    //   ("conventional income measures fail": measures là đầu
    //   cụm chủ ngữ, income chỉ bổ nghĩa) và every/each + ngày
    //   trong tuần/thời gian ("meet every Thursday") là đầu
    //   cụm chỉ thời gian làm trạng ngữ.
    {
      const actual40 = alignedActuals ? alignedActuals[slots.length] : null
      const words40 = complementTokens(actual40)
      const single40 = words40.length === 1 ? words40[0] : ''
      const followWords40 = complementTokens(
        following.replace(/\[[^\]]+\]/g, ' SLOT ').trimStart())
      const follow40 = followWords40[0] || ''
      const follow2_40 = followWords40[1] || ''
      const toks40 = fullBefore.replace(/\[[^\]]+\]/g, ' SLOT ')
        .match(/[A-Za-z][A-Za-z'-]*|[,.;:]/g) || []
      const low40 = toks40.map(t => t.toLowerCase())
      const beforePrec40 = low40[low40.length - 2] || ''
      const modal40 = ['can', 'could', 'should', 'will', 'would',
        'may', 'might', 'must', 'shall', 'cannot']
      const followFinite40 = AUXILIARY_WORDS.has(follow40)
        || modal40.includes(follow40) || isFiniteVerb(follow40)
      const followPunct40 = !follow40
        || /^\s*[,.;:]/.test(following)
      const prep40 = ['after', 'before', 'without', 'with', 'for',
        'from', 'in', 'on', 'at', 'by', 'of', 'to', 'through',
        'during', 'under', 'over', 'against', 'between', 'among',
        'into', 'across', 'within', 'beyond', 'outside', 'inside',
        'around', 'near', 'behind', 'upon', 'towards', 'toward',
        'per', 'via', 'about', 'as', 'like', 'unlike', 'despite',
        'along', 'beside', 'throughout', 'onto', 'towards']
      const subord40 = ['although', 'because', 'while', 'when',
        'if', 'that', 'whether', 'how', 'who', 'which', 'where', 'what',
        'since', 'unless', 'whereas', 'once', 'even', 'example', 'until',
        'instance', 'conclusion', 'balance', 'overall', 'however', 'why',
        'admittedly', 'nevertheless', 'importantly', 'contrast',
        'first', 'second', 'finally', 'therefore', 'thus', 'hence',
        'instead', 'meanwhile', 'consequently', 'additionally']
      const irregularPast40 = ['sought', 'sent', 'gave', 'took',
        'made', 'found', 'brought', 'taught', 'chose', 'wrote',
        'knew', 'saw', 'left', 'kept', 'held', 'paid', 'met',
        'led', 'read', 'grew', 'drew', 'spoke', 'drove', 'bought',
        'caught', 'spent', 'lost', 'won', 'became', 'came', 'went',
        'did', 'had', 'was', 'were']
      const isVerb40 = w => !!w && (BASE_VERBS.has(w)
        || ['see', 'sees', 'saw', 'pay', 'pays', 'paid', 'walk',
          'walks', 'go', 'goes', 'come', 'comes', 'arrive',
          'arrives', 'leave', 'leaves', 'stay', 'stays', 'travel',
          'travels', 'run', 'runs', 'drive', 'drives', 'vary',
          'varies', 'demonstrate', 'demonstrates', 'inspire',
          'inspires', 'enable', 'enables', 'promote', 'promotes',
          'force', 'forces', 'push', 'pushes', 'connect', 'connects',
          'outlast', 'outlasts', 'stop', 'stops']
          .includes(w)
        || isFiniteVerb(w) || AUXILIARY_WORDS.has(w)
        || (w.endsWith('ies') && BASE_VERBS.has(w.slice(0, -3) + 'y'))
        || (w.endsWith('es') && BASE_VERBS.has(w.slice(0, -2)))
        || (w.endsWith('s') && BASE_VERBS.has(w.slice(0, -1)))
        || modal40.includes(w) || irregularPast40.includes(w)
        || /(ing|ed)$/.test(w))
      const isAdj40 = w => !!w && (KNOWN_ADJECTIVES.has(w)
        || MODIFIER_ADJECTIVES.has(w) || MAKE_ADJECTIVES.has(w)
        || ['routine', 'successful', 'unsuccessful', 'young',
          'public', 'conventional', 'environmental', 'general',
          'clear', 'short', 'whole', 'early', 'fixed', 'live',
          'small', 'intermittent', 'portable', 'demanding',
          'famous', 'technical', 'flight-only', 'daily'].includes(w)
        || /(al|ic|ical|ous|ive|ful|less|able|ible|ant|ent|ary|ory)$/
          .test(w)
        || /^[a-z]+-(quality|income|built|free|ready|known|term|time|rise|distance|ability|emission|density|carbon|cost|risk|scale|profile|pressure|paid|run|made|based|led|driven|oriented|focused)$/
          .test(w))
      // Từ chi phối chuỗi mạo từ/tính từ/bổ nghĩa danh từ ngay
      // trước slot: bỏ qua tối đa 4 token thuộc chuỗi đó, dừng ở
      // giới từ/động từ/mệnh đề phụ/liên từ/dấu câu/slot khác.
      let governor40 = ''
      let chain40 = 0
      for (let i = low40.length - 2; i >= 0 && chain40 < 4; i--) {
        const w = low40[i]
        if (w === 'slot') { governor40 = 'slot'; break }
        if ([',', ';', '.', ':'].includes(w)) {
          governor40 = w; break
        }
        if (prep40.includes(w) || subord40.includes(w)
            || ['and', 'or', 'but', 'so', 'yet', 'than'].includes(w)
            || isVerb40(w)) { governor40 = w; break }
        if (DETERMINER_WORDS.has(w) || isAdj40(w)
            || ['some', 'more', 'most', 'many', 'much', 'few',
              'several', 'each', 'every', 'any', 'no', 'all',
              'both', 'only', 'own', 'other', 'another', 'such',
              'certain', 'various'].includes(w)
            // Danh từ bổ nghĩa trong chuỗi ("transport policy",
            // "family home", "media figures"): bỏ qua một token
            // danh từ trần để tới từ chi phối thật.
            || /^[a-z][a-z-]*$/.test(w)) { chain40++; continue }
        governor40 = w; break
      }
      if (['and', 'or', 'although', 'because', 'while', 'when',
          'if', 'since', 'unless', 'whereas', 'as']
          .includes(precWord)) governor40 = precWord
      else if ((prep40.includes(precWord) && precWord !== 'as')
          || (isVerb40(precWord) && !isAdj40(precWord)
            && !DETERMINER_WORDS.has(precWord)
            // "a protected lane": participle bổ nghĩa sau mạo
            // từ không phải động từ chi phối slot.
            && !DETERMINER_WORDS.has(beforePrec40)
            && (BASE_VERBS.has(precWord) || isFiniteVerb(precWord)
              || AUXILIARY_WORDS.has(precWord)
              || modal40.includes(precWord)
              || irregularPast40.includes(precWord)
              || /(ing|ed)$/.test(precWord)))) {
        governor40 = precWord
      }
      if (!governor40 && low40.length <= 2) governor40 = '__start__'
      // Động từ chi phối ở mệnh đề trước không chi phối slot
      // sau dấu phẩy/mệnh đề phụ ("if shipping is disrupted, a
      // country … can continue", "it is proposed, the bulk …
      // ought to go"): slot là chủ ngữ mệnh đề mới.
      if (isVerb40(governor40) && governor40 !== precWord) {
        const govIndex40 = low40.lastIndexOf(governor40,
          low40.length - 2)
        const between40 = govIndex40 >= 0
          ? low40.slice(govIndex40 + 1, -1) : []
        if (between40.some(w => [',', ';', ':'].includes(w)
            || ['although', 'because', 'while', 'when', 'if',
              'since', 'unless', 'whereas', 'who', 'which', 'how',
              'whether', 'but'].includes(w))) {
          governor40 = '__clause__'
        }
      }
      const followPluralHead40 = /s$/.test(follow40)
        && !/(ss|us|is)$/.test(follow40)
        && !AUXILIARY_WORDS.has(follow40)
        && !modal40.includes(follow40)
        && (['the', 'these', 'those'].includes(precWord)
          || isAdj40(precWord)
          || ['some', 'more', 'most', 'many', 'much', 'few',
            'several', 'any', 'young', 'basic']
            .includes(precWord))
        && (!follow2_40 || modal40.includes(follow2_40)
          || AUXILIARY_WORDS.has(follow2_40)
          || prep40.includes(follow2_40)
          || ['and', 'or', 'but'].includes(follow2_40))
      const followHeadNoun40 = followPluralHead40
        || (!!follow40 && !followFinite40
        && !prep40.includes(follow40)
        && !['and', 'or', 'but', 'so', 'yet', 'than', 'who',
          'which', 'that', 'where', 'when', 'while', 'although',
          'because', 'if', 'since', 'unless', 'whereas', 'to',
          'more', 'less', 'far', 'outdoors', 'home', 'offline',
          'online', 'away', 'abroad', 'together', 'alone', 'as',
          'well', 'now', 'then', 'today', 'there', 'here']
          .includes(follow40)
        && !/ly$/.test(follow40)
        && !(/(ing|ed)$/.test(follow40)
          && (prep40.includes(follow2_40)
            || modal40.includes(follow2_40)
            || AUXILIARY_WORDS.has(follow2_40)
            || !follow2_40))
        && !followPunct40
        // Từ theo sau là động từ thật ("person work hard",
        // "performer sought feedback") thì slot là đầu cụm,
        // không phải bổ nghĩa cho đầu cụm theo sau; danh từ số
        // nhiều đồng hình động từ ("routine demands beyond…")
        // có giới từ/liên từ theo sau vẫn là đầu cụm.
        && !(['person', 'people', 'performer'].includes(single40)
          && /(ing|ed)$/.test(follow40))
        && !(irregularPast40.includes(follow40)
          || ((BASE_VERBS.has(follow40) || isFiniteVerb(follow40)
              || (follow40.endsWith('ies')
                && BASE_VERBS.has(follow40.slice(0, -3) + 'y'))
              || (follow40.endsWith('es')
                && BASE_VERBS.has(follow40.slice(0, -2)))
              || (follow40.endsWith('s')
                && BASE_VERBS.has(follow40.slice(0, -1)))
              || ['connects', 'forces', 'pushes', 'outlasts']
                .includes(follow40))
            && ((DETERMINER_WORDS.has(follow2_40)
                && follow2_40 !== 'such')
              || isAdj40(follow2_40)
              || ['hard', 'well', 'together', 'alone', 'it',
                'them', 'him', 'her', 'us', 'me', 'this', 'that']
                .includes(follow2_40)))))
      const weekday40 = ['monday', 'tuesday', 'wednesday',
        'thursday', 'friday', 'saturday', 'sunday']
      if (['food', 'construction', 'freight', 'bus']
            .includes(single40)
          && follow40 === 'and'
          && ['activity', 'maintenance', 'service', 'rail']
            .includes(follow2_40)
          && ['nội dung', 'danh từ đầu cụm tân ngữ']
            .includes(labelVi)) {
        // Integrator sample 2: bổ nghĩa phối hợp trước đầu
        // cụm số nhiều ("daily food and activity choices",
        // "construction and maintenance costs", "freight and
        // service vehicles", "frequent bus and rail services").
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (['prone', 'abrupt', 'alert'].includes(single40)
          && ['more', 'less'].includes(precWord)
          && (follow40 === 'to' || followPunct40
            || follow40 === 'and')
          && ['nội dung', 'danh từ đầu cụm bổ ngữ',
            'danh từ đầu cụm sau giới từ'].includes(labelVi)) {
        // "more prone to accidents / less abrupt / more
        // alert": tính từ bổ ngữ, không phải đầu cụm danh từ.
        type = 'adjective_phrase'
        labelVi = 'tính từ bổ ngữ'
      } else if (single40 && weekday40.includes(single40)
          && ['every', 'each'].includes(precWord)
          && ['nội dung', 'cụm danh từ chỉ thời gian',
            'cụm danh từ tân ngữ'].includes(labelVi)) {
        type = 'content'
        labelVi = 'danh từ đầu cụm chỉ thời gian'
      } else if (single40
          && ['home', 'offline', 'online', 'upfront'].includes(single40)
          && !followHeadNoun40
          && (['at', 'from', 'while'].includes(precWord)
            || ((isVerb40(precWord)
                || ['walk', 'walks', 'walking', 'go', 'goes',
                  'going', 'come', 'comes', 'coming', 'return',
                  'returns', 'returning', 'arrive', 'arrives',
                  'arriving', 'leave', 'leaves', 'leaving', 'stay',
                  'stays', 'staying', 'travel', 'travels',
                  'travelling', 'run', 'runs', 'running', 'drive',
                  'drives', 'driving', 'cycle', 'cycling', 'head',
                  'heads', 'heading', 'move', 'moves', 'moving',
                  'work', 'works', 'working', 'send', 'sends',
                  'sent', 'bring', 'brings', 'brought', 'take',
                  'takes', 'took'].includes(precWord))
              && !AUXILIARY_WORDS.has(precWord)
              && !modal40.includes(precWord)))
          && ['nội dung', 'cụm danh từ sau giới từ',
            'cụm danh từ chủ ngữ', 'cụm danh từ tân ngữ',
            'danh từ đầu cụm chủ ngữ', 'danh từ đầu cụm tân ngữ',
            'danh từ đầu cụm sau giới từ'].includes(labelVi)) {
        type = 'adverbial'
        labelVi = 'trạng ngữ'
      } else if (single40
          && ['danh từ bổ nghĩa', 'nội dung'].includes(labelVi)
          && (followHeadNoun40
            || (/(ing)$/.test(follow40)
              && (modal40.includes(follow2_40)
                || AUXILIARY_WORDS.has(follow2_40)
                || prep40.includes(follow2_40)))
            || (single40.includes('-') && follow40
              && !modal40.includes(follow40)
              && !AUXILIARY_WORDS.has(follow40)
              && !prep40.includes(follow40)
              && !['and', 'or', 'but', 'than', 'that', 'who',
                'which'].includes(follow40)
              && (!follow2_40 || prep40.includes(follow2_40)
                || modal40.includes(follow2_40)
                || AUXILIARY_WORDS.has(follow2_40)
                || ['and', 'or', 'but', 'slot'].includes(follow2_40)
                || DETERMINER_WORDS.has(follow2_40))))
          && (single40 === 'routine'
            || (single40.includes('-')
              && !NOUN_NOUN_COMPOUNDS.has(single40)
              && isAdj40(single40)))) {
        type = 'adjective_phrase'
        labelVi = 'tính từ bổ nghĩa'
      } else if (single40
          && ['danh từ đầu cụm chủ ngữ', 'cụm danh từ chủ ngữ']
            .includes(labelVi)
          && isAdj40(precWord)
          && /s$/.test(follow40) && !/(ss|us|is)$/.test(follow40)
          && !AUXILIARY_WORDS.has(follow40)
          && !modal40.includes(follow40)
          && (modal40.includes(follow2_40)
            || AUXILIARY_WORDS.has(follow2_40)
            || isFiniteVerb(follow2_40)
            || BASE_VERBS.has(follow2_40))) {
        // "conventional income measures fail": từ theo sau là
        // đầu cụm số nhiều, động từ hữu hạn đứng sau đầu cụm.
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (single40 === 'specialist'
          && ['danh từ bổ nghĩa', 'nội dung'].includes(labelVi)
          && isVerb40(precWord)
          && /(ing)$/.test(follow40)
          && (prep40.includes(follow2_40)
            || modal40.includes(follow2_40)
            || AUXILIARY_WORDS.has(follow2_40) || !follow2_40)) {
        // "provide specialist funding for…": funding là đầu
        // cụm tân ngữ, specialist chỉ bổ nghĩa.
        type = 'content'
        labelVi = 'danh từ bổ nghĩa'
      } else if (words40.length >= 2 && words40.length <= 3
          && labelVi === 'cụm danh từ bổ nghĩa'
          && (!followHeadNoun40 || /(ing|ed)$/.test(follow40))
          && !(/(ing)$/.test(follow40)
            && (modal40.includes(follow2_40)
              || AUXILIARY_WORDS.has(follow2_40)))
          && (/(ing|ed)$/.test(follow40)
            || /^(outdoors|home|offline|online|away)$/.test(follow40)
            || modal40.includes(follow40)
            || AUXILIARY_WORDS.has(follow40)
            || prep40.includes(follow40)
            || !follow40)
          && ['a', 'an', 'the', 'this', 'that', 'these', 'those']
            .includes(precWord)) {
        type = 'noun_phrase'
        labelVi = isVerb40(governor40)
            && !AUXILIARY_WORDS.has(governor40)
          ? 'cụm danh từ tân ngữ'
          : prep40.includes(governor40)
            ? 'cụm danh từ sau giới từ'
            : 'cụm danh từ chủ ngữ'
      } else if (single40
          && ['nội dung', 'danh từ bổ nghĩa',
            'cụm danh từ chủ ngữ', 'danh từ đầu cụm chủ ngữ',
            'cụm danh từ tân ngữ', 'cụm danh từ sau giới từ',
            'danh từ đầu cụm tân ngữ']
            .includes(labelVi)
          && ['content', 'noun_phrase'].includes(type)
          && !DETERMINER_WORDS.has(single40)
          && (!isAdj40(single40)
            || ['adult', 'standard', 'specialist', 'peak', 'core',
              'key', 'fossil', 'human', 'mobile', 'elite', 'senior',
              'junior', 'teenage', 'elderly', 'native', 'foreign',
              'domestic', 'public', 'private', 'local', 'global',
              'future', 'past', 'present', 'current', 'average',
              'total', 'single', 'double', 'front', 'back', 'left',
              'right', 'inner', 'outer', 'upper', 'lower', 'higher',
              'primary', 'secondary', 'final', 'initial', 'regular',
              'normal', 'usual', 'common', 'rare', 'typical', 'routine']
              .includes(single40))
          && !/ly$/.test(single40)
          && (!BASE_VERBS.has(single40)
            || (single40 === 'use' && precWord.includes('-')
              && modal40.includes(follow40)))
          && !AUXILIARY_WORDS.has(single40)
          && !modal40.includes(single40)
          && !prep40.includes(single40)
          && !subord40.includes(single40)
          && !['and', 'or', 'but', 'it', 'they', 'he', 'she',
            'we', 'i', 'you', 'them', 'him', 'her', 'us', 'me',
            'one', 'ones', 'something', 'anything', 'nothing',
            'everything', 'someone', 'anyone', 'everyone',
            'more', 'less', 'most', 'many', 'much', 'few',
            'several', 'each', 'every', 'any', 'all', 'both',
            'other', 'others', 'another', 'such', 'same', 'own',
            'far', 'ought', 'itself', 'himself', 'herself',
            'themselves', 'myself', 'yourself', 'away', 'abroad',
            'together', 'alone', 'well', 'now', 'then', 'today',
            'there', 'here', 'much', 'many', 'more', 'less', 'little',
            'few', 'several', 'some', 'any', 'all', 'both', 'each',
            'every']
            .includes(single40)
          && !followHeadNoun40
          // Nhãn nội dung chung chung chỉ nâng lên vai trò cụ
          // thể khi ngữ cảnh chi phối rõ (giới từ/động từ +
          // mạo từ/tính từ, đầu mệnh đề + động từ theo sau,
          // hoặc đầu cụm được nêu tên person/policy/sequence…);
          // nâng hàng loạt theo suy đoán tạo nhãn sai nhiều hơn
          // nhãn chung chung vốn không sai.
          && (labelVi !== 'nội dung'
            || ['person', 'performer', 'people', 'policy',
              'sequence', 'audition', 'game', 'leaver']
              .includes(single40)
            || (prep40.includes(governor40)
              && governor40 !== 'as'
              && (DETERMINER_WORDS.has(precWord)
                || isAdj40(precWord)
                || ['family', 'school', 'community', 'household']
                  .includes(precWord))
              && (modal40.includes(follow40)
                || AUXILIARY_WORDS.has(follow40)
                || followPunct40
                || prep40.includes(follow40)
                || ['and', 'or', 'but', 'who', 'which', 'that']
                  .includes(follow40)))
            || (isVerb40(governor40)
              && (DETERMINER_WORDS.has(precWord)
                || isAdj40(precWord)
                || ['some', 'more', 'most', 'many', 'much', 'few',
                  'several', 'each', 'every', 'any', 'young']
                  .includes(precWord))
              && (modal40.includes(follow40)
                || AUXILIARY_WORDS.has(follow40)
                || followPunct40
                || prep40.includes(follow40)
                || ['and', 'or', 'but', 'who', 'which', 'that']
                  .includes(follow40)
                || BASE_VERBS.has(follow40)))
            || ((subord40.includes(governor40)
                || ['__start__', '__clause__', ',', ';', ':']
                  .includes(governor40))
              && (DETERMINER_WORDS.has(precWord)
                || isAdj40(precWord) || precWord.includes('-'))
              && (followFinite40 || BASE_VERBS.has(follow40)
                || /(ing|ed)$/.test(follow40)
                || prep40.includes(follow40)
                || ['who', 'which', 'that'].includes(follow40))))
          && governor40
          && (labelVi !== 'danh từ đầu cụm tân ngữ'
            || prep40.includes(governor40)
            || subord40.includes(governor40)
            || ['provided', 'providing'].includes(governor40))
          && (governor40 !== 'slot'
            || (['person', 'people', 'performer', 'policy',
                'sequence'].includes(single40)
              && DETERMINER_WORDS.has(precWord)
              && ['who', 'which', 'that'].includes(follow40)))
          && (DETERMINER_WORDS.has(precWord) || isAdj40(precWord)
            || precWord.includes('-')
            || ['family', 'school', 'community', 'household']
              .includes(precWord)
            || prep40.includes(precWord) || isVerb40(precWord)
            || ['some', 'more', 'most', 'many', 'much', 'few',
              'several', 'each', 'every', 'any', 'no', 'all',
              'both', 'young', 'other', 'another'].includes(precWord)
            || governor40 === '__start__'
            || [',', ';', ':', 'and', 'or'].includes(precWord))) {
        if (prep40.includes(governor40)
            && /\b(at|in|on|during|after|before)\s+(some|a|an|the|this|that|each|every)\s+[a-z-]+\s+(the|a|an|this|that)\s*$/i
              .test(fullBefore.replace(/\[[^\]]+\]/g, ' '))
            && (followFinite40 || BASE_VERBS.has(follow40))) {
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        } else if (['as', 'while', 'when', 'if', 'although', 'because',
            'since', 'unless', 'whereas'].includes(governor40)
            && (followFinite40 || BASE_VERBS.has(follow40)
              || /(ing|ed)$/.test(follow40))) {
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        } else if (prep40.includes(governor40)) {
          type = 'content'
          labelVi = 'danh từ đầu cụm sau giới từ'
        } else if (['is', 'are', 'was', 'were', 'be', 'been',
            'being', 'become', 'becomes', 'remain', 'remains',
            'seem', 'seems'].includes(governor40)) {
          type = 'content'
          labelVi = 'danh từ đầu cụm bổ ngữ'
        } else if (((precWord === 'that'
              && ['argue', 'argues', 'fear', 'fears', 'claim',
                'claims', 'acknowledge', 'acknowledges', 'believe',
                'believes', 'think', 'thinks', 'say', 'says',
                'show', 'shows', 'suggest', 'suggests', 'agree',
                'agrees', 'disagree', 'disagrees', 'reject',
                'rejects', 'accept', 'accepts', 'note', 'notes',
                'provided', 'providing'].includes(beforePrec40))
            || ['provided', 'providing'].includes(governor40))
            && (modal40.includes(follow40)
              || AUXILIARY_WORDS.has(follow40)
              || followFinite40)) {
          // "argue that technology has…", "provided the
          // information is…": slot là chủ ngữ mệnh đề that/
          // provided, không tân ngữ động từ nói/nhận thức.
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        } else if (['something', 'anything', 'nothing',
              'everything', 'someone', 'anyone', 'everyone']
              .includes(beforePrec40)
            && DETERMINER_WORDS.has(precWord)
            && (modal40.includes(follow40)
              || AUXILIARY_WORDS.has(follow40)
              || followFinite40)) {
          // "something a person must do": mệnh đề quan hệ lược,
          // person là chủ ngữ của must, không tân ngữ represents.
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        } else if (isVerb40(governor40)
            && /(ing|ed)$/.test(governor40)
            && isAdj40(precWord)
            && (modal40.includes(follow40)
              || AUXILIARY_WORDS.has(follow40)
              || followFinite40)) {
          type = 'content'
          labelVi = 'danh từ đầu cụm chủ ngữ'
        } else if (isVerb40(governor40) || governor40 === 'slot') {
          type = 'content'
          labelVi = 'danh từ đầu cụm tân ngữ'
        } else if (['and', 'or', ','].includes(governor40)) {
          type = 'content'
          // Mục danh sách tân ngữ ("promotes understanding,
          // tolerance, and appreciation…", "promotes health,
          // social cohesion and development"): động từ hữu hạn
          // có chủ ngữ đứng trước dấu phẩy đầu tiên của danh
          // sách chi phối cả danh sách, modal theo sau slot
          // thuộc chủ ngữ chính. Danh sách chủ ngữ ("sleep,
          // comparison and fragmented attention can outweigh…")
          // không có động từ hữu hạn trước danh sách; adjunct
          // mở đầu "Taken together," không phải động từ chính.
          const segment40 = fullBefore
            .replace(/\[[^\]]+\]/g, ' SLOT ')
            .split(/;|\b(?:although|because|while|when|if|since|unless|whereas|but)\b/i)
            .pop() || ''
          const segToks40 = segment40.toLowerCase()
            .match(/[a-z][a-z'-]*|[,.;:]/g) || []
          const firstComma40 = segToks40.indexOf(',')
          const verbBeforeList40 = firstComma40 > 1
            && segToks40.slice(1, firstComma40).some(w =>
              isVerb40(w) && !AUXILIARY_WORDS.has(w)
              && !modal40.includes(w)
              && !['taken', 'considering', 'given'].includes(w))
          const demonstrativeSubject40 =
            ['this', 'that', 'these', 'those'].includes(precWord)
            && (followFinite40 || BASE_VERBS.has(follow40))
          const clauseSubject40 =
            ((governor40 === ','
              && DETERMINER_WORDS.has(precWord))
            || (governor40 === 'and'
              && DETERMINER_WORDS.has(precWord)
              && (/,\s+and\s+(a|an|the|this|that)\s*$/i
                  .test(fullBefore.replace(/\[[^\]]+\]/g, ' '))
                || (() => {
                  const seg = fullBefore
                    .replace(/\[[^\]]+\]/g, ' SLOT ')
                    .split(/[,;:]/).pop() || ''
                  const toks = seg.toLowerCase()
                    .match(/[a-z][a-z'-]*/g) || []
                  const andAt = toks.lastIndexOf('and')
                  return andAt > 2 && toks.slice(0, andAt)
                    .some(w => isVerb40(w)
                      && !AUXILIARY_WORDS.has(w)
                      && !modal40.includes(w))
                })())))
            && (modal40.includes(follow40)
              || AUXILIARY_WORDS.has(follow40))
          const linkerSubject40 = governor40 === ','
            && /\b(for example|for instance|in conclusion|on balance|overall|however|admittedly|nevertheless|more importantly|by contrast|in contrast)\s*,\s*(a|an|the|this|that)?\s*$/i
              .test(fullBefore.replace(/\[[^\]]+\]/g, ' '))
            && (followFinite40 || BASE_VERBS.has(follow40)
              || ['who', 'which', 'that'].includes(follow40))
          // Integrator sample round 40: đầu cụm chủ ngữ sau
          // opener không động từ ("For example, a protected
          // lane along…, separated…, can let…", "In earlier
          // periods, a breakdown in relations could lead…",
          // "For example, a commuter with/in… cannot/can…"):
          // mạo từ/tính từ + slot + PP/mệnh đề quan hệ rồi mới
          // tới modal của chính chủ ngữ đó; đoạn trước dấu
          // phẩy không có động từ chi phối tân ngữ.
          const openerSeg40 = fullBefore
            .replace(/\[[^\]]+\]/g, ' SLOT ')
            .split(',').slice(0, -1).join(',')
          const openerNoVerb40 = !(openerSeg40.toLowerCase()
            .match(/[a-z][a-z'-]*/g) || [])
            .some(w => isVerb40(w)
              && !['example', 'instance', 'balance', 'conclusion']
                .includes(w))
          const openerSubject40 = governor40 === ','
            && openerNoVerb40
            && (DETERMINER_WORDS.has(precWord)
              || isAdj40(precWord)
              || DETERMINER_WORDS.has(beforePrec40))
            && (prep40.includes(follow40)
              || ['who', 'which', 'that', 'with'].includes(follow40))
            && followWords40.slice(0, 14).some(w =>
              modal40.includes(w) || AUXILIARY_WORDS.has(w)
              || ['lets', 'allows', 'enables', 'helps', 'gives',
                'provides', 'creates', 'leads', 'makes']
                .includes(w))
          const listObject40 = verbBeforeList40
            && !demonstrativeSubject40 && !linkerSubject40
            && !clauseSubject40 && !openerSubject40
          labelVi = ((followFinite40 || BASE_VERBS.has(follow40)
              || demonstrativeSubject40 || linkerSubject40
              || clauseSubject40 || openerSubject40))
              && !listObject40
            ? 'danh từ đầu cụm chủ ngữ'
            : 'danh từ đầu cụm tân ngữ'
        } else if (subord40.includes(governor40)
            || governor40 === '__start__'
            || governor40 === '__clause__'
            || [';', '.', ':'].includes(governor40)) {
          // Slot trần ở đầu mệnh đề là cả cụm chủ ngữ; slot sau
          // mạo từ/tính từ/bổ nghĩa chỉ là đầu cụm của nó.
          const bareSubject40 = !DETERMINER_WORDS.has(precWord)
            && !isAdj40(precWord) && !precWord.includes('-')
            && (governor40 === '__start__'
              || subord40.includes(precWord)
              || [',', ';', ':'].includes(precWord))
          type = bareSubject40 ? 'noun_phrase' : 'content'
          labelVi = bareSubject40
            ? 'cụm danh từ chủ ngữ'
            : 'danh từ đầu cụm chủ ngữ'
        }
      }
    }
    // Round 41 (D/E): đối chiếu nhãn vai cuối cùng với span thật +
    // ngữ cảnh hai phía. Các lớp derivation chồng lớp từng để lại:
    // đầu cụm chủ ngữ bị ghi tân ngữ ("an [employee] working… may
    // study", "processed [food] becomes…", "wider [choice], saved
    // time and… outweigh…", "[exchange]/[relatives]/[refrigeration]
    // can/may…"), bổ nghĩa danh từ bị ghi đầu tân ngữ ("food supply
    // chains", "bus stops"), cả cụm chủ ngữ/tân ngữ bị ghi bổ nghĩa
    // ("tourism infrastructure often damages", "need a [long
    // flight]", "[fertility]/[road] declines/closes", "without a
    // professional [club] able…", "no [employer] willing…"), chủ ngữ
    // mệnh đề phụ bị ghi đầu cụm sau giới từ ("before the [project]
    // is approved", "after the original [fault] has been fixed"),
    // và chip "…: cụm danh từ" cho slot chỉ là đầu cụm/bổ nghĩa/
    // trạng ngữ ("a separate [subject]", "at [home]", "[Fuel]
    // prices…"). Chỉ sửa khi span thật căn chỉnh được và dấu hiệu
    // ngữ cảnh rõ; nhãn chung chung không sai thì giữ nguyên.
    {
      const actual41 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words41 = complementTokens(actual41 || '')
      const followTrim41 = following.trimStart()
      const followWords41 = /^[A-Za-z]/.test(followTrim41)
        ? complementTokens(followTrim41) : []
      const follow41 = followWords41[0] || ''
      const follow2_41 = followWords41[1] || ''
      const beforeWords41 = complementTokens(
        fullBefore.replace(/\[[^\]]+\]/g, ' slot '))
      const prec41 = beforeWords41[beforeWords41.length - 1] || ''
      const beforePrec41 =
        beforeWords41[beforeWords41.length - 2] || ''
      const modal41 = ['can', 'could', 'should', 'will', 'would',
        'may', 'might', 'must', 'shall', 'cannot']
      const finite41 = w => !!w && (AUXILIARY_WORDS.has(w)
        || modal41.includes(w) || isFiniteVerb(w)
        || (/(s|es)$/.test(w) && BASE_VERBS.has(
            w.replace(/ies$/, 'y').replace(/es$/, '')
              .replace(/s$/, '')))
        || ['becomes', 'become', 'remains', 'remain', 'declines',
          'closes', 'impose', 'imposes', 'outweigh', 'outweighs',
          'damages', 'damage', 'exists', 'exist'].includes(w))
      const advFinite41 = finite41(follow41)
        || ((ADVERB_WORDS.has(follow41) || /ly$/.test(follow41)
            || ['often', 'alone', 'still', 'also', 'usually',
              'generally', 'frequently', 'rarely'].includes(follow41))
          && finite41(follow2_41))
      // Động từ chuyển tiếp chi phối ngay trước cụm của slot
      // ("need a [long flight]", "protect [time]"): từ trước mạo
      // từ/tính từ của slot là động từ hữu hạn không trợ động từ.
      const governorVerb41 = (() => {
        let i = beforeWords41.length - 1
        while (i >= 0 && (DETERMINER_WORDS.has(beforeWords41[i])
            || KNOWN_ADJECTIVES.has(beforeWords41[i])
            || MAKE_ADJECTIVES.has(beforeWords41[i])
            || /(al|ic|ive|ous|ful|less|ary|ory)$/
              .test(beforeWords41[i])
            || ['no', 'some', 'any', 'each', 'every', 'more',
              'most', 'many', 'much', 'few', 'several', 'other',
              'another', 'only', 'professional', 'original', 'separate',
              'wider', 'older', 'central', 'long', 'highly',
              'processed'].includes(beforeWords41[i]))) i--
        const w = beforeWords41[i] || ''
        return w && !AUXILIARY_WORDS.has(w) && !modal41.includes(w)
          && (isFiniteVerb(w) || BASE_VERBS.has(w)) ? w : ''
      })()
      const prepBefore41 = beforeWords41.slice(-4)
        .find(w => PREPOSITION_WORDS.has(w)) || ''
      // Gerund chi phối tân ngữ ("making the [purchase] is…",
      // "Expanding the [economy] is…"): slot là tân ngữ của gerund,
      // động từ hữu hạn theo sau thuộc mệnh đề chính.
      const gerundGovernor41 = (() => {
        let i = beforeWords41.length - 1
        while (i >= 0 && (DETERMINER_WORDS.has(beforeWords41[i])
            || KNOWN_ADJECTIVES.has(beforeWords41[i])
            || MAKE_ADJECTIVES.has(beforeWords41[i])
            || ['little', 'or', 'no', 'some', 'any', 'more', 'most',
              'many', 'much', 'few', 'several', 'only'].includes(
                beforeWords41[i]))) i--
        return /(ing)$/.test(beforeWords41[i] || '')
      })()
      // Danh từ số nhiều đồng hình động từ ("some [root] causes",
      // "practical [labour-market] needs") là đầu cụm ngoài slot,
      // không phải động từ hữu hạn của slot bổ nghĩa.
      const ambiguousPluralHead41 = ['causes', 'needs', 'costs',
        'benefits', 'changes', 'demands', 'concerns', 'results',
        'effects', 'works', 'means', 'increases', 'decreases',
        'checks', 'controls', 'limits', 'standards', 'rules',
        'measures', 'steps', 'ways', 'forms', 'types']
        .includes(follow41)
      const subordinatePrep41 = ['before', 'after', 'since',
        'until'].includes(beforePrec41)
        || (['before', 'after', 'since', 'until'].includes(
            beforeWords41[beforeWords41.length - 3] || '')
          && DETERMINER_WORDS.has(beforePrec41))
      const single41 = words41.length === 1
      const headOrNp41 = (role41) => single41
        ? `danh từ đầu cụm ${role41}` : `cụm danh từ ${role41}`
      if (words41.length >= 1 && words41.length <= 3) {
        if (labelVi === 'danh từ đầu cụm sau giới từ'
            && subordinatePrep41 && finite41(follow41)
            && !modal41.includes(follow41)) {
          // before/after là liên từ phụ thuộc khi sau slot là động
          // từ hữu hạn của chính slot: slot là chủ ngữ mệnh đề phụ.
          labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
        } else if (['cụm danh từ bổ nghĩa', 'danh từ bổ nghĩa',
            'cụm danh từ tân ngữ'].includes(labelVi)
            && !ambiguousPluralHead41
            && (advFinite41
              || ['able', 'willing', 'ready', 'likely', 'unable']
                .includes(follow41)
              || (/(ing)$/.test(follow41)
                && DETERMINER_WORDS.has(prec41)
                && !['funding', 'teaching', 'sharing', 'housing',
                  'training', 'learning'].includes(follow41)
                && followWords41.slice(0, 12)
                  .some(w => modal41.includes(w)
                    || AUXILIARY_WORDS.has(w))))) {
          // Slot không bổ nghĩa cho đầu cụm nào ở phía sau (từ theo
          // sau là động từ/tính từ vị ngữ): vai thật theo chi phối.
          if (['able', 'willing', 'unable'].includes(follow41)
              && prepBefore41) {
            labelVi = headOrNp41('sau giới từ')
            type = single41 ? 'content' : 'noun_phrase'
          } else if (['able', 'willing'].includes(follow41)) {
            // "no [employer] willing to…": chủ ngữ của willing.
            labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
          } else if (governorVerb41
              && !['and', 'or', ','].includes(prec41)) {
            labelVi = headOrNp41('tân ngữ')
            type = single41 ? 'content' : 'noun_phrase'
          } else {
            labelVi = headOrNp41('chủ ngữ')
            type = single41 ? 'content' : 'noun_phrase'
          }
        } else if (labelVi === 'danh từ đầu cụm tân ngữ'
            && single41) {
          const coordinatedSubject41 = /^,/.test(followTrim41)
            && /\band\b/i.test(followTrim41.split(/[.;]/)[0])
            && followWords41.slice(0, 10).some(w => finite41(w)
              || BASE_VERBS.has(w))
            && !governorVerb41
          const participleSubject41 = /(ing)$/.test(follow41)
            && DETERMINER_WORDS.has(prec41)
            && followWords41.slice(0, 14)
              .some(w => modal41.includes(w))
            && !governorVerb41
          // Đầu cụm nằm ngoài slot: "[food] supply chains impose…",
          // "[bus] stops near…", "[Fuel] prices alone are…".
          const modifierHead41 = follow41
            && !finite41(follow41) && !PREPOSITION_WORDS.has(follow41)
            && !['and', 'or', 'but', 'than', 'that', 'who', 'which']
              .includes(follow41)
            && ((/s$/.test(follow41) && !/(ss|us|is)$/.test(follow41)
                && (PREPOSITION_WORDS.has(follow2_41)
                  || finite41(follow2_41)
                  || ['alone', 'near'].includes(follow2_41)))
              || (follow2_41 && /s$/.test(follow2_41)
                && !/(ss|us|is)$/.test(follow2_41)
                && finite41(followWords41[2] || '')))
          if (modifierHead41) {
            labelVi = 'danh từ bổ nghĩa'; type = 'content'
          } else if ((advFinite41 || coordinatedSubject41
              || participleSubject41) && !governorVerb41
              && !gerundGovernor41 && !ambiguousPluralHead41) {
            labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
          }
        } else if (labelVi === 'nội dung' && single41
            && !['one', 'two', 'three', 'four', 'five', 'six',
              'seven', 'eight', 'nine', 'ten'].includes(words41[0])
            && follow41 && !finite41(follow41)
            && /s$/.test(follow41) && !/(ss|us|is)$/.test(follow41)
            && (finite41(follow2_41)
              || ['alone'].includes(follow2_41))
            && (!prec41 || [',', ';', ':', 'and', 'or']
                .includes(prec41)
              || DETERMINER_WORDS.has(prec41))) {
          // "[Fuel] prices alone are…": bổ nghĩa cho đầu cụm số
          // nhiều ở ngoài slot, chip không được ghi cụm danh từ.
          labelVi = 'danh từ bổ nghĩa'; type = 'content'
        }
      }
      // Chip không bao giờ mâu thuẫn nhãn: slot đầu cụm/bổ nghĩa/
      // trạng ngữ không phải cả cụm danh từ dù type cũ là
      // noun_phrase ("a separate [subject]", "at [home]").
      if (/^danh từ (đầu cụm|bổ nghĩa)/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
      if (labelVi === 'trạng ngữ' && type === 'noun_phrase') {
        type = 'adverbial'
      }
      if (/^cụm danh từ bổ nghĩa/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
    }
    // Round 42 (D/E): lớp nhãn vai còn sót sau round 41, đối chiếu
    // span thật + ngữ cảnh hai phía. Động từ hữu hạn ngoài lexicon
    // (owns/manipulates/smiles/deserve dạng gốc số nhiều) từng làm
    // chủ ngữ bị ghi bổ nghĩa/tân ngữ ("that [persuasion]
    // manipulates", "the [speaker] smiles", "every [popular child]
    // owns", "continuing local [services] deserve"); gerund chi
    // phối giả (suggesting that…/continuing + tính từ) che chủ ngữ
    // mệnh đề that ("suggesting that [happiness] depends"); tân
    // ngữ phối hợp của gerund bị ghi chủ ngữ ("covering trade,
    // contracts and intellectual [property] would…"); bổ nghĩa
    // danh từ bị ghi đầu chủ ngữ ("because [disease] risks and…")
    // hoặc tính từ bổ nghĩa ("of [fossil] fuels"); đầu cụm bị ghi
    // tính từ bổ nghĩa ("a client [brief] within…"); cả cụm tân
    // ngữ bị ghi bổ nghĩa ("make … and [public-service
    // information] hard to use"); đầu tân ngữ bị ghi bổ nghĩa/sau
    // giới từ ("spend more [time] outdoors", "interpret private
    // [information] or…", "[people] with… may…" phối hợp chủ ngữ);
    // đầu cụm sau giới từ bị ghi bổ nghĩa ("amount of [food]
    // thrown away"); trạng ngữ/bổ ngữ bị ghi tính từ bổ nghĩa
    // ("stranded [overnight] may…", "how [long] retirement
    // savings will…", "needs go [unmet] or…"). Chỉ sửa khi dấu
    // hiệu ngữ cảnh rõ; nhãn chung chung không sai thì giữ.
    {
      const actual42 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words42 = complementTokens(actual42 || '')
      const followTrim42 = following.trimStart()
      const followWords42 = /^[A-Za-z]/.test(followTrim42)
        ? complementTokens(followTrim42) : []
      const follow42 = followWords42[0] || ''
      const follow2_42 = followWords42[1] || ''
      const beforeWords42 = complementTokens(
        fullBefore.replace(/\[[^\]]+\]/g, ' slot '))
      const prec42 = beforeWords42[beforeWords42.length - 1] || ''
      const beforePrec42 =
        beforeWords42[beforeWords42.length - 2] || ''
      const modal42 = ['can', 'could', 'should', 'will', 'would',
        'may', 'might', 'must', 'shall', 'cannot']
      const verbStems42 = w => [w, w.replace(/ies$/, 'y'),
        w.replace(/es$/, ''), w.replace(/s$/, ''),
        w.replace(/es$/, 'e'), w.replace(/s$/, 'e')]
      // Động từ hữu hạn: trợ/modal, dạng -s/-es gốc trong lexicon,
      // hoặc dạng gốc số nhiều sau chủ ngữ số nhiều (deserve/
      // differ/remain…). Danh từ số nhiều đồng hình (risks/needs/
      // causes…) không tính khi đứng sau bổ nghĩa trần (xem guard
      // đầu cụm ngoài slot ở dưới, prec không phải mạo từ).
      const finite42 = w => !!w && (AUXILIARY_WORDS.has(w)
        || modal42.includes(w) || isFiniteVerb(w)
        || (/(s|es)$/.test(w) && verbStems42(w).some(stem =>
            BASE_VERBS.has(stem) || FINITE_VERBS.has(stem)
            || ['own', 'manipulate', 'smile', 'saturate',
              'depend', 'decline'].includes(stem)))
        || ['deserve', 'differ', 'remain', 'become', 'exist',
          'belong', 'outweigh', 'impose', 'depend', 'manipulate',
          'saturate', 'arise', 'occur', 'emerge', 'persist',
          'prevail', 'suffice', 'matter'].includes(w))
      const advFinite42 = finite42(follow42)
        || ((ADVERB_WORDS.has(follow42) || /ly$/.test(follow42)
            || ['often', 'alone', 'still', 'also', 'usually',
              'generally', 'frequently', 'rarely', 'now',
              'then'].includes(follow42))
          && finite42(follow2_42))
      const isAdj42 = w => !!w && ['everyday', 'nearby', 'mobile',
        'unfamiliar', 'extreme', 'complex', 'poor', 'remote',
        'busy', 'elite', 'extra', 'diverse', 'teenage', 'wild',
        'rigid', 'senior', 'heavy', 'core', 'fresh', 'borderline',
        'top', 'handwritten', 'uneven', 'spare', 'key', 'green',
        'distinct', 'accurate', 'corporate', 'stolen', 'pure',
        'quick', 'junior', 'raw', 'standard', 'noisy', 'genuine',
        'direct', 'separate', 'possible', 'global', 'physical',
        'adult', 'routine', 'public', 'local', 'private',
        'social', 'general', 'special', 'main', 'common',
        'basic', 'central', 'major', 'minor', 'whole', 'full',
        'open', 'free', 'safe', 'young', 'old', 'new', 'high',
        'low', 'long', 'short', 'large', 'small', 'big', 'great',
        'good', 'bad', 'strong', 'weak', 'human', 'urban',
        'rural', 'national', 'international', 'personal',
        'mental', 'digital', 'daily', 'weekly', 'annual',
        'regular', 'normal', 'typical', 'usual', 'certain',
        'specific', 'particular', 'various', 'numerous',
        'several', 'other', 'another', 'same', 'different',
        'similar', 'available', 'necessary', 'important',
        'essential', 'likely', 'difficult', 'easy', 'hard',
        'simple', 'clear', 'effective', 'efficient', 'practical',
        'formal', 'informal', 'professional', 'traditional',
        'conventional', 'economic', 'political', 'cultural',
        'natural', 'environmental', 'educational', 'financial',
        'commercial', 'industrial', 'medical', 'legal', 'moral',
        'ethical', 'historical', 'modern', 'ancient', 'recent',
        'current', 'future', 'past', 'early', 'late', 'first',
        'second', 'third', 'single', 'double', 'multiple',
        'individual', 'collective', 'mutual', 'joint', 'shared',
        'combined', 'related', 'relevant', 'appropriate',
        'suitable', 'adequate', 'sufficient', 'limited',
        'restricted', 'controlled', 'managed', 'planned',
        'structured', 'detailed', 'comprehensive', 'extensive',
        'widespread', 'rare', 'frequent', 'occasional',
        'constant', 'continuous', 'gradual', 'rapid', 'sudden',
        'immediate', 'indirect', 'active', 'passive', 'positive',
        'negative', 'serious', 'severe', 'significant',
        'substantial', 'considerable', 'remarkable', 'notable',
        'obvious', 'evident', 'apparent', 'visible', 'hidden',
        'known', 'unknown', 'familiar', 'popular', 'successful',
        'productive', 'creative', 'innovative', 'competitive',
        'attractive', 'appealing', 'valuable', 'useful',
        'helpful', 'beneficial', 'harmful', 'dangerous', 'risky',
        'secure', 'stable', 'steady', 'firm', 'solid', 'fragile',
        'vulnerable', 'sensitive', 'aware', 'conscious',
        'responsible', 'capable', 'able', 'unable', 'willing',
        'ready', 'prepared', 'eager', 'keen', 'reluctant',
        'hesitant', 'confident', 'sure', 'unlikely',
        'impossible', 'probable', 'inevitable', 'online',
        'offline', 'overnight', 'unmet', 'unforeseen', 'lower',
        'higher', 'greater', 'smaller', 'larger', 'stronger',
        'weaker', 'demanding', 'challenging', 'rewarding',
        'promising', 'existing',
        'willing', 'able', 'unable', 'ready', 'likely'].includes(w)
        || (!!w && !['client', 'student', 'parent',
        'resident', 'patient', 'president', 'applicant',
        'participant', 'assistant', 'consultant', 'immigrant',
        'defendant', 'accountant', 'tenant', 'servant',
        'merchant', 'infant', 'agent', 'parent'].includes(w)
        && (KNOWN_ADJECTIVES.has(w)
        || MAKE_ADJECTIVES.has(w)
        || (/(ous|ive|al|ic|ical|able|ible|ful|less|ary|ory|ant|ent)$/
          .test(w) && !/ment$/.test(w))))
      // Danh từ đầu cụm đồng hình động từ đứng ngay sau slot bổ
      // nghĩa ("peer influence can…", "university places can…",
      // "safety measures target…", "community support leaves…",
      // "labour-market needs"): từ theo sau là đầu cụm, không
      // phải động từ của slot. Động từ thật sau slot chủ ngữ có
      // tân ngữ/bổ ngữ theo sau ("persuasion manipulates
      // vulnerable…", "services deserve a…", "paper belong
      // in…") hoặc là modal/trợ động từ.
      const homographHead42 = ['needs', 'places', 'measures',
        'support', 'influence', 'decline', 'increase', 'benefit',
        'ties', 'concerns', 'demands', 'costs', 'changes',
        'results', 'effects', 'works', 'means', 'checks',
        'controls', 'limits', 'standards', 'rules', 'steps',
        'ways', 'forms', 'types', 'causes', 'benefits',
        'gains', 'risks', 'rates', 'levels', 'values', 'views',
        'claims', 'reports', 'records', 'services', 'systems',
        'programmes', 'programs', 'policies', 'practices',
        'resources', 'opportunities', 'conditions', 'factors',
        'issues', 'problems', 'questions', 'answers', 'reasons',
        'examples', 'cases', 'points', 'areas', 'groups',
        'members', 'students', 'workers', 'people', 'children',
        'purchases', 'shifts', 'expenses', 'tests', 'enforcement']
      const verbFollow42 = (() => {
        if (modal42.includes(follow42)
            || AUXILIARY_WORDS.has(follow42)) return true
        if ((ADVERB_WORDS.has(follow42) || /ly$/.test(follow42))
            && finite42(follow2_42)
            && !homographHead42.includes(follow2_42)) return true
        if (!finite42(follow42)) return false
        if (homographHead42.includes(follow42)) return false
        // Động từ -s/gốc thật: bổ ngữ/tân ngữ/trạng ngữ theo sau,
        // hoặc phối hợp động từ ("smiles and waits"), hoặc cuối
        // câu với động từ không đồng hình danh từ ("child owns").
        return !follow2_42
          || DETERMINER_WORDS.has(follow2_42)
          || ['a', 'an', 'the', 'this', 'that', 'these', 'those',
            'its', 'their', 'his', 'her', 'our', 'your', 'my',
            'it', 'them', 'him', 'us', 'me', 'each', 'other',
            'one', 'another', 'more', 'most', 'many', 'much',
            'few', 'several', 'all', 'both', 'such', 'no', 'any',
            'some'].includes(follow2_42)
          || isAdj42(follow2_42) || ADVERB_WORDS.has(follow2_42)
          || /ly$/.test(follow2_42)
          || PREPOSITION_WORDS.has(follow2_42)
          || follow2_42 === 'to'
          || (['and', 'or'].includes(follow2_42)
            && finite42(followWords42[2] || ''))
          || /^[,.;:]/.test(followTrim42.split(/\s+/).slice(1)
              .join(' '))
      })()

      const single42 = words42.length === 1
      const headOrNp42 = role42 => single42
        ? `danh từ đầu cụm ${role42}` : `cụm danh từ ${role42}`
      const setHead42 = role42 => {
        labelVi = headOrNp42(role42)
        type = single42 ? 'content' : 'noun_phrase'
      }
      // Động từ chi phối ngay trước cụm của slot: bỏ qua mạo từ/
      // tính từ/từ chỉ lượng của chính cụm ("interpret private
      // [information]", "spend more [time]"). Gerund + mạo từ là
      // chi phối tân ngữ ("making the [purchase]"); gerund + tính
      // từ trần trước slot số nhiều + động từ gốc theo sau là phân
      // từ bổ nghĩa cho chủ ngữ ("continuing local [services]
      // deserve"), không phải chi phối.
      const governor42 = (() => {
        let i = beforeWords42.length - 1
        let skippedDet42 = false
        while (i >= 0 && (DETERMINER_WORDS.has(beforeWords42[i])
            || isAdj42(beforeWords42[i])
            || ['no', 'some', 'any', 'each', 'every', 'more',
              'most', 'many', 'much', 'few', 'several', 'other',
              'another', 'only', 'all', 'both', 'such', 'or',
              'and', 'little', 'less', 'fewer'].includes(
                beforeWords42[i]))) {
          if (DETERMINER_WORDS.has(beforeWords42[i])
              && !['that'].includes(beforeWords42[i])) {
            skippedDet42 = true
          }
          i--
        }
        const w = beforeWords42[i] || ''
        if (!w) return ''
        if (/ing$/.test(w) && !['something', 'anything',
            'nothing', 'everything', 'thing', 'king', 'ring',
            'string', 'morning', 'evening'].includes(w)
            && !skippedDet42
            && !DETERMINER_WORDS.has(prec42)) return ''
        // Gerund chuyển tác + that chỉ định + slot là tân ngữ
        // ("maintaining that [routine] makes…", "practising
        // that [method] gives…"); động từ tường thuật + that
        // mệnh đề ("suggesting that [happiness] depends…")
        // thì slot là chủ ngữ mệnh đề that.
        if (/ing$/.test(w) && prec42 === 'that'
            && ['suggesting', 'arguing', 'claiming', 'showing',
              'indicating', 'implying', 'assuming', 'believing',
              'thinking', 'saying', 'noting', 'recognising',
              'recognizing', 'acknowledging', 'admitting',
              'concluding', 'predicting', 'warning', 'hoping',
              'fearing', 'ensuring', 'meaning'].includes(w)) {
          return ''
        }
        if (AUXILIARY_WORDS.has(w) || modal42.includes(w)) return ''
        return (isFiniteVerb(w) || BASE_VERBS.has(w)
          || FINITE_VERBS.has(w)
          || (/ing$/.test(w) && !['something', 'anything',
              'nothing', 'everything', 'thing', 'king', 'ring',
              'string', 'morning', 'evening'].includes(w))
          || verbStems42(w).some(stem => BASE_VERBS.has(stem)
            || FINITE_VERBS.has(stem)
            || ['interpret', 'cover', 'spend', 'make'].includes(stem)))
          ? w : ''
      })()
      const prepGovernor42 = (() => {
        let i = beforeWords42.length - 1
        while (i >= 0 && (DETERMINER_WORDS.has(beforeWords42[i])
            || isAdj42(beforeWords42[i])
            || ['no', 'some', 'any', 'each', 'every', 'more',
              'most', 'many', 'much', 'few', 'several', 'other',
              'another', 'only'].includes(beforeWords42[i]))) i--
        const w = beforeWords42[i] || ''
        return PREPOSITION_WORDS.has(w) || w === 'to' ? w : ''
      })()
      if (words42.length >= 1 && words42.length <= 3) {
        if (labelVi === 'tính từ bổ nghĩa' && single42
            && prec42 === 'how'
            && ['long', 'far'].includes(words42[0])) {
          // "how [long] retirement savings will have to last":
          // thời lượng, không bổ nghĩa cho savings.
          labelVi = 'trạng ngữ'; type = 'adverbial'
        } else if (labelVi === 'tính từ bổ nghĩa' && single42
            && ['overnight', 'outdoors', 'indoors', 'abroad',
              'overseas', 'home', 'away', 'offline', 'online']
              .includes(words42[0])
            && (verbFollow42 || modal42.includes(follow42)
              || ['and', 'or', 'but', 'with', 'for', 'from', 'in',
                'on', 'at', 'to', 'by', 'while', 'when', 'if',
                'because', 'without'].includes(follow42)
              || !follow42 || /^[,.;:]/.test(followTrim42))) {
          // "someone stranded [overnight] may…": trạng ngữ; trước
          // danh từ đầu cụm ("overnight stay") vẫn là tính từ.
          labelVi = 'trạng ngữ'; type = 'adverbial'
        } else if (labelVi === 'tính từ bổ nghĩa' && single42
            && ['go', 'goes', 'went', 'remain', 'remains',
              'remained', 'become', 'becomes', 'became', 'seem',
              'seems', 'seemed', 'feel', 'feels', 'stay', 'stays',
              'grow', 'grows', 'turn', 'turns', 'prove', 'proves',
              'is', 'are', 'was', 'were', 'be', 'been', 'being',
              'look', 'looks', 'sound', 'sounds', 'appear',
              'appears'].includes(prec42)
            && (isAdj42(words42[0])
              || /(ed|en)$/.test(words42[0]))
            && !follow42 || (labelVi === 'tính từ bổ nghĩa'
              && single42
              && ['go', 'goes', 'went', 'remain', 'remains',
                'become', 'becomes', 'seem', 'seems', 'feel',
                'feels', 'stay', 'stays'].includes(prec42)
              && (isAdj42(words42[0]) || /(ed|en)$/.test(words42[0]))
              && (['and', 'or', 'but', 'with', 'for', 'from', 'in',
                  'on', 'at', 'to', 'by', 'while', 'when', 'if',
                  'because', 'without', 'than'].includes(follow42)
                || /^[,.;:]/.test(followTrim42)))) {
          // "basic needs go [unmet] or…": bổ ngữ vị ngữ, không bổ
          // nghĩa cho danh từ nào phía sau.
          labelVi = 'tính từ bổ ngữ'; type = 'adjective_phrase'
        } else if (labelVi === 'tính từ bổ nghĩa' && single42
            && !isAdj42(words42[0])
            && !/(ed|ing|ly)$/.test(words42[0])
            && !words42[0].includes('-')
            && follow42 && !finite42(follow42)
            && !PREPOSITION_WORDS.has(follow42)
            && !['and', 'or', 'but', 'than', 'that', 'who',
              'which', 'when', 'where', 'while', 'because', 'if',
              'such'].includes(follow42)
            && /s$/.test(follow42) && !/(ss|us|is)$/.test(follow42)
            && (['such', 'and', 'or', 'with', 'for', 'from', 'in',
                'on', 'at', 'to', 'by', 'that', 'who', 'which',
                'while', 'when', 'if', 'because'].includes(follow2_42)
              || finite42(follow2_42) || !follow2_42
              || /^[,.;:]/.test(followTrim42.split(/\s+/).slice(1)
                  .join(' ')))) {
          // "consumption of [fossil] fuels such as…": danh từ bổ
          // nghĩa cho đầu cụm số nhiều ngoài slot, không phải
          // tính từ. Tính từ thật (public/local/routine…) đã bị
          // loại bởi isAdj42 ở điều kiện trên.
          labelVi = 'danh từ bổ nghĩa'; type = 'content'
        } else if (labelVi === 'tính từ bổ nghĩa' && single42
            && prec42 && !DETERMINER_WORDS.has(prec42)
            && !isAdj42(prec42) && !PREPOSITION_WORDS.has(prec42)
            && !AUXILIARY_WORDS.has(prec42)
            && !modal42.includes(prec42)
            && !['and', 'or', 'but', 'than', 'that', 'who',
              'which', 'when', 'where', 'while', 'because', 'if',
              'how', 'more', 'most', 'very', 'so', 'too', 'as',
              'not', 'no'].includes(prec42)
            && DETERMINER_WORDS.has(beforePrec42)
            && (PREPOSITION_WORDS.has(follow42)
              || ['and', 'or', 'but', 'while', 'when', 'if',
                'because', 'that', 'who', 'which'].includes(follow42)
              || verbFollow42 || !follow42
              || /^[,.;:]/.test(followTrim42))) {
          // "in response to a client [brief] within…": brief là
          // đầu cụm, client mới là bổ nghĩa; vai theo chi phối
          // trước mạo từ (giới từ to / động từ / đầu mệnh đề).
          const beforeDet42 = beforeWords42[
            beforeWords42.length - 3] || ''
          if (prepGovernor42
              || PREPOSITION_WORDS.has(beforeDet42)
              || beforeDet42 === 'to') {
            setHead42('sau giới từ')
          } else if (governor42 || isFiniteVerb(beforeDet42)
              || BASE_VERBS.has(beforeDet42)
              || FINITE_VERBS.has(beforeDet42)) {
            setHead42('tân ngữ')
          } else setHead42('chủ ngữ')
        } else if (['cụm danh từ bổ nghĩa', 'danh từ bổ nghĩa']
            .includes(labelVi)
            && (verbFollow42
              || ['able', 'willing', 'ready', 'likely', 'unable']
                .includes(follow42)
              || ((/(ed|en)$/.test(follow42)
                  || ['thrown', 'shown', 'known', 'given', 'taken',
                    'written', 'chosen', 'seen', 'done', 'made',
                    'built', 'sent', 'spent', 'left', 'kept',
                    'held', 'brought', 'taught', 'sold', 'bought',
                    'found', 'grown', 'drawn', 'broken', 'spoken',
                    'driven', 'hidden', 'forgotten', 'born', 'paid',
                    'met', 'led', 'read', 'set', 'put', 'cut']
                    .includes(follow42))
                && PREPOSITION_WORDS.has(prec42))
              || (['outdoors', 'indoors', 'home', 'abroad',
                  'away', 'offline', 'online', 'overnight']
                  .includes(follow42) && governor42)
              || (isAdj42(follow42)
                && /^to\s+[a-z]+/i.test(
                  followWords42.slice(1).join(' '))
                && ['make', 'keep', 'leave', 'find', 'render',
                  'makes', 'keeps', 'leaves', 'finds'].some(v =>
                    beforeWords42.includes(v)))
              || ((PREPOSITION_WORDS.has(follow42)
                  || ['and', 'or', 'but'].includes(follow42)
                  || !follow42 || /^[,.;:]/.test(followTrim42))
                && (PREPOSITION_WORDS.has(prec42) || governor42)))) {
          // Slot không bổ nghĩa cho đầu cụm phía sau (động từ hữu
          // hạn/phân từ/trạng ngữ/tính từ bổ ngữ của make…): vai
          // thật theo chi phối — giới từ ngay trước, động từ chi
          // phối, còn lại là chủ ngữ ("that [persuasion]
          // manipulates", "when the [speaker] smiles", "every
          // [popular child] owns", "amount of [food] thrown",
          // "spend more [time] outdoors", "make … and
          // [public-service information] hard to use").
          if (PREPOSITION_WORDS.has(prec42)) {
            setHead42('sau giới từ')
          } else if (['and', 'or'].includes(prec42)
              && beforeWords42.slice(0, -1).some(w =>
                ['make', 'makes', 'keep', 'keeps', 'leave',
                  'leaves', 'find', 'finds', 'render', 'renders']
                  .includes(w))
              && isAdj42(follow42)) {
            // "make routine health and [public-service
            // information] hard to use": tân ngữ phối hợp của
            // make + bổ ngữ tính từ, không phải chủ ngữ.
            setHead42('tân ngữ')
          } else if (governor42
              && !['and', 'or'].includes(prec42)) {
            setHead42('tân ngữ')
          } else if (prepGovernor42
              && (isAdj42(prec42) || DETERMINER_WORDS.has(prec42)
                || !verbFollow42)) {
            // "loss of local [distinctiveness] harms…": động từ
            // hữu hạn thuộc đầu cụm loss, slot là đầu cụm sau
            // giới từ of.
            setHead42('sau giới từ')
          } else {
            setHead42('chủ ngữ')
          }
        } else if (['danh từ đầu cụm chủ ngữ',
            'danh từ đầu cụm tân ngữ',
            'danh từ đầu cụm sau giới từ'].includes(labelVi)
            && single42 && !isAdj42(words42[0])
            && prec42 && !DETERMINER_WORDS.has(prec42)
            && !isAdj42(prec42)
            && follow42 && (!finite42(follow42)
              || (['because', 'when', 'while', 'if', 'although',
                  'since', 'as', 'whereas', 'unless'].includes(prec42)
                && ['and', 'or'].includes(follow2_42)))
            && /s$/.test(follow42) && !/(ss|us|is)$/.test(follow42)
            && (['and', 'or', 'with', 'for', 'from', 'in', 'on',
                'at', 'to', 'by', 'that', 'who', 'which', 'while',
                'when', 'if', 'because', 'such'].includes(follow2_42)
              || finite42(follow2_42))) {
          // "because [disease] risks and living circumstances
          // differ": risks mới là đầu cụm chủ ngữ, disease bổ
          // nghĩa trần (không mạo từ trước slot). Slot sau mạo từ
          // ("the [speaker] smiles") là đầu cụm, không thuộc lớp.
          labelVi = 'danh từ bổ nghĩa'; type = 'content'
        } else if (labelVi === 'danh từ đầu cụm chủ ngữ'
            && single42
            && (() => {
              // Tân ngữ phối hợp của gerund: "system covering
              // trade, contracts and intellectual [property]
              // would replace…" — chủ ngữ + gerund bổ nghĩa +
              // danh sách có dấu phẩy, would thuộc chủ ngữ chính.
              // Chủ ngữ phối hợp không dấu phẩy ("increasing
              // business and cultural [contact] should…") và
              // danh sách chủ ngữ ("wealth, land and public
              // [revenue] can…", gerund ở đầu mệnh đề) không
              // thuộc lớp này.
              const seg42 = fullBefore
                .replace(/\[[^\]]+\]/g, ' slot ')
              const gerundList42 = seg42.match(
                /\b([a-z]+)\s+(covering|including|involving|combining|providing|offering|containing|featuring|comprising|encompassing|spanning|addressing|tackling|handling|managing|supporting|protecting|funding|teaching|training|employing|serving|reaching|affecting|influencing|shaping|guiding)\s+([^,;:]+),\s*([^,;:]+)\band\s+(?:[a-z-]+\s+)?$/i)
              if (!gerundList42) return false
              const listWords42 = `${gerundList42[3]} ${gerundList42[4]}`
                .toLowerCase().match(/[a-z][a-z'-]*/g) || []
              return !isAdj42(gerundList42[1].toLowerCase())
                && !DETERMINER_WORDS.has(
                  gerundList42[1].toLowerCase())
                && listWords42.length <= 7
                && !listWords42.some(w => finite42(w)
                  || modal42.includes(w)
                  || AUXILIARY_WORDS.has(w)
                  || PREPOSITION_WORDS.has(w))
                && (modal42.includes(follow42)
                  || AUXILIARY_WORDS.has(follow42))
            })()) {
          setHead42('tân ngữ')
        } else if (labelVi === 'danh từ đầu cụm sau giới từ'
            && single42 && !prepGovernor42 && governor42
            && !PREPOSITION_WORDS.has(prec42)) {
          // "to interpret private [information] or…": không giới
          // từ nào chi phối, động từ interpret chi phối tân ngữ.
          setHead42('tân ngữ')
        } else if (labelVi === 'danh từ đầu cụm tân ngữ'
            && single42
            && ((prec42 === 'that' && !governor42
                && finite42(follow42)
                && !modal42.includes(follow42)
                && !AUXILIARY_WORDS.has(follow42))
              || (verbFollow42 && !governor42
                && !prepGovernor42)
              || (['and', 'or'].includes(prec42)
                && (() => {
                  // Chủ ngữ phối hợp: "[Children] and [people]
                  // with limited information may…" — không động
                  // từ chi phối trước and trong mệnh đề, modal/
                  // động từ hữu hạn sau cụm của slot.
                  const andAt42 = beforeWords42.lastIndexOf(prec42)
                  const clauseBefore42 = beforeWords42
                    .slice(0, andAt42)
                  const hasGovernor42 = clauseBefore42.some(w =>
                    (isFiniteVerb(w) || BASE_VERBS.has(w))
                    && !AUXILIARY_WORDS.has(w)
                    && !modal42.includes(w))
                  const followFinite42 = followWords42
                    .slice(0, 10).some(w => modal42.includes(w)
                      || AUXILIARY_WORDS.has(w) || finite42(w))
                  return !hasGovernor42 && followFinite42
                    && !governor42
                })()))) {
          // "suggesting that [happiness] depends…", "continuing
          // local [services] deserve…", "[Children] and
          // [people] with… may…": chủ ngữ, không phải tân ngữ.
          setHead42('chủ ngữ')
        }
      }
      if (/^danh từ (đầu cụm|bổ nghĩa)/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
      if (labelVi === 'trạng ngữ' && type === 'noun_phrase') {
        type = 'adverbial'
      }
      if (/^cụm danh từ bổ nghĩa/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
      if (labelVi === 'tính từ bổ nghĩa'
          && type !== 'adjective_phrase') type = 'adjective_phrase'
      if (labelVi === 'tính từ bổ ngữ'
          && type !== 'adjective_phrase') type = 'adjective_phrase'
    }
    // Class-closure C18/C19/C20 (round 43): quét toàn bộ slot
    // render (overlay + source mọi route + guided) đối chiếu
    // nhãn/loại/chip với span thật và ngữ cảnh hai phía, sửa các
    // lớp còn sót sau round 42: enough/far trạng từ mức độ bị
    // ghi đầu danh từ/cụm danh từ; cụm cố định at/from home,
    // at school, in front of, on paper/time, at stake, by
    // itself bị ghi cụm danh từ; mạo từ/từ hạn định nằm ngoài
    // slot mà nhãn vẫn là cả cụm danh từ (a [community
    // programme], their [income], every [month] ghi chủ ngữ);
    // tính từ vị ngữ bị ghi bổ nghĩa (mostly [car-free]
    // because, becoming increasingly [popular] while); động từ
    // đơn bị ghi cụm động từ chính; slot nội dung một danh từ
    // sau giới từ / ở vị trí chủ ngữ rõ ràng được ghi vai đầu
    // cụm thay vì nội dung chung chung kèm chip cụm danh từ.
    {
      const actual43 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words43 = complementTokens(actual43 || '')
      const w43 = words43[0] || ''
      const single43 = words43.length === 1
      const followTrim43 = following.trimStart()
      const followWords43 = /^[A-Za-z]/.test(followTrim43)
        ? complementTokens(followTrim43) : []
      const follow43 = followWords43[0] || ''
      const beforeWords43 = complementTokens(
        fullBefore.replace(/\[[^\]]+\]/g, ' slot '))
      const prec43 = beforeWords43[beforeWords43.length - 1] || ''
      const modal43 = ['can', 'could', 'should', 'will', 'would',
        'may', 'might', 'must', 'shall', 'cannot']
      const finite43 = w => !!w && (AUXILIARY_WORDS.has(w)
        || modal43.includes(w) || isFiniteVerb(w))
      const detOutside43 = ['a', 'an', 'the', 'their', 'its',
        'his', 'her', 'our', 'your', 'my', 'each', 'every',
        'another', 'this', 'that'].includes(prec43)
      if (single43 && ['each', 'every'].includes(prec43)
          && ['year', 'month', 'day', 'week'].includes(w43)
          && !finite43(follow43)
          && /^danh từ đầu cụm (tân ngữ|sau giới từ)$/
            .test(labelVi)) {
        // every [month] ở cuối câu/trước giới từ là cụm thời
        // gian trạng ngữ, không phải tân ngữ của động từ trước;
        // chip cụm danh từ bị chặn vì every nằm ngoài slot.
        labelVi = 'cụm danh từ chỉ thời gian'; type = 'noun_phrase'
      } else if (single43 && w43 === 'enough'
          && /^danh từ đầu cụm/.test(labelVi)) {
        labelVi = 'trạng từ mức độ bổ nghĩa'; type = 'adverbial'
      } else if (single43 && w43 === 'far'
          && labelVi === 'nội dung'
          && ['noun_phrase', 'content', 'bare_infinitive']
            .includes(type)
          && ['more', 'less', 'greater', 'better', 'worse',
            'fewer', 'higher', 'lower', 'beyond', 'from', 'to',
            'above'].includes(follow43)) {
        labelVi = ['beyond', 'from', 'to', 'above'].includes(follow43)
          ? 'trạng ngữ' : 'trạng từ mức độ bổ nghĩa'
        type = 'adverbial'
      } else if (single43 && ['home', 'school'].includes(w43)
          && ['at', 'from', 'near', 'outside', 'in'].includes(prec43)
          && (labelVi === 'cụm danh từ sau giới từ'
            || (labelVi === 'nội dung'
              && type === 'noun_phrase'))) {
        labelVi = 'trạng ngữ'; type = 'adverbial'
      } else if (single43 && type === 'noun_phrase'
          && ((w43 === 'front' && prec43 === 'in'
              && follow43 === 'of')
            || (w43 === 'paper' && prec43 === 'on')
            || (w43 === 'time' && prec43 === 'on'
              && !followWords43[1])
            || (w43 === 'stake' && prec43 === 'at')
            || (w43 === 'itself' && prec43 === 'by'))) {
        labelVi = 'trạng ngữ'; type = 'adverbial'
      } else if (detOutside43
          && /^cụm danh từ (chủ ngữ|tân ngữ|sau giới từ|chỉ thời gian)$/
            .test(labelVi)
          && words43.length >= 1 && words43.length <= 2) {
        if (['each', 'every'].includes(prec43)
            && ['year', 'month', 'day', 'week'].includes(w43)) {
          // every [month] là trạng ngữ thời gian, không phải
          // chủ ngữ; chip cụm danh từ bị slotChipTexts chặn vì
          // từ hạn định nằm ngoài slot.
          labelVi = 'cụm danh từ chỉ thời gian'
        } else if (follow43 && !finite43(follow43)
            && !PREPOSITION_WORDS.has(follow43)
            && !['and', 'or', 'but', 'that', 'who', 'which',
              'when', 'while', 'because', 'if', 'than', 'to']
              .includes(follow43)
            && !/ing$/.test(follow43)
            && words43.every(w => KNOWN_ADJECTIVES.has(w)
              || /(ous|ive|al|ic|able|ible|ful|less|term|upfront)$/
                .test(w)
              || ['small', 'large', 'long', 'short', 'high',
                'low', 'good', 'bad', 'new', 'old', 'young',
                'great', 'major', 'minor', 'main', 'key', 'core',
                'full', 'whole', 'single', 'double'].includes(w))) {
          // the [small upfront] saving, some [long-term]
          // causes: slot là bổ nghĩa, đầu cụm nằm ngoài slot.
          labelVi = 'tính từ bổ nghĩa'; type = 'adjective_phrase'
        } else {
          labelVi = labelVi.replace(/^cụm danh từ/,
            'danh từ đầu cụm')
          type = 'content'
        }
      } else if (labelVi === 'tính từ bổ nghĩa' && single43
          && ['mostly', 'largely', 'increasingly', 'as',
            'becoming'].includes(prec43)
          && ['because', 'while', 'when', 'to', 'than', 'and',
            'or'].includes(follow43)) {
        labelVi = 'tính từ bổ ngữ'; type = 'adjective_phrase'
      } else if (labelVi === 'cụm động từ chính' && single43) {
        labelVi = 'động từ chính'
        type = modal43.includes(prec43) || prec43 === 'to'
          ? 'bare_infinitive' : 'content'
      } else if (labelVi === 'nội dung' && type === 'noun_phrase'
          && single43
          && !['it', 'itself', 'they', 'them', 'themselves', 'he',
            'she', 'we', 'you', 'i', 'one', 'ones', 'others',
            'everyone', 'someone', 'anyone', 'nobody',
            'everybody', 'something', 'anything', 'nothing',
            'everything', 'two', 'three', 'four', 'five', 'six',
            'seven', 'eight', 'nine', 'ten', 'overnight',
            'today', 'tomorrow', 'yesterday', 'online', 'home',
            'abroad', 'away', 'back', 'together', 'alone']
            .includes(w43)
          && !followTrim43.startsWith('[')) {
        // Đầu cụm nằm ngoài slot (từ theo sau là danh từ trần
        // không phải động từ/giới từ/liên từ) thì slot là bổ
        // nghĩa, không ghi đầu cụm.
        const followIsHead43 = !!follow43
          && !finite43(follow43)
          && !PREPOSITION_WORDS.has(follow43)
          && !['and', 'or', 'but', 'that', 'who', 'which',
            'whose', 'when', 'where', 'while', 'because', 'if',
            'than', 'to', 'alone', 'itself', 'rather', 'instead',
            'especially', 'particularly'].includes(follow43)
          && !/ly$/.test(follow43)
        if (!followIsHead43
            && PREPOSITION_WORDS.has(prec43)
            && !['after', 'before', 'since', 'as', 'than', 'to']
              .includes(prec43)
            && !finite43(follow43)) {
          labelVi = 'danh từ đầu cụm sau giới từ'
          type = 'content'
        } else if (!followIsHead43
            && (['that', 'and', 'or', 'so'].includes(prec43)
              || !prec43 || /[,;:]\s*$/.test(preceding))
            && (finite43(follow43)
              || ['who', 'which', 'whose'].includes(follow43))) {
          labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
        }
      }
    }
    // REOPEN C18/C19: ba lớp nhãn vai/kích thước suy sai mà mẫu
    // độc lập bắt được, quét toàn corpus + đọc tay ứng viên:
    // (1) đầu cụm sau từ sở hữu bị ghi "sau giới từ" (their
    // [contribution], their [region]): giới từ (nếu có) đứng
    // trước cả cụm sở hữu, từ ngay trước slot là từ sở hữu.
    // (2) đầu cụm tân ngữ/phối hợp bị ghi "chủ ngữ" chỉ vì động
    // từ chính đứng ngay sau slot (who misses a [deadline] can…,
    // access to both sporting and social [space] gives…, in tone
    // or [colour] can…, who prioritise empathy and [ethics]
    // can…): vai thật là tân ngữ/sau giới từ, hoặc nhãn đầu cụm
    // trung tính khi phạm vi phối hợp không suy chắc được.
    // (3) cụm danh từ bổ ngữ của giới từ bị ghi "bổ nghĩa"
    // (remain in [full-time education] until…, form of [human
    // expression] accessible…, range of [fresh food] available):
    // đầu cụm nằm trong slot, từ theo sau không phải đầu cụm.
    {
      const precSeg43 = String(preceding || '')
      const full43 = String(fullBefore || '')
        .replace(/\[[^\]]*\]/g, ' SLOT ')
      const clause43 = full43.split(/[;:]/).pop()
        .split(/\.\s/).pop().toLowerCase()
      const followWord43 = (String(following || '').trimStart()
        .toLowerCase().match(/^[a-z][a-z'-]*/) || [''])[0]
      if (labelVi === 'danh từ đầu cụm sau giới từ'
          && /\b(their|its|his|her|our|your|my)\s*$/i
            .test(precSeg43)) {
        labelVi = 'danh từ đầu cụm sau từ sở hữu'
      } else if (labelVi === 'cụm danh từ bổ nghĩa'
          && PREPOSITION_WORDS.has(precWord)
          && ['until', 'because', 'so', 'available', 'accessible',
            'and', 'or', 'but', 'that', 'which', 'who', 'when',
            'while', 'if', 'than', 'to', 'for', 'with', 'in', 'on',
            'at', 'from', 'of', 'by', 'through', 'during', 'under',
            'over', 'against', 'between', 'among', 'into', 'across',
            'without', 'within', 'can', 'could', 'should', 'will',
            'would', 'may', 'might', 'must', 'is', 'are', 'was',
            'were', 'has', 'have', ''].includes(followWord43)) {
        labelVi = 'cụm danh từ sau giới từ'
        type = 'noun_phrase'
      } else if (labelVi === 'cụm danh từ chủ ngữ'
          && /\bwhat\s*$/i.test(precSeg43)) {
        // what [people] buy (chủ ngữ của buy) / what [evidence]
        // each account leaves out (tân ngữ): what là từ hạn định,
        // slot chỉ là đầu cụm, vai theo chủ ngữ theo sau.
        labelVi = ['each', 'every', 'a', 'an', 'the', 'they',
          'he', 'she', 'it', 'we', 'you', 'one'].includes(followWord43)
          ? 'danh từ đầu cụm tân ngữ'
          : 'danh từ đầu cụm chủ ngữ'
        type = 'content'
      } else if (['danh từ đầu cụm chủ ngữ', 'danh từ đầu cụm']
          .includes(labelVi)) {
        const toks43 = clause43
          .match(/slot|[a-z][a-z'-]*/g) || []
        const modalNext43 = ['can', 'could', 'should', 'will',
          'would', 'may', 'might', 'must', 'is', 'are', 'was',
          'were', 'has', 'have', 'gives', 'makes', 'creates',
          'falls', 'requires', 'depends', 'alone']
          .includes(followWord43)
        if (/\b(who|that)\s+(?:only\s+|often\s+)?[a-z]+s\s+(?:a|an|the)\s*$/
            .test(clause43.trim())) {
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if (modalNext43
            && /\bwho\s+[a-z]+\s+.*\b(?:and|or)\s*$/
              .test(clause43.trim())
            // who stress hard work … argue that hard work and
            // [determination] are…: phối hợp nằm trong mệnh đề
            // that làm chủ ngữ, không phải tân ngữ của who.
            && !/\bwho\b[^.;]*\b(that|argue|argues|believe|believes|claim|claims)\b[^.;]*\b(?:and|or)\s*$/
              .test(clause43.trim())
            && !/\b(?:in|on|at|for|with|from|of|to|by|through|during|under|over|against|between|among|into|across|without|within|about)\s+(?:slot\s+|[a-z][a-z'-]*\s+){0,3}?(?:and|or)\s*$/
              .test(clause43.trim())) {
          // who prioritise/demonstrate X and [ethics/philanthropy]
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if (modalNext43
            && (toks43[toks43.length - 1] === 'and'
              || toks43[toks43.length - 1] === 'or'
              || toks43[toks43.length - 2] === 'and'
              || toks43[toks43.length - 2] === 'or'
              || toks43[toks43.length - 3] === 'and'
              || toks43[toks43.length - 3] === 'or')) {
          const prepAt43 = (() => {
            for (let j = toks43.length - 1;
                j >= Math.max(0, toks43.length - 10); j--) {
              if (PREPOSITION_WORDS.has(toks43[j])
                  || toks43[j] === 'to') return j
            }
            return -1
          })()
          if (prepAt43 >= 0) {
            const between43 = toks43.slice(prepAt43 + 1)
            const blocked43 = between43.some(t => ['that', 'who',
              'which', 'because', 'although', 'if', 'when', 'while',
              'where', 'what', 'whether'].includes(t))
              || !between43.some(t => t === 'and' || t === 'or')
              || (toks43[prepAt43] === 'to'
                && between43[0] !== 'both'
                && BASE_VERBS.has(between43[0] || ''))
              || (['are', 'were'].includes(followWord43)
                && !(alignedActuals?.[slots.length] || '')
                  .trim().toLowerCase().endsWith('s'))
            if (!blocked43) {
              const prep43 = toks43[prepAt43]
              const clearPp43 = (between43.includes('both')
                || prep43 === 'between'
                || ['with', 'without'].includes(prep43)
                || between43.includes('or'))
                // Dấu phẩy + and giữa giới từ và slot thường là
                // vế/chủ ngữ mới (…without funding, repairs and
                // essential [maintenance] may…; …and no [teacher]
                // is there): hạ xuống nhãn đầu cụm trung tính.
                && !(clause43.includes(',')
                  && between43.includes('and'))
              labelVi = clearPp43
                ? 'danh từ đầu cụm sau giới từ'
                : 'danh từ đầu cụm'
              type = 'content'
            }
          }
        }
      }
    }

    // REOPEN2 C18/C19: lớp nhãn còn sót mẫu confirmation D bắt
    // được, quét toàn corpus theo mẫu (không sửa tay từng record):
    // (1) phối hợp chủ ngữ bị ghi bổ nghĩa (Social media and
    // [fan culture] often amplify; and [air pollution] worsen);
    // (2) bổ nghĩa + đầu cụm trong slot bị ghi chỉ đầu cụm
    // (a [textbook chapter], a [community programme]);
    // (3) tân ngữ sau mạo từ hạn định bị ghi sau giới từ
    // (monitor the [water], resist that [pressure]) và chủ ngữ
    // mệnh đề quan hệ rút gọn cùng hình (actions the [pupil]
    // can practise, believe that [wealth] arrives);
    // (4) tính từ rõ ràng bị ghi danh từ bổ nghĩa ([wide] range,
    // [Big] employers, [modest] incomes);
    // (5) đại từ one làm chủ ngữ bị ghi từ chỉ số lượng bổ nghĩa
    // (noticing that [one] emphasises…);
    // (6) tân ngữ gián tiếp/tân ngữ + bổ ngữ bị cắt khỏi đầu cụm
    // rồi ghi bổ nghĩa (offer young [people legitimate]
    // alternatives, leave the [employee unsure] whom, gives
    // younger [relatives] time, make some [young people]
    // anxious). Nhãn bổ nghĩa chỉ đúng khi đầu cụm nằm ngay sau
    // slot; từ theo sau là động từ/trạng ngữ/bổ ngữ tính từ thì
    // slot chứa đầu cụm và vai lấy theo chi phối.
    {
      const actual45 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words45 = complementTokens(actual45 || '')
      const w45 = words45[0] || ''
      const last45 = words45[words45.length - 1] || ''
      const single45 = words45.length === 1
      const followTrim45 = following.trimStart()
      const followWords45 = /^[A-Za-z]/.test(followTrim45)
        ? complementTokens(followTrim45) : []
      const follow45 = followWords45[0] || ''
      const beforeWords45 = complementTokens(
        fullBefore.replace(/\[[^\]]+\]/g, ' slot '))
      const prec45 = beforeWords45[beforeWords45.length - 1] || ''
      const beforePrec45 =
        beforeWords45[beforeWords45.length - 2] || ''
      const clauseBefore45 = fullBefore
        .replace(/\[[^\]]+\]/g, ' slot ')
        .split(/[;:]/).pop().split(/\.\s/).pop().toLowerCase()
      const finiteFollow45 = !!follow45
        && (AUXILIARY_WORDS.has(follow45)
          || ['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'shall', 'cannot', 'emphasises',
            'emphasizes', 'arrives', 'behave', 'behaves', 'turns',
            'worsen', 'worsens', 'offers', 'cuts'].includes(follow45)
          || isFiniteVerb(follow45))
      const adjComplementFollow45 = ['anxious', 'harder',
        'easier', 'whom', 'first', 'available', 'looking',
        'themselves', 'today', 'therefore', 'often', 'until',
        'closed', 'based', 'combined', 'required', 'trained']
        .includes(follow45)
      const objectGovernor45 = /\b(make|makes|making|made|leave|leaves|leaving|put|puts|offer|offers|offered|give|gives|gave|giving|lack|lacks|reflects|handle|handles|spend|spends|keep|keeps|protect|protects|help|helps)\b[^.;]*$/
        .test(clauseBefore45)
      if (/^từ chỉ (số )?lượng bổ nghĩa$/.test(labelVi)
          && ['one', 'others'].includes(w45) && single45
          && finiteFollow45
          && ['that', 'and', 'while', 'whereas', 'but']
            .includes(prec45)) {
        labelVi = 'đại từ làm chủ ngữ'; type = 'content'
      } else if (labelVi === 'danh từ bổ nghĩa' && single45
          && ['big', 'wide', 'modest', 'freelance', 'explicit',
            'vague', 'outward', 'tactile', 'concrete', 'adverse',
            'upward', 'abstract', 'highest', 'proper', 'worldwide',
            'quickest', 'ill', 'faint', 'tougher', 'brisk',
            'upfront'].includes(w45)) {
        labelVi = 'tính từ bổ nghĩa'; type = 'adjective_phrase'
      } else if (labelVi === 'danh từ bổ nghĩa' && single45
          && w45 === 'again') {
        labelVi = 'trạng ngữ'; type = 'adverbial'
      } else if (labelVi === 'danh từ bổ nghĩa' && single45
          && w45 === 'erase' && prec45 === 'not') {
        labelVi = 'động từ chính'; type = 'bare_infinitive'
      } else if (/^danh từ đầu cụm( |$)/.test(labelVi)
          && words45.length >= 2
          && !DETERMINER_WORDS.has(w45)
          && !['one', 'others', 'it', 'they', 'he', 'she', 'we',
            'you'].includes(w45)) {
        // Bổ nghĩa + đầu cụm cùng nằm trong slot: nhãn chỉ đầu
        // cụm dạy sai kích thước constituent.
        labelVi = labelVi.replace(/^danh từ đầu cụm/,
          'cụm danh từ')
        type = 'noun_phrase'
      } else if (labelVi === 'danh từ đầu cụm sau giới từ'
          && ['a', 'an', 'the', 'that', 'this', 'these', 'those']
            .includes(prec45)
          && !PREPOSITION_WORDS.has(beforePrec45)
          && beforePrec45 !== 'to') {
        const verbGovernor45 = ['resist', 'monitor',
          'impersonate', 'label', 'prompt', 'absorb', 'acquire',
          'retrieve', 'answer'].includes(beforePrec45)
        const reportingThat45 = prec45 === 'that'
          && ['believe', 'argue', 'claim', 'think', 'say',
            'suggest'].includes(beforePrec45)
        if (w45 === 'slight' && prec45 === 'a'
            && beforePrec45 === 'only') {
          labelVi = 'tính từ bổ nghĩa'
          type = 'adjective_phrase'
        } else if (w45 === 'harvest' && prec45 === 'that'
            && beforePrec45 === 'regions') {
          labelVi = 'động từ chính'; type = 'content'
        } else if (verbGovernor45 && !reportingThat45) {
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if ((reportingThat45 && finiteFollow45)
            || (['problems', 'actions', 'activities',
                'opportunities', 'supervisors', 'ways']
                .includes(beforePrec45)
              && (finiteFollow45
                || ['can', 'could', 'may', 'might', 'must',
                  'previously'].includes(follow45)))
            || (beforePrec45 === 'both' && follow45 === 'and')) {
          // Chủ ngữ mệnh đề quan hệ rút gọn / mệnh đề that, hoặc
          // phối hợp sau giới từ đứng trước both (with both a
          // [trade] and…: trade vẫn sau giới từ with). For rent
          // or a [deposit] can…: deposit là tân ngữ phối hợp của
          // for, chủ ngữ của can là households ở đầu câu, nên
          // nhãn sau giới từ gốc đúng và không đổi.
          labelVi = beforePrec45 === 'both'
            ? 'danh từ đầu cụm sau giới từ'
            : 'danh từ đầu cụm chủ ngữ'
          type = 'content'
        }
      } else if (['cụm danh từ bổ nghĩa', 'danh từ bổ nghĩa']
          .includes(labelVi)
          && ((words45.length >= 2
              && (adjComplementFollow45
                || (finiteFollow45
                  && !['needs', 'costs', 'support', 'changes',
                    'results', 'effects', 'works', 'means',
                    'checks', 'controls', 'limits', 'standards',
                    'rules', 'measures', 'steps', 'ways', 'forms',
                    'types', 'causes', 'benefits', 'demands',
                    'concerns'].includes(follow45))
                || ['legitimate', 'unsure', 'far'].includes(last45)
                || (last45 === 'expose'
                  && follow45 === 'leaders')))
            || (single45
              && ((['relatives', 'visitors', 'traveller',
                    'teenager', 'customer', 'life'].includes(w45)
                  && /\b(give|gives|gave|giving)\s+(?:a|an|the|younger|older|young|each|every)?\s*$/
                    .test(clauseBefore45.trim()))
                || (w45 === 'water' && follow45 === 'cool'
                  && /\bkeep\b[^.;]*$/.test(clauseBefore45))
                || (w45 === 'children' && prec45 === 'how'
                  && follow45 === 'behave'))))) {
        if (last45 === 'legitimate' && w45 === 'people') {
          // people là đầu cụm tân ngữ gián tiếp của offer,
          // legitimate bổ nghĩa cho alternatives nằm ngoài slot:
          // slot không phải một cụm danh từ trọn vẹn.
          labelVi = 'đầu cụm tân ngữ gián tiếp + tính từ bổ nghĩa'
          type = 'content'
        } else if (last45 === 'unsure' && w45 === 'employee') {
          labelVi = 'đầu cụm tân ngữ + tính từ bổ ngữ'
          type = 'content'
        } else if (last45 === 'far' && words45.length >= 3) {
          labelVi = 'cụm danh từ tân ngữ + trạng từ mức độ'
          type = 'content'
        } else if (last45 === 'expose' && follow45 === 'leaders') {
          labelVi = 'cụm danh từ chủ ngữ + động từ chính'
          type = 'content'
        } else if (['anxious', 'harder', 'easier', 'whom',
              'first', 'available', 'looking', 'themselves',
              'combined', 'required'].includes(follow45)
            || ['legitimate', 'unsure', 'far'].includes(last45)
            || single45) {
          labelVi = single45
            ? 'danh từ đầu cụm tân ngữ'
            : 'cụm danh từ tân ngữ'
          type = single45 ? 'content' : 'noun_phrase'
          if (w45 === 'children' && prec45 === 'how') {
            labelVi = 'danh từ đầu cụm chủ ngữ'
          }
        } else if (['and', 'or'].includes(prec45)
            && finiteFollow45) {
          labelVi = 'cụm danh từ chủ ngữ'; type = 'noun_phrase'
        } else if (objectGovernor45) {
          labelVi = 'cụm danh từ tân ngữ'; type = 'noun_phrase'
        } else if (PREPOSITION_WORDS.has(prec45)
            || (['a', 'an', 'the', 'higher', 'weak', 'some']
                .includes(prec45)
              && PREPOSITION_WORDS.has(beforePrec45))) {
          labelVi = 'cụm danh từ sau giới từ'
          type = 'noun_phrase'
        } else {
          labelVi = 'cụm danh từ chủ ngữ'; type = 'noun_phrase'
        }
      }
      if (/^danh từ (đầu cụm|bổ nghĩa)/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
      if (/^cụm danh từ bổ nghĩa/.test(labelVi)
          && type === 'noun_phrase') type = 'content'
      // Nhãn ghép hai thành phần (đầu cụm + bổ nghĩa/bổ ngữ)
      // không mang chip một loại cụm duy nhất.
    }
    // Nhãn ghép hai thành phần không mang chip một loại cụm,
    // kể cả khi normalizeFrame chạy lại makeFrame với nhãn đó.
    if (/^(đầu cụm[^+]*|cụm danh từ (tân ngữ|chủ ngữ)) \+ /
        .test(labelVi)) type = 'content'
    // Tiền tố nhãn bị lặp do suy diễn chồng lớp ("cụm danh từ chủ ngữ:
    // cụm danh từ chủ ngữ: tài trợ") chỉ giữ một lần.
    labelVi = labelVi.replace(/^(cụm danh từ chủ ngữ:\s*){2,}/i,
      'cụm danh từ chủ ngữ: ')
      .replace(/^cụm danh từ chủ ngữ:\s*danh từ đầu cụm chủ ngữ$/i,
        'danh từ đầu cụm chủ ngữ')
    // REOPEN3 C18/C19/C20: nhãn vai sai còn sót sau các vòng
    // trước, quét toàn corpus theo lớp (mẫu D seed3904 #13/#43/
    // #52/#54/#60 + ứng viên cùng hình, đọc tay toàn bộ diff):
    // - danh từ bổ nghĩa đứng đầu câu trước động từ quy chiếu/
    //   hữu hạn là đầu cụm chủ ngữ ("[Critics] contend…"), không
    //   có đầu cụm nào sau nó để bổ nghĩa.
    // - tính từ bổ ngữ sau do + more/considerable là danh từ
    //   tân ngữ ("could do more [good]"); such as [solar] and…
    //   là tính từ bổ nghĩa cho đầu cụm dùng chung.
    // - trạng ngữ chỉ gồm danh từ bổ ngữ của giới từ đứng
    //   ngoài slot ("stay at [school]", "at [home]") là đầu cụm
    //   sau giới từ; chip trạng ngữ dạy điền cả cụm trạng ngữ
    //   trùng giới từ.
    // - đầu cụm chủ ngữ/sau giới từ/tân ngữ đứng ngay trước
    //   danh từ đầu cụm thật (needs/damage/records/risks/
    //   teaching…) là danh từ bổ nghĩa ("customer needs",
    //   "classroom teaching", "video records", "job training").
    // - đầu cụm chủ ngữ là tân ngữ của động từ chuyển tiếp/
    //   nguyên thể/V-ing đứng trước ("to study a foreign
    //   [language] can…", "teach advanced [mathematics] may…",
    //   "increasing global [contact] can…", "give [priority]
    //   to…"): động từ hữu hạn theo sau thuộc chủ ngữ thật ở
    //   trước, không biến tân ngữ thành chủ ngữ.
    {
      const actual46 = alignedActuals ? alignedActuals[slots.length] : null
      const words46 = complementTokens(actual46)
      const single46 = words46.length === 1 ? words46[0] : ''
      const followWords46 = complementTokens(following.trimStart())
      const follow46 = followWords46[0] || ''
      const follow2_46 = followWords46[1] || ''
      const follow3_46 = followWords46[2] || ''
      const prec46 = preceding.trim().toLowerCase()
      const HEAD46 = ['needs', 'damage', 'records', 'waste',
        'benefits', 'limits', 'supply', 'rewards', 'risks',
        'studies', 'conditions', 'changes', 'support', 'services',
        'programmes', 'programs', 'costs', 'prices', 'skills',
        'jobs', 'places', 'areas', 'groups', 'classes', 'courses',
        'lessons', 'tests', 'chains', 'funds', 'funding',
        'learning', 'teaching', 'training', 'encounters',
        'plans', 'requirements', 'problems', 'standards',
        'systems', 'rules', 'rates', 'time']
      const FINITE46 = ['is', 'are', 'was', 'were', 'can',
        'could', 'should', 'will', 'would', 'may', 'might',
        'must', 'has', 'have', 'does', 'do', 'cannot', 'make',
        'makes', 'depend', 'depends', 'provide', 'provides',
        'offer', 'offers', 'give', 'gives', 'need', 'needs',
        'require', 'requires', 'deliver', 'delivers',
        'investigate', 'investigates', 'show', 'shows']
      if (single46 && labelVi === 'danh từ bổ nghĩa'
          && !fullBefore.trim()
          && (FINITE46.includes(follow46)
            || ['argue', 'argues', 'contend', 'contends',
              'believe', 'believes', 'think', 'thinks', 'claim',
              'claims', 'maintain', 'maintains', 'stress',
              'stresses', 'regard', 'regards', 'see', 'sees',
              'support', 'supports', 'oppose', 'opposes',
              'favour', 'favours', 'favor', 'favors', 'prefer',
              'prefers', 'raise', 'raises'].includes(follow46))) {
        labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
      } else if (single46 && labelVi === 'tính từ bổ ngữ'
          && ['good', 'harm'].includes(single46)
          && /\b(do|does|did)\s+(more|much|considerable|great|real|greater)?\s*$/
            .test(prec46)) {
        labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
      } else if (single46 && labelVi === 'tính từ bổ ngữ'
          && /such as\s*$/.test(prec46)
          && ['and', 'or'].includes(follow46)) {
        labelVi = 'tính từ bổ nghĩa'; type = 'adjective_phrase'
      } else if (single46 && labelVi === 'trạng ngữ'
          && PREPOSITION_WORDS.has(precWord)
          && ['home', 'school', 'stake', 'paper', 'time',
            'front'].includes(single46)) {
        labelVi = 'danh từ đầu cụm sau giới từ'; type = 'content'
      } else if (single46
          && ['danh từ đầu cụm chủ ngữ',
            'danh từ đầu cụm sau giới từ',
            'danh từ đầu cụm tân ngữ'].includes(labelVi)
          && HEAD46.includes(follow46)
          && !/^\s*[,.;:]/.test(following)
          && (FINITE46.includes(follow2_46)
            || PREPOSITION_WORDS.has(follow2_46)
            || ['that', 'which', 'who', 'and', 'or', 'but',
              'when', 'where', 'while', 'because', 'if', 'than',
              'as', 'more', 'less', 'alone', 'every', 'each']
              .includes(follow2_46)
            || /^\s*[A-Za-z][A-Za-z'-]*\s*[,.;:]/
              .test(following)
            || followWords46.length === 1)
          // needs/changes là động từ khi chủ ngữ + needs to /
          // changes or ("a reader needs to…", "a job changes
          // or…", "every learner needs,…"): prec là mạo từ/từ
          // hạn định của chính slot thì không hạ thành bổ nghĩa.
          && !(['needs', 'changes'].includes(follow46)
            && (['to', 'or'].includes(follow2_46)
              || /\b(a|an|the|every|each|this|that|these|those)\s*$/
                .test(prec46)))) {
        if (single46.includes('-')
            && ['in-person', 'face-to-face'].includes(single46)) {
          labelVi = 'tính từ bổ nghĩa'; type = 'adjective_phrase'
        } else {
          labelVi = 'danh từ bổ nghĩa'; type = 'content'
        }
      } else if (single46
          && labelVi === 'danh từ đầu cụm chủ ngữ'
          && follow46 === 'or' && follow3_46
          && HEAD46.includes(follow3_46)
          && !FINITE46.includes(follow2_46)
          && !PREPOSITION_WORDS.has(follow2_46)) {
        // "domestic [climate] or land conditions cannot…":
        // climate bổ nghĩa cho conditions dùng chung.
        labelVi = 'danh từ bổ nghĩa'; type = 'content'
      } else if (single46 && labelVi === 'danh từ đầu cụm chủ ngữ'
          && /(er|more|less)$/.test(single46)
          && /\bmaking\s+(them|it|him|her|us|you)\s+(much|far|more|less)?\s*$/
            .test(prec46)) {
        // "making them much [harsher] is…": tính từ bổ ngữ của
        // tân ngữ them, không phải đầu cụm danh từ.
        labelVi = 'tính từ bổ ngữ'; type = 'adjective_phrase'
      } else if (single46
          && labelVi === 'danh từ đầu cụm chủ ngữ'
          && (FINITE46.includes(follow46)
            || PREPOSITION_WORDS.has(follow46)
            || ['well', 'seem', 'seems', 'to'].includes(follow46)
            || /^\s*[,.;:]/.test(following) || !follow46)
          // Chủ ngữ của mệnh đề that/when/what/how lồng sau
          // động từ quy chiếu ("accepting that a voluntary
          // [system] cannot…", "noticing when a [classmate]
          // needs…", "limiting what an [advert] can…",
          // "routines that longer-serving [colleagues] may…")
          // không phải tân ngữ của gerund/động từ đứng trước.
          && !/\bthat\s+(?![a-z][a-z'-]*ing\b)(?:a|an|the|this|that|these|those|[a-z][a-z'-]*)(?:\s+[a-z][a-z'-]*)?\s*$/
            .test(prec46)
          && !/-[a-z][a-z'-]*ing\s*$/.test(prec46)
          && !/\b(?:suggesting|indicating|implying|meaning|accepting|assuming|believing|arguing|claiming|noticing|recognising|recognizing)\s+that\s*$/
            .test(prec46)
          && ((/\b(?!(?:something|anything|nothing|everything|thing|things)\b)([a-z][a-z'-]*ing)\s+(?:off\s+)?(?:(?:a|an|the|that|this|these|those|their|its|his|her|our|your|my)\s+)?(?:(?!(?:and|or|but|that|when|what|how|who|which|because|although|while|since|as)\b)[a-z][a-z'-]*\s+){0,2}$/
              .test(`${prec46} `)
            && !/\b(?:a|an|the|this|these|those|its|their|his|her|our|your|my)\s+[a-z][a-z'-]*ing\s+(?:[a-z][a-z'-]*\s+){0,2}$/
              .test(`${prec46} `)
            && !/\b(during|following)\s+(?:[a-z][a-z'-]*\s+){0,2}$/
              .test(`${prec46} `))
            || (/\b(?:to\s+)?(teach|study|learn|use|make|makes|give|gives|need|needs|provide|provides|create|creates|cause|causes|reduce|reduces|increase|increases|support|supports|require|requires|offer|offers|include|includes|involve|involves|face|faces|avoid|avoids|prevent|prevents|allow|allows|help|helps|take|takes|keep|keeps|bring|brings|produce|produces|generate|generates|improve|improves|protect|protects|encourage|encourages|promote|promotes|develop|develops|build|builds|fund|funds|pay|pays|buy|buys|sell|sells|choose|chooses|prefer|prefers|value|values|attract|attracts|employ|employs|train|trains|educate|educates|treat|treats|serve|serves|benefit|benefits|harm|harms|damage|damages|threaten|threatens|affect|affects|influence|influences|determine|determines|shape|shapes|drive|drives|undermine|undermines|weaken|weakens|strengthen|strengthens|compare|compares|receive|receives|show|shows|open|opens|start|starts|leave|leaves)\s+(?:(?:a|an|the|that|this|these|those|their|its|his|her|our|your|my)\s+)?(?:(?!(?:and|or|but|that|when|what|how)\b)[a-z][a-z'-]*\s*)?$/
              .test(`${prec46} `)))) {
        labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
      }
    }
    // REOPEN4 C18/C19/C20/C21: chip/nhãn che một phần của cấu
    // trúc lớn hơn (quét toàn corpus theo bốn mẫu, đọc tay mọi
    // ứng viên): (a) danh từ bổ nghĩa bị nhãn/chip cụm danh từ
    // chủ ngữ/tân ngữ/nội dung khi đầu cụm nằm ngoài ô
    // ("[climate] change harms", "[discharge] limits gives",
    // "[overtime] pay to", "[Science] teaching can", "[Fare]
    // increases can", "[technology] transfer depends", "[food
    // delivery] services increasingly", "[unsafe road]
    // conditions still", "[immediate extinction] risks that",
    // "[rigid eligibility] rules obstruct", "[Career] plans
    // need", "[fuel] prices alone"); (b) chip câu hỏi gián tiếp
    // (rút gọn) khi ô không chứa wh- + vị ngữ/to V ("what
    // [evidence] to submit" che "what evidence", "which [one]
    // works", "how [people] in … lead", "[which obligation
    // deserves] greater [weight]"); (c) chip cụm động từ chính
    // khi ô là động từ + danh từ bổ nghĩa, đầu cụm tân ngữ nằm
    // ngoài ô ("[misunderstand customer] needs or fail");
    // (d) tân ngữ của phrasal verb bị nhãn sau giới từ ("hand
    // over [childcare]", "take/taking over [land]": over là
    // particle, không phải giới từ chi phối ô).
    {
      const actual47 = alignedActuals ? alignedActuals[slots.length] : null
      const words47 = complementTokens(actual47)
      const followTrim47 = following.trimStart()
      const followWords47 = /^[A-Za-z]/.test(followTrim47)
        ? complementTokens(followTrim47) : []
      const follow47 = followWords47[0] || ''
      const follow2_47 = followWords47[1] || ''
      const prec47 = preceding.trim().toLowerCase()
      const HEAD47 = ['change', 'limits', 'pay', 'teaching',
        'travel', 'increases', 'transfer', 'services',
        'conditions', 'risks', 'rules', 'plans', 'prices',
        'needs', 'damage', 'records', 'learning', 'training',
        'funding', 'qualities', 'support', 'time', 'costs',
        'skills', 'jobs', 'systems', 'standards', 'problems',
        'requirements', 'lessons', 'courses', 'classes',
        'groups', 'areas', 'places', 'programmes', 'programs',
        'studies', 'rewards', 'benefits', 'waste', 'changes']
      const AFTER_HEAD47 = ['is', 'are', 'was', 'were', 'can',
        'could', 'should', 'will', 'would', 'may', 'might',
        'must', 'has', 'have', 'does', 'do', 'cannot', 'gives',
        'give', 'depends', 'depend', 'harms', 'harm', 'need',
        'needs', 'obstruct', 'obstructs', 'make', 'makes',
        'provide', 'provides', 'offer', 'offers', 'require',
        'requires', 'show', 'shows', 'remain', 'remains',
        'become', 'becomes', 'exist', 'exists', 'matter',
        'matters', 'arise', 'arises', 'occur', 'occurs',
        'increasingly', 'still', 'alone', 'often', 'always',
        'usually', 'generally', 'that', 'which', 'who', 'to',
        'and', 'or', 'but', 'when', 'where', 'while', 'because',
        'if', 'than', 'as', 'they', 'it', 'he', 'she', 'we',
        'you', 'in', 'on', 'at', 'for', 'with',
        'from', 'of', 'by', 'about', 'through', 'during',
        'under', 'over', 'against', 'between', 'among', 'into',
        'across', 'without', 'within', 'beyond', 'after',
        'before']
      if (labelVi === 'danh từ đầu cụm sau giới từ'
          && /\b(hand|hands|handed|handing|take|takes|taking|took|give|gives|giving|gave|set|sets|setting|carry|carries|carrying|bring|brings|bringing|point|points|pointing|pick|picks|picking)\s+(over|up|out|about|aside)$/
            .test(prec47)) {
        labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
      } else if (['indirect_question',
          'reduced_indirect_question'].includes(type)
          && (words47.length
            || (/\b(what|which|how|why|where|when|who)\s+\+\s*danh từ$/
              .test(prec47) && follow47 === 'to'))
          && !(HEAD47.includes(words47[words47.length - 1])
            && ['they', 'it', 'he', 'she', 'we', 'you']
              .includes(follow47))) {
        const startsWh47 = ['what', 'which', 'how', 'why',
          'where', 'when', 'who', 'whom', 'whose']
          .includes(words47[0])
        if (type === 'reduced_indirect_question'
            && /^to\s+[a-z]/i.test(followTrim47)) {
          labelVi = 'wh- + cụm danh từ tân ngữ (to V nằm ngoài ô)'
          type = 'content'
        } else if (!startsWh47) {
          if (HEAD47.includes(follow47)
              && AFTER_HEAD47.includes(follow2_47)
              && words47.length <= 2) {
            labelVi = 'danh từ bổ nghĩa'
          } else if (/\b(what|which|how|why|where|when|who|whom|whose)(\s+\+\s*danh từ)?$/
              .test(prec47)
              || !words47.length) {
            labelVi = 'cụm danh từ chủ ngữ của câu hỏi gián tiếp'
          } else {
            labelVi = 'danh từ đầu cụm tân ngữ'
          }
          type = 'content'
        } else if (/^(greater|more|less|fewer)\s*\[/i
            .test(followTrim47)) {
          labelVi = 'câu hỏi gián tiếp chưa trọn (tân ngữ nằm ngoài ô)'
          type = 'content'
        }
      } else if (type === 'verb_phrase' && words47.length >= 2
          && HEAD47.includes(follow47)
          && ['or', 'and', 'but'].includes(follow2_47)) {
        labelVi = 'động từ chính + danh từ bổ nghĩa (đầu cụm tân ngữ nằm ngoài ô)'
        type = 'content'
      } else if (type === 'noun_phrase'
          && ['cụm danh từ chủ ngữ', 'cụm danh từ tân ngữ',
            'cụm danh từ sau giới từ', 'cụm danh từ',
            'nội dung'].includes(labelVi)
          && words47.length >= 1 && words47.length <= 2
          && !['the', 'a', 'an', 'this', 'that', 'these',
            'those', 'their', 'its', 'his', 'her', 'our', 'your',
            'my', 'each', 'every', 'some', 'any', 'no', 'all',
            'both', 'everyone', 'everybody', 'someone', 'anyone',
            'one', 'others'].includes(words47[0])
          && HEAD47.includes(follow47)
          && AFTER_HEAD47.includes(follow2_47)) {
        labelVi = 'danh từ bổ nghĩa'; type = 'content'
      }
    }
    // REOPEN6 (confirmation5 D #4/#19, C18/C19): nhãn suy diễn
    // sai vai/POS còn sót sau các round trước, quét toàn corpus
    // 8.294 record / 23.643 slot, chỉ sửa khi ngữ cảnh rõ:
    // - Tân ngữ của gerund sau giới từ bị ghi đầu cụm sau giới từ
    //   ("spent on developing [technology]", "by growing
    //   [reliance]", "for developing [independence]"): slot là đầu
    //   cụm tân ngữ của V-ing, không phải đầu cụm của giới từ.
    //   Gerund tính từ ("grow into lasting [distance]") giữ nguyên.
    // - Động từ hữu hạn/nguyên thể bị ghi danh từ bổ nghĩa
    //   ("distances [burn] enormous quantities", "texts [bore]
    //   pupils", "should not [override] individual rights",
    //   "or [revisit] difficult material", "and [download]
    //   editions"): slot là động từ chính/phối hợp.
    // - Danh từ đầu cụm bị ghi bổ nghĩa khi từ theo sau là động
    //   từ/trạng từ + động từ/mệnh đề quan hệ rút gọn, không phải
    //   đầu cụm ("[individuals] control…", "[Alerts] tempt…",
    //   "when [relations] deteriorate", "[critics] say",
    //   "Earth-based [problems] likewise deserve…", "help
    //   [investigators] connect…", "give [visitors] pleasure",
    //   "their [children] unfair advantages", "demand for
    //   [products] people do not need", "the [guidance] pupils
    //   need", "how much [text] people encounter", "and [freedom]/
    //   [criteria] people have/use").
    {
      const actual6 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words6 = complementTokens(actual6 || '')
      const single6 = words6.length === 1 ? words6[0] : ''
      const followWords6 = /^[A-Za-z]/.test(following.trimStart())
        ? complementTokens(following.trimStart()) : []
      const follow6 = followWords6[0] || ''
      const follow2_6 = followWords6[1] || ''
      const beforeWords6 = complementTokens(
        fullBefore.replace(/\[[^\]]+\]/g, ' slot '))
      const prec6 = beforeWords6[beforeWords6.length - 1] || ''
      const beforePrec6 =
        beforeWords6[beforeWords6.length - 2] || ''
      if (labelVi === 'danh từ đầu cụm sau giới từ'
          && /ing$/.test(prec6)
          && !['lasting', 'existing', 'remaining', 'following',
            'leading', 'emerging', 'during', 'morning', 'evening']
            .includes(prec6)
          && ['on', 'for', 'by', 'in', 'of', 'to', 'from', 'with',
            'without', 'about', 'against', 'through', 'into',
            'over', 'after', 'before', 'towards', 'toward', 'upon']
            .includes(beforePrec6)) {
        labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
      } else if (single6 && labelVi === 'danh từ bổ nghĩa') {
        const adjFollow6 = KNOWN_ADJECTIVES.has(follow6)
          || MAKE_ADJECTIVES.has(follow6)
          || MODIFIER_ADJECTIVES.has(follow6)
          || ['enormous', 'unfair', 'individual', 'difficult']
            .includes(follow6)
        const pluralPrec6 = /s$/.test(prec6)
          && !/(ss|us|is)$/.test(prec6)
        const pluralSingle6 = /s$/.test(single6)
          || ['children', 'people', 'men', 'women'].includes(single6)
        const headHomograph6 = ['change', 'use', 'study',
          'practice', 'support', 'design', 'work', 'travel',
          'play', 'form', 'demand', 'supply', 'risk', 'value',
          'view', 'experience', 'influence', 'control', 'plan',
          'hope', 'need', 'help', 'answer', 'visit', 'move',
          'approach', 'process', 'report', 'benefit', 'exercise',
          'research', 'care', 'news', 'waste', 'trust', 'damage',
          'funding', 'equipment', 'clothing', 'size', 'table',
          'transport', 'development', 'space', 'session', 'book',
          'resources', 'systems'].includes(follow6)
        if ((['not', 'or', 'and'].includes(prec6)
              && ['override', 'revisit', 'download'].includes(single6))
            || (pluralPrec6 && ['burn', 'bore'].includes(single6)
              && (adjFollow6 || /s$/.test(follow6)))) {
          // Động từ chính/phối hợp một token, không phải danh từ
          // bổ nghĩa (nhãn động từ chính, không chip cụm).
          labelVi = 'động từ chính'; type = 'content'
        } else if (['freedom', 'criteria', 'text', 'guidance',
            'products'].includes(single6)
            && ['people', 'pupils'].includes(follow6)) {
          // Đầu cụm tân ngữ + mệnh đề quan hệ rút gọn theo sau.
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if (prec6 === 'their' && adjFollow6
            && /s$/.test(follow2_6)) {
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if (['give', 'gives', 'gave', 'help', 'helps']
            .includes(prec6) && pluralSingle6) {
          labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
        } else if (['likewise', 'often', 'still', 'also',
              'usually', 'generally', 'frequently', 'rarely',
              'now', 'then', 'alone'].includes(follow6)
            && (BASE_VERBS.has(follow2_6)
              || isFiniteVerb(follow2_6)
              || ['deserve', 'differ', 'remain', 'become',
                'exist', 'belong', 'matter'].includes(follow2_6))) {
          // Trạng từ + động từ ngay sau slot: slot là đầu cụm
          // chủ ngữ, không có đầu cụm nào chen giữa.
          labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
        } else if (pluralSingle6 && follow6
            && (BASE_VERBS.has(follow6) || isFiniteVerb(follow6)
              || ['tempt', 'deteriorate', 'say', 'connect',
                'control'].includes(follow6))
            && !(headHomograph6 && !['control'].includes(follow6))
            && !['the', 'a', 'an', 'this', 'that', 'these',
              'those'].includes(prec6)) {
          // Danh từ số nhiều + động từ nguyên thể/hữu hạn: đầu
          // cụm chủ ngữ (tân ngữ nếu động từ chi phối đứng trước
          // đã xử lý ở nhánh give/help trên).
          labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
        }
      }
    }
    // REOPEN7 (confirmation6 D #10/#14/#44, C18/C19): đầu cụm
    // chủ ngữ/cụm giới từ và động từ phối hợp bị ghi bổ nghĩa/
    // tân ngữ, quét toàn corpus theo bốn mẫu (modifier trước
    // động từ hữu hạn/phân từ, object-head trước động từ hữu
    // hạn/phân từ, modifier sau giới từ+mạo từ, động từ phối
    // hợp sau dấu phẩy), đọc tay mọi ứng viên:
    // - Động từ phối hợp sau dấu phẩy ("may train through
    //   pain, [sacrifice] study and friendships, or feel…",
    //   "poorly designed, [duplicate] existing work or
    //   pursue…"): slot là động từ chính phối hợp, không phải
    //   bổ nghĩa cho danh từ theo sau.
    // - Đầu cụm chủ ngữ bị ghi bổ nghĩa/tân ngữ khi slot đứng
    //   đầu mệnh đề (sau dấu phẩy/hai chấm/that, chỉ mạo từ/
    //   tính từ đứng trước: "a young [person] arranging… may
    //   gain", "that [self-worth] depends…", ": [content]
    //   supplies…", "equal [opportunity] requires…"), là chủ
    //   ngữ mệnh đề lồng sau động từ quy chiếu ("argue medical
    //   [services] should…", "assuming a [host] is…", "shows
    //   the [law] treats…", "believe every [lawbreaker],
    //   including…, should…"), chủ ngữ mệnh đề quan hệ rút gọn
    //   ("the harm a [hotel] causes…", "support that [science]
    //   requires…") hoặc chủ ngữ mệnh đề before ("before the
    //   [company] commits…"). Tân ngữ thật của gerund/động từ
    //   chi phối trong cùng đoạn ("drafting an [essay] may…",
    //   "sponsoring a local [playground] can…", "prioritise
    //   empathy and [ethics] can…", "covering trade, contracts
    //   and intellectual [property] would…") giữ nguyên: đoạn
    //   trước slot chứa động từ chi phối.
    // - Đầu cụm sau giới từ bị ghi bổ nghĩa ("on that
    //   [sequence] turns…", "exhibition on [migration]
    //   combining objects…", "with voluntary [conservation]
    //   preferred to…", "by a [message] halfway…", "after a
    //   [disaster] alongside…", "at a [scale] unavailable…",
    //   "on the [scale] poverty requires…", "beyond the
    //   [minimum] needed…", "routine of drop-off and
    //   [pick-up] provides…"): từ theo sau là phân từ/trạng
    //   từ/mệnh đề quan hệ, không phải đầu cụm danh từ.
    // - Bổ nghĩa bị ghi đầu cụm tân ngữ khi đầu cụm nằm ngoài
    //   ô ("[root] causes of…", "[delivery] address removes…",
    //   "[machine] setting is…", "[household] spending…",
    //   "[productivity] gains do…", "[visitor]/[art]
    //   spending") và danh từ thời gian sau every bị ghi tân
    //   ngữ ("every [weekend] can…", "every [winter] might…").
    {
      const actual7 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words7 = complementTokens(actual7 || '')
      const single7 = words7.length === 1 ? words7[0] : ''
      const followTrim7 = following.trimStart()
      const followWords7 = /^[A-Za-z]/.test(followTrim7)
        ? complementTokens(followTrim7) : []
      const follow7 = followWords7[0] || ''
      const follow2_7 = followWords7[1] || ''
      // Văn bản EN trước slot: literal pattern + span thật của
      // các slot trước, để xét động từ chi phối trong đoạn.
      let beforeEn7 = ''
      {
        let rest7 = fullBefore, idx7 = 0
        while (rest7) {
          const open7 = rest7.indexOf('[')
          if (open7 < 0) { beforeEn7 += rest7; break }
          beforeEn7 += rest7.slice(0, open7)
          const close7 = rest7.indexOf(']', open7)
          if (close7 < 0) break
          beforeEn7 += ` ${alignedActuals?.[idx7] || ''} `
          idx7++
          rest7 = rest7.slice(close7 + 1)
        }
      }
      const beforeLow7 = beforeEn7.trim().toLowerCase()
      const labelMod7 = ['danh từ bổ nghĩa', 'tính từ bổ nghĩa',
        'cụm danh từ bổ nghĩa'].includes(labelVi)
      const labelObj7 = labelVi === 'danh từ đầu cụm tân ngữ'
      const HEAD_NOUN7 = ['needs', 'benefits', 'risks', 'records',
        'measures', 'limits', 'changes', 'purchases', 'offers',
        'controls', 'values', 'visits', 'encounters', 'posts',
        'studies', 'funds', 'plans', 'prices', 'rules',
        'conditions', 'services', 'systems', 'standards',
        'problems', 'requirements', 'lessons', 'courses',
        'classes', 'groups', 'areas', 'places', 'programmes',
        'programs', 'rewards', 'waste', 'damage', 'learning',
        'training', 'funding', 'qualities', 'support', 'time',
        'costs', 'skills', 'jobs', 'use', 'work', 'travel',
        'play', 'form', 'demand', 'supply', 'risk', 'value',
        'view', 'experience', 'influence', 'control', 'plan',
        'hope', 'help', 'answer', 'visit', 'move', 'approach',
        'process', 'report', 'benefit', 'exercise', 'research',
        'care', 'news', 'trust', 'equipment', 'clothing', 'size',
        'transport', 'development', 'space', 'session', 'book',
        'resources', 'spending', 'building', 'housing',
        'messaging', 'viewing', 'setting', 'driving', 'eating',
        'suffering', 'meaning', 'feeling', 'teaching',
        'shopping', 'coaching', 'screening', 'forecasting',
        'offending', 'socialising', 'banking', 'recycling', 'walking',
        'cycling', 'caring', 'booking', 'gaming', 'pricing',
        'advertising', 'reoffending', 'screen', 'need', 'gains',
        'checks', 'increases', 'children', 'women', 'men', 'people',
        'clothing', 'packaging', 'staffing', 'decision-making']
      const finiteFollow7 = !!follow7
        && (AUXILIARY_WORDS.has(follow7)
          || (isFiniteVerb(follow7)
            && !HEAD_NOUN7.includes(follow7))
          || ['depends', 'supplies', 'provides', 'turns',
            'requires', 'treats', 'causes', 'began', 'commits',
            'outweigh', 'outweighs', 'differ', 'differs',
            'remain', 'remains', 'become', 'becomes', 'exist',
            'exists', 'matter', 'matters', 'arise', 'arises',
            'occur', 'occurs', 'deserve', 'deserves', 'belong',
            'belongs', 'seem', 'seems', 'appear', 'appears']
            .includes(follow7))
        && !PREPOSITION_WORDS.has(follow7)
        && !(follow7 === 'causes' && follow2_7 === 'of')
        && !(['causes', 'checks', 'increases', 'gains']
          .includes(follow7)
          && ['and', 'or'].includes(follow2_7))
      const participleFollow7 = !!follow7
        && !follow7.includes('-')
        && (/(ing|ed)$/.test(follow7)
          || ['given', 'taken', 'shown', 'written', 'chosen',
            'driven', 'broken', 'spoken', 'hidden', 'forgotten']
            .includes(follow7))
        && !HEAD_NOUN7.includes(follow7)
        && !['during', 'morning', 'evening', 'following',
          'existing', 'remaining', 'leading', 'growing',
          'increasing', 'lasting', 'working', 'living',
          'competing', 'surrounding'].includes(follow7)
      // Đoạn mệnh đề ngay trước slot (sau biên ,;: hoặc từ nối
      // mệnh đề): chỉ mạo từ/tính từ/danh từ bổ nghĩa thì slot
      // là đầu cụm chủ ngữ; có động từ chi phối thì là tân ngữ.
      const tail7 = beforeLow7
        .split(/[,;:]|\b(?:that|who|which|when|because|although|while|if|so|but|where|whereas|unless|since|as)\b/)
        .pop().trim()
      const tailWords7 = complementTokens(tail7)
      const tailVerb7 = tailWords7.some(w =>
        AUXILIARY_WORDS.has(w) || isFiniteVerb(w)
        || ['prioritise', 'prioritises', 'demonstrate',
          'demonstrates', 'covering', 'misses', 'lacks',
          'resist', 'resists', 'show', 'shows'].includes(w)
        || BASE_VERBS.has(w.replace(/ise$/, 'ize'))
        || (/(ed)$/.test(w)
          && (BASE_VERBS.has(w.replace(/ed$/, ''))
            || BASE_VERBS.has(w.replace(/d$/, ''))
            || w === 'owned'))
        || (/(ing)$/.test(w) && !HEAD_NOUN7.includes(w)
          && !['during', 'morning', 'evening'].includes(w))
        || BASE_VERBS.has(w))
      const clauseInitial7 = tailWords7.length <= 4 && !tailVerb7
        && !['and', 'or', 'unlike'].includes(tailWords7[0])
        && !tailWords7.some(w => w === 'and' || w === 'or')
        && !/(ing)$/.test(tailWords7[0] || '')
        && !/\b(?:[a-z]+ing|lacks|resist|misses)\s+that\s+(?:[a-z][a-z'-]*\s+)?$/
          .test(`${beforeLow7} `)
        && !tailWords7.some(w => PREPOSITION_WORDS.has(w)
          || w === 'unlike')
      const reporting7 = /\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|maintains|contend|contends|assert|asserts|say|says|see|sees|show|shows|assuming|believing|arguing|claiming)\s+(?:(?:a|an|the|this|that|these|those|every|each|medical|voluntary)\s+)?(?:[a-z][a-z'-]*\s+)?$/
        .test(`${beforeLow7} `)
        && !/\bthat\s+$/.test(`${beforeLow7} `)
      const ppHead7 = /\b(on|by|at|with|beyond|in|for|from|of|to|through|during|without|within|under|over|against|between|among|into|across|after)\s+(?:(?:a|an|the|this|that|these|those|their|its|his|her|our|your|my|voluntary|essential|local|public|private|social|economic|international|equal|same|wider|young|industrial|technical|persistent|accessible|unnecessary|permanent|foreign|advanced|targeted|efficient|clear|genuine|basic|formal|informal)\s+)?$/
        .test(`${beforeLow7} `)
      if (single7 && labelMod7
          && /,\s*$/.test(preceding)
          && (() => {
            const m7 = followTrim7.match(
              /^((?:[a-z][a-z'-]*[,\s]+){0,5}?)(or|and)\s+([a-z][a-z'-]*)\s+(?:\[[^\]]*\]\s*)?([a-z][a-z'-]*)\b/i)
            return m7 && BASE_VERBS.has(m7[3].toLowerCase())
              && !/(ing)$/.test(m7[4].toLowerCase())
              && !complementTokens(m7[1]).some(w =>
                AUXILIARY_WORDS.has(w) || isFiniteVerb(w))
              && /\b(can|could|should|will|would|may|might|must|is|are|was|were|has|have|does|did)\b/
                .test(beforeLow7)
          })()) {
        labelVi = 'động từ chính'; type = 'content'
      } else if (single7 && labelObj7
          && ['weekend', 'winter', 'morning', 'evening', 'night',
            'day', 'week', 'month', 'year', 'summer', 'spring',
            'autumn', 'thursday', 'monday', 'tuesday', 'wednesday',
            'friday', 'saturday', 'sunday'].includes(single7)
          && /\b(every|each)\s+$/.test(`${beforeLow7} `)
          && finiteFollow7) {
        labelVi = 'danh từ đầu cụm chỉ thời gian'; type = 'content'
      } else if (single7 && labelObj7
          && ['causes', 'address', 'setting', 'spending', 'gains']
            .includes(follow7)
          && (follow7 === 'spending'
            || ['of', 'is', 'are', 'was', 'were', 'can', 'could',
              'should', 'will', 'would', 'may', 'might', 'must',
              'do', 'does', 'removes', 'remove', 'at', 'in', 'on',
              'for', 'with', 'from', 'that', 'which', 'and', 'or']
              .includes(follow2_7)
            || !follow2_7)) {
        labelVi = 'danh từ bổ nghĩa'; type = 'content'
      } else if (single7 && (labelMod7 || labelObj7)
          && clauseInitial7
          && /^,\s+[a-z][a-z'-]*(?:\s+(?:\[[^\]]*\]|[a-z][a-z'-]*)){0,3}\s+and\s+[a-z][a-z'-]*(?:\s+(?:\[[^\]]*\]|[a-z][a-z'-]*)){0,3}\s+(outweigh|outweighs|matter|matters|remain|remains)\b/i
            .test(followTrim7)) {
        // Đầu cụm chủ ngữ phối hợp ("because wider [choice],
        // saved time and local adaptation outweigh…").
        labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
      } else if (single7 && (labelMod7 || labelObj7)
          && (finiteFollow7 || participleFollow7
            || (followTrim7.startsWith(',')
              && /^,\s+including\b[^,]*,\s+(can|could|should|will|would|may|might|must)\b/i
                .test(followTrim7)))) {
        const beforeClause7 = /\b(before|after)\s+(?:the|a|an|this|that)\s+$/
          .test(`${beforeLow7} `) && finiteFollow7
        const relativeSubject7 = (/\bthat\s+$/.test(`${beforeLow7} `)
          && !/\b(?:[a-z]+ing|lacks|resist|misses)\s+that\s+$/
            .test(`${beforeLow7} `))
          || /\b(?:the|a|an)\s+[a-z][a-z'-]*\s+(?:a|an|the)\s+$/
            .test(`${beforeLow7} `) && finiteFollow7
            && !AUXILIARY_WORDS.has(follow7)
        const ppCoord7 = /\bof\s+(?:[a-z][a-z'-]*\s+){1,3}and\s+$/
          .test(`${beforeLow7} `)
        if ((ppCoord7 && finiteFollow7) || (ppHead7 && !beforeClause7
            && (['combining', 'preferred', 'needed'].includes(follow7)
              || ['halfway', 'alongside', 'unavailable'].includes(follow7)
              || (finiteFollow7
                && /\b(on|by|at|with|beyond)\s+(?:(?:a|an|the|this|that|voluntary)\s+)?$/
                  .test(`${beforeLow7} `))))) {
          labelVi = 'danh từ đầu cụm sau giới từ'; type = 'content'
        } else if (beforeClause7 || relativeSubject7 || reporting7
            || clauseInitial7) {
          labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
        }
      } else if (single7 && labelMod7 && ppHead7
          && (['halfway', 'alongside', 'unavailable'].includes(follow7)
            || (['scale', 'contribution'].includes(single7)
              && follow7 && !HEAD_NOUN7.includes(follow7)
              && (isFiniteVerb(follow2_7)
                || AUXILIARY_WORDS.has(follow2_7)
                || ['requires', 'require', 'needs', 'need']
                  .includes(follow2_7))))) {
        // Đầu cụm sau giới từ + mệnh đề quan hệ rút gọn/trạng
        // từ theo sau ("on the [scale] poverty requires…",
        // "by a [message] halfway…", "at a [scale]
        // unavailable…"): từ theo sau không phải đầu cụm.
        labelVi = 'danh từ đầu cụm sau giới từ'; type = 'content'
      }
    }
    // REOPEN8 (confirmation7 D #28/#33, C18): đầu cụm sau giới
    // từ/tân ngữ bị ghi bổ nghĩa/chủ ngữ, quét toàn corpus theo
    // các mẫu PP-head/object + nhãn modifier/subject, đọc tay
    // mọi ứng viên:
    // - Đầu cụm PP bị ghi bổ nghĩa khi slot đứng sau giới từ +
    //   mạo từ + phân từ/tính từ và mệnh đề quan hệ rút gọn theo
    //   sau ("for the coordinated [action] global problems
    //   require") hoặc sau giới từ + tính từ rồi dấu phẩy ("linked
    //   to low [self-esteem], …"): từ theo sau không phải đầu cụm.
    //   Bổ nghĩa thật ("reliable [school] buses, …", "of
    //   [university] graduates") không có chuỗi giới từ + mạo từ
    //   + tính từ ngay trước slot kèm dấu hiệu đầu cụm theo sau.
    // - Đầu cụm chủ ngữ bị ghi bổ nghĩa ("whether [cooperation]
    //   happens", "because that [role] demands…", "a [court]
    //   happens to choose"): động từ hữu hạn ngay sau slot, trước
    //   slot chỉ từ hạn định/liên từ phụ thuộc. Đầu cụm danh từ
    //   đồng hình động từ theo sau ("[root] causes of…", "[key]
    //   demands for…") giữ nguyên: từ theo sau là danh từ đầu cụm
    //   đi với giới từ, không phải động từ lấy tân ngữ.
    // - Tính từ bổ ngữ bị ghi bổ nghĩa ("seen as [good] for…",
    //   "entirely [bad] or/because…", "making centres largely
    //   [car-free], …", "seem routine and [low-risk], …",
    //   "leaves basic needs [unmet] is…").
    // - Bổ nghĩa bị ghi đầu cụm chủ ngữ ("In a [home] setting",
    //   "possible [turnover] gains for…"): danh từ đầu cụm nằm
    //   ngoài ô ngay sau slot.
    // - Đầu cụm PP bị ghi chủ ngữ ("with even more [exposure],",
    //   "of that predictable [failure] without…", "need for
    //   sports and social [space] were greater").
    // - Tân ngữ bị ghi chủ ngữ ("To use that limited [time]
    //   well", "how much [water] to use", "secure [access],",
    //   "obtain a first [job] may…", "demand passive [attention]
    //   for…", "mean unequal [quality],"): động từ chi phối +
    //   chuỗi mạo từ/tính từ ngay trước slot, không liên từ phụ
    //   thuộc/động từ quy chiếu chen giữa (chủ ngữ mệnh đề lồng
    //   "argue medical [services] should…", "when a [teenager]
    //   begins…" giữ nguyên).
    {
      const actual8 = alignedActuals
        ? alignedActuals[slots.length] : null
      const words8 = complementTokens(actual8 || '')
      const single8 = words8.length === 1 ? words8[0] : ''
      const followTrim8 = following.trimStart()
      const followWords8 = /^[A-Za-z]/.test(followTrim8)
        ? complementTokens(followTrim8) : []
      const follow8 = followWords8[0] || ''
      const follow2_8 = followWords8[1] || ''
      let beforeEn8 = ''
      {
        let rest8 = fullBefore, idx8 = 0
        while (rest8) {
          const open8 = rest8.indexOf('[')
          if (open8 < 0) { beforeEn8 += rest8; break }
          beforeEn8 += rest8.slice(0, open8)
          const close8 = rest8.indexOf(']', open8)
          if (close8 < 0) break
          beforeEn8 += ` ${alignedActuals?.[idx8] || ''} `
          idx8++
          rest8 = rest8.slice(close8 + 1)
        }
      }
      const beforeLow8 = beforeEn8.trim().toLowerCase()
      const tail8 = beforeLow8.split(/[,;:]/).pop().trim()
      const labelMod8 = ['danh từ bổ nghĩa', 'tính từ bổ nghĩa',
        'cụm danh từ bổ nghĩa'].includes(labelVi)
      const labelSubj8 = labelVi === 'danh từ đầu cụm chủ ngữ'
      const HEAD_NOUN8 = ['needs', 'costs', 'demands', 'changes',
        'gains', 'increases', 'checks', 'causes', 'offers',
        'controls', 'values', 'visits', 'records', 'measures',
        'limits', 'plans', 'prices', 'rules', 'conditions',
        'services', 'systems', 'standards', 'problems',
        'requirements', 'lessons', 'courses', 'classes',
        'groups', 'areas', 'places', 'benefits', 'risks', 'address',
        'setting', 'programmes', 'programs', 'opportunities',
        'funds', 'studies', 'posts', 'encounters', 'purchases']
      const finiteFollow8 = !!follow8
        && (['demands', 'needs', 'requires'].includes(follow8)
            ? !!follow2_8 && !PREPOSITION_WORDS.has(follow2_8)
              && !['and', 'or', 'but'].includes(follow2_8)
            : !HEAD_NOUN8.includes(follow8)
              && (AUXILIARY_WORDS.has(follow8)
                || isFiniteVerb(follow8)
          || ['happens', 'depends', 'supplies', 'provides',
            'turns', 'requires', 'treats', 'causes', 'commits',
            'outweighs', 'differs', 'remains', 'becomes',
            'exists', 'matters', 'arises', 'occurs', 'deserves',
            'belongs', 'seems', 'appears', 'arrives', 'leads',
            'creates', 'makes', 'gives', 'takes', 'shows',
            'means', 'allows', 'needs', 'supports', 'offers',
            'brings', 'keeps', 'comes', 'goes', 'works',
            'helps', 'encourages', 'enables', 'prevents',
            'reduces', 'increases', 'improves', 'affects',
            'influences', 'determines', 'shapes', 'drives',
            'protects', 'promotes', 'ensures', 'expects',
            'seeks', 'lacks', 'contains', 'begins', 'ends',
            'starts', 'changes', 'develops', 'expands',
            'declines', 'emerges', 'survives', 'thrives',
            'struggles', 'fails', 'succeeds', 'grows', 'rises',
            'falls', 'continues', 'lasts', 'costs', 'involves',
            'includes', 'represents', 'reflects', 'suggests',
            'indicates', 'reveals', 'proves'].includes(follow8)
          || (['demands', 'needs', 'requires'].includes(follow8)
            && follow2_8
            && !PREPOSITION_WORDS.has(follow2_8)
            && !['and', 'or', 'but'].includes(follow2_8))))
      if (single8 && labelMod8
          && (/\b(?:in|on|at|for|with|without|by|from|of|into|through|during|between|among|against|under|over|within|across|towards|toward|upon|about|behind|beyond)\s+(?:the|a|an|this|that|these|those|their|its|his|her|our|your|my)\s+[a-z][a-z'-]*(?:ed|ing)\s+$/
              .test(`${beforeLow8} `)
            && /^[a-z][a-z'-]*\s+[a-z][a-z'-]*s\s+(?:require|need|want|expect|face|enjoy|receive|use|make|take|give|show|have|see|find|get|keep|bring|offer|provide|support|create|cause|help|lead|allow|enable|prevent|reduce|increase|improve|affect|influence|determine|shape|drive|protect|promote|ensure|demand|seek|lack|deserve|differ|remain|become|exist|matter|arise|occur|belong|seem|appear|grow|rise|fall|work|live|struggle|fail|succeed|change|develop|expand|decline|emerge)\b/i
              .test(followTrim8)
            || /\b(?:to|in|on|at|for|with|without|by|from|of|into|through|during|between|among|against|under|over|within|across|towards|toward|upon|about|behind|beyond)\s+(?:low|high|great|greater|limited|restricted|severe|serious|significant|substantial|considerable|extreme|intense|deep|strong|weak|poor|good|bad|full|complete|total|overall|general|particular|specific|certain|real|true|free|open|common|special|main|major|key|central|basic|essential|necessary|sufficient|adequate|proper|appropriate|suitable|available|accessible|affordable|reliable|effective|efficient|successful|popular|famous|important|valuable|useful|helpful|harmful|dangerous|difficult|easy|simple|hard|tough|rough|smooth|sharp|steep|wide|narrow|broad|thick|thin|heavy|light|dark|bright|clear|obvious|evident|apparent|visible|hidden|secret|private|public|personal|social|economic|political|cultural|historical|natural|physical|mental|emotional|financial|commercial|industrial|agricultural|environmental|international|national|local|global|modern|traditional|contemporary|current|recent|future|early|late|new|old|young|long|short|large|small|big|huge|enormous|massive|tiny|minor|slight|mild|moderate|medium|average|normal|typical|usual|regular|standard|ordinary|special|unique|rare|common|frequent|occasional|constant|continuous|steady|rapid|quick|fast|slow|gradual|sudden|immediate|instant|direct|indirect|formal|informal|official|legal|illegal|moral|ethical|religious|spiritual|intellectual|academic|scientific|technical|practical|theoretical|abstract|concrete|specific|general|particular|certain|sure|likely|unlikely|possible|impossible|necessary|essential|vital|crucial|critical|important|significant|serious|severe|extreme|intense|deep|strong|weak)\s+$/
              .test(`${beforeLow8} `)
            && /^[,.;:]/.test(followTrim8))) {
        labelVi = 'danh từ đầu cụm sau giới từ'; type = 'content'
      } else if (single8 && labelMod8 && finiteFollow8
          && (/\b(?:whether|that|a|an|the|this|that|each|every|any|no)\s+$/
              .test(`${beforeLow8} `)
            || /\bwhich\s+[a-z][a-z'-]*\s+(?:a|an|the)\s+$/
              .test(`${beforeLow8} `))
          && !/\b(?:in|on|at|for|with|without|by|from|of|into|through|during|between|among|against|under|over|within|across|towards|toward|upon|about|behind|beyond)\s+(?:the|a|an|this|that|these|those)\s+$/
            .test(`${beforeLow8} `)) {
        labelVi = 'danh từ đầu cụm chủ ngữ'; type = 'content'
      } else if (single8 && labelVi === 'tính từ bổ nghĩa'
          && ((/\bas\s+$/.test(`${beforeLow8} `)
              && PREPOSITION_WORDS.has(follow8))
            || (/\b(?:entirely|largely|mostly|mainly|fully|partly|wholly|completely|totally|increasingly|relatively|fairly|particularly|especially)\s+$/
                .test(`${beforeLow8} `)
              && (/^[,.;:]/.test(followTrim8)
                || ['or', 'because', 'although', 'while', 'when',
                  'if', 'but'].includes(follow8)
                || PREPOSITION_WORDS.has(follow8)))
            || (/\b(?:seem|seems|seemed|be|is|are|was|were|remain|remains|remained|become|becomes|became|feel|feels|felt|look|looks|looked)\b[^,;:]*\band\s*$/
                .test(tail8)
              && /^[,.;:]/.test(followTrim8))
            || (AUXILIARY_WORDS.has(follow8)
              && /\b(?:leaves|leave|left|keeps|keep|kept|makes|make|made|finds|find|found)\s+(?:[a-z][a-z'-]*\s+){1,3}$/
                .test(`${beforeLow8} `)))) {
        labelVi = 'tính từ bổ ngữ'; type = 'adjective_phrase'
      } else if (single8 && labelSubj8
          && follow8 && !AUXILIARY_WORDS.has(follow8)
          && !PREPOSITION_WORDS.has(follow8)
          && !finiteFollow8
          && !(isFiniteVerb(follow8) && !HEAD_NOUN8.includes(follow8))
          && !['began', 'came', 'causes', 'proceeds', 'stays',
            'applies', 'spreads', 'returns', 'recovers',
            'undermines', 'peaks', 'responds', 'relies', 'moves',
            'stops', 'ends', 'starts', 'changes', 'develops',
            'expands', 'declines', 'emerges', 'survives',
            'thrives', 'struggles', 'fails', 'succeeds', 'grows',
            'rises', 'falls', 'continues', 'arrives', 'remains',
            'seems', 'becomes', 'matters', 'depends', 'exists',
            'occurs', 'happens', 'belongs', 'differs', 'lasts',
            'costs', 'involves', 'includes', 'leads', 'creates',
            'makes', 'gives', 'takes', 'shows', 'means',
            'allows', 'requires', 'needs', 'provides',
            'supports', 'offers', 'brings', 'keeps', 'comes',
            'goes', 'works', 'helps', 'encourages', 'enables',
            'prevents', 'reduces', 'increases', 'improves',
            'affects', 'influences', 'determines', 'shapes',
            'drives', 'protects', 'promotes', 'ensures',
            'demands', 'expects', 'seeks', 'lacks', 'wants',
            'contains', 'deserves', 'appears', 'arises',
            'turns', 'supplies', 'treats'].includes(follow8)
          && !!follow2_8
          && (!/(ing|ed)$/.test(follow8)
            || HEAD_NOUN8.includes(follow8))
          && !['that', 'who', 'which', 'where', 'when', 'while',
            'because', 'although', 'if', 'and', 'or', 'but',
            'than', 'to', 'as', 'alone', 'well', 'often',
            'still', 'also', 'now', 'then', 'together', 'apart',
            'forward', 'back', 'out', 'up', 'down', 'off',
            'over', 'again', 'earlier', 'later', 'more', 'less',
            'better', 'too', 'very', 'so'].includes(follow8)
          && !/ly$/.test(follow8)
          && (PREPOSITION_WORDS.has(follow2_8)
            || AUXILIARY_WORDS.has(follow2_8)
            || /^[,.;:]/.test(followTrim8.slice(follow8.length).trimStart())
            || ['can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must'].includes(follow2_8))
          && /\b(?:a|an|the|this|that|these|those|their|its|his|her|our|your|my|each|every|possible|potential|likely|probable|certain|particular|specific|general|overall|total|complete|full|real|true|actual|genuine|serious|significant|substantial|considerable|major|minor|main|key|central|basic|essential|necessary|sufficient|adequate|proper|appropriate|suitable|available|accessible|affordable|reliable|effective|efficient|successful|popular|important|valuable|useful|helpful|harmful|dangerous|difficult|easy|simple|hard|wide|narrow|broad|large|small|big|huge|enormous|massive|tiny|slight|mild|moderate|medium|average|normal|typical|usual|regular|standard|ordinary|special|unique|rare|common|frequent|occasional|constant|continuous|steady|rapid|quick|fast|slow|gradual|sudden|immediate|direct|indirect|formal|informal|official|legal|moral|ethical|religious|intellectual|academic|scientific|technical|practical|theoretical|abstract|concrete|likely|unlikely|possible|impossible|vital|crucial|critical|severe|extreme|intense|deep|strong|weak|low|high|great|greater|limited|restricted|poor|good|bad|free|open|private|public|personal|social|economic|political|cultural|historical|natural|physical|mental|emotional|financial|commercial|industrial|environmental|international|national|local|global|modern|traditional|current|recent|future|early|late|new|old|young|long|short)\s+$/
            .test(`${beforeLow8} `)) {
        labelVi = 'danh từ bổ nghĩa'; type = 'content'
      } else if (single8 && labelSubj8
          && ((/\b(?:with|without|by|from|of|into|through|during|between|among|against|under|over|within|across|towards|toward|upon|about|behind|beyond|in|on|at|for)\s+(?:even\s+more|that\s+[a-z][a-z'-]*|this\s+[a-z][a-z'-]*|the\s+[a-z][a-z'-]*|a\s+[a-z][a-z'-]*|an\s+[a-z][a-z'-]*|[a-z][a-z'-]*\s+and\s+[a-z][a-z'-]*)\s+$/
              .test(`${beforeLow8} `)
            && (/^[,.;:]/.test(followTrim8)
              || PREPOSITION_WORDS.has(follow8)
              || /ly$/.test(follow8)
              || ['were', 'was'].includes(follow8)))
            && !/\band\s+(?:that|who|which)\s+$/.test(`${beforeLow8} `)
            || /\bhow\s+(?:much|many)\s+$/.test(`${beforeLow8} `)
              && follow8 === 'to')) {
        labelVi = follow8 === 'to'
          ? 'danh từ đầu cụm tân ngữ'
          : 'danh từ đầu cụm sau giới từ'
        type = 'content'
      } else if (single8 && labelSubj8
          && /\b(?:use|uses|using|spend|spends|spending|save|saves|saving|waste|wastes|wasting|need|needs|needing|require|requires|requiring|give|gives|giving|take|takes|taking|make|makes|making|keep|keeps|keeping|protect|protects|protecting|support|supports|supporting|provide|provides|providing|offer|offers|offering|devote|devotes|devoting|allocate|allocates|allocating|invest|invests|investing|consume|consumes|earn|earns|lose|loses|gain|gains|build|builds|create|creates|develop|develops|improve|improves|reduce|reduces|increase|increases|affect|affects|influence|influences|determine|determines|shape|shapes|drive|drives|ensure|ensures|demand|demands|seek|seeks|lack|lacks|want|wants|expect|expects|receive|receives|obtain|obtains|acquire|acquires|buy|buys|sell|sells|pay|pays|fund|funds|employ|employs|hire|hires|train|trains|educate|educates|teach|teaches|help|helps|helping|allow|allows|enable|enables|prevent|prevents|promote|promotes|encourage|encourages|secure|secures|mean|means|meant|detect|detects|detecting|notice|notices|noticing|observe|observes|observing|identify|identifies|identifying|recognise|recognises|recognising|recognize|recognizes|recognizing|discover|discovers|discovering|find|finds|finding)\s+(?:(?:the|a|an|this|that|these|those|their|its|his|her|our|your|my|each|every|any|some|no|another|first|second|third|passive|active|limited|restricted|unequal|equal|full|complete|total|overall|general|particular|specific|certain|real|true|actual|genuine|serious|significant|substantial|considerable|major|minor|main|key|central|basic|essential|necessary|sufficient|adequate|proper|appropriate|suitable|available|accessible|affordable|reliable|effective|efficient|successful|popular|important|valuable|useful|helpful|harmful|dangerous|difficult|easy|simple|hard|wide|narrow|broad|large|small|big|huge|enormous|massive|tiny|slight|mild|moderate|medium|average|normal|typical|usual|regular|standard|ordinary|special|unique|rare|common|frequent|occasional|constant|continuous|steady|rapid|quick|fast|slow|gradual|sudden|immediate|direct|indirect|formal|informal|official|legal|moral|ethical|religious|intellectual|academic|scientific|technical|practical|theoretical|abstract|concrete|likely|unlikely|possible|impossible|vital|crucial|critical|severe|extreme|intense|deep|strong|weak|low|high|great|greater|poor|good|bad|free|open|private|public|personal|social|economic|political|cultural|historical|natural|physical|mental|emotional|financial|commercial|industrial|environmental|international|national|local|global|modern|traditional|current|recent|future|early|late|new|old|young|long|short)\s+){0,3}$/
            .test(`${beforeLow8} `)
          && (/^[,.;:]/.test(followTrim8)
            || PREPOSITION_WORDS.has(follow8)
            || /ly$/.test(follow8)
            || ['well', 'often', 'still', 'also', 'now', 'then',
              'alone', 'together', 'apart', 'forward', 'back',
              'out', 'up', 'down', 'off', 'over', 'again',
              'earlier', 'later', 'more', 'less', 'better',
              'can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must', 'to'].includes(follow8))) {
        labelVi = 'danh từ đầu cụm tân ngữ'; type = 'content'
      }
    }
    slots.push({ labelVi, type })
    rebuilt += `[${labelVi}]`
    offset = end + 1
  }
  display = rebuilt
  // Một khối duy nhất (hoặc không khối) là dàn ý của câu, không phải
  // khung cấu trúc nhiều slot — UI đổi tiêu đề theo kind này.
  return {
    pattern: display, slots, noteVi: '',
    kind: slots.length <= 1 ? 'outline' : 'frame',
  }
}
export function normalizeFrame(frame, en = '') {
  if (!frame?.pattern) return frame
  const made = makeFrame(frame.pattern, en)
  return {
    ...frame, ...made,
    noteVi: [made.noteVi, frame.noteVi].filter(Boolean).join(' '),
  }
}
// Chip loại cụm cho từng slot có loại ngữ pháp thật. Khung có nhiều
// slot thì MỌI chip đều đánh số theo thứ tự slot trong khung (ô 1,
// ô 2, … đếm cả slot nội dung không có chip) và pattern hiển thị
// đánh số ô tương ứng: chip "nội dung: cụm danh từ" không số đứng
// giữa nhiều slot khiến học viên không biết chip ứng với ô nào, kể
// cả khi các chip không trùng nhau. Nhãn trùng hệt nhãn loại cụm
// ("trạng ngữ: trạng ngữ") chỉ hiện một lần.
export function slotChipTexts(frame) {
  const slots = frame?.slots || []
  // Class-closure C20: đoạn pattern ngay trước mỗi slot — mạo
  // từ/từ hạn định nằm ngoài slot (every [year], a [programme])
  // thì chip "cụm danh từ" dạy điền cả cụm trùng mạo từ.
  const segments43 = String(frame?.pattern || '')
    .split(/\[[^\]]+\]/)
  const raw = slots.map((slot, slotIndex43) => {
    if (!slot?.type || slot.type === 'content') return null
    const label = String(slot.labelVi || '').trim()
    // REOPEN4 C20: chip câu hỏi gián tiếp rút gọn khi to V nằm
    // ngoài ô ("[what evidence] to submit") và chip cụm động từ
    // chính khi đầu cụm tân ngữ nằm ngoài ô ("[misunderstand
    // customer] needs or…") dạy điền trùng phần ngoài ô.
    const afterSlot47 = String(segments43[slotIndex43 + 1] || '')
      .trimStart()
    if (slot.type === 'reduced_indirect_question'
        && /^to\s+[a-z]/i.test(afterSlot47)) return null
    if (slot.type === 'verb_phrase'
        && /^(needs|damage|records|support|learning|training|funding)\s+(or|and|but)\b/i
          .test(afterSlot47)) return null
    if (/(nằm ngoài ô|chưa trọn)/.test(label)) return null
    // Round 41: chip không mâu thuẫn nhãn vai — slot đầu cụm/bổ
    // nghĩa/trạng ngữ không hiện chip "cụm danh từ" kể cả khi type
    // lưu sẵn là noun_phrase ("a separate [subject]", "at [home]").
    if (slot.type === 'noun_phrase'
        && (/^danh từ (đầu cụm|bổ nghĩa)/.test(label)
          || /^cụm danh từ bổ nghĩa/.test(label))) return null
    if (slot.type === 'noun_phrase'
        && /\b(a|an|the|their|its|his|her|our|your|my|each|every|another|this|these|those|no|any|some|all|both|either|neither|what|which|whose|such)\s*$/i
          .test(segments43[slotIndex43] || '')) return null
    // REOPEN C20: "that" làm từ hạn định (Removing that [upfront
    // barrier], Making that [switch], where that [route], so that
    // [part]) thì chip cụm danh từ dạy điền cả cụm sau that. That
    // bổ ngữ/quan hệ (argue that [corporate sponsorship] can…,
    // benefits that [science alone] cannot…) là chủ ngữ NP đầy đủ
    // nên giữ chip: chỉ chặn khi từ trước that là gerund chuyển
    // tiếp (không phải gerund nói/nghĩ: assuming that…) hoặc
    // where/so.
    if (slot.type === 'noun_phrase'
        && /\bthat\s*$/i.test(segments43[slotIndex43] || '')
        && (/\b(where|so)\s+that\s*$/i
            .test(segments43[slotIndex43] || '')
          || (/\b[a-z]+ing\s+that\s*$/i
              .test(segments43[slotIndex43] || '')
            && !/\b(assuming|acknowledging|arguing|believing|claiming|considering|feeling|hoping|noting|saying|suggesting|thinking)\s+that\s*$/i
              .test(segments43[slotIndex43] || '')))) return null
    const typeLabel = slot.type === 'noun_phrase'
        && label === 'trạng ngữ'
      ? SLOT_TYPE_LABELS.adverbial
      : SLOT_TYPE_LABELS[slot.type] || slot.type
    // Nhãn đã chứa loại cụm ("tính từ bổ nghĩa", "cụm danh từ
    // chủ ngữ") thì chip chỉ hiện nhãn, không lặp ": cụm tính
    // từ" / ": cụm danh từ" dạy sai kích thước một từ.
    if (/^tính từ(\s|$)/.test(label)
        || label.toLowerCase().includes(typeLabel.toLowerCase())) {
      return label
    }
    return !label || label.toLowerCase() === typeLabel.toLowerCase()
      ? typeLabel : `${label}: ${typeLabel}`
  })
  const numbered = slots.length > 1
  return raw.map((text, i) => text
    ? (numbered ? `Ô ${i + 1} · ${text}` : text) : null)
}
export function numberedFramePattern(frame) {
  const pattern = String(frame?.pattern || '')
  if ((frame?.slots || []).length <= 1) return pattern
  let slotIndex = 0
  return pattern.replace(/\[([^\]]+)\]/g, (whole, label) => {
    slotIndex++
    return `[${label} · ô ${slotIndex}]`
  })
}

// Tách intro2 thành mệnh đề nhượng bộ + mệnh đề luận điểm của người
// viết để biết đầu thân 1 largely đang nhắc lại phía nào.
function splitIntroClauses(intro2En) {
  const intro = String(intro2En || '')
  let m = intro.match(/^\s*(?:although|while|even though)\b(.+?),\s+(I\s+(?:largely\s+|firmly\s+|completely\s+|partly\s+)?(?:agree|disagree|believe|support|oppose|consider|favour|favor)\b.*)$/i)
  if (m) return { concession: m[1], thesis: m[2] }
  m = intro.match(/^(.+?),\s+but\s+(I\s+(?:largely\s+|firmly\s+)?(?:agree|disagree|believe|support|oppose)\b.*)$/i)
  if (m) return { concession: m[1], thesis: m[2] }
  m = intro.match(/^(.+?),\s+(?:although|while|even though)\b(.+)$/i)
  if (m) return { thesis: m[1], concession: m[2] }
  return { thesis: intro, concession: '' }
}
const RELATION_STOPWORDS = new Set(('the a an and or but if while although even though that this these those it its is are was were be been being can could should would will may might must do does did have has had i you he she we they them their his her our your my me him us as at by for from in into of on to with without than then so such more most less very much many also still because who whom which what when where now some any each other').split(' '))
function relationContentWords(text) {
  return new Set((String(text || '').toLowerCase()
    .match(/[a-z][a-z'-]*/g) || [])
    .map(w => w.replace(/ies$/, 'y').replace(/(ing|ed|es)$/, '')
      .replace(/s$/, ''))
    .filter(w => w.length > 2 && !RELATION_STOPWORDS.has(w)))
}
function relationOverlap(head, clause) {
  const h = relationContentWords(head), c = relationContentWords(clause)
  if (!h.size || !c.size) return { count: 0, ratio: 0 }
  const count = [...h].filter(w => c.has(w)).length
  return { count, ratio: count / Math.min(h.size, c.size) }
}
// Đầu thân 1 largely không quy chiếu/Admittedly: mặc định là phía
// được nhượng bộ, TRỪ khi câu tự nó là lý do của người viết —
// (a) nhượng bộ rồi phản bác trong chính câu ("…undoubtedly…, but
// this does not show…"), (b) intro2 nêu luận điểm trước, nhượng bộ
// chỉ là mệnh đề although ở cuối và đầu thân không nhắc lại mệnh đề
// đó, (c) đầu thân nhắc lại mệnh đề so sánh của luận điểm intro2
// ("matter more today / have always mattered" đáp "more important
// than ever"). Mẫu "While I acknowledge that X, I largely…" thì đầu
// thân nhắc lại X (phía nhượng bộ) kể cả khi từ vựng chồng lấn với
// luận điểm — không lật.
export function largelyHeadIsAuthorReason(en, intro2En) {
  const text = String(en || ''), intro = String(intro2En || '')
  if (!text || !intro) return false
  if (/^\s*while i acknowledge\b/i.test(intro)) return false
  if (/,\s*but\b[^.]*\b(not|does not|do not|cannot|never|rule out|doesn't|don't)\b/i
      .test(text)) return true
  const { concession, thesis } = splitIntroClauses(intro)
  const thesisOverlap = relationOverlap(text, thesis)
  const concessionOverlap = relationOverlap(text, concession)
  if (/^\s*I\s+(largely|firmly|completely|partly)\s+(agree|disagree|believe|support|oppose|consider)\b/i
      .test(intro)
      && concessionOverlap.count <= thesisOverlap.count) return true
  if (/\b(more important|more significant)\b[^.]*\bthan ever\b/i.test(thesis)
      && /\b(matter more|more important|always mattered|have always mattered|matters most)\b/i
        .test(text)) return true
  return thesisOverlap.count >= 3 && thesisOverlap.ratio >= 0.45
    && concessionOverlap.count === 0
}
// Đầu thân 2 integrated là tổng hợp của chính người viết: động từ
// tích hợp + phủ định lựa chọn loại trừ (without creating…/rather
// than/instead of) — không phải thành phần bổ sung (addition).
export function isAuthorSynthesisHead(en) {
  const text = String(en || '')
  return /^\s*(integrating|embedding|combining|blending|merging|incorporating)\b/i
      .test(text)
    && /\b(without|rather than|instead of|instead)\b/i.test(text)
}
// Câu trước đã nêu cả hai mặt (mixed/both positive and negative) thì
// "On the positive/negative side" tiếp theo là cụ thể hóa một mặt,
// không tương phản với câu trước.
export function prevIsMixedEffects(en) {
  const text = String(en || '')
  return /\bmixed\b/i.test(text)
    || /\bboth\b[^.;]{0,60}?\b(positive|advantages?|benefits?)\b[^.;]{0,60}?\b(negative|disadvantages?|drawbacks?|costs?)\b/i
      .test(text)
    || /\bboth\b[^.;]{0,60}?\b(negative|disadvantages?|drawbacks?)\b[^.;]{0,60}?\b(positive|advantages?|benefits?)\b/i
      .test(text)
}
// Quan hệ Tab 4 suy từ cấu trúc lập trường + bằng chứng trong chính
// câu, không chỉ chức năng câu: intro2 luôn báo trước lập trường
// (dù mở đầu bằng nhượng bộ).
// - "Cân trọng lượng" ở đầu thân bài CHỈ khi chính câu tự cân
//   (hasAuthorHeadWeighing: outweigh, so sánh hơn + than, chọn cấp
//   nhất, more/most importantly, on balance, greater weight,
//   preferable/prefer, best/better option). Discuss/largely/outweigh
//   stance không tự nó biến đầu thân 2 thành cân trọng lượng: không
//   bằng chứng thì tương phản khi có However/Nevertheless/On the
//   other hand hoặc thân 1 là nhượng bộ, còn lại bổ sung/lý do.
// - integrated/balanced: hai thân là hai thành phần của một tổng
//   hợp — thân 1 thành phần A (addition), thân 2 thành phần còn lại
//   (contrast khi quy chiếu phía kia/từ nối tương phản, synthesis khi
//   người viết tự tích hợp hai phía, addition khi bổ sung thật).
// - agree/disagree/default/positive/negative: thân 1 nhượng bộ
//   (Admittedly/quy chiếu phía kia) thì đầu thân 2 là weighing khi có
//   bằng chứng cân, còn lại tương phản — không bao giờ addition.
// - largely: thân 1 nhượng bộ trừ khi đầu thân là lý do của người
//   viết nhắc lại luận điểm intro2 (largelyHeadIsAuthorReason).
// - "On the positive/negative side" sau câu nêu cả hai mặt là cụ
//   thể hóa (specification); sau thân một phía là tương phản.
// intro2En/body2HeadEn/body1HeadEn/body1Relation/prevEn là ngữ cảnh
// cùng lập trường caller truyền khi có.
export function deriveRelationToPrev({ section, slot, title, en, fn,
  stanceId, taskType, intro2En, body2HeadEn, body1HeadEn,
  body1Relation, prevEn } = {}) {
  const stance = String(stanceId || '')
  const text = String(en || '')
  const integrated = /^(integrated|balanced)$/.test(stance)
  const discuss = /^view_[ab]_stronger$/.test(stance)
    || (!integrated && /discuss both/i.test(String(taskType || '')))
  const largely = /^largely_/.test(stance)
  const concessionFirst = discuss || largely || /outweigh/.test(stance)
  if (section === 'intro') {
    return slot === 'intro1' ? 'restatement' : 'stance_forecast'
  }
  if (section === 'conclusion' || fn === 'conclusion') return 'conclusion'
  // Khuyến nghị (round-29): câu đề xuất hành động đưa giải pháp
  // cho vấn đề vừa phân tích, quan hệ solution kể cả khi however/
  // instead chen trong câu.
  if (fn === 'recommendation') return 'solution'
  // Round 30: caller truyền fn/title dữ liệu cũ (Hệ quả/Tổng hợp
  // hai phía) thì relation vẫn theo chức năng thật của câu —
  // khuyến nghị should/must therefore là solution, Together + show
  // whether là synthesis, fear that là addition, depends on là
  // limitation — khớp title/function derivation ở trên.
  const semantic30 = semanticFunctionOverride(text, fn)
  if (semantic30) return semantic30.relation
  const isHead = fn === 'topic_sentence' || slot === 'b1s1' || slot === 'b2s1'
  const explicitConcession = /nhượng bộ|phía đối lập/i.test(title || '')
    || /^\s*(admittedly|it is true that|granted|although|even though)\b/i.test(text)
  const onSide = /^\s*on the (positive|negative) side\b/i.test(text)
  const contrastStart = /^\s*(however|nevertheless|nonetheless|in contrast|by contrast|on the other hand|on the positive side|on the negative side)\b/i
    .test(text)
    || /^\s*despite\b[^.;]{0,60}?\b(benefits?|advantages?|this|these|that)\b/i
      .test(text)
  const medialContrast = /\bnevertheless\b/i.test(text)
    || /[,;]\s*(however|nonetheless),/i.test(text)
  // Thân 1 có phải phía nhượng bộ không: quan hệ đã suy của đầu thân
  // 1 thắng; không có thì xét dấu hiệu trong chính đầu thân 1, rồi
  // mới tới mặc định cấu trúc (largely lật thành lý do thì không).
  const body1Concession = body1Relation
    ? body1Relation === 'concession'
    : body1HeadEn
      ? /^\s*(admittedly|it is true that|granted|although|even though)\b/i
          .test(body1HeadEn)
        || isAttributedHead(body1HeadEn)
        || (concessionFirst
          && !(largely && largelyHeadIsAuthorReason(body1HeadEn, intro2En)))
      : concessionFirst
  // Luận điểm của phía ủng hộ ở vị trí không phải đầu thân
  // (Supporters therefore argue… ở slot result): mở quan điểm
  // được quy chiếu cho phía ủng hộ, không phải lý do của người
  // viết (reason) hay tiếp nối trình tự (sequence). Ở đầu thân
  // thì luật đầu thân bên dưới quyết định (nhượng bộ/topic_view
  // theo cấu trúc lập trường).
  if (/luận điểm của phía ủng hộ/i.test(title || '')
      && slot !== 'b1s1' && slot !== 'b2s1') return 'topic_view'
  if (isHead && section === 'body1') {
    if (onSide) {
      return prevIsMixedEffects(prevEn || intro2En)
        ? 'specification' : 'contrast'
    }
    if (integrated) {
      if (explicitConcession) return 'concession'
      if (hasAuthorHeadWeighing(text)) return 'weighing'
      // Thân 1 integrated mở quan điểm thứ nhất (Supporters/
      // Critics/Those who… argue…): quan hệ với intro2 là mở
      // phía đầu tiên, không phải bổ sung ý (addition) và chưa
      // phải tương phản — tương phản nằm ở thân 2 phía còn lại.
      if (isAttributedHead(text)
          || /quan điểm a|phía được nêu tên/i.test(title || '')) {
        return 'topic_view'
      }
      return 'addition'
    }
    // Đầu thân ghi rõ hệ quả/nguyên nhân trong title (two-part
    // effects/causes): quan hệ theo đúng chức năng đó, không mặc
    // định reason cho đầu hệ quả.
    if (/\(hệ quả\)/i.test(title || '')) return 'consequence'
    if (/\(nguyên nhân\)/i.test(title || '')) return 'reason'
    // Outweigh two-part causes+advantages: thân 1 là nguyên nhân
    // trung tính của hiện tượng (because…, không danh từ phía
    // lợi/hại, không quy chiếu/nhượng bộ), không phải phía được
    // nhượng bộ chỉ vì lập trường có outweigh.
    if (/outweigh/.test(stance) && !explicitConcession
        && !isAttributedHead(text)
        && /\bcauses?\b|nguyên nhân/i.test(String(taskType || ''))
        && /\bbecause\b/i.test(text)
        && !/\b(advantages?|disadvantages?|benefits?|drawbacks?|downside|costs?|harms?)\b/i
          .test(text)) return 'reason'
    if (explicitConcession || /quan điểm đối lập/i.test(title || '')) {
      return 'concession'
    }
    if (largely && !isAttributedHead(text)
        && largelyHeadIsAuthorReason(text, intro2En)) return 'reason'
    if (concessionFirst) return 'concession'
    const attributedStance = /^(agree|disagree|default|positive|negative|guided-positive|guided-negative)$/
      .test(stance)
    if (attributedStance && isAttributedHead(text)) return 'concession'
    // intro2 nhượng bộ (Although/While…) + thân 2 quay lại phía người
    // viết (However/Nevertheless/More importantly/On the … side, hoặc
    // nevertheless/outweigh chen trong câu): thân 1 là phía nhượng bộ
    // kể cả khi câu thân 1 tự nó không quy chiếu cho ai.
    if (/^\s*(although|while)\b/i.test(String(intro2En || ''))
        && (/^\s*(however|nevertheless|nonetheless|more importantly|most importantly|on the positive side|on the negative side)\b/i
            .test(String(body2HeadEn || ''))
          || /\b(nevertheless|outweigh\w*)\b/i.test(String(body2HeadEn || '')))) {
      return 'concession'
    }
    // Default/positive/negative (không largely/completely/integrated):
    // intro2 Although + đầu thân 1 tự nó trình bày phía bị nhượng bộ
    // ("The main drawback … is the loss of social contact" sau
    // "Although … can reduce social interaction, I believe its
    // advantages outweigh this drawback"; "…does have some practical
    // advantages" sau "Although … can save time and water, I believe
    // this is mainly negative") + thân 2/luận điểm intro2 quay lại
    // phía người viết (Despite these concerns, the advantages are
    // greater / disadvantages are more serious, mainly negative):
    // đầu thân 1 là nhượng bộ, không phải lý do của người viết.
    // Thân 1 là nguyên nhân trung tính (guided: "Handwriting has
    // declined because digital devices are faster") không có danh từ
    // phía lợi/hại và không nhắc lại mệnh đề nhượng bộ nên không lật;
    // thân 1 tự phản bác nhượng bộ ("…do not make diet optional",
    // "…but this does not show…") cũng không lật.
    if (attributedStance
        && /^\s*(although|while|even though)\b/i.test(String(intro2En || ''))) {
      const rebuttalHead = /,\s*but\b[^.]*\b(not|does not|do not|cannot|never)\b/i
          .test(text)
        || /\b(do|does) not (make|show|rule out|mean)\b/i.test(text)
      const sideHead = /\b(main|principal|primary|greatest|strongest|major)\s+(drawback|disadvantage|downside|advantage|benefit)\b/i
          .test(text)
        || /\b(does|do|did|can|could|may|might)\s+(?:still\s+)?have\s+(?:some|several|certain|practical|real|clear)\b[^.;]{0,40}?\b(advantages?|benefits?|drawbacks?|disadvantages?)\b/i
          .test(text)
        || /^\s*(on the )?(positive|negative) side\b/i.test(text)
        || /\b(advantages?|disadvantages?|drawbacks?|benefits?)\b[^.;]{0,40}?\b(are|is)\s+(?:real|clear|practical|substantial)\b/i
          .test(text)
      const { concession: introConcession } = splitIntroClauses(intro2En)
      const concessionEcho = relationOverlap(text, introConcession).count >= 2
      const authorReturn = /^\s*(however|nevertheless|nonetheless|more importantly|most importantly|on the positive side|on the negative side|despite)\b/i
          .test(String(body2HeadEn || ''))
        || /\b(nevertheless|outweigh\w*|mainly\s+(?:a\s+)?(?:negative|positive)|advantages?\s+are\s+greater|disadvantages?\s+[^.;]{0,40}?\bare\s+more\s+serious)\b/i
          .test(String(body2HeadEn || ''))
        || /\b(outweigh\w*|mainly\s+(?:a\s+)?(?:negative|positive)\s+development)\b/i
          .test(String(intro2En || ''))
      if (!rebuttalHead && (sideHead || concessionEcho) && authorReturn) {
        return 'concession'
      }
    }
    if (hasAuthorHeadWeighing(text)
        && /\b(outweigh\w*|more importantly|most importantly)\b/i.test(text)) {
      return 'weighing'
    }
    if (contrastStart || medialContrast) return 'contrast'
    return 'reason'
  }
  if (isHead && section === 'body2') {
    if (onSide) {
      return prevIsMixedEffects(prevEn || body1HeadEn)
        ? 'specification' : 'contrast'
    }
    if (integrated && isAuthorSynthesisHead(text)) return 'synthesis'
    // Đầu thân 2 ghi rõ giải pháp (two-part causes/effects +
    // solutions): quan hệ là đưa giải pháp sau nguyên nhân/hệ
    // quả ở thân 1, không phải bổ sung ý (addition).
    if (/\(giải pháp\)/i.test(title || '')) return 'solution'
    // Nhiều đầu giải pháp chỉ ghi "Luận điểm chính": suy từ cấu
    // trúc đề hai phần (causes/problems/disadvantages/reasons +
    // solutions/measures/what governments can do/what can be
    // done), intro2 báo trước giải pháp, hoặc khung mở đầu giải
    // pháp trong chính câu — chỉ ở lập trường two-part/default,
    // không biến "solution" trong bài agree/disagree (giải pháp là
    // mệnh đề được đánh giá) thành quan hệ giải pháp, và không
    // match generic "what can arts tell us…".
    const twoPartSolutionTask = /^(default|positive|negative)$/.test(stance)
      && (/\b(solutions?|measures|giải pháp|biện pháp)\b/i
            .test(String(taskType || ''))
        || /what governments can do|what can be done|how [^.;]*can be (reduced|encouraged|improved|addressed)|causes \+ encouragement/i
            .test(String(taskType || ''))
        || /\b(solutions?|measures|steps can be taken|ways to (reduce|address|tackle))\b/i
            .test(String(intro2En || '')))
    const solutionHeadFrame = /^(default|positive|negative)$/.test(stance)
      && (/^\s*to (address|tackle|ensure|reduce|prevent|overcome)\b/i
            .test(text)
        || /^\s*(these problems|this problem|this issue) can be (overcome|addressed|reduced|tackled)\b/i
            .test(text)
        || /\b(governments?|councils?|schools?|employers?|families) (can|should|could) (address|tackle|reduce|help by|expand|introduce|enforce)\b/i
            .test(text))
    if (twoPartSolutionTask || solutionHeadFrame) return 'solution'
    if (hasAuthorHeadWeighing(text)) return 'weighing'
    // Round 32: thân 2 mở phía nặng hơn trong bài outweigh / phán
    // quyết positive-negative sau nhượng bộ thân 1 ("However,
    // profit-driven healthcare creates serious inequality", de90;
    // intro2 đã cân outweigh) là chuyển sang cân trọng lượng, không
    // chỉ tương phản. Thân 2 however trong bài agree/disagree
    // thường (không outweigh/phán quyết ở intro2) giữ contrast.
    if (body1Concession && contrastStart && !isAttributedHead(text)
        && (/\boutweigh\w*\b/i.test(String(intro2En || ''))
          || /\boutweigh\b/i.test(String(taskType || ''))
          || /\b(?:largely|mainly|mostly)\s+(?:a\s+)?(?:negative|positive)\b/i
            .test(String(intro2En || '')))) {
      return 'weighing'
    }
    // Largely: thân 2 là bất lợi chính của người viết (can
    // disadvantage…) sau nhượng bộ thân 1, không từ nối tương
    // phản và không tự cân: quan hệ là lý do/bất lợi, không ghi
    // cân trọng lượng từ so sánh cơ chế trong câu.
    if (largely && body1Concession && !contrastStart
        && !medialContrast
        && /\b(can|could|may|might)\s+disadvantage\b/i.test(text)) {
      return 'reason'
    }
    if (explicitConcession) return 'concession'
    // "still" tương phản ở đầu câu khi thân 1 là lý do của người viết
    // (largely lật): thân 2 quay lại phía được thừa nhận — tương
    // phản, không phải bổ sung ("Science still deserves…").
    const stillContrast = body1Relation === 'reason'
      && text.trim().split(/\s+/).slice(0, 5)
        .some(w => /^still[.,]?$/i.test(w))
    if (contrastStart || medialContrast || stillContrast) return 'contrast'
    if (integrated) {
      return isAttributedHead(text) ? 'contrast' : 'addition'
    }
    if (body1Concession) return 'contrast'
    return 'addition'
  }
  if (onSide) {
    return prevIsMixedEffects(prevEn) ? 'specification' : 'contrast'
  }
  if (/^\s*(admittedly|it is true that|granted)\b/i.test(text)) return 'concession'
  if (/^\s*(more importantly|most importantly|above all)\b/i.test(text)) return 'weighing'
  // Minh họa chen giữa câu ("Medicine and engineering, for
  // instance, require…") quan hệ với ý trước là đưa ví dụ, kể cả
  // khi title dữ liệu ghi lý do/cụ thể hóa/hệ quả. "for instance
  // by V-ing" chỉ minh họa cách thức trong câu hệ quả nên không
  // thuộc lớp parenthetical này.
  if (hasMedialExampleLinker(text) && fn !== 'weighing') return 'example'
  // Câu cân trọng lượng thật ("Their importance, however, does not
  // outweigh…") quan hệ là cân trọng lượng; however chen giữa là
  // modifier tương phản, không nuốt quan hệ cân thành contrast.
  if (fn === 'weighing' && hasAuthorWeighing(text)) return 'weighing'
  if (contrastStart) return 'contrast'
  // Câu giới hạn có however chen giữa ("This supplement, however,
  // does not replace…") quan hệ chính là giới hạn; tương phản hiện
  // ở modifier, không làm fn limitation lệch relation contrast.
  if (fn === 'limitation' && medialContrast) return 'limitation'
  // however/nevertheless chen giữa câu (sau chủ ngữ, có dấu phẩy hai
  // bên, hoặc "can nevertheless…") cũng là tương phản với ý trước,
  // không suy thành limitation chỉ vì chức năng câu được khai là giới
  // hạn/điều kiện.
  if (medialContrast) return 'contrast'
  // Câu "cơ chế" mà vế but tự giới hạn/phản bác chính lợi ích vừa nêu
  // ("Compact living can also reduce land use, but that is a benefit
  // of smaller homes, not of lacking a balcony itself"; "courtyards
  // can help, but they require travel…"; "laws can reduce risks, but
  // they do not remove the danger") quan hệ với ý trước là giới hạn,
  // không phải cơ chế vận hành. Vế but khẳng định phía người viết sau
  // một nhượng bộ ("interests do not disappear, but good relations
  // make compromise possible"; "may have no more experience, but a
  // later age can provide…") là tương phản. Chỉ áp cho fn mechanism:
  // câu minh họa/hệ quả chứa but nội bộ vẫn giữ quan hệ của nó.
  if (fn === 'mechanism' && /,\s*but\b/i.test(text)) {
    const butClause = text.slice(text.search(/,\s*but\b/i))
    if (/\b(not|never|cannot|can not|do not|does not|did not|require|requires|need|needs|one factor|repeated|only|alone does not)\b/i
        .test(butClause)) return 'limitation'
    if (/\b(can|could|make|makes|provide|provides|allow|allows)\b/i
        .test(butClause)
        && /\b(not|no|never|may have no)\b/i.test(text.slice(0,
          text.search(/,\s*but\b/i)))) return 'contrast'
  }
  if (fn === 'weighing') {
    const fallback = weighingFallback(text)
    if (fallback) return fallback.relation
  }
  if (fn === 'link_back') return 'addition'
  return FUNCTION_RELATION[fn] || 'sequence'
}
// Thay thế gần nghĩa: chỉ nhận "thay được trong ngữ cảnh này" khi điều
// kiện nói rõ việc thay thế (không suy từ "tương đương/cùng nghĩa" nằm
// trong câu giải thích khác, không nhận hedges "hầu hết/khi…") VÀ thử
// thay thật vào câu ví dụ qua kiểm tra ngữ pháp (biên từ, dạng -s/-ed/
// -ing của từ cuối, mạo từ a/an, số ít/nhiều sau lượng từ). Không qua
// thì hạ xuống related_not_substitutable/register_variant, không bịa
// câu thử thay chung chung.
const inflectionClass = word => {
  const w = String(word || '').toLowerCase().replace(/[^a-z'-]/g, '')
  if (!w) return 'base'
  if (w.endsWith('ing')) return 'ing'
  if (/(ed|en)$/.test(w) && w.length > 3) return 'ed'
  if (/(ss|us|is)$/.test(w)) return 'base'
  if (/s$/.test(w)) return 's'
  return 'base'
}
const lastWordOf = phrase => (String(phrase || '').trim().toLowerCase()
  .match(/[a-z][a-z'-]*$/g) || [''])[0]
export function safeSubstitutionTest(exampleEn, term, nearTerm, options = {}) {
  const example = String(exampleEn || '')
  const from = String(term || '').trim()
  const to = String(nearTerm || '').trim()
  if (!example || !from || !to || /[/|]/.test(to)) return null
  let hit = findCueOccurrences(example, from)[0]
  let toPhrase = to
  if (!hit && options.allowInflectionMismatch
      && inflectionClass(lastWordOf(from)) === 'base'
      && inflectionClass(lastWordOf(to)) === 'base') {
    // Ví dụ dùng số nhiều của cụm số ít ("Physical books…" cho term
    // "physical book"): thử dạng số nhiều và số nhiều hoá cụm thay thế.
    hit = findCueOccurrences(example, `${from}s`)[0]
    if (hit) toPhrase = `${to}s`
  }
  if (!hit) return null
  // Dạng từ cuối phải cùng lớp: punished…(ed) không thay bằng penalties(s),
  // danh từ số nhiều không thay bằng số ít và ngược lại. Ngoại lệ: điều
  // kiện đã khẳng định rõ hai cụm thay nhau được (hoặc quan hệ dữ liệu
  // khai substitutable) và hai cụm là diễn giải danh từ có đầu danh từ
  // khác vị trí ("urban cycling" -> "cycling in cities", "recyclable
  // materials" -> "materials that can be recycled"): lớp từ cuối khác
  // nhau không làm câu thử thay sai ngữ pháp, câu thử thay vẫn hiện cho
  // học viên đối chiếu.
  if (inflectionClass(lastWordOf(from)) !== inflectionClass(lastWordOf(to))
      && !options.allowInflectionMismatch) {
    return null
  }
  const before = example.slice(0, hit.start)
  const prevWord = (before.trim().toLowerCase().match(/[a-z][a-z'-]*$/) || [''])[0]
  const toFirst = (to.toLowerCase().match(/^[a-z][a-z'-]*/) || [''])[0]
  // "systems for elderly care" -> "systems for care for older people":
  // cụm thay thế lặp lại giới từ ngay trước chỗ trống thì câu thử thay
  // lủng củng, không nhận là thay được trong ngữ cảnh này.
  const toWords = to.toLowerCase().match(/[a-z][a-z'-]*/g) || []
  if (['for', 'of', 'in', 'on', 'with', 'from', 'by', 'to'].includes(prevWord)
      && toWords[1] === prevWord) return null
  const toPlural = inflectionClass(lastWordOf(to)) === 's'
  if (['a', 'an', 'each', 'every'].includes(prevWord) && toPlural) return null
  if (['these', 'those', 'many', 'several', 'both'].includes(prevWord)
      && !toPlural) return null
  // Danh từ riêng giữa câu không thay bằng cụm thường viết thường.
  const matched = example.slice(hit.start, hit.end)
  if (/^[A-Z]/.test(matched) && before.trim() && !/[.!?]\s*$/.test(before)
      && /^[a-z]/.test(to)) return null
  let replacement = toPhrase
  if (!before.trim() || /[.!?]\s*$/.test(before)) {
    replacement = replacement.charAt(0).toUpperCase() + replacement.slice(1)
  }
  let head = before
  if (['a', 'an'].includes(prevWord)) {
    if (DETERMINER_WORDS.has(toFirst)) {
      // Cụm thay thế đã có mạo từ/lượng từ riêng: bỏ mạo từ của câu gốc.
      head = before.replace(/\b(a|an)(\s+)$/i, '')
    } else {
      // Mạo từ theo âm đầu của cụm thay thế: an in-person -> a face-to-face.
      const vowelSound = /^[aeiou]/i.test(to)
        && !/^(uni|use|user|eu|one|once)/i.test(to)
        || /^(hour|honest|honour|heir)/i.test(to)
      const article = vowelSound ? 'an' : 'a'
      head = before.replace(/\b(a|an)(\s+)$/i,
        (m, old, space) => (/^[A-Z]/.test(old)
          ? article.charAt(0).toUpperCase() + article.slice(1) : article) + space)
    }
  }
  return (head + replacement + example.slice(hit.end)).trim()
}
function explicitSubstitutable(condition) {
  // Bỏ các mệnh đề phủ định có phạm vi riêng trước khi tìm khẳng định
  // thay được: "Hai cụm thay nhau được…; screen time rộng hơn, không
  // thay" và "…thay được; caring… không thay vị trí danh từ" vẫn là
  // khẳng định thay được cho cặp cụm chính, phủ định chỉ áp cho cụm/
  // vị trí khác. Ngược lại "không thay thế được" đứng một mình không
  // phải khẳng định thay được.
  const c = String(condition || '')
    .replace(/không (?:thể )?thay (?:thế )?(?:được|trực tiếp được)/gi, ' ')
    .replace(/không thay\b[^.;]*/gi, ' ')
  // Xét từng vế: khẳng định thay được bị hedge trong chính vế đó
  // ("thay được hầu hết", "thay được trong văn thường", "thay được
  // khi…", "thay được phần lớn/ở đa số/trong nhiều ngữ cảnh") không
  // phải thay được trong ngữ cảnh học thuật của câu mẫu — vế hedge
  // bị bỏ qua, vế khẳng định sạch khác (nếu có) vẫn tính.
  // "thay thế được + tân ngữ" là giải nghĩa thuật ngữ ("nhấn thay
  // thế được chuyến đi cụ thể"), không phải khẳng định hai cụm thay
  // nhau: chỉ nhận thay (thế) được khi nó là vị ngữ của cặp cụm
  // (hai cụm/cả hai/gần như/cụm giải thích… thay được, hoặc thay
  // được đứng cuối vế / trước "trong ngữ cảnh này/đề này/câu mẫu/cho nhau").
  for (const segment of c.split(/[.;]/)) {
    const s = segment.trim()
    if (!s) continue
    if (/^\s*cùng nghĩa\b/i.test(s)) return true
    if (/tương đương trong (ngữ cảnh|đề) này/i.test(s)
        && !/hầu hết|phần lớn|đa số|văn thường/i.test(s)) return true
    if (!/thay (?:thế )?(?:được|nhau được|trực tiếp được)/i.test(s)) {
      continue
    }
    if (/hầu hết|phần lớn|đa số|văn thường|văn nói|trong nhiều|thay được khi|thay thế được khi|chỉ thay/i
        .test(s)) continue
    if (/(hai cụm|cả hai|cụm giải thích|cụm gần nghĩa|gần như|gần|đồng nghĩa)[^.;]*thay (?:thế )?(?:được|nhau được|trực tiếp được)/i
        .test(s)) return true
    if (/thay (?:thế )?(?:được|nhau được|trực tiếp được)(?=\s*(?:$|trong (?:ngữ cảnh|đề) này|trong câu mẫu|ở đây|cho nhau))/i
        .test(s)) return true
  }
  return false
}
// "X hẹp/rộng hơn" trong điều kiện: chủ ngữ của so sánh có thể là cụm
// gần nghĩa, cụm gốc, hoặc một cụm thứ ba ("screen time rộng hơn").
// Chỉ suy narrower/broader (nghĩa của cụm gần nghĩa so với cụm gốc)
// khi chủ ngữ xác định được là một trong hai cụm, kể cả dạng rút gọn
// ("Sharing traditions… hẹp hơn exchange", "The media rộng hơn news
// coverage"); mơ hồ thì trả null để caller hạ xuống nhãn an toàn,
// không đảo ngược quan hệ như cách so vị trí nguyên văn cũ.
function narrowerBroader(term, near, condition) {
  const c = String(condition || '').toLowerCase()
  const m = c.match(/(hẹp|rộng) hơn/)
  if (!m) return null
  const kind = m[1] === 'hẹp' ? 'narrower' : 'broader'
  const opposite = kind === 'narrower' ? 'broader' : 'narrower'
  const stem = w => w.replace(/'s$/, '').replace(/ies$/, 'y')
    .replace(/(es|s|ing|ed)$/, '')
  const words = text => (String(text || '').toLowerCase()
    .match(/[a-z][a-z'-]*/g) || []).map(stem)
  const STOP = new Set(['the', 'a', 'an', 'of', 'to', 'for', 'in', 'on',
    'with', 'and', 'or', 'as', 'by', 'from', 'that', 'this', 'it', 'is',
    'are', 'be', 'more', 'most'])
  const distinctive = (phrase, other) => {
    const otherWords = new Set(words(other))
    return new Set(words(phrase).filter(w => !STOP.has(w)
      && !otherWords.has(w)))
  }
  const nearDistinct = distinctive(near, term)
  const termDistinct = distinctive(term, near)
  const before = c.slice(0, m.index)
  let segment = before.split(/[;.,]/).pop() || ''
  if (!words(segment).length && before.trim()) {
    // "mentors hướng dẫn, định hướng rộng hơn": chủ ngữ ở vế trước dấu phẩy.
    const parts = before.split(/[;.]/).pop().split(',')
    segment = parts.find(part => words(part).length) || segment
  }
  if (/cụm thay thế|cụm gần nghĩa|liệt kê cụ thể/.test(segment)) return kind
  // Chỉ lấy token tiếng Anh nguyên vẹn trong đoạn chủ ngữ (không lấy
  // mảnh ASCII của âm tiết tiếng Việt như "chỉ" -> "ch").
  const segTokens = [...segment.matchAll(/(?<![\p{L}])([a-z][a-z'-]*)(?![\p{L}])/gu)]
    .map(m => stem(m[1]))
  const segWords = new Set(segTokens)
  if (!segWords.size) {
    // "Hẹp hơn surveillance: …" chủ ngữ ngầm là cụm gốc; đoạn chủ ngữ
    // chỉ có tiếng Việt ("Cả hai hẹp hơn full cost") thì mơ hồ.
    return before.trim() ? null : opposite
  }
  const nearHit = [...segWords].some(w => nearDistinct.has(w))
  const termHit = [...segWords].some(w => termDistinct.has(w))
  if (nearHit === termHit) return null
  // Chủ ngữ chứa từ tiếng Anh thuộc cụm thứ ba ("Private information
  // hẹp hơn", "screen time rộng hơn", "Domestic products rộng hơn")
  // thì so sánh không phải giữa hai cụm chính.
  const allWords = new Set([...words(term), ...words(near)])
  const VN_ASCII = new Set(['chia', 'trong', 'cho', 'khi', 'hai', 'hay',
    'theo', 'chung', 'nhanh', 'cao', 'sau', 'xa', 'quanh', 'xong',
    'nghe', 'sang', 'bao', 'sao', 'kia', 'ai', 'ra', 'do', 'con',
    'nhung', 'cung', 'them', 'chi', 'la', 'va', 'cua', 'voi', 'khong',
    'co', 'duoc', 'nay', 'ca', 'mot', 'cac', 'nguoi', 'su', 'viec',
    'cach', 'muc', 'phan', 'diem', 'nghia', 'rat', 'qua', 'nhat',
    'se', 'da', 'dang', 'bi', 'tu', 'den', 'tai', 'nhu', 'neu', 'thi',
    'ma', 'hoac', 'vi', 'nen', 'de', 'len', 'xuong', 'vao', 'lai',
    'nua', 'thoi', 'chu', 'day', 'vay', 'the', 'gi', 'nao', 'dau',
    'may', 'tung', 'moi', 'toan', 'bo', 'rieng', 'khac', 'giong',
    'biet', 'dac', 'thu', 'chinh', 'phu', 'cu', 'tot', 'xau', 'lon',
    'nho', 'thap', 'dai', 'ngan', 'cham', 'manh', 'yeu', 'nang',
    'nhe', 'nong', 'gan', 'som', 'muon', 'cuoi', 'truoc', 'tren',
    'duoi', 'giua', 'ngoai', 'ben', 'canh', 'khap', 'suot', 'het',
    'roi', 'chua', 'van', 'cu', 'dung', 'phai', 'can', 'muon',
    'thich', 'thay', 'noi', 'lam', 'di', 've', 'toi', 'o', 'y'])
  if ([...segWords].some(w => !STOP.has(w) && !VN_ASCII.has(w)
      && !allWords.has(w))) return null
  // Đối tượng so sánh là cụm thứ ba ("hẹp hơn business and cultural
  // contact của đề") thì không suy quan hệ giữa hai cụm chính.
  const after = c.slice(m.index + m[0].length, m.index + m[0].length + 60)
  if (/của đề/.test(after) && !words(after).some(w => termDistinct.has(w)
      || nearDistinct.has(w))) return null
  return nearHit ? kind : opposite
}
function substitutionOptions(item) {
  const rel = item?.relation || item?.near_synonym_relation
  const c = String(item?.near_synonym_conditions || item?.constraintVi || '')
  return {
    allowInflectionMismatch: rel === 'substitutable_in_context'
      || explicitSubstitutable(c),
  }
}
export function deriveRelation(item, exampleEn = '') {
  const rel = item?.relation || item?.near_synonym_relation
  const c = String(item?.near_synonym_conditions || item?.constraintVi || '')
  const near = item?.near_synonym || item?.nearSynonym?.term || ''
  const test = safeSubstitutionTest(exampleEn, item?.term, near,
    substitutionOptions(item))
  if (rel && NEAR_SYNONYM_LABELS[rel]) {
    if (rel !== 'substitutable_in_context') return rel
    return test ? rel : 'related_not_substitutable'
  }
  const explicit = explicitSubstitutable(c)
  if (!explicit
      && /không tương đương|không thay|không thể thay|chưa.*kiểm chứng/i.test(c)) {
    return 'related_not_substitutable'
  }
  if (!/^\s*cùng nghĩa\b/i.test(c)) {
    const scope = narrowerBroader(item?.term, near, c)
    if (scope) return scope
  }
  if (explicit && test) return 'substitutable_in_context'
  if (/sắc thái|văn phong|trang trọng/i.test(c)) return 'register_variant'
  return 'related_not_substitutable'
}
// Nhãn đầu dòng Tab 2 cho cụm đi kèm: mặc định "Gần nghĩa", nhưng
// trái nghĩa và dạng sai cần tránh không được đội lốt gần nghĩa.
// Marker trong điều kiện chỉ áp khi nó nói về chính cụm đi kèm:
// "Downstream là từ trái nghĩa (hạ nguồn), không thay được cho
// upstream" và "Dạng sai — cần tránh: không dùng practising
// confidence" là trái nghĩa/dạng sai của cụm đi kèm; còn "mua bốc
// đồng là trái nghĩa" (khái niệm thứ ba) hay "Dạng sai — cần tránh:
// speed-calming" (dạng thứ ba ở cuối điều kiện, cụm đi kèm vẫn là
// speed-reducing measures hợp lệ) thì cụm đi kèm vẫn là gần nghĩa.
export function nearSynonymHeadLabel(ns) {
  const term = String(ns?.term || '').trim()
  const original = String(ns?.originalTerm || ns?.original || '').trim()
  const condition = String(ns?.constraintVi || ns?.near_synonym_conditions || '')
  if (!term || !condition) return 'Gần nghĩa'
  const esc = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const escOriginal = original
    .replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  // Dạng sai: điều kiện mở đầu bằng marker dạng sai, hoặc nói rõ
  // không dùng chính cụm đi kèm.
  // Chỉ khi dạng sai nói về chính cụm đi kèm ("không dùng
  // practising confidence"); marker dạng sai ở đầu điều kiện mà
  // dạng sai là cụm thứ ba ("Dạng sai: không dùng cycling use; cụm
  // gần nghĩa đúng là bicycle use") thì cụm đi kèm vẫn gần nghĩa.
  if (new RegExp(`không dùng\\s+${esc}\\b`, 'i').test(condition)) {
    return 'Dạng sai cần tránh'
  }
  // Tương phản mở đầu điều kiện ("Tương phản — không thay thế:
  // instead of their main field…", "Tương phản về phạm vi/mức độ
  // — không thay thế: broad restrictions/complete ban…"): cụm đi
  // kèm là phía tương phản, không đội lốt gần nghĩa.
  if (/^\s*tương phản\b/i.test(condition)) {
    return 'Tương phản — không thay thế'
  }
  // Phân biệt chính tả/loại từ của cặp dạng gần giống nhau
  // ("BrE: practise là động từ, practice là danh từ"): cụm đi kèm
  // là dạng khác loại từ, không phải gần nghĩa thay thế được.
  // Chỉ áp khi điều kiện gán loại từ khác nhau cho chính hai dạng
  // và hai dạng chia sẻ gốc chính tả; ghi chú BrE/AmE thông thường
  // về một cụm gần nghĩa thật không thuộc mẫu này.
  {
    const posPair = condition.match(
      /\b([a-z][a-z-]*)\s+là\s+(động từ|danh từ|tính từ)\s*,\s*([a-z][a-z-]*)\s+là\s+(động từ|danh từ|tính từ)/i)
    if (posPair && posPair[2].toLowerCase() !== posPair[4].toLowerCase()) {
      const [a, b] = [posPair[1].toLowerCase(), posPair[3].toLowerCase()]
      const nearLow = term.toLowerCase()
      const shared = [...a].findIndex((ch, i) => ch !== b[i])
      const prefix = shared === -1 ? Math.min(a.length, b.length) : shared
      if ((nearLow === a || nearLow === b) && prefix >= 4) {
        return 'Khác loại từ — không thay thế'
      }
    }
  }
  // Cụm đi kèm bị nói rõ là mơ hồ/không tự nhiên và điều kiện chỉ
  // định dùng lại cụm gốc ("Sustainable work mơ hồ; dùng
  // meaningful work that they can sustain", "Departing shift
  // không tự nhiên; dùng outgoing shift…"): không ghi gần nghĩa.
  // Chỉ áp khi đích "dùng …" là chính cụm gốc; "dùng lowest legal
  // age" (đích là biến thể của cụm đi kèm) vẫn là gần nghĩa.
  if (original
      && new RegExp(`\\b${esc}\\b[^.;]{0,30}?\\b(mơ hồ|không tự nhiên|không đúng|không rõ)`, 'i')
        .test(condition)
      && new RegExp(`;\\s*dùng\\s+${escOriginal}\\b`, 'i')
        .test(condition)) {
    return 'Không nên dùng — không thay thế'
  }
  // Trái nghĩa: chính cụm đi kèm là chủ ngữ của "là (từ) trái
  // nghĩa" trong cùng một vế. Marker nói về khái niệm thứ ba
  // ("mua bốc đồng là trái nghĩa") không khớp mẫu này.
  if (/^\s*(?:trái|đối|ngược) nghĩa\b/i.test(condition)
      || new RegExp(`\\b${esc}\\b[^.;]{0,40}?là (?:từ )?(?:trái|đối|ngược) nghĩa`, 'i')
        .test(condition)) return 'Trái nghĩa'
  return 'Gần nghĩa'
}
export function buildNearSynonym(item, exampleEn = '', extra = {}) {
  const near = item?.near_synonym || item?.nearSynonym?.term
  if (!near) return null
  const relation = deriveRelation(item, exampleEn)
  const test = relation === 'substitutable_in_context'
    ? safeSubstitutionTest(exampleEn, item?.term, near,
      substitutionOptions(item)) : null
  return {
    term: near,
    ...extra,
    headLabel: nearSynonymHeadLabel({
      term: near,
      originalTerm: item?.term || '',
      constraintVi: item?.near_synonym_conditions || item?.constraintVi || '',
    }),
    relation,
    constraintVi: item?.near_synonym_conditions || item?.constraintVi
      || 'Chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.',
    ...(test ? { substitutionTest: test } : {}),
  }
}

// Ví dụ từ vựng phải là câu trần thuật đầy đủ (chủ ngữ + động từ hữu
// hạn), không phải mảnh câu/mệnh lệnh không chủ ngữ ("Protection
// through regulation and policy.", "Reduce income and environmental
// barriers.", "An informal meeting afterwards.") — học viên chép
// nguyên mảnh câu vào bài viết. Detector bảo thủ: chỉ bắt (a) câu mở
// đầu bằng động từ mệnh lệnh và không có trợ động từ/modal nào, (b)
// câu ngắn không có dấu hiệu động từ hữu hạn nào.
const IMPERATIVE_STARTERS = new Set(['avoid', 'identify', 'match', 'meet',
  'test', 'check', 'return', 'live', 'teach', 'apply', 'link', 'install',
  'access', 'wait', 'buy', 'discard', 'preserve', 'challenge', 'make',
  'arrange', 'plan', 'support', 'help', 'increase', 'improve', 'delay',
  'judge', 'prefer', 'step', 'depend', 'reduce', 'give', 'maintain',
  'retain', 'prioritise', 'prioritize', 'consider', 'use', 'keep',
  'ensure', 'provide', 'allow', 'encourage', 'protect', 'promote',
  'develop', 'create', 'build', 'raise', 'lower', 'limit', 'control',
  'manage', 'choose', 'select', 'follow', 'adopt', 'introduce',
  'establish', 'implement', 'enforce', 'regulate', 'ban', 'fund',
  'invest', 'spend', 'save', 'pay', 'leave', 'distribute'])
const FINITE_VERBS = new Set([...BASE_VERBS, 'combine', 'negotiate',
  'require', 'sponsor', 'drive', 'encourage', 'improve', 'reveal', 'aid',
  'face', 'aim', 'exploit', 'match', 'involve', 'normalise', 'normalize',
  'exclude', 'push', 'threaten', 'remove', 'reconnect', 'dominate',
  'weaken', 'lengthen', 'suit', 'address', 'house', 'balance', 'bear',
  'admit', 'cooperate', 'appear', 'adjust', 'let', 'slow', 'divert',
  'preserve', 'tell', 'express', 'convey', 'explore', 'outweigh',
  'strain', 'exceed', 'spread', 'differ', 'force', 'damage', 'concern',
  'showcase', 'trigger', 'obscure', 'test', 'reward', 'see', 'engage',
  'arrive', 'overwhelm', 'deter', 'transmit', 'fit', 'justify', 'exert',
  'calibrate', 'diagnose', 'cover', 'compare', 'harm', 'interrupt',
  'hold', 'replace', 'pass', 'copy', 'buy', 'attach', 'shorten', 'put',
  'tie', 'cross', 'equate', 'deny', 'decide', 'conduct', 'expose',
  'pollute', 'arise', 'shape', 'cause', 'impose', 'matter', 'differ',
  'suit', 'beat', 'eat', 'grow', 'keep', 'leave', 'meet', 'pay',
  'sell', 'send', 'sit', 'stand', 'take', 'teach', 'think', 'win',
  'write', 'become', 'begin', 'bring', 'build', 'catch', 'choose',
  'come', 'do', 'draw', 'drink', 'fall', 'feel', 'find', 'get',
  'give', 'go', 'have', 'hear', 'know', 'lead', 'lose', 'make',
  'read', 'run', 'say', 'seek', 'set', 'speak', 'spend', 'understand', 'tailor', 'regard', 'fear', 'adopt', 'supplement',
  'guide', 'recycle', 'link', 'free', 'suit', 'justify', 'impose',
  'recommend', 'accelerate', 'ease', 'operate', 'shape', 'list',
  'stimulate', 'guarantee', 'allocate', 'beat', 'cannot', 'coordinate',
  'enforce', 'review', 'internalise', 'internalize', 'return', 'consume',
  'admire', 'persist', 'instil', 'instill', 'involve', 'look', 'place',
  'want', 'revise', 'decide', 'distribute', 'occur', 'outpace', 'built',
  'kept', 'became', 'denied', 'served', 'exposed', 'omitted', 'mean',
  'delay', 'commute', 'repatriate', 'travel', 'trace', 'dry', 'written',
  'given', 'taken', 'shown', 'known', 'grown', 'drawn', 'chosen',
  'deepen', 'mention', 'throw', 'travelled', 'traveled', 'imitate',
  'motivate', 'demand', 'pose', 'reoffend', 'connect', 'confirm', 'call'])
export function isFragmentExample(exampleEn) {
  const sentences = String(exampleEn || '').trim()
    .split(/(?<=[.!?])\s+/).filter(Boolean)
  if (!sentences.length) return true
  return sentences.some(sentence => {
    const words = (sentence.toLowerCase().match(/[a-z][a-z'-]*/g) || [])
    if (!words.length) return true
    const hasAux = words.some(w => AUXILIARY_WORDS.has(w) || w === 'cannot')
    if (hasAux) return false
    const stemCandidates = w => [w, w.replace(/ies$/, 'y'),
      w.replace(/es$/, ''), w.replace(/s$/, ''),
      w.replace(/es$/, 'e'), w.replace(/s$/, 'e')]
    const hasFinite = words.some((w, i) => {
      if (!i) return false
      const prev = words[i - 1] || ''
      // Động từ sau "to" là nguyên mẫu ("Avoid committing to a long
      // commute"), "needs" sau động từ mệnh lệnh là danh từ tân ngữ
      // ("Prioritise needs before…"), bổ nghĩa -ed sau mạo từ/giới
      // từ/động từ mệnh lệnh ("a shared garden", "during scheduled
      // calls", "Retain trained staff") không phải động từ hữu hạn.
      if (prev === 'to') return false
      if (w === 'needs' && IMPERATIVE_STARTERS.has(prev)) return false
      if (/(ed|en)$/.test(w) && (DETERMINER_WORDS.has(prev)
          || PREPOSITION_WORDS.has(prev)
          || IMPERATIVE_STARTERS.has(prev))) return false
      // Động từ nguyên thể chỉ hữu hạn sau chủ ngữ/trạng từ, không
      // sau tính từ/bổ nghĩa ("a long commute", "trained staff").
      const baseFinite = FINITE_VERBS.has(w)
        && (!DETERMINER_WORDS.has(prev)
          || ['some', 'many', 'few', 'several', 'all', 'both'].includes(prev))
        && !PREPOSITION_WORDS.has(prev)
        && !IMPERATIVE_STARTERS.has(prev)
        && !/ed$/.test(prev) && !KNOWN_ADJECTIVES.has(prev)
        && !['long', 'short', 'high', 'low', 'big', 'small', 'large',
          'great'].includes(prev)
      return baseFinite
        || (/s$/.test(w) && (!/ed$/.test(prev)
          || ['speed', 'need', 'seed', 'feed', 'deed', 'greed'].includes(prev))
          && !DETERMINER_WORDS.has(prev)
          && stemCandidates(w).some(stem => FINITE_VERBS.has(stem)))
        // Dạng quá khứ chỉ tính khi gốc động từ có trong lexicon:
        // "between/garden" (đuôi -en) không phải động từ hữu hạn.
        || (/(ed|en)$/.test(w) && [w.replace(/(ed|en)$/, ''),
          w.replace(/ied$/, 'y'), w.replace(/ed$/, 'e')]
          .some(stem => FINITE_VERBS.has(stem)))
    })
    // Mở đầu bằng động từ mệnh lệnh và không có động từ hữu hạn phía
    // sau: mảnh mệnh lệnh không chủ ngữ. "Access to medical care
    // matters" / "Work provides…" / "Lower costs create…" có động từ
    // hữu hạn nên là câu đầy đủ với chủ ngữ danh từ đồng hình.
    if (IMPERATIVE_STARTERS.has(words[0]) && !hasFinite
        && !SUBJECT_PRONOUNS.has(words[1] || '')) return true
    return !hasFinite && words.length <= 8
  })
}

// Ý (idea) trùng với bản dịch vi (nguyên văn, là đoạn con, hoặc nhãn +
// bản dịch) thì không hiện dòng "Ý:" riêng nữa — chỉ hiện bản dịch.
export function isIdeaDuplicate(idea, vi, title = '') {
  const norm = text => String(text || '').toLowerCase()
    .replace(/[^\p{L}\p{N}\s]/gu, ' ').replace(/\s+/g, ' ').trim()
  const a = norm(idea), b = norm(vi)
  if (!a || !b) return false
  if (a === b) return true
  const stripLead = text => text.replace(
    /^(tôi cho rằng|tôi tin rằng|ví dụ|tuy nhiên|xét tổng thể|nhìn chung|nhìn nhận tổng thể|admittedly)\s+/, '')
  const aCore = stripLead(a), bCore = stripLead(b)
  if (aCore === bCore) return true
  const titleNorm = norm(title)
  if (titleNorm && (a === `${titleNorm} ${b}` || aCore === `${titleNorm} ${bCore}`)) return true
  const longEnough = text => text.split(' ').length >= 4 || text.length >= 24
  if (longEnough(aCore) && bCore.includes(aCore)) return true
  if (longEnough(bCore) && aCore.includes(bCore)) return true
  return false
}

// Ghép mảnh assembly thành câu xem trước. Mảnh vốn ở đầu câu mang chữ hoa
// vị trí (Children/Parents/Governments/Supporters/Removing… — hàng trăm
// từ mở đầu thông thường trong corpus, không liệt kê hết được); khi mảnh
// chuyển xuống sau dấu phẩy/chấm phẩy/hai chấm thì hạ chữ hoa, TRỪ danh
// từ riêng: tháng/thứ/ngôn ngữ/quốc tịch, tên riêng đã biết, hoặc từ được
// chính câu gốc viết hoa giữa câu (Earth, Internet, Paris, Picasso…).
const COMMON_STARTERS = new Set(['the', 'a', 'an', 'this', 'that', 'these',
  'those', 'it', 'they', 'we', 'he', 'she', 'there', 'however', 'moreover',
  'furthermore', 'therefore', 'thus', 'consequently', 'nevertheless',
  'nonetheless', 'admittedly', 'overall', 'finally', 'first', 'second',
  'meanwhile', 'instead', 'in', 'on', 'for', 'as', 'by', 'with', 'without',
  'although', 'because', 'since', 'when', 'while', 'if', 'but', 'and', 'so',
  'yet', 'or', 'nor', 'many', 'most', 'some', 'such', 'other', 'another', 'each', 'every',
  'no', 'not', 'only', 'even', 'still', 'also', 'more', 'much'])
const PROPER_STARTERS = new Set(['I', 'January', 'February', 'March',
  'April', 'May', 'June', 'July', 'August', 'September', 'October',
  'November', 'December', 'Monday', 'Tuesday', 'Wednesday', 'Thursday',
  'Friday', 'Saturday', 'Sunday', 'English', 'Vietnamese', 'British',
  'American', 'European', 'Asian', 'African', 'Australian', 'French',
  'German', 'Spanish', 'Italian', 'Japanese', 'Korean', 'Chinese',
  'Indian', 'Western', 'Earth', 'Internet', 'Olympic', 'Olympics',
  'London', 'Paris', 'Shakespeare', 'Picasso', 'Guernica', 'Jamaica',
  'Kenya', 'Puerto', 'Rico', 'Christmas', 'Easter', 'Ramadan'])
function isProperStarter(word, originalEn) {
  if (PROPER_STARTERS.has(word)) return true
  // Bằng chứng trong chính câu gốc: từ viết hoa ở vị trí giữa câu
  // (không phải đầu câu/đầu câu thứ hai) và không xuất hiện dạng thường
  // trong câu là danh từ riêng của câu đó ("World Cup" không làm
  // "World leaders" thành danh từ riêng vì world cũng viết thường).
  const en = String(originalEn || '')
  if (new RegExp(`\\b${word.toLowerCase()}\\b`).test(en)) return false
  const re = new RegExp(`(^|[.!?]\\s+|[\\s,;:("'])${word}\\b`, 'g')
  for (const m of en.matchAll(re)) {
    if (m[1] && !/[.!?]/.test(m[1])) return true
  }
  return false
}
export function assembleChunkText(parts, originalEn = '') {
  let text = (parts || []).join(' ')
    // Round 32: từ nối chen giữa câu phải có dấu phẩy hai phía
    // ("climate change, overall, is…", "I, however, largely
    // agree…", "schools, admittedly, remain…"); dạng medial chỉ
    // mang dấu phẩy sau nên ghép thô từng ra "climate change
    // overall, is". Sau dấu phẩy/chấm phẩy sẵn có thì không thêm.
    // Integrator: "overall/however…" cuối mệnh đề trong chính
    // câu gốc ("…fewer births overall, it can…", "…positive
    // overall, because…") không phải từ nối chen giữa câu —
    // chèn dấu phẩy trước nó làm ghép gốc không khớp câu mẫu
    // (assemblyRenderMissing 13). Chỉ chèn khi câu gốc không có
    // dạng "<từ> overall," cuối mệnh đề đó.
    .replace(/([A-Za-z][A-Za-z'-]*)\s+(overall|on balance|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance),\s+/gi,
      (m, before, word) => before.toLowerCase() === word.toLowerCase()
        || new RegExp(`[A-Za-z] ${word},`, 'i')
          .test(String(originalEn || ''))
        ? m : `${before}, ${word.toLowerCase()}, `)
    // Round 34 finisher: từ nối trần xuống cuối câu sau mệnh đề phụ
    // đưa lên đầu ("Because…, I disagree with treating young
    // offenders as adults however.") phải có dấu phẩy trước nó như
    // dạng final ", however". Trạng ngữ overall cuối câu gốc
    // ("…congestion overall.") giữ nguyên không dấu phẩy.
    .replace(/([A-Za-z][A-Za-z'-]*)\s+(however|overall|on balance|more importantly|by contrast|in contrast|for example|for instance),?([.!?])?\s*$/i,
      (m, before, word, punct) => new RegExp(
          `[A-Za-z] ${word}[.!?]\\s*$`, 'i')
          .test(String(originalEn || ''))
        ? m : `${before}, ${word.toLowerCase()}${punct || '.'}`)
    .replace(/\s+([,.;!?])/g, '$1').replace(/,\s*,/g, ',').replace(/,([.!?])/g, '$1')
    // Mảnh cuối câu gốc mang dấu chấm kết câu ("…horizons.") rồi mảnh
    // movable dạng final mở đầu bằng dấu phẩy (", for example") ghép
    // thành "horizons., for example.": bỏ dấu chấm kết câu trước dấu
    // phẩy của dạng final. Dấu chấm của viết tắt (p.m./a.m./e.g./
    // i.e./U.S.) và chữ cái đầu tên riêng đứng trước dấu phẩy là
    // đúng chính tả nên giữ nguyên.
    .replace(/([A-Za-z]+(?:\.[A-Za-z]+)*)(['"’\])]*)([.!?])\s*,/g,
      (m, word, quote, punct) => punct === '.' && word.includes('.')
        ? m : `${word}${quote},`)
    // REOPEN3 integrator hand-sample C27: mảnh chính mang dấu
    // chấm kết câu rồi tới từ nối diễn ngôn dạng medial + adjunct
    // cuối ("...homes. for example, after reporting...") hoặc
    // adjunct by-... dạng final không dấu phẩy dẫn ("...children.
    // by waiting...") là một câu ghép lại, dấu chấm phải thành
    // dấu phẩy. Viết tắt p.m./a.m. giữ dấu chấm, thêm dấu phẩy
    // sau nó trước từ nối medial. Quét toàn corpus: 19 trật tự
    // được nhận có ". <thường>" (4 là p.m. hợp lệ), sửa tại đây
    // còn 3 p.m. hợp lệ.
    .replace(/\b(p\.m\.|a\.m\.)\s+(overall|on balance|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance),/gi,
      '$1, $2,')
    // Dấu chấm trước mệnh đề phụ (when/because/although...)
    // là dấu hiệu fragment mà discourseScopeBad dựa vào để
    // từ chối trật tự sai phạm vi, không được xoá tại đây;
    // các trường hợp còn lại (từ nối medial, adjunct by-+V-ing
    // final, participle medial thiếu dạng medial de115) là
    // một câu ghép lại nên dấu chấm thành dấu phẩy.
    .replace(/([A-Za-z]{2,})\.\s+(?!(?:when|because|since|while|although|even though|even when|even if|if|unless|whereas|so that|before|after)\b)([a-z])/g,
      '$1, $2')
    // REOPEN4 C27: mệnh đề phụ xếp chồng ở đầu câu mang dạng
    // initial viết hoa ("While … in industries Where image is
    // commercially valuable, wealth…", quét 26 trật tự được
    // nhận): hạ thường và thêm dấu phẩy tách mệnh đề, trừ câu
    // hỏi gián tiếp làm bổ ngữ của decide/makes/consider… ở
    // ngay trước ("decide where…", "consider which…") thì chỉ
    // hạ thường, dấu phẩy ở đó sai.
    .replace(/([A-Za-z][A-Za-z'-]*)\s+(Where|Who|Which|Whereas|When|While|Although|Because|Unless|Since|Once)\b/g,
      (m, before, word) => /^(decide|decides|make|makes|consider|considers|know|knows|show|shows|explain|explains|ask|asks|understand|understands|determine|determines|reveal|reveals|tell|tells|predict|predicts|see|sees|learn|learns|check|checks|change|changes)$/i
          .test(before)
        ? `${before} ${word.toLowerCase()}`
        : `${before}, ${word.toLowerCase()}`)
    .replace(/([,;:])\s+([A-Z][a-z]+)\b/g, (m, punct, w) =>
      isProperStarter(w, originalEn) ? m : `${punct} ${w.toLowerCase()}`)
    // Mạo từ "A" một chữ cái vốn ở đầu câu ("A higher minimum age…")
    // khi mảnh chuyển xuống sau dấu phẩy cũng hạ thành "a"; đại từ "I"
    // và danh từ riêng giữ nguyên chữ hoa.
    .replace(/([,;:])\s+A(?=\s)/g, '$1 a')
    // Từ nối vốn ở đầu câu bị chuyển xuống cuối câu không dấu phẩy
    // ("…benefit However") cũng hạ chữ hoa; danh từ riêng không bị đụng.
    .replace(/(\w)\s+([A-Z][a-z]+)\b/g, (m, before, w) =>
      COMMON_STARTERS.has(w.toLowerCase())
        ? `${before} ${w.toLowerCase()}` : m)
    .trim()
  text = text.charAt(0).toUpperCase() + text.slice(1)
  text = text.replace(/,+$/, '')
  if (/[.!?]$/.test(String(originalEn).trim()) && !/[.!?]$/.test(text)) text += '.'
  return text
}
// Bài ghép chỉ hoàn chỉnh khi ghép các mảnh theo thứ tự gốc ra đúng
// trọn câu mẫu. Assembly một phần của record hai câu (chỉ câu 1 hoặc
// chỉ câu 2) ghép ra thiếu câu còn lại: không hiện bài tập thiếu đó
// như thể ghép đủ câu mẫu — ẩn kèm thông báo trung thực ở renderer.
export function assemblyJoinMatchesEn(assembly, en) {
  const chunks = assembly?.chunks || []
  if (!chunks.length || !en) return false
  const norm = value => String(value || '')
    .replace(/’/g, "'").replace(/\s+/g, ' ')
    .replace(/\s+([,.;!?])/g, '$1').trim().toLowerCase()
  return norm(assembleChunkText(chunks.map(c => c.text), en)) === norm(en)
}
// Tách record nhiều câu thành từng câu để ghép mảnh theo câu: dấu
// chấm của viết tắt (p.m./a.m./e.g./i.e./U.S.) không phải cuối câu.
export function splitRecordSentences(en) {
  const text = String(en || '').trim()
  if (!text) return []
  const protectedText = text
    .replace(/\b(p\.m|a\.m|e\.g|i\.e|U\.S|U\.K)\./gi,
      m => m.replace(/\./g, '\u0001'))
  return protectedText
    .split(/(?<=[.!?])\s+(?=[A-Z"“'(])/)
    .map(part => part.replace(/\u0001/g, '.').trim())
    .filter(Boolean)
}
// Assembly của record nhiều câu là mảng, mỗi phần ghép đúng MỘT câu
// của record — không phần nào ghép trọn cả record nên kiểm tra ghép
// với toàn bộ en sẽ ẩn cả 257 record. Ghép-kiểm từng phần với câu
// của nó (theo thứ tự, mỗi câu một phần) và trả các phần render
// được kèm câu tương ứng; phần không khớp câu nào bị bỏ khỏi danh
// sách (caller hiện thông báo chưa khớp cho phần đó).
export function assemblySentenceParts(assembly, en) {
  const parts = Array.isArray(assembly) ? assembly
    : assembly ? [assembly] : []
  const sentences = splitRecordSentences(en)
  const out = []
  const usedSentences = new Set()
  for (const part of parts) {
    if (assemblyJoinMatchesEn(part, en)) {
      out.push({ assembly: part, en: String(en || '').trim() })
      continue
    }
    const at = sentences.findIndex((sentence, i) =>
      !usedSentences.has(i) && assemblyJoinMatchesEn(part, sentence))
    if (at >= 0) {
      usedSentences.add(at)
      out.push({ assembly: part, en: sentences[at] })
    }
  }
  return out
}

// Nhãn nhánh thân bài cho menu học viên. Nhãn dữ liệu có nội dung
// ("Chính — <ý>") được giữ; nhãn thiếu, nhãn chung chung ("Chính",
// "Thay thế") hoặc nhãn meta biên tập ("Thay thế (biên tập 2026)",
// editorial_2026_alternative) được suy thành nhãn nội dung phân biệt từ
// idea/vi của chính nhánh đó — chọn câu đầu tiên không trùng với nhánh
// anh em (câu chủ đề dùng chung bị bỏ qua). primary và *_main cùng tiền
// tố "Chính" nhưng khác nội dung nên không trùng nhãn.
const ROUTE_META_LABEL = /editorial_2026|biên tập 2026|\(biên tập\)|\bg7_|depth_|illustration_\w*_20\d\d/i
const ROUTE_GENERIC_LABEL = /^(chính|thay thế|tuyến chính|hướng \d+|thay thế \d+|minh họa|mẫu hướng dẫn)$/i
export function isMainRouteCode(code) {
  return /(^|_)(main|primary)(_|$)/.test(String(code || ''))
}
// Nhánh thay thế không suy từ route code đơn độc: corpus có route
// code chứa _main/_primary nhưng nhãn menu là "Thay thế 1/2" và
// overlay coverage 0 (chuỗi Tab 4 của nhánh chính không khớp),
// ngược lại route code không chứa main/primary nhưng nhãn "Hướng 1"
// và coverage đầy đủ chính là nhánh của chuỗi. Nhãn menu là tín
// hiệu chính; coverage overlay đã tải là tín hiệu corroborate khi
// nhãn thiếu.
export function isAlternativeRouteLabel(label) {
  const text = String(label || '').trim()
  if (/^(chính|hướng 1|mẫu hướng dẫn)(?=\s|—|$)/i.test(text)) return false
  return /^(thay thế|hướng [2-9]\d*|minh họa)(?=\s|—|$)/i.test(text)
}
export function routeIsAlternative(stance, section, code, coverage) {
  if (!code || code === 'sample') return false
  let label = stance?.route_labels?.[section]?.[code] || ''
  if (stance?.[section] && Object.keys(stance[section]).length) {
    const entry = routeMenuEntries(stance, section,
      Object.keys(stance[section])).find(([c]) => c === code)
    if (entry) label = entry[1]
  }
  if (label) return isAlternativeRouteLabel(label)
  if (coverage?.loaded && coverage.total > 0
      && coverage.covered === 0) return true
  if (coverage?.loaded && coverage.total > 0
      && coverage.covered === coverage.total) return false
  return !isMainRouteCode(code)
}
function routeGistCandidates(stance, section, code) {
  const rows = Object.values(stance?.[section]?.[code] || {})
  const seen = new Set(), out = []
  for (const row of rows) {
    let gist = String(row?.idea || row?.vi || '').trim()
      .replace(/^(ví dụ|tuy nhiên|xét tổng thể|nhìn chung|admittedly)[,:]?\s+/i, '')
      .replace(/[.\s]+$/, '')
    // Nhãn chức năng trước dấu hai chấm ("Cơ chế: …", "Quan điểm A: …")
    // không phải nội dung phân biệt nhánh.
    const colon = gist.indexOf(': ')
    if (colon > 0 && gist.slice(0, colon).split(/\s+/).length <= 4) {
      gist = gist.slice(colon + 2)
    }
    if (!gist || seen.has(gist.toLowerCase())) continue
    seen.add(gist.toLowerCase())
    // Không cắt cụt giữa cụm: nhãn menu luôn là cụm hoàn chỉnh, dù dài.
    out.push(gist.charAt(0).toLowerCase() + gist.slice(1))
  }
  return out
}
export function routeMenuEntries(stance, section, routeIds,
  disabled = new Set()) {
  const codes = [...(routeIds || [])]
  const altCodes = codes.filter(c => !isMainRouteCode(c) && c !== 'sample'
    && !/^illustrate/.test(c))
  const prefixFor = code => {
    if (code === 'sample') return 'Mẫu hướng dẫn'
    if (isMainRouteCode(code)) return 'Chính'
    if (code === 'illustrate') return 'Minh họa'
    if (code === 'illustrate_and_evaluate') return 'Minh họa và đánh giá'
    return altCodes.length > 1 ? `Thay thế ${altCodes.indexOf(code) + 1}`
      : 'Thay thế'
  }
  const candidates = new Map(codes.map(code =>
    [code, routeGistCandidates(stance, section, code)]))
  const siblingGists = code => new Set(codes.filter(c => c !== code)
    .flatMap(c => candidates.get(c).map(g => g.toLowerCase())))
  const entries = codes.map(code => {
    const fromData = stance?.route_labels?.[section]?.[code]
    let label = typeof fromData === 'string' ? fromData.trim() : ''
    if (!label || ROUTE_META_LABEL.test(label)
        || ROUTE_GENERIC_LABEL.test(label)
        || /(?:…|\.\.\.)\s*$/.test(label)) {
      const others = siblingGists(code)
      const gist = candidates.get(code)
        .find(g => !others.has(g.toLowerCase()))
        || candidates.get(code)[0] || ''
      label = gist ? `${prefixFor(code)} — ${gist}` : prefixFor(code)
    }
    return [code, label, disabled.has(code)]
  })
  // Bảo đảm phân biệt tuyệt đối trong menu: nhãn trùng được nối thêm ý
  // phân biệt tiếp theo của chính nhánh, cuối cùng mới đánh số.
  const seen = new Map()
  for (const entry of entries) {
    const [code] = entry
    if (!seen.has(entry[1])) { seen.set(entry[1], 1); continue }
    const extra = candidates.get(code)
      .find(g => !entry[1].toLowerCase().includes(g.toLowerCase()))
    if (extra) entry[1] = `${entry[1]} — ${extra}`
    if (seen.has(entry[1])) {
      const count = seen.get(entry[1]) + 1
      seen.set(entry[1], count)
      entry[1] = `${entry[1]} (${count})`
    } else seen.set(entry[1], 1)
  }
  for (const entry of entries) {
    if (entry[2]) entry[1] += ' — không ghép với thân bài còn lại'
  }
  return entries
}
// Generator: mỗi prompt chứa hàng chục slot (makeFrame + vocab scan
// từng slot) nên yield theo từng mục từ vựng/slot/patch để bản async
// chia lát ~4ms thật sự nhường luồng chính giữa prompt, không chỉ
// giữa các prompt — một prompt lớn từng giữ luồng chính 30–86ms.
// Title/function "Cân trọng lượng" không bằng chứng cân trong câu:
// derivation hạ xuống chức năng/title thật của câu (xem
// weighingFallback) ngay khi dựng overlay record, để Tab 2/3/4 không
// hiện "Cân trọng lượng — Hệ quả" mâu thuẫn nhau.
// Export cho check.js: validator đối chiếu function overlay với
// đúng derivation ngữ nghĩa này (minh họa chen giữa, however phản
// bác, cơ chế tự giới hạn bằng but, tổng hợp ngoài integrated,
// on-the-side cụ thể hóa, cân không bằng chứng) thay vì chỉ bảng
// title thô.
export function derivedFunctionTitle(section, rawTitle, en,
  structureFunction, stanceId, prevEn) {
  let fn = functionForTitle(section, structureFunction || rawTitle || '')
  let title = rawTitle || ''
  const text = String(en || '')
  // Round 30: khuyến nghị should/must therefore, tổng hợp Together
  // + show whether, nỗi lo fear that và giới hạn depends on thắng
  // title Hệ quả/Tổng hợp hai phía lệch; các hạ cấp bên dưới không
  // được lật ngược override này (tổng hợp thật ngoài integrated
  // vẫn giữ synthesis).
  const semantic30 = semanticFunctionOverride(text, fn)
  if (semantic30) { fn = semantic30.fn; title = semantic30.title }
  if (!semantic30 && fn === 'weighing') {
    const fallback = weighingFallback(text)
    if (fallback) { fn = fallback.fn; title = fallback.title }
  }
  // Round 31: "For example/For instance" mở đầu câu là minh họa,
  // kể cả khi slot khai Cụ thể hóa (2026 de37/de38/de58 ×11, corpus
  // 53 ca): tiêu đề hiển thị phải khớp chức năng minh họa thật.
  if (/^\s*for (example|instance)\b/i.test(text)) {
    fn = 'example'; title = 'Minh họa'
  }
  // Minh họa chen giữa câu bị khai lý do/cụ thể hóa/hệ quả/cơ chế:
  // chức năng thật là minh họa, khớp relation example ở Tab 4.
  if (!semantic30 && hasMedialExampleLinker(text)
      && ['reason', 'additional_reason', 'specification',
        'consequence', 'mechanism'].includes(fn)) {
    fn = 'example'; title = 'Minh họa'
  }
  // "On the positive side" sau câu nêu cả hai mặt là cụ thể hóa,
  // không phải lý do trực tiếp.
  if (['reason', 'additional_reason'].includes(fn)
      && /^\s*on the (positive|negative) side\b/i.test(text)
      && prevIsMixedEffects(prevEn)) {
    fn = 'specification'; title = 'Cụ thể hóa'
  }
  // Lý do phản bác bằng however chen giữa ("In my view, however,
  // that is an argument for fair tax rates") chức năng hiển thị là
  // so sánh/tương phản, khớp relation contrast.
  if (['reason', 'additional_reason'].includes(fn)
      && /[,;]\s*(however|nonetheless),/i.test(text)) {
    fn = 'comparison'; title = 'So sánh'
  }
  // Cơ chế tự giới hạn/phản bác bằng vế but: fn/title theo đúng
  // relation limitation/contrast mà deriveRelationToPrev suy ra,
  // không hiện "Cơ chế — Nêu giới hạn" lệch nhau.
  if (fn === 'mechanism' && /,\s*but\b/i.test(text)) {
    const butClause = text.slice(text.search(/,\s*but\b/i))
    if (/\b(not|never|cannot|can not|do not|does not|did not|require|requires|need|needs|one factor|repeated|only|alone does not)\b/i
        .test(butClause)) {
      fn = 'limitation'; title = 'Giới hạn/điều kiện'
    } else if (/\b(can|could|make|makes|provide|provides|allow|allows)\b/i
        .test(butClause)
        && /\b(not|no|never|may have no)\b/i
          .test(text.slice(0, text.search(/,\s*but\b/i)))) {
      fn = 'comparison'; title = 'So sánh'
    }
  }
  // Tổng hợp hai phía chỉ thuộc lập trường integrated/balanced.
  // Ở agree/disagree/largely/default, câu kết luận bằng therefore/
  // From this perspective là hệ quả, câu but tự giới hạn là giới
  // hạn — không hiện "Tổng hợp hai phía" trái cấu trúc lập trường.
  if (!semantic30 && fn === 'synthesis' && stanceId
      && !/^(integrated|balanced)$/.test(String(stanceId))) {
    if (/,\s*but\b/i.test(text)
        && !/\b(therefore|from this perspective)\b/i.test(text)) {
      fn = 'limitation'; title = 'Giới hạn/điều kiện'
    } else {
      fn = 'consequence'; title = 'Hệ quả'
    }
  }
  return { fn, title }
}
function* convertPilotPromptSteps(prompt, out) {
  if (!prompt?.id || !prompt?.year) return false
  // Mẫu guided của de1 được đặt tên de1-guided, stance positive/negative.
  const guided = String(prompt.id).endsWith('-guided')
  const topicId = guided ? String(prompt.id).slice(0, -'-guided'.length) : prompt.id
  const topicKey = `${prompt.year}/${topicId}`
  const mapStance = stanceId => (guided && ['positive', 'negative'].includes(stanceId)
    ? `guided-${stanceId}` : stanceId)
  const buildVocabItems = list => (list || []).filter(v => v?.term)
    .map(v => ({
      term: v.term,
      ipa: String(v.ipa_br || v.ipa || '').replace(/^\/|\/$/g, ''),
      pos: v.pos || '', vi: v.vi || '', usageKind: v.usage_kind || '',
      exampleEn: v.example_en || '', exampleVi: v.example_vi || '',
      nearSynonym: buildNearSynonym(v, v.example_en || ''),
    }))
  const vocabItems = buildVocabItems(prompt.tab2_vocabulary)
  // Round 41 (F): prompts[].guided (de1-2026) mang Tab 1/Tab 2 riêng
  // cho lập trường guided-positive/guided-negative; trước đây
  // normalize bỏ qua nên guided hiện paraphrase/vocab của đề thường.
  const guidedVocabItems = buildVocabItems(
    prompt.guided?.tab2_vocabulary)
  yield
  const cardPatch = prompt.topic_card_patch || prompt.topic_pair_patch || prompt.topic_pair_correction
  // Câu thử thay cho cụm chủ đề phải thử vào câu ví dụ chứa cụm đó
  // (tab 2 thường có cùng term), không chỉ vào câu đề: term không
  // xuất hiện nguyên văn trong đề sẽ bị hạ xuống "không thay trực
  // tiếp" dù điều kiện/dữ liệu khai thay được — mâu thuẫn hiển thị.
  const topicExample = (prompt.tab2_vocabulary || [])
    .find(v => v?.term === cardPatch?.term && v?.example_en)?.example_en
    || prompt.question || ''
  out.topics[topicKey] = {
    ...(out.topics[topicKey] || {}),
    taskNoteVi: prompt.task_type || '',
    vocab: vocabItems,
    ...(cardPatch?.term ? {
      topicVocab: {
        term: cardPatch.term,
        ipa: String(cardPatch.ipa_br || cardPatch.ipa || '').replace(/^\/|\/$/g, ''),
        pos: cardPatch.pos || '', vi: cardPatch.vi || '',
        nearSynonym: buildNearSynonym(cardPatch, topicExample, {
          ipa: String(cardPatch.near_synonym_ipa_br || '').replace(/^\/|\/$/g, ''),
        }),
      },
    } : {}),
  }
  const buildParaphrase = para => ({
    alternatives: (para?.paraphrases || []).filter(a => a?.en)
      .map(a => ({ en: a.en, vi: a.vi || '', noteVi: a.note || '' })),
    analysisVi: (Array.isArray(para?.analysis) ? para.analysis : [])
      .map(line => String(line || '').trim()).filter(Boolean),
    pitfallsVi: (Array.isArray(para?.pitfalls) ? para.pitfalls : [])
      .map(line => String(line || '').trim()).filter(Boolean),
  })
  const paraphrase = buildParaphrase(prompt.tab1_paraphrase)
  const guidedParaphrase = prompt.guided?.tab1_paraphrase
    ? buildParaphrase(prompt.guided.tab1_paraphrase) : null
  const isGuidedStance41 = stanceId =>
    /^guided-(positive|negative)$/.test(mapStance(stanceId))
  const ensureStance = stanceId => {
    const key = `${topicKey}/${mapStance(stanceId)}`
    if (!out.stances[key]) out.stances[key] = { argumentChain: [], paraphrase }
    return out.stances[key]
  }
  // Ngữ cảnh cùng lập trường cho deriveRelationToPrev: intro2, đầu
  // thân 1 + quan hệ đã suy của nó (nhượng bộ/lý do), đầu thân 2 và
  // câu ngay trước trong cùng đoạn/nhánh (b2s1: đầu thân 1; b1s1:
  // intro2). Thiếu ngữ cảnh thì derivation tự rơi về mặc định cấu trúc.
  const stanceContext = (rawStanceId, section, route, slotId) => {
    const slots = prompt.stances?.[rawStanceId]?.slots || []
    const intro2En = slots.find(x => x?.slot === 'intro2')?.en || ''
    const headOf = sec => {
      const id = sec === 'body1' ? 'b1s1' : 'b2s1'
      return slots.find(x => x?.slot === id && (x.route || '*') === route)
        || slots.find(x => x?.slot === id
          && ['primary', 'sample', '*'].includes(x.route || '*'))
        || slots.find(x => x?.slot === id)
    }
    const b1 = headOf('body1'), b2 = headOf('body2')
    const body1Relation = b1 ? deriveRelationToPrev({
      section: 'body1', slot: 'b1s1', title: b1.title || '', en: b1.en,
      fn: 'topic_sentence', stanceId: rawStanceId,
      taskType: prompt.task_type, intro2En,
      body2HeadEn: b2?.en || '', prevEn: intro2En,
    }) : undefined
    const sameRoute = slots.filter(x => x?.section === section
      && ((x.route || '*') === route || route === '-'))
    const idx = sameRoute.findIndex(x => x.slot === slotId)
    let prevEn = ''
    if (idx > 0) prevEn = sameRoute[idx - 1].en || ''
    else if (slotId === 'b2s1') prevEn = b1?.en || ''
    else if (slotId === 'b1s1') prevEn = intro2En
    else if (section === 'body2') prevEn = b2?.en || ''
    return {
      intro2En, body2HeadEn: b2?.en || '', body1HeadEn: b1?.en || '',
      body1Relation, prevEn,
    }
  }
  for (const [rawStanceId, stance] of Object.entries(prompt.stances || {})) {
    const stanceId = mapStance(rawStanceId)
    out.stances[`${topicKey}/${stanceId}`] = {
      label: stance.label || '', positionVi: stance.position || '',
      argumentChain: Array.isArray(stance.tab4_argument_chain) ? stance.tab4_argument_chain : [],
      paraphrase: isGuidedStance41(rawStanceId) && guidedParaphrase
        ? guidedParaphrase : paraphrase,
      ...(isGuidedStance41(rawStanceId) && guidedVocabItems.length
        ? { vocab: guidedVocabItems } : {}),
    }
    const tab3 = new Map((stance.tab3_sentence_structure || []).map(x => [x.slot, x]))
    for (const slot of stance.slots || []) {
      if (!slot?.slot || !slot?.en || !slot?.section) continue
      const route = (slot.section === 'body1' || slot.section === 'body2') ? (slot.route || '*') : '-'
      const key = `${topicKey}/${stanceId}/${slot.section}/${route}/${slot.slot}`
      const structure = tab3.get(slot.slot)
      const ctx = stanceContext(rawStanceId, slot.section, route, slot.slot)
      const { fn, title: derivedTitle } = derivedFunctionTitle(
        slot.section, slot.title || '', slot.en, structure?.function,
        rawStanceId, ctx.prevEn)
      const vocab = []
      for (const item of (isGuidedStance41(rawStanceId)
          && guidedVocabItems.length ? guidedVocabItems : vocabItems)) {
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
        ...(fn ? { function: fn, relationToPrev: deriveRelationToPrev({
          section: slot.section, slot: slot.slot, title: derivedTitle,
          en: slot.en, fn, stanceId: rawStanceId, taskType: prompt.task_type,
          ...ctx,
        }) } : {}),
        mark: slot.mark || '', title: derivedTitle,
        corrected: {
          en: slot.en, vi: slot.vi || '', idea: slot.idea || '',
          words: Array.isArray(slot.words) ? slot.words : [],
          ...(derivedTitle ? { title: derivedTitle } : {}),
          ...(slot.mark ? { mark: slot.mark } : {}),
        },
        ...(structure?.formula
          ? { frame: makeFrame(structure.formula, slot.en) } : {}),
        ...('cloze' in (structure || {}) ? { cloze: structure.cloze } : {}),
        ...(structure?.clozeReasonVi ? { clozeReasonVi: structure.clozeReasonVi } : {}),
        ...('assembly' in (structure || {}) ? { assembly: structure.assembly } : {}),
        ...(structure?.assemblyReasonVi ? { assemblyReasonVi: structure.assemblyReasonVi } : {}),
        ...(vocab.length ? { vocab } : {}),
      }
      yield
    }
  }
  // Stance-level slot_patches (batch D/E/F): cùng cách chuyển như top-level.
  for (const [rawStanceId, stance] of Object.entries(prompt.stances || {})) {
    for (const patch of stance.slot_patches || []) {
      const data = patch.fields || patch
      if (!data.en || !patch.section || !patch.slot) continue
      const key = `${topicKey}/${mapStance(rawStanceId)}/${patch.section}/${patch.route || '-'}/${patch.slot}`
      const ctx = stanceContext(rawStanceId, patch.section,
        patch.route || '*', patch.slot)
      const { fn, title: derivedTitle } = derivedFunctionTitle(
        patch.section, data.title || '', data.en, undefined,
        rawStanceId, ctx.prevEn)
      out.records[key] = {
        ...(out.records[key] || {}),
        ...(fn ? { function: fn, relationToPrev: deriveRelationToPrev({
          section: patch.section, slot: patch.slot, title: derivedTitle,
          en: data.en, fn, stanceId: rawStanceId, taskType: prompt.task_type,
          ...ctx,
        }) } : {}),
        ...(derivedTitle ? { title: derivedTitle } : {}),
        corrected: { en: data.en, vi: data.vi || '', idea: data.idea || '',
          words: Array.isArray(data.words) ? data.words : [],
          ...(derivedTitle ? { title: derivedTitle } : {}) },
        ...(data.structure ? { frame: makeFrame(data.structure, data.en) } : {}),
      }
      yield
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
      const ctx = stanceContext(target.stance, target.section,
        target.route || '*', target.slot)
      const { fn, title: derivedTitle } = derivedFunctionTitle(
        target.section, data.title || '', data.en, data.tab3?.function,
        target.stance, ctx.prevEn)
      const vocab = []
      for (const item of vocabItems) {
        if (LINKER_LEXICON.includes(item.term.trim().toLowerCase())) continue
        const hit = findCueOccurrences(data.en, item.term)[0]
        if (hit) vocab.push({ span: hit, lemma: item.term, ipa: item.ipa, pos: item.pos, vi: item.vi, nearSynonym: item.nearSynonym })
      }
      out.records[key] = {
        ...(out.records[key] || {}),
        ...(fn ? { function: fn, relationToPrev: deriveRelationToPrev({
          section: target.section, slot: target.slot, title: derivedTitle,
          en: data.en, fn, stanceId: target.stance, taskType: prompt.task_type,
          ...ctx,
        }) } : {}),
        mark: patch.mark || data.mark || '',
        ...(derivedTitle ? { title: derivedTitle } : {}),
        corrected: {
          en: data.en, vi: data.vi || '', idea: data.idea || '',
          words: Array.isArray(data.words) ? data.words : [],
          ...(derivedTitle ? { title: derivedTitle } : {}),
        },
        ...((data.tab3?.formula || data.structure)
          ? { frame: makeFrame(data.tab3?.formula || data.structure, data.en) } : {}),
        ...('cloze' in (data.tab3 || {}) ? { cloze: data.tab3.cloze } : {}),
        ...('assembly' in (data.tab3 || {}) ? { assembly: data.tab3.assembly } : {}),
        ...(vocab.length ? { vocab } : {}),
      }
      yield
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
      // Chain không ghi đè quan hệ cấu trúc của intro2/đầu thân bài
      // (stance-forecast / nhượng bộ phía đối lập / cân trọng lượng).
      const structural = slot === 'intro2' || slot === 'b1s1' || slot === 'b2s1'
      if (RELATIONS.has(step.relation)
          && !(step.relation === 'weighing' && record.corrected?.en
            && weighingFallback(record.corrected.en))
          // Cụ thể hóa sau câu hai mặt ("On the positive side" sau
          // mixed-effects head) là suy diễn theo ngữ cảnh câu trước;
          // chain ghi contrast chung chung không ghi đè nó.
          && !(record.relationToPrev === 'specification'
            && step.relation === 'contrast')
          // Quan hệ suy từ bằng chứng trong câu (minh họa chen
          // giữa, giới hạn/cân trọng lượng có however chen giữa)
          // không bị chain ghi đè thành lý do/tương phản chung.
          && !(record.relationToPrev === 'example'
            && step.relation !== 'example')
          // Round 32: khẳng định chung đã hạ xuống cụ thể hóa thì
          // chain ghi example không ghi đè lại thành minh họa.
          && !(record.relationToPrev === 'specification'
            && step.relation === 'example')
          && !(record.relationToPrev === 'limitation'
            && step.relation === 'contrast')
          && !(record.relationToPrev === 'weighing'
            && step.relation === 'contrast')
          && !(structural && record.relationToPrev
            && record.relationToPrev !== 'sequence')) {
        record.relationToPrev = step.relation
      }
      else if (step.relation) record.relationNoteVi = step.note_vi || step.relation
      if (step.note_vi && !record.relationNoteVi) record.relationNoteVi = step.note_vi
      if (step.linker_or_reference && record.corrected?.en) {
        const hit = findCueOccurrences(record.corrected.en, step.linker_or_reference)[0]
        if (hit) record.linker = { span: hit, kind: 'linker', vi: '' }
      } else if (step.linker_or_reference === null && !('linker' in record)) {
        // Chain ghi không có từ nối nhưng câu có for example/for
        // instance chen giữa: từ nối minh họa thật thắng ghi null.
        const medial = record.corrected?.en
          && (hasMedialExampleLinker(record.corrected.en)
            || /\b(nevertheless|however|nonetheless)\b/i
              .test(record.corrected.en))
          ? detectLinker(record.corrected.en) : null
        record.linker = medial
          ? { span: medial, kind: 'linker', vi: '' } : null
      }
    }
  }
  return true
}
// Gợi ý cloze khai sai loại từ so với vị trí thật trong câu mẫu thì
// sửa tại renderer: động từ nguyên mẫu lấy tân ngữ có mạo từ không
// phải tính từ ("and narrow the results"), và cụm V-ing làm chủ ngữ
// không phải danh từ bổ nghĩa ("Learning local customs … can prevent…"
// khác "Teaching time is limited" là cụm danh từ).
// Chỗ trống đứng ngay sau "to" mà gợi ý gốc chỉ ghi "Động từ kết hợp
// với…" / "Động từ chính đi với mệnh đề that…" thì loại thật là động
// từ nguyên mẫu sau "to" ("need to show that...", "opportunities to
// practise..."), không phải động từ chính của câu. Ngoại lệ "to" giới
// từ: complement là NP/V-ing ("give priority/weight to V-ing",
// "devoted to recognising", "respond to needs", "point to instead
// of...") — gợi ý V-ing/danh từ của chúng đúng và giữ nguyên; hai ca
// đồng hình bị khai thành động từ là "contribute ... to research
// teams" (research là danh từ bổ nghĩa cho teams) và "limited to
// repeat offending" (repeat là tính từ bổ nghĩa cho offending, chủ
// ngữ penalty không thể "repeat" được) thì sửa thành gợi ý bổ nghĩa.
// Round 37 (D #56): "to" trước động từ nguyên mẫu ("a more
// constructive response to use", "which leads to pursue") là dấu
// hiệu nguyên thể, không phải giới từ cố định đi với danh từ/động
// từ trước nó. Cloze khai target=preposition cho span "to" đó dạy
// sai loại từ nên derivation đổi target sang verb_pattern và ghi
// lại hint nguyên thể thay vì giữ target/hint sai (giữ nguyên bài
// điền, số cloze không đổi). "to" giới từ thật đi với NP/V-ing ("access to
// further education", "alternative to driving", "response to a
// child's performance") không thuộc lớp này: từ sau to phải là
// động từ nguyên mẫu trong lexicon và đứng cuối câu hoặc trước
// tân ngữ/giới từ của chính nó, không phải danh từ bổ nghĩa cho
// đầu cụm theo sau ("access to work or care": work là danh từ).
export function isInfinitiveToCloze(cloze, en = '') {
  if (cloze?.target !== 'preposition') return false
  if (!/^to$/i.test(String(cloze?.span?.text || '').trim())) {
    return false
  }
  const sentence = String(en || cloze?.en || '')
  const span = cloze.span
  if (!sentence || typeof span?.start !== 'number'
      || typeof span?.end !== 'number') return false
  const after = sentence.slice(span.end).trim()
  const next = (after.match(/^[A-Za-z-]+/) || [''])[0].toLowerCase()
  if (!next || !BASE_VERBS.has(next)) return false
  const rest = after.slice(next.length).trim()
  // Nguyên mẫu trần cuối câu ("response to use.", "leads to
  // pursue.") hoặc nguyên mẫu + tân ngữ/giới từ/trạng từ của nó.
  // Danh từ đồng hình động từ làm đầu cụm ("access to work or
  // care", "access to study materials") bị loại bởi or + danh từ
  // song song / danh từ đầu cụm ngay sau.
  if (/^\./.test(rest) || rest === '') return true
  if (/^(or|and)\s+(the|a|an|this|that)?\s*[a-z]+\s*[.!?]?$/i
      .test(rest)) return false
  return /^(the|a|an|this|that|these|those|it|them|him|her|us|me|in|on|at|for|with|from|to|by|into|through|during|without|more|less|better|earlier|later|again|together|apart|forward|back|out|up|down|off|over)\b/i
    .test(rest)
}
export function correctClozeHintVi(cloze, en) {
  const hint = String(cloze?.hintVi || '')
  const span = cloze?.span
  if (!hint || !span || !en) return hint
  // "rather than" giới thiệu lựa chọn BỊ LOẠI TRỪ; lựa chọn được ưu
  // tiên đứng TRƯỚC chỗ trống. Gợi ý dữ liệu ghi ngược ("Cụm chỉ lựa
  // chọn được ưu tiên hơn lựa chọn còn lại") dạy sai hướng của cấu
  // trúc nên derivation ghi đè, kể cả khi hint đã lưu trong dữ liệu.
  if (/^rather than$/i.test(String(span.text || '').trim())
      && !/bị loại trừ|bị loại bỏ|lựa chọn bị/.test(hint)) {
    return 'Cụm giới thiệu lựa chọn bị loại trừ; lựa chọn được ưu tiên đứng trước chỗ trống.'
  }
  const quoted = (hint.match(/“([^”]+)”/) || [])[1] || ''
  // REOPEN8 (confirmation7 D #15/#29, C24): gợi ý sai loại từ/
  // chức năng so với đáp án trong khung, quét toàn corpus theo
  // các mẫu hint derivation vs slot role, đọc tay mọi ứng viên:
  // - Phân từ quá khứ động từ chính bị ghi tính từ bổ nghĩa khi
  //   trợ động từ have/has/had + trạng từ đứng trước chỗ trống
  //   ("have recently [demonstrated] safe driving", "has
  //   previously [caused] discomfort"): trạng từ chen giữa ép
  //   cấu trúc hoàn thành. Tính từ bổ nghĩa thật sau have sở hữu
  //   không trạng từ ("has [disadvantaged] citizens", "have
  //   [limited] time", "have [increasing] agency") giữ nguyên.
  // - Danh từ chủ ngữ đồng hình động từ bị ghi động từ khi liên
  //   từ phối hợp + chỗ trống dạng gốc + động từ hữu hạn ngôi ba
  //   ("warnings are doubted and [help] arrives too late",
  //   "emissions accumulate globally and [delay] increases
  //   future climate damage") hoặc mạo từ + tính từ + chỗ trống
  //   + giới từ ("A lasting [decline] in births can…"). Động từ
  //   phối hợp thật ("can raise … and [improve]…", "lessons
  //   [generate] costs") không có động từ hữu hạn ngay sau chỗ
  //   trống dạng gốc trong mẫu liên từ này.
  // - Phân từ quá khứ bổ nghĩa bị ghi động từ chính ("A parent
  //   [offered] a raise may still leave…", "A flight [added]
  //   solely for sightseeing requires…", "a headline [sent] as
  //   a notification", "passengers on a bus [caught] in the
  //   queue"): chủ ngữ danh từ đứng trước, không trợ động từ,
  //   động từ chính/modal nằm sau tân ngữ hoặc câu kết thúc ở
  //   cụm danh từ + phân từ. Động từ quá khứ hữu hạn có chủ ngữ
  //   + tân ngữ rồi hết mệnh đề ("that specific change
  //   [improved] performance") giữ gợi ý động từ: tân ngữ trần
  //   không mạo từ/giới từ/trạng từ ngay sau chỗ trống.
  {
    const before8 = String(en).slice(0, span.start)
    const after8 = String(en).slice(span.end).trim()
    const spanWord8 = String(span.text || '').toLowerCase()
    const afterWord8 = (after8.match(/^[A-Za-z-]+/) || [''])[0]
      .toLowerCase()
    if (/^(Tính từ|Phân từ quá khứ bổ nghĩa|Động từ quá khứ)/
          .test(hint)
        && /(ed|en)$/.test(spanWord8)
        && /\b(has|have|had)\s+(?:[a-z]+ly|recently|previously|already|just|now|also|often|never|always|ever|recently|previously)\s+$/i
          .test(before8)) {
      return `Phân từ quá khứ trong cấu trúc hoàn thành, đi với “${quoted || afterWord8}” trong câu mẫu.`
    }
    if (/^Động từ/.test(hint)
        && /^[a-z][a-z'-]*$/.test(spanWord8)
        && !/(s|ed|ing)$/.test(spanWord8)
        && /\b(and|but|so|yet)\s+$/i.test(before8)
        && ['arrives', 'remains', 'seems', 'becomes', 'matters',
          'depends', 'exists', 'occurs', 'continues', 'grows',
          'rises', 'falls', 'helps', 'leads', 'causes',
          'creates', 'makes', 'gives', 'takes', 'shows',
          'means', 'allows', 'requires', 'needs', 'provides',
          'supports', 'offers', 'brings', 'keeps', 'comes',
          'goes', 'works', 'happens', 'belongs', 'differs',
          'lasts', 'costs', 'involves', 'includes',
          'represents', 'reflects', 'suggests', 'indicates',
          'reveals', 'proves', 'turns', 'supplies', 'treats',
          'deserves', 'appears', 'arises', 'encourages',
          'enables', 'prevents', 'reduces', 'increases',
          'improves', 'affects', 'influences', 'determines',
          'shapes', 'drives', 'protects', 'promotes',
          'ensures', 'demands', 'expects', 'seeks', 'lacks',
          'wants', 'contains', 'begins', 'ends', 'starts',
          'changes', 'develops', 'expands', 'declines',
          'emerges', 'survives', 'thrives', 'struggles',
          'fails', 'succeeds', 'is', 'are', 'was', 'were']
          .includes(afterWord8)) {
      return `Danh từ làm chủ ngữ, đứng trước động từ “${afterWord8}” trong câu mẫu.`
    }
    if (/^Động từ/.test(hint)
        && /^[a-z][a-z'-]*$/.test(spanWord8)
        && /\b(the|a|an|this|that|these|those)\s+[a-z][a-z'-]*(?:ing|ed|ous|ive|ical|ful|less|able|ible|al|ic|ary|ory|ant|ent)\s+$/i
          .test(before8)
        && PREPOSITION_WORDS.has(afterWord8)
        && /\b(can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
          .test(after8)) {
      return `Danh từ làm chủ ngữ, đi với “${afterWord8}” trong câu mẫu.`
    }
    if (/^Động từ kết hợp với/.test(hint)
        && (/(ed|en)$/.test(spanWord8)
          || ['sent', 'caught', 'taken', 'given', 'shown',
            'written', 'chosen', 'broken', 'hidden', 'built',
            'made', 'left', 'kept', 'brought', 'taught',
            'spent', 'paid', 'held', 'found', 'thought',
            'bought', 'lost', 'met', 'read', 'known', 'seen',
            'grown', 'drawn', 'driven', 'spoken', 'forgotten',
            'beaten'].includes(spanWord8))
        && (['the', 'a', 'an', 'this', 'that', 'these', 'those',
            'as', 'than']
            .includes(afterWord8)
          || PREPOSITION_WORDS.has(afterWord8)
          || /ly$/.test(afterWord8))
        && (/(ed|en)$/.test(spanWord8)
          ? !/\b(is|are|was|were|be|been|being|has|have|had|can|could|should|will|would|may|might|must|do|does|did)\b[^,;:]*$/i
              .test(before8)
          : true)
        && /\b(?:a|an|the|this|that|these|those)\s+[a-z][a-z'-]*\s+$/i
          .test(before8)
        && (!/(ed|en)$/.test(spanWord8)
          || /\b(can|could|should|will|would|may|might|must|is|are|was|were|has|have|requires|needs|means|allows|helps|leads|causes|creates|makes|gives|takes|shows|provides|supports|offers|brings|keeps|comes|goes|works|happens|belongs|differs|lasts|costs|involves|includes|represents|reflects|suggests|indicates|reveals|proves|turns|supplies|treats|deserves|appears|arises|encourages|enables|prevents|reduces|increases|improves|affects|influences|determines|shapes|drives|protects|promotes|ensures|demands|expects|seeks|lacks|wants|contains|begins|ends|starts|changes|develops|expands|declines|emerges|survives|thrives|struggles|fails|succeeds|grows|rises|falls|continues|arrives|remains|seems|becomes|matters|depends|exists|occurs)\b/i
            .test(after8)
          || !/\b(is|are|was|were|be|been|being|has|have|had|can|could|should|will|would|may|might|must|do|does|did)\b/i
            .test(before8))) {
      return `Phân từ bổ nghĩa đi với “${quoted || afterWord8}” trong câu mẫu.`
    }
  }
  // Round 32: danh từ đồng hình động từ bị gợi ý ghi động từ
  // ("which requires trust built through…", de108: trust là tân
  // ngữ của requires, built là phân từ bổ nghĩa; "affect supply
  // chains": supply bổ nghĩa cho chains; "need heat plans";
  // "different testing requirements"; "help arrives": help là
  // chủ ngữ). Vị trí danh từ ép bởi từ trước/sau chỗ trống.
  if (/^Động từ/.test(hint)) {
    const beforeSpan32 = String(en).slice(0, span.start)
    const afterSpan32 = String(en).slice(span.end).trim()
    const prev32 = (beforeSpan32.trim().toLowerCase()
      .match(/[a-z][a-z'-]*$/) || [''])[0]
    const next32 = (afterSpan32.match(/^[A-Za-z-]+/) || [''])[0]
      .toLowerCase()
    const participle32 = ['built', 'based', 'caused', 'created',
      'provided', 'offered', 'given', 'taken', 'made', 'shown',
      'known', 'seen', 'left', 'kept', 'brought', 'taught',
      'chosen', 'written', 'grown', 'drawn', 'driven', 'spoken',
      'broken', 'forgotten', 'hidden', 'beaten', 'spent', 'sent',
      'paid', 'held', 'found', 'thought', 'bought', 'caught',
      'lost', 'met', 'read'].includes(next32)
    if (participle32
        && /\b(requires?|needs?|wants?|demands?|expects?|seeks?|lacks?)\s+$/i
          .test(beforeSpan32)) {
      return `Danh từ làm tân ngữ của “${prev32}”, được bổ nghĩa bởi phân từ “${next32}” trong câu mẫu.`
    }
    if (next32 && /s$/.test(next32) && !/(ss|us|is)$/.test(next32)
        && ['chains', 'plans', 'requirements', 'problems',
          'services', 'systems', 'standards', 'rules', 'costs',
          'benefits', 'needs', 'demands', 'levels', 'rates',
          'prices', 'skills', 'jobs', 'places', 'areas', 'groups',
          'classes', 'courses', 'lessons', 'checks', 'tests']
          .includes(next32)
        && (/\b(affect|affects|need|needs|require|requires|provide|provides|offer|offers|create|creates|support|supports|different|basic|financial|public|private|social|economic|general|special|main|major|core|local|national|global|modern|traditional|physical|mental|personal|professional|academic|scientific|historical|natural|human|international|domestic|central|key|real|true|full|free|open|common|serious|significant|substantial|rapid|steady|regular|daily|annual|recent|current|future|early|late|new|other|same|similar|certain|particular|specific|individual|shared|overall|total|complete)\s+$/i
          .test(beforeSpan32))) {
      return `Danh từ bổ nghĩa đứng trước “${next32}” trong cụm danh từ của câu mẫu.`
    }
    // Round 39 (D): danh từ đồng hình động từ bị gợi ý ghi động từ,
    // hai mẫu ép bởi cấu trúc:
    // - "A shop can source produce from a region…": produce là
    //   danh từ (nông sản) làm tân ngữ của source; vị trí động từ
    //   sau modal đã có source, không liên từ phối hợp thì produce
    //   không thể là động từ thứ hai. Mẫu: modal + (trạng từ) +
    //   động từ nguyên mẫu + chỗ trống + giới từ. Help/make/let/
    //   see/watch… + nguyên thể trần ("can help produce results")
    //   không thuộc lớp này.
    // - "When tax breaks and streamlined regulations lower…":
    //   tax là danh từ bổ nghĩa cho breaks trong cụm danh từ chủ
    //   ngữ của mệnh đề when, không phải động từ tax + tân ngữ
    //   breaks (mệnh đề when chưa có chủ ngữ nào khác). Mẫu: liên
    //   từ phụ thuộc ở đầu mệnh đề + chỗ trống dạng gốc + danh từ
    //   số nhiều + and/or phối hợp chủ ngữ.
    const modalVerb39 = beforeSpan32.match(
      /\b(can|could|should|will|would|may|might|must|shall)\s+(?:(?:\w+ly|now|then|therefore|also|still|just|even|only)\s+)*([a-z][a-z'-]*)\s+$/i)
    if (modalVerb39
        // Từ ngay sau modal (+ trạng từ) là động từ chính kể cả
        // khi ngoài lexicon BASE_VERBS (source); trạng từ/mạo từ/
        // đại từ ở vị trí đó thì chỗ trống mới là động từ chính.
        && !/ly$/i.test(modalVerb39[2])
        && !['help', 'make', 'let', 'see', 'watch', 'feel', 'hear',
          'notice', 'have', 'keep', 'get', 'now', 'then',
          'therefore', 'also', 'still', 'just', 'even', 'only',
          'the', 'a', 'an', 'this', 'that', 'it', 'they', 'we',
          'he', 'she', 'there']
          .includes(modalVerb39[2].toLowerCase())
        && !/(ing|ed|s)$/i.test(span.text || '')
        && ['from', 'for', 'in', 'on', 'at', 'with', 'without',
          'into', 'through', 'during', 'after', 'before', 'by',
          'of'].includes(next32)) {
      return `Danh từ làm tân ngữ của “${modalVerb39[2].toLowerCase()}”, đi với “${next32}” trong câu mẫu.`
    }
    const afterWords39 = afterSpan32.toLowerCase()
      .match(/[a-z][a-z'-]*/g) || []
    if (/(^|[.;]\s*)(when|while|if|although|because|since|as)\s+$/i
          .test(beforeSpan32)
        && !/(ing|ed|s)$/i.test(span.text || '')
        && next32 && /s$/.test(next32) && !/(ss|us|is)$/.test(next32)
        && ['and', 'or'].includes(afterWords39[1] || '')) {
      return `Danh từ bổ nghĩa đứng trước “${next32}” trong cụm danh từ của câu mẫu.`
    }
    if (/^(arrives|arrive|is|are|was|were|remains|remain|seems|seem|becomes|become|matters|matter|depends|depend|exists|exist|occurs|occur|continues|continue|grows|grow|rises|rise|falls|fall)$/
          .test(next32)
        && /(?:^|[,;:]\s*(?:and|but|so|yet)?\s*)$/i
          .test(beforeSpan32.trimEnd() === '' ? '' : beforeSpan32)
        && !/\b(can|could|should|will|would|may|might|must|shall|to)\s+$/i
          .test(beforeSpan32)) {
      return `Danh từ làm chủ ngữ, đứng trước động từ “${next32}” trong câu mẫu.`
    }
  }
  // Round 31: tính từ đứng ngay trước cụm danh từ là bổ nghĩa
  // (attributive), không phải vị ngữ sau động từ nối, kể cả khi
  // động từ nối đứng trước cả cụm giới từ chứa nó ("The boundary
  // is between essential household use…", de80 synthesis: essential
  // bổ nghĩa cho household use). Vị ngữ thật đứng sau động từ nối/
  // trạng từ và đi với giới từ/to ("remain essential at…",
  // "are closely connected to…") giữ nguyên gợi ý.
  if (/^Tính từ vị ngữ/.test(hint) && quoted) {
    const afterSpan = String(en).slice(span.end).trim()
    const afterFirst = (afterSpan.match(/^[A-Za-z-]+/) || [''])[0]
      .toLowerCase()
    const beforeSpan = String(en).slice(0, span.start)
    const prevWord = (beforeSpan.trim().toLowerCase()
      .match(/[a-z][a-z'-]*$/) || [''])[0]
    if (afterFirst
        && quoted.toLowerCase().startsWith(afterFirst)
        && !PREPOSITION_WORDS.has(afterFirst)
        && !AUXILIARY_WORDS.has(afterFirst)
        && !['and', 'or', 'but', 'than', 'that', 'which', 'who',
          'when', 'while', 'because', 'if', 'to', 'enough']
          .includes(afterFirst)
        && !['is', 'are', 'was', 'were', 'be', 'been', 'being',
          'remain', 'remains', 'become', 'becomes', 'seem', 'seems',
          'feel', 'feels', 'look', 'looks', 'sound', 'sounds',
          'more', 'most', 'less', 'least', 'very', 'so', 'too',
          'quite', 'rather', 'increasingly', 'relatively', 'fairly',
          'particularly', 'especially', 'closely', 'directly',
          'strongly', 'clearly'].includes(prevWord)) {
      return `Tính từ bổ nghĩa đứng trước “${quoted}” trong cụm danh từ của câu mẫu.`
    }
  }
  // Round 30: tính từ/phân từ bổ nghĩa cho đầu cụm của compound
  // phối hợp danh từ bổ nghĩa ("a limited research and
  // infrastructure budget may…"): limited bổ nghĩa cho budget,
  // không phải cho research. Gợi ý dữ liệu trích từ bổ nghĩa đầu
  // tiên sau chỗ trống thì derivation thay bằng danh từ đầu cụm
  // đứng sau "X and Y". Chỉ nhận khi X/Y là danh từ bổ nghĩa số ít
  // (không phải hai cụm danh từ phối hợp "failed projects and
  // difficult negotiations", "limited space and funding force…",
  // "existing venues and links…") và sau đầu cụm là động từ/modal/
  // giới từ/phối hợp/dấu câu.
  if (/^(Tính từ đứng trước|Phân từ quá khứ bổ nghĩa cho|Danh từ bổ nghĩa đứng trước)/.test(hint)
      && quoted && !quoted.includes(' ')
      // Mạo từ số ít ngay trước chỗ trống ép đầu cụm số ít ở cuối
      // compound ("a limited research and infrastructure budget");
      // "delayed exposure and greater maturity" không có mạo từ
      // đó là hai cụm danh từ phối hợp, delayed chỉ bổ nghĩa exposure.
      && /\b(a|an|the|this|that)\s+$/i
        .test(String(en).slice(0, span.start))) {
    const compound = String(en).slice(span.end).trim().match(
      /^([A-Za-z][A-Za-z-]*)\s+and\s+([A-Za-z][A-Za-z-]*)\s+([A-Za-z][A-Za-z-]*)\b\s*([A-Za-z][A-Za-z-]*)?/)
    if (compound && compound[1].toLowerCase() === quoted.toLowerCase()) {
      const [, mod1, mod2, head, afterHead] = compound
        .map(w => (w || '').toLowerCase())
      const modifierLike = w => !/s$/.test(w)
        && !KNOWN_ADJECTIVES.has(w) && !MODIFIER_ADJECTIVES.has(w)
        && !MAKE_ADJECTIVES.has(w)
        && !/(ous|ive|ical|ful|less|able|ible|al|ic|ary|ory|ant|ent|ed|ing)$/
          .test(w)
        && !AUXILIARY_WORDS.has(w) && !BASE_VERBS.has(w)
      const headOk = !/s$/.test(head)
        && !AUXILIARY_WORDS.has(head) && !BASE_VERBS.has(head)
        && !KNOWN_ADJECTIVES.has(head)
        && (!afterHead || AUXILIARY_WORDS.has(afterHead)
          || ['can', 'could', 'should', 'will', 'would', 'may',
            'might', 'must', 'and', 'or', 'but', 'that', 'which',
            'who', 'when', 'while', 'because', 'if', 'although']
            .includes(afterHead)
          || PREPOSITION_WORDS.has(afterHead)
          || isFiniteVerb(afterHead))
      if (modifierLike(mod1) && modifierLike(mod2) && headOk) {
        return hint.replace(`“${quoted}”`, `“${head}”`)
          .replace(/^Tính từ đứng trước/,
            /(ed|en)$/i.test(span.text || '')
              ? 'Phân từ quá khứ bổ nghĩa cho'
              : 'Tính từ bổ nghĩa cho')
      }
    }
  }
  const after = String(en).slice(span.end).trim()
  const afterWord = (after.match(/^[A-Za-z-]+/) || [''])[0].toLowerCase()
  const before = String(en).slice(0, span.start)
  const verbHint = /^Động từ (kết hợp với|chính (kết hợp với|đi với mệnh đề that)|nguyên mẫu kết hợp với)/
    .test(hint)
  // "Phân từ bổ nghĩa đi với <tân ngữ>" chỉ đúng cho phân từ bổ nghĩa
  // thật (cụm phân từ sau danh từ: "a technician helping a customer",
  // "waste released into a river", hoặc trạng ngữ phân từ while +
  // V-ing). V-ing là danh động từ khi nó song song trong danh sách
  // gerund (By enforcing…, improving… and investing…; such as
  // choosing…, supporting…; practice in listening, asking…), làm chủ
  // ngữ ("Meeting obligations may…", "shifting from cars … is…") hoặc
  // làm tân ngữ (oppose requiring…); danh từ bổ nghĩa (advertising
  // revenue, building materials), danh từ tân ngữ (strengthen
  // understanding), tính từ vị ngữ (are closely connected) và động từ
  // quá khứ hữu hạn (ideas moved across…) cũng không phải phân từ bổ
  // nghĩa. Các trường hợp còn lại giữ nguyên gợi ý phân từ.
  if (/^Phân từ bổ nghĩa/.test(hint)) {
    const word = String(span.text || '').toLowerCase()
    const beforeClause = before.split(/[.;]/).pop()
    const gerundHint = context =>
      `Động từ dạng V-ing (${context}), đi với “${quoted || afterWord}” trong câu mẫu.`
    if ((word === 'advertising' && afterWord === 'revenue')
        || (word === 'building' && afterWord === 'materials')) {
      return `Danh từ bổ nghĩa đứng trước “${afterWord}” trong cụm danh từ của câu mẫu.`
    }
    if (word === 'understanding'
        && /\b(strengthen|strengthens|improve|improves|deepen|build|builds)\s+$/i
          .test(before)) {
      return `Danh từ làm tân ngữ, đi với “${quoted || afterWord}” trong câu mẫu.`
    }
    if (/(ed|en)$/.test(word)
        && /\b(is|are|was|were|be|been)\s+(?:[a-z]+ly\s+)?$/i.test(before)) {
      return `Tính từ vị ngữ, đi với “${quoted || afterWord}” trong câu mẫu.`
    }
    if (/(ed|en)$/.test(word) && afterWord
        && PREPOSITION_WORDS.has(afterWord)
        && !/\b(is|are|was|were|be|been|has|have|had)\b[^,;:]*$/i.test(before)
        && /[a-z]s\s+$/i.test(before)) {
      return `Động từ quá khứ, đi với “${quoted || afterWord}” trong câu mẫu.`
    }
    if (/ing$/.test(word)) {
      if (/^\s*by\s+[a-z-]+ing\b/i.test(beforeClause)
          && /(?:,|\band)\s*$/i.test(before)) {
        return gerundHint('danh động từ song song trong cấu trúc “by + V-ing”')
      }
      if (/\bsuch as\b[^.;]*\b[a-z-]+ing\b[^.;]*(?:,|\band)\s*$/i
            .test(beforeClause)
          || /\b(?:practice|practise) in\s+[a-z-]+ing\b[^.;]*(?:,|\band)\s*$/i
            .test(beforeClause)) {
        return gerundHint('danh động từ song song với các cụm V-ing trước đó')
      }
      if (/\b(oppose|opposes|opposed|require|requires|involve|involves|avoid|avoids)\s+$/i
            .test(before)
          || (/\brequires?\b[^.;]*\b[a-z-]+ing\s+or\s*$/i.test(beforeClause))) {
        return gerundHint('danh động từ làm tân ngữ')
      }
      if (span.start === 0
          || (/,\s*$/.test(before)
            && /^\s*(?:but\s+|and\s+)?(during|where|when|although|while|because|if|after|before|in|at|for)\b/i
              .test(beforeClause)
            && !/\b(?!during\b)[a-z-]+ing\b[^,]*,\s*$/i
              .test(beforeClause))
          || /,\s*but\s+(where|when|although|while|because|if)\b[^,]*,\s*$/i
            .test(before)) {
        return gerundHint('danh động từ làm chủ ngữ')
      }
    }
    return hint
  }
  // Áp sau các sửa loại từ bên dưới: "to demonstrate that capability"
  // phải qua sửa that-chỉ-định trước, rồi mới thành nguyên mẫu sau
  // "to" kết hợp với cụm danh từ, không thành "đi với mệnh đề that".
  const applyToInfinitive = text => {
    if (!/\bto\s+$/i.test(before)
        || !/^[A-Za-z-]+$/.test(span.text || '')
        || /(ing|ed)$/i.test(span.text || '')) return text
    return text
      .replace(/^Động từ kết hợp với/,
        'Động từ nguyên mẫu sau “to”, kết hợp với')
      .replace(/^Động từ chính kết hợp với/,
        'Động từ nguyên mẫu sau “to”, kết hợp với')
      .replace(/^Động từ chính đi với mệnh đề that/,
        'Động từ nguyên mẫu sau “to”, đi với mệnh đề that')
      .replace(/^Động từ nguyên mẫu kết hợp với/,
        'Động từ nguyên mẫu sau “to”, kết hợp với')
  }
  if (verbHint && /\bto\s+$/i.test(before)) {
    const beforeWords = complementTokens(before)
    const prevWord = beforeWords[beforeWords.length - 2] || ''
    const contributeTo = /\bcontribut\w*\s+(?:(?:more|less|most)\s+)?\w+ly\s+to\s+$/i
      .test(before)
    const prepositionalTo = contributeTo || prevWord === 'priority'
      || PREPOSITIONAL_TO_ANCHORS.has(prevWord)
    if (prepositionalTo) {
      if (contributeTo && /s$/.test(afterWord)) {
        return `Danh từ bổ nghĩa đứng trước “${afterWord}” trong cụm danh từ của câu mẫu.`
      }
      if (['limited', 'restricted', 'confined'].includes(prevWord)
          && /ing$/.test(afterWord)) {
        return `Tính từ đứng trước “${afterWord}” trong cụm danh từ của câu mẫu.`
      }
      // "to" giới từ mà chưa rõ loại complement: giữ gợi ý gốc để
      // guard bắt, không tự phong thành nguyên mẫu.
      return hint
    }
  }
  // Động từ nguyên thể phối hợp dùng chung modal/to ở vế trước
  // ("can raise … and improve…", "learn to analyse … and
  // distinguish…", "to build roads, maintain hospitals, and
  // provide…"): gợi ý chỉ ghi "Động từ kết hợp với…" không nói dạng
  // nguyên thể không -s/-ing và không có to riêng. Chỉ nhận khi
  // modal/to + động từ đầu tiên nằm trong cùng vế (sau dấu . ; : cuối
  // cùng), chỗ trống đứng sau and/or/dấu phẩy phối hợp, và giữa hai
  // động từ không có mệnh đề lồng (that/who/because…) chen vào —
  // "rules that protect … and limit…" là động từ hữu hạn phối hợp,
  // không phải nguyên thể dùng chung modal/to.
  if ((verbHint || /^Tính từ đứng trước/.test(hint))
      && /^[A-Za-z-]+$/.test(span.text || '')
      && !/(ing|ed)$/i.test(span.text || '')
      && (BASE_VERBS.has(String(span.text || '').toLowerCase())
        || (verbHint && !/s$/i.test(span.text || '')))
      && /(?:\b(?:and|or)|,)\s*$/i.test(before)) {
    const clauseBefore = before.split(/[.;:]/).pop()
    const governMatches = [...clauseBefore.matchAll(
      /\b(can|could|may|might|must|should|will|would|to)\s+(?:also\s+|then\s+|still\s+)?([a-z][a-z'-]*)\b/gi)]
    const govern = governMatches[governMatches.length - 1]
    if (govern && BASE_VERBS.has(govern[2].toLowerCase())) {
      const betweenGovern = clauseBefore.slice(
        govern.index + govern[0].length)
      if (!/\b(that|who|which|whose|because|while|when|although|if|where|since|unless)\b/i
          .test(betweenGovern)
          && (complementTokens(betweenGovern).length >= 1
            || /^\s*(?:and|or|,)\s*$/i.test(betweenGovern))) {
        // Động từ tri giác/sai khiến + tân ngữ + nguyên thể không
        // to ("may watch a parent acknowledge … and apologise"):
        // động từ phối hợp dùng chung cấu trúc watch + tân ngữ, không
        // dùng chung modal may. Chỉ nhận khi giữa động từ tri giác
        // và chỗ trống có tân ngữ rồi một nguyên thể trần đầu tiên;
        // "can make access fairer and expand" (make + tân ngữ +
        // tính từ) và "may feel discouraged and develop" vẫn dùng
        // chung modal như cũ.
        const governVerb = govern[2].toLowerCase()
        const betweenWords = complementTokens(betweenGovern)
        const firstBare = betweenWords.findIndex((w, i) => i >= 1
          && BASE_VERBS.has(w))
        const perceptionBare = ['watch', 'see', 'hear', 'feel',
          'notice', 'observe', 'spot', 'witness', 'make', 'let', 'have']
          .includes(governVerb) && firstBare >= 1
        const shared = perceptionBare
          ? `“${governVerb} + tân ngữ + động từ nguyên thể không to” ở vế trước`
          : governVerb === 'help'
            ? '“help + tân ngữ” ở vế trước'
            : govern[1].toLowerCase() === 'to'
              ? '“to” ở vế trước' : `“${govern[1].toLowerCase()}” ở vế trước`
        if (/mệnh đề that/.test(hint)) {
          return `Động từ nguyên thể phối hợp (dùng chung ${shared}), đi với mệnh đề that ngay sau chỗ trống.`
        }
        return `Động từ nguyên thể phối hợp (dùng chung ${shared}), kết hợp với “${quoted || afterWord}” trong câu mẫu.`
      }
    }
  }
  // demonstrate/show + that + cụm danh từ: "that" là từ chỉ định bổ
  // nghĩa cho danh từ tân ngữ ("demonstrate that capability"), không
  // phải mệnh đề that. Chỉ sửa khi động từ thuộc nhóm lấy tân ngữ danh
  // từ được, đoạn that + NP không chứa động từ hữu hạn của mệnh đề
  // ("show that buyers copied..." giữ nguyên), và dấu phẩy sau NP không
  // mở danh sách chủ ngữ của mệnh đề ("argue that money, appearance
  // and background can..." không thuộc nhóm động từ này).
  if (/mệnh đề that/.test(hint) && afterWord === 'that'
      && /^(demonstrate|demonstrates|demonstrated|demonstrating|show|shows|showed|shown|showing|prove|proves|proved|proven|reveal|reveals|revealed|confirm|confirms|confirmed|indicate|indicates|indicated|display|displays|displayed|illustrate|illustrates|illustrated|highlight|highlights|highlighted)$/i
        .test(span.text || '')) {
    const segment = after.split(/[,;:]/)[0]
    const words = complementTokens(segment)
    const finite = words.slice(2).some(w => AUXILIARY_WORDS.has(w)
      || w === 'cannot' || isFiniteVerb(w)
      || (/ed$/.test(w) && w.length > 4)
      || ['took', 'went', 'came', 'gave', 'made', 'found', 'left', 'kept',
        'brought', 'thought', 'paid', 'sent', 'built', 'spent', 'lost',
        'won', 'met', 'ran', 'stood', 'became', 'began', 'chose', 'drove',
        'fell', 'felt', 'grew', 'held', 'knew', 'led', 'meant', 'rose',
        'saw', 'spoke', 'taught', 'told', 'understood', 'wore', 'wrote']
        .includes(w))
    const afterComma = after.slice(segment.length + 1).trim()
    const listSubject = after[segment.length] === ','
      && !/^(so|but|and|which|where|when|while)\b/i.test(afterComma)
    if (words.length >= 2 && words.length <= 6 && !finite && !listSubject
        && !SUBJECT_PRONOUNS.has(words[1])
        && !DETERMINER_WORDS.has(words[1])) {
      const npWords = PREPOSITION_WORDS.has(words[2])
        ? words.slice(0, 2) : words.slice(0, 3)
      const np = npWords.join(' ')
      return applyToInfinitive(hint.replace(/đi với mệnh đề that[^.]*\.?$/,
        `kết hợp với “${np}” trong câu mẫu.`))
    }
  }
  const spanWord = String(span.text || '').toLowerCase()
  const beforeWordsAll = complementTokens(before)
  const prevWordAll = beforeWordsAll[beforeWordsAll.length - 1] || ''
  // Danh từ chủ ngữ đồng hình động từ sau liên từ phụ thuộc
  // ("schools cut them first when budgets tighten"): gợi ý ghi động
  // từ kết hợp với "tighten" nhưng budgets là chủ ngữ của tighten,
  // không phải động từ lấy tighten làm bổ ngữ.
  if (verbHint && /s$/.test(spanWord)
      && ['when', 'while', 'if', 'although', 'because', 'since', 'as',
        'unless', 'whereas'].includes(prevWordAll)
      && afterWord && (BASE_VERBS.has(afterWord)
        || isFiniteVerb(afterWord)
        || ['tighten', 'rise', 'fall', 'grow', 'shrink', 'expand',
          'contract', 'worsen', 'improve'].includes(afterWord))) {
    return `Danh từ làm chủ ngữ của “${afterWord}” trong mệnh đề phụ của câu mẫu.`
  }
  // Tính từ vị ngữ đồng hình động từ ("benefits can be uncertain
  // and slow to materialise"): slow đứng sau be + tính từ + and và
  // đi với to-infinitive, là tính từ, không phải động từ slow +
  // tân ngữ ("can slow the adoption" giữ gợi ý động từ).
  if (verbHint && afterWord === 'to'
      && ['slow', 'quick', 'ready', 'able', 'unable', 'likely',
        'unlikely', 'reluctant', 'eager', 'willing', 'keen', 'free',
        'certain', 'sure', 'bound', 'due'].includes(spanWord)
      && /\b(is|are|was|were|be|been|seem|seems|remain|remains)\b[^.!?]*\band\s+$/i
        .test(before)) {
    const toPhrase = after.match(/^to\s+[a-z-]+/i)?.[0] || 'to'
    return `Tính từ vị ngữ sau động từ liên kết, đi với “${toPhrase}” trong câu mẫu.`
  }
  // Phân từ làm tính từ trong danh sách tân ngữ ("saves treatment,
  // waiting lists and lost working years"): lost bổ nghĩa cho
  // working years trong cụm danh từ tân ngữ của saves, không phải
  // động từ chính ("has repeatedly lost stock", "they lost ground"
  // có chủ ngữ/trợ động từ ngay trước nên giữ gợi ý động từ).
  if (verbHint && (/(ed|en)$/.test(spanWord)
      || ['lost', 'left', 'kept', 'spent', 'built', 'made', 'taken',
        'given', 'chosen', 'written', 'hidden', 'broken'].includes(spanWord))
      && prevWordAll === 'and'
      && before.includes(',')
      && /\b(save|saves|saved|include|includes|included|cover|covers|covered|involve|involves|involved|represent|represents|represented)\b/i
        .test(before)
      && afterWord && !DETERMINER_WORDS.has(afterWord)
      && !PREPOSITION_WORDS.has(afterWord)) {
    return `Tính từ phân từ đứng trước “${quoted || afterWord}” trong cụm danh từ của câu mẫu.`
  }
  // Động từ nguyên thể phối hợp đồng hình tính từ ("can reduce
  // obesity rates, lower healthcare costs, and improve…"): lower
  // là động từ thứ hai trong cụm động từ phối hợp sau modal, không
  // phải tính từ bổ nghĩa cho healthcare costs ("lower carbon
  // footprints" sau achieve, không có dấu phẩy phối hợp, giữ nguyên).
  if (/^Tính từ đứng trước/.test(hint) && BASE_VERBS.has(spanWord)
      && /,\s*$/.test(before)
      && /\b(can|could|may|might|must|should|will|would)\b[^.!?]*$/i
        .test(before)
      && /,\s*and\s+[a-z]+\b/i.test(after)) {
    return `Động từ nguyên thể trong cụm động từ phối hợp, kết hợp với “${quoted || afterWord}” trong câu mẫu.`
  }
  // Phân từ quá khứ bổ nghĩa cho danh từ ngay sau ("Consistently
  // enforced limits", "protected budgets", "focused support",
  // "limited funds", "guided practice") không phải động từ quá khứ
  // lấy danh từ đó làm tân ngữ. Dấu hiệu bổ nghĩa: đầu câu, sau dấu
  // phẩy/chấm phẩy/hai chấm, sau giới từ/mạo từ/trạng từ/tính từ,
  // hoặc sau động từ lấy cụm danh từ làm tân ngữ (receive/protects/
  // need/support + [phân từ + danh từ]). Động từ quá khứ hữu hạn có
  // chủ ngữ danh từ ngay trước ("that specific change improved
  // performance") giữ gợi ý cũ.
  if (/^(Động từ quá khứ kết hợp với|Tính từ đứng trước)/.test(hint)
      && /(ed|en)$/.test(spanWord) && afterWord
      && !DETERMINER_WORDS.has(afterWord)
      && !PREPOSITION_WORDS.has(afterWord)) {
    const modifierContext = !/\b(has|have|had)\s+(?:\w+ly\s+)?$/i.test(before)
      && (span.start === 0
      || /[,;:.!?]\s*$/.test(before)
      || PREPOSITION_WORDS.has(prevWordAll) || prevWordAll === 'alongside'
      || DETERMINER_WORDS.has(prevWordAll)
      || ADVERB_WORDS.has(prevWordAll) || /ly$/.test(prevWordAll)
      || KNOWN_ADJECTIVES.has(prevWordAll)
      || ['and', 'or', 'but', 'when', 'while', 'same', 'actual',
        'short', 'trusted'].includes(prevWordAll)
      || ['receive', 'receives', 'protect', 'protects', 'need',
        'needs', 'support', 'supports', 'offer', 'offers', 'provide',
        'provides', 'require', 'requires', 'include', 'includes',
        'reducing', 'keeping', 'making', 'avoiding', 'preventing']
        .includes(prevWordAll))
    if (modifierContext) {
      return `Phân từ quá khứ bổ nghĩa cho “${quoted || afterWord}” trong cụm danh từ của câu mẫu.`
    }
  }
  // Động từ quá khứ đồng hình tính từ phân từ ("that specific
  // change improved performance"): improved là động từ chính của
  // chủ ngữ change, không phải tính từ bổ nghĩa cho performance.
  // Tính từ phân từ thật đứng sau mạo từ/giới từ/trợ động từ
  // ("the improved performance", "has improved…") giữ gợi ý cũ.
  if (/^Tính từ đứng trước/.test(hint) && /(ed|en)$/.test(spanWord)
      && prevWordAll && !DETERMINER_WORDS.has(prevWordAll)
      && !PREPOSITION_WORDS.has(prevWordAll)
      && !AUXILIARY_WORDS.has(prevWordAll)
      && !ADVERB_WORDS.has(prevWordAll) && !/ly$/.test(prevWordAll)
      && !['and', 'or', 'but', 'more', 'most', 'very', 'so', 'too']
        .includes(prevWordAll)
      && !/\b(is|are|was|were|can|could|may|might|must|should|will|would|has|have|had)\b[^,;:]*$/i
        .test(before)
      && afterWord && !PREPOSITION_WORDS.has(afterWord)) {
    return `Động từ quá khứ kết hợp với “${quoted || afterWord}” trong câu mẫu.`
  }
  if (/^Tính từ đứng trước/.test(hint)
      && ['the', 'a', 'an', 'this', 'that', 'these', 'those']
        .includes(afterWord)) {
    return applyToInfinitive(
      `Động từ nguyên mẫu kết hợp với “${quoted || afterWord}” trong câu mẫu.`)
  }
  if (/^Danh từ bổ nghĩa đứng trước/.test(hint)
      && span.start === 0 && /ing$/i.test(span.text || '')) {
    const restWords = complementTokens(after)
    const modalAt = restWords.findIndex(w => ['can', 'could', 'may',
      'might', 'must', 'should', 'will', 'would', 'is', 'are', 'was',
      'were', 'has', 'have'].includes(w))
    // Cụm V-ing + tân ngữ dài trước modal là chủ ngữ gerund; danh từ
    // ghép một từ + be ("Teaching time is…") giữ nguyên gợi ý cũ.
    if (modalAt >= 3) {
      return `Động từ dạng V-ing làm chủ ngữ, đi với “${quoted}” trong câu mẫu.`
    }
  }
  return applyToInfinitive(hint)
}
// Biến thể cloze chỉ được chấp nhận khi thay vào đúng vị trí span vẫn
// khớp mạo từ a/an ở cả hai biên (và bên trong biến thể): "an increasing
// number" không nhận "growing" (thành "an growing"), "an essential
// source" không nhận "vital/crucial". Xét âm đầu, không xét chữ cái:
// a university/usable/one, an hour/honest vẫn đúng. Đáp án gốc trong
// câu mẫu luôn giữ, kể cả khi câu mẫu tự nó lạ.
const AN_SOUND_WORDS = /^(hour|honest|honour|honor|heir|herb)\b/i
const A_SOUND_WORDS = /^(uni|use|usu|uti|eu|one|once|ouija)/i
function articleForWord(word) {
  const w = String(word || '').toLowerCase().replace(/^[^a-z]+/, '')
  if (!w) return null
  if (AN_SOUND_WORDS.test(w)) return 'an'
  if (A_SOUND_WORDS.test(w)) return 'a'
  return /^[aeiou]/.test(w) ? 'an' : 'a'
}
export function clozeVariantArticleOk(cloze, variant, en = '') {
  const text = String(variant || '').trim()
  if (!text) return false
  const words = text.split(/\s+/)
  for (let i = 0; i + 1 < words.length; i++) {
    const art = words[i].toLowerCase().replace(/[^a-z]/g, '')
    if ((art === 'a' || art === 'an')
        && articleForWord(words[i + 1]) !== art) return false
  }
  const sentence = String(en || cloze?.en || '')
  const span = cloze?.span
  if (!sentence || !span || !Number.isInteger(span.start)
      || !Number.isInteger(span.end)) return true
  const beforeWord = (sentence.slice(0, span.start).trimEnd()
    .match(/([A-Za-z]+)$/) || [])[1]?.toLowerCase()
  if ((beforeWord === 'a' || beforeWord === 'an')
      && articleForWord(words[0]) !== beforeWord) return false
  const lastWord = words[words.length - 1].toLowerCase()
    .replace(/[^a-z]/g, '')
  if (lastWord === 'a' || lastWord === 'an') {
    const afterWord = (sentence.slice(span.end).trimStart()
      .match(/^([A-Za-z]+)/) || [])[1]
    if (afterWord && articleForWord(afterWord) !== lastWord) return false
  }
  return true
}
// REOPEN3 C23: biến thể "instead of" thay cho "rather than" chỉ
// đúng khi phần sau span là cụm danh từ/gerund ("instead of
// compulsory taxation/making it…"). Sau span là cụm giới từ
// ("rather than through an abstract obligation"), trạng từ + tính
// từ ("rather than merely possible") hay tính từ đơn lẻ ("rather
// than physical") thì "instead of" sai ngữ pháp — loại biến thể,
// giữ đáp án gốc. Quét toàn corpus: đúng 3 khung sai (de24-2025,
// de33-2025, de128-2026), 201 khung NP/gerund giữ nguyên.
export function clozeVariantFrameOk(cloze, variant, en = '') {
  const text = String(variant || '').trim().toLowerCase()
  const original = String(cloze?.span?.text || '').trim().toLowerCase()
  if (text !== 'instead of' || original === 'instead of') return true
  const sentence = String(en || cloze?.en || '')
  const span = cloze?.span
  if (!sentence || !span || !Number.isInteger(span.end)) return true
  const after = sentence.slice(span.end).trimStart().toLowerCase()
  const words = after.match(/[a-z][a-z'-]*/g) || []
  if (!words.length) return true
  if (['through', 'in', 'on', 'at', 'by', 'with', 'from', 'for']
      .includes(words[0])) return false
  if (['merely', 'simply', 'just'].includes(words[0])
      && !/ing$/.test(words[1] || '')) return false
  // Đuôi tính từ bổ ngữ đơn lẻ sau hệ từ ("concern is
  // psychological rather than physical"): "instead of physical"
  // sai; đuôi danh từ đơn lẻ ("rather than sport/certificates")
  // vẫn thay được nên không loại theo độ dài đuôi.
  const before = sentence.slice(0, span.start).trimEnd().toLowerCase()
  if (words.length === 1 && !/ing$/.test(words[0])
      && /\b(is|are|was|were|seems|seem|becomes|become|remains|remain)\s+[a-z][a-z'-]*$/.test(before)) {
    return false
  }
  return true
}
export function clozeAnswers(cloze, en = '') {
  const raw = Array.isArray(cloze?.answers) && cloze.answers.length
    ? cloze.answers : [cloze?.span?.text]
  const original = cloze?.span?.text
  const kept = raw.filter(answer => answer
    && (normalizeAnswer(answer) === normalizeAnswer(original)
      || (clozeVariantArticleOk(cloze, answer, en)
        && clozeVariantFrameOk(cloze, answer, en))))
  return kept.length ? kept : [original].filter(Boolean)
}
// Lý do trung thực khi câu chưa có bài cloze: chỉ nói chưa có bài đã
// kiểm chứng, không khẳng định câu không có yếu tố che được.
export const CLOZE_NULL_REASON_VI =
  'Chưa có bài điền chỗ trống được kiểm chứng cho câu này.'
// Cache theo identity của raw overlay: index.html truyền cùng một
// object overlay cho mọi lần đổi năm/đề/lập trường/nhánh, mà chuyển
// đổi pilot-prompts (270 đề, makeFrame mọi record) tốn ~0,6–1,2 giây
// mỗi lần — đổi menu phải chờ chừng đó. Raw được coi là bất biến sau
// khi tải; object mới (tải lại dữ liệu) thì chuyển đổi lại. Bản cache
// giữ nguyên convertedFrom nên Tab 2 vẫn hiện cue nguyên văn còn lại
// của overlay chuyển từ fragments pilot.
const normalizeOverlayCache = new WeakMap()
const normalizeOverlayPromises = new WeakMap()
const cacheNormalizedOverlay = (raw, result) => {
  normalizeOverlayCache.set(raw, result)
  // Bản đã normalize được truyền lại ở lần mount sau (index.html giữ
  // object overlay rồi truyền vào mọi lần đổi đề): cache cả
  // result -> result để không quét lại toàn bộ records (cloze hint,
  // derive assembly) cho mỗi lần mount.
  if (result) normalizeOverlayCache.set(result, result)
  return result
}
// Overlay dùng được cho learner phải đủ toàn bộ hợp đồng dữ liệu,
// không chỉ ba bucket không rỗng: overlay bị cắt còn 1/270 đề vẫn
// có topics/stances/records > 0, và nhận nó là "đã tải" khiến mọi
// đề còn lại hiện "chưa có phân tích/CHƯA KIỂM CHỨNG" như dữ liệu
// thật sự thiếu, không banner/thử lại. Số đề kỳ vọng suy từ
// lab-topics.js (270) hoặc counts.prompts trong metadata overlay;
// số record kỳ vọng từ counts.assembly_records khi metadata có,
// không thì hằng hợp đồng dữ liệu hiện tại (check.js assert cùng
// các số này: 630 lập trường / 8294 record). Thiếu bất kỳ ngưỡng
// nào là tải hỏng — banner + thử lại như 404.
export const EXPECTED_OVERLAY_STANCES = 630
export const EXPECTED_OVERLAY_RECORDS = 8294
// Round 35 (F): bucket đủ số lượng chưa đủ — overlay bị tước Tab 1
// (paraphrase) hoặc Tab 2 (vocab) vẫn đủ topics/stances/records và
// từng được nhận là đã tải, học viên thấy tab trống như dữ liệu
// thật sự thiếu, không banner/thử lại. Hợp đồng đầy đủ: Tab 1 đủ
// 2 paraphrase/đề (540), Tab 2 đủ 12 mục/đề (3240), cloze/assembly
// records/assembly parts khớp counts metadata (5125/8294/8593),
// chuỗi lập luận Tab 4 đủ 4 bước/lập trường (2520). counts khai
// thấp hơn hợp đồng không hạ ngưỡng (max hai nguồn); counts khai
// cao hơn thì overlay phải đạt số đã khai.
export const EXPECTED_OVERLAY_PARAPHRASES = 540
export const EXPECTED_OVERLAY_VOCAB = 3240
export const EXPECTED_OVERLAY_CLOZE = 5125 // round-41 recount: 10 more cloze honestly nulled on EN rewrite (span removed, 9 re-anchored), net -10 from 5135
export const EXPECTED_OVERLAY_ASSEMBLY_PARTS = 8592 // class-closure recount on synced data: S26 de17 conclusion merged 2 sentences into 1, net -1 from 8593
export const EXPECTED_OVERLAY_CHAIN_STEPS = 2520
// Round 40 (F): assembly movable/precedence và vocab trong
// record cũng là hợp đồng đếm: tước toàn bộ movable (4093 nhóm
// sau recount round-40 sync, base 4095), precedence (21316 cặp,
// base 21392) hoặc vocab của record (7387 mục, base 7402) vẫn
// đủ chunks/records nên từng được nhận là overlay nguyên vẹn,
// học viên mất bài đổi vị trí/ràng buộc thứ tự và mục từ trong
// câu mà không có banner/thử lại. counts khai các trường này
// cao hơn thì overlay phải đạt số đã khai (max hai nguồn).
export const EXPECTED_OVERLAY_MOVABLE_GROUPS = 4885 // REOPEN7 recount exact: reopen6 pin 4887, where-relative strip -17, adjunct splits +10, rather-than derive +5
export const EXPECTED_OVERLAY_PRECEDENCE_PAIRS = 20413 // REOPEN7 recount exact: reopen6 pin 20418, rather-than derive gỡ 5 cặp chạm chunk; precedence counted AFTER derivation; -1 mutation must reject
export const EXPECTED_OVERLAY_RECORD_VOCAB = 7376 // REOPEN integrator recount exact on synced data (de86 EN rewrite net +5 in-sentence vocab occurrences)
// Round 41 (F): dạng final của movable variants cũng là hợp đồng
// đếm — tước toàn bộ variants.*.final vẫn đủ nhóm movable/chunks
// nên từng được nhận là overlay nguyên vẹn, học viên mất dạng cuối
// câu của mọi adjunct. Ngưỡng recount trên dữ liệu đã sync
// round-41 (derivation while-block/once/rather-than + sync).
export const EXPECTED_OVERLAY_FINAL_FORMS = 5078 // REOPEN7 recount exact: reopen6 pin 5090, where strip -17, rather-than +5
// Round 42 (F): dạng initial/medial của movable variants và
// nearSynonym.substitutionTest cũng là hợp đồng đếm như final —
// tước một dạng (hoặc toàn bộ lớp) vẫn đủ nhóm movable/vocab nên
// từng được nhận là overlay nguyên vẹn, học viên mất dạng đầu/
// giữa câu của adjunct hoặc bài kiểm tra thay thế từ gần nghĩa.
// Ngưỡng recount trên base đóng băng 01bf6a0 (integrator recount
// lại sau khi data slices hạ cánh).
export const EXPECTED_OVERLAY_INITIAL_FORMS = 5139 // REOPEN7 recount exact: reopen6 pin 5151, where strip -17, rather-than +5
export const EXPECTED_OVERLAY_MEDIAL_FORMS = 2623 // REOPEN7 recount exact: reopen6 pin 2635, where strip -17, rather-than +5
export const EXPECTED_OVERLAY_SUBSTITUTION_TESTS = 108 // round-42 recount: topic vocab 33 + topicVocab 7 + record vocab 68, guided 0
export const EXPECTED_OVERLAY_GUIDED_STANCES = 2 // 2026/de1 guided-positive + guided-negative
// Class-closure C32: danh sách nội dung học viên (analysis/
// pitfalls/cue words/slot khung/đáp án cloze) cũng là hợp
// đồng đếm — tước một phần (3 dòng analysis còn 1, words còn
// 1 cue, slots bị cắt, variants đáp án bị xoá) từng qua được
// vì chỉ kiểm danh sách không rỗng. Tổng recount trên base
// đóng băng a1362dc; integrator recount sau data slices.
export const EXPECTED_OVERLAY_ANALYSIS_LINES = 1854
export const EXPECTED_OVERLAY_PITFALL_LINES = 1943
export const EXPECTED_OVERLAY_CUE_WORDS = 14607
export const EXPECTED_OVERLAY_FRAME_SLOTS = 23643 // REOPEN integrator recount exact on synced data (de86 structure rewrites net -3 slots)
export const EXPECTED_OVERLAY_CLOZE_ANSWERS = 9421 // REOPEN3 integrator recount exact on synced data, C23: instead-of variant removed from 3 wrong frames (de24/de33-2025, de128-2026)
// REOPEN5 C32: chuẩn hoá khoá uniqueness/đáp án phải nuốt mọi
// trá hình vô hình/format mà mắt học viên không phân biệt được:
// NFKC (gập fullwidth/ligature/superscript về dạng thường) rồi
// NFC (NFD tiếng Việt về composed), bỏ toàn bộ ký tự format
// \p{Cf} (U+00AD soft hyphen, U+180E, U+2060 word joiner,
// U+200B-200D, U+FEFF, bidi controls…), variation selectors
// U+FE00-FE0F (gồm U+FE0F) + supplement U+E0100-E01EF và các
// default-ignorable còn lại, gộp khoảng trắng và bỏ khoảng
// trắng trước dấu câu. Baseline recount trên base 24cf57c:
// 22620 scope uniqueness, dup 0 dưới chuẩn hoá mới (dup 0 cả
// dưới chuẩn hoá cũ) nên không phá dữ liệu hợp lệ hiện tại.
const INVISIBLE_FORMAT48 =
  /[\p{Cf}\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\uFE00-\uFE0F\uFFF0-\uFFF8\u{1BCA0}-\u{1BCA3}\u{1D173}-\u{1D17A}\u{E0000}-\u{E0FFF}]/gu
const normalizeKey48 = value => String(value ?? '')
  .normalize('NFKC').normalize('NFC')
  .replace(INVISIBLE_FORMAT48, '')
  .replace(/\s+/g, ' ')
  .replace(/ ([,.;:!?%…)}\]])/g, '$1')
  .trim().toLowerCase()
// REOPEN5 C32: key-set stance/record là hợp đồng exact, không
// chỉ đủ số lượng — đổi tên một stance/record thật sang khoá
// giả (giữ nguyên 630/8294, tiền tố topic vẫn hợp lệ) từng qua
// được. Runtime không có banks để suy key-set (chỉ lab-topics)
// và nhúng 8294 khoá nguyên văn phình file học viên tải, nên
// ghim digest 4 lane 32-bit của key-set đã sort; check.js suy
// stance key-set từ banks (289 + 339 + 2 guided), kiểm cấu
// trúc record key theo banks/handwriting và đối chiếu cả hai
// digest với pin này, nên pin lệch dữ liệu thật là check đỏ.
// Đổi key-set hợp lệ thì recount + cập nhật pin như mọi pin đếm.
export const EXPECTED_OVERLAY_STANCE_KEY_DIGEST =
  '637c14fa-909e4116-3f470606-509072e6' // 630 stance keys
export const EXPECTED_OVERLAY_RECORD_KEY_DIGEST =
  '8be71f89-1d08fd15-4d21724b-bfb52907' // 8294 record keys
export function overlayKeySetDigest(keys) {
  const text = [...keys].sort().join('\n')
  return [[0x811c9dc5, 0x01000193], [0x9e3779b1, 0x85ebca6b],
    [0x85ebca6b, 0xc2b2ae35], [0x27d4eb2f, 0x165667b1]]
    .map(([seed, mul]) => {
      let hash = seed | 0
      for (let i = 0; i < text.length; i++) {
        hash = Math.imul(hash ^ text.charCodeAt(i), mul)
      }
      return (hash >>> 0).toString(16).padStart(8, '0')
    }).join('-')
}
// REOPEN5 C32: equivalent baseline 0 nhóm trên 8592 part —
// ghim exact 0. Nhóm equivalent giả từng không bị validate id
// và nới precedence trong checkAssemblyOrder (chunk khác text
// hoán đổi vẫn được nhận); dữ liệu hợp lệ hiện tại không dùng
// equivalent nên bất kỳ nhóm nào cũng là tải hỏng/giả mạo.
export const EXPECTED_OVERLAY_EQUIVALENT_GROUPS = 0
export function isUsableOverlay(overlay) {
  if (!overlay || typeof overlay !== 'object') return false
  // Round 36 (F): đủ số lượng vẫn chưa đủ — overlay "rỗng ruột"
  // (vocab {}, paraphrase en có vi trống, chain bước là object/
  // chuỗi rỗng, cloze span/answers hỏng) từng qua được mọi
  // ngưỡng đếm của round 35, rồi render tab trống hoặc
  // "[object Object]" (bước chain object gán vào textContent)
  // như dữ liệu thật, không banner/thử lại. Kiểm nội dung thật
  // từng mục: chuỗi không rỗng đúng kiểu, span cloze khớp câu
  // mẫu và answers không rỗng, chunk assembly có id/text.
  // Rỗng ruột ở bất kỳ mục nào là tải hỏng: đường tải trả null,
  // xoá cache promise và hiện banner + thử lại như 404.
  const nonEmpty = value => typeof value === 'string'
    && value.trim().length > 0
  const stringList = value => Array.isArray(value)
    && value.length > 0 && value.every(nonEmpty)
  // REOPEN4+5 C32: mọi khoá uniqueness qua normalizeKey48
  // (NFKC+NFC, bỏ invisible/format/variation selector, gộp
  // khoảng trắng, bỏ space trước dấu câu, lowercase) — dup trá
  // hình không che được mục bị xoá khỏi ngưỡng đếm.
  const canonical47 = value => Array.isArray(value)
    ? `[${value.map(canonical47).join(',')}]`
    : value && typeof value === 'object'
      ? `{${Object.keys(value).sort().map(key47 =>
          `${JSON.stringify(normalizeKey48(key47))}:`
          + canonical47(value[key47])).join(',')}}`
      : typeof value === 'string'
        ? JSON.stringify(normalizeKey48(value))
        : JSON.stringify(value) ?? 'null'
  // Round 38 (F): trường bị tước/rỗng ruột ở Tab 2/3 và lập
  // trường phải bị reject trung thực (degraded + retry), không
  // render tab trống như dữ liệu thật. near_synonym_conditions
  // bị tước được buildNearSynonym lấp bằng câu mặc định dưới
  // đây; overlay hợp lệ hiện tại có 0 lần xuất hiện câu đó nên
  // câu mặc định là dấu hiệu hollow, không phải nội dung thật.
  const DEFAULT_NEAR_CONSTRAINT38 =
    'Chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.'
  const nearSynonymOk38 = (near, requireIpa = false) => !!near
    && typeof near === 'object' && !Array.isArray(near)
    && nonEmpty(near.term) && nonEmpty(near.constraintVi)
    && near.constraintVi.trim() !== DEFAULT_NEAR_CONSTRAINT38
    && ['substitutable_in_context', 'narrower', 'broader',
      'related_not_substitutable', 'register_variant']
      .includes(near.relation)
    && ['Gần nghĩa', 'Tương phản — không thay thế',
      'Dạng sai cần tránh', 'Trái nghĩa'].includes(near.headLabel)
    && (!requireIpa || nonEmpty(near.ipa))
  const counts = overlay.counts && typeof overlay.counts === 'object'
    ? overlay.counts : {}
  const expectedTopics = Math.max(Object.keys(topics).length,
    Number(counts.prompts) || 0)
  const bucket = name => overlay[name]
    && typeof overlay[name] === 'object'
    && !Array.isArray(overlay[name]) ? overlay[name] : null
  const topicBucket = bucket('topics')
  const stanceBucket = bucket('stances')
  const recordBucket = bucket('records')
  if (!topicBucket || !stanceBucket || !recordBucket) return false
  // REOPEN4 C32: key-set topic suy từ lab-topics.js phải khớp
  // đúng từng khoá (copy nguyên topic sang khoá giả + xoá topic
  // khác giữ nguyên số lượng từng qua được); stance đúng 630,
  // tiền tố topic thuộc key-set, và toàn-object topic/stance
  // không trùng (copy stance đè stance khác bị reject).
  // REOPEN5 C32: stance/record key-set khớp digest pin exact
  // (đổi tên khoá thật sang khoá giả + xoá khoá thật, giữ
  // nguyên số lượng, bị reject ở cả hai bucket).
  const expectedTopicKeys47 = new Set(Object.keys(topics)
    .map(key47 => key47.replace('-', '/')))
  if (expectedTopics !== expectedTopicKeys47.size
      || Object.keys(topicBucket).length
        !== expectedTopicKeys47.size
      || !Object.keys(topicBucket).every(key47 =>
        expectedTopicKeys47.has(key47))
      || Object.keys(stanceBucket).length
        !== EXPECTED_OVERLAY_STANCES
      || !Object.keys(stanceBucket).every(key47 =>
        expectedTopicKeys47.has(
          key47.split('/').slice(0, 2).join('/')))
      || overlayKeySetDigest(Object.keys(stanceBucket))
        !== EXPECTED_OVERLAY_STANCE_KEY_DIGEST
      || overlayKeySetDigest(Object.keys(recordBucket))
        !== EXPECTED_OVERLAY_RECORD_KEY_DIGEST
      || new Set(Object.values(topicBucket)
          .map(canonical47)).size
        !== Object.keys(topicBucket).length
      || new Set(Object.values(stanceBucket)
          .map(canonical47)).size
        !== Object.keys(stanceBucket).length
      || Object.keys(recordBucket).length
        < Math.max(EXPECTED_OVERLAY_RECORDS,
          Number(counts.assembly_records) || 0)) return false
  // Tab 2: mỗi đề đủ 12 mục từ vựng có nội dung thật
  // (term/vi/exampleEn không rỗng), tổng khớp counts.vocab_items.
  let vocabTotal = 0
  for (const topic of Object.values(topicBucket)) {
    // Round 39 (F): task_type của đề (taskNoteVi sau normalize)
    // là nội dung học viên thấy ở Tab 1; bị tước/rỗng là overlay
    // rỗng ruột dù vocab/paraphrase còn đủ số.
    if (!topic || typeof topic !== 'object'
        || !nonEmpty(topic.taskNoteVi)
        || !Array.isArray(topic.vocab) || topic.vocab.length < 12) {
      return false
    }
    // topic_pair_correction (topicVocab): cặp từ của đề + near
    // synonym kèm IPA của nó. pos của cặp này hợp lệ trống trong
    // dữ liệu gốc nên không yêu cầu; các trường còn lại đủ
    // 270/270 ở overlay hiện tại.
    const topicVocab38 = topic.topicVocab
    if (!topicVocab38 || typeof topicVocab38 !== 'object'
        || Array.isArray(topicVocab38)
        || !nonEmpty(topicVocab38.term)
        || !nonEmpty(topicVocab38.ipa)
        || !nonEmpty(topicVocab38.vi)
        || !nearSynonymOk38(topicVocab38.nearSynonym, true)) {
      return false
    }
    // REOPEN3 C32 (F): term trùng trong 12 mục vocab của đề
    // không được che một mục bị xoá khỏi ngưỡng đếm.
    if (new Set(topic.vocab.map(item45 =>
          normalizeKey48(item45?.term))).size
        !== topic.vocab.length) return false
    for (const item of topic.vocab) {
      // Tab 2 từng mục: ipa_br/pos/near_synonym(+conditions)/
      // example_vi/usage_kind bị tước đều là hollow. usageKind
      // chỉ nhận hai giá trị hợp lệ của hợp đồng hiện tại.
      if (!item || typeof item !== 'object'
          || !nonEmpty(item.term) || !nonEmpty(item.ipa)
          || !nonEmpty(item.pos) || !nonEmpty(item.vi)
          || !['in_sentence', 'expansion'].includes(item.usageKind)
          || !nonEmpty(item.exampleEn)
          || !nonEmpty(item.exampleVi)
          || !nearSynonymOk38(item.nearSynonym)) return false
    }
    vocabTotal += topic.vocab.length
  }
  if (vocabTotal < Math.max(EXPECTED_OVERLAY_VOCAB,
      Number(counts.vocab_items) || 0)) return false
  // Tab 1: paraphrase lưu theo lập trường (cùng một bộ 2 bản/đề
  // lặp lại ở mọi lập trường của đề): mỗi lập trường phải có đủ 2,
  // tổng theo đề phân biệt khớp counts.paraphrases. Chuỗi Tab 4:
  // mỗi lập trường đủ 4 bước.
  const paraphraseByTopic = new Map()
  let chainTotal = 0, guidedStanceTotal = 0
  let analysisLineTotal43 = 0, pitfallLineTotal43 = 0
  for (const [key, stance] of Object.entries(stanceBucket)) {
    // Nhãn + vị trí lập trường (label/position) bị tước là tab
    // lập trường rỗng ruột dù paraphrase/chain còn đủ số.
    if (!stance || typeof stance !== 'object'
        || !nonEmpty(stance.label)
        || !nonEmpty(stance.positionVi)) return false
    // Paraphrase: mỗi bản đủ en + vi không rỗng; analysis và
    // pitfalls phải hiện diện với dòng chuỗi không rỗng (thiếu
    // một trong hai là Tab 1 bị tước một nửa).
    const para = stance?.paraphrase
    const alternatives = Array.isArray(para?.alternatives)
      ? para.alternatives : []
    // Round 39 (F): note của từng paraphrase (noteVi sau
    // normalize) là ghi chú học viên thấy ở Tab 1; bị tước/rỗng
    // ở bất kỳ bản nào là tải hỏng trung thực, không render
    // paraphrase thiếu ghi chú như dữ liệu thật.
    // REOPEN3 C32 (F): paraphrase alternative trùng en/vi
    // không được che một bản bị xoá khỏi ngưỡng 2/đề.
    if (new Set(alternatives.map(a45 =>
          normalizeKey48(a45?.en))).size
        !== alternatives.length
        || new Set(alternatives.map(a45 =>
          normalizeKey48(a45?.vi))).size
          !== alternatives.length) return false
    if (alternatives.length < 2
        || !alternatives.every(a => a && typeof a === 'object'
          && nonEmpty(a.en) && nonEmpty(a.vi)
          && nonEmpty(a.noteVi))
        || !stringList(para?.analysisVi)
        || !stringList(para?.pitfallsVi)
        // REOPEN2 C32: dòng analysis/pitfall trùng lặp không
        // được che một dòng bị xoá khỏi ngưỡng đếm (masking
        // mutation -1 + duplicate từng qua được).
        || new Set(para.analysisVi.map(line45 =>
            normalizeKey48(line45))).size
          !== para.analysisVi.length
        || new Set(para.pitfallsVi.map(line45 =>
            normalizeKey48(line45))).size
          !== para.pitfallsVi.length) return false
    // Round 41 (F): lập trường guided phải mang Tab 1/Tab 2 riêng
    // (paraphrase guided + vocab guided đủ 12 mục nội dung thật);
    // tước guided (prompts[].guided) làm guided rơi về paraphrase
    // đề thường và mất vocab riêng — overlay rỗng ruột, reject.
    if (/\/guided-(positive|negative)$/.test(key)) {
      guidedStanceTotal++
      // REOPEN3 C32 (F): term trùng trong vocab guided không
      // được che một mục bị xoá khỏi ngưỡng 12.
      if (Array.isArray(stance.vocab)
          && new Set(stance.vocab.map(item45 =>
            normalizeKey48(item45?.term))).size
            !== stance.vocab.length) return false
      if (!Array.isArray(stance.vocab) || stance.vocab.length < 12
          || !stance.vocab.every(item => item
            && typeof item === 'object'
            && nonEmpty(item.term) && nonEmpty(item.ipa)
            && nonEmpty(item.pos) && nonEmpty(item.vi)
            && ['in_sentence', 'expansion'].includes(item.usageKind)
            && nonEmpty(item.exampleEn) && nonEmpty(item.exampleVi)
            && nearSynonymOk38(item.nearSynonym))) return false
      // Tab 1 guided bị tước thì paraphrase guided rơi về bản đề
      // thường (trùng hệt lập trường anh em): đó là dấu hiệu
      // hollow, không phải paraphrase guided thật. Round 42:
      // anh em của guided-negative là default (de1 không có lập
      // trường negative), của guided-positive là positive —
      // tra '/negative' như trước không bao giờ khớp nên
      // guided-negative trùng default từng qua được.
      const siblingKey42 = key.endsWith('/guided-negative')
        ? key.replace('/guided-negative', '/default')
        : key.replace('/guided-positive', '/positive')
      const sibling41 = stanceBucket[siblingKey42]
      const siblingEns41 = (sibling41?.paraphrase?.alternatives
        || []).map(a => a?.en).join('\n')
      if (siblingEns41
          && alternatives.map(a => a.en).join('\n')
            === siblingEns41) return false
    }
    analysisLineTotal43 += para.analysisVi.length
    pitfallLineTotal43 += para.pitfallsVi.length
    const topicKey = key.split('/').slice(0, 2).join('/')
    paraphraseByTopic.set(topicKey,
      Math.max(paraphraseByTopic.get(topicKey) || 0,
        alternatives.length))
    // Chuỗi Tab 4: mỗi bước là chuỗi không rỗng — bước object
    // render thành "[object Object]", bước rỗng là tab trống.
    const chain = stance?.argumentChain
    // REOPEN3 C32 (F): bước chain trùng không được che một
    // bước bị xoá khỏi ngưỡng 4/stance.
    if (Array.isArray(chain)
        && new Set(chain.map(step45 =>
          normalizeKey48(step45))).size
          !== chain.length) return false
    if (!Array.isArray(chain) || chain.length < 4
        || !chain.every(step43 => nonEmpty(step43)
          && /^(Mở bài|Thân bài 1|Thân bài 2|Kết bài): /
            .test(step43))) return false
    chainTotal += chain.length
  }
  const paraphraseTotal = [...paraphraseByTopic.values()]
    .reduce((sum, n) => sum + n, 0)
  if (paraphraseByTopic.size < expectedTopics
      || paraphraseTotal < Math.max(EXPECTED_OVERLAY_PARAPHRASES,
        Number(counts.paraphrases) || 0)
      || chainTotal < Math.max(EXPECTED_OVERLAY_CHAIN_STEPS,
        Number(counts.argument_chain) || Number(counts.chain) || 0)) {
    return false
  }
  // Tab 3: cloze/assembly khớp counts metadata và có nội dung
  // thật: cloze span nguyên (start/end/text khớp câu mẫu khi
  // biết câu) + answers không rỗng; assembly part có chunks
  // id/text không rỗng. Cloze/assembly rỗng ruột đếm đủ số
  // lượng vẫn là tải hỏng.
  let clozeTotal = 0, assemblyRecords = 0, assemblyParts = 0
  let movableGroupTotal = 0, precedencePairTotal = 0
  let equivalentGroupTotal48 = 0
  let recordVocabTotal = 0, finalFormTotal = 0
  let cueWordTotal43 = 0, frameSlotTotal43 = 0
  let clozeAnswerTotal43 = 0
  let initialFormTotal42 = 0, medialFormTotal42 = 0
  for (const record of Object.values(recordBucket)) {
    if (!record || typeof record !== 'object') return false
    // Round 40 (F): field còn sót sau quét toàn bộ normalized
    // overlay — function/relationToPrev/mark/title của record
    // và corrected.title/mark/words, frame.kind đều hiện cho
    // học viên (tiêu đề/nhãn quan hệ/cue trong câu) và đủ
    // 8294/8294 ở overlay nguyên vẹn; bị tước/rỗng là rỗng
    // ruột. corrected.words phải là danh sách chuỗi không rỗng
    // ở MỌI record (cue Tab 3), không chỉ khi có mặt.
    if (!FUNCTION_LABELS[record.function]
        || record.function === 'unknown'
        || !RELATION_LABELS[record.relationToPrev]
        || !nonEmpty(record.mark)
        || !nonEmpty(record.title)
        || !nonEmpty(record.corrected?.title)
        || !nonEmpty(record.corrected?.mark)
        || !stringList(record.corrected?.words)
        || !['frame', 'outline'].includes(record.frame?.kind)) {
      return false
    }
    // Vocab trong record (7387 mục ở 4401 record sau round-40): mục còn lại
    // phải đủ lemma/pos/vi/ipa/span khớp câu mẫu/near synonym;
    // tước toàn bộ bị ngưỡng đếm ở cuối hàm bắt. Record không
    // có vocab là hợp lệ (3889 record), vocab không phải mảng
    // thì không.
    if (record.vocab !== undefined) {
      if (!Array.isArray(record.vocab)) return false
      for (const item of record.vocab) {
        const span = item?.span
        if (!item || typeof item !== 'object'
            || !nonEmpty(item.lemma) || !nonEmpty(item.pos)
            || !nonEmpty(item.vi) || !nonEmpty(item.ipa)
            || !span || typeof span !== 'object'
            || !Number.isInteger(span.start)
            || !Number.isInteger(span.end)
            || span.start < 0 || span.end <= span.start
            || !nonEmpty(span.text)
            || span.end - span.start !== span.text.length
            || (nonEmpty(record.corrected?.en)
              && record.corrected.en.slice(span.start, span.end)
                !== span.text)
            || !nearSynonymOk38(item.nearSynonym)) return false
      }
      recordVocabTotal += record.vocab.length
    }
    // Tab 3: câu mẫu đã sửa + formula/structure (frame.pattern
    // + frame.slots có nhãn/loại) là nội dung học viên thấy;
    // thiếu một trong hai là record rỗng ruột. Assembly bắt
    // buộc hiện diện và ghép chunk phải khớp đúng các câu của
    // corrected.en (mỗi part khớp một câu, record nhiều câu
    // không yêu cầu part khớp toàn bộ en).
    if (!nonEmpty(record.corrected?.en)
        || !nonEmpty(record.corrected?.vi)
        || !nonEmpty(record.corrected?.idea)
        || !record.frame || typeof record.frame !== 'object'
        || Array.isArray(record.frame)
        || !nonEmpty(record.frame.pattern)
        || !Array.isArray(record.frame.slots)
        || !record.frame.slots.length
        || !record.frame.slots.every(slot => slot
          && typeof slot === 'object'
          && nonEmpty(slot.labelVi) && nonEmpty(slot.type))
        || !record.assembly) return false
    // Class-closure C32: cue phải nguyên văn trong câu mẫu,
    // số slot khớp số ngoặc trong pattern và type thuộc enum
    // — tước/garble một phần không còn qua được.
    if (new Set(record.corrected.words.map(word45 =>
          normalizeKey48(word45))).size
          !== record.corrected.words.length
        || (record.vocab
          && new Set(record.vocab.map(item45 =>
            `${normalizeKey48(item45.lemma)}|${item45.span.start}|`
            + `${item45.span.end}|${normalizeKey48(item45.span.text)}`)).size
            !== record.vocab.length)
        || !record.corrected.words.every(word43 =>
          findCueOccurrences(record.corrected.en, word43).length)
        || record.frame.slots.length
          !== (record.frame.pattern.match(/\[/g) || []).length
        || !record.frame.slots.every(slot43 =>
          SLOT_TYPE_LABELS[slot43.type])
        || [...record.frame.pattern.matchAll(/\[([^\]]+)\]/g)]
          .map(match43 => normalizeKey48(match43[1])).join('\u0001')
          !== record.frame.slots.map(slot43 =>
            normalizeKey48(slot43.labelVi)).join('\u0001')) return false
    cueWordTotal43 += record.corrected.words.length
    frameSlotTotal43 += record.frame.slots.length
    if (!record.cloze && !nonEmpty(record.clozeReasonVi)) {
      return false
    }
    if (record.cloze) {
      const cloze = record.cloze
      const span = cloze?.span
      const en = nonEmpty(record.corrected?.en)
        ? record.corrected.en
        : nonEmpty(cloze?.en) ? cloze.en : ''
      if (!cloze || typeof cloze !== 'object'
          || !span || typeof span !== 'object'
          || !Number.isInteger(span.start)
          || !Number.isInteger(span.end)
          || span.start < 0 || span.end <= span.start
          || !nonEmpty(span.text)
          || span.end - span.start !== span.text.length
          || (en && en.slice(span.start, span.end) !== span.text)
          || !nonEmpty(cloze.hintVi)
          || !['collocation_head', 'linker', 'verb_pattern',
            'preposition'].includes(cloze.target)
          || !stringList(cloze.answers)
          || new Set(cloze.answers.map(answer45 =>
              normalizeAnswer(answer45))).size
            !== cloze.answers.length
          || !cloze.answers.some(answer43 =>
            normalizeAnswer(answer43)
              === normalizeAnswer(span.text))
          || !nonEmpty(cloze.en)) return false
      clozeTotal++
      clozeAnswerTotal43 += cloze.answers.length
    }
    if (record.assembly) {
      const parts = Array.isArray(record.assembly)
        ? record.assembly : [record.assembly]
      if (!parts.length) return false
      for (const part of parts) {
        if (!part || typeof part !== 'object'
            || !Array.isArray(part.chunks) || !part.chunks.length
            || !part.chunks.every(chunk => chunk
              && typeof chunk === 'object'
              && nonEmpty(chunk.id) && nonEmpty(chunk.role)
              && nonEmpty(chunk.text))
            // Round 40 (F): movable/precedence/equivalent phải
            // hiện diện đúng kiểu mảng ở mọi part (part không
            // movable hợp lệ là movable: [], tước hẳn trường
            // thì không), nhóm movable tham chiếu đúng chunk id
            // kèm variant render được, cặp precedence tham
            // chiếu hai chunk id khác nhau có thật.
            || !Array.isArray(part.movable)
            || !Array.isArray(part.precedence)
            || !Array.isArray(part.equivalent)) {
          return false
        }
        const chunkIds40 = new Set(part.chunks.map(c => c.id))
        if (chunkIds40.size !== part.chunks.length) return false
        if (!part.chunks.every(chunk43 =>
          ['verb_phrase', 'subject_np', 'complement',
            'subordinate_clause', 'adverbial', 'main_clause',
            'linker', 'that_clause', 'prepositional_phrase',
            'concession_clause', 'condition_clause',
            'relative_clause'].includes(chunk43.role))) {
          return false
        }
        // REOPEN2 C32: nhóm movable/cặp precedence trùng lặp,
        // id trùng/chồng nhóm và variant key giả (ngoài ids,
        // hoặc form key ngoài initial/final/medial) không được
        // che một mục bị xoá khỏi ngưỡng đếm. Đếm form chỉ theo
        // ids của nhóm, không theo mọi key trong variants.
        if (new Set(part.precedence.map(pair45 =>
              Array.isArray(pair45)
                ? pair45.map(normalizeKey48).join('>') : '')).size
            !== part.precedence.length
            || new Set(part.movable.map(canonical47)).size
              !== part.movable.length
            || new Set(part.movable.flatMap(group45 =>
              group45?.ids || [])).size
              !== part.movable.reduce((sum45, group45) =>
                sum45 + (group45?.ids?.length || 0), 0)) {
          return false
        }
        for (const group of part.movable) {
          if (!group || typeof group !== 'object'
              || Array.isArray(group)
              || !stringList(group.ids)
              || new Set(group.ids).size !== group.ids.length
              || !group.ids.every(id => chunkIds40.has(id))
              || !group.variants
              || typeof group.variants !== 'object'
              || Array.isArray(group.variants)
              || !Object.keys(group.variants).every(id45 =>
                group.ids.includes(id45))
              || !group.ids.every(id => {
                const form = group.variants[id]
                return form && typeof form === 'object'
                  && Object.keys(form).every(key45 =>
                    ['initial', 'final', 'medial'].includes(key45))
                  && (nonEmpty(form.initial) || nonEmpty(form.final)
                    || nonEmpty(form.medial))
              })) return false
        }
        for (const pair of part.precedence) {
          if (!Array.isArray(pair) || pair.length !== 2
              || !chunkIds40.has(pair[0])
              || !chunkIds40.has(pair[1])
              || pair[0] === pair[1]) return false
        }
        // REOPEN3 C32 (F): precedence cycle ([x>y]+[y>x] hoặc
        // vòng dài hơn) là hợp đồng hỏng — không trật tự nào
        // thoả được; baseline 0/8592 part. Mutation xoá một cặp
        // + thêm cặp đảo của cặp khác giữ nguyên pin đếm từng
        // qua được.
        {
          const graph46 = new Map()
          for (const [from46, to46] of part.precedence) {
            if (!graph46.has(from46)) graph46.set(from46, [])
            graph46.get(from46).push(to46)
          }
          const state46 = new Map()
          const visit46 = node46 => {
            state46.set(node46, 1)
            for (const next46 of graph46.get(node46) || []) {
              if (state46.get(next46) === 1) return true
              if (!state46.has(next46) && visit46(next46)) {
                return true
              }
            }
            state46.set(node46, 2)
            return false
          }
          for (const node46 of graph46.keys()) {
            if (!state46.has(node46) && visit46(node46)) {
              return false
            }
          }
        }
        movableGroupTotal += part.movable.length
        // REOPEN5 C32: đếm mọi nhóm equivalent (kể cả nhóm giả
        // id lạ/malformed) để đối chiếu pin exact 0 ở cuối.
        equivalentGroupTotal48 += part.equivalent.length
        precedencePairTotal += part.precedence.length
        for (const group of part.movable) {
          for (const id45 of group.ids) {
            const form = group.variants[id45]
            if (nonEmpty(form?.final)) finalFormTotal++
            if (nonEmpty(form?.initial)) initialFormTotal42++
            if (nonEmpty(form?.medial)) medialFormTotal42++
          }
        }
      }
      if (assemblySentenceParts(record.assembly,
            record.corrected.en).length !== parts.length) {
        return false
      }
      assemblyRecords++
      assemblyParts += parts.length
    }
  }
  // Round 42 (F): đếm substitutionTest trên mọi nearSynonym
  // (topic vocab + topicVocab + guided vocab + record vocab);
  // tước toàn bộ lớp này là overlay rỗng ruột.
  let substitutionTestTotal42 = 0
  const countSub42 = near => {
    if (near && nonEmpty(near.substitutionTest)) {
      substitutionTestTotal42++
    }
  }
  for (const topic of Object.values(topicBucket)) {
    countSub42(topic?.topicVocab?.nearSynonym)
    for (const item of topic?.vocab || []) {
      countSub42(item?.nearSynonym)
    }
  }
  for (const stance of Object.values(stanceBucket)) {
    for (const item of stance?.vocab || []) {
      countSub42(item?.nearSynonym)
    }
  }
  for (const record of Object.values(recordBucket)) {
    for (const item of record?.vocab || []) {
      countSub42(item?.nearSynonym)
    }
  }
  return equivalentGroupTotal48
      === EXPECTED_OVERLAY_EQUIVALENT_GROUPS
    && guidedStanceTotal === EXPECTED_OVERLAY_GUIDED_STANCES
    && clozeTotal >= Math.max(EXPECTED_OVERLAY_CLOZE,
      Number(counts.cloze) || 0)
    && assemblyRecords >= Math.max(EXPECTED_OVERLAY_RECORDS,
      Number(counts.assembly_records) || 0)
    && assemblyParts >= Math.max(EXPECTED_OVERLAY_ASSEMBLY_PARTS,
      Number(counts.assembly_parts) || 0)
    && movableGroupTotal >= Math.max(
      EXPECTED_OVERLAY_MOVABLE_GROUPS,
      Number(counts.movable_groups) || 0)
    && precedencePairTotal >= Math.max(
      EXPECTED_OVERLAY_PRECEDENCE_PAIRS,
      Number(counts.precedence_pairs) || 0)
    && recordVocabTotal >= Math.max(
      EXPECTED_OVERLAY_RECORD_VOCAB,
      Number(counts.record_vocab) || 0)
    && finalFormTotal >= Math.max(
      EXPECTED_OVERLAY_FINAL_FORMS,
      Number(counts.final_forms) || 0)
    && initialFormTotal42 >= Math.max(
      EXPECTED_OVERLAY_INITIAL_FORMS,
      Number(counts.initial_forms) || 0)
    && medialFormTotal42 >= Math.max(
      EXPECTED_OVERLAY_MEDIAL_FORMS,
      Number(counts.medial_forms) || 0)
    && substitutionTestTotal42 >= Math.max(
      EXPECTED_OVERLAY_SUBSTITUTION_TESTS,
      Number(counts.substitution_tests) || 0)
    && analysisLineTotal43 >= Math.max(
      EXPECTED_OVERLAY_ANALYSIS_LINES,
      Number(counts.analysis_lines) || 0)
    && pitfallLineTotal43 >= Math.max(
      EXPECTED_OVERLAY_PITFALL_LINES,
      Number(counts.pitfall_lines) || 0)
    && cueWordTotal43 >= Math.max(
      EXPECTED_OVERLAY_CUE_WORDS,
      Number(counts.cue_words) || 0)
    && frameSlotTotal43 >= Math.max(
      EXPECTED_OVERLAY_FRAME_SLOTS,
      Number(counts.frame_slots) || 0)
    && clozeAnswerTotal43 >= Math.max(
      EXPECTED_OVERLAY_CLOZE_ANSWERS,
      Number(counts.cloze_answers) || 0)
}
// Bank năm dùng được phải chứa đủ mọi đề của năm đó theo
// lab-topics.js, mỗi đề có ít nhất một lập trường. Bank bị cắt
// còn một đề có lập trường không phải bank đã tải: index.html
// loadYear dựa vào fetchJsonWithTimeout (đường này) để báo hỏng
// + thử lại thay vì cache bank một phần cho cả phiên.
export function isUsableYearBank(bank, year) {
  if (!bank || typeof bank !== 'object' || Array.isArray(bank)) {
    return false
  }
  const expectedIds = Object.keys(topics)
    .filter(key => key.startsWith(`${year}-`))
    .map(key => key.slice(String(year).length + 1))
  return expectedIds.length > 0 && expectedIds.every(id => {
    const topic = bank[id]
    return topic && typeof topic === 'object'
      && topic.stances && typeof topic.stances === 'object'
      && !Array.isArray(topic.stances)
      && Object.keys(topic.stances).length > 0
  })
}
export function normalizeOverlay(raw) {
  if (!raw || typeof raw !== 'object') return null
  if (normalizeOverlayCache.has(raw)) return normalizeOverlayCache.get(raw)
  const steps = normalizeOverlaySteps(raw)
  let step = steps.next()
  while (!step.done) step = steps.next()
  return cacheNormalizedOverlay(raw, step.value)
}
// Bản async chia lát theo thời gian: chuyển đổi 270 đề đồng bộ tốn
// ~0,6–1,4 giây (long task chặn menu/cuộn). Generator dùng chung với
// bản sync nhường luồng chính sau mỗi lát ~4ms (scheduler.yield nếu
// có, không thì MessageChannel/setTimeout), nên không lát nào tiến
// gần ngưỡng long-task 200ms; kết quả và cache giống hệt bản sync.
// Nhiều caller cùng raw chia sẻ một promise đang chạy.
// scheduler.yield có ưu tiên cao hơn timer: nhường liên tục bằng nó
// có thể làm timer (kể cả timer của UI) bị đói hàng giây trong lúc
// normalize. Vì vậy cứ ~50ms công việc lại nhường một lần bằng
// setTimeout(0) thật để hàng đợi timer được chạy; các lát còn lại
// vẫn dùng scheduler.yield/MessageChannel như cũ.
const yieldToMain = (forceTimer = false) => {
  if (forceTimer) return new Promise(resolve => setTimeout(resolve, 0))
  if (typeof globalThis.scheduler?.yield === 'function') {
    return globalThis.scheduler.yield()
  }
  if (typeof MessageChannel === 'function') {
    return new Promise(resolve => {
      const channel = new MessageChannel()
      channel.port1.onmessage = () => {
        channel.port1.close?.()
        channel.port2.close?.()
        resolve()
      }
      channel.port2.postMessage(null)
    })
  }
  return new Promise(resolve => setTimeout(resolve, 0))
}
export function normalizeOverlayAsync(raw, { sliceMs = 4 } = {}) {
  if (!raw || typeof raw !== 'object') return Promise.resolve(null)
  if (normalizeOverlayCache.has(raw)) {
    return Promise.resolve(normalizeOverlayCache.get(raw))
  }
  if (!normalizeOverlayPromises.has(raw)) {
    const promise = (async () => {
      const steps = normalizeOverlaySteps(raw)
      let sliceStart = performance.now()
      let lastTimerYield = sliceStart
      let step = steps.next()
      while (!step.done) {
        const now = performance.now()
        if (now - sliceStart >= sliceMs) {
          const forceTimer = now - lastTimerYield >= 50
          await yieldToMain(forceTimer)
          sliceStart = performance.now()
          if (forceTimer) lastTimerYield = sliceStart
        }
        step = steps.next()
      }
      return cacheNormalizedOverlay(raw, step.value)
    })().finally(() => {
      if (normalizeOverlayPromises.get(raw) === promise) {
        normalizeOverlayPromises.delete(raw)
      }
    })
    normalizeOverlayPromises.set(raw, promise)
  }
  return normalizeOverlayPromises.get(raw)
}
function* normalizeOverlaySteps(raw) {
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
      for (const prompt of part.prompts) {
        if (yield* convertPilotPromptSteps(prompt, out)) seen = true
      }
      out.convertedFrom = 'pilot-prompts'
    }
    if (part.generatedFrom) out.generatedFrom = part.generatedFrom
    // Giữ counts metadata để isUsableOverlay đối chiếu số đề/record
    // kỳ vọng: overlay bị cắt còn vài đề nhưng counts vẫn khai 270
    // phải bị nhận diện là tải hỏng, không phải overlay đầy đủ.
    if (part.counts && typeof part.counts === 'object') {
      out.counts = part.counts
    }
    // Overlay đã chuẩn hoá được truyền lại (convertedFrom có sẵn) thì
    // giữ nguyên dấu vết nguồn: Tab 2 dựa vào nó để hiện cue nguyên văn
    // còn lại, mất dấu là mất cue.
    if (part.convertedFrom && !out.convertedFrom) {
      out.convertedFrom = part.convertedFrom
    }
  }
  if (!seen) return null
  // Bucket rỗng toàn bộ ({topics:{},stances:{},records:{}} hoặc
  // {prompts:[]}): không có phân tích nào — trả null để đường tải
  // báo chưa tải được + thử lại, không nhận là đã tải.
  if (!Object.keys(out.topics).length
      && !Object.keys(out.stances).length
      && !Object.keys(out.records).length) return null
  let recordIndex = 0
  for (const record of Object.values(out.records)) {
    if (++recordIndex % 10 === 0) yield
    if (!record) continue
    // Lý do cloze-null do generator ghi ("không có yếu tố cấu trúc an
    // toàn để che…") khẳng định không thể che, sai ở nhiều câu vẫn có
    // because/if/while/so/without/by/therefore che được. Renderer chỉ
    // nói đúng trạng thái đã kiểm chứng, không khẳng định bất khả thi.
    if (!record.cloze && record.clozeReasonVi) {
      record.clozeReasonVi = CLOZE_NULL_REASON_VI
    }
    if (record.cloze) {
      // Gắn câu mẫu vào cloze để maskClozeAnswers che mọi lần xuất
      // hiện của đáp án trong cùng thẻ (kể cả lần lặp lại ngoài
      // span). Biến thể lệch mạo từ khi thay vào span ("an
      // growing") bị loại khỏi đáp án chấp nhận ngay tại đây; bản
      // sao mới, không sửa object dữ liệu gốc. Che mọi lần xuất
      // hiện mà làm câu mẫu không còn ngữ cảnh (clozeMaskingBreaks)
      // thì null cloze trung thực thay vì hiện bài hỏng.
      const en = record.corrected?.en || record.cloze.en || ''
      if (clozeMaskingBreaks(record.cloze, en)) {
        record.cloze = null
        record.clozeReasonVi = CLOZE_NULL_REASON_VI
      } else if (isInfinitiveToCloze(record.cloze, en)) {
        record.cloze = {
          ...record.cloze,
          ...(en ? { en } : {}),
          target: 'verb_pattern',
          answers: clozeAnswers(record.cloze, en),
          hintVi: 'Dấu hiệu nguyên thể đứng trước động từ nguyên mẫu trong câu mẫu.',
        }
      } else {
        record.cloze = {
          ...record.cloze,
          ...(en ? { en } : {}),
          answers: clozeAnswers(record.cloze, en),
          ...(en && record.cloze.hintVi
            ? { hintVi: correctClozeHintVi(record.cloze, en) }
            : {}),
        }
      }
    }
    if (!record.assembly) continue
    record.assembly = Array.isArray(record.assembly)
      ? record.assembly.map(deriveMovableAdjuncts)
      : deriveMovableAdjuncts(record.assembly)
  }
  return out
}

// "By + V-ing …," ở đầu câu là trạng ngữ cách thức chuyển xuống cuối câu
// được ("Students learn … by studying global issues"), và dạng cuối câu
// đưa lên đầu được; dữ liệu gốc không khai movable cho chúng nên trật tự
// tương đương bị chấm sai. Suy movable tại renderer khi mảnh là cụm By
// hoàn chỉnh (kết thúc bằng dấu phẩy ở đầu câu; ở cuối câu không bị cắt
// giữa cụm) và chưa có quá một movable khác. Mảnh bị cắt giữa cụm
// ("By combining different ideas and" + "traditions, …") không suy.
// Mảnh movable bị cắt giữa danh sách phối hợp ("By offering free
// books," + "study spaces, and community programmes, libraries …",
// "By promoting electric vehicles," + "public transport, and urban
// planning …, governments …"): đưa mảnh đầu xuống cuối câu chỉ dời
// mục đầu tiên của danh sách, phần còn lại bị bỏ rơi ở đầu câu. Bỏ
// movable cho các mảnh đó; trật tự cố định còn lại vẫn ghép đúng câu.
// Danh sách phối hợp bị cắt giữa chừng ở mảnh kế tiếp, cả ba dạng:
// "study spaces, and community programmes, libraries …" (Oxford +
// dấu phẩy đóng danh sách), "exercise and social contact, I …"
// (không Oxford, dấu phẩy sau mục cuối mở mệnh đề chính — ca de63
// While … displaces sleep, / exercise and social contact, I believe
// từng lọt vì mẫu cũ chỉ nhận dạng Oxford), và "study spaces, and
// community programmes help …" (động từ hữu hạn đóng danh sách).
// Mảnh chứa sẵn and/or vẫn có thể là mục đầu của danh sách dài hơn.
const isListCutChunk = (chunk, next, restText = '') => !!chunk && !!next
  && /,\s*$/.test(String(chunk.text || ''))
  && (/^[^,]{1,80}(?:,\s+and\s+[^,]+,|\s+and\s+[^,]+,|,\s+and\s+[^,]+\s+(?:can|could|should|will|would|is|are|was|were|has|have)\b)/i
      .test(String(next.text || '').trim())
    // Danh sách V-ing dưới một "By" chung bị cắt giữa chừng: "By
    // taxing unhealthy food, | subsidising fresh | produce, | and
    // requiring…" — dời mảnh By xuống cuối bỏ rơi subsidising/
    // requiring thành cụm phân từ không có By kiểm soát. Mảnh kế là
    // mảnh V-ing bị cắt (không phải chủ ngữ gerund: "By informing…,
    // advertising promotes…" vẫn movable) và and + V-ing nằm trong
    // vài mảnh kế tiếp.
    || (/^by\s+[a-z]+ing\b/i.test(String(chunk.text || '').trim())
      && /^[a-z]+ing\b/i.test(String(next.text || '').trim())
      && !/\b(can|could|should|will|would|is|are|was|were|has|have)\b/i
        .test(String(next.text || ''))
      && /,\s+and\s+[a-z]+ing\b/i.test(
        `${next.text || ''} ${restText}`)))
// Mảnh because/even if/although LỒNG trong mệnh đề that/quan hệ/
// whether của mệnh đề chủ không được đưa lên đầu câu qua mệnh đề
// chủ: "Those who prioritise job security argue that having a
// permanent job is important because a stable income protects…"
// (because là lý do của "is important" trong mệnh đề that, đưa lên
// đầu thành lý do của "argue") và "Job security matters
// particularly when workers have bills that will continue even if
// their wages stop" (even if nhượng bộ cho "will continue" trong
// mệnh đề when/quan hệ). Adjunct của mệnh đề chính thì giữ movable:
// dấu phẩy tách trước mảnh ("I largely agree that…, because…"),
// mệnh đề chính trần ("Job satisfaction matters because…"), và lý
// do của chính người viết ("I believe X because…") đều không lồng.
// Round 34: although/even though mở đầu nhượng bộ cho lập trường
// ở mệnh đề trước dấu chấm phẩy; đưa xuống cuối, sau mệnh đề độc
// lập sau dấu chấm phẩy, nhượng bộ dính vào mệnh đề gần nhất đó
// thay vì lập trường chính ("…; reliable public services…
// address needs…, although narrowing gaps can reduce hardship",
// de26 intro2). Không còn ngoại lệ althoughSemicolonSafe của
// round 31: although qua dấu chấm phẩy không movable.
// However/Admittedly xuống cuối câu chỉ an toàn khi phần còn lại là
// một mệnh đề chính duy nhất: không mệnh đề phụ because/although/
// while/if/as…, không vế but, không dấu chấm phẩy/hai chấm mở mệnh
// đề thứ hai để từ nối dính vào đó thay vì cả lập trường.
function discourseFinalSafe(rest) {
  const text = String(rest || '')
  // Round 35: however cuối câu xếp chồng sau overall/on balance
  // cuối mệnh đề chính ("…outweigh the disadvantages overall,
  // however") là hai từ nối chồng phạm vi.
  return !/\b(overall|on balance)\s*[.!?]?$/i.test(text.trim())
    && !/[;:]/.test(text)
    && !/\b(because|although|even though|while|when|if|since|unless|whereas)\b/i
      .test(text)
    && !/,\s*(?:as|but|so|yet)\b/i.test(text)
    && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(text)
}
export function isEmbeddedScopeMovable(assembly, chunkId) {
  const chunks = assembly?.chunks || []
  const idx = chunks.findIndex(c => c.id === chunkId)
  if (idx <= 0) return false
  const text = String(chunks[idx]?.text || '').trim()
  if (!/^(because|even if|although)\b/i.test(text)) return false
  const before = chunks.slice(0, idx).map(c => c.text || '').join(' ')
    .trim()
  // Round 31: because giải thích cho vế phán quyết phối hợp thứ hai
  // ("Digital records make research easier…, and I see the trend as
  // mainly positive because it helps…", de42 intro2; cùng lớp
  // guided-positive de1, de89) không đưa lên đầu được: ở đầu câu nó
  // dính vào vế đầu (easier) thay vì phán quyết mainly positive.
  // Because thuộc cả mệnh đề chính duy nhất ("I see the trend as
  // mainly positive because…", không vế phối hợp trước) vẫn movable.
  if (/^because\b/i.test(text)
      && (/\band\s+I\b[^.;]*\bmainly\s+(?:a\s+)?(?:positive|negative)\b/i
          .test(before)
        || /\band\s+I\s+(?:see|regard|consider|view)\b[^.;]*\bmainly\b/i
          .test(before))) {
    return true
  }
  // Dấu phẩy/chấm phẩy tách mảnh khỏi mệnh đề trước: adjunct tách
  // rời của mệnh đề chính, đưa lên đầu không đổi phạm vi.
  if (/[,;:]\s*$/.test(before)) return false
  // Mệnh đề whether chưa đóng (mệnh đề chính còn ở sau mảnh):
  // "Whether printed books are no longer necessary because…, or
  // still play an important role, remains a subject of debate."
  if (/^\s*whether\b/i.test(before) && idx < chunks.length - 1) {
    return true
  }
  // Bổ ngữ that của danh từ khẳng định: "I reject the claim that
  // people are losing face-to-face ability because devices…".
  const claimThat = before.match(
    /\b(claim|fact|view|idea|argument|belief)\s+that\b[^.;]*$/i)
  // "I reject/disagree with the claim that X because Y": because là
  // lý do của người viết cho việc bác bỏ, không nằm trong claim.
  const authorStanceClaim = /^\s*(overall,\s*|in conclusion,\s*)?I\b[^.;]{0,60}?\b(reject|accept|support|oppose|disagree|agree)\b[^.;]*\b(claim|view|idea|argument)\s+that\b/i
    .test(before)
  if (claimThat && !authorStanceClaim && !/,\s*I\b/.test(claimThat[0])) {
    return true
  }
  // Bổ ngữ của động từ quy chiếu phía thứ ba (argue/believe/think/
  // see/regard…), kể cả lược that: "others believe this is a waste
  // of money because…", "Some parents believe money management is
  // a family responsibility because…". Mệnh đề chính của người viết
  // chen sau (", I believe… because…") thì because thuộc mệnh đề
  // của người viết, không lồng.
  const reporting = [...before.matchAll(
    /\b(supporters|critics|opponents|proponents|advocates|detractors)(?:\s+of\s+[^.;]{1,60}?)?\s+(?:\w+ly\s+)?(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\b|\b(those who\b[^.;]{0,60}?|some people|many people|some parents|others|some|people|they|he|she)\s+(?:\w+ly\s+)?(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\b/gi)]
  const lastReporting = reporting[reporting.length - 1]
  if (lastReporting) {
    const complement = before.slice(
      lastReporting.index + lastReporting[0].length)
    if (complement.trim().split(/\s+/).length >= 3
        && !/[,;]\s*I\s+(?:firmly\s+|largely\s+|completely\s+|partly\s+|also\s+)?(believe|agree|disagree|consider|regard|favour|favor)\b/i
          .test(complement)) return true
  }
  // Mệnh đề when/while/if chứa mệnh đề quan hệ chưa đóng ngay trước
  // mảnh: "…when workers have bills that will continue even if…".
  // Mệnh đề when trần ("entitled to time off when their children
  // are born because…") thì because là lý do của mệnh đề chính.
  const subordinate = before.match(
    /\b(when|while|if|unless)\b([^.;]*)$/i)
  if (subordinate && !subordinate[2].includes(',')
      && /\b(that|who|which|whose)\b/i.test(subordinate[2])) {
    return true
  }
  return false
}
export function rejectListCutMovable(assembly) {
  const chunks = assembly?.chunks || []
  if (!Array.isArray(assembly?.movable) || !assembly.movable.length) {
    return assembly
  }
  const listCut = id => {
    const i = chunks.findIndex(c => c.id === id)
    return isListCutChunk(chunks[i], chunks[i + 1],
      chunks.slice(i + 2, i + 5).map(c => c.text).join(' '))
  }
  // Trật tự thay thế không tự nhiên dù đúng ngữ pháp bề mặt:
  // - Cụm With mở đầu là khung điều kiện ("With broad adoption, a
  //   shared auxiliary language could make exchanges easier without
  //   replacing local languages"): đưa xuống cuối, sau cụm without,
  //   nó dính vào cụm without và mất vai khung điều kiện.
  // - Mệnh đề although nhượng bộ cho lập trường chính ("Although
  //   prison serves essential functions, I believe alternative
  //   punishments are more effective, because supervised sentences
  //   address the causes while still holding offenders
  //   accountable"): đưa although xuống cuối, sau cả because lẫn
  //   while, nhượng bộ dính vào mệnh đề lý do/thời gian thay vì
  //   lập trường chính. Although trailing sau một mệnh đề phụ duy
  //   nhất vẫn tự nhiên nên chỉ loại khi phần còn lại có cả
  //   because và while.
  const unnaturalTrailing = group => {
    const ids = group?.ids || []
    if (ids.length !== 1 || chunks[0]?.id !== ids[0]) return false
    const text = String(chunks[0]?.text || '').trim()
    const rest = chunks.slice(1).map(c => c.text || '').join(' ')
    if (/^with\b/i.test(text)
        && /\bwithout\s+[a-z]+ing\b[^.]*\.?$/i.test(rest.trim())) {
      return true
    }
    if (/^although\b/i.test(text)
        && /\bbecause\b/i.test(rest) && /\bwhile\b/i.test(rest)) {
      return true
    }
    return false
  }
  // Round 28: khai movable chết/sai phạm vi bị loại ngay tại
  // derivation, không để checker hứa một trật tự thay thế rồi từ chối:
  // - Mảnh phụ thuộc nuốt mệnh đề chính: chủ ngữ là mệnh đề whether
  //   ở phần cố định, vị ngữ chính "remains a subject of debate"
  //   nằm trong mảnh movable ("Whether printed books are… because
  //   all writing can be stored…, or still play…, remains a subject
  //   of debate", de50 ×3; cùng lớp de70/de87 when/because of +
  //   remains). Đưa mảnh lên đầu là đưa cả vị ngữ chính đi.
  // - When/while ở cuối mệnh đề phối hợp but: adjunct chỉ bổ nghĩa
  //   cho vế sau but ("Common rules also help business, but shared
  //   standards… are especially valuable when countries depend…",
  //   de103; corpus 8 ca when/while qua but). Đưa lên đầu, nó bổ
  //   nghĩa cho cả hai vế — phạm vi đổi, nên không movable.
  // - However mở đầu mà phần còn lại có động từ lập trường/nhận
  //   thức (believe/agree/argue…): however cuối câu dính vào mệnh
  //   đề bổ ngữ của động từ đó (howeverFinalComplement trong
  //   checker từ chối mọi trật tự however-cuối), khai movable là
  //   chết. However không có động từ lập trường vẫn movable, kể cả
  //   khi trật tự hợp lệ phải hoán đổi với nhóm movable ở cuối.
  const deadMovable = group => {
    const ids = group?.ids || []
    if (!ids.length) return false
    const text = ids.map(id =>
      chunks.find(c => c.id === id)?.text || '').join(' ').trim()
    const rest = chunks.filter(c => !ids.includes(c.id))
      .map(c => c.text || '').join(' ')
    const before = chunks.slice(0,
      chunks.findIndex(c => c.id === ids[0]))
      .map(c => c.text || '').join(' ').trim()
    const atEnd = chunks[chunks.length - 1]?.id === ids[ids.length - 1]
    if (atEnd && /^\s*whether\b/i.test(before)
        && /^(because|when|while|although|if|since|unless|whereas)\b/i
          .test(text)
        && /\b(remains|is|are|was|were)\s+(a|the)\s+(subject|matter|question)\b/i
          .test(text)) return true
    if (/^(when|while)\b/i.test(text)
        && /\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)) {
      return true
    }
    // Round 34 (O2): however mở đầu vẫn movable cho vị trí medial
    // sau chủ ngữ/động từ ("I, however, largely disagree…") kể cả
    // khi however cuối câu bị checker từ chối vì dính vào mệnh đề
    // phụ/vế thứ hai (de32/de60/de71/de95/de15/de78 b2s1). Nhóm
    // không bị loại; dạng final bị gỡ ở bước biến đổi dưới đây để
    // derivation không chào trật tự however-cuối không tự nhiên.
    // Round 34 (O2): mệnh đề phụ ở cuối câu kết luận mở đầu bằng
    // "In conclusion/To conclude/In summary" không đưa lên đầu
    // được: "Even though…, in conclusion, I favour…" kẹt cụm kết
    // luận ở giữa câu (de118 view_b_stronger conclusion). Mệnh đề
    // phụ đó không movable; overall/on balance mở đầu vẫn cho
    // adjunct lên trước nó (checker nhận medial ở biên đó).
    if (/^\s*(in conclusion|to conclude|in summary|to sum up)\b/i
          .test(String(chunks[0]?.text || ''))
        && chunks[0]?.id !== ids[0]
        && /^(although|even though|even if|because|since|when|while|if|unless|whereas|as)\b/i
          .test(text)) return true
    // Round 31: mảnh movable kết thúc bằng "instead" bị bỏ rơi khi
    // chuyển vị trí ("without reading the claim, checking prices…
    // independently instead" đưa lên đầu, de134; "while others
    // prefer taxing unhealthy food instead" đưa lên đầu, de81):
    // instead chỉ đúng khi đứng cuối mệnh đề nó thay thế, nên nhóm
    // movable như vậy bị loại cả khai sẵn lẫn suy diễn.
    if (/\binstead[.!?]?$/i.test(text)) return true
    // Round 33: "as + cụm danh từ + that/of" là bổ ngữ của động
    // từ chính ("is presented as evidence that…", de99), không
    // phải mệnh đề as: đưa lên đầu bỏ rơi vị ngữ chính
    // ("As evidence that…, the popularity… is presented").
    if (/^as\s+[a-z-]+\s+(that|of)\b/i.test(text)) return true
    // Round 34: although/even though qua dấu chấm phẩy dính vào
    // mệnh đề sau dấu chấm phẩy thay vì lập trường chính nên
    // không movable (xem ghi chú ở discourseFinalSafe).
    if (/^(although|even though)\b/i.test(text) && rest.includes(';')) {
      return true
    }
    // Round 38 (D #18 de98): mảnh while/because/although/if/when
    // gộp cả vế and là mệnh đề chính độc lập ("while continuing
    // to cook traditional dishes, and restaurants may adapt…",
    // "because a teacher … can create practice, and much further
    // practice can happen…") không movable: đưa cả mảnh lên đầu
    // câu để vế and + mệnh đề chính đứng trước mệnh đề chính
    // gốc, phạm vi/thứ tự lập luận vỡ. Mẫu chặt: phần trước
    // ", and" là mệnh đề phụ đã trọn (có động từ hữu hạn/modal
    // hoặc cụm V-ing rút gọn + tân ngữ), vế and có chủ ngữ riêng
    // + modal/trợ động từ. Danh sách phối hợp trong mệnh đề phụ
    // ("when forests, wetlands, and coral reefs are destroyed")
    // không thuộc lớp này vì trước ", and" chưa có động từ.
    if (/^(while|because|although|even though|if|when|since|unless|whereas)\b/i
          .test(text)) {
      const andMain38 = text.match(
        /^(.+?),\s+and\s+((?:[a-z][a-z'-]*\s+){0,3}?)(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had)\b/i)
      if (andMain38
          && (/\b(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had)\b/i
              .test(andMain38[1])
            || /^(while|when|although|though)\s+(?:still\s+|not\s+|only\s+)?[a-z]+ing\b/i
              .test(andMain38[1].trim()))
          && andMain38[2].trim().split(/\s+/).filter(Boolean).length >= 1
          && !/^(also|then|therefore|thus|consequently|however|nevertheless)\b/i
            .test(andMain38[2].trim())) {
        return true
      }
    }
    // Round 41 (D #33): without + V-ing tác nhân (requiring/needing/
    // using/paying…) mà chủ ngữ mệnh đề chính là vật/nơi vô tri
    // ("An outdoor area can therefore become… without requiring a
    // larger private home") thì đưa lên đầu là dangling — chủ ngữ
    // ngầm của requiring là hộ gia đình, không phải outdoor area.
    // Bỏ movable khai sẵn; trật tự gốc vẫn ghép đúng. Chủ ngữ người/
    // tổ chức và without + NP không thuộc lớp này.
    if (/^without\s+(requiring|needing|using|paying|buying|renting|employing|hiring|travelling|traveling|leaving|moving|working|studying|reading|writing)\b/i
          .test(text)) {
      const subjectChunk41 = chunks.find(c =>
        c.role === 'subject_np' && !ids.includes(c.id)) || chunks[0]
      const subjectText41 = String(subjectChunk41?.text || '')
        .toLowerCase()
      if (/\b(area|space|room|building|city|town|village|road|street|facility|facilities|home|house|garden|park|land|site|place|location|environment|landscape|neighbourhood|neighborhood)\b/
            .test(subjectText41)
          && !/\b(people|person|residents|households|families|workers|students|children|government|authority|authorities|council|community|communities)\b/
            .test(subjectText41)) return true
    }
    return false
  }
  const movable = assembly.movable.filter(
    group => !unnaturalTrailing(group) && !deadMovable(group)
      && !(group?.ids || []).some(id =>
        listCut(id) || isEmbeddedScopeMovable(assembly, id)))
    .map(group => {
      // Gỡ dạng final của however mở đầu khi however cuối câu
      // không tự nhiên (phần còn lại có mệnh đề phụ/vế thứ hai để
      // however dính vào): medial vẫn được chào, final thì không.
      const ids = group?.ids || []
      if (ids.length !== 1 || chunks[0]?.id !== ids[0]) return group
      if (!/^however\s*,?$/i.test(String(chunks[0]?.text || '').trim())) {
        return group
      }
      const rest = chunks.slice(1).map(c => c.text || '').join(' ')
      if (discourseFinalSafe(rest)) return group
      const form = (group.variants || group.forms)?.[ids[0]]
      if (!form || (!form.final && !form.end)) return group
      const { final, end, ...keptForm } = form
      const variants = { ...(group.variants || group.forms),
        [ids[0]]: keptForm }
      return group.variants ? { ...group, variants }
        : { ...group, forms: variants }
    })
  return movable.length === assembly.movable.length
    && movable.every((group, i) => group === assembly.movable[i])
    ? assembly : { ...assembly, movable }
}
export function deriveByGerundMovable(rawAssembly) {
  const assembly = rejectListCutMovable(rawAssembly)
  const chunks = assembly?.chunks || []
  if (chunks.length < 3) return assembly
  // Mảnh đầu/cuối bị cắt giữa danh sách thì không suy movable lại sau
  // khi rejectListCutMovable vừa bỏ movable khai sẵn trong dữ liệu.
  const listCutAt = i => isListCutChunk(chunks[i], chunks[i + 1],
    chunks.slice(i + 2, i + 5).map(c => c.text).join(' '))
  if (listCutAt(0)) return assembly
  const movableIds = (assembly.movable || []).flatMap(g => g?.ids || [])
  if (movableIds.length >= 2) return assembly
  const first = chunks[0], last = chunks[chunks.length - 1]
  const isByGerund = chunk => /^by\s+[a-z]+ing\b/i
    .test(String(chunk?.text || '').trim())
  // Chỉ suy movable khi chủ ngữ mệnh đề chính kiểm soát gerund
  // (subject-controlled means adjunct: "Tourists can travel more
  // responsibly by respecting…"). 36/73 ca suy cũ sai vì gerund thuộc
  // mệnh đề that/because lồng nhau ("I believe smaller classes offer
  // advantages by giving…" — đưa lên đầu thành "I" cho), bị động/tác
  // nhân ("chosen/developed/measured by…"), bổ ngữ danh từ/tính từ
  // ("means/uninfluenced/manipulation by…"), danh từ -ing ("by
  // marketing/advertising", "by growing numbers", "by recycling
  // facilities"), tân ngữ kiểm soát ("prove their commitment by
  // staying longer") hoặc mảnh chứa cả động từ chính ("by meeting
  // people directly, develop…"). Không chắc thì không suy movable.
  const safeSubjectControlled = (target, restChunks) => {
    const text = String(target?.text || '').trim()
    const gerund = (text.match(/^by\s+([a-z]+ing)\b/i) || [])[1]
      ?.toLowerCase() || ''
    const afterGerund = text.replace(/^by\s+[a-z]+ing\b/i, '').trim()
    if (['marketing', 'advertising', 'recycling'].includes(gerund)
        && !/^(the|a|an|their|its|his|her|our|your|my|this|that|these|those)\b/i
          .test(afterGerund)) return false
    if (/^[a-z]+s\b/i.test(afterGerund)
        && ['growing', 'recycling'].includes(gerund)) return false
    // Mảnh chứa động từ chính sau dấu phẩy ("by meeting people
    // directly, develop…") không phải cụm by thuần; dấu phẩy liệt kê
    // danh từ ("by building communication, observation and skills")
    // thì vẫn là cụm by hoàn chỉnh.
    const commaVerb = (text.match(/,\s+([a-z]+)\b/i) || [])[1]
      ?.toLowerCase()
    if (commaVerb && BASE_VERBS.has(commaVerb)) return false
    const rest = restChunks.map(c => String(c?.text || '')).join(' ')
    // that-clause lồng nhau (chủ ngữ gerund thuộc mệnh đề that), không
    // phải that chỉ định ("break that cycle by giving…").
    if (/\bthat\s+[^.]*\b(can|could|should|will|would|is|are|was|were|has|have|remain|remains|support|supports|offer|offers|create|creates|seek|seeks|benefit|benefits|weaken|weakens|solve|solves|meet|meets|influence|influences|harm|harms)\b/i
        .test(rest)) return false
    // by + V-ing trong mệnh đề quan hệ ("a need that governments
    // should meet by providing…", "a shopper who mutes … and then
    // chooses … by comparing…") gắn với động từ quan hệ, không phải
    // chủ ngữ mệnh đề chính: không suy movable.
    if (/\b(that|who|which)\s+(?:[a-z]+\s+){0,3}?(?:should|can|could|may|might|must|will|would)\s+[a-z]+\s*$/i
        .test(rest.trim())
        || /\bwho\s+[a-z]+s\b[^.]*\band\s+(?:then\s+)?[a-z]+s\b[^.]*$/i
          .test(rest.trim())) return false
    if (/\b(because|even though|although|while|when|whereas|unless|if)\b/i
        .test(rest)
        && !/^\s*(admittedly|however|more importantly),/i.test(rest)) {
      // Mệnh đề phụ mở đầu + mệnh đề chính chủ động vẫn an toàn khi
      // không có that/because lồng ("Admittedly, advertising performs
      // … by informing…"); các ca còn lại gerund thuộc mệnh đề phụ.
      if (!/^\s*(admittedly|however|more importantly),[^;]*\b(can|could|may|might|must|should|will|would)\b/i
          .test(rest)) return false
    }
    if (/\b(caused|measured|developed|shaped|chosen|made|usable|uninfluenced|manipulation|means|proved|prove|commitment)\s*$/i
        .test(rest.trim())) return false
    if (/\b(is|are|was|were|be|been|being)\s+(also\s+)?[a-z]+(ed|en)\b/i
        .test(rest)) return false
    if (/\b(reducing|making|leaving|forcing|allowing)\s+the\s+pressure\b/i
        .test(rest)) return false
    // Chủ ngữ trừu tượng + be + to V ("The main purpose … is to create
    // extra demand by making…"): cụm by bổ nghĩa cho động từ nguyên
    // mẫu, chủ ngữ "purpose" không kiểm soát gerund — đưa lên đầu câu
    // thành dangling modifier. Không suy movable.
    if (/\b(purpose|aim|goal|function|objective|role|intention)\b[^.]*\b(is|are|was|were)\s+to\s+[a-z]+/i
        .test(rest)) return false
    // Mảnh cố định kết thúc bằng merely/simply/solely ("…expertise
    // merely by being personable"): đưa cụm by lên đầu sẽ bỏ rơi trạng
    // từ ở cuối câu. Không suy movable cho trật tự đó.
    if (/\b(merely|simply|solely)\s*$/i.test(rest.trim())) return false
    return true
  }
  let target = null, initial = '', final = ''
  if (isByGerund(first) && !movableIds.includes(first.id)
      && /,\s*$/.test(first.text)
      && safeSubjectControlled(first, chunks.slice(1))) {
    target = first
    initial = first.text.trim()
    final = initial.replace(/,\s*$/, '')
    final = final.charAt(0).toLowerCase() + final.slice(1)
  } else if (isByGerund(last) && !movableIds.includes(last.id)
      && !/[,;]\s*$/.test(last.text)
      // Comparative "more lives than by raising the age alone": the
      // final by-gerund is the than-complement, fronting it swaps
      // the comparison, so it is not movable.
      && !/\bthan\s*$/i.test(String(
        chunks[chunks.length - 2]?.text || '').trim())
      && !/\b(and|or|but|with|to|for|of)$/i.test(last.text.trim())
      && safeSubjectControlled(last, chunks.slice(0, -1))) {
    target = last
    final = last.text.trim().replace(/[.\s]+$/, '')
    final = final.charAt(0).toLowerCase() + final.slice(1)
    initial = final.charAt(0).toUpperCase() + final.slice(1) + ','
  }
  if (!target) return assembly
  return {
    ...assembly,
    // Mảnh movable không bị ràng buộc precedence với mảnh cố định.
    precedence: (assembly.precedence || [])
      .filter(pair => pair[0] !== target.id && pair[1] !== target.id),
    movable: [...(assembly.movable || []),
      { ids: [target.id], variants: { [target.id]: { initial, final } } }],
  }
}


// Mệnh đề phụ trạng ngữ ở đầu/cuối câu đổi vị trí được khi nó là
// adjunct hoàn chỉnh của mệnh đề chính: when/while/if/although +
// mệnh đề đầy đủ, because ở cuối, và cụm mục đích "To address this
// issue," ở đầu. Dữ liệu gốc không khai movable cho nhiều ca như
// vậy nên trật tự tự nhiên tương đương bị chấm sai. Suy movable tại
// renderer một cách bảo thủ, chỉ khi chắc chắn adjunct thuộc mệnh
// đề chính:
// - Mảnh đầu phải kết thúc bằng dấu phẩy (mệnh đề phụ hoàn chỉnh,
//   không nuốt chủ ngữ mệnh đề chính như "To address this issue,
//   governments" và không bị cắt giữa danh sách phối hợp).
// - Mệnh đề rút gọn while/when/if + V-ing/tính từ không có chủ ngữ
//   riêng thì không suy (chủ ngữ ngầm đổi khi chuyển vị trí).
// - Phần còn lại không chứa dấu chấm phẩy/câu thứ hai (adjunct
//   thuộc mệnh đề sau dấu chấm phẩy thì đưa lên đầu câu là sai
//   phạm vi), không mở đầu bằng cụm kết luận.
// - Mảnh cuối: because không lồng trong mệnh đề that/quan hệ
//   (isEmbeddedScopeMovable); when không đứng sau even/especially
//   và không bổ nghĩa cho danh từ/mệnh đề quan hệ ngay trước nó
//   ("occupations that did not exist when they began university");
//   while đầy đủ và được tách bằng dấu phẩy ở mảnh trước; if không
//   đứng sau only/even/especially và không lồng trong bổ ngữ that
//   của động từ quy chiếu ("believe that X is not essential if…").
// - Mệnh đề if/when/while bị cắt thành hai mảnh ở đầu câu ("If
//   some of them can switch without losing access" + "to work,")
//   suy movable theo nhóm hai mảnh khi mảnh thứ hai chỉ là phần
//   tiếp nối cụm giới từ/mục đích kết thúc bằng dấu phẩy, không
//   chứa mệnh đề chính.
function deriveMovableAdjunctsBase(rawAssembly) {
  const assembly = deriveByGerundMovable(rawAssembly)
  const chunks = assembly?.chunks || []
  if (chunks.length < 3) return assembly
  const movableGroups = assembly.movable || []
  const movableIds = movableGroups.flatMap(g => g?.ids || [])
  // Chỉ suy thêm khi chưa có movable nào: thêm nhóm thứ hai sẽ làm
  // trật tự thay thế vốn được nhận của nhóm khai sẵn bị từ chối vì
  // hai nhóm dồn về cùng một đầu câu (although trailing sau
  // because), trong khi trật tự đó vẫn tự nhiên.
  if (movableGroups.length >= 1) return assembly
  const textOf = chunk => String(chunk?.text || '').trim()
  const wordsOf = text => complementTokens(text)
  const hasFinite = text => wordsOf(text).some(w =>
    AUXILIARY_WORDS.has(w) || isFiniteVerb(w)
    || ['can', 'could', 'should', 'will', 'would', 'may', 'might',
      'must', 'shall', 'cannot'].includes(w))
    || wordsOf(text).slice(1).some((w, i) =>
      (BASE_VERBS.has(w)
        || /(?:ate|ify|ise|ize|ish|en)$/.test(w))
      && !PREPOSITION_WORDS.has(wordsOf(text)[i])
      && wordsOf(text)[i] !== 'to'
      && !DETERMINER_WORDS.has(wordsOf(text)[i]))
  const isReduced = text => {
    const m = text.match(/^(when|while|if|although|though)\s+(.*)$/i)
    if (!m) return false
    const words = wordsOf(m[2])
    const first = ['still', 'not', 'only', 'even', 'also', 'properly',
      'correctly', 'carefully', 'widely', 'commonly', 'fully']
      .includes(words[0]) ? words[1] : words[0]
    return !!first && !SUBJECT_PRONOUNS.has(first)
      && !DETERMINER_WORDS.has(first)
      && (/(ing|ed|en)$/.test(first)
        || ['necessary', 'possible', 'available', 'appropriate',
          'relevant', 'ready', 'aware', 'unable', 'able', 'free',
          'safe', 'clear', 'essential', 'important', 'practical',
          'compulsory', 'present', 'absent', 'alive', 'sure',
          'certain', 'likely', 'unlikely', 'willing'].includes(first))
      && !hasFinite(m[2])
  }
  const restHasBoundary = rest => /;|\.\s+[A-Z]/.test(rest)
  const lowerFirst = text => text.charAt(0).toLowerCase() + text.slice(1)
  const upperFirst = text => text.charAt(0).toUpperCase() + text.slice(1)
  const addGroup = (ids, variants) => ({
    ...assembly,
    precedence: (assembly.precedence || [])
      .filter(pair => !ids.includes(pair[0]) && !ids.includes(pair[1])),
    movable: [...movableGroups, { ids, variants }],
  })
  const first = chunks[0], last = chunks[chunks.length - 1]
  const firstText = textOf(first), lastText = textOf(last)
  // --- Adjunct rút gọn/cụm giới từ hoàn chỉnh ở đầu/cuối câu ---
  // Faced with… / Without… / Instead of… / While + V-ing /
  // Depending on… là adjunct của mệnh đề chính và đổi đầu/cuối câu
  // được khi mảnh hoàn chỉnh và chủ ngữ mệnh đề chính kiểm soát
  // gerund. Không suy khi mảnh bị cắt (Instead of testing cyclists,
  // governments / Depending on how a product / is / sourced…),
  // adjunct lồng trong mệnh đề that/because/relative, mệnh đề chính
  // bị động hoặc động từ kiểm soát tân ngữ (allow/help/leave +
  // tân ngữ + V: chủ ngữ của gerund là tân ngữ, đưa lên đầu thành
  // dangling), hoặc phần còn lại có vế but/so/mệnh đề phụ khác làm
  // phạm vi adjunct mơ hồ. Depending on + NP không có chủ ngữ ngầm
  // nên được phép qua mệnh đề quan hệ trong phần còn lại.
  const adjunctKind = text => {
    const t = String(text || '').trim()
    if (/^faced with\b/i.test(t)) return 'faced'
    if (/^without\b/i.test(t)) return 'without'
    if (/^instead of\b/i.test(t)) return 'instead'
    if (/^while\s+[a-z]+ing\b/i.test(t)) return 'while-gerund'
    if (/^depending on\b/i.test(t)) return 'depending'
    return null
  }
  const adjunctGerund = (kind, text) => kind === 'while-gerund'
    || ((kind === 'without' || kind === 'instead')
      && /^(?:without|instead of)\s+(?:simply\s+|merely\s+)?[a-z]+ing\b/i
        .test(String(text || '').trim()))
  const adjunctComplete = (kind, text) => {
    const t = String(text || '').trim()
    const words = wordsOf(t)
    if (!kind || words.length < 3 || /;/.test(t)) return false
    if (/\b(and|or|but|to|of|for|with|from|in|on|at|by|the|a|an|their|its|this|that|can|could|should|will|would|may|might|must|is|are|was|were|has|have),?$/i
      .test(t.replace(/[.\s]+$/, ''))) return false
    // Adjunct + chủ ngữ mệnh đề chính trong cùng mảnh ("Instead of
    // testing cyclists, governments"): đuôi sau dấu phẩy cuối chỉ
    // là chủ ngữ trần, mảnh không phải adjunct thuần.
    const tail = t.replace(/,\s*$/, '').split(',').pop().trim()
    if (t.includes(',') && tail.split(/\s+/).length <= 2
        && !/\b(and|or)\b/i.test(tail)
        && !hasFinite(tail)) return false
    // Adjunct nuốt mệnh đề phụ khác ở cuối ("without harming core
    // operations, as this benefits…", "instead of restricting car
    // use, because cars remain…") không còn là một adjunct đơn.
    if (/,\s*(as|because|although|while|when|if|since|whereas)\b/i
      .test(t)) return false
    // While + V-ing chứa động từ hữu hạn là mệnh đề gerund làm chủ
    // ngữ ("While protecting every species equally may be
    // impractical"), không phải adjunct rút gọn.
    if (kind === 'while-gerund' && hasFinite(t)) return false
    // Adjunct gerund nuốt vị ngữ chính ở cuối mảnh ("without
    // addressing any unresolved question may add little evidence"):
    // modal không nằm trong mệnh đề that/when/whether… lồng nhau.
    if (adjunctGerund(kind, t)
        && /\b(can|could|should|will|would|may|might|must)\b/i.test(t)
        && !/\b(that|when|whether|who|which|how|where|why|if|because|although)\b[^,]*\b(can|could|should|will|would|may|might|must)\b/i
          .test(t)) return false
    return true
  }
  const adjunctMainSafe = (kind, text, rest) => {
    if (!rest || restHasBoundary(rest) || !hasFinite(rest)) return false
    if (/^\s*(in conclusion|to conclude|in summary|on balance|overall)\b/i
      .test(rest)) return false
    // Adjunct thuộc mệnh đề lồng/phối hợp trong phần còn lại thì
    // đưa qua đầu/cuối câu đổi phạm vi.
    if (/\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\s+that\b/i
      .test(rest)) return false
    if (kind !== 'depending'
        && (/\b(because|although|while|when|if|since|unless|whereas)\b/i
            .test(rest)
          || /,\s*where\s+[a-z]/i.test(rest))) return false
    if (/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
        || /,\s*(so|yet)\s+[a-z]/i.test(rest)
        || /:/.test(rest)) return false
    // Vế phối hợp thứ hai có chủ ngữ riêng ("Parents can sign…,
    // and staff can identify… without sorting…"): adjunct thuộc vế
    // sau, đưa lên đầu sẽ gắn vào chủ ngữ vế đầu.
    if (adjunctGerund(kind, text)
        && /\band\s+(?:[a-z]+\s+){0,3}(can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
          .test(rest)) return false
    // Instead of + NP trần chỉ đổi vị trí khi mệnh đề chính là bị
    // động/copula nêu vật thay thế ("clothes are worn instead of
    // traditional clothes"); "instead of experiments" sau with-PP
    // là ellipsis của mệnh đề khác.
    if (kind === 'instead' && !adjunctGerund(kind, text)
        && !/\b(is|are|was|were|be|been|being|becomes?|became)\b/i
          .test(rest)) return false
    if ((kind === 'while-gerund' || kind === 'instead')
        && /\brather than\b/i.test(rest)) return false
    // Round 41 (D #33): without + V-ing tác nhân mà chủ ngữ mệnh đề
    // chính là vật/nơi vô tri thì không suy movable (dangling khi
    // đưa lên đầu, xem rejectListCutMovable).
    if (kind === 'without'
        && /^without\s+(requiring|needing|using|paying|buying|renting|employing|hiring|travelling|traveling|leaving|moving|working|studying|reading|writing)\b/i
          .test(String(text || '').trim())
        && /\b(area|space|room|building|city|town|village|road|street|facility|facilities|home|house|garden|park|land|site|place|location|environment|landscape|neighbourhood|neighborhood)\b/i
          .test(rest.split(/\b(can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i)[0])
        && !/\b(people|person|residents|households|families|workers|students|children|government|authority|authorities|council|community|communities)\b/i
          .test(rest)) return false
    if (adjunctGerund(kind, text) || kind === 'faced') {
      // Chủ ngữ ngầm của gerund/faced phải là chủ ngữ mệnh đề chính:
      // bị động (tác nhân bị lược) và động từ kiểm soát tân ngữ đều
      // làm chủ ngữ ngầm đổi khi adjunct chuyển vị trí.
      if (/\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)\b/i
        .test(rest)) return false
      if (/\b(allow|allows|allowed|help|helps|helped|enable|enables|enabled|leave|leaves|left|force|forces|forced|make|makes|made|let|lets|require|requires|required|encourage|encourages|encouraged)\b/i
        .test(rest)) return false
      // give/connect/offer + người nhận: gerund without/instead
      // thường do người nhận thực hiện ("gives a traveller access
      // without carrying books", "gives that pupil a chance instead
      // of entering work"); while making/remaining do chủ ngữ trừu
      // tượng thực hiện nên vẫn suy được.
      if (/\b(give|gives|gave|given|connect|connects|connected|offer|offers|offered)\b/i
          .test(rest)
          && (kind === 'without' || kind === 'instead'
            || /^while\s+(continuing|having|entering|carrying|falling|travelling|traveling)\b/i
              .test(String(text || '').trim()))) return false
      if (kind !== 'faced'
          && (/\b(who|which|whose)\b/i.test(rest)
            || /\S\s+that\s+(?!(person|pupil|student|worker|child|household|balance|principle|flexibility|limit|technology)\b)[a-z]/i
              .test(rest))) return false
    }
    return true
  }
  const firstAdjunctKind = adjunctKind(firstText)
  if (firstAdjunctKind && !movableIds.includes(first.id)
      && /,\s*$/.test(firstText)
      && adjunctComplete(firstAdjunctKind, firstText)
      && !isListCutChunk(first, chunks[1],
        chunks.slice(2, 5).map(c => c.text).join(' '))) {
    const rest = chunks.slice(1).map(c => c.text || '').join(' ')
    if (adjunctMainSafe(firstAdjunctKind, firstText, rest)) {
      return addGroup([first.id], { [first.id]: {
        initial: firstText,
        final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}`,
      } })
    }
  }
  const lastAdjunctKind = adjunctKind(lastText)
  if (lastAdjunctKind && !movableIds.includes(last.id)
      && adjunctComplete(lastAdjunctKind, lastText)
      && !/[,;]\s*$/.test(lastText)) {
    const rest = chunks.slice(0, -1).map(c => c.text || '').join(' ')
    const prevText = textOf(chunks[chunks.length - 2])
    // Adjunct cuối câu đứng sau dấu hai chấm/chấm phẩy thuộc vế sau
    // dấu đó, không đưa lên đầu câu được.
    if (!/[:;]\s*$/.test(prevText)
        && adjunctMainSafe(lastAdjunctKind, lastText, rest)) {
      const finalText = lowerFirst(lastText.replace(/[.]\s*$/, ''))
      return addGroup([last.id], { [last.id]: {
        initial: `${upperFirst(finalText)},`,
        final: finalText,
      } })
    }
  }
  // --- Mảnh đầu: mệnh đề phụ / cụm mục đích hoàn chỉnh ---
  const firstHead = (firstText.match(
    /^(when|while|although|if|to)\b/i) || [])[1]?.toLowerCase()
  if (firstHead && !movableIds.includes(first.id)
      && /,\s*$/.test(firstText)
      && !isListCutChunk(first, chunks[1],
        chunks.slice(2, 5).map(c => c.text).join(' '))) {
    const rest = chunks.slice(1).map(c => c.text || '').join(' ')
    const purpose = firstHead === 'to'
      && /^to\s+[a-z]+\b/i.test(firstText)
      && BASE_VERBS.has(wordsOf(firstText)[1] || '')
    const clause = firstHead !== 'to' && !isReduced(firstText)
      && hasFinite(firstText)
    // Although nhượng bộ cho lập trường chính mà phần còn lại đã có
    // cả because lẫn while thì trailing although không tự nhiên
    // (cùng quy tắc rejectListCutMovable).
    const unnaturalAlthough = firstHead === 'although'
      && /\bbecause\b/i.test(rest) && /\bwhile\b/i.test(rest)
    // When/while mở đầu mà phần còn lại có vế but: đưa xuống cuối
    // nó chỉ còn bổ nghĩa cho vế sau but, phạm vi hẹp lại (cùng
    // quy tắc rejectListCutMovable cho khai sẵn).
    const whenWhileBut = ['when', 'while'].includes(firstHead)
      && /\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
    if ((purpose || clause) && !unnaturalAlthough && !whenWhileBut
        && !restHasBoundary(rest) && hasFinite(rest)
        && !/^\s*(in conclusion|to conclude|in summary|on balance|overall)\b/i
          .test(rest)) {
      return addGroup([first.id], { [first.id]: {
        initial: firstText,
        final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}`,
      } })
    }
  }
  // --- Mệnh đề phụ bị cắt hai mảnh ở đầu câu (if split) ---
  if (firstHead && firstHead !== 'to' && chunks.length >= 3
      && !movableIds.includes(first.id)
      && !movableIds.includes(chunks[1].id)
      && !/,\s*$/.test(firstText) && /,\s*$/.test(textOf(chunks[1]))) {
    const secondText = textOf(chunks[1])
    const combined = `${firstText} ${secondText}`
    const rest = chunks.slice(2).map(c => c.text || '').join(' ')
    // Mảnh thứ hai chỉ là tiếp nối (cụm giới từ / to + V / and…)
    // không chứa động từ hữu hạn của mệnh đề chính.
    const continuation = /^(to|in|at|on|for|with|without|and|or|by|from|during|after|before)\b/i
      .test(secondText) && !hasFinite(secondText)
    if (continuation && !isReduced(combined) && hasFinite(combined)
        && !(['when', 'while'].includes(firstHead)
          && /\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest))
        && !restHasBoundary(rest) && hasFinite(rest)
        && !isListCutChunk(chunks[1], chunks[2],
          chunks.slice(3, 6).map(c => c.text).join(' '))) {
      return addGroup([first.id, chunks[1].id], {
        [first.id]: { initial: firstText,
          final: `, ${lowerFirst(firstText)}` },
        [chunks[1].id]: { initial: secondText,
          final: secondText.replace(/,\s*$/, '') },
      })
    }
  }
  // --- Mảnh cuối: because/when/while/if/although ---
  const lastHead = (lastText.match(
    /^(because|when|while|if|although)\b/i) || [])[1]?.toLowerCase()
  if (!lastHead || movableIds.includes(last.id)) return assembly
  const beforeChunks = chunks.slice(0, -1)
  const rest = beforeChunks.map(c => c.text || '').join(' ')
  const prevText = textOf(chunks[chunks.length - 2])
  const prevWord = (prevText.replace(/[.,;:]+$/, '')
    .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
  if (restHasBoundary(rest) || !hasFinite(rest)
      || isReduced(lastText) || !hasFinite(lastText)
      || ['even', 'especially'].includes(prevWord)) return assembly
  // Mảnh cuối nuốt vị ngữ chính của chủ ngữ whether ở phần còn
  // lại ("Whether… because…/when…, remains a subject of debate",
  // de50/de70/de87): không suy movable lại sau khi
  // rejectListCutMovable đã loại khai sẵn cùng lớp.
  if (/^\s*whether\b/i.test(rest)
      && /\b(remains|is|are|was|were)\s+(a|the)\s+(subject|matter|question)\b/i
        .test(lastText)) return assembly
  // Bổ ngữ that của động từ quy chiếu chưa đóng: adjunct cuối câu
  // thuộc mệnh đề that, đưa lên đầu đổi phạm vi.
  const embeddedThat = /\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\s+that\b[^.;]*$/i
    .test(rest) && !/[,;]\s*I\s+(?:firmly\s+|largely\s+|completely\s+|partly\s+)?(believe|agree|disagree|consider|regard)\b/i
      .test(rest)
  let safe = false
  if (lastHead === 'because') {
    safe = !isEmbeddedScopeMovable(assembly, last.id)
  } else if (lastHead === 'when') {
    // When bổ nghĩa cho danh từ thời gian/mệnh đề quan hệ ngay
    // trước nó, hoặc đứng trong mệnh đề that, thì không suy.
    safe = !embeddedThat
      && !/\b(that|who|which|whose)\b[^,.;]*$/i.test(rest.trim())
      && !/\b(time|moment|period|day|year|age|stage|point|way)\s*$/i
        .test(prevText.replace(/[.,;:]+$/, ''))
      && !/\b(because|although|while|whereas)\b/i.test(rest)
      && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
  } else if (lastHead === 'while') {
    safe = /,\s*$/.test(prevText) && !embeddedThat
      && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
  } else if (lastHead === 'if') {
    safe = prevWord !== 'only' && !embeddedThat
      && !isEmbeddedScopeMovable(assembly, last.id)
  } else if (lastHead === 'although') {
    safe = /,\s*$/.test(prevText)
  }
  if (!safe) return assembly
  const finalText = lowerFirst(lastText.replace(/[.]\s*$/, ''))
  return addGroup([last.id], { [last.id]: {
    initial: `${upperFirst(finalText)},`,
    final: finalText,
  } })
}

// Round 30: movable bổ sung mà derivation một-nhóm ở trên bỏ sót
// vì đã có nhóm movable khác hoặc adjunct không thuộc lớp của nó.
// Các nhóm này sống chung được với một nhóm movable sẵn có (một
// nhóm ở đầu, một nhóm ở cuối; riêng on balance còn đứng giữa câu
// ngay sau mệnh đề phụ được đưa lên đầu, xem checker):
// - "On balance,"/"Overall," mở đầu xuống cuối câu (de99) hoặc
//   đứng sau although/if được đưa lên đầu (de81/de154: "Although…,
//   on balance, …" / "If everyone owned…, on balance, I
//   consider…"). Phần còn lại có dấu chấm phẩy/hai chấm thì on
//   balance cuối câu dính vào mệnh đề sau dấu đó nên không suy.
// - Cụm giới từ bối cảnh/thời gian hoàn chỉnh ở đầu câu ("After a
//   loss, a coach can ask…", "During a period of closure,…", "For
//   a small town with limited funds,…", "Over time,…") xuống cuối
//   câu khi phần còn lại không có mệnh đề while/whereas đối chiếu,
//   vế but, dấu chấm phẩy/hai chấm hay từ nối diễn ngôn chen trong
//   cụm (for example/however/in my view/from this perspective…).
// - Mệnh đề when hoàn chỉnh ở đầu câu ("When the worker returns,
//   ordinary living costs may…") xuống cuối kể cả khi đã có nhóm
//   although movable; động từ returns/displaces/spreads… nay có
//   trong lexicon nên hasFinite nhận đúng.
// - Mệnh đề because bị cắt hai mảnh ở cuối câu ("…because
//   practical services support independence" + "and modern
//   communication helps them stay connected") đưa lên đầu theo
//   nhóm hai mảnh khi because thuộc mệnh đề chính (không lồng
//   trong mệnh đề that của phía được quy chiếu), mảnh because
//   không kết thúc bằng dấu phẩy (dấu phẩy đó mở vế and của mệnh
//   đề chính, đưa cả nhóm lên đầu sẽ đổi phạm vi của vế and).
// Round 34 integrator (performance, semantics unchanged):
// derivation is a pure function of the assembly object (callers
// never mutate assembly/chunks/movable in place; derived objects
// share chunk objects by design), but checkAssemblyOrder re-derives
// on every call and check.js enumerates every chunk permutation
// corpus-wide (656,640 orders per pass), so uncached derivation
// made `node check.js` run past 15 minutes.  Identity-keyed
// memoization returns the identical derived object for the
// identical input object; a mutated/rebuilt assembly is a new
// object and derives fresh.
const deriveMovableCache = new WeakMap()
export function deriveMovableAdjuncts(rawAssembly) {
  if (!rawAssembly || typeof rawAssembly !== 'object') {
    return deriveMovableAdjunctsUncached(rawAssembly)
  }
  let derived = deriveMovableCache.get(rawAssembly)
  if (!derived) {
    derived = deriveMovableAdjunctsUncached(rawAssembly)
    deriveMovableCache.set(rawAssembly, derived)
  }
  return derived
}
function deriveMovableAdjunctsUncached(rawAssembly) {
  let assembly = deriveMovableAdjunctsBase(rawAssembly)
  const chunks = assembly?.chunks || []
  if (chunks.length < 3) return assembly
  const textOf = chunk => String(chunk?.text || '').trim()
  const lowerFirst = text =>
    text.charAt(0).toLowerCase() + text.slice(1)
  const upperFirst = text =>
    text.charAt(0).toUpperCase() + text.slice(1)
  const hasFinite30 = text => {
    const words = complementTokens(text)
    return words.some((w, i) => AUXILIARY_WORDS.has(w)
      || ['can', 'could', 'should', 'will', 'would', 'may', 'might',
        'must', 'shall', 'cannot'].includes(w)
      || isFiniteVerb(w)
      || ['span', 'spans', 'clear', 'clears'].includes(w)
      // Round 35: động từ lập trường ngôi một ("I largely disagree
      // with targeting only flights") là động từ hữu hạn của mệnh
      // đề chính; thiếu chúng, as/because cuối câu sau however
      // không được suy movable vì phần còn lại bị coi là không có
      // động từ hữu hạn.
      || (i > 0 && ['agree', 'disagree', 'believe', 'regard',
          'consider', 'oppose', 'favour', 'favor', 'argue', 'claim',
          'think', 'acknowledge', 'support', 'accept', 'reject']
          .includes(w)
        && !PREPOSITION_WORDS.has(words[i - 1])
        && words[i - 1] !== 'to')
      || (i > 0 && BASE_VERBS.has(w)
        && !PREPOSITION_WORDS.has(words[i - 1])
        && !DETERMINER_WORDS.has(words[i - 1])
        && words[i - 1] !== 'to'))
  }
  const movableIds30 = () =>
    (assembly.movable || []).flatMap(g => g?.ids || [])
  const addGroup30 = (ids, variants) => {
    assembly = {
      ...assembly,
      precedence: (assembly.precedence || [])
        .filter(pair => !ids.includes(pair[0])
          && !ids.includes(pair[1])),
      movable: [...(assembly.movable || []), { ids, variants }],
    }
  }
  const first = chunks[0], firstText = textOf(first)
  const restAfterFirst = chunks.slice(1)
    .map(c => c.text || '').join(' ')
  const restBoundary30 = /;|:|\.\s+[A-Z]/.test(restAfterFirst)
  // --- On balance / Overall mở đầu ---
  if (/^(on balance|overall|all things considered),?$/i.test(firstText)
      && !movableIds30().includes(first.id)
      && !restBoundary30 && hasFinite30(restAfterFirst)) {
    const bare = lowerFirst(firstText.replace(/,\s*$/, ''))
    addGroup30([first.id], { [first.id]: {
      initial: firstText.endsWith(',') ? firstText : `${firstText},`,
      medial: `${bare},`,
      final: `, ${bare}`,
    } })
  }
  // --- For example / For instance trần mở đầu (round 34) ---
  // Data khai movable cho 531/552 mảnh For example mở đầu; 21 ca
  // còn lại cùng hình (linker trần + mệnh đề chính) nên suy movable
  // như overall: medial sau chủ ngữ và final đều tự nhiên, checker
  // vẫn từ chối for example trước while/although tương phản.
  if (/^(for example|for instance),?$/i.test(firstText)
      && !movableIds30().includes(first.id)
      && hasFinite30(restAfterFirst)) {
    const bare = lowerFirst(firstText.replace(/,\s*$/, ''))
    addGroup30([first.id], { [first.id]: {
      initial: firstText.endsWith(',') ? firstText : `${firstText},`,
      medial: `${bare},`,
      final: `, ${bare}`,
    } })
  }
  // --- Cụm giới từ / despite / without / with ở đầu câu ---
  const ppHead30 = /^(after|before|during|over|at|in|for|within|across|under|between|among|despite|without|with)\b/i
      .test(firstText)
    || (/^to\s+[a-z]+\b/i.test(firstText)
      && BASE_VERBS.has(complementTokens(firstText)[1] || ''))
  if (ppHead30 && !movableIds30().includes(first.id)
      && /,\s*$/.test(firstText)
      && ['prepositional_phrase', 'adverbial'].includes(first.role)
      && complementTokens(firstText).length <= 10
      && !/^(in my view|in conclusion|in summary|in practice|on this view|for these reasons|for example|for instance|beyond)\b/i
        .test(firstText)
      && !/\b(for example|for instance|however|nevertheless)\b/i
        .test(firstText)
      && !restBoundary30 && hasFinite30(restAfterFirst)
      && !/\b(while|whereas)\b/i.test(restAfterFirst)
      && !/,\s*but\b/i.test(restAfterFirst)
      && !(/^with\b/i.test(firstText)
        && /\bwithout\s+[a-z]+ing\b/i.test(restAfterFirst))
      && !isListCutChunk(first, chunks[1],
        chunks.slice(2, 5).map(c => c.text).join(' '))) {
    addGroup30([first.id], { [first.id]: {
      initial: firstText,
      final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}`,
    } })
  }
  // --- Mệnh đề when hoàn chỉnh ở đầu câu ---
  if (/^when\b/i.test(firstText) && !movableIds30().includes(first.id)
      && /,\s*$/.test(firstText) && hasFinite30(firstText)
      && !restBoundary30 && hasFinite30(restAfterFirst)
      && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
        .test(restAfterFirst)
      && !isListCutChunk(first, chunks[1],
        chunks.slice(2, 5).map(c => c.text).join(' '))) {
    addGroup30([first.id], { [first.id]: {
      initial: firstText,
      final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}`,
    } })
  }
  // Mệnh đề when bị cắt hai mảnh ở đầu câu ("When stars engage in
  // drug" + "use, violence, or unethical behaviour without
  // consequences,"): nhóm hai mảnh xuống cuối khi mảnh đầu không
  // chứa dấu phẩy + chủ ngữ mệnh đề chính và mảnh thứ hai không
  // chứa động từ hữu hạn của mệnh đề chính.
  if (/^when\b/i.test(firstText) && chunks.length >= 3
      && !movableIds30().includes(first.id)
      && !movableIds30().includes(chunks[1].id)
      && !firstText.includes(',')
      && /,\s*$/.test(textOf(chunks[1]))
      && !hasFinite30(textOf(chunks[1]))) {
    const combined30 = `${firstText} ${textOf(chunks[1])}`
    const rest30 = chunks.slice(2).map(c => c.text || '').join(' ')
    if (hasFinite30(combined30) && hasFinite30(rest30)
        && !/;|:|\.\s+[A-Z]/.test(rest30)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest30)) {
      addGroup30([first.id, chunks[1].id], {
        [first.id]: { initial: firstText,
          final: `, ${lowerFirst(firstText)}` },
        [chunks[1].id]: { initial: textOf(chunks[1]),
          final: textOf(chunks[1]).replace(/,\s*$/, '') },
      })
    }
  }
  // --- Because bị cắt hai mảnh ở cuối câu (because + and…) ---
  const becauseChunk = chunks[chunks.length - 2]
  const andChunk = chunks[chunks.length - 1]
  if (becauseChunk && andChunk
      && /^because\b/i.test(textOf(becauseChunk))
      && /^and\b/i.test(textOf(andChunk))
      && !movableIds30().includes(becauseChunk.id)
      && !movableIds30().includes(andChunk.id)
      && !/,\s*$/.test(textOf(becauseChunk))
      && !isEmbeddedScopeMovable(assembly, becauseChunk.id)) {
    const rest = chunks.slice(0, -2).map(c => c.text || '').join(' ')
    const groupText = `${textOf(becauseChunk)} ${textOf(andChunk)}`
    if (!/;|:|\.\s+[A-Z]/.test(rest) && hasFinite30(rest)
        && hasFinite30(groupText)
        && !/^\s*(in conclusion|to conclude|in summary)\b/i
          .test(rest)) {
      const becauseFinal = lowerFirst(
        textOf(becauseChunk).replace(/[.\s]+$/, ''))
      const andFinal = lowerFirst(
        textOf(andChunk).replace(/[.\s]+$/, ''))
      addGroup30([becauseChunk.id, andChunk.id], {
        [becauseChunk.id]: {
          initial: upperFirst(becauseFinal), final: becauseFinal },
        [andChunk.id]: {
          initial: `${andFinal},`, final: andFinal },
      })
    }
  }
  // --- Round 31: trật tự tự nhiên derivation cũ bỏ sót ---
  const last31 = chunks[chunks.length - 1]
  const lastText31 = textOf(last31)
  const restBeforeLast31 = chunks.slice(0, -1)
    .map(c => c.text || '').join(' ')
  // While/as + mệnh đề đầy đủ ở cuối câu đưa lên đầu được khi phần
  // còn lại không có mệnh đề phụ/vế but/dấu chấm phẩy để while/as
  // dính vào đó ("while lessons can move…", "as cyclists become
  // more predictable…"). While rút gọn V-ing/tính từ không có chủ
  // ngữ riêng và as + cụm danh từ (serve as…) không suy.
  const whileAs31 = /^(while|as)\b/i.test(lastText31)
    && !movableIds30().includes(last31.id)
    && !/\binstead[.!?]?$/i.test(lastText31)
    && hasFinite30(lastText31) && hasFinite30(restBeforeLast31)
    && !/[;:]/.test(restBeforeLast31)
    && !/\b(because|although|even though|if|when|since|unless|whereas)\b/i
      .test(restBeforeLast31)
    && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
      .test(restBeforeLast31)
    && !/^while\s+(?:still\s+|not\s+|only\s+)?[a-z]+ing\b/i
      .test(lastText31)
    && !/^as\s+(?:soon|a|an|the|well|far|long|much|many)\b/i
      .test(lastText31)
    // "as evidence that…" là bổ ngữ as + NP của vị ngữ chính
    // (de99), không phải mệnh đề as có chủ ngữ riêng như
    // "as cyclists become…" / "as they involve…".
    && !/^as\s+[a-z-]+\s+(that|of)\b/i.test(lastText31)
    && !/\b(serve|serves|served|act|acts|acted|work|works|worked)\s*$/i
      .test(restBeforeLast31.trim())
  if (whileAs31) {
    const final31 = lowerFirst(lastText31.replace(/[.\s]+$/, ''))
    addGroup30([last31.id], { [last31.id]: {
      initial: `${upperFirst(final31)},`, final: final31 } })
  }
  // Admittedly/However trần mở đầu xuống cuối câu khi phần còn lại
  // là một mệnh đề chính duy nhất (discourseFinalSafe). Round 33:
  // however/admittedly/nevertheless mở đầu vẫn suy movable kể cả
  // khi phần còn lại có mệnh đề phụ/dấu chấm phẩy, vì vị trí
  // medial sau chủ ngữ/động từ là tự nhiên ("fertility and some
  // pregnancy risks, however, change with age, so…; even so,…",
  // de23); checker vẫn từ chối however cuối câu và however xếp
  // chồng trước even so ở các vị trí không tự nhiên. Round 34
  // (O2): dạng final của however chỉ được suy khi however cuối
  // câu thật sự tự nhiên (discourseFinalSafe); không thì chỉ chào
  // initial/medial.
  // Round 39 (D de71): "By contrast,"/"In contrast," trần mở đầu
  // là từ nối diễn ngôn như admittedly/for example: medial sau chủ
  // ngữ ("a non-essential flight, by contrast, is…") và final
  // ("…not take, by contrast") đều tự nhiên; dữ liệu gốc không
  // khai movable nên derivation suy như admittedly.
  const discourse31 = (firstText
    .match(/^(admittedly|however|nevertheless|by contrast|in contrast),?$/i)
    || [])[1]?.toLowerCase()
  if (discourse31 && !movableIds30().includes(first.id)
      && hasFinite30(restAfterFirst)) {
    addGroup30([first.id], { [first.id]: {
      initial: firstText.endsWith(',') ? firstText : `${firstText},`,
      // Round 32: however/admittedly chen giữa câu sau chủ ngữ
      // ("schools, however, remain…") là trật tự tự nhiên.
      medial: `${discourse31},`,
      ...(discourse31 !== 'however'
          || discourseFinalSafe(restAfterFirst)
        ? { final: `, ${discourse31}` } : {}),
    } })
  }
  // Overall/On balance mở đầu mà phần còn lại có dấu chấm phẩy/hai
  // chấm: vẫn movable, vị trí giữa câu ngay sau mệnh đề đầu (sau
  // dấu chấm phẩy/hai chấm) hoặc cuối câu đều giữ phạm vi tổng kết
  // cả câu (checker cho phép medial ở biên đó).
  if (/^(on balance|overall|all things considered),?$/i.test(firstText)
      && !movableIds30().includes(first.id)
      && hasFinite30(restAfterFirst)) {
    const bare31 = lowerFirst(firstText.replace(/,\s*$/, ''))
    addGroup30([first.id], { [first.id]: {
      initial: firstText.endsWith(',') ? firstText : `${firstText},`,
      medial: `${bare31},`,
      final: `, ${bare31}`,
    } })
  }
  // --- Round 35: adjunct cuối câu tự nhiên derivation cũ bỏ sót ---
  // Chỉ suy theo mẫu đã kiểm tay, không blanket: phần còn lại phải
  // là một mệnh đề chính duy nhất (không chấm phẩy/hai chấm, không
  // vế but, không mệnh đề phụ because/although/while/when/if để
  // adjunct dính vào đó khi đưa lên đầu), mảnh adjunct hoàn chỉnh
  // không nuốt mệnh đề nhượng bộ/lý do ở đuôi.
  const last35 = chunks[chunks.length - 1]
  const lastText35 = textOf(last35)
  const restBeforeLast35 = chunks.slice(0, -1)
    .map(c => c.text || '').join(' ')
  const addFinalAdjunct35 = () => {
    const final35 = lowerFirst(lastText35.replace(/[.\s]+$/, ''))
    addGroup30([last35.id], { [last35.id]: {
      initial: `${upperFirst(final35)},`, final: final35 } })
  }
  const restSingleMain35 = hasFinite30(restBeforeLast35)
    && !/[;:]/.test(restBeforeLast35)
    && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
      .test(restBeforeLast35)
    && !/\b(because|although|even though|while|when|if|since|unless|whereas)\b/i
      .test(restBeforeLast35)
  const adjunctTailClean35 = !/,\s*(although|even though|because|while|when|if|since|whereas|so|but)\b/i
    .test(lastText35)
  if (last35 && !movableIds30().includes(last35.id)
      && adjunctTailClean35) {
    if (/^however\s*,?$/i.test(firstText)
        && /^(as|because)\b/i.test(lastText35)
        && !/^as\s+(?:soon|a|an|the|well|far|long|much|many)\b/i
          .test(lastText35)
        && !/^as\s+[a-z-]+\s+(that|of)\b/i.test(lastText35)
        && hasFinite30(lastText35) && hasFinite30(restBeforeLast35)
        && !/[;:]/.test(restBeforeLast35)) {
      // "However, as cars remain…, I largely disagree…" /
      // "However, because it can improve…, I believe…": mệnh đề
      // lý do cuối câu đưa lên ngay sau however giữ nguyên phạm vi
      // (lý do của lập trường), derivation cũ chỉ suy as/because
      // khi chưa có nhóm movable nào nên however movable chặn mất.
      addFinalAdjunct35()
    } else if (/^so that\b/i.test(lastText35) && hasFinite30(lastText35)
        && restSingleMain35
        && !/^however\b/i.test(firstText)
        && !/\b(argue|argues|believe|believes|suggest|suggests|think|thinks|claim|claims|say|says)\s+that\b/i
          .test(restBeforeLast35)
        && !chunks.slice(0, -1).some(c => c.role === 'that_clause')) {
      // "So that an early selection decision never becomes…,
      // any selective admission should be reviewed…": mệnh đề mục
      // đích của mệnh đề chính duy nhất đưa lên đầu được; mục đích
      // lồng trong mệnh đề that của phía được quy chiếu thì không.
      addFinalAdjunct35()
    } else if (/^rather than\s+[a-z]+ing\b/i.test(lastText35)
        && restSingleMain35 && !/^however\b/i.test(firstText)
        && !/\b(more|less|better|worse|prefer|prefers|preferred)\b[^.]*\bthan\b/i
          .test(restBeforeLast35)) {
      // "Rather than singling out one, a comprehensive strategy
      // should address both sectors": rather than + V-ing là adjunct
      // lựa chọn bị loại của mệnh đề chính; so sánh more/less…than
      // trong phần còn lại thì rather than là bổ ngữ so sánh, không
      // đưa lên đầu.
      addFinalAdjunct35()
    } else if (/^rather than\s+(a|an|the|this|that)\b/i
          .test(lastText35)
        && restSingleMain35 && !/^however\b/i.test(firstText)
        && /\b(viewed|regarded|seen|described|treated|perceived)\s+as\b/i
          .test(restBeforeLast35)) {
      // "Rather than a meaningful contribution…, sport is sometimes
      // viewed as a distraction": chỉ mẫu viewed/regarded/seen as +
      // NP tương phản mới đưa rather than + NP lên đầu; rather than
      // + NP sau động từ thường (located according to needs rather
      // than the availability…) là bổ ngữ của cụm trước, không suy.
      addFinalAdjunct35()
    } else if (/^while\s+[a-z]+ing\b/i.test(lastText35)
        && restSingleMain35 && !/^however\b/i.test(firstText)
        && !chunks.slice(0, -1).some(c =>
          ['that_clause', 'concession_clause', 'subordinate_clause',
            'condition_clause', 'relative_clause'].includes(c.role))
        && !/\b(believe|believes|agree|agrees|disagree|disagrees|regard|regards|consider|considers|argue|argues)\b/i
          .test(restBeforeLast35)
        && !/\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)\b/i
          .test(restBeforeLast35)
        && (!/\b(allow|allows|allowed|help|helps|helped|enable|enables|enabled)\b/i
            .test(restBeforeLast35)
          || /^(this|that|it)\s+(allows|enables|helps)\b/i
            .test(restBeforeLast35.trim()))) {
      // "While preserving more public money…, this allows cities to
      // improve public spaces": while + V-ing bổ nghĩa cho mệnh đề
      // chính duy nhất, chủ ngữ ngầm là chủ ngữ mệnh đề chính (hoặc
      // tân ngữ của This allows/enables/helps + NP + to V). While
      // gerund trong mệnh đề that của lập trường ("I largely agree
      // that parents should allocate… while preserving…") không suy:
      // đưa lên đầu chủ ngữ ngầm thành người viết.
      addFinalAdjunct35()
    }
  }
  // --- Round 36 (D): adjunct bị cắt mảnh / xếp chồng derivation
  // cũ bỏ sót, chỉ suy theo mẫu đã kiểm tay, không blanket ---
  // - Because bị cắt hai mảnh ở cuối (because + especially/when/
  //   where/who…) sau nhượng bộ mở đầu + lập trường ngôi một
  //   ("While…, I believe … essential because they…,
  //   especially for…"; "Although…, I consider … positive
  //   because … especially / when…"; "While I acknowledge…, I
  //   largely oppose … because … even / where…"; "Although…, I
  //   believe … disadvantages, because … for people / who…")
  //   và because một mảnh cùng mẫu ("Although…, I largely
  //   disagree that…, because family needs vary…"): cả khối
  //   because đưa lên xếp chồng sau nhượng bộ được, như ca khai
  //   sẵn hai nhóm movable. Because lồng trong mệnh đề that của
  //   phía quy chiếu (isEmbeddedScopeMovable) không suy.
  // - Because + when/where ở cuối mệnh đề chính duy nhất
  //   ("Parents should not be punished … because adolescents …
  //   seeking help / when a teenager…"; "That predictability
  //   makes … easier because a setback … change / where the
  //   household…"): khối because+when/where đưa lên đầu được.
  // - If + and ở cuối ("Limited flexibility can accommodate …
  //   if the hours … are recorded / and the exception stays
  //   temporary"): khối if+and đưa lên đầu được.
  // - Without … particularly + when ("can consume attention
  //   without improving understanding, particularly / when new
  //   information…"): without+particularly+when là một khối;
  //   when đưa đi một mình bỏ rơi particularly (checker từ chối).
  // - When ở cuối bổ ngữ lập trường ("I largely agree that
  //   fathers should be entitled to time off work when a child
  //   is born"): when đưa lên đầu giữ nguyên phạm vi thời gian.
  // - While I acknowledge mở đầu mà phần còn lại có mệnh đề độc
  //   lập sau dấu chấm phẩy ("While I acknowledge…, I largely
  //   disagree … provision; I favour targeted support … where…"):
  //   while đứng giữa ngay sau dấu chấm phẩy, trước mệnh đề độc
  //   lập thứ hai, là nhượng bộ cho cả lập trường (checker vẫn
  //   từ chối while xuống cuối sau dấu chấm phẩy).
  // - If đứng sau for example, trước chủ ngữ ("For example, if
  //   shipping is disrupted, a country … can continue supplying
  //   … while imports are delayed"): if medial sau mệnh đề
  //   chính, trước while, là điều kiện của mệnh đề chính.
  {
    const head36 = text => (String(text || '').trim()
      .match(/^(although|even though|while|when|where|who|which|because|if|especially|without|and)\b/i)
      || [])[1]?.toLowerCase() || ''
    const blockVariants36 = ids => {
      const variants = {}
      ids.forEach((id, i) => {
        const text = textOf(chunks.find(c => c.id === id))
        const bare = text.replace(/[.\s]+$/, '')
        const lower = lowerFirst(bare)
        variants[id] = {
          initial: i === 0
            ? `${upperFirst(bare)}${bare.endsWith(',') ? '' : ','}`
            : `${bare}${i === ids.length - 1 && !bare.endsWith(',')
              ? ',' : ''}`,
          medial: `${lower}${lower.endsWith(',') ? '' : ','}`,
          final: i === 0 ? lower : bare,
        }
      })
      return variants
    }
    const mainClean36 = text => hasFinite30(text)
      && !/[;:]/.test(text)
      && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(text)
    const last36 = chunks[chunks.length - 1]
    const prev36 = chunks[chunks.length - 2]
    // Without … particularly + when/where/if: thay nhóm when
    // một mảnh đã suy/khai bằng khối without+when.
    if (last36 && prev36
        && ['when', 'where', 'if'].includes(head36(textOf(last36)))
        && /^without\b/i.test(textOf(prev36))
        && /\b(particularly|especially)\s*,?$/i.test(textOf(prev36))
        && !movableIds30().includes(prev36.id)
        && mainClean36(chunks.slice(0, -2)
          .map(c => c.text || '').join(' '))) {
      assembly = { ...assembly,
        movable: (assembly.movable || []).filter(group =>
          !(group?.ids || []).includes(last36.id)) }
      addGroup30([prev36.id, last36.id],
        blockVariants36([prev36.id, last36.id]))
    }
    // Khối because ở cuối câu (một mảnh hoặc because + mảnh
    // tiếp nối especially/when/where/who/which).
    const becauseAt36 = chunks.findIndex((c, i) =>
      head36(textOf(c)) === 'because'
      && i >= 2 && i >= chunks.length - 2)
    if (becauseAt36 >= 2) {
      const blockIds36 = chunks.slice(becauseAt36).map(c => c.id)
      const continuation36 = chunks[becauseAt36 + 1]
        ? head36(textOf(chunks[becauseAt36 + 1])) : ''
      const main36 = chunks.slice(0, becauseAt36)
        .map(c => c.text || '').join(' ')
      const concessionFirst36 = ['although', 'even though', 'while']
          .includes(head36(firstText))
        && movableIds30().includes(first.id)
      const stanceMain36 = /\bI\s+(?:largely\s+|completely\s+|firmly\s+)?(believe|consider|agree|disagree|oppose|support|regard|favour|favor)\b/i
        .test(main36)
      const stacked36 = concessionFirst36 && stanceMain36
        && mainClean36(main36)
        && ['', 'especially', 'when', 'where', 'who', 'which']
          .includes(continuation36)
      const becauseWhenWhere36 = ['when', 'where']
          .includes(continuation36)
        && mainClean36(main36)
        && !/\b(although|even though|while|if|unless|whereas)\b/i
          .test(main36)
        && !/\b(believe|believes|agree|agrees|disagree|disagrees|argue|argues|claim|claims|think|thinks|consider|considers|regard|regards)\s+that\b/i
          .test(main36)
      if ((stacked36 || becauseWhenWhere36)
          && !blockIds36.some(id => movableIds30().includes(id))
          && hasFinite30(textOf(chunks[becauseAt36]))
          && !isEmbeddedScopeMovable(assembly,
            chunks[becauseAt36].id)) {
        addGroup30(blockIds36, blockVariants36(blockIds36))
      }
    }
    // If + and ở cuối câu.
    if (prev36 && last36 && head36(textOf(prev36)) === 'if'
        && /^and\b/i.test(textOf(last36))
        && last36.role === 'main_clause'
        && !movableIds30().includes(prev36.id)
        && !movableIds30().includes(last36.id)
        && mainClean36(chunks.slice(0, -2)
          .map(c => c.text || '').join(' '))
        && hasFinite30(textOf(prev36))
        && hasFinite30(textOf(last36))) {
      addGroup30([prev36.id, last36.id],
        blockVariants36([prev36.id, last36.id]))
    }
    // When ở cuối bổ ngữ lập trường agree/disagree that…
    if (last36 && head36(textOf(last36)) === 'when'
        && !movableIds30().includes(last36.id)
        && /^\s*I\s+(?:largely\s+|completely\s+|firmly\s+)?(agree|disagree)\s+that\b/i
          .test(restBeforeLast35)
        && mainClean36(restBeforeLast35)
        && !/\b(even|especially)\s*,?$/i
          .test(textOf(prev36 || {}))
        && hasFinite30(textOf(last36))) {
      addGroup30([last36.id], blockVariants36([last36.id]))
    }
    // While I acknowledge mở đầu, mệnh đề độc lập sau dấu chấm
    // phẩy ở phần còn lại.
    if (/^while\s+I\s+acknowledge\s+that\b/i.test(firstText)
        && /,\s*$/.test(firstText)
        && !movableIds30().includes(first.id)
        && chunks.slice(1).some(c => /;\s*$/.test(textOf(c)))
        && chunks.slice(1).some(c => c.role === 'main_clause')
        && hasFinite30(restAfterFirst)) {
      addGroup30([first.id], blockVariants36([first.id]))
    }
    // If sau for example/however/overall, trước chủ ngữ mệnh đề
    // chính, mệnh đề while/although ở cuối câu.
    const ifChunk36 = chunks[1]
    if (ifChunk36 && head36(textOf(ifChunk36)) === 'if'
        && /^(for example|for instance|however|overall|on balance),?$/i
          .test(firstText)
        && /,\s*$/.test(textOf(ifChunk36))
        && !movableIds30().includes(ifChunk36.id)
        && chunks[2]?.role === 'subject_np'
        && ['while', 'although', 'even though']
          .includes(head36(textOf(last36)))
        && mainClean36(chunks.slice(2)
          .map(c => c.text || '').join(' '))
        && hasFinite30(textOf(ifChunk36))) {
      addGroup30([ifChunk36.id], blockVariants36([ifChunk36.id]))
    }
  }
  // --- Round 37 (D minor): trật tự tự nhiên derivation cũ bỏ sót,
  // chỉ suy theo mẫu đã kiểm tay, không blanket ---
  // - "More importantly," mở đầu chen giữa câu sau chủ ngữ
  //   ("companies, more importantly, should not be burdened…",
  //   #7) là tự nhiên; xuống cuối câu phạm vi nhấn mạnh dính vào
  //   mệnh đề cuối nên không chào dạng final (checker từ chối).
  // - Mệnh đề even when/even if/whereas/where hoàn chỉnh ở cuối
  //   câu đưa lên đầu được khi phần còn lại là một mệnh đề chính
  //   duy nhất (#8 even when, #24 where, #29 whereas — nhất quán
  //   với whereas movable đã khai ở ca khác). Where là mệnh đề
  //   quan hệ bổ nghĩa cho danh từ ngay trước ("a place where…")
  //   thì không suy: mảnh trước phải là bổ ngữ/cụm động từ đã
  //   trọn, không phải danh từ đầu cụm chờ mệnh đề quan hệ.
  // - Even though bị cắt mảnh ở cuối câu (even though … show +
  //   that-clause #11; even though … + and NP + where-relative
  //   #20): cả khối even though đưa lên đầu được, phần còn lại
  //   là mệnh đề chính (kèm because lý do cố định ở #11 vẫn giữ
  //   phạm vi sau mệnh đề chính).
  // - When bị cắt hai mảnh giữa câu (when … + and NP; + mệnh đề
  //   độc lập sau dấu chấm phẩy, #25): khối when đưa lên đầu
  //   được; vị trí gốc giữa câu trước mệnh đề chấm phẩy giữ
  //   nguyên, xuống cuối sau mệnh đề chấm phẩy thì when dính
  //   vào mệnh đề đó nên checker từ chối.
  {
    const head37 = text => (String(text || '').trim()
      .match(/^(even though|even when|even if|whereas|where|when|because|although|while|if)\b/i)
      || [])[1]?.toLowerCase() || ''
    const blockVariants37 = ids => {
      const variants = {}
      ids.forEach((id, i) => {
        const text = textOf(chunks.find(c => c.id === id))
        // Round 40 integrator: regex phải là /[.\s]+$/ một
        // escape; bản hai escape ăn chữ s cuối ("choices."
        // -> "choice") ở variant de148.
        const bare = text.replace(/[.\s]+$/, '')
        const lower = lowerFirst(bare)
        variants[id] = {
          initial: i === 0
            ? `${upperFirst(bare.replace(/;\s*$/, ','))}${
              /[,;]\s*$/.test(bare) ? '' : ','}`
            : `${bare.replace(/;\s*$/, ',')}${
              i === ids.length - 1 && !/[,;]\s*$/.test(bare)
                ? ',' : ''}`,
          medial: `${lower.replace(/;\s*$/, ',')}${
            /[,;]\s*$/.test(lower) ? '' : ','}`,
          final: i === 0
            ? lower.replace(/[,;]\s*$/, '')
            : bare.replace(/[,;]\s*$/, ''),
        }
      })
      return variants
    }
    const mainClean37 = text => hasFinite30(text)
      && !/[;:]/.test(text)
      && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(text)
    // More importantly mở đầu: medial sau chủ ngữ.
    if (/^more importantly,?$/i.test(firstText)
        && !movableIds30().includes(first.id)
        && hasFinite30(restAfterFirst)
        && !/[;:]/.test(restAfterFirst)) {
      addGroup30([first.id], { [first.id]: {
        initial: firstText.endsWith(',') ? firstText
          : `${firstText},`,
        medial: 'more importantly,',
      } })
    }
    // Even when/even if/whereas/where một mảnh ở cuối câu.
    const last37 = chunks[chunks.length - 1]
    const lastText37 = textOf(last37)
    const restBeforeLast37 = chunks.slice(0, -1)
      .map(c => c.text || '').join(' ')
    const prev37 = chunks[chunks.length - 2]
    if (last37 && !movableIds30().includes(last37.id)
        && ['even when', 'even if', 'whereas', 'where']
          .includes(head37(lastText37))
        && hasFinite30(lastText37)
        && mainClean37(restBeforeLast37)
        && !/\b(because|although|even though|while|when|if|since|unless|whereas)\b/i
          .test(restBeforeLast37)
        && !/,\s*(although|even though|because|while|when|if|since|whereas|so|but)\b/i
          .test(lastText37)
        && !isEmbeddedScopeMovable(assembly, last37.id)
        // Where là bổ ngữ của động từ chính ("change where
        // people spend their time") không phải adjunct.
        && !(head37(lastText37) === 'where'
          && (last37.role === 'complement'
            || prev37?.role === 'verb_phrase'))
        // Where quan hệ sau danh từ đầu cụm ("a town where…",
        // "the place where…") không phải adjunct đưa lên đầu.
        && !(head37(lastText37) === 'where'
          && (prev37?.role === 'subject_np'
            || /\b(place|town|city|area|region|country|school|home|house|room|building|site|centre|center|environment|context|situation|case|point|stage|level|way|manner|world|society|era|age|economy|market|system|industry|sector)\s*$/i
              .test(textOf(prev37)))
          // "live in a highly connected world where…": where bổ
          // nghĩa cho danh từ trong cụm giới từ cuối mệnh đề
          // chính, đưa lên đầu đổi thành điều kiện/nơi chốn.
          || (head37(lastText37) === 'where'
            && prev37?.role === 'prepositional_phrase'))) {
      addGroup30([last37.id], blockVariants37([last37.id]))
    }
    // Even though bị cắt mảnh: khối từ mảnh even though tới hết
    // câu, các mảnh tiếp nối là that-clause / and NP / mệnh đề
    // quan hệ where-who-which / and + mệnh đề.
    const evenThoughAt37 = chunks.findIndex((c, i) =>
      head37(textOf(c)) === 'even though' && i >= 1
      && i >= chunks.length - 3)
    if (evenThoughAt37 >= 1) {
      const block37 = chunks.slice(evenThoughAt37)
      const blockIds37 = block37.map(c => c.id)
      const rest37 = chunks.slice(0, evenThoughAt37)
        .map(c => c.text || '').join(' ')
      const continuation37 = block37.slice(1).every(c =>
        ['that_clause', 'relative_clause'].includes(c.role)
        || /^(and|where|who|which|that)\b/i.test(textOf(c)))
      if (block37.length >= 2 && continuation37
          && !blockIds37.some(id => movableIds30().includes(id))
          && hasFinite30(block37.map(c => c.text || '').join(' '))
          && mainClean37(rest37)
          && !isEmbeddedScopeMovable(assembly,
            block37[0].id)) {
        addGroup30(blockIds37, blockVariants37(blockIds37))
      }
    }
    // When bị cắt hai mảnh giữa câu trước mệnh đề chấm phẩy.
    for (let i = 1; i + 2 < chunks.length; i++) {
      const whenChunk37 = chunks[i]
      const andChunk37 = chunks[i + 1]
      const semiChunk37 = chunks[i + 2]
      if (head37(textOf(whenChunk37)) !== 'when'
          || movableIds30().includes(whenChunk37.id)
          || movableIds30().includes(andChunk37.id)) continue
      if (!/^and\b/i.test(textOf(andChunk37))
          || !/;\s*$/.test(textOf(andChunk37))
          || semiChunk37.role !== 'main_clause'
          || hasFinite30(textOf(andChunk37))) continue
      const rest37 = chunks.slice(0, i)
        .map(c => c.text || '').join(' ')
      if (!mainClean37(rest37)
          || !hasFinite30(textOf(whenChunk37))) continue
      addGroup30([whenChunk37.id, andChunk37.id],
        blockVariants37([whenChunk37.id, andChunk37.id]))
      break
    }
  }
  // --- Round 38 (D #13 de22): adjunct phân từ V-ing kết quả ở
  // cuối câu đưa lên đầu được theo mẫu đã kiểm tay, không
  // blanket mọi cụm V-ing cuối câu: "Effective rehabilitation
  // can provide a more realistic lawful pathway after a
  // sentence, reducing some pressures that contribute to
  // reoffending" -> "Reducing some pressures…, effective
  // rehabilitation can provide…". Chỉ suy khi phần còn lại là
  // một mệnh đề chính duy nhất có modal + động từ từ vựng, chủ
  // ngữ mệnh đề chính kiểm soát gerund (không bị động, không
  // động từ kiểm soát tân ngữ allow/help/enable/leave/force/
  // make/let/require/encourage, không mệnh đề that của phía
  // quy chiếu, không vế but/chấm phẩy/mệnh đề phụ để adjunct
  // dính vào đó), mảnh adjunct là động từ phân từ chuyển tác
  // kết quả có tân ngữ (reducing/improving/giving/making/
  // leaving/helping/creating/turning/taking…), không phải
  // including/rather than/by + V-ing, danh từ V-ing trong danh
  // sách (coaching and travel, pricing and customer service)
  // hay adjunct nuốt mệnh đề phụ ở đuôi (", even while…").
  {
    const last38 = chunks[chunks.length - 1]
    const lastText38 = textOf(last38)
    const prev38 = chunks[chunks.length - 2]
    const rest38 = chunks.slice(0, -1).map(c => c.text || '').join(' ')
    const adjunctVerb38 = (lastText38.match(/^([a-z]+ing)\b/i)
      || [])[1]?.toLowerCase() || ''
    const RESULTATIVE_ING38 = new Set(['reducing', 'improving',
      'increasing', 'lowering', 'raising', 'giving', 'allowing',
      'making', 'leaving', 'helping', 'building', 'delaying',
      'gaining', 'creating', 'turning', 'sharing', 'reaching',
      'pushing', 'taking', 'stopping', 'using', 'developing',
      'facilitating', 'preventing', 'encouraging', 'promoting',
      'ensuring', 'supporting', 'protecting', 'strengthening',
      'weakening', 'expanding', 'extending', 'broadening',
      'deepening', 'widening', 'narrowing', 'sharpening',
      'saving', 'spending', 'paying', 'buying', 'selling',
      'using', 'working', 'living', 'studying', 'learning',
      'teaching', 'attending', 'joining', 'moving', 'changing',
      'growing', 'falling', 'rising', 'becoming', 'remaining',
      'staying', 'continuing', 'starting', 'finishing',
      'completing', 'following', 'leading', 'bringing',
      'sending', 'receiving', 'expecting', 'preferring',
      'wanting', 'needing', 'requiring', 'involving',
      'including', 'containing', 'covering', 'serving',
      'showing', 'proving', 'revealing', 'indicating',
      'suggesting', 'arguing', 'believing', 'considering',
      'regarding', 'seeing', 'finding', 'thinking', 'claiming',
      'asserting', 'saying', 'stressing', 'demonstrating',
      'reflecting', 'representing', 'forming', 'playing',
      'performing', 'carrying', 'conducting', 'pursuing',
      'seeking', 'searching', 'deserving', 'fearing',
      'respecting', 'advancing', 'recording', 'highlighting',
      'rescuing', 'relaying', 'withdrawing', 'navigating',
      'amplifying', 'annoying', 'acknowledging', 'observing',
      'noticing', 'spotting', 'endangering', 'refining',
      'restoring', 'deterring', 'combining', 'negotiating',
      'sponsoring', 'driving', 'suiting', 'justifying',
      'allocating', 'drawing', 'repeating', 'speaking',
      'awaiting', 'writing', 'arriving', 'inspecting',
      'coming', 'looking', 'outweighing', 'lacking',
      'exposing', 'differing', 'forcing', 'damaging',
      'concerning', 'showcasing', 'triggering', 'obscuring',
      'testing', 'rewarding', 'engaging', 'emerging',
      'occurring', 'persisting', 'coordinating', 'enforcing',
      'reviewing', 'resolving', 'restricting', 'retaining',
      'retiring', 'visiting', 'volunteering', 'wasting',
      'watching', 'wearing', 'weighing', 'widening',
      'punishing', 'banning', 'tightening', 'avoiding',
      'addressing', 'meeting', 'facing', 'handling',
      'managing', 'offering', 'delivering', 'achieving',
      'losing', 'keeping', 'holding', 'cutting', 'checking',
      'verifying', 'identifying'])
    // Danh từ V-ing/danh sách và adjunct không chuyển tác bị loại
    // khỏi tập trên ở bước kiểm tra tân ngữ dưới đây; including
    // luôn bị loại vì phạm vi bao hàm không đưa lên đầu được.
    if (last38 && prev38 && !movableIds30().includes(last38.id)
        && last38.role === 'adverbial'
        && RESULTATIVE_ING38.has(adjunctVerb38)
        && adjunctVerb38 !== 'including'
        && /,\s*$/.test(textOf(prev38))
        && complementTokens(lastText38).length >= 3
        && !['and', 'or'].includes(complementTokens(lastText38)[1] || '')
        && !/^(including|rather|by|being|having)\b/i.test(lastText38)
        && !/,\s*(even while|while|although|because|when|if|since|whereas|so|but)\b/i
          .test(lastText38)
        && !/\binstead[.!?]?$/i.test(lastText38)
        && hasFinite30(rest38)
        && !/[;:]/.test(rest38)
        && !/\b(because|although|even though|while|when|if|since|unless|whereas)\b/i
          .test(rest38)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest38)
        && chunks.slice(0, -1).some(c => c.role === 'subject_np')
        && !chunks.slice(0, -1).some(c => c.role === 'that_clause')
        && /\b(can|could|may|might|should|will|would|must)\s+(?:\w+ly\s+)?[a-z]+\b/i
          .test(rest38)
        && !/\b(is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)\b/i
          .test(rest38)
        && !/\b(allow|allows|allowed|help|helps|helped|enable|enables|enabled|leave|leaves|left|force|forces|forced|make|makes|made|let|lets|require|requires|required|encourage|encourages|encouraged)\b/i
          .test(rest38)
        && !/\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\s+that\b/i
          .test(rest38)) {
      const final38 = lowerFirst(lastText38.replace(/[.\s]+$/, ''))
      addGroup30([last38.id], { [last38.id]: {
        initial: `${upperFirst(final38)},`, final: final38 } })
    }
  }
  // Although/even though medial trước because ("I regard the trend
  // as mainly positive, although … needs careful handling, because
  // the search connects generations") cần dạng medial có dấu phẩy
  // đóng; dạng final/chunk gốc mang dấu chấm kết câu ở giữa câu.
  // Round 36: while nhượng bộ medial trước because, while sau
  // dấu chấm phẩy và when/if medial (mẫu #12/#46/#50/#57) cũng
  // cần dạng medial hạ chữ hoa + dấu phẩy đóng như vậy.
  if ((assembly.movable || []).length) {
    assembly = { ...assembly, movable: assembly.movable.map(group => {
      const ids = group?.ids || []
      if (ids.length !== 1) return group
      const text = String(chunks.find(c => c.id === ids[0])?.text || '')
        .trim()
      if (!/^(although|even though|while|when|if)\b/i.test(text)) {
        return group
      }
      const form = (group.variants || group.forms)?.[ids[0]]
      if (!form || form.medial || !(form.final || form.end)) return group
      const medial = `${String(form.final || form.end)
        .replace(/^\s*,\s*/, '').replace(/[.\s]+$/, '')},`
      const variants = { ...(group.variants || group.forms),
        [ids[0]]: { ...form, medial } }
      return group.variants ? { ...group, variants }
        : { ...group, forms: variants }
    }) }
  }
  // Nhóm movable kết thúc bằng instead bị bỏ rơi khi chuyển vị trí:
  // loại cả nhóm suy diễn ở các bước trên (de134 without…instead,
  // de81 while…instead).
  if ((assembly.movable || []).length) {
    const kept31 = assembly.movable.filter(group => {
      const text = (group?.ids || [])
        .map(id => chunks.find(c => c.id === id)?.text || '')
        .join(' ').trim()
      return !/\binstead[.!?]?$/i.test(text)
    })
    if (kept31.length !== assembly.movable.length) {
      assembly = { ...assembly, movable: kept31 }
    }
  }
  // Nhóm mệnh đề phụ suy diễn ở các bước trên không được chào
  // lên đầu câu In conclusion/To conclude/In summary (checker
  // conclusionMarkerStranded từ chối "Because…, in conclusion,
  // I agree…"): lọc đúng lớp đó ở cuối derivation, không áp toàn
  // bộ rejectListCutMovable lên nhóm suy diễn (because của lập
  // trường người viết vẫn movable dù isEmbeddedScopeMovable coi
  // nó lồng trong bổ ngữ believe).
  if (/^\s*(in conclusion|to conclude|in summary|to sum up)\b/i
        .test(firstText) && (assembly.movable || []).length) {
    const kept34 = assembly.movable.filter(group => {
      const ids = group?.ids || []
      if (ids.includes(first.id)) return true
      const text = ids.map(id =>
        chunks.find(c => c.id === id)?.text || '').join(' ').trim()
      return !/^(although|even though|even if|because|since|when|while|if|unless|whereas|as)\b/i
        .test(text)
    })
    if (kept34.length !== assembly.movable.length) {
      assembly = { ...assembly, movable: kept34 }
    }
  }
  // Round 38 (D #18): lọc cuối cùng lớp mệnh đề phụ gộp vế and
  // là mệnh đề chính (xem deadMovable) trên cả nhóm suy diễn ở
  // các bước trên — derivation while/because cuối câu từng suy
  // lại đúng mảnh vừa bị rejectListCutMovable loại (de98 while
  // continuing…, and restaurants may adapt…).
  if ((assembly.movable || []).length) {
    const kept38 = assembly.movable.filter(group => {
      const text = (group?.ids || [])
        .map(id => chunks.find(c => c.id === id)?.text || '')
        .join(' ').trim()
      if (!/^(while|because|although|even though|if|when|since|unless|whereas)\b/i
            .test(text)) return true
      const andMain38 = text.match(
        /^(.+?),\s+and\s+((?:[a-z][a-z'-]*\s+){0,3}?)(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had)\b/i)
      if (!andMain38) return true
      const completeSub38 =
        /\b(can|could|should|will|would|may|might|must|shall|cannot|is|are|was|were|has|have|had)\b/i
          .test(andMain38[1])
        || /^(while|when|although|though)\s+(?:still\s+|not\s+|only\s+)?[a-z]+ing\b/i
          .test(andMain38[1].trim())
      return !(completeSub38
        && andMain38[2].trim().split(/\s+/).filter(Boolean).length >= 1
        && !/^(also|then|therefore|thus|consequently|however|nevertheless)\b/i
          .test(andMain38[2].trim()))
    })
    if (kept38.length !== assembly.movable.length) {
      assembly = { ...assembly, movable: kept38 }
    }
  }
  // --- Round 41 (D): adjunct while/once/if/rather-than derivation
  // cũ bỏ sót, chỉ suy theo mẫu đã kiểm tay, không blanket ---
  {
    const last41 = chunks[chunks.length - 1]
    const lastText41 = textOf(last41)
    const rest41 = chunks.slice(0, -1).map(c => c.text || '').join(' ')
    const movableNow41 = movableIds30()
    // Khối while ở cuối bị cắt hai mảnh ("while others argue" +
    // "that it can lead…", "while dramatised films can illustrate
    // them" + "but require checks…"): cả khối đưa lên đầu giữ
    // nguyên tương phản; phần còn lại không chấm phẩy/hai chấm/vế
    // but để while dính vào đó.
    if (chunks.length >= 4 && !movableNow41.length) {
      const a41 = chunks[chunks.length - 2], b41 = last41
      const aText41 = textOf(a41)
      const restBlock41 = chunks.slice(0, -2)
        .map(c => c.text || '').join(' ')
      if (/^while\b/i.test(aText41)
          && !/^while\s+[a-z]+ing\b/i.test(aText41)
          && !/[;:]/.test(`${aText41} ${lastText41}`)
          && ['concession_clause', 'subordinate_clause', 'adverbial']
            .includes(a41.role)
          && /^(that|but)\b/i.test(lastText41)
          && ['that_clause', 'verb_phrase', 'main_clause']
            .includes(b41.role)
          && hasFinite30(`${aText41} ${lastText41}`)
          && hasFinite30(restBlock41)
          && !/[;:]/.test(restBlock41)
          && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
            .test(restBlock41)
          && !/\binstead[.!?]?$/i.test(lastText41)) {
        addGroup30([a41.id, b41.id], {
          [a41.id]: { initial: upperFirst(aText41),
            final: lowerFirst(aText41) },
          [b41.id]: {
            initial: `${lastText41.replace(/[.\s]+$/, '')},`,
            final: lowerFirst(lastText41.replace(/[.\s]+$/, '')) },
        })
      }
    }
    // Once mở đầu hoàn chỉnh xuống cuối ("Once an opportunity
    // exists, hard work… do… once an opportunity exists") và once
    // cuối câu đầy đủ đưa lên đầu; phần còn lại một mệnh đề chính.
    if (!movableIds30().length && /^once\b/i.test(firstText)
        && /,\s*$/.test(firstText)
        && (hasFinite30(firstText)
          || /\b(exists|exist|arises|arise|occurs|occur|begins|begin|ends|end)\b/i
            .test(firstText))
        && hasFinite30(restAfterFirst)
        && !/[;:]/.test(restAfterFirst)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
          .test(restAfterFirst)
        && !isListCutChunk(first, chunks[1],
          chunks.slice(2, 5).map(c => c.text).join(' '))) {
      addGroup30([first.id], { [first.id]: {
        initial: firstText,
        final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}` } })
    } else if (!movableIds30().includes(last41.id)
        && /^once\b/i.test(lastText41)
        && (hasFinite30(lastText41)
          || /\b(exists|exist|arises|arise|occurs|occur|begins|begin|ends|end)\b/i
            .test(lastText41))
        && hasFinite30(rest41) && !/[;:]/.test(rest41)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest41)
        && !/\b(because|although|while|when|if|since|unless|whereas)\b/i
          .test(rest41)) {
      const finalOnce41 = lowerFirst(lastText41.replace(/[.\s]+$/, ''))
      addGroup30([last41.id], { [last41.id]: {
        initial: `${upperFirst(finalOnce41)},`, final: finalOnce41 } })
    }
    // Rather than + NP sau depend/rely/focus on đưa lên đầu
    // ("Rather than maximum physical strength, many duties depend
    // on judgement…"); rather than + NP sau động từ thường khác là
    // bổ ngữ của cụm trước, không suy (giữ quy tắc round 35).
    if (!movableIds30().includes(last41.id)
        && /^rather than\s+(?!.*\b[a-z]+ing\b)/i.test(lastText41)
        && !/^rather than\s+[a-z]+ing\b/i.test(lastText41)
        && /\b(depend|depends|rely|relies|focus|focuses|concentrate|concentrates)\s+on\b/i
          .test(rest41)
        && !/\b(because|although|while|when|if|since|unless|whereas|argue|argues|believe|believes|claim|claims)\b[^.]*\b(depend|depends|rely|relies|focus|focuses|concentrate|concentrates)\s+on\b/i
          .test(rest41)
        && hasFinite30(rest41) && !/[;:]/.test(rest41)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest41)
        && !/\b(more|less|better|worse|prefer|prefers|preferred)\b[^.]*\bthan\b/i
          .test(rest41)) {
      const finalRt41 = lowerFirst(lastText41.replace(/[.\s]+$/, ''))
      // Dạng medial cần dấu phẩy đóng cụm trước chủ ngữ chính
      // ("By filtering…, rather than brand image, shoppers…");
      // thiếu phẩy là garden-path (integrator hand-sample).
      addGroup30([last41.id], { [last41.id]: {
        initial: `${upperFirst(finalRt41)},`,
        medial: `${finalRt41},`, final: finalRt41 } })
    }
    // Rather than + V-ing cuối câu sau mệnh đề độc lập chấm phẩy +
    // lập trường ngôi một ("…core subjects; rather than making it
    // a separate subject, I therefore favour…"): chỉ vị trí medial
    // ngay sau chấm phẩy giữ phạm vi; đưa lên đầu toàn câu dính
    // vào vế đầu nên không chào dạng initial.
    if (!movableIds30().includes(last41.id)
        && /^rather than\s+[a-z]+ing\b/i.test(lastText41)
        && chunks.length >= 4) {
      const main41 = chunks[chunks.length - 2]
      const beforeMain41 = chunks.slice(0, -2)
        .map(c => c.text || '').join(' ')
      if (main41.role === 'main_clause'
          && /^I\s+(therefore\s+|largely\s+|firmly\s+|completely\s+)?(favour|favor|agree|disagree|believe|consider|support|oppose|prefer)\b/i
            .test(textOf(main41))
          && /;\s*$/.test(beforeMain41.trim())
          && hasFinite30(beforeMain41)) {
        const finalRt41 = lowerFirst(lastText41.replace(/[.\s]+$/, ''))
        addGroup30([last41.id], { [last41.id]: {
          medial: `${finalRt41},`, final: finalRt41 } })
      }
    }
  }
  // --- REOPEN C26: trật tự tự nhiên derivation cũ bỏ sót, chỉ
  // suy theo mẫu giữ nguyên phạm vi đã quét + đọc tay toàn corpus:
  // (1) however cuối câu sau mệnh đề chính + mệnh đề lý do
  // because/since/as (However, I largely disagree…, as cars
  // remain… -> …, however): however tương phản cả lập trường
  // kèm lý do. Dấu chấm phẩy/hai chấm, vế but, nhượng bộ/điều
  // kiện ở cuối hoặc overall cuối câu thì however dính vào mệnh
  // đề gần nhất nên không chào dạng final (checker cùng mẫu).
  // (2) "it is argued/claimed,…" chen giữa đưa lên đầu câu
  // (Pupils…, it is argued, ought… -> It is argued, pupils…
  // ought…): quy chiếu giữ nguyên.
  // (3) mệnh đề because/although/even though/since/if ở cuối
  // câu (hoặc trước vế so/nhượng bộ xếp chồng) đưa lên đầu:
  // Because it serves…, car use is… so…; Although some people
  // say…, it is claimed that…; Since not every pupil…, children
  // should not…; Because taxing it is…, supporters argue that…
  // Mệnh đề phụ lồng trong bổ ngữ quy chiếu chỉ được đưa lên
  // khi nó là lý do/nhượng bộ của cả lập trường được quy chiếu
  // và đứng cuối câu; dấu chấm phẩy/hai chấm trong phần còn lại
  // thì không suy (phạm vi qua biên mệnh đề độc lập).
  {
    const texts44 = chunks.map(c => textOf(c))
    const joined44 = idxs => chunks
      .filter((c, i) => !idxs.includes(i))
      .map(c => c.text || '').join(' ')
    if (/^however,?$/i.test(firstText)) {
      const rest44 = restAfterFirst
      const reasonFinal44 = !/[;:]/.test(rest44)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest44)
        && !/\b(although|even though|while|whereas|if|unless)\b/i
          .test(rest44)
        && (/\b(because|since)\b/i.test(rest44)
          || /,\s*as\s+[a-z]/i.test(rest44))
        && !/\b(overall|on balance)\s*[.!?]?$/i.test(rest44.trim())
        && hasFinite30(rest44)
      if (reasonFinal44) {
        const group44 = (assembly.movable || [])
          .find(g => (g?.ids || []).includes(first.id))
        if (!group44) {
          addGroup30([first.id], { [first.id]: {
            initial: 'However,', medial: 'however,',
            final: ', however' } })
        } else {
          const form44 = (group44.variants || group44.forms)?.[first.id]
          if (form44 && !form44.final && !form44.end) {
            const variants44 = {
              ...(group44.variants || group44.forms),
              [first.id]: { ...form44, final: ', however' } }
            assembly = { ...assembly,
              movable: assembly.movable.map(g => g === group44
                ? (group44.variants
                  ? { ...g, variants: variants44 }
                  : { ...g, forms: variants44 })
                : g) }
          }
        }
      }
    }
    const itIdx44 = texts44.findIndex(t =>
      /^it is (argued|claimed|believed|suggested|said),?$/i.test(t))
    if (itIdx44 > 0
        && !movableIds30().includes(chunks[itIdx44].id)
        && hasFinite30(joined44([itIdx44]))
        && !/[;:]/.test(joined44([itIdx44]))) {
      const bare44 = texts44[itIdx44].replace(/,\s*$/, '')
      addGroup30([chunks[itIdx44].id], {
        [chunks[itIdx44].id]: {
          initial: `${upperFirst(bare44)} that`,
          medial: `${lowerFirst(bare44)},`,
          final: `, ${lowerFirst(bare44)}` } })
    }
    const linkerFirst44 = /^(however|admittedly|nevertheless|overall|on balance|for example|for instance|in conclusion|to conclude|in summary|to sum up|more importantly|by contrast|in contrast),?$/i
      .test(firstText)
    if (!linkerFirst44 || movableIds30().includes(first.id)) {
      for (let i = 1; i < chunks.length; i++) {
        const head44 = (texts44[i].match(
          /^(because|although|even though|since|if)\b/i)
          || [])[1]?.toLowerCase()
        if (!head44) continue
        let j = i
        // Vế and tiếp nối chỉ gộp khi dùng chung chủ ngữ (although
        // some people say it leads to damage / and should be
        // stopped); and + chủ ngữ riêng + modal là vế độc lập
        // (because society does not depend…, and its benefits can
        // be obtained…) không gộp vào nhóm mệnh đề phụ.
        if (texts44[j + 1]
            && /^(and|or)\b/i.test(texts44[j + 1])
            && !/^and\s+(?:the|a|an|its|their|his|her|this|that)\s+[a-z][a-z'-]*\s+(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
              .test(texts44[j + 1])
            && !/^and\s+(?:[a-z][a-z'-]*\s+){1,3}(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
              .test(texts44[j + 1])
            && j + 1 === chunks.length - 1) j++
        const groupIdx44 = []
        for (let k = i; k <= j; k++) groupIdx44.push(k)
        const groupIds44 = groupIdx44.map(k => chunks[k].id)
        if (groupIds44.some(id => movableIds30().includes(id))) {
          continue
        }
        const groupText44 = groupIdx44
          .map(k => texts44[k]).join(' ')
        const before44 = chunks.slice(0, i)
          .map(c => c.text || '').join(' ')
        const after44 = chunks.slice(j + 1)
          .map(c => c.text || '').join(' ')
        const afterHead44 = (after44.trim().match(
          /^(so|even though|although|while|when|if|because|since)\b/i)
          || [])[1]?.toLowerCase() || ''
        if (after44 && !afterHead44) continue
        // If the firm cannot tell them [when production will
        // resume]: when là bổ ngữ của tell, đưa if lên đầu tách
        // tell khỏi bổ ngữ when.
        if (afterHead44 === 'when'
            && /\b(tell|tells|ask|asks|know|knows|explain|explains|decide|decides|show|shows|say|says)\b/i
              .test(groupText44)) continue
        if (!hasFinite30(groupText44)
            || !hasFinite30(`${before44} ${after44}`)
            || /[;:]/.test(`${before44} ${groupText44} ${after44}`)
            || /\binstead[.!?]?$/i.test(groupText44.trim())) {
          continue
        }
        // Although/if rút gọn (although severe, if necessary)
        // không phải mệnh đề đầy đủ đưa lên đầu theo mẫu này.
        if (/^(although|even though|if)\s+(?:still\s+|not\s+|only\s+|even\s+)?[a-z]+(?:ing|ed|en)\b/i
              .test(groupText44)
            && !/\b(can|could|should|will|would|may|might|must|is|are|was|were|has|have|had)\b/i
              .test(groupText44)) continue
        // Mệnh đề phụ một mảnh chứa vế and-main riêng chủ ngữ
        // (because a teacher … can create …, and much further
        // practice can happen…): đưa cả mảnh lên đầu kéo vế độc
        // lập vào phạm vi because.
        if (/^because\b/i.test(groupText44)
            && /,\s+and\s+(?:[a-z][a-z'-]*\s+){1,3}(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
              .test(groupText44)) continue
        const embedded44 = isEmbeddedScopeMovable(
          assembly, chunks[i].id)
        const reporting44 = /\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\b[^.;]*\bthat\b/i
            .test(before44)
          || /\bit is (argued|claimed|believed|suggested|said)\b/i
            .test(before44)
        if (embedded44 && !(reporting44 && !after44)) continue
        // Because/although lồng sau mệnh đề phụ khác chưa đóng
        // (while/when/if ở phần trước, không dấu phẩy đóng) thì
        // đưa lên đầu đổi phạm vi.
        if (/\b(while|when|if|unless|whereas)\b[^,.;]*$/i
              .test(before44.trim())
            && !reporting44) continue
        // Because/since giải thích cho vế sau but / vế while
        // others tương phản (…can benefit the economy, while
        // others point to social harm, since it can leave…;
        // …has reduced the need, but the decline is negative
        // because it removes…) đưa lên đầu sẽ dính vào vế đầu.
        // Because là bổ ngữ của copula (This is mainly because
        // study requires…, de114): đưa lên đầu để lại "This is
        // mainly" trơ trọi, không suy nhóm movable.
        if (['because', 'since'].includes(head44)
            && /\b(is|are|was|were)\s+(mainly|partly|largely|primarily|mostly|simply)?\s*$/i
              .test(before44.trim())) continue
        if (['because', 'since'].includes(head44)
            && (/\bwhile others\b/i.test(before44)
              || /,\s*but\s+(?!also\b|only\b|rather\b)[a-z]/i
                .test(before44))) continue
        const variants44 = {}
        groupIdx44.forEach((k, n) => {
          const bare44 = texts44[k].replace(/[.]\s*$/, '')
          const isLast44 = n === groupIdx44.length - 1
          variants44[chunks[k].id] = {
            initial: isLast44
              ? `${upperFirst(bare44.replace(/,\s*$/, ''))},`
              : upperFirst(bare44),
            medial: isLast44
              ? `${lowerFirst(bare44.replace(/,\s*$/, ''))},`
              : lowerFirst(bare44),
            final: lowerFirst(bare44.replace(/,\s*$/, '')),
          }
        })
        addGroup30(groupIds44, variants44)
        break
      }
    }
  }
  // --- REOPEN2 C25/C26: mệnh đề phụ hữu hạn đưa lên đầu và
  // rather-than + NP tương phản, quét toàn corpus theo lớp đầu
  // mệnh đề còn lại (even when/even if/whereas/when/while/
  // although/because/since/if/unless/so that/before/after).
  // Derivation cũ bỏ sót vì (a) động từ quá khứ contained/made
  // không được hasFinite30 nhận, (b) when đứng trước mệnh đề
  // độc lập sau dấu chấm phẩy, (c) rather-than + NP trần sau
  // mệnh đề chính duy nhất, (d) mệnh đề phụ mở đầu even when/
  // although/while/if xuống cuối. Chỉ suy khi phạm vi giữ
  // nguyên: phần trước không có chấm phẩy/hai chấm, vế but/so,
  // mệnh đề phụ/that quy chiếu chưa đóng để mệnh đề dính vào;
  // phần sau là hết câu, mệnh đề độc lập sau dấu chấm phẩy của
  // chính nhóm, hoặc adjunct đuôi. Mệnh đề rút gọn, bổ ngữ
  // when/where của động từ/danh từ thời gian, only/even +
  // mệnh đề tiêu điểm không suy.
  {
    const texts45 = chunks.map(c => textOf(c))
    const hasFinite45 = text => hasFinite30(text)
      || complementTokens(text).some((w, i, words) =>
        i > 0 && (/(ed)$/.test(w)
          || ['made', 'began', 'took', 'gave', 'went', 'came',
            'saw', 'left', 'kept', 'held', 'brought', 'taught',
            'sold', 'bought', 'found', 'grew', 'drew', 'broke',
            'spoke', 'drove', 'hid', 'forgot', 'paid', 'met',
            'led', 'read', 'set', 'put', 'cut', 'stop', 'stops',
            'limit', 'limits', 'deserve', 'differ', 'remain',
            'become', 'exist', 'belong', 'outweigh', 'impose',
            'depend', 'arise', 'occur', 'emerge', 'persist',
            'point', 'points', 'fail', 'fails', 'vary', 'varies',
            'tend', 'tends', 'apply', 'applies', 'seem', 'seems',
            'appear', 'appears', 'count', 'counts', 'lease', 'leases',
            'prevail', 'suffice', 'matter', 'contain', 'contains']
            .includes(w))
        && !PREPOSITION_WORDS.has(words[i - 1])
        && words[i - 1] !== 'to')
    const head45 = text => (String(text || '').trim().match(
      /^(even though|even when|even if|rather than|whereas|when|while|although|because|since|unless|so that|before|after|if)\b/i)
      || [])[1]?.toLowerCase() || ''
    const variants45 = idxs => {
      const variants = {}
      idxs.forEach((k, n) => {
        const bare = texts45[k].replace(/[.;]\s*$/, '')
          .replace(/,\s*$/, '')
        const isLast = n === idxs.length - 1
        variants[chunks[k].id] = {
          initial: isLast
            ? `${upperFirst(bare)},` : upperFirst(bare),
          medial: isLast ? `${lowerFirst(bare)},` : lowerFirst(bare),
          final: lowerFirst(bare),
        }
      })
      return variants
    }
    const reduced45 = text => {
      const m = String(text || '').trim().match(
        /^(?:even though|even when|even if|whereas|when|while|although|because|since|unless|so that|before|after|if)\s+(?:still\s+|not\s+|only\s+|even\s+)?([a-z][a-z'-]*)/i)
      return !!m && !['existing', 'following', 'remaining',
          'leading', 'growing', 'increasing', 'declining',
          'rising', 'falling', 'changing', 'developing',
          'emerging', 'continuing', 'lasting', 'standing',
          'working', 'living', 'ageing', 'aging', 'competing',
          'conflicting', 'overlapping', 'surrounding',
          'neighbouring', 'neighboring'].includes(m[1].toLowerCase())
        && (/(ing|ed|en)$/.test(m[1].toLowerCase())
        || ['necessary', 'possible', 'available', 'appropriate',
          'relevant', 'ready', 'aware', 'unable', 'able', 'free',
          'safe', 'clear', 'essential', 'important', 'practical',
          'compulsory', 'present', 'absent', 'alive', 'sure',
          'certain', 'likely', 'unlikely', 'willing']
          .includes(m[1].toLowerCase()))
        && !(/\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|had)\b/i
            .test(text)
          && !/(ing)$/.test(m[1].toLowerCase()))
        // REOPEN3 C26: danh từ -ing làm chủ ngữ + động từ hữu
        // hạn ("unless staffing expanded too") không phải mệnh
        // đề rút gọn.
        && !/^[a-z][a-z'-]*ing\s+(?:[a-z][a-z'-]*\s+){0,2}(?:is|are|was|were|can|could|should|will|would|may|might|must|has|have|had|[a-z][a-z'-]*ed)\b/i
            .test(String(text).replace(
              /^(?:even though|even when|even if|whereas|when|while|although|because|since|unless|so that|before|after|if)\s+/i, ''))
        && !((/(ed|en)$/.test(m[1].toLowerCase()))
          && /^\S+\s+\S+\s+(?!is\b|are\b|was\b|were\b|by\b|as\b|to\b|in\b|on\b|for\b|with\b|from\b)[a-z][a-z'-]*\s+(?:[a-z][a-z'-]*\s+){0,3}(?:is|are|was|were|can|could|should|will|would|may|might|must|has|have|had|show|shows|remain|remains|become|becomes)\b/i
            .test(String(text).replace(
              /^(?:even though|even when|even if|whereas|when|while|although|because|since|unless|so that|before|after|if)\s+/i, '')))
    }
    // Mệnh đề phụ mở đầu xuống cuối câu.
    if (['even when', 'even if', 'even though', 'although',
        'while', 'when', 'if', 'once'].includes(head45(firstText)
          || (/^once\b/i.test(firstText) ? 'once' : ''))
        && !movableIds30().includes(first.id)
        && /,\s*$/.test(firstText) && hasFinite45(firstText)
        && !reduced45(firstText)
        && hasFinite45(restAfterFirst)
        && !/[;:]/.test(restAfterFirst)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i
          .test(restAfterFirst)
        && !/,\s*(?:I|we|they|he|she|it)\s+(?:largely\s+|completely\s+|firmly\s+)?(?:believe|agree|disagree|consider|regard|support|oppose|favour|favor|can|could|should|will|would|may|might|must|is|are|was|were)\b/i
          .test(firstText)
        && !isListCutChunk(first, chunks[1],
          chunks.slice(2, 5).map(c => c.text).join(' '))) {
      addGroup30([first.id], { [first.id]: {
        initial: firstText,
        final: `, ${lowerFirst(firstText.replace(/,\s*$/, ''))}`,
      } })
    }
    // Rather-than + NP tương phản ở cuối mệnh đề chính duy nhất.
    const last45 = chunks[chunks.length - 1]
    const lastText45 = textOf(last45)
    const rest45 = chunks.slice(0, -1)
      .map(c => c.text || '').join(' ')
    if (last45 && !movableIds30().includes(last45.id)
        && last45.role === 'adverbial'
        && /^rather than\b/i.test(lastText45)
        && hasFinite45(rest45) && !/[;:]/.test(rest45)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest45)
        && !/\b(because|although|even though|while|when|if|since|unless|whereas|even when|even if)\b/i
          .test(rest45)
        && !/\b(argue|argues|believe|believes|think|thinks|claim|claims|say|says)\s+that\b/i
          .test(rest45)
        && !/^however\b/i.test(firstText)
        && !/\b(more|less|better|worse|prefer|prefers|preferred)\b[^.]*\bthan\b/i
          .test(rest45)) {
      const npWords45 = complementTokens(
        lastText45.replace(/^rather than\s+/i, ''))
      const npHead45 = npWords45[npWords45.length - 1] || ''
      const npFirst45 = npWords45[0] || ''
      const nounHead45 = npWords45.length >= 1
        && !PREPOSITION_WORDS.has(npFirst45)
        && !['whether', 'as', 'merely', 'simply', 'only', 'just',
          'genuine', 'physical', 'essential', 'indispensable',
          'guaranteed', 'prohibited', 'displaced', 'copied',
          'being', 'to'].includes(npFirst45)
        && !/(ing|ed|en)$/.test(npHead45)
        && !BASE_VERBS.has(npFirst45)
        && (/s$/.test(npHead45) && !/(ss|us|is)$/.test(npHead45)
          || /(tion|sion|ness|ment|ity|ance|ence|ship|dom|hood|ism|age|ure|sis|ics)$/
            .test(npHead45)
          || ['taxation', 'judgement', 'judgment', 'rehabilitation',
            'protection', 'amusement', 'access', 'space', 'advice',
            'support', 'funding', 'training', 'education', 'health',
            'safety', 'quality', 'choice', 'control', 'demand',
            'supply', 'research', 'work', 'life', 'time', 'money',
            'food', 'water', 'energy', 'transport', 'housing',
            'care', 'help', 'use', 'change', 'development',
            'growth', 'income', 'price', 'cost', 'risk', 'value',
            'benefit', 'effect', 'result', 'reason', 'way', 'part',
            'role', 'form', 'type', 'level', 'rate', 'system',
            'process', 'practice', 'policy', 'programme', 'service',
            'product', 'market', 'industry', 'sector', 'area',
            'group', 'fuel', 'appeal', 'assurance', 'assurances']
            .includes(npHead45))
      // NP chứa mệnh đề quan hệ hữu hạn sau đầu cụm vẫn là NP
      // (rather than disciplines they consider less useful);
      // động từ hữu hạn ngay sau rather than là VP trần, không NP.
      const npFinite45 = npWords45.slice(1).some(w =>
        ['is', 'are', 'was', 'were', 'can', 'could', 'should',
          'will', 'would', 'may', 'might', 'must'].includes(w))
      if (nounHead45 && !npFinite45
          && !/\b(being|solving|reserved)\b/i.test(lastText45)) {
        const final45 = lowerFirst(
          lastText45.replace(/[.\s]+$/, ''))
        addGroup30([last45.id], { [last45.id]: {
          initial: `${upperFirst(final45)},`,
          medial: `${final45},`, final: final45 } })
      }
    }
    // REOPEN3 C26: mệnh đề phụ hữu hạn ngay sau từ nối mở đầu
    // ("For example, when chains lease…, local businesses may
    // struggle…", de54; 21 ca quét toàn corpus) xuống cuối câu
    // tự nhiên; derivation cũ chỉ xét mệnh đề ở chunks[0] hoặc
    // giữa/cuối nên precedence khoá nó ở đầu. Chunk chứa mảnh
    // chủ ngữ của mệnh đề chính ở đuôi (de110 although … the
    // loss of fresh air,) không suy.
    if (/^(for example|for instance|in conclusion|overall|on balance|more importantly|admittedly|however|nevertheless|in summary|to conclude),?$/i
          .test(firstText)
        && chunks[1] && !movableIds30().includes(chunks[1].id)
        && (['when', 'if', 'after', 'because', 'although',
          'even though', 'while', 'unless', 'since']
          .includes(head45(texts45[1]))
          || /^where\b/i.test(texts45[1]))
        && /,\s*$/.test(texts45[1])
        && (hasFinite45(texts45[1])
          || /^after\s+[a-z][a-z'-]*ing\b/i.test(texts45[1]))
        && (!reduced45(texts45[1])
          || /^after\s+[a-z][a-z'-]*ing\b/i.test(texts45[1]))
        && hasFinite45(chunks.slice(2).map(c => c.text || '')
          .join(' '))
        && !/[;:]/.test(chunks.slice(2).map(c => c.text || '')
          .join(' '))
        && !/,\s+(?:the|a|an)\s+[a-z][a-z'-]*(?:\s+[a-z][a-z'-]*){0,3},\s*$/
          .test(texts45[1])
        && !isListCutChunk(chunks[1], chunks[2],
          chunks.slice(3, 6).map(c => c.text).join(' '))) {
      const variants46 = variants45([1])
      // Dạng final phải mở đầu bằng dấu phẩy để bản ghép bỏ dấu
      // chấm kết câu của mệnh đề chính gốc ("…customers, when
      // chains lease…"), không thành mảnh câu cụt sau dấu chấm.
      variants46[chunks[1].id].final =
        `, ${variants46[chunks[1].id].final}`
      addGroup30([chunks[1].id], variants46)
    }
    // REOPEN3 C26: where điều kiện ("in cases where") cuối câu
    // sau vị ngữ tính từ/động từ trọn ("challenged where they
    // limit…", "justified only where…", "strongest where…",
    // "restores authority and access where removal lacked…",
    // de106) đưa lên đầu tự nhiên. Where quan hệ sau danh từ
    // tiền lệ (world/country/cases/region…), where bổ ngữ của
    // decide/see/go và where sau dấu chấm phẩy (phạm vi vế hai)
    // không suy — quét 64 ca where cuối chưa movable, chỉ mở
    // tầng vị ngữ này.
    {
      const lastW = chunks[chunks.length - 1]
      const lastTextW = textOf(lastW)
      const beforeW = chunks.slice(0, -1)
        .map(c => c.text || '').join(' ')
      const prevW = chunks[chunks.length - 2]
      const tailW = (beforeW.trim().toLowerCase()
        .match(/([a-z][a-z'-]*)[,.]?$/) || [])[1] || ''
      if (lastW && !movableIds30().includes(lastW.id)
          && /^where\b/i.test(lastTextW)
          && hasFinite45(lastTextW) && hasFinite45(beforeW)
          && !/[;:]/.test(beforeW)
          // Where sau vế but ("…are wasteful where demand is
          // low", "but effort should be concentrated where…")
          // đưa lên đầu đổi phạm vi sang vế đầu — không suy.
          && !/\bbut\b/i.test(beforeW)
          && !/\b(because|although|while|but|so that)\b/i
            .test(lastTextW)
          && (['justified', 'challenged', 'concentrated',
              'strongest', 'wasteful', 'better', 'isolated',
              'matters', 'only', 'act', 'clearest'].includes(tailW)
            || (prevW?.role === 'verb_phrase'
              && /^[a-z][a-z'-]*s\b/.test(textOf(prevW))
              && complementTokens(textOf(prevW)).length >= 3))) {
        addGroup30([lastW.id], variants45([chunks.length - 1]))
      }
    }
    // Mệnh đề phụ hữu hạn ở giữa/cuối đưa lên đầu.
    for (let i = 1; i < chunks.length; i++) {
      // Mệnh đề phụ cuối câu kết luận (In conclusion, I favour
      // … even though …) không đưa lên đầu: nó nhượng bộ cho
      // phán quyết kết luận, không phải mệnh đề độc lập.
      if (/^(in conclusion|to conclude|in summary|to sum up),?$/i
          .test(firstText)) break
      const head = head45(texts45[i])
      if (!head || head === 'rather than') continue
      if (movableIds30().includes(chunks[i].id)) continue
      let j = i
      // REOPEN4 C26: because/since đứng trước vế and độc lập
      // riêng chủ ngữ ("…is mainly positive because timely
      // access can guide decisions, and readers can compare…",
      // de110; quét 27 ứng viên because+and, đọc tay: 12 ca vế
      // and là mệnh đề chính độc lập) đưa lên đầu tự nhiên.
      // Gộp vế and vào khối because như cũ chặn mất trật tự
      // này. Không mở khi vế and là cụm động từ/cụm danh từ
      // dùng chung chủ ngữ trong mệnh đề because ("because it
      // increases emissions and leaves…", "because flights
      // finance technology and shared facilities…"), khi
      // because lồng trong mệnh đề that quy chiếu chưa đóng
      // bằng dấu phẩy ("argue that learning is better because
      // learners cannot…, and a teacher can…"), hoặc vế and
      // mở đầu because thứ hai.
      const before47 = chunks.slice(0, i)
        .map(c => c.text || '').join(' ')
      const next47 = texts45[i + 1] || ''
      const becauseAnd47 = ['because', 'since'].includes(head)
        && /^and\b/i.test(next47.trim())
        && !/^and\s+because\b/i.test(next47.trim())
        && (/^and\s+(the|a|an|this|that|it|they|he|she|we|I|its|their|his|her|our|your|my)\b[^.;]*\b(can|could|should|will|would|may|might|must)\b/i
            .test(next47.trim())
          || /^and\s+[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|is|are|was|were|has|have|reward|rewards|give|gives|make|makes|provide|provides|offer|offers|depend|depends|remain|remains)\b/i
            .test(next47.trim())
          || /^and\s+(?!(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b)[a-z][a-z'-]*\s+(can|could|should|will|would|may|might|must)\b/i
            .test(next47.trim())
          || /^and\s+(it|this|that)\s+is\s+(?:mainly\s+|largely\s+)?(positive|negative|valuable|important|beneficial|harmful)\b/i
            .test(next47.trim())
          || /^and\s+(I|we|they|he|she)\s+(see|regard|consider|believe|agree|disagree|support|oppose|favour|favor)\b/i
            .test(next47.trim())
          || /^and\s+(?:[a-z][a-z'-]*\s+){1,3}[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|give|make|provide|offer|depend|remain|reward)\b/i
            .test(next47.trim()))
        && !(/\b(agree|disagree|believe|argue|argues|claim|claims|think|thinks|maintain|contend|assert|say|says|consider|regard)\s+(?:\w+ly\s+)?that\b/i
            .test(before47)
          && !/[,;:]\s*$/.test(before47.trim()))
        && !chunks.slice(0, i).some(c =>
          ['that_clause', 'relative_clause'].includes(c.role))
          || (['because', 'since'].includes(head)
            && /^and\b/i.test(next47.trim())
            && /[,;:]\s*$/.test(before47.trim())
            && (/^and\s+(the|a|an|this|that|it|they|he|she|we|I|its|their|his|her|our|your|my)\b[^.;]*\b(can|could|should|will|would|may|might|must)\b/i
                .test(next47.trim())
              || /^and\s+[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|is|are|was|were|has|have|reward|rewards|give|gives|make|makes|provide|provides|offer|offers|depend|depends|remain|remains)\b/i
                .test(next47.trim())
              || /^and\s+(?!(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b)[a-z][a-z'-]*\s+(can|could|should|will|would|may|might|must)\b/i
                .test(next47.trim())
              || /^and\s+(it|this|that)\s+is\s+(?:mainly\s+|largely\s+)?(positive|negative|valuable|important|beneficial|harmful)\b/i
            .test(next47.trim())
          || /^and\s+(it|this|that)\s+is\s+(?:mainly\s+|largely\s+)?(positive|negative|valuable|important|beneficial|harmful)\b/i
                .test(next47.trim())
              || /^and\s+(I|we|they|he|she)\s+(see|regard|consider|believe|agree|disagree|support|oppose|favour|favor)\b/i
                .test(next47.trim())
              || /^and\s+(?:[a-z][a-z'-]*\s+){1,3}[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|give|make|provide|offer|depend|remain|reward)\b/i
                .test(next47.trim()))
            && !/^and\s+because\b/i.test(next47.trim()))
      // Gộp mảnh tiếp nối and/or/that/who/which/where tới hết
      // câu khi chúng thuộc cùng mệnh đề phụ.
      while (!becauseAnd47 && j + 1 < chunks.length
          && /^(and|or|that|who|which|where)\b/i
            .test(texts45[j + 1])
          && !movableIds30().includes(chunks[j + 1].id)
          // Nhượng bộ movable chen trước vế and + động từ là
          // mẫu medial tự nhiên (because … even though … and
          // make …): gộp and vào nhóm because sẽ chặn trật tự đó.
          && !(chunks[j + 2]
            && movableIds30().includes(chunks[j + 2].id)
            && /^(although|even though|while)\b/i
              .test(texts45[j + 2]))) {
        j++
      }
      // Adjunct đuôi dính vào mệnh đề phụ (because … rather
      // than genuine, while others believe … since …, so that
      // workers know when …): đưa mệnh đề lên đầu một mình để
      // adjunct đuôi dính sang mệnh đề chính, đổi phạm vi.
      // Gộp adjunct đuôi vào cùng khối movable.
      while (!becauseAnd47 && j + 1 < chunks.length
          && head45(texts45[j + 1])
          && chunks[j + 1].role !== 'main_clause'
          && !movableIds30().includes(chunks[j + 1].id)) {
        j++
        while (j + 1 < chunks.length
            && /^(and|or|that|who|which|where)\b/i
              .test(texts45[j + 1])
            && !movableIds30().includes(chunks[j + 1].id)) j++
      }
      const idxs = []
      for (let k = i; k <= j; k++) idxs.push(k)
      if (idxs.some(k => movableIds30().includes(chunks[k].id))) {
        continue
      }
      const groupText = idxs.map(k => texts45[k]).join(' ')
      const before = chunks.slice(0, i)
        .map(c => c.text || '').join(' ')
      const after = chunks.slice(j + 1)
        .map(c => c.text || '').join(' ')
      const afterHead = head45(after)
      const afterChunk = chunks[j + 1]
      if (/^because of\b/i.test(groupText.trim())) continue
      if (/^so that\b/i.test(groupText.trim())
          && /\b(suggest|suggests|argue|argues|believe|believes|think|thinks|claim|claims|say|says)\b[^.;]*\bthat\b/i
            .test(before)) continue
      if (head === 'when'
          && /\b(months|occasions|times|days|years|periods|moments|stages|points|ways)\s*,?\s*$/i
            .test(before.trim())) continue
      if (head === 'when' && /\bthat\b[^,;]*\b(disappear|disappears|remain|remains|exist|exists|arise|arises|occur|occurs|follow|follows|come|comes|happen|happens)\s*$/i
            .test(before.trim())) continue
      if (/,\s+(?:governments|people|students|teachers|parents|children|workers|families|employers|companies|businesses|authorities|officials|the\s+[a-z][a-z'-]*|it|they|we|he|she|this|that)\s+(?:should|can|could|will|would|may|might|must|is|are|was|were|has|have|had)\b/i
            .test(groupText.replace(/^[^,]+,/, ','))) continue
      if ((!hasFinite45(groupText)
            && !(becauseAnd47
              && complementTokens(groupText).length >= 4))
          || (reduced45(groupText) && !becauseAnd47)
          || (!hasFinite45(before) && !becauseAnd47)
          || /\binstead[.!?]?$/i.test(groupText.trim())) continue
      if (/[;:]/.test(before) || /:/.test(groupText)) continue
      if (/;/.test(groupText)
          && !(j === i && /;\s*$/.test(texts45[i])
            && afterChunk?.role === 'main_clause')) continue
      if (after && !afterHead
          && !/^(but|so|and|or)\b/i.test(after.trim())
          && !(j === i && /;\s*$/.test(texts45[i])
            && afterChunk?.role === 'main_clause')) continue
      if (/\b(only|even|especially|particularly)\s*,?\s*$/i
          .test(before.trim())) continue
      if (['when', 'whereas'].includes(head)
          && /\b(time|moment|period|day|year|age|stage|point|way)\s*,?\s*$/i
            .test(before.trim())) continue
      if (/\b(tell|tells|ask|asks|know|knows|explain|explains|decide|decides|show|shows|say|says|predict|predicts|foresee|determine|determines|understand|understands)\b[^.;]*$/i
            .test(before.trim())
          && ['when', 'if'].includes(head)) continue
      // Mệnh đề phụ/mệnh đề that chưa đóng ở phần trước: mệnh
      // đề này dính vào đó, đưa lên đầu đổi phạm vi. Because/
      // although/even though là lý do/nhượng bộ của cả lập
      // trường quy chiếu đã được REOPEN C26 xử lý riêng.
      const beforeSubordinate = chunks.slice(0, i).some(c =>
        ['subordinate_clause', 'concession_clause',
          'condition_clause', 'that_clause', 'relative_clause']
          .includes(c.role)
        && !/^(for example|for instance),?$/i
          .test(textOf(c)))
      const reportingThat = /\b(argue|argues|believe|believes|think|thinks|claim|claims|maintain|contend|assert|say|says|see|sees|regard|regards|stress|stresses)\b[^.;]*\bthat\b/i
          .test(before)
        || /\bit is (argued|claimed|believed|suggested|said)\b/i
          .test(before)
      // REOPEN3 C26: unless điều kiện hoá cả mệnh đề chính kể
      // cả nội dung that quy chiếu ("I largely agree that …
      // unless the holder can document…", de106): đưa unless
      // lên đầu giữ nguyên phạm vi như because/although.
      if (beforeSubordinate
          && !['because', 'although', 'even though', 'unless']
            .includes(head)) continue
      if (reportingThat
          && !['because', 'although', 'even though', 'unless']
            .includes(head)) continue
      if (/,\s*but\s+(?!also\b|only\b|rather\b)[a-z]/i
            .test(before)
          || (/,\s*so\s+[a-z]/i.test(before) && head !== 'unless')
          || /\band\s+(?:the|a|an|its|their|his|her|this|that)\s+[a-z][a-z'-]*\s+(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
            .test(before)
          || (/\band\s+I\b[^.;]*\b(mainly|positive|negative|agree|disagree|believe|consider|support|oppose)\b/i
              .test(before)
            && ['because', 'since'].includes(head))) continue
      if (['because', 'since'].includes(head)
          && /\b(is|are|was|were)\s+(mainly|partly|largely|primarily|mostly|simply)?\s*$/i
            .test(before.trim())) continue
      if (/^however,?$/i.test(firstText)
          && ['when', 'while', 'if', 'unless', 'whereas',
            'even when', 'even if', 'so that', 'before', 'after']
            .includes(head)) continue
      // Vế and-main riêng chủ ngữ trong cùng mảnh mệnh đề phụ.
      if (/,\s+and\s+(?:[a-z][a-z'-]*\s+){1,3}(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b/i
          .test(groupText)) continue
      addGroup30(idxs.map(k => chunks[k].id), variants45(idxs))
      break
    }
  }
  // REOPEN3 C26: nhóm movable because+when/while bị gộp một
  // khối (de17 because … when priorities change) chặn
  // because-fronting với when ở cuối và when-fronting riêng —
  // cả hai đều tự nhiên vì when/while bổ nghĩa cho cả mệnh đề
  // chính. Tách thành hai nhóm đơn (quét: because+when 11,
  // because+while 2); variant initial của mảnh hai viết hoa +
  // dấu phẩy để đứng đầu câu đúng.
  // REOPEN3 C25/C27: chunk movable kết thúc ;/: mà dạng medial
  // đổi thành dấu phẩy làm mất dấu nối hai mệnh đề độc lập ở
  // đúng vị trí gốc (de84 even when … aggressive; duration…,
  // quét 30 chunk): dạng medial giữ nguyên ;/: của chunk gốc.
  {
    const headOf46 = id => (String(chunks.find(c => c.id === id)
      ?.text || '').trim().match(
      /^(even though|even when|even if|whereas|when|while|although|because|since|unless|where|if)\b/i)
      || [])[1]?.toLowerCase() || ''
    const movable46 = []
    for (const group of assembly.movable || []) {
      const ids46 = group?.ids || []
      if (ids46.length === 2 && headOf46(ids46[0]) === 'because'
          && ['when', 'while'].includes(headOf46(ids46[1]))) {
        for (const id46 of ids46) {
          const form46 = { ...(group.variants?.[id46] || {}) }
          if (form46.initial) {
            form46.initial = upperFirst(form46.initial)
            if (!/[,;:]\s*$/.test(form46.initial)) {
              form46.initial = `${form46.initial},`
            }
          }
          movable46.push({ ids: [id46],
            variants: { [id46]: form46 } })
        }
      } else {
        movable46.push(group)
      }
    }
    for (const group of movable46) {
      for (const id46 of group?.ids || []) {
        const chunk46 = chunks.find(c => c.id === id46)
        const text46 = textOf(chunk46)
        const form46 = group.variants?.[id46]
        if (form46?.medial && /[;:]\s*$/.test(text46)
            && !/[;:]\s*$/.test(form46.medial)) {
          group.variants = { ...group.variants,
            [id46]: { ...form46, medial: lowerFirst(text46) } }
        }
      }
    }
    assembly = { ...assembly, movable: movable46 }
  }
  // REOPEN4 C25: rather than/instead of nằm trong mệnh đề that
  // bổ ngữ của lập trường/quy chiếu ("I largely disagree that
  // schools should focus more on qualifications … rather than
  // traditional academic subjects", de28; quét 21 movable
  // rather+that, 6 ca đưa lên đầu được nhận: de28 agree/
  // disagree, de83, de131, de64 view_b/integrated) đưa lên đầu
  // câu treo vào "I largely disagree"/"supporters argue" và
  // đổi phạm vi tương phản. Bỏ nhóm movable đó; thứ tự cố định
  // còn lại vẫn ghép đúng câu gốc. Rather than của mệnh đề
  // chính có mệnh đề quan hệ that ("communities that maintain
  // those traditions rather than treating…") không thuộc lớp
  // này: động từ quy chiếu phải đứng ngay trước that, và mệnh
  // đề that chưa đóng bằng dấu chấm phẩy hay ", I …".
  {
    const kept47 = []
    for (const group of assembly.movable || []) {
      const ids47 = group?.ids || []
      const firstIdx47 = chunks.findIndex(c => c.id === ids47[0])
      const firstText47 = firstIdx47 >= 0
        ? textOf(chunks[firstIdx47]) : ''
      let strip47 = false
      if (/^(rather than|instead of)\b/i.test(firstText47)
          && firstIdx47 > 0) {
        const before47 = chunks.slice(0, firstIdx47)
          .map(c => c.text || '').join(' ')
        const that47 = before47.match(
          /\b(agree|disagree|believe|argue|argues|claim|claims|think|thinks|maintain|maintains|contend|contends|assert|asserts|say|says|consider|considers|regard|regards|support|supports|oppose|opposes|accept|accepts|reject|rejects|acknowledge|acknowledges|stress|stresses|see|sees)\s+(?:\w+ly\s+)?that\b/i)
        if (that47) {
          const inside47 = before47.slice(
            that47.index + that47[0].length)
          strip47 = !/[;:]/.test(inside47)
            && !/,\s*I\s+(?:largely\s+|completely\s+|firmly\s+)?(believe|agree|disagree|consider|regard|favour|favor)\b/i
              .test(inside47)
        }
      }
      if (!strip47) kept47.push(group)
    }
    assembly = { ...assembly, movable: kept47 }
  }
  // REOPEN7 (confirmation6 D #28/#40/#53, C25/C26): ba lớp
  // movable quét toàn corpus, đọc tay mọi ứng viên:
  // - Where quan hệ/bổ ngữ đơn lẻ sau danh từ tiền lệ
  //   ("exceptional cases where…", de153; "gardens/places/
  //   buildings/communities/exchanges/routine/areas/sectors/
  //   format/junction where…", "little idea where…",
  //   "spending should go where…", quét 61 where movable,
  //   17 ca): đưa lên đầu tách where khỏi tiền lệ và đổi
  //   attachment thành điều kiện của mệnh đề chính. Bỏ nhóm;
  //   where điều kiện sau vị ngữ trọn ("essential where…",
  //   "only where…", "justified where…", "investment where
  //   employers…") và where trong khối bound giữ nguyên.
  // - Nhóm bound hai adjunct độc lập cùng bổ nghĩa mệnh đề
  //   chính chặn fronting từng adjunct (de63 when+even when
  //   x3, de29 when+whereas x3, de8 because+whereas,
  //   de45 when+while/where, de41/de94 because+and/while
  //   với dấu phẩy trước while): tách nhóm, variant initial
  //   viết hoa + dấu phẩy như REOPEN3. Adjunct lồng nhau
  //   (because+rather than, while+since/where, because+even
  //   when, de27 because+and/while không dấu phẩy) giữ bound.
  // - Rather than + V-ing không ở cuối vì adjunct while theo
  //   sau (de71 "rather than imposing…, while developing…",
  //   de26 "rather than safeguarding…, while emissions…")
  //   và rather than simply + V-ing cuối câu (de73 imitating
  //   x2, de20 restricting) bị derivation bỏ sót trong khi
  //   dạng tương đương ở mảnh khác được nhận: thêm nhóm đơn,
  //   gỡ precedence chạm chunk rather như addGroup30.
  {
    const head7 = id => (String(chunks.find(c => c.id === id)
      ?.text || '').trim().match(
      /^(even though|even when|even if|rather than|instead of|whereas|when|while|although|because|since|unless|where|if|and)\b/i)
      || [])[1]?.toLowerCase() || ''
    const text7 = id => String(
      chunks.find(c => c.id === id)?.text || '').trim()
    const splitForm7 = (group, id) => {
      const form = { ...(group.variants?.[id] || {}) }
      if (form.initial) {
        form.initial = upperFirst(form.initial)
        if (!/[,;:]\s*$/.test(form.initial)) {
          form.initial = `${form.initial},`
        }
      }
      return form
    }
    const movable7 = []
    for (const group of assembly.movable || []) {
      const ids7 = group?.ids || []
      const heads7 = ids7.map(head7)
      if (ids7.length === 1 && heads7[0] === 'where') {
        const idx7 = chunks.findIndex(c => c.id === ids7[0])
        const prev7 = idx7 > 0
          ? String(chunks[idx7 - 1].text || '').trim() : ''
        if (/\b(gardens|places|buildings|communities|exchanges|routine|areas|sectors|format|junction|cases|idea)\s*\.?$/i
              .test(prev7)
            || /\bshould go\s*$/i.test(prev7)) continue
      }
      let parts7 = null
      if (ids7.length === 2
          && ((heads7[0] === 'when'
              && ['even when', 'whereas'].includes(heads7[1]))
            || (heads7[0] === 'because'
              && heads7[1] === 'whereas'))) {
        parts7 = [[ids7[0]], [ids7[1]]]
      } else if (ids7.length === 3
          && heads7.join('+') === 'when+while+where') {
        parts7 = [[ids7[0]], [ids7[1], ids7[2]]]
      } else if (ids7.length === 3
          && heads7.join('+') === 'because+and+while'
          && /,\s*$/.test(text7(ids7[1]))) {
        parts7 = [[ids7[0], ids7[1]], [ids7[2]]]
      }
      if (parts7) {
        for (const part7 of parts7) {
          movable7.push({ ids: part7, variants: Object.fromEntries(
            part7.map(id => [id, splitForm7(group, id)])) })
        }
      } else {
        movable7.push(group)
      }
    }
    assembly = { ...assembly, movable: movable7 }
    const movableIds7 = new Set(movable7.flatMap(g => g.ids || []))
    chunks.forEach((chunk7, idx7) => {
      if (movableIds7.has(chunk7.id)) return
      const text = text7(chunk7.id)
      const nextText7 = idx7 + 1 < chunks.length
        ? text7(chunks[idx7 + 1].id) : ''
      const ratherWhile7 = /^rather than [a-z][a-z'-]*ing\b/i
          .test(text)
        && /^while\b/i.test(nextText7)
      const ratherSimply7 = /^rather than simply [a-z][a-z'-]*ing\b/i
          .test(text)
        && idx7 === chunks.length - 1
      if (!ratherWhile7 && !ratherSimply7) return
      const before7 = chunks.slice(0, idx7)
        .map(c => c.text || '').join(' ')
      if (/\b(agree|disagree|believe|argue|argues|claim|claims|think|thinks|maintain|maintains|contend|contends|assert|asserts|say|says)\s+(?:\w+ly\s+)?that\b/i
          .test(before7)) return
      const core7 = text.replace(/[.,;]\s*$/, '')
      assembly = { ...assembly,
        movable: [...(assembly.movable || []), {
          ids: [chunk7.id],
          variants: { [chunk7.id]: {
            initial: `${upperFirst(core7)},`,
            final: lowerFirst(core7),
            medial: `${lowerFirst(core7)},` } } }],
        precedence: (assembly.precedence || []).filter(
          ([a, b]) => a !== chunk7.id && b !== chunk7.id) }
    })
  }
  return assembly
}

/* ------------------------------------------------------------------ */
/* Cloze + assembly: chấm thuần, dùng chung cho UI và check.js        */
/* ------------------------------------------------------------------ */
export function normalizeAnswer(value) {
  // REOPEN4+5 C32: cùng normalizeKey48 với khoá uniqueness
  // (NFKC+NFC, bỏ invisible/format/variation selector, gộp
  // khoảng trắng, bỏ space trước dấu câu) để đáp án trùng trá
  // hình không qua được và đáp án fullwidth/vô hình của học
  // viên vẫn được nhận như dạng thường.
  return normalizeKey48(value).replace(/\.+$/, '')
}
// Che đáp án cloze khỏi văn bản hiển thị trước lần thử đầu tiên:
// che MỌI lần xuất hiện của đáp án được chấp nhận trong cùng thẻ
// (câu mẫu, khung, chip, ý, gợi ý, mảnh ghép), không chỉ lần xuất
// hiện tại span. Đáp án lặp lại ở vị trí khác trong câu/khung/mảnh
// ("...more funding [than] university education... more funding
// than university education" ở câu kết, "the [disadvantages] of X
// ... the disadvantages of X outweigh...") từng để lộ nguyên đáp
// án ngay cạnh chỗ trống. Che theo biên từ nên không cắt vào từ
// khác ("argue" không che "arguments", "to" không che "toàn").
// Đánh đổi chấp nhận được: từ chức năng lặp lại ("to/for/on") bị
// che ở mọi vị trí trong khung/mảnh trước lần thử đầu tiên; sau
// lần thử đầu tiên toàn bộ được bỏ che như cũ.
// Round 34: dòng cloze và khung cấu trúc chỉ che ĐÚNG lần xuất
// hiện đích (span), không che mọi lần lặp lại: "necessary ____
// serious crimes … more effective ____ less serious offences"
// có hai chỗ trống cho một đáp án, gợi ý chỉ phủ collocation
// "necessary" nên học viên không biết điền vào đâu. Lần lặp lại
// ở collocation khác ("effective for") giữ nguyên văn trong dòng
// cloze/khung; các bề mặt chống lộ đáp án khác (ý/chip/mảnh ghép)
// vẫn che mọi lần xuất hiện như cũ. context.targetOnly: text là
// câu mẫu (offset của text trong en, mặc định 0), chỉ che hit
// trùng span. context.targetOrdinal: text là khung suy từ câu
// mẫu, chỉ che hit có cùng thứ tự xuất hiện với span trong en.
const maskWordTokens = text => [...String(text || '')
  .matchAll(/[\p{L}]+(?:['’-][\p{L}]+)*/gu)]
  .map(m => ({ word: m[0].toLowerCase(), start: m.index,
    end: m.index + m[0].length }))
function maskAnswerOccurrences(text, answers) {
  const found = []
  for (const answer of answers) {
    const escaped = String(answer).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    const re = new RegExp(
      `(?<![\\p{L}'’-])${escaped}(?![\\p{L}'’-])`, 'giu')
    for (const m of String(text).matchAll(re)) {
      found.push({ start: m.index, end: m.index + m[0].length,
        answer: String(answer) })
    }
  }
  found.sort((a, b) => a.start - b.start || b.end - a.end)
  const kept = []
  for (const hit of found) {
    if (!kept.length || hit.start >= kept[kept.length - 1].end) {
      kept.push(hit)
    }
  }
  return kept
}
export function maskClozeAnswers(text, cloze, context = null) {
  const out = String(text || '')
  const answers = [...clozeAnswers(cloze, context?.en || cloze?.en || '')]
    .filter(Boolean).sort((a, b) => b.length - a.length)
  if (!answers.length || !out) return out
  let hits = maskAnswerOccurrences(out, answers)
  // Round 35: derivation mặc định chỉ che lần xuất hiện đích khi
  // caller đã cho ngữ cảnh câu mẫu — text là chính câu mẫu, offset
  // của text trong câu mẫu được khai, hoặc text là khung cấu trúc
  // suy từ câu mẫu (chứa placeholder [...]). Trước đây caller truyền
  // {en, offset: 0} mà không kèm targetOnly vẫn che mọi lần lặp lại
  // ("depends ____ designers… not only ____ scientists", "access
  // ____ education… children ____ school… respond ____ needs"):
  // hai/ba chỗ trống cho một đáp án, gợi ý chỉ phủ một collocation.
  // Bề mặt chống lộ đáp án không có ngữ cảnh vị trí (ý/chip/gợi ý,
  // context chỉ {en} và text không phải khung) vẫn che mọi lần.
  const targetOnly35 = context?.targetOnly
    || (context?.en && cloze?.span
      && (out === String(context.en)
        || context.offset !== undefined))
  const frameOrdinal35 = context?.targetOrdinal
    || (context?.targetOrdinal !== false && context?.en && cloze?.span
      && /\[[^\]]+\]/.test(out))
  if (targetOnly35 && cloze?.span) {
    const offset = Number(context.offset || 0)
    hits = hits.filter(hit => hit.start + offset === cloze.span.start
      && hit.end + offset === cloze.span.end)
  } else if (frameOrdinal35 && cloze?.span && context.en) {
    const enHits = maskAnswerOccurrences(String(context.en), answers)
    const ordinal = enHits.findIndex(hit =>
      hit.start === cloze.span.start && hit.end === cloze.span.end)
    hits = ordinal >= 0 && hits[ordinal] ? [hits[ordinal]] : []
  }
  let masked = out
  for (const hit of hits.reverse()) {
    masked = `${masked.slice(0, hit.start)}____${masked.slice(hit.end)}`
  }
  return masked
}
// Che mọi lần xuất hiện chỉ "hỏng" bài khi câu mẫu gần như không
// còn nội dung nào ngoài đáp án lặp lại (che xong không còn ngữ
// cảnh để suy luận): khi đó null cloze trung thực thay vì hiện bài
// trống trơn. Corpus hiện tại không có ca nào như vậy (đáp án lặp
// tối đa 4 lần, câu vẫn còn đủ ngữ cảnh sau khi che).
export function clozeMaskingBreaks(cloze, en = '') {
  const sentence = String(en || cloze?.en || '')
  if (!sentence || !cloze?.span?.text) return false
  const answers = clozeAnswers(cloze, sentence)
    .map(a => normalizeAnswer(a))
  const words = maskWordTokens(sentence).map(t => t.word)
  const remaining = words.filter(w => !answers.includes(w))
  return remaining.length < 3
}
// Offset của từng mảnh ghép trong câu mẫu. Mảnh có thể thuộc câu
// thứ hai của câu mẫu hai câu nên thử mọi điểm bắt đầu của mảnh đầu
// và lấy dãy định vị được nhiều mảnh nhất theo thứ tự.
export function assemblyChunkOffsets(chunks, en) {
  const text = String(en || '')
  const list = chunks || []
  const locate = (chunkText, from) => {
    const trimmed = String(chunkText || '').trim()
    if (!trimmed) return -1
    let at = text.indexOf(trimmed, from)
    if (at < 0) at = text.toLowerCase().indexOf(trimmed.toLowerCase(), from)
    return at
  }
  const firstText = String(list[0]?.text || '').trim().toLowerCase()
  const starts = []
  if (firstText) {
    let at = text.toLowerCase().indexOf(firstText)
    while (at >= 0 && starts.length < 200) {
      starts.push(at)
      at = text.toLowerCase().indexOf(firstText, at + 1)
    }
  }
  // Mảnh đầu một chữ ("I") khớp cả trong "In conclusion": chỉ xét
  // điểm bắt đầu ở biên từ khi có, và dãy mảnh liên tục (tổng khoảng
  // trống giữa các mảnh nhỏ nhất) thắng dãy khớp đủ mảnh nhưng nhảy
  // qua cả câu trước.
  const boundaryStarts = starts.filter(at =>
    !/[\p{L}]/u.test(text[at - 1] || '')
    && !/[\p{L}]/u.test(text[at + firstText.length] || ''))
  let best = null
  for (const start of boundaryStarts.length ? boundaryStarts
    : starts.length ? starts : [0]) {
    let cursor = start, found = 0, gap = 0
    const offsets = list.map(chunk => {
      const at = locate(chunk.text, cursor)
      if (at >= 0) {
        found++
        gap += Math.max(0, at - cursor)
        cursor = at + String(chunk.text).trim().length
      }
      return at
    })
    if (!best || found > best.found
        || (found === best.found && gap < best.gap)) {
      best = { found, gap, offsets }
    }
  }
  const out = new Map()
  list.forEach((chunk, i) => {
    if (best && best.offsets[i] >= 0) out.set(chunk.id, best.offsets[i])
  })
  return out
}
export function clozeAccepts(cloze, value, en = '') {
  if (!normalizeAnswer(value)) return false
  return clozeAnswers(cloze, en)
    .some(a => normalizeAnswer(a) === normalizeAnswer(value))
}

function equivalentClasses(assembly) {
  const chunks = assembly?.chunks || []
  const parent = new Map(chunks.map(c => [c.id, c.id]))
  const find = x => { while (parent.get(x) !== x) { parent.set(x, parent.get(parent.get(x))); x = parent.get(x) } return x }
  const textOf = new Map(chunks.map(c =>
    [c.id, normalizeKey48(c.text)]))
  for (const group of assembly?.equivalent || []) {
    const ids = (Array.isArray(group) ? group : group?.ids || []).filter(id => parent.has(id))
    // REOPEN5 C32: equivalent chỉ có nghĩa khi các chunk giống
    // hệt nhau sau chuẩn hoá (hai "the" hoán đổi không đổi câu).
    // Nhóm giả nối chunk khác text không được nới precedence
    // hay thứ tự cố định: bỏ qua nhóm, swap sai vẫn bị từ chối.
    if (ids.length < 2 || !textOf.get(ids[0])
        || !ids.every(id => textOf.get(id) === textOf.get(ids[0]))) {
      continue
    }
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
export function checkAssemblyOrder(rawAssembly, chosenIds) {
  // Suy movable adjunct/by-gerund ngay tại checker để trật tự tự
  // nhiên tương đương được nhận cả khi dữ liệu gốc chưa khai
  // movable; rejectListCutMovable trong derivation loại các nhóm
  // movable khai sẵn nhưng không tự nhiên/bị cắt giữa danh sách.
  const assembly = deriveMovableAdjuncts(rawAssembly)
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
  const movableGroups = (assembly.movable || [])
    .map(group => (Array.isArray(group) ? group : group?.ids || [])
      .filter(id => ids.includes(id)))
    .filter(group => group.length)
  const byId = id => chunks.find(c => c.id === id)
  // Round 30/31: "on balance/overall" đứng giữa câu là trật tự tự
  // nhiên ở ba vị trí: ngay sau mệnh đề phụ được đưa lên đầu
  // ("Although taxing…, on balance, making… is…"), ngay sau mệnh đề
  // đầu kết thúc bằng dấu chấm phẩy/hai chấm ("…misses; overall, I
  // place education above…"), và ngay sau chủ ngữ trần ("I, overall,
  // largely agree…"). Overall kẹt sau động từ/bổ ngữ mệnh đề chính
  // vẫn bị từ chối.
  const isBalanceGroup = group => group.length === 1
    && /^\s*(on balance|overall|all things considered)\s*,?\s*$/i
      .test(byId(group[0])?.text || '')
  const frontedSubordinateLength = order => {
    // REOPEN3 C26: hai nhóm phụ xếp chồng đầu câu (because +
    // while tách nhóm, de35) tính cả khối: overall/on balance
    // ngay sau khối vẫn là medial tự nhiên như sau một nhóm.
    let length46 = 0
    for (;;) {
      const group = movableGroups.find(g46 =>
        !isBalanceGroup(g46)
        && g46.every((id46, i46) =>
          order[length46 + i46] === id46)
        && /^\s*(although|even though|even if|even when|if|when|where|once|while|because|since|unless|whereas)\b/i
          .test(byId(g46[0])?.text || ''))
      if (!group) return length46
      length46 += group.length
    }
  }
  const isDiscourseGroup = group => group.length === 1
    && /^\s*(on balance|overall|all things considered|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance)\s*,?\s*$/i
      .test(byId(group[0])?.text || '')
  const discourseHead = group => (String(byId(group[0])?.text || '')
    .trim().match(/^(although|even though|even if|even when|while|when|where|if|once|because|since|unless|whereas|as|by|without|instead of|faced with|depending on|however|admittedly|nevertheless|more importantly|by contrast|in contrast|overall|on balance|for example|for instance)\b/i)
    || [])[1]?.toLowerCase() || ''
  const isConcessionGroup = group => {
    const text = String(byId(group[0])?.text || '')
    return /^\s*(although|even though)\b/i.test(text)
      || /^\s*while\s+I\s+acknowledge\b/i.test(text)
  }
  // Round 32/33: từ nối diễn ngôn (overall/on balance/however/
  // admittedly/nevertheless) đứng giữa câu là tự nhiên sau mệnh đề
  // phụ đưa lên đầu, sau cụm bối cảnh mở đầu ("For business
  // generally, overall, the opportunities…", de86), sau dấu chấm
  // phẩy/hai chấm, ngay sau chủ ngữ trần ("climate change,
  // overall, is…"; "schools, however, remain…"), và sau vị ngữ
  // mệnh đề chính đã hoàn chỉnh: sau cụm động từ ("I agree,
  // overall, that…"; "schools are well placed, on balance, to
  // teach…"; "I believe, however, …"; "roles should be open,
  // overall, to…"; "security is, overall, necessary"; "cooperation
  // should reinforce, overall, each other because…") hoặc sau bổ
  // ngữ của mệnh đề chính ngay trước adjunct ("contact is largely
  // positive, on balance, because…"). Từ nối dính vào mệnh đề
  // phụ/vế phối hợp khi mệnh đề chính chưa hoàn chỉnh ("emphasis,
  // however, because…"), xếp chồng
  // trước từ nối diễn ngôn khác ("…children; however, even so,
  // …", de23), chen giữa chủ ngữ và động từ của mệnh đề
  // quan hệ/than chưa đóng ("savings that many household goods,
  // on balance, provide make…", de5; "systems faster than
  // authorities, however, can expand them", de119), hoặc nằm
  // trong mệnh đề because/where chưa đóng thì bị từ chối.
  const balanceMedialOk = (order, pos) => {
    if (pos <= 0 || pos >= order.length - 1) return false
    const prev = byId(order[pos - 1])
    const next = byId(order[pos + 1])
    const prevText = String(prev?.text || '').trim()
    const nextText = String(next?.text || '').trim()
    const head34 = (String(byId(order[pos])?.text || '').trim()
      .match(/^(overall|on balance|all things considered|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance)\b/i)
      || [])[1]?.toLowerCase() || ''
    // Round 39 (D de67/de60): for example/for instance medial sau
    // tân ngữ/bổ ngữ đã trọn của mệnh đề chính, ngay trước rather
    // than/where, là parenthetical tự nhiên ("can protect a
    // species' last breeding site, for example, rather than divide
    // resources…"; "may reach the point, for example, where she
    // can hold…"). Mẫu đã kiểm tay trên corpus (39 vị trí
    // rather-than/where): chỉ nhận khi mảnh trước là complement/
    // main_clause của mệnh đề chính đã có chủ ngữ + động từ (hoặc
    // main_clause tự chứa động từ hữu hạn), mảnh trước không mở
    // đầu bằng mệnh đề phụ và không kết thúc ở giới từ/mạo từ bị
    // bỏ rơi. For example trong mệnh đề because/where chưa đóng
    // vẫn bị inSubordinate ở dưới từ chối; trước while/although
    // tương phản vẫn bị từ chối như round 34.
    const forExampleRatherWhere39 =
      ['for example', 'for instance'].includes(head34)
      && /^(rather than|where)\b/i.test(nextText)
      // verb_phrase phối hợp sau động từ chính đã trọn cũng thuộc
      // lớp này ("can decide … or save it for a quiet month, for
      // example, rather than having…", de11).
      && ['complement', 'main_clause', 'verb_phrase']
        .includes(prev?.role)
      && !/^(although|even though|while|when|if|because|since|unless|whereas|where)\b/i
        .test(prevText)
      && !/\b(of|for|with|from|in|on|at|to|by|the|a|an|this|that|these|those|their|its|his|her)\s*,?$/i
        .test(prevText)
      && (order.slice(0, pos - 1).some(id =>
            byId(id)?.role === 'verb_phrase')
        || (prev?.role === 'main_clause'
          && /\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|had)\b/i
            .test(prevText)))
    // Round 40 (D): for example/for instance medial sau bổ ngữ
    // đã trọn của mệnh đề chính, ngay trước adjunct even while/
    // without, là parenthetical tự nhiên ("may leave machinery
    // idle, for example, even while degree-holders struggle…";
    // "may practise as a doctor, for example, without completing
    // medical school…"). Phạm vi ví dụ là cả mệnh đề chính đứng
    // trước, adjunct theo sau vẫn bổ nghĩa cho mệnh đề đó. For
    // example trước while/although tương phản trần, trong mệnh
    // đề phụ chưa đóng, hoặc sau động từ chưa có tân ngữ vẫn bị
    // các guard dưới từ chối (negative controls).
    const forExampleAdjunct40 =
      ['for example', 'for instance'].includes(head34)
      && /^(even while|without)\b/i.test(nextText)
      && ['complement', 'main_clause', 'verb_phrase']
        .includes(prev?.role)
      && !/^(although|even though|while|when|if|because|since|unless|whereas|where)\b/i
        .test(prevText)
      && !/\b(of|for|with|from|in|on|at|to|by|the|a|an|this|that|these|those|their|its|his|her)\s*,?$/i
        .test(prevText)
      && (order.slice(0, pos - 1).some(id =>
            byId(id)?.role === 'verb_phrase')
        || (prev?.role === 'main_clause'
          && /\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|had)\b/i
            .test(prevText)))
    // Round 39 (D de32): overall/on balance không chen giữa danh
    // sách phối hợp bị cắt mảnh ("provide resources for
    // competitions, overall, training facilities and young
    // athletes, although…"): mảnh trước kết thúc bằng dấu phẩy ở
    // một mục của danh sách do giới từ/động từ chi phối, mảnh sau
    // là cụm danh từ tiếp nối danh sách (không động từ hữu hạn
    // trước dấu phẩy/mệnh đề phụ đầu tiên). Overall sau danh sách
    // đã trọn, trước although/because/but/động từ chính, không
    // thuộc lớp này.
    if (['overall', 'on balance', 'all things considered']
          .includes(head34)
        && /,\s*$/.test(prevText)
        && ['complement', 'main_clause', 'that_clause',
          'subject_np'].includes(prev?.role)
        && !/^(although|even though|even if|even when|while|when|where|if|because|since|unless|whereas|but|and|or|so|yet|provided|especially|particularly|by|with|without)\b/i
          .test(nextText)
        && (/(?:\b(?:for|of|in|on|with|from|to|by|including|such as)\s+[^,;]{1,70}|\b(?:provide|provides|provided|include|includes|included|offer|offers|fund|funds|funded|support|supports|cover|covers|finance|finances)\b[^.;]*),\s*$/i
            .test(prevText)
          || (prevText.match(/,/g) || []).length >= 2)
        && (() => {
          const segment39 = nextText.split(
            /,|\b(?:although|even though|because|while|when|if|whereas|since|unless)\b/i)[0]
          const words39 = segment39.toLowerCase()
            .match(/[a-z][a-z'-]*/g) || []
          // Mảnh sau mở đầu bằng động từ + tân ngữ ("outweigh its
          // economic benefits") là động từ chính sau chủ ngữ danh
          // sách đã trọn, không phải mục danh sách tiếp nối.
          const afterNext39 = String(
            byId(order[pos + 2])?.text || '').trim().toLowerCase()
          if ((BASE_VERBS.has(words39[0])
                || isFiniteVerb(words39[0]))
              && (['the', 'a', 'an', 'this', 'that', 'these',
                  'those', 'its', 'their', 'his', 'her', 'our',
                  'your', 'my', 'it', 'them', 'him', 'us', 'me']
                  .includes(words39[1] || '')
                || (words39.length === 1
                  && /^(the|a|an|this|that|these|those|its|their|his|her|our|your|my|it|them|him|us|me)\b/
                    .test(afterNext39)))) return false
          return words39.length >= 1
            && !words39.some(w => ['is', 'are', 'was', 'were', 'am',
                'can', 'could', 'should', 'will', 'would', 'may',
                'might', 'must', 'shall', 'cannot', 'has', 'have',
                'had', 'does', 'did', 'remain', 'remains', 'seem',
                'seems', 'become', 'becomes'].includes(w)
              || isFiniteVerb(w))
            && (words39.includes('and') || words39.includes('or')
              || (prevText.match(/,/g) || []).length >= 2
              // Mục cuối danh sách hai mục: mảnh sau là cụm danh
              // từ rồi mệnh đề phụ/hết câu, không phải chủ ngữ +
              // động từ chính ở mảnh kế ("for business generally,
              // overall, the opportunities outweigh…").
              || !afterNext39
              || /^(although|even though|because|while|when|if|whereas|since|unless|but)\b/
                .test(afterNext39))
        })()) {
      return false
    }
    // Round 37 (D minor #14): nevertheless/more importantly chen
    // giữa động từ chuyển tác và tân ngữ danh từ của nó cắt cụm
    // động từ + tân ngữ ("I believe, nevertheless, every
    // lawbreaker…"). Sau chủ ngữ ("companies, more importantly,
    // should…"), sau động từ lập trường + mệnh đề that, hoặc
    // trước bổ ngữ tính từ vị ngữ vẫn tự nhiên. Round 42 (D):
    // admittedly/for example chen sau động từ trước tân ngữ là
    // parenthetical tự nhiên ("can influence, admittedly, brand
    // familiarity"; "may need, for example, months…") nên không
    // thuộc lớp từ chối này nữa.
    // Nevertheless ngay trước because/since sau mệnh đề chính
    // (#14 "…prison sentence, nevertheless, because the law…")
    // xếp chồng tương phản lên lý do nên cũng bị từ chối;
    // however/on balance trước because giữ nguyên như round 33.
    // Round 42: parenthetical sau động từ không chen trước đại
    // từ tân ngữ trần hoặc particle của phrasal verb ("can give,
    // for example, them a chance…"; "could set, for example,
    // aside shared beds…"); trước cụm danh từ/giới từ đầy đủ
    // ("may need, for example, months…"; "may rely, for
    // example, on fees…") vẫn tự nhiên.
    if (['for example', 'for instance', 'admittedly']
          .includes(head34)
        && prev?.role === 'verb_phrase'
        && /^(them|it|him|her|us|me|aside|up|out|off|down|away)\b/i
          .test(nextText)) return false
    // Class-closure C26: nevertheless chen giữa động từ và tân
    // ngữ là parenthetical tự nhiên như admittedly/for example
    // ("Schools should teach, nevertheless, financial
    // literacy"; "Graduates should pay, nevertheless, the full
    // cost") nên chỉ more importantly còn bị từ chối ở vị trí
    // này — phạm vi nhấn mạnh của nó thu hẹp vào tân ngữ.
    if (head34 === 'more importantly'
        && prev?.role === 'verb_phrase'
        && next?.role === 'complement'
        && !/^(that|to|for|because|although|even though|while|when|if|as|but|and|or|only|each other|one another)\b/i
          .test(nextText)
        && !/\b(am|is|are|was|were|be|been|being|remain|remains|seem|seems|feel|feels|become|becomes)\s*$/i
          .test(prevText.replace(/[,;:]+$/, ''))) {
      return false
    }
    // Round 39: by/in contrast chen giữa chủ ngữ chưa trọn và
    // mệnh đề phụ ("a flight, by contrast, while travellers…")
    // cắt chủ ngữ khỏi động từ chính; medial tự nhiên là sau chủ
    // ngữ trước động từ, sau động từ/tân ngữ mệnh đề chính.
    if (['by contrast', 'in contrast'].includes(head34)
        && prev?.role === 'subject_np'
        && /^(although|even though|even if|even when|while|when|where|if|once|unless|whereas|because|since)\b/i
          .test(nextText)) return false
    if (head34 === 'nevertheless'
        && /^(because|since)\b/i.test(nextText)) return false
    // Admittedly/nevertheless/more importantly ngay trước mệnh
    // đề phụ ở stack cuối ("…brand familiarity, admittedly, even
    // when viewers…") xếp chồng nhượng bộ/nhấn mạnh lên mệnh đề
    // phụ đó; however/on balance trước although/because sau
    // mệnh đề chính hoàn chỉnh giữ nguyên như round 33/35.
    if (['nevertheless', 'admittedly', 'more importantly']
          .includes(head34)
        && /^(although|even though|even if|even when|while|when|where|if|once|whereas|unless|since)\b/i
          .test(nextText)) return false
    // More importantly medial chỉ tự nhiên sau chủ ngữ, sau mệnh
    // đề phụ đưa lên đầu đã đóng, hoặc sau dấu chấm phẩy; sau
    // động từ/bổ ngữ mệnh đề chính phạm vi nhấn mạnh thu hẹp
    // vào phần còn lại của mệnh đề.
    if (head34 === 'more importantly'
        && prev?.role !== 'subject_np'
        && !/[;:]\s*$/.test(prevText)
        && pos !== frontedSubordinateLength(order)) return false
    // Round 36 (D): từ nối chen cắt cấu trúc cố định của mảnh
    // kề bên là không tự nhiên dù vị trí medial nói chung được
    // nhận: (a) giữa động từ cụm và particle/giới từ của nó
    // ("should not take, on balance, on a duty…", #48; focus on,
    // rely on, carry out… cùng lớp — agree/disagree with là
    // parenthetical chuẩn nên không thuộc lớp này); (b) giữa
    // danh từ đầu cụm trong mệnh đề as/because chưa đóng và cụm
    // giới từ bổ nghĩa cho nó ("…as it drives scientific
    // innovation, however, with far-reaching benefits", #3).
    const prevWord36 = (prevText.replace(/[,;:]+$/, '')
      .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
    const nextHead36 = (nextText.match(/^[a-z][a-z'-]*/i)
      || [''])[0].toLowerCase()
    // Chỉ particle của phrasal verb thật (take on, carry out…):
    // động từ + giới từ bổ ngữ (benefit from, focus on, rely on)
    // chen however/on balance vào giữa vẫn là parenthetical tự
    // nhiên ("teams benefit, however, from speed").
    const phrasal36 = {
      take: ['on', 'off', 'over', 'up'], put: ['on', 'off', 'up', 'down'],
      carry: ['out', 'on'], bring: ['about', 'up'],
      set: ['up', 'off'], give: ['up'],
      look: ['after', 'into'],
    }
    if (prev?.role === 'verb_phrase'
        && next?.role === 'prepositional_phrase'
        && (phrasal36[prevWord36] || []).includes(nextHead36)) {
      return false
    }
    if (next?.role === 'prepositional_phrase'
        && ['main_clause', 'complement', 'that_clause']
          .includes(prev?.role)
        && !/[,;]\s*$/.test(prevText)
        && ids.indexOf(order[pos + 1])
          === ids.indexOf(order[pos - 1]) + 1
        && /,\s*(as|because|although|while|when|if)\b[^.;]*$/i
          .test(prevText)
        && ['with', 'for', 'of', 'in', 'on', 'at', 'from', 'to']
          .includes(nextHead36)) {
      return false
    }
    // Round 35: từ nối diễn ngôn nằm trong mệnh đề because chưa
    // đóng của mệnh đề chính ("I largely disagree because, when
    // rights are managed, however, the fees… can provide, however,
    // substantial support") thu hẹp phạm vi tương phản/tổng kết vào
    // mệnh đề lý do. Because đưa lên đầu câu đã đóng bằng dấu phẩy
    // ("Because…, I, however, disagree…") không thuộc lớp này:
    // mảnh because ở đó đứng trước mọi mảnh cố định.
    if (['overall', 'on balance', 'all things considered', 'however',
        'admittedly', 'nevertheless'].includes(head34)
        && order.slice(0, pos).some((id, i) =>
          /^because\b/i.test(String(byId(id)?.text || '').trim())
          && order.slice(0, i).some(x => !movable.has(x))
          // Từ nối đứng ngay sau mảnh because đã hoàn chỉnh và
          // trước mệnh đề although/but mới là đứng sau mệnh đề lý
          // do, không nằm trong nó ("…because it improves access…,
          // overall, even though…").
          && !(i === pos - 1
            && /^(although|even though|but)\b/i.test(nextText))
          // Dấu chấm phẩy đóng mệnh đề because trước đó, hoặc từ
          // nối đứng trước mệnh đề lý do/nhượng bộ mới sau mệnh đề
          // chính đã hoàn chỉnh, không còn nằm trong because cũ
          // ("…strongest there; on balance, overseas need…";
          // "…positive development, overall, because it saves…").
          && !order.slice(i, pos).some(x =>
            /;/.test(String(byId(x)?.text || '')))
          && !/^(because|since|although|even though|but)\b/i
            .test(nextText))) {
      return false
    }
    // Round 35/39: overall/on balance ngay sau dấu hai chấm dính
    // vào vế giải thích sau dấu hai chấm thay vì tổng kết cả câu
    // ("shares responsibility broadly evenly: overall, the state
    // guarantees…") nên bị từ chối, TRỪ mẫu lập trường ngôi một
    // đã kiểm tay (de32: "Overall, I largely disagree that … has
    // a negative impact on sport: overall, the promotional fees
    // provide…"): overall ở đó tổng kết lập trường của người
    // viết, vế sau hai chấm là bằng chứng cho lập trường đó.
    // Mẫu chặt: trước hai chấm có I + động từ lập trường, vế sau
    // hai chấm là mệnh đề độc lập có động từ hữu hạn, không phải
    // danh sách/mệnh đề phụ. Sau dấu chấm phẩy vẫn tự nhiên.
    if (['overall', 'on balance', 'all things considered']
          .includes(head34)
        && /:\s*$/.test(prevText)) {
      const stanceBeforeColon39 = order.slice(0, pos)
        .map(id => String(byId(id)?.text || '')).join(' ')
      const colonStance39 =
        /\bI\s+(?:largely\s+|completely\s+|firmly\s+|partly\s+)?(agree|disagree|believe|consider|regard|support|oppose|favour|favor)\b/i
          .test(stanceBeforeColon39)
        && !/^(although|even though|while|when|if|because|since|unless|whereas|but|and|or)\b/i
          .test(nextText)
        && (nextText.toLowerCase().match(/[a-z][a-z'-]*/g) || [])
          .some((w, i) => i > 0 && (['is', 'are', 'was', 'were',
              'can', 'could', 'should', 'will', 'would', 'may',
              'might', 'must', 'has', 'have', 'had'].includes(w)
            || isFiniteVerb(w) || BASE_VERBS.has(w)))
      if (!colonStance39) return false
    }
    // Round 35: overall/on balance ngay trước mệnh đề while/when
    // đầy đủ thu hẹp phạm vi tổng kết vào mệnh đề đó ("the benefits,
    // overall, when facilities become costly…"; "road safety,
    // overall, while training… remain necessary"). While rút gọn
    // (while still supporting…) là nhượng bộ phụ của mệnh đề chính
    // nên không thuộc lớp này. Ngược lại overall trước although/
    // even though sau mệnh đề chính/lý do đã hoàn chỉnh là tổng kết
    // cả lập trường kèm nhượng bộ cuối câu, tự nhiên ("…access to
    // useful information and services, overall, even though
    // intrusive targeting needs restraint").
    if (['overall', 'on balance', 'all things considered']
          .includes(head34)) {
      // "while training and safer infrastructure remain necessary"
      // là mệnh đề đầy đủ (chủ ngữ gerund + remain), không phải
      // while rút gọn; while + V-ing không động từ hữu hạn theo sau
      // mới là rút gọn.
      const reducedWhileWhen35 = /^(while|when)\s+(?:still\s+|not\s+|only\s+|even\s+)?[a-z]+ing\b/i
          .test(nextText)
        && !/\b(is|are|was|were|remain|remains|can|could|should|will|would|may|might|must|has|have)\b/i
          .test(nextText)
      if (/^(while|when)\b/i.test(nextText)
          && !reducedWhileWhen35) return false
      if (/^(although|even though)\b/i.test(nextText)
          && ['complement', 'main_clause', 'that_clause',
            'subordinate_clause', 'adverbial',
            'prepositional_phrase'].includes(prev?.role)
          && !/^(although|even though|while|when|if|unless|whereas)\b/i
            .test(prevText)) return true
    }
    // Round 35: từ nối chen giữa mệnh đề that và cụm giới từ bổ
    // nghĩa cho danh từ trong mệnh đề that cắt cụm danh từ + PP
    // ("is the best single measure, overall, for improving road
    // safety").
    if (prev?.role === 'that_clause'
        && next?.role === 'prepositional_phrase') return false
    if (/^(even so|nevertheless|however|admittedly|overall|on balance|all things considered|in contrast|by contrast|on the other hand|for example|for instance)\b/i
        .test(nextText)) return false
    // Round 34: overall/on balance chen cuối vế đầu trước but là
    // tự nhiên ("benefit from international content, overall, but
    // strong domestic production…"); however/admittedly/for
    // example trước but xếp chồng tương phản/ví dụ nên bị từ chối.
    if (/^(but|so|yet|and|or)\b/i.test(nextText)
        && !(['overall', 'on balance', 'all things considered']
            .includes(head34) && /^but\b/i.test(nextText)
          && ['complement', 'main_clause', 'that_clause', 'adverbial',
            'prepositional_phrase'].includes(prev?.role))) {
      return false
    }
    // Round 34: for example/for instance medial chỉ tự nhiên sau
    // chủ ngữ ("a technician…, for example, can be earning…"),
    // sau cụm bối cảnh/mệnh đề phụ mở đầu đã đóng, hoặc sau dấu
    // chấm phẩy; trước mệnh đề tương phản (while/although…)
    // nó thu hẹp phạm vi ví dụ vào mệnh đề phụ đó ("experience,
    // for example while a classmate…") nên bị từ chối.
    if (['for example', 'for instance'].includes(head34)
        && /^(although|even though|even if|even when|while|when|where|once|unless|whereas|but)\b/i
          .test(nextText)
        && !forExampleRatherWhere39) return false
    // Round 34: từ nối diễn ngôn xếp chồng ngay sau overall/
    // however/on balance cuối mệnh đề ("negative overall however,
    // for many communities") là hai từ nối chồng phạm vi, thiếu
    // dấu phẩy tách, nên bị từ chối.
    if (/\b(overall|however|on balance|admittedly|nevertheless)\s*,?$/i
        .test(prevText)) return false
    // Từ nối chen giữa động từ và bổ ngữ so sánh/đại từ tân ngữ
    // bỏ rơi bổ ngữ đó ("systems, however, faster than authorities
    // can expand them", de119; "can expand, admittedly, them").
    if (prev?.role === 'verb_phrase'
        && (/^(faster|more|less|better|worse|higher|lower|greater|than)\b[^.]*\bthan\b/i
            .test(nextText)
          || /^(them|it|him|her|us|me)\.?$/i.test(nextText))) {
      return false
    }
    if (/\b(even|especially|only|simply|merely)\s*,?$/i
        .test(prevText)) return false
    const beforeIds = order.slice(0, pos - 1)
    const semiAt = beforeIds.map(id =>
      /;\s*$/.test(String(byId(id)?.text || '').trim()))
      .lastIndexOf(true)
    const inSubordinate = beforeIds.slice(semiAt + 1).some(id => {
      const text = String(byId(id)?.text || '').trim()
      // Round 34: mệnh đề phụ movable đưa lên đầu câu đã đóng
      // bằng dấu phẩy ở dạng initial ("Because…, I, however,
      // disagree…"; "Because…, I completely agree, overall,
      // that…") không còn là mệnh đề chưa đóng chứa từ nối.
      const frontedClosed = movable.has(id)
        && order.indexOf(id) < frontedSubordinateLength(order)
      return /^(because|where|when|while|since|unless|whereas)\b/i
          .test(text)
        && !frontedClosed
        && !/[,;:]\s*$/.test(text)
        && !(prev?.role === 'main_clause'
          && /^and\s+/i.test(prevText)
          && /^(when|while|if|although)\b/i.test(text))
    }) || /\b(because|although|while|when|whereas)\b[^,;:]*$/i
        .test(prevText)
        && ['adverbial', 'prepositional_phrase'].includes(prev?.role)
    if (pos === frontedSubordinateLength(order)
        && frontedSubordinateLength(order) > 0) return true
    if (/[;:]\s*$/.test(prevText)) return true
    if (prev?.role === 'subject_np'
        || /^(i|we|they|he|she|it|this|that)\s*$/i.test(prevText)) {
      // Round 34: chủ ngữ gerund chưa trọn — mảnh chủ ngữ kết thúc
      // ở danh từ, phân từ bổ nghĩa nằm ở mảnh động từ kế tiếp và
      // động từ chính nằm trong mảnh bổ ngữ sau đó ("replacing …
      // chain outlets, however, found elsewhere removes…"): however
      // chen trong cụm gerund, không phải sau chủ ngữ hoàn chỉnh.
      const afterNext34 = byId(order[pos + 2])
      if (/^[a-z]+ing\b/i.test(prevText)
          && next?.role === 'verb_phrase'
          && (/^[a-z]+(ed|en)$/i.test(nextText)
            || /^(found|known|located|based|made|given|taken|built|written|chosen|shown|seen|done|set|put|left|kept|held|brought|taught|sold|bought|sent|spent|lost|won|grown|drawn|broken|spoken|driven|hidden|forgotten|born|paid|met|led|read|grown)$/i
              .test(nextText))
          && afterNext34
          && /\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|removes|remove|creates|create|makes|make|shows|show|means|mean|leads|lead|causes|cause|reduces|reduce|increases|increase|supports|support|provides|provide|offers|offer|helps|help|allows|allow|requires|require|needs|need)\b/i
            .test(String(afterNext34.text || ''))) return false
      // Round 34 finisher: for example chen sau mảnh chủ ngữ chưa
      // trọn — đầu cụm/động từ chính nằm ở mảnh kế tiếp ("a town
      // that … enforces its speed, for example, limits consistently
      // can reduce…"; "learned to repeat, for instance, approved
      // opinions may be unable…"; "for a secure, for example, home
      // may…"; "listens to staff, for example, concerns before …
      // may identify…"). Mảnh động từ kế tiếp mở bằng danh từ/tính
      // từ tiếp nối rồi mới tới trợ động từ chính thì chủ ngữ chưa
      // đóng; chủ ngữ đại từ trần ("they, for example, oppose
      // would face…") là mệnh đề quan hệ thật nên giữ.
      if (['for example', 'for instance'].includes(head34)
          && next?.role === 'verb_phrase'
          && !/^(i|we|they|he|she|it|this|that)\s*$/i.test(prevText)) {
        const nextWords34 = nextText.toLowerCase()
          .match(/[a-z][a-z'-]*/g) || []
        const aux34 = ['can', 'could', 'may', 'might', 'should',
          'will', 'would', 'must', 'is', 'are', 'was', 'were',
          'has', 'have', 'had', 'cannot']
        const afterWords34 = String(afterNext34?.text || '')
          .toLowerCase().match(/[a-z][a-z'-]*/g) || []
        if (!aux34.includes(nextWords34[0])
            && (nextWords34.slice(1, 4)
                .some(w => aux34.includes(w))
              || (nextWords34.length === 1
                && afterWords34.slice(0, 6)
                  .some(w => aux34.includes(w)))
              // "from a low-income, for example, family removes…":
              // mảnh chủ ngữ kết thúc ở tính từ (gạch nối) chưa có
              // đầu cụm, mảnh kế tiếp là danh từ đầu cụm + động từ
              // chính ngôi ba.
              || (/[a-z]-[a-z]+$/i.test(prevText)
                && nextWords34.length >= 2
                && /s$/.test(nextWords34[1])))) return false
      }
      const tail = prevText.match(
        /\b(that|who|which|than)\s+([^,;]+)$/i)
      // Round 38 (D de10): mệnh đề quan hệ đã trọn trong mảnh chủ
      // ngữ ("a graduate who combines computing with business or
      // design, for example, can move…") thì for example medial
      // sau chủ ngữ là tự nhiên. isFiniteVerb chỉ tra BASE_VERBS
      // nên "combines" (gốc combine nằm ở FINITE_VERBS) từng bị
      // coi là đuôi quan hệ chưa có động từ và trật tự medial bị
      // từ chối. Bằng chứng hữu hạn cục bộ ở đuôi quan hệ: từ đầu
      // sau who/which/that là dạng -s/-es/-ed mà gốc có trong
      // FINITE_VERBS, hoặc chủ ngữ + động từ hữu hạn trong đuôi.
      // Danh từ số nhiều sau who ("who students…") không có gốc
      // động từ trong lexicon nên vẫn bị coi là chưa trọn.
      const tailWords38 = tail
        ? tail[2].toLowerCase().match(/[a-z][a-z'-]*/g) || [] : []
      const stem38 = w => [w, w.replace(/ies$/, 'y'),
        w.replace(/es$/, ''), w.replace(/s$/, ''),
        w.replace(/es$/, 'e'), w.replace(/s$/, 'e'),
        w.replace(/ied$/, 'y'), w.replace(/ed$/, ''),
        w.replace(/ed$/, 'e')]
      const relativeFinite38 = !!tail && (
        (tailWords38.length >= 2
          && /(s|es|ed)$/.test(tailWords38[0])
          && stem38(tailWords38[0]).some(stem => FINITE_VERBS.has(stem)))
        || tailWords38.some((w, i) => i > 0
          && (AUXILIARY_WORDS.has(w) || isFiniteVerb(w)
            || (/(s|es|ed)$/.test(w)
              && stem38(w).some(stem => FINITE_VERBS.has(stem))))))
      if (tail && tail.index > 0 && !relativeFinite38
          && !/^(for|in|on|at|with|from|of|to|by)\b/i
            .test(tail[2].trim())
          && !/\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|cannot)\b/i
            .test(tail[2])
          && !tail[2].toLowerCase().split(/[^a-z'-]+/)
            .some(w => isFiniteVerb(w) || AUXILIARY_WORDS.has(w))
          && (next?.role === 'verb_phrase'
            || /^(is|are|was|were|can|could|should|will|would|may|might|must|has|have)\b/i
              .test(nextText))) return false
      return true
    }
    if (inSubordinate) return false
    // Mệnh đề phụ nhượng bộ/điều kiện đưa lên đầu đã đóng bằng dấu
    // phẩy, từ nối đứng ngay trước chủ ngữ mệnh đề chính
    // ("Although advertising can encourage dissatisfaction,
    // overall, its possible benefits…").
    if (['concession_clause', 'subordinate_clause',
        'condition_clause'].includes(prev?.role)
        && /,\s*$/.test(prevText)
        && (next?.role === 'subject_np'
          || /^(i|we|they|he|she|it|this|that)\b/i.test(nextText))) {
      return true
    }
    if (prev?.role === 'verb_phrase') {
      // Round 34: từ nối không chen giữa giới từ bị bỏ rơi và tân
      // ngữ của nó ("benefit from, overall, international
      // content"; "disagree with, however, this view"), giữa động
      // từ tiếp diễn be + V-ing và tân ngữ ("are driving, overall,
      // animal populations down"), hoặc sau phân từ bổ nghĩa trong
      // chủ ngữ gerund chưa trọn ("outlets found, however,
      // elsewhere removes…"). Sau động từ từ vựng hoàn chỉnh
      // ("I believe, however, …"; "I agree, overall, that…") vẫn
      // tự nhiên.
      const prevWord34 = (prevText.replace(/[,;:]+$/, '')
        .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
      if (['from', 'to', 'for', 'with', 'on', 'in', 'at', 'of', 'by',
          'into', 'against', 'over', 'under', 'through', 'between',
          'among', 'about', 'towards', 'toward'].includes(prevWord34)) {
        return false
      }
      if (/\b(am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+ing$/i
            .test(prevText.replace(/[,;:]+$/, ''))
          && next?.role === 'complement'
          && !/^(because|although|while|when|if|to|for|with|in|on|at|by)\b/i
            .test(nextText)) return false
      const beforePrev34 = byId(order[pos - 2])
      if ((/^[a-z]+(ed|en)$/i.test(prevText)
            || /^(found|known|located|based|made|given|taken|built|written|chosen|shown|seen|done|set|put|left|kept|held|brought|taught|sold|bought|sent|spent|lost|won|grown|drawn|broken|spoken|driven|hidden|forgotten|born|paid|met|led|read)$/i
              .test(prevText))
          && beforePrev34?.role === 'subject_np'
          && /^[a-z]+ing\b/i.test(String(beforePrev34.text || ''))) {
        return false
      }
      // Round 35/42: for example chen giữa động từ và bổ ngữ là
      // parenthetical tự nhiên, cả bổ ngữ nguyên mẫu to V ("one
      // household may want, for example, to travel frequently…")
      // lẫn tân ngữ danh từ ("a worker may need, for example,
      // months to complete training…"). Đại từ tân ngữ trần và
      // bổ ngữ so sánh vẫn bị guard phía trên từ chối ("can
      // expand, for example, them" không tự nhiên).
      if (['for example', 'for instance'].includes(head34)) {
        return ['adverbial', 'complement', 'main_clause',
            'that_clause', 'prepositional_phrase']
            .includes(next?.role)
          && !/^(them|it|him|her|us|me)\.?$/i.test(nextText)
      }
      // Round 35: từ nối diễn ngôn chen giữa động từ chuyển tác và
      // tân ngữ của nó cắt cụm động từ + tân ngữ ("can outweigh,
      // overall, the benefits"; "justifies, overall, continued
      // listening and research"). However/admittedly chen giữa
      // động từ và tân ngữ là parenthetical chuẩn ("can address,
      // admittedly, some social causes") nên không thuộc lớp này;
      // chỉ overall/on balance tổng kết bị cắt khỏi mệnh đề nó
      // tổng kết. Động từ lập trường/quy chiếu
      // (believe/consider/regard/agree…), copula và động từ nhẹ
      // (is/remain/has…) + bổ ngữ mệnh đề/tính từ vẫn tự nhiên
      // ("I believe, however, companies should…"; "security is,
      // overall, necessary").
      if (['overall', 'on balance', 'all things considered']
            .includes(head34)
          && next?.role === 'complement'
          && !/^(that|to|for|because|although|even though|while|when|if|as|but|and|or|each other|one another)\b/i
            .test(nextText)) {
        const lastVerb35 = (prevText.replace(/[,;:]+$/, '')
          .match(/[a-z][a-z'-]*$/i) || [''])[0].toLowerCase()
        const stanceVerb35 = ['believe', 'believes', 'consider',
          'considers', 'regard', 'regards', 'agree', 'agrees',
          'disagree', 'disagrees', 'argue', 'argues', 'claim',
          'claims', 'think', 'thinks', 'feel', 'feels', 'seem',
          'seems', 'remain', 'remains', 'am', 'is', 'are', 'was', 'were',
          'be', 'been', 'being', 'has', 'have', 'had', 'oppose',
          'opposes', 'favour', 'favours', 'favor', 'favors',
          'support', 'supports', 'acknowledge', 'acknowledges']
        // Bị động + only ("should be concentrated, on balance, only
        // on species…") là parenthetical tự nhiên sau vị ngữ đã
        // hoàn chỉnh, không cắt động từ + tân ngữ.
        if (!stanceVerb35.includes(lastVerb35)
            && !(/\b(am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?[a-z]+(ed|en)$/i
                .test(prevText.replace(/[,;:]+$/, ''))
              && /^only\b/i.test(nextText))) return false
      }
      return true
    }
    if (['for example', 'for instance'].includes(head34)
        && !(pos === 1 && /,\s*$/.test(prevText)
          && ['prepositional_phrase', 'adverbial'].includes(prev?.role))
        // For example trước because/since/if sau mệnh đề chính
        // hoàn chỉnh là ví dụ bằng lý do/điều kiện ("can send
        // their children to a good school, for example, because
        // tax revenue pays for both"), phạm vi không vỡ như trước
        // while/although tương phản.
        && !(/^(because|since|if)\b/i.test(nextText)
          && ['complement', 'main_clause', 'that_clause', 'adverbial',
            'prepositional_phrase'].includes(prev?.role)
          && !/^(although|even though|while|when|if|because|since|unless|whereas)\b/i
            .test(prevText))
        && !forExampleRatherWhere39
        && !forExampleAdjunct40) {
      return false
    }
    if (['complement', 'main_clause', 'that_clause', 'adverbial',
        'prepositional_phrase'].includes(prev?.role)
        && !/^(because|although|even though|while|when|if|where|since|unless|whereas)\b/i
          .test(prevText)) {
      return true
    }
    // Cụm bối cảnh/giới từ mở đầu kết thúc bằng dấu phẩy, hoặc mệnh
    // đề phụ movable đã đưa lên đầu ngay trước từ nối.
    if (pos === 1 && /,\s*$/.test(prevText)
        && ['prepositional_phrase', 'adverbial'].includes(prev?.role)) {
      return true
    }
    if (movable.has(order[pos - 1]) && /,\s*$/.test(prevText)) {
      return true
    }
    return false
  }
  const movableEndsOk = order => {
    let initial = 0, final = 0
    const finalGroups = [], frontedGroups = []
    for (const group of movableGroups) {
      // Nhóm movable (mệnh đề phụ bị cắt hai mảnh) phải đứng thành
      // một khối liên tục đúng thứ tự gốc ở đầu, cuối, hoặc (từ nối
      // diễn ngôn) giữa câu ở vị trí tự nhiên.
      const positions = group.map(id => order.indexOf(id))
      const contiguous = positions.every((pos, i) =>
        pos === positions[0] + i)
      if (!contiguous) return false
      const beforeGroup = order.slice(0, positions[0])
      const afterGroup = order.slice(positions[positions.length - 1] + 1)
      // Round 35: although/even though medial ngay trước mệnh đề
      // because cố định, sau mệnh đề chính đã hoàn chỉnh, là nhượng
      // bộ cho cả lập trường ("I regard the trend as mainly
      // positive, although … needs careful handling, because the
      // search connects generations").
      const althoughMedial35 = group.length === 1
        && /^(although|even though)\b/i
          .test(String(byId(group[0])?.text || '').trim())
        && positions[0] > 0 && positions[0] < order.length - 1
        && /^(because|since)\b/i
          .test(String(byId(order[positions[0] + 1])?.text || '')
            .trim())
        // Round 37 (D): because là khối movable ở stack cuối thì
        // main > concession > because bị từ chối (because dính
        // vào mệnh đề nhượng bộ, không có dấu phẩy đóng); although
        // medial trước because CỐ ĐỊNH của câu gốc (round 35 #35)
        // vẫn tự nhiên.
        && !movable.has(order[positions[0] + 1])
        && ['complement', 'main_clause', 'that_clause']
          .includes(byId(order[positions[0] - 1])?.role)
      // Round 36 (D): nhượng bộ while medial trước because như
      // although ("I largely oppose …, while I acknowledge …,
      // because broad restrictions…", #50); while mở đầu đứng
      // ngay sau dấu chấm phẩy trước mệnh đề độc lập thứ hai
      // ("…uniform provision; while I acknowledge…, I favour
      // targeted support…", #12); when/if medial sau mệnh đề
      // chính đã hoàn chỉnh, trước vế and/so hoặc while nhượng
      // bộ ("…commute into one congested centre when employees
      // move…, and housing demand shifts…", "…shifts with them,
      // when employees move…, so…", #46; "…supplying most
      // staple foods … if shipping is disrupted, while imports
      // are delayed", #57). When/if gốc phải ở đầu câu hoặc ngay
      // sau từ nối mở đầu; when/if lồng cuối câu dời vào giữa
      // không thuộc mẫu này.
      const groupText36 = String(byId(group[0])?.text || '').trim()
      const prevChunk36 = byId(order[positions[0] - 1])
      const nextChunk36 = byId(order[positions[0] + 1])
      const medial36 = group.length === 1
        && positions[0] > 0 && positions[0] < order.length - 1
        && ((/^while\b/i.test(groupText36)
            && /^(because|since)\b/i
              .test(String(nextChunk36?.text || '').trim())
            && !movable.has(order[positions[0] + 1])
            && ['complement', 'main_clause', 'that_clause']
              .includes(prevChunk36?.role))
          || (/^while\s+I\s+acknowledge\b/i.test(groupText36)
            && ids.indexOf(group[0]) === 0
            && /;\s*$/.test(String(prevChunk36?.text || '').trim())
            && nextChunk36?.role === 'main_clause')
          || (/^(when|if)\b/i.test(groupText36)
            && ids.indexOf(group[0]) <= 1
            && ['complement', 'main_clause', 'that_clause',
              'prepositional_phrase'].includes(prevChunk36?.role)
            && !/^(although|even though|while|when|if|because|since|unless|whereas)\b/i
              .test(String(prevChunk36?.text || '').trim())
            && ((nextChunk36?.role === 'main_clause'
                && /^(and|so|but)\b/i
                  .test(String(nextChunk36?.text || '').trim()))
              || /^(while|although|even though)\b/i
                .test(String(nextChunk36?.text || '').trim()))))
      // Round 37 (D #25): khối when bị cắt hai mảnh ở đúng vị trí
      // gốc giữa câu, ngay trước mệnh đề độc lập sau dấu chấm
      // phẩy, là trật tự gốc; đưa lên đầu câu cũng tự nhiên
      // (quota đầu), xuống cuối sau mệnh đề chấm phẩy bị
      // discourseScopeBad từ chối.
      const whenSemiMedial37 = group.length === 2
        && /^when\b/i.test(groupText36)
        && positions[0] === ids.indexOf(group[0])
        && positions[0] > 0
        && byId(order[positions[positions.length - 1] + 1])?.role
          === 'main_clause'
        && /;\s*$/.test(String(
          byId(group[group.length - 1])?.text || '').trim())
      // Round 40 (D): ba vị trí medial giữ nguyên phạm vi gốc:
      // - while nhượng bộ đứng đầu vế sau dấu hai chấm ("…life:
      //   while shared traditions sustain identity, enduring
      //   principles can guide…"): while gốc ở cuối vế hai chấm,
      //   đưa lên đầu chính vế đó, không đưa lên đầu toàn câu
      //   (fronting qua hai chấm vẫn bị discourseScopeBad từ
      //   chối như round 35).
      // - if điều kiện chen sau mệnh đề chính đã trọn, ngay
      //   trước mệnh đề since/because cố định ("The decision
      //   affects others as well, if one member cannot continue,
      //   since a group may have to stop…"): điều kiện bổ nghĩa
      //   cho mệnh đề chính, lý do theo sau vẫn của mệnh đề
      //   chính. If nằm trong mệnh đề since, trước vế or phối
      //   hợp, vẫn bị từ chối.
      // - even though/although nhượng bộ chen sau mệnh đề
      //   because đã trọn, ngay trước vế and + động từ nguyên
      //   mẫu dùng chung chủ ngữ ("…because they restrict
      //   freedom even though they protect employees, and make
      //   it harder…"): nhượng bộ dính vào vế because đứng
      //   trước, vế and vẫn phối hợp với động từ của vế đó.
      //   Even though trước and + cụm danh từ/mệnh đề độc lập
      //   khác chủ ngữ không thuộc lớp này.
      const medial40 = group.length === 1
        && positions[0] > 0 && positions[0] < order.length - 1
        && ((/^while\b/i.test(groupText36)
            && /:\s*$/.test(String(prevChunk36?.text || '').trim())
            && ['main_clause', 'subject_np'].includes(nextChunk36?.role)
            && ids.indexOf(group[0]) > 0
            && chunks.slice(0, ids.indexOf(group[0]))
              .some(c => String(c.text || '').includes(':'))
            && ids.indexOf(nextChunk36.id) < ids.indexOf(group[0]))
          || (/^if\b/i.test(groupText36)
            && ['complement', 'main_clause', 'that_clause']
              .includes(prevChunk36?.role)
            && !/^(although|even though|while|when|if|because|since|unless|whereas)\b/i
              .test(String(prevChunk36?.text || '').trim())
            && /^(since|because)\b/i
              .test(String(nextChunk36?.text || '').trim())
            && !movable.has(order[positions[0] + 1])
            && (order.slice(0, positions[0] - 1).some(id =>
                  byId(id)?.role === 'verb_phrase')
              || (prevChunk36?.role === 'main_clause'
                && /\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|had)\b/i
                  .test(String(prevChunk36?.text || '')))))
          || (/^(although|even though)\b/i.test(groupText36)
            && ['subordinate_clause', 'complement', 'main_clause']
              .includes(prevChunk36?.role)
            && (/^(because|since)\b/i
                .test(String(prevChunk36?.text || '').trim())
              || order.slice(0, positions[0]).some(id =>
                /^(because|since)\b/i
                  .test(String(byId(id)?.text || '').trim())))
            && ['verb_phrase', 'main_clause']
              .includes(nextChunk36?.role)
            && /^and\s+[a-z][a-z'-]*\b/i
              .test(String(nextChunk36?.text || '').trim())
            && BASE_VERBS.has((String(nextChunk36?.text || '')
                .trim().toLowerCase()
                .match(/^and\s+([a-z][a-z'-]*)/) || [])[1] || '')
            && !movable.has(order[positions[0] + 1])))
      // Round 41 (D): hai vị trí medial giữ nguyên phạm vi gốc:
      // - if điều kiện chen sau mệnh đề chính đã trọn (chủ ngữ +
      //   động từ + bổ ngữ), ngay trước adjunct without/by cuối
      //   câu ("The learner can decide which step needs more time
      //   if the course gives useful feedback, without waiting…"):
      //   điều kiện bổ nghĩa cho mệnh đề chính, adjunct theo sau
      //   vẫn của mệnh đề đó. If gốc phải ở đầu câu.
      // - rather than + V-ing đứng đầu vế sau chấm phẩy, ngay
      //   trước lập trường ngôi một ("…core subjects; rather than
      //   making it a separate subject, I therefore favour…").
      const medial41 = group.length === 1
        && positions[0] > 0 && positions[0] < order.length - 1
        && ((/^if\b/i.test(groupText36)
            && ids.indexOf(group[0]) === 0
            && ['complement', 'main_clause', 'that_clause',
              'verb_phrase']
              .includes(prevChunk36?.role)
            && !/^(although|even though|while|when|if|because|since|unless|whereas)\b/i
              .test(String(prevChunk36?.text || '').trim())
            // REOPEN C26: if chen giữa hai VP phối hợp sau VP
            // đầu đã trọn (check the measurements if one side is
            // longer, and try again…; select a poor fit if…, and
            // incur…) và if trước PP adjunct cuối câu sau VP bị
            // động/trọn (can be repeated if…, on most weekdays).
            // If cắt động từ khỏi tân ngữ/PP bổ ngữ (may have
            // if…, less time; can remain if…, in accommodation)
            // vẫn bị từ chối vì prev/next không khớp mẫu.
            && ((['adverbial', 'prepositional_phrase']
                .includes(nextChunk36?.role)
              && (/^(without|by|instead of)\b/i
                  .test(String(nextChunk36?.text || '').trim())
                || (positions[0] === order.length - 2
                  && /^(on|in|during|at|with|without)\b/i
                    .test(String(nextChunk36?.text || '').trim())
                  && (prevChunk36?.role === 'complement'
                    || /\b(can|could|should|will|would|may|might|must)\s+be\s+[a-z]+(ed|en)\b/i
                      .test(String(prevChunk36?.text || ''))))))
              || (['verb_phrase', 'main_clause']
                  .includes(nextChunk36?.role)
                && /^(and|or)\s+[a-z][a-z'-]*\b/i
                  .test(String(nextChunk36?.text || '').trim())
                && BASE_VERBS.has((String(nextChunk36?.text || '')
                    .trim().toLowerCase()
                    .match(/^(?:and|or)\s+([a-z][a-z'-]*)/)
                  || [])[1] || '')))
            && !movable.has(order[positions[0] + 1])
            && order.slice(0, positions[0]).some(id =>
                byId(id)?.role === 'verb_phrase'
                || /\b(is|are|was|were|can|could|should|will|would|may|might|must|has|have|had|cannot)\b/i
                  .test(String(byId(id)?.text || ''))))
          || (/^rather than\s+[a-z]+ing\b/i.test(groupText36)
            && /;\s*$/.test(String(prevChunk36?.text || '').trim())
            && nextChunk36?.role === 'main_clause'
            && /^I\s+(therefore\s+|largely\s+|firmly\s+|completely\s+)?(favour|favor|agree|disagree|believe|consider|support|oppose|prefer)\b/i
              .test(String(nextChunk36?.text || '').trim())
            && !movable.has(order[positions[0] + 1])))
      // REOPEN C26: nhóm movable mới suy (because trước while,
      // it is claimed chen giữa…) ở đúng vị trí gốc giữa câu là
      // trật tự câu mẫu, luôn tự nhiên.
      const originalMedial44 = positions.every((pos, i) =>
          pos === ids.indexOf(group[i]))
        && (positions[0] === 0
          || order[positions[0] - 1] === ids[positions[0] - 1])
        && (positions[positions.length - 1] === order.length - 1
          || order[positions[positions.length - 1] + 1]
            === ids[positions[positions.length - 1] + 1])
      // REOPEN2: mệnh đề phụ ở vị trí gốc, nhượng bộ movable
      // chen ngay sau nó rồi vế and/or + động từ tiếp nối mệnh
      // đề phụ (because … even though … and make …) là medial
      // tự nhiên, không tính quota đầu/cuối.
      const medial45 = positions[0] === ids.indexOf(group[0])
        && /^(because|since|although|even though|while|when|if)\b/i
          .test(groupText36)
        && movable.has(order[positions[positions.length - 1] + 1])
        && /^(although|even though|while)\b/i.test(String(
            byId(order[positions[positions.length - 1] + 1])
              ?.text || '').trim())
        && /^(and|or)\s+[a-z][a-z'-]*\b/i.test(String(
            byId(order[positions[positions.length - 1] + 2])
              ?.text || '').trim())
      // REOPEN4 C26: because tách khỏi vế and độc lập vẫn ở
      // đúng vị trí gốc so với các mảnh cố định khi nhượng bộ
      // khác đưa lên đầu ("Even though…, I regard…, because
      // repeated alerts amplify anxiety and unverified reports
      // can spread…"): medial gốc, không tính quota đầu/cuối.
      const becauseAndMedial47 = group.length === 1
        && /^(because|since)\b/i.test(groupText36)
        && order[positions[0] + 1]
          === ids[ids.indexOf(group[0]) + 1]
        && /^and\b/i.test(String(nextChunk36?.text || '').trim())
        && order.slice(0, positions[0])
            .filter(id47 => !movable.has(id47)).join('|')
          === chunks.slice(0, ids.indexOf(group[0]))
            .filter(c47 => !movable.has(c47.id))
            .map(c47 => c47.id).join('|')
      if (originalMedial44 || becauseAndMedial47
          || althoughMedial35 || medial36
          || whenSemiMedial37 || medial40 || medial41
          || medial45) {
        // Nhượng bộ medial tự nhiên: không tính quota đầu/cuối.
      } else if (isDiscourseGroup(group)
          && balanceMedialOk(order, positions[0])) {
        // Từ nối diễn ngôn medial ở vị trí tự nhiên (kể cả ngay
        // trước adjunct movable ở cuối câu): không tính vào quota
        // đầu/cuối câu và không phải stack cuối dính vào adjunct.
      } else if (beforeGroup.every(id => movable.has(id))
          && positions[0] === 0
          && /^rather than\b/i.test(groupText36)
          && !(assembly.movable || []).find(g =>
              (Array.isArray(g) ? g : g?.ids || [])
                .includes(group[0]))
            ?.variants?.[group[0]]?.initial) {
        // Round 41: rather-than chỉ chào dạng medial/final (phạm vi
        // vế sau chấm phẩy) thì đưa lên đầu toàn câu là sai phạm vi.
        return false
      } else if (positions[0] === 1 && beforeGroup.length === 1
          && !isDiscourseGroup(group)
          && /^(for example|for instance|in conclusion|overall|on balance|more importantly|admittedly|however|nevertheless|in summary|to conclude),?$/i
            .test(String(byId(beforeGroup[0])?.text || '').trim())) {
        // REOPEN3 C26: adjunct ngay sau từ nối mở đầu ("In
        // conclusion, where a voluntary transfer is documented,
        // return should be…", de106) là vị trí đầu câu tự nhiên,
        // dạng medial viết thường + dấu phẩy; trước đây bị từ
        // chối vì chunk mở đầu cố định không thuộc movable.
        initial++
        frontedGroups.push({ group, pos: positions[0] })
      } else if (beforeGroup.every(id => movable.has(id))) {
        // Round 32: hai adjunct đưa lên đầu câu là trật tự tự
        // nhiên ("Although…, because…, I give greater weight…"),
        // không chỉ một adjunct ở đầu + một ở cuối.
        initial++
        frontedGroups.push({ group, pos: positions[0] })
      } else if (afterGroup.every(id => movable.has(id))) {
        // Hai adjunct xếp chồng ở cuối câu là tự nhiên
        // ("…because X, although Y"; "…although Y, because X"
        // cũng vậy: because vẫn giải thích cho mệnh đề chính).
        final++
        finalGroups.push({ group, pos: positions[0] })
      } else return false
    }
    finalGroups.sort((a, b) => a.pos - b.pos)
    frontedGroups.sort((a, b) => a.pos - b.pos)
    // Hai mệnh đề nhượng bộ xếp chồng cùng một đầu câu (while I
    // acknowledge… + although…, de17/de8 intro2) làm phạm vi nhượng
    // bộ chồng chéo, không tự nhiên dù từng mệnh đề riêng lẻ đổi
    // vị trí được.
    if (finalGroups.filter(x => isConcessionGroup(x.group)).length >= 2
        || frontedGroups.filter(x => isConcessionGroup(x.group)).length >= 2) {
      return false
    }
    for (let i = 0; i < finalGroups.length; i++) {
      for (let j = i + 1; j < finalGroups.length; j++) {
        const headI = discourseHead(finalGroups[i].group)
        const headJ = discourseHead(finalGroups[j].group)
        // if … because/since ở cuối lồng because vào mệnh đề if;
        // although/even though … because thì because vẫn thuộc
        // mệnh đề chính nên được nhận (round 32).
        if (headI === 'if' && ['because', 'since'].includes(headJ)
            // REOPEN2: if gốc nằm trong mệnh đề since (since a
            // group may have to stop or seek help if one member
            // cannot continue) đặt ngay trước since là mẫu
            // round-40 tự nhiên, không lồng because vào if.
            && !(ids.indexOf(finalGroups[j].group[0])
                < ids.indexOf(finalGroups[i].group[0])
              && finalGroups[j].pos
                === finalGroups[i].pos
                  + finalGroups[i].group.length)) {
          return false
        }
        // Round 37: cụm without/by ở stack cuối ngay trước mệnh
        // đề phụ ("…refuse long hours, without legal boundaries,
        // even when fatigue damages…") xếp chồng phạm vi; đưa cả
        // hai lên đầu câu vẫn tự nhiên.
        // REOPEN2 C25: while + although/even though xếp chồng
        // cuối câu chồng phạm vi nhượng bộ/tương phản.
        if ((headI === 'while'
              && ['although', 'even though'].includes(headJ))
            || (['although', 'even though'].includes(headI)
              && headJ === 'while')) {
          return false
        }
        if (['without', 'by', 'instead of'].includes(headI)
            && ['although', 'even though', 'even if', 'even when',
              'while', 'when', 'where', 'if', 'once', 'whereas',
              'unless', 'because', 'since'].includes(headJ)) {
          return false
        }
        // Từ nối diễn ngôn đứng trước mệnh đề phụ trong stack cuối
        // ("…, however, because…"; "…, admittedly, although…";
        // "…, overall, but…") dính vào mệnh đề đó thay vì cả lập
        // trường, nên bị từ chối.
        if (isDiscourseGroup(finalGroups[i].group)
            && ['because', 'since', 'although', 'even though',
              'even if', 'even when', 'while', 'when', 'where',
              'if', 'once', 'unless', 'whereas',
              'by', 'without', 'instead of'].includes(headJ)
            // For example + if/since sau mệnh đề chính hoàn
            // chỉnh là ví dụ bằng điều kiện/lý do (round 34).
            && !(['for example', 'for instance']
                .includes(discourseHead(finalGroups[i].group))
              && ['if', 'since'].includes(headJ))) {
          return false
        }
        // Class-closure C25: hai từ nối cân trọng lượng xếp
        // chồng ở cuối câu ("…overall, on balance.") thừa và
        // vụng; chỉ một trong hai được đứng cuối.
        if (['overall', 'on balance', 'all things considered']
              .includes(headI)
            && ['overall', 'on balance', 'all things considered']
              .includes(headJ)) {
          return false
        }
      }
    }
    // REOPEN3 C26: because+when/while tách nhóm (de17) vẫn là
    // một khối adjunct gốc khi xếp chồng cùng đầu câu — tính
    // một quota, không chặn overall/on balance đi kèm như
    // trước khi tách.
    // REOPEN3 C26: because+when/while tách nhóm xếp chồng cùng
    // đầu/cuối câu phải đứng liền nhau như khối gốc — từ nối
    // diễn ngôn chen giữa ("Because…, overall, while…, I
    // agree…") là vụng và đổi phạm vi; because đầu + when cuối
    // tách bởi mệnh đề chính vẫn tự nhiên (de17).
    for (const groups46 of [frontedGroups, finalGroups]) {
      for (let i46 = 1; i46 < groups46.length; i46++) {
        const prev46 = groups46[i46 - 1], cur46 = groups46[i46]
        if (discourseHead(prev46.group) === 'because'
            && ['when', 'while']
              .includes(discourseHead(cur46.group))
            && ids.indexOf(cur46.group[0])
              === ids.indexOf(
                prev46.group[prev46.group.length - 1]) + 1
            && cur46.pos !== prev46.pos + prev46.group.length) {
          return false
        }
      }
    }
    const stackQuota46 = groups46 => groups46.filter((x46, i46) => {
      if (!i46) return true
      const prev46 = groups46[i46 - 1]
      const headPrev46 = discourseHead(prev46.group)
      const headCur46 = discourseHead(x46.group)
      return !(headPrev46 === 'because'
        && ['when', 'while'].includes(headCur46)
        && ids.indexOf(x46.group[0])
          === ids.indexOf(prev46.group[prev46.group.length - 1]) + 1
        && x46.pos === prev46.pos + prev46.group.length)
    }).length
    return stackQuota46(frontedGroups) <= 2
      && stackQuota46(finalGroups) <= 2
  }
  const renderedTextParts = order => {
    const parts = order.map(id => {
      const chunk = byId(id)
      for (const group of assembly.movable || []) {
        const groupIds = (Array.isArray(group) ? group : group?.ids || [])
          .filter(x => ids.includes(x))
        if (!groupIds.includes(id)) continue
        const form = (group?.variants || group?.forms)?.[id]
        if (!form) continue
        const groupPos = groupIds.map(x => order.indexOf(x))
        const contiguous = groupPos.every((pos, i) => pos === groupPos[0] + i)
        const position = order.indexOf(id)
        // Round 33: từ nối diễn ngôn không ở đầu/cuối câu dùng dạng
        // medial "overall," kể cả khi nó đứng trong stack cuối
        // ngay trước adjunct khác; dạng final ", on balance" ở vị
        // trí đó vừa xếp chồng dấu phẩy với mảnh trước vừa thiếu
        // dấu phẩy sau ("…backgrounds, , on balance although…").
        const bareDiscourse = String(chunk?.text || '').trim()
          .match(/^(overall|on balance|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance),?$/i)
        if (bareDiscourse && position > 0
            && position < order.length - 1) {
          return form.medial || `${bareDiscourse[1].toLowerCase()},`
        }
        // Round 32: nhóm trong stack đầu/cuối dùng dạng initial/final
        // tương ứng, không giữ dạng gốc ("Although…, because…" /
        // "…although…, because…" phải hạ chữ hoa và dấu phẩy đúng
        // vị trí stack).
        const atStart = contiguous
          && order.slice(0, groupPos[0]).every(x => movable.has(x))
        const atEnd = contiguous
          && order.slice(groupPos[groupPos.length - 1] + 1)
            .every(x => movable.has(x))
        if (atStart && (form.initial || form.start)) {
          return form.initial || form.start
        }
        // Round 36: although/while/when/if medial trước
        // because/while/vế and-so dùng dạng medial có dấu phẩy
        // đóng kể cả khi mảnh theo sau cũng movable (atEnd theo
        // stack cuối): dạng final ở đó thiếu dấu phẩy sau mệnh
        // đề medial ("…car-free, while I acknowledge… because…",
        // "…staple foods if shipping is disrupted while…").
        if (form.medial && position > 0
            && position < order.length - 1
            && /^(although|even though|while|when|if|rather than)\b/i
              .test(String(chunk?.text || '').trim())
            && (/^(because|since|while|although|even though|and|so|but|without|by)\b/i
                .test(String(byId(order[position + 1])?.text || '')
                  .trim())
              || byId(order[position + 1])?.role === 'main_clause'
              || /;\s*$/.test(String(
                byId(order[position - 1])?.text || '').trim()))) {
          return form.medial
        }
        if (atEnd && (form.final || form.end)) {
          return form.final || form.end
        }
        if (balanceMedialOk(order, position)) {
          if (form.medial) return form.medial
          if (bareDiscourse) {
            return `${bareDiscourse[1].toLowerCase()},`
          }
        }
      }
      return chunk?.text || ''
    })
    // Dạng final mở đầu bằng dấu phẩy đứng sau mảnh đã kết thúc
    // bằng dấu phẩy/chấm phẩy là dấu phẩy xếp chồng ở từng mảnh
    // hiển thị ("…drawbacks, | , on balance"): bỏ dấu phẩy dẫn
    // đầu của mảnh sau, dấu phẩy của mảnh trước làm dấu tách.
    return parts.map((part, i) => i > 0 && /^\s*,/.test(part)
      && /[,;]\s*$/.test(String(parts[i - 1]).trim())
      ? part.replace(/^\s*,\s*/, '') : part)
  }
  const renderedTextJoined = order => assembleChunkText(
    renderedTextParts(order), chunks.map(c => c.text).join(' '))
  const isAltOrder = order => order.join('|') !== ids.join('|')
  // Trật tự thay thế không được bỏ rơi merely/simply/solely ở cuối câu
  // khi cụm nó bổ nghĩa đã chuyển lên đầu ("By being personable, …
  // cannot compensate for missing expertise merely", "Because …,
  // … seem desirable simply"): trạng từ phải đứng ngay trước cụm
  // by/because của nó như câu gốc.
  const strandsAdverb = order => isAltOrder(order)
    && /\b(merely|simply|solely)\s*[.!?]?$/i.test(renderedTextJoined(order))
  // Đưa mệnh đề movable lên đầu không được bỏ rơi liên từ phối hợp ở
  // cuối câu hoặc trước dấu câu ("Because gaps…, People look… because
  // records are easier to reach and"): vế phối hợp thứ hai đã chuyển đi
  // thì and/or/but còn lại không có vế để nối.
  const strandsConjunction = order => {
    if (!isAltOrder(order)) return false
    const text = renderedTextJoined(order)
    return /\b(and|or|but|nor|yet)\s*[.!?,;]?$/i.test(text)
      || /\b(and|or|but|nor)\s*[,;]\s+(?=[A-Z])/.test(text)
      || /\b(and|or|but|nor)\s*[.!?]\s+(?=[A-Z])/.test(text)
  }
  // Mệnh đề rút gọn if/when/while + phân từ/tính từ không có chủ ngữ
  // riêng ("if identified as interpretations"): chủ ngữ ngầm là chủ
  // ngữ của mệnh đề nó bổ nghĩa trong câu gốc. Chuyển nó qua một mệnh
  // đề phụ/phối hợp khác (while/although/because/but…) sang đầu/cuối
  // câu sẽ gắn chủ ngữ ngầm vào mệnh đề chính ("If identified…,
  // Original footage can show…" thay vì historical reconstructions),
  // nên trật tự đó bị từ chối. Mệnh đề đầy đủ có chủ ngữ + động từ hữu
  // hạn ("although funding still depends…", "while advertising often
  // aims…") không thuộc trường hợp này.
  const isReducedSubordinate = text => {
    const m = String(text || '').trim()
      .match(/^(if|when|while|once|unless|although|though)\s+(.*)$/i)
    if (!m) return false
    let words = complementTokens(m[2])
    if (['still', 'not', 'only', 'even', 'also', 'properly', 'correctly',
      'carefully', 'widely', 'commonly', 'fully', 'actively', 'directly']
      .includes(words[0])) words = words.slice(1)
    const first = words[0] || ''
    if (!first || SUBJECT_PRONOUNS.has(first)
        || DETERMINER_WORDS.has(first)) return false
    const irregular = ['given', 'taken', 'done', 'made', 'seen', 'left',
      'kept', 'brought', 'taught', 'chosen', 'written', 'known', 'shown',
      'built', 'sent', 'paid', 'held', 'found', 'thought', 'bought',
      'caught', 'spent', 'lost', 'met', 'read', 'set', 'put', 'cut',
      'grown', 'drawn', 'driven', 'spoken', 'broken', 'forgotten',
      'hidden', 'beaten']
    const adjectives = ['necessary', 'possible', 'available',
      'appropriate', 'relevant', 'ready', 'aware', 'alone', 'unable',
      'able', 'free', 'safe', 'clear', 'essential', 'important',
      'practical', 'compulsory', 'isolated', 'present', 'absent',
      'alive', 'asleep', 'awake', 'afraid', 'sure', 'certain', 'likely',
      'unlikely', 'willing', 'reluctant', 'keen', 'eager', 'proud',
      'happy', 'glad', 'sorry']
    if (!/(ed|en|ing)$/.test(first) && !irregular.includes(first)
        && !adjectives.includes(first)) return false
    const extraFinite = ['aim', 'aims', 'depend', 'depends', 'improve',
      'improves', 'feel', 'feels', 'fail', 'fails', 'lead', 'leads',
      'make', 'makes', 'threaten', 'threatens', 'dominate', 'dominates',
      'expand', 'expands', 'go', 'goes', 'matter', 'matters', 'remain',
      'remains', 'deserve', 'deserves', 'reflect', 'reflects', 'arise',
      'arises', 'cross', 'crosses', 'mean', 'means', 'destroy',
      'destroys', 'claim', 'claims', 'live', 'lives', 'lose', 'loses']
    return !words.slice(1).some((w, i) => {
      const prev = words[i] || ''
      return AUXILIARY_WORDS.has(w) || w === 'cannot'
        || extraFinite.includes(w)
        // Chủ ngữ gerund + động từ quá khứ hữu hạn ("unless staffing
        // expanded too") là mệnh đề đầy đủ, không phải rút gọn.
        || (i === 0 && /ing$/.test(first) && /(ed|en)$/.test(w))
        || (isFiniteVerb(w) && !PREPOSITION_WORDS.has(prev))
        || (BASE_VERBS.has(w) && !PREPOSITION_WORDS.has(prev)
          && !DETERMINER_WORDS.has(prev) && prev !== 'to')
        || /(ed|en)$/.test(w) && i > 0
          && !['identified'].includes(w)
          && SUBJECT_PRONOUNS.has(prev)
    })
  }
  const reducedSubjectChange = order => {
    if (!isAltOrder(order)) return false
    for (const id of movable) {
      const chunk = byId(id)
      if (!isReducedSubordinate(chunk?.text)) continue
      const originalPos = ids.indexOf(id)
      const pos = order.indexOf(id)
      if ((originalPos === 0 && pos === 0)
          || (originalPos === ids.length - 1
            && pos === order.length - 1)) continue
      const lo = Math.min(originalPos, pos === 0 ? 0 : ids.length - 1)
      const hi = Math.max(originalPos, pos === 0 ? 0 : ids.length - 1)
      const crossed = chunks.slice(lo, hi + 1)
        .filter(c => c.id !== id)
        .some(c => {
          // Round 36 (D #13): cụm động từ phối hợp "and + động
          // từ nguyên mẫu" dùng chung chủ ngữ mệnh đề chính
          // ("a student can pause a recording and return to a
          // previous explanation while working through…") không
          // đổi chủ thể điều khiển mệnh đề rút gọn khi đưa
          // while-working lên đầu câu.
          const andVp36 = c.role === 'verb_phrase'
            && /^\s*and\s+[a-z][a-z'-]*\b/i.test(c.text || '')
            && !/[,;]\s*(while|although|because|whereas|but)\b/i
              .test(c.text || '')
          if (andVp36) return false
          return /^\s*(while|although|because|when|if|whereas|unless|since|but|and)\b/i
              .test(c.text || '')
            || /[,;]\s*(while|although|because|whereas|but)\b/i
              .test(c.text || '')
            || /;\s*[A-Z]/.test(c.text || '')
        })
      if (crossed) return true
    }
    return false
  }
  // Cụm mở đầu kết luận (In conclusion/On balance/Overall/…) mở đầu
  // câu gốc thì trong trật tự thay thế nó phải vẫn mở đầu câu, hoặc
  // xuống cuối câu làm cụm chen cuối (on balance/overall) — không
  // kẹt ở giữa sau mệnh đề phụ được đưa lên đầu ("Because…,
  // in conclusion, I completely agree…"). Ngoại lệ round 30: on
  // balance/overall đứng ngay sau although/if/when/because được
  // đưa lên đầu là trật tự tự nhiên ("Although…, on balance, …"),
  // chỉ in conclusion/to conclude/in summary mới bị cấm ở vị trí đó.
  const conclusionMarker = chunks[0]
    && /^\s*(in conclusion|to conclude|in summary|to sum up|on balance|all things considered|overall)\s*(,|$)/i
      .test(chunks[0].text || '')
    ? chunks[0].id : null
  const conclusionMarkerStranded = order => {
    if (!conclusionMarker || !isAltOrder(order)) return false
    const pos = order.indexOf(conclusionMarker)
    if (pos === 0 || pos === order.length - 1) return false
    if (/^\s*(on balance|overall|all things considered)\s*,?\s*$/i
          .test(byId(conclusionMarker)?.text || '')
        && balanceMedialOk(order, pos)) return false
    return true
  }
  // Mảnh movable là mệnh đề phụ nhưng mang theo bổ ngữ của mệnh đề
  // chính ở cuối mảnh ("if everyone owned a car, a TV and a fridge
  // greater" — greater là bổ ngữ của consider the disadvantages):
  // đưa mảnh lên đầu câu thì greater dính vào fridge và mệnh đề chính
  // mất bổ ngữ. Chỉ trật tự gốc (mảnh ở đúng đầu/cuối như câu mẫu)
  // mới đúng; mệnh đề phụ hoàn chỉnh kết thúc bằng tính từ của chính
  // nó ("although … remains valuable") không thuộc trường hợp này vì
  // tính từ đó có động từ liên kết ngay trước trong cùng mảnh.
  const strandedComplement = order => {
    if (!isAltOrder(order)) return false
    const restText = chunks.filter(c => !movable.has(c.id))
      .map(c => c.text || '').join(' ')
    if (!/\b(consider|regard|find|deem|judge|make|makes|made)\b/i
      .test(restText)) return false
    for (const id of movable) {
      const text = String(byId(id)?.text || '').trim()
      if (!/^(if|when|while|although|though|unless|because|since)\b/i
        .test(text)) continue
      const tail = text.match(
        /\b(greater|more|less|better|worse|higher|lower|stronger|weaker)\s*[.!?,;]?$/i)
      if (!tail) continue
      const beforeTail = text.slice(0, tail.index).trim()
      if (/\b(is|are|was|were|be|been|being|remain|remains|seem|seems|feel|feels|become|becomes|grow|grows|get|gets)\s+(?:\w+ly\s+)?$/i
        .test(beforeTail)) continue
      const originalPos = ids.indexOf(id)
      const pos = order.indexOf(id)
      const stayed = (originalPos === 0 && pos === 0)
        || (originalPos === ids.length - 1 && pos === order.length - 1)
      if (!stayed) return true
    }
    return false
  }
  // Mảnh movable mở đầu bị cắt giữa danh sách danh từ phối hợp của
  // mệnh đề phụ ("while some emphasise … when it displaces sleep," +
  // "exercise and social contact, I believe…"; "if fame seems to
  // excuse aggression," + "dishonesty or reckless behaviour,
  // teenagers may…"): đưa mảnh xuống cuối bỏ rơi phần còn lại của
  // danh sách thành cụm danh từ trần mở đầu câu, không có động từ
  // riêng. Trật tự thay thế mở đầu bằng cụm danh từ phối hợp như vậy
  // (không giới từ/từ nối, không động từ hữu hạn trước dấu phẩy đầu)
  // bị từ chối; cụm giới từ mở đầu ("In some cities, people…") và
  // chủ ngữ gerund có động từ chính theo sau không thuộc lớp này.
  const strandsBareNp = order => {
    if (!isAltOrder(order)) return false
    const text = renderedTextJoined(order)
    // Overall/on balance medial sau dấu chấm phẩy ("…misses;
    // overall, I place…") không phải cụm danh từ trần bị bỏ rơi.
    if (/;\s*(overall|on balance|all things considered),/i.test(text)) {
      return false
    }
    const firstSegment = text.split(',')[0] || ''
    if (/^\s*(in|at|on|by|for|with|without|through|during|after|before|because|although|while|when|where|once|if|even|as|since|unless|whereas|admittedly|however|overall|more importantly)\b/i
      .test(firstSegment)) return false
    if (!/\b(and|or)\b/i.test(firstSegment)) return false
    if (/\b(is|are|was|were|can|could|may|might|must|should|will|would|has|have|believe|argue|think|consider|regard)\b/i
      .test(firstSegment)) return false
    return /^[^,]+,\s+(I|we|they|he|she|it|this|that)\b/.test(text)
      || /^[^,]+,\s+[a-z]+\s+(may|can|could|should|will|would|is|are|was|were|has|have)\b/i
        .test(text)
  }
  // "However," mở đầu câu là từ nối tương phản với câu/đoạn trước.
  // Đưa xuống cuối sau mệnh đề phụ/vế thứ hai ("Because…, I largely
  // agree, however"; "I believe X because Y, however") làm however
  // dính vào mệnh đề lý do thay vì tương phản cả lập trường với
  // phần trước, nên trật tự đó bị từ chối. However cuối câu sau một
  // mệnh đề chính duy nhất ("I believe universities should explore
  // subjects outside their main discipline, however") là tự nhiên
  // và được chấp nhận kể cả có động từ lập trường.
  const howeverFinalComplement = order => {
    if (!isAltOrder(order)) return false
    // Nhận diện however cuối câu theo mảnh, không theo dấu phẩy
    // render: derivation gỡ dạng final của however không tự nhiên
    // (round 34 O2) nên bản ghép có thể là "…society. However."
    // mà trật tự vẫn là however-cuối phải bị từ chối.
    const lastChunk = byId(order[order.length - 1])
    if (!/^however\s*,?$/i.test(String(lastChunk?.text || '').trim())) {
      return false
    }
    // Round 32: however cuối câu chỉ tự nhiên khi phần trước nó
    // (sau khi bỏ mệnh đề phụ đưa lên đầu) là một mệnh đề chính
    // duy nhất. Sau because/although ở cuối (de8/de18) hoặc sau vế
    // chấm phẩy thứ hai (de23) however dính vào mệnh đề gần nhất
    // thay vì tương phản cả lập trường — kể cả không có động từ
    // lập trường. "Because…, main clause, however" vẫn tự nhiên.
    let restOrder = [...order]
    for (;;) {
      const group = movableGroups.find(g =>
        g.every((id, i) => restOrder[i] === id)
        && /^(although|even though|even if|while|when|if|because|since|unless|whereas)\b/i
          .test(String(byId(g[0])?.text || '').trim()))
      if (!group) break
      restOrder = restOrder.slice(group.length)
    }
    const rest = assembleChunkText(
      renderedTextParts(restOrder), chunks.map(c => c.text).join(' '))
      .replace(/,\s*however\s*[.!?]?$/i, '')
    if (discourseFinalSafe(rest)) return false
    // REOPEN C26: however cuối câu sau mệnh đề chính + mệnh đề
    // lý do because/since/as là tương phản cả lập trường kèm lý
    // do (…targeting only flights, as cars remain…, however),
    // nhất quán với dạng final derivation chào theo cùng mẫu.
    // Chấm phẩy/hai chấm, vế but, nhượng bộ/điều kiện cuối câu
    // hoặc overall cuối câu vẫn bị từ chối ở dưới.
    if (!/[;:]/.test(rest)
        && !/\bbut\s+(?!also\b|only\b|rather\b)[a-z]/i.test(rest)
        && !/\b(although|even though|while|whereas|if|unless)\b/i
          .test(rest)
        && (/\b(because|since)\b/i.test(rest)
          || /,\s*as\s+[a-z]/i.test(rest))
        && !/\b(overall|on balance)\s*[.!?]?$/i
          .test(rest.trim())) return false
    // Round 36 (D #59): however cuối câu sau phán quyết
    // mainly positive/negative + because lý do của phán quyết
    // đó ("I consider living without a private car to be
    // mainly positive because it can reduce emissions…,
    // however") tương phản cả phán quyết kèm lý do, nhất quán
    // với trật tự because đưa lên đầu đã được nhận. Mẫu chặt:
    // because là nhóm movable đứng ngay trước however, phần
    // cố định là mệnh đề phán quyết ngôi một có mainly
    // positive/negative và tự nó discourse-final-safe.
    const becauseGroup36 = movableGroups.find(g =>
      /^(because|since)\b/i
        .test(String(byId(g[0])?.text || '').trim())
      && order[order.length - 1 - g.length] === g[0]
      && g.every((id, i) =>
        order[order.length - 1 - g.length + i] === id))
    if (becauseGroup36) {
      const fixedText36 = chunks
        .filter(c => !movable.has(c.id))
        .map(c => c.text || '').join(' ')
      if (/\bI\s+(consider|regard|see|believe)\b[^.;]*\bmainly\s+(positive|negative)\b/i
            .test(fixedText36)
          && discourseFinalSafe(fixedText36)) {
        return false
      }
    }
    return true
  }
  const discourseScopeBad = order => {
    if (!isAltOrder(order)) return false
    // REOPEN3 C26: từ nối cân trọng lượng chen giữa nhượng bộ
    // medial và mệnh đề because cuối ("…greater weight,
    // although advertising can encourage dissatisfaction, on
    // balance, because it can stimulate…", de102) dính vào
    // nhượng bộ thay vì cả lập trường — từ chối. On balance sau
    // mệnh đề chính trọn trước because, hoặc sau adjunct đưa
    // lên đầu, vẫn tự nhiên.
    for (let i46 = 1; i46 < order.length - 1; i46++) {
      const chunk46 = byId(order[i46])
      const prev46 = byId(order[i46 - 1])
      const next46 = byId(order[i46 + 1])
      if (/^(overall|on balance|all things considered|however|admittedly|nevertheless),?$/i
            .test(String(chunk46?.text || '').trim())
          && ['concession_clause', 'condition_clause',
            'subordinate_clause'].includes(prev46?.role)
          && /^(although|even though|while|because|since)\b/i
            .test(String(prev46?.text || '').trim())
          && /^(because|since)\b/i
            .test(String(next46?.text || '').trim())
          && order.slice(0, i46 - 1)
            .some(id46 => !movable.has(id46))) {
        return true
      }
    }
    if (howeverFinalComplement(order)) return true
    // Class-closure C25: từ nối cân trọng lượng movable xuống
    // cuối ngay sau overall/on balance cố định ở cuối bổ ngữ
    // ("...outweigh the advantages overall, on balance.") là
    // hai dấu tổng kết xếp chồng; movableEndsOk chỉ thấy một
    // nhóm final vì overall nằm trong mảnh cố định.
    if (/\b(overall|on balance|all things considered)\s*,\s*(overall|on balance|all things considered)\s*[.!?]?$/i
        .test(renderedTextJoined(order))) return true
    // REOPEN2 integrator C25 (hand-sample 25 newly accepted on
    // synced data, 5 blocking): (a) subordinate clause moved
    // after a coordinated main chunk that already ends the
    // sentence renders a fragment ("...fast enough. when they
    // concentrate...", de91; 85 accepted orders corpus-wide);
    // (b) fronting a subordinate clause from before a semicolon
    // drops the semicolon and run-ons the second independent
    // clause onto the main clause ("When teachers..., reducing
    // class size pays off most simply placing...", de75; 38);
    // (c) fronting/medialising a because/although clause that
    // originally sat immediately before an "and <verb>" chunk
    // severs the coordination ("...negative development and
    // makes provocation...", de57/de79; and-chunk must stay
    // immediately after that subordinate group).
    const rendered45 = renderedTextJoined(order)
    if (/\.\s+(when|because|since|while|although|even though|even when|even if|if|unless|whereas|so that|before|after)\b/
        .test(rendered45)) return true
    if (chunks.some(c => String(c.text || '').includes(';'))
        && !rendered45.includes(';')) return true
    for (let i = 1; i < chunks.length; i++) {
      if (!/^and\s+[a-z]/i.test(String(chunks[i].text || '').trim())) {
        continue
      }
      const predGroup45 = movableGroups.find(g =>
        g[g.length - 1] === chunks[i - 1].id
        && /^(because|since|although|even though|even if|even when|while|when|whereas|if|unless|so that)\b/i
          .test(String(byId(g[0])?.text || '').trim()))
      // REOPEN4 C26: vế and là mệnh đề chính độc lập riêng chủ
      // ngữ ("because timely access can guide decisions, and
      // readers can compare…", de110) không bị cắt phối hợp khi
      // because đưa lên đầu; rule (c) chỉ giữ cho vế and + động
      // từ dùng chung chủ ngữ trong mệnh đề phụ.
      const andIndependent47 = predGroup45
        && /^(because|since)\b/i
          .test(String(byId(predGroup45[0])?.text || '').trim())
        && (/^and\s+(the|a|an|this|that|it|they|he|she|we|I|its|their|his|her|our|your|my)\b[^.;]*\b(can|could|should|will|would|may|might|must)\b/i
            .test(String(chunks[i].text || '').trim())
          || /^and\s+[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|is|are|was|were|has|have|reward|rewards|give|gives|make|makes|provide|provides|offer|offers|depend|depends|remain|remains)\b/i
            .test(String(chunks[i].text || '').trim())
          || /^and\s+(it|this|that)\s+is\s+(?:mainly\s+|largely\s+)?(?:a\s+|an\s+)?(positive|negative|valuable|important|beneficial|harmful)\b/i
            .test(String(chunks[i].text || '').trim())
          || /^and\s+(I|we|they|he|she)\s+(see|regard|consider|believe|agree|disagree|support|oppose|favour|favor)\b/i
            .test(String(chunks[i].text || '').trim())
          || /^and\s+(?!(?:can|could|should|will|would|may|might|must|is|are|was|were|has|have)\b)[a-z][a-z'-]*\s+(can|could|should|will|would|may|might|must)\b/i
            .test(String(chunks[i].text || '').trim())
          || /^and\s+(?:[a-z][a-z'-]*\s+){1,3}[a-z][a-z'-]*s\s+(can|could|should|will|would|may|might|must|give|make|provide|offer|depend|remain|reward)\b/i
            .test(String(chunks[i].text || '').trim()))
      if (predGroup45 && !andIndependent47
          && order.indexOf(chunks[i].id)
            !== order.indexOf(chunks[i - 1].id) + 1) return true
    }
    // --- Round 36 (D): phạm vi adjunct bị mở rộng/dính sai ---
    {
      const groupAt36 = pos => movableGroups.find(g =>
        g.every((id, i) => order[pos + i] === id))
      const textOf36 = id => String(byId(id)?.text || '').trim()
      const groupText36 = g => g.map(textOf36).join(' ')
      const fixedText36 = chunks.filter(c => !movable.has(c.id))
        .map(c => c.text || '').join(' ')
      // #19: although + because they… đưa lên đầu, they dính vào
      // chủ ngữ số nhiều của mệnh đề nhượng bộ (families) trong
      // khi tiền lệ gốc là chủ ngữ số nhiều trong mệnh đề that
      // của lập trường (teachers). Mẫu chặt: stack đầu câu
      // nhượng bộ rồi because they/them/their, mệnh đề chính cố
      // định là I agree/disagree/believe/consider that <danh từ
      // số nhiều khác>…
      const firstGroup36 = groupAt36(0)
      if (firstGroup36
          && /^(although|even though|while)\b/i
            .test(groupText36(firstGroup36))) {
        const secondGroup36 = groupAt36(firstGroup36.length)
        const concessionSubject36 = (groupText36(firstGroup36)
          .match(/^(?:although|even though|while)\s+([a-z][a-z'-]*s)\b/i)
          || [])[1]?.toLowerCase()
        const thatSubject36 = (fixedText36
          .match(/\bI\s+(?:largely\s+|completely\s+|firmly\s+)?(agree|disagree|believe|consider)\s+that\s+([a-z][a-z'-]*s)\b/i)
          || [])[2]?.toLowerCase()
        if (secondGroup36
            && /^(because|since)\s+(they|them|their)\b/i
              .test(groupText36(secondGroup36))
            && concessionSubject36 && thatSubject36
            && concessionSubject36 !== thatSubject36) {
          return true
        }
      }
      for (const group of movableGroups) {
        const positions = group.map(id => order.indexOf(id))
        if (!positions.every((pos, i) => pos === positions[0] + i)) {
          continue
        }
        const gText36 = groupText36(group)
        const originalPos36 = ids.indexOf(group[0])
        const atFront36 = order.slice(0, positions[0])
          .every(id => movable.has(id))
        const atEnd36 = order.slice(positions[positions.length - 1] + 1)
          .every(id => movable.has(id))
        // REOPEN2 C25: mệnh đề phụ gốc đứng trước mệnh đề độc
        // lập sau dấu chấm phẩy (when … risk; without those
        // conditions, prestige…) chỉ đưa lên đầu được; xuống
        // cuối sau mệnh đề chấm phẩy là dính vào mệnh đề thứ
        // hai, đổi phạm vi.
        // REOPEN2 C25: mệnh đề phụ đưa lên đầu một mình trong
        // khi adjunct đuôi gốc dính vào nó (because … even if
        // …, if … when …, when … because …) còn nằm sau mệnh
        // đề chính: adjunct đuôi dính sang mệnh đề chính.
        // Đưa cả adjunct đuôi lên ngay sau mệnh đề thì giữ
        // phạm vi và được nhận.
        if (atFront36 && originalPos36 > 0) {
          const trailing36 = chunks[originalPos36 + group.length]
          if (trailing36 && movable.has(trailing36.id)
              && /^(rather than|even though|even when|even if|whereas|when|while|although|because|since|unless|so that|before|after|if)\b/i
                .test(String(trailing36.text || '').trim())
              && order.indexOf(trailing36.id)
                !== positions[positions.length - 1] + 1
              // REOPEN3 C26: because đưa lên đầu, when/while
              // đuôi ở cuối câu bổ nghĩa cho mệnh đề chính
              // ("Because a sponsor can withdraw support,
              // voluntary provision is unreliable when its
              // priorities change", de17) — phạm vi giữ nguyên,
              // không dính sai như adjunct đuôi khác.
              && !(/^because\b/i.test(gText36)
                && /^(when|while)\b/i
                  .test(String(trailing36.text || '').trim())
                && order.indexOf(trailing36.id)
                  === order.length - 1)
              // REOPEN7 C26: adjunct đuôi độc lập ở cuối câu
              // vẫn bổ nghĩa cho mệnh đề chính khi adjunct
              // trước đưa lên đầu một mình (de63 when đưa lên
              // đầu, even when ở cuối; de71/de26 rather than
              // đưa lên đầu, while ở cuối; de29 when/whereas;
              // de45 when/while+where; de8 because/whereas) —
              // phạm vi giữ nguyên như because+when/while.
              && !(((/^when\b/i.test(gText36)
                    && /^(even when|whereas|while)\b/i
                      .test(String(trailing36.text || '').trim()))
                  || (/^rather than\b/i.test(gText36)
                    && /^while\b/i
                      .test(String(trailing36.text || '').trim()))
                  || (/^because\b/i.test(gText36)
                    && /^whereas\b/i
                      .test(String(trailing36.text || '').trim())))
                && order.slice(order.indexOf(trailing36.id))
                  .every(id36 => movable.has(id36)))) {
            return true
          }
        }
        if (/^(even though|even when|even if|whereas|when|while|although|because|since|unless|so that|before|after|if)\b/i
              .test(gText36)
            && /;\s*$/.test(gText36) && atEnd36
            && originalPos36 > 0
            && positions[0] !== originalPos36) {
          return true
        }
        // #29: if gốc chỉ bổ nghĩa cho vế but thứ hai
        // ("…can support literacy…, but these benefits are
        // limited if rapid replies…") đưa lên đầu câu mở rộng
        // phạm vi điều kiện ra cả câu.
        if (/^if\b/i.test(gText36) && atFront36 && originalPos36 > 0
            && chunks.slice(0, originalPos36).some(c =>
              /^\s*but\b/i.test(c.text || '')
              || /,\s*but\b/i.test(c.text || ''))) {
          return true
        }
        // #42: rather than + V-ing đưa lên đầu, chủ thể ngầm
        // thành I trong khi gốc nó bổ nghĩa cho chủ ngữ trong
        // mệnh đề that ("Rather than sending aid abroad, I
        // believe that charitable organisations should help…").
        if (/^rather than\s+[a-z]+ing\b/i.test(gText36)
            && atFront36 && originalPos36 > 0
            && /\bI\s+(believe|agree|disagree|consider|think)\s+that\s+(?!I\b|we\b)[a-z]/i
              .test(fixedText36)) {
          return true
        }
        // #24: cụm thời gian during… gốc mở đầu câu bị xếp ngay
        // trước rather than ở cuối câu, phạm vi during/rather
        // than chồng nhau và thiếu dấu phẩy đóng
        // ("…avoiding mistakes, during a match rather than
        // making decisions…").
        if (/^(during|after|before)\b/i.test(gText36)
            && originalPos36 === 0 && atEnd36) {
          const nextGroup36 = groupAt36(
            positions[positions.length - 1] + 1)
          if (nextGroup36
              && /^rather than\s+[a-z]+ing\b/i
                .test(groupText36(nextGroup36))) {
            return true
          }
        }
        // #45: particularly/especially ở cuối mảnh cố định gốc
        // bổ nghĩa cho mệnh đề when/where/if movable ngay sau
        // nó; dời mệnh đề đó đi nơi khác để lại particularly
        // treo ("…without improving understanding,
        // particularly.").
        // REOPEN3 C26: where gốc ngay sau từ nối mở đầu xuống
        // cuối sau vế so/but ("…so protecting income is not
        // the only consideration, where costs can be met",
        // de61) dính vào vế so, đổi phạm vi — từ chối; where
        // lên đầu/trước vế so vẫn tự nhiên.
        if (/^where\b/i.test(gText36) && originalPos36 <= 1
            && atEnd36 && positions[0] > 0
            && byId(order[positions[0] - 1])?.role === 'main_clause'
            && /^(so|but)\b/i.test(String(
              byId(order[positions[0] - 1])?.text || '').trim())) {
          return true
        }
        if (/^(when|where|if)\b/i.test(gText36)
            && originalPos36 > 0) {
          const prevOriginal36 = chunks[originalPos36 - 1]
          if (!movable.has(prevOriginal36.id)
              && /\b(particularly|especially)\s*,?$/i
                .test(String(prevOriginal36.text || '').trim())
              && order[positions[0] - 1] !== prevOriginal36.id) {
            return true
          }
        }
      }
    }
    // Round 35: while ở cuối vế giải thích sau dấu hai chấm đưa lên
    // đầu câu thành nhượng bộ cho lập trường chính ("While society
    // would be spared the damage…, I largely agree that society
    // would benefit…: factual information…"), trong khi ở câu gốc
    // nó là ý bổ sung song song trong vế sau dấu hai chấm. While mở
    // đầu câu gốc (nhượng bộ thật) giữ nguyên vị trí đầu không thuộc
    // lớp này.
    for (const group of movableGroups) {
      const positions = group.map(id => order.indexOf(id))
      if (!positions.every((pos, i) => pos === positions[0] + i)) {
        continue
      }
      const groupText35 = String(byId(group[0])?.text || '').trim()
      const originalPos35 = ids.indexOf(group[0])
      if (/^while\b/i.test(groupText35) && originalPos35 > 0
          && order.slice(0, positions[0])
            .every(id => movable.has(id))
          && chunks.slice(0, originalPos35)
            .some(c => String(c.text || '').includes(':'))) {
        return true
      }
      // Round 35: as mở đầu câu xuống cuối sau mệnh đề quan hệ dính
      // vào động từ/danh từ của mệnh đề quan hệ thay vì mệnh đề
      // chính ("…animal products, which require more land… than
      // plant foods, as incomes rise").
      if (/^as\b/i.test(groupText35) && originalPos35 === 0
          && positions[positions.length - 1] === order.length - 1
          && byId(order[order.length - 2])?.role
            === 'relative_clause') {
        return true
      }
    }
    for (const group of movableGroups) {
      const positions = group.map(id => order.indexOf(id))
      if (!positions.every((pos, i) => pos === positions[0] + i)) continue
      const nextId = order[positions[positions.length - 1] + 1]
      if (isDiscourseGroup(group) && nextId
          && /^\s*(but|because|although|even though|even if|while|when|if|since|unless|whereas|so|yet|even so|nevertheless|however|admittedly|overall|on balance)\b/i
            .test(String(byId(nextId)?.text || ''))
          && positions[0] > 0
          && !balanceMedialOk(order, positions[0])) return true
    }
    // Round 34: hai mệnh đề phụ xếp chồng ở cuối câu — mệnh đề
    // thứ hai dính vào mệnh đề thứ nhất thay vì mệnh đề chính
    // ("choose them, although some argue… should be banned
    // because informed adults can judge…": because thành lý do
    // của việc cấm; "demand can grow, as more people need care
    // even if a programme…": even if thu hẹp vào mệnh đề as).
    // Chiều ngược lại because/since + although/even though và
    // because + while I acknowledge… nhượng bộ cho cả lập trường
    // nên vẫn tự nhiên; hai adjunct đưa lên đầu câu cũng tự nhiên.
    // Round 37 (D minor): phạm vi adjunct bị thu hẹp/dính sai.
    for (const group of movableGroups) {
      const positions37 = group.map(id => order.indexOf(id))
      if (!positions37.every((pos, i) => pos === positions37[0] + i)) {
        continue
      }
      const gText37 = group.map(id =>
        String(byId(id)?.text || '').trim()).join(' ')
      const originalPos37 = ids.indexOf(group[0])
      const atEnd37 = order.slice(
        positions37[positions37.length - 1] + 1)
        .every(id => movable.has(id))
      // #7: more importantly xuống cuối câu dính phạm vi nhấn
      // mạnh vào mệnh đề cuối; chỉ đầu câu / medial sau chủ ngữ.
      if (/^more importantly,?$/i.test(gText37)
          && positions37[0] === order.length - 1) return true
      // #9: if mở đầu câu xuống cuối sau mệnh đề quan hệ
      // which/where hoặc vế phối hợp and/so thì điều kiện dính
      // vào mệnh đề gần nhất ("…which is where larger emissions
      // savings can arise, if demand remains lower") thay vì
      // điều kiện cho cả mệnh đề chính.
      if (/^if\b/i.test(gText37) && originalPos37 === 0 && atEnd37
          && positions37[0] > 0
          && chunks.some(c => !movable.has(c.id)
            && (c.role === 'relative_clause'
              || (c.role === 'main_clause'
                && /^(so|but)\b/i
                  .test(String(c.text || '').trim()))))) {
        return true
      }
      // #53: when mở đầu câu đứng giữa/cuối câu khi mệnh đề chính
      // có vế phối hợp and/so thì when dính vào vế gần nhất
      // ("…centre when employees move…, and housing demand
      // shifts…"; "…shifts with them, when employees move…, so
      // …"; xuống cuối sau vế so cũng vậy). Chỉ vị trí đầu câu
      // giữ phạm vi thời gian cho cả chuỗi mệnh đề chính.
      if (/^when\b/i.test(gText37) && originalPos37 <= 1
          && positions37[0] > 0
          && chunks.some(c => !movable.has(c.id)
            && c.role === 'main_clause'
            && (/^so\b/i.test(String(c.text || '').trim())
              // When cuối câu sau vế and phối hợp vẫn bổ nghĩa
              // cho cả hai vế ("households can lose…, and
              // communities can lose…, when fast food…") nên chỉ
              // when medial trước vế and/so mới bị từ chối.
              || (/^and\b/i.test(String(c.text || '').trim())
                && positions37[positions37.length - 1]
                  < order.length - 1)))) {
        return true
      }
      // #25: khối when bị cắt hai mảnh xuống cuối sau mệnh đề
      // độc lập chấm phẩy thì when dính vào mệnh đề đó.
      if (group.length === 2 && /^when\b/i.test(gText37)
          && atEnd37 && positions37[0] > 0
          && (order.slice(0, positions37[0]).some(id =>
              /;/.test(String(byId(id)?.text || '')))
            || (() => {
              const afterOriginal37 = chunks[
                originalPos37 + group.length]
              return afterOriginal37?.role === 'main_clause'
                && order.indexOf(afterOriginal37.id)
                  < positions37[0]
            })())) {
        return true
      }
    }
    const finalHeads34 = []
    for (let i = order.length - 1; i >= 0; i--) {
      if (!movable.has(order[i])) break
      const group34 = movableGroups.find(g => g.includes(order[i]))
      if (!group34) break
      // Round 34 integrator: nhóm movable bị tách/đảo ở cuối câu
      // ("…and can provide…, because modern games…" — mảnh đầu
      // nhóm nằm SAU vị trí đang xét) không phải stack cuối liên
      // tục; vòng lặp cũ gán i = vị trí đầu nhóm rồi i-- quay lại
      // đúng mảnh thứ hai của nhóm, lặp vô hạn và treo checker
      // (2025 de2 intro2, order c1 c2 c3 c5 c4).  Đầu nhóm ở sau
      // i thì dừng: trật tự đã bị movableEndsOk từ chối vì nhóm
      // không liên tục.
      const headPos34 = order.indexOf(group34[0])
      if (headPos34 > i) break
      if (headPos34 === i - group34.length + 1
          || group34[0] === order[i]) {
        const head34 = discourseHead(group34)
        if (head34 && finalHeads34[0] !== head34) {
          finalHeads34.unshift(head34)
        }
      }
      if (headPos34 < i - group34.length + 1) break
      i = headPos34
    }
    const badFinalPair34 = (a, b) =>
      (['although', 'even though', 'while', 'when', 'if', 'even if', 'as', 'once']
          .includes(a) && ['because', 'since'].includes(b))
      || (['as', 'although', 'while', 'when', 'once'].includes(a)
          && ['even if', 'if'].includes(b))
      || (a === 'if' && b === 'even though')
      || (a === 'even though' && b === 'if')
      || (a === 'when' && b === 'although')
      // Round 37 (D #51): once + even if/even though/although/
      // while/whereas ở stack cuối ("many organisations can use
      // them, once the results are public even if they
      // contributed nothing"): mệnh đề thứ hai dính vào mệnh đề
      // once, không có dấu phẩy đóng, thay vì bổ nghĩa cho mệnh
      // đề chính. Xếp chồng ở ĐẦU câu và main > because > while
      // vẫn tự nhiên.
      || (a === 'once'
        && ['even though', 'although', 'while', 'whereas', 'when']
          .includes(b))
    // Round 37 (D systemic #2/#31/#43/#47): main > concession >
    // because ở stack cuối bị từ chối kể cả sau lập trường ngôi
    // một — because dính vào mệnh đề nhượng bộ ("while I
    // acknowledge that communication technology makes
    // communication and information more accessible because
    // recurring interruptions…"), không có dấu phẩy đóng nhượng
    // bộ. Ngoại lệ medial round 36 bị gỡ; xếp chồng nhượng bộ +
    // because ở ĐẦU câu và main > because > while vẫn được nhận.
    for (let i = 0; i + 1 < finalHeads34.length; i++) {
      // REOPEN2: if gốc trong mệnh đề since đặt ngay trước
      // since (round-40 if trước since) không phải stack
      // if + since lồng nhau.
      const ifSinceOriginal45 = finalHeads34[i] === 'if'
        && finalHeads34[i + 1] === 'since'
        && (() => {
          const ifPos = order.findIndex(id =>
            /^if\b/i.test(String(byId(id)?.text || '').trim()))
          const sincePos = order.findIndex(id =>
            /^since\b/i.test(String(byId(id)?.text || '').trim()))
          return ifPos >= 0 && sincePos === ifPos + 1
            && ids.indexOf(order[sincePos])
              < ids.indexOf(order[ifPos])
        })()
      if (!ifSinceOriginal45
          && badFinalPair34(finalHeads34[i], finalHeads34[i + 1])) {
        return true
      }
    }
    // Round 34: although/even though ở stack cuối sau dấu chấm
    // phẩy dính vào mệnh đề độc lập sau dấu chấm phẩy thay vì
    // lập trường trước nó (de26 intro2) nên bị từ chối kể cả khi
    // data khai movable. Round 36: while I acknowledge xuống
    // cuối sau dấu chấm phẩy cũng vậy; vị trí medial ngay sau
    // dấu chấm phẩy (trước mệnh đề độc lập thứ hai) mới tự nhiên.
    for (const group of movableGroups) {
      if (!/^(although|even though|while\s+I\s+acknowledge)\b/i
          .test(String(byId(group[0])?.text || '').trim())) continue
      const positions = group.map(id => order.indexOf(id))
      const after = order.slice(positions[positions.length - 1] + 1)
      if (!after.every(id => movable.has(id))) continue
      const before = order.slice(0, positions[0])
      if (before.some(id => /;/.test(String(byId(id)?.text || '')))) {
        return true
      }
    }
    const concessionAt = end => movableGroups.filter(group => {
      if (!isConcessionGroup(group)) return false
      const positions = group.map(id => order.indexOf(id))
      return end === 'front'
        ? order.slice(0, positions[0]).every(id => movable.has(id))
        : order.slice(positions[positions.length - 1] + 1)
            .every(id => movable.has(id))
    }).length
    if (concessionAt('front') >= 2 || concessionAt('final') >= 2) {
      return true
    }
    // Một mệnh đề nhượng bộ là mảnh cố định ở cuối câu gốc, mệnh
    // đề kia movable chuyển xuống cạnh nó ("I largely disagree…,
    // while I acknowledge…, although…", de17/de8 intro2): stack
    // nhượng bộ cuối câu vẫn chồng phạm vi dù chỉ một nhóm movable.
    const text = renderedTextJoined(order)
    return /,\s*while\b[^.!?]*,\s*(although|even though)\b[^.!?]*[.!?]?$/i
        .test(text)
      || /,\s*(although|even though)\b[^.!?]*,\s*while\b[^.!?]*[.!?]?$/i
        .test(text)
      || /^\s*while\b[^.!?]*,\s*(although|even though)\b[^.!?]*,\s*(I|we|they|he|she|it|this|that)\b/i
        .test(text)
      || /^\s*(although|even though)\b[^.!?]*,\s*while\b[^.!?]*,\s*(I|we|they|he|she|it|this|that)\b/i
        .test(text)
  }
  // "However," mở đầu câu tương phản cả lập trường với phần trước.
  // Đưa mệnh đề because/although/while/if/by… lên trước nó
  // ("Because it can improve living standards, However, I believe…",
  // corpus 29 ca) làm however kẹt giữa mệnh đề phụ và mệnh đề chính:
  // phạm vi tương phản bị thu hẹp/dính vào lý do vừa đưa lên đầu.
  // Round 34: chỉ từ chối however đứng NGAY sau adjunct đưa lên
  // đầu, trước chủ ngữ mệnh đề chính ("Because…, however, I
  // disagree…"). However medial sau chủ ngữ/động từ mệnh đề chính
  // ("Because…, I, however, disagree…"; "Because…, I believe,
  // however, …") là tự nhiên và được chấp nhận.
  const howeverAfterFrontedAdjunct = order => {
    if (!isAltOrder(order)) return false
    const first = chunks[0]
    if (!first || !/^\s*however\s*,?\s*$/i.test(first.text || '')) {
      return false
    }
    const pos = order.indexOf(first.id)
    if (pos <= 0 || pos === order.length - 1) return false
    const beforeIds = order.slice(0, pos)
    if (!beforeIds.every(id => movable.has(id))) return false
    const before = beforeIds.map(id => byId(id)?.text || '')
      .join(' ').trim()
    // Round 35: "Because this brings substantial mutual benefits,
    // however, I believe companies should provide…" là tự nhiên —
    // however tương phản với đoạn trước, because là lý do của lập
    // trường; round 34 từ chối mọi however ngay sau adjunct đưa lên
    // đầu nên lớp này bị chấm sai (26 trật tự corpus, đều because).
    // However xếp chồng sau mệnh đề nhượng bộ/điều kiện đưa lên đầu
    // (although/while/when/if…) vẫn bị từ chối.
    return /^(although|even though|while|when|if|unless|whereas|by|without|instead of|faced with|depending on)\b/i
      .test(before)
  }
  // Cụm giới từ chỉ bối cảnh mở đầu ("In some cities, people are
  // choosing cars…, while in other cities cycling…") đưa xuống cuối
  // sẽ nhảy qua mệnh đề while đối chiếu và dính vào mệnh đề while
  // đó ("…while in other cities cycling is replacing car travel, in
  // some cities"), phá cặp tương phản some/other. Cụm bối cảnh chỉ
  // đổi vị trí khi không có mệnh đề while/whereas đối chiếu ở giữa;
  // từ nối diễn ngôn cuối câu (on balance/overall) không thuộc lớp.
  const contextPpCrossesContrast = order => {
    if (!isAltOrder(order)) return false
    const first = chunks[0]
    if (!first || order[order.length - 1] !== first.id
        || !movable.has(first.id)) return false
    if (!/^\s*(in|at|on|during|within)\s+(?!balance\b)/i
      .test(first.text || '')) return false
    return chunks.slice(1).some(c => /\b(while|whereas)\b/i
      .test(c.text || ''))
  }
  // Mảnh movable chứa cả mệnh đề chính (kèm "for example" chen giữa:
  // "In a fast-growing city, for example, families … may now eat it
  // daily,") còn các mảnh cố định chỉ là cụm phân từ bổ nghĩa
  // ("pushing up demand for feed and farmland"): đưa mệnh đề chính
  // xuống cuối để cụm phân từ mở đầu câu không có chủ ngữ kiểm soát
  // (dangling participle, quan hệ nhân quả bị đảo). Cụm V-ing làm
  // chủ ngữ thật thì phần cố định còn lại chứa động từ hữu hạn của
  // nó ("producing … can be impractical"), không thuộc lớp này.
  // Round 34 integrator: động từ hữu hạn đó có thể là động từ
  // thường ngôi ba ("covering … family removes the fee barrier,
  // although help … may still be needed", 2025 de86) chứ không
  // chỉ trợ động từ trong danh sách dưới; mảnh cố định mở đầu
  // subject_np V-ing + verb_phrase là mệnh đề chính trọn vẹn nên
  // for example medial sau chủ ngữ gerund là tự nhiên.
  const danglingParticiple = order => {
    if (!isAltOrder(order)) return false
    const firstChunk = byId(order[0])
    if (!/^\s*[a-z]+ing\b/i.test(firstChunk?.text || '')
        || movable.has(order[0])) return false
    const fixedChunks = order.filter(id => !movable.has(id))
      .map(id => byId(id))
    if (fixedChunks[0]?.role === 'subject_np'
        && fixedChunks[1]?.role === 'verb_phrase') return false
    const fixedText = order.filter(id => !movable.has(id))
      .map(id => byId(id)?.text || '').join(' ')
    if (/\b(is|are|was|were|can|could|may|might|must|should|will|would|has|have|had)\b/i
      .test(fixedText)) return false
    const movableText = order.filter(id => movable.has(id))
      .map(id => byId(id)?.text || '').join(' ')
    return /\b(is|are|was|were|can|could|may|might|must|should|will|would|has|have|had)\b/i
      .test(movableText)
  }
  // Class-closure C25: without + V-ing đưa lên đầu mà chủ ngữ
  // mệnh đề chính là vật/việc vô tri không thể thực hiện hành
  // động của gerund thì chủ ngữ ngầm bị treo ("Without
  // bringing in enough revenue, those expenses can recur";
  // "Without solving the final part, a bus service may be
  // available"; "Without indicating…, a documentary may
  // show…"). Chủ ngữ tổ chức/trừu tượng làm tác nhân ẩn dụ
  // ("a balanced timetable can support… without treating…",
  // "an education system can prioritise… without
  // abandoning…") vẫn tự nhiên nên không thuộc lớp này.
  const danglingWithout43 = order => {
    if (!isAltOrder(order)) return false
    const firstChunk = byId(order[0])
    if (!/^\s*without\s+(bringing|indicating|demonstrating|narrowing|giving|making|solving)\b/i
        .test(firstChunk?.text || '')) return false
    const subjectText = order.slice(1)
      .map(id => byId(id)).find(c => c?.role === 'subject_np')
      ?.text || ''
    return /\b(expenses|documentary|urgency|balance|need|limit|service)\b/i
      .test(subjectText)
  }
  // REOPEN C25: (1) rather-than ở cuối câu ngay sau adjunct
  // movable không phải từ nối diễn ngôn (by filtering… rather
  // than brand image / from this perspective rather than
  // training alone / through guided practice rather than
  // depending…) thì rather-than dính vào adjunct đó thay vì
  // bổ ngữ mệnh đề chính như câu gốc. Rather-than sau for
  // example/on balance/however (parenthetical) và rather-than
  // medial có dấu phẩy đóng vẫn tự nhiên. (2) however medial
  // ngay trước mệnh đề as lý do (…flights, however, as cars
  // remain…) làm however dính vào mệnh đề as; however đầu câu
  // trước as đưa lên đầu và however medial trước because (dấu
  // phẩy hai phía, mẫu đã nhận từ round 34) không thuộc lớp.
  const ratherThanMisattach44 = order => {
    if (!isAltOrder(order) || order.length < 3) return false
    const lastId44 = order[order.length - 1]
    const prevId44 = order[order.length - 2]
    if (!/^rather than\b/i
        .test(String(byId(lastId44)?.text || '').trim())) {
      return false
    }
    if (!movable.has(prevId44)) return false
    if (ids.indexOf(lastId44) === ids.indexOf(prevId44) + 1) {
      return false
    }
    return !/^(for example|for instance|on balance|overall|however|admittedly|nevertheless|more importantly|by contrast|in contrast),?$/i
      .test(String(byId(prevId44)?.text || '').trim())
  }
  const howeverAsScope44 = order => {
    if (!isAltOrder(order)) return false
    const pos44 = order.findIndex(id =>
      /^however,?$/i.test(String(byId(id)?.text || '').trim()))
    if (pos44 <= 0 || pos44 >= order.length - 1) return false
    return /^(?:as\s+[a-z]|although\b|even though\b|while\b|whereas\b)/i
      .test(String(byId(order[pos44 + 1])?.text || '').trim())
  }
  const orderOk = order => violatedIn(order).length === 0
    && fixedOrderOk(order) && movableEndsOk(order)
    && !ratherThanMisattach44(order) && !howeverAsScope44(order)
    && !strandsAdverb(order) && !strandsConjunction(order)
    && !reducedSubjectChange(order) && !conclusionMarkerStranded(order)
    && !strandedComplement(order) && !strandsBareNp(order)
    && !howeverFinalComplement(order)
    && !discourseScopeBad(order)
    && !howeverAfterFrontedAdjunct(order)
    && !contextPpCrossesContrast(order) && !danglingParticiple(order)
    && !danglingWithout43(order)
  if (assignments.some(orderOk)) {
    return { ok: true, violated: null }
  }
  const otherwiseOk = order => violatedIn(order).length === 0
    && fixedOrderOk(order) && movableEndsOk(order)
  if (assignments.some(order => otherwiseOk(order)
      && strandsConjunction(order))) {
    return { ok: false, violated: null, reason: 'stranded_conjunction' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && reducedSubjectChange(order))) {
    return { ok: false, violated: null, reason: 'reduced_subject_change' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && strandsAdverb(order))) {
    return { ok: false, violated: null, reason: 'stranded_adverb' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && conclusionMarkerStranded(order))) {
    return { ok: false, violated: null, reason: 'conclusion_marker_position' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && strandedComplement(order))) {
    return { ok: false, violated: null, reason: 'stranded_complement' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && howeverFinalComplement(order))) {
    return { ok: false, violated: null, reason: 'however_final_complement' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && discourseScopeBad(order))) {
    return { ok: false, violated: null, reason: 'discourse_scope' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && strandsBareNp(order))) {
    return { ok: false, violated: null, reason: 'stranded_bare_np' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && howeverAfterFrontedAdjunct(order))) {
    return { ok: false, violated: null,
      reason: 'however_after_fronted_adjunct' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && contextPpCrossesContrast(order))) {
    return { ok: false, violated: null, reason: 'context_pp_misattach' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && danglingParticiple(order))) {
    return { ok: false, violated: null, reason: 'dangling_participle' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && danglingWithout43(order))) {
    return { ok: false, violated: null, reason: 'dangling_without' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && ratherThanMisattach44(order))) {
    return { ok: false, violated: null,
      reason: 'rather_than_misattach' }
  }
  if (assignments.some(order => otherwiseOk(order)
      && howeverAsScope44(order))) {
    return { ok: false, violated: null, reason: 'however_as_scope' }
  }
  const always = precedence.find(pair => assignments.every(order => violatedIn(order).includes(pair)))
  if (always) return { ok: false, violated: always, reason: 'precedence' }
  if (assignments.every(order => !movableEndsOk(order))) {
    if (assignments.some(order => discourseScopeBad(order))) {
      return { ok: false, violated: null, reason: 'discourse_scope' }
    }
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
export function shuffleChunks(rawAssembly, seedText, attempt = 0) {
  const assembly = deriveMovableAdjuncts(rawAssembly)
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
/* CLS degraded -> upgrade: bản suy giảm giữ chiều cao gần một màn
   hình trong lúc chờ overlay, nên thẻ/bài tập bổ sung khi nâng cấp
   không đẩy nội dung dưới Language Lab trong viewport. Chiều cao
   thật trước nâng cấp được giữ qua draw() bằng min-height inline. */
.t2lab[data-overlay-pending=true] .sheet{min-height:calc(100dvh - 140px)}
.t2lab .bar{min-height:68px}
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
/* Tải overlay dùng chung: mọi instance trên cùng URL chia sẻ một     */
/* promise (không fetch lại 25MB cho mỗi lần đổi đề/instance), có      */
/* timeout + abort; thất bại/timeout thì xoá cache để lần mount sau   */
/* thử lại, thành công thì giữ bản đã normalize.                       */
/* ------------------------------------------------------------------ */
export const OVERLAY_TIMEOUT_MS = 15000
const overlayPromises = new Map()
export function fetchJsonWithTimeout(url, timeoutMs = OVERLAY_TIMEOUT_MS) {
  if (typeof fetch !== 'function') return Promise.reject(new Error('fetch unavailable'))
  const controller = typeof AbortController === 'function'
    ? new AbortController() : null
  let timer = null
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => {
      try { controller?.abort() } catch { /* đã xong */ }
      reject(new Error(`${url}: timeout after ${timeoutMs}ms`))
    }, timeoutMs)
  })
  const request = (async () => {
    const res = await fetch(url, controller ? { signal: controller.signal } : undefined)
    if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`)
    const data = await res.json()
    // Bank năm (2025.json/2026.json) bị cắt một phần là tải hỏng:
    // ném lỗi để caller xoá cache promise và thử lại thật, thay vì
    // nhận bank một đề là đã tải. URL khác giữ nguyên hành vi cũ.
    const yearMatch = String(url)
      .match(/(?:^|\/)(\d{4})\.json(?:[?#]|$)/)
    if (yearMatch && !isUsableYearBank(data, yearMatch[1])) {
      throw new Error(`${url}: partial or wrong-shape year bank`)
    }
    return data
  })()
  return Promise.race([request, timeout])
    .finally(() => { if (timer) clearTimeout(timer) })
}
// Overlay ~25MB không tranh băng thông với dữ liệu năm/đề cần cho
// lần vẽ đầu: chỉ bắt đầu fetch khi trình duyệt rảnh (idle), tối đa
// chờ 2 giây để không trì hoãn vô hạn trên trang bận liên tục.
// Đồng hồ timeout tính từ lúc fetch thật bắt đầu.
const scheduleOverlayStart = start => new Promise(resolve => {
  const run = () => resolve(start())
  if (typeof requestIdleCallback === 'function') {
    requestIdleCallback(run, { timeout: 2000 })
  } else {
    setTimeout(run, 0)
  }
})
// JSON.parse toàn bộ overlay ~25MB là một long task riêng (đo được
// 250–450ms trên CPU bị throttle), kể cả khi normalize đã chia lát.
// Schema academic-v2 là {version, generatedFrom, counts, prompts:[…]}:
// quét ranh giới từng object prompt (tôn trọng chuỗi/escape) và
// JSON.parse từng prompt theo lát thời gian, nhường luồng chính giữa
// các lát. Schema khác/không quét được thì fallback JSON.parse toàn bộ.
export async function parseOverlayJsonTextChunked(text,
  { sliceMs = 8, deadline = Infinity } = {}) {
  const source = String(text || '')
  const promptsMatch = source.match(/"prompts"\s*:\s*\[/)
  const promptsKey = promptsMatch ? promptsMatch.index : -1
  const arrayStart = promptsMatch
    ? promptsKey + promptsMatch[0].length - 1 : -1
  if (arrayStart < 0) return JSON.parse(source)
  const prompts = []
  let i = arrayStart + 1
  let sliceStart = performance.now()
  const maybeYield = async () => {
    if (performance.now() > deadline) throw new Error('overlay parse timeout')
    if (performance.now() - sliceStart >= sliceMs) {
      await yieldToMain()
      sliceStart = performance.now()
    }
  }
  while (i < source.length) {
    while (i < source.length && /[\s,]/.test(source[i])) i++
    if (source[i] === ']') {
      // Sau mảng prompts chỉ được có "}" đóng object rồi hết file
      // (schema academic-v2 đặt prompts cuối). Rác thừa sau "}" hoặc
      // khoá khác sau prompts: nhường JSON.parse toàn bộ phán quyết
      // — rác thừa bị từ chối như JSON hỏng, không nhận lặng lẽ.
      if (!/^\s*}\s*$/.test(source.slice(i + 1))) {
        return JSON.parse(source)
      }
      // Phần đầu (version/generatedFrom/counts) nhỏ: parse nguyên văn
      // bằng cách đóng object với mảng prompts rỗng rồi thay prompts.
      // Đầu hỏng ({"version":@@,…}) phải bị từ chối, không được bỏ
      // metadata rồi nhận prompts như overlay lành.
      const head = JSON.parse(
        `${source.slice(0, promptsKey)}"prompts":[]}`)
      return { ...head, prompts }
    }
    if (source[i] !== '{') return JSON.parse(source)
    const start = i
    let depth = 0, inString = false, escaped = false
    for (; i < source.length; i++) {
      const ch = source[i]
      if (inString) {
        if (escaped) escaped = false
        else if (ch === '\\') escaped = true
        else if (ch === '"') inString = false
      } else if (ch === '"') inString = true
      else if (ch === '{' || ch === '[') depth++
      else if (ch === '}' || ch === ']') {
        depth--
        if (depth === 0) { i++; break }
      }
      if ((i - start) % 100000 === 99999) await maybeYield()
    }
    if (depth !== 0) return JSON.parse(source)
    prompts.push(JSON.parse(source.slice(start, i)))
    await maybeYield()
  }
  return JSON.parse(source)
}
// res.text() trên overlay ~25MB giải mã cả khối trong một task; đọc
// stream và giải mã từng lát 512KB, nhường luồng chính giữa các lát.
async function readResponseTextChunked(res, deadline) {
  if (!res.body?.getReader || typeof TextDecoder !== 'function') {
    return res.text()
  }
  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  const parts = []
  let sliceStart = performance.now()
  for (;;) {
    const { done, value } = await reader.read()
    if (done) break
    for (let offset = 0; offset < value.length; offset += 524288) {
      parts.push(decoder.decode(
        value.subarray(offset, offset + 524288), { stream: true }))
      if (performance.now() > deadline) {
        throw new Error('overlay read timeout')
      }
      if (performance.now() - sliceStart >= 8) {
        await yieldToMain()
        sliceStart = performance.now()
      }
    }
  }
  parts.push(decoder.decode())
  return parts.join('')
}
function fetchOverlayJsonWithTimeout(url, timeoutMs) {
  if (typeof fetch !== 'function') {
    return Promise.reject(new Error('fetch unavailable'))
  }
  const controller = typeof AbortController === 'function'
    ? new AbortController() : null
  const deadline = performance.now() + timeoutMs
  let timer = null
  const timeout = new Promise((_, reject) => {
    timer = setTimeout(() => {
      try { controller?.abort() } catch { /* đã xong */ }
      reject(new Error(`${url}: timeout after ${timeoutMs}ms`))
    }, timeoutMs)
  })
  const request = (async () => {
    const res = await fetch(url,
      controller ? { signal: controller.signal } : undefined)
    if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`)
    return parseOverlayJsonTextChunked(
      await readResponseTextChunked(res, deadline), { deadline })
  })()
  return Promise.race([request, timeout])
    .finally(() => { if (timer) clearTimeout(timer) })
}
const perfMark = name => {
  try { performance.mark(`language-lab:${name}`) } catch { /* không có Performance API */ }
}
export function loadLanguageLabOverlay(url, timeoutMs = OVERLAY_TIMEOUT_MS) {
  const key = String(url)
  if (!overlayPromises.has(key)) {
    const promise = scheduleOverlayStart(() => {
      perfMark('overlay-fetch-start')
      return fetchOverlayJsonWithTimeout(key, timeoutMs)
    })
      .then(raw => {
        perfMark('overlay-json-parsed')
        return normalizeOverlayAsync(raw)
      })
      .then(loaded => {
        perfMark('overlay-normalized')
        // Bucket thiếu/rỗng một phần cũng là tải hỏng: trả null để
        // cache promise bị xoá và lần thử lại fetch thật.
        return isUsableOverlay(loaded) ? loaded : null
      })
      .catch(() => null)
      .then(loaded => {
        // Không giữ promise thất bại vĩnh viễn: mount sau được thử lại.
        if (!loaded && overlayPromises.get(key) === promise) {
          overlayPromises.delete(key)
        }
        return loaded
      })
    overlayPromises.set(key, promise)
  }
  return overlayPromises.get(key)
}

/* ------------------------------------------------------------------ */
/* languageLab(root, topic, records, sections, current, year[, opts]) */
/* opts: {overlay, stanceId, routeIds:{body1,body2}, initialTab,      */
/*        onStateChange(tabIndex, section), overlayUrl,               */
/*        overlayTimeoutMs}                                           */
/* ------------------------------------------------------------------ */
// Mỗi lần mount vào một root tăng generation của root đó: overlay về
// muộn của lần mount cũ không được vẽ đè đề/lập trường mới. Instance
// id duy nhất cho tab/panel để nhiều Language Lab cùng trang không
// trùng id/aria-controls.
const rootGenerations = new WeakMap()
const overlayIndexCache = new WeakMap()
let instanceCounter = 0
export function languageLab(root, topic, records, sections, current, year, options = {}) {
  const doc = root?.ownerDocument
  const generation = root && (typeof root === 'object' || typeof root === 'function')
    ? (rootGenerations.get(root) || 0) + 1 : 0
  if (generation) rootGenerations.set(root, generation)
  const instanceId = `t2lab-${++instanceCounter}`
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
    const vi = String(r.vi || '').trim()
    // Class-closure C36: thẻ meta "(ý chính)" trong dữ liệu
    // idea không hiện cho học viên (dòng đã ghi "Ý:" phía
    // trước); dữ liệu gốc giữ nguyên cho các slice dữ liệu.
    const idea = String(r.idea || '').trim()
      .replace(/\s*\(ý chính\)\s*$/i, '').trim()
    if (idea && !isIdeaDuplicate(idea, vi, r.title)) parts.push(box('vi', `Ý: ${idea}`))
    if (vi) parts.push(box('vi', vi))
    else if (idea && !parts.length) parts.push(box('vi', idea))
    return parts
  }

  // Overlay đã normalize (cache hit) vẽ ngay; overlay thô chưa
  // normalize thì normalize async chia lát và nâng cấp tại chỗ như
  // đường fetch, không chặn mount bằng long task đồng bộ.
  let overlay = null
  let overlayPending = false
  let overlayFailed = false
  let pendingOverlayPromise = null
  if (options.overlay === undefined) {
    overlayPending = typeof fetch === 'function'
  } else if (options.overlay && typeof options.overlay === 'object'
      && normalizeOverlayCache.has(options.overlay)
      && isUsableOverlay(normalizeOverlayCache.get(options.overlay))) {
    overlay = normalizeOverlayCache.get(options.overlay)
  } else if (options.overlay && typeof options.overlay === 'object') {
    overlayPending = true
    pendingOverlayPromise = normalizeOverlayAsync(options.overlay)
      .catch(() => null)
  }
  const stanceId = options.stanceId || topic.stanceId || null
  const routeIds = options.routeIds || topic.routeIds || {}

  // Chỉ mục theo đề/đoạn dựng một lần cho mỗi object overlay:
  // khớp mềm không quét toàn bộ records (~15k khoá) cho từng câu ở
  // mỗi lần mount/đổi đề, chỉ xét các record của đúng năm/đề/đoạn.
  const overlayIndex = () => {
    let index = overlayIndexCache.get(overlay)
    if (index) return index
    index = { records: new Map(), stances: new Map() }
    for (const [key, value] of Object.entries(overlay.records)) {
      const parts = key.split('/')
      if (parts.length !== 6) continue
      const bucket = `${parts[0]}/${parts[1]}/${parts[3]}`
      if (!index.records.has(bucket)) index.records.set(bucket, [])
      index.records.get(bucket).push({ parts, value })
    }
    for (const [key, value] of Object.entries(overlay.stances)) {
      const parts = key.split('/')
      if (parts.length < 3) continue
      const bucket = `${parts[0]}/${parts[1]}`
      if (!index.stances.has(bucket)) index.stances.set(bucket, [])
      index.stances.get(bucket).push(value)
    }
    overlayIndexCache.set(overlay, index)
    return index
  }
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
    const bucket = overlayIndex().records
      .get(`${year}/${topic.id}/${section}`) || []
    for (const { parts, value } of bucket) {
      const [, , stance, , route, slotId] = parts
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
    const matches = overlayIndex().stances
      .get(`${year}/${topic.id}`) || []
    return matches.length === 1 ? matches[0] : null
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
          classification: classifyRecord(effective, ov, stanceId),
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
  // Trạng thái bài tập theo khoá câu: overlay về muộn nâng cấp bản
  // suy giảm, đổi tab/đoạn, hay vẽ lại đều không xoá đáp án đang làm,
  // mảnh đã ghép, phản hồi đã chấm, hay câu minh họa đã mở.
  const exerciseState = new Map()
  const stateFor = key => {
    if (!exerciseState.has(key)) exerciseState.set(key, {})
    return exerciseState.get(key)
  }

  // Bản suy giảm khi overlay đang tải / tải hỏng: nhãn phải nói đúng
  // trạng thái tải ("đang tải" / "chưa tải được"), không ghi "chưa
  // có phân tích / chưa kiểm chứng" như thể dữ liệu không tồn tại.
  const missingLayerLabel = () => overlayPending
    ? 'ĐANG TẢI PHÂN TÍCH'
    : overlayFailed ? 'CHƯA TẢI ĐƯỢC PHÂN TÍCH' : 'CHƯA CÓ PHÂN TÍCH'
  // failedText: câu chữ riêng cho trạng thái tải hỏng khi normalText
  // khẳng định "chưa kiểm chứng/chưa có" — tải hỏng không chứng minh
  // dữ liệu không tồn tại, chỉ nói chưa tải được + đường thử lại.
  // Fallback tải hỏng KHÔNG bao giờ prepend normalText: normalText
  // khẳng định "chưa có/chưa kiểm chứng" — tải hỏng không chứng minh
  // dữ liệu không tồn tại. Call site truyền failedText riêng để giữ
  // hướng dẫn học tập; thiếu thì dùng câu trung thực chung.
  const missingText = (pendingText, normalText, failedText) => overlayPending
    ? pendingText
    : overlayFailed
      ? (failedText
        || 'Chưa tải được phân tích chi tiết cho phần này; bấm “Thử tải lại phân tích” ở đầu tab.')
      : normalText
  const bar = box('bar'), tabs = box('tabs'), sheet = box('sheet')
  tabs.setAttribute('role', 'tablist')
  tabs.setAttribute('aria-label', 'Bốn tab Language Lab')
  root.classList.add('t2lab')
  root.dataset.t2labInstance = instanceId
  root.dataset.overlayPending = String(overlayPending)
  root.setAttribute('aria-busy', String(overlayPending))
  root.replaceChildren(make('style', '', css), bar, sheet)
  bar.append(make('strong', '', 'Language Lab'), tabs)
  if (!root.classList.contains('gw-lab')) bar.append(btn('Đóng', () => root.closest('dialog')?.close()))

  const select = make('select')
  select.dataset.focusKey = 'section-select'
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
    b.id = `${instanceId}-tab-${i}`
    b.dataset.focusKey = `tab-${i}`
    b.setAttribute('aria-controls', `${instanceId}-panel`)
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
    const headLabel = ns.headLabel || nearSynonymHeadLabel(ns)
    const parts = [enBox(`${headLabel}: ${ns.term}${ns.ipa ? ` /${ns.ipa}/` : ''}`, 'vi')]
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
      return tile('Cụm theo chủ đề', 'missing', missingLayerLabel(),
        box('vi', missingText(
          'Đang tải phân tích chi tiết cho đề này…',
          'Chưa có cụm chủ đề đã kiểm chứng cho đề này.',
          'Chưa tải được phân tích chi tiết nên cụm chủ đề đã kiểm chứng chưa hiển thị; bấm “Thử tải lại phân tích” ở đầu tab.')))
    }
    const [term, , meaning, alt] = pair
    return tile(`Cụm theo chủ đề · ${meaning || ''}`, 'missing',
      overlayPending || overlayFailed
        ? missingLayerLabel() : 'CHƯA KIỂM CHỨNG IPA',
      enBox(term),
      box('vi', missingText(
        'Đang tải phân tích chi tiết; IPA/nghĩa đã kiểm chứng sẽ hiện khi tải xong.',
        'IPA chưa kiểm chứng nên không hiển thị.',
        'Chưa tải được phân tích chi tiết nên IPA/nghĩa đã kiểm chứng chưa hiển thị; bấm “Thử tải lại phân tích” ở đầu tab.')),
      alt ? enBox(`Cụm liên quan: ${alt}`, 'vi') : null,
      alt ? box('warn', missingText(
        'Đang tải điều kiện thay thế đã kiểm chứng — chưa thay trực tiếp vào câu.',
        'Cụm liên quan chưa có điều kiện thay thế đã kiểm chứng — không thay trực tiếp vào câu.',
        'Chưa tải được điều kiện thay thế đã kiểm chứng — chưa thay trực tiếp vào câu; bấm “Thử tải lại phân tích” ở đầu tab.')) : null)
  }
  const coverageLine = rows => {
    const withOverlay = rows.filter(e => e.overlay).length
    return box('coverage', overlay
      ? `Phân tích từng câu: ${withOverlay}/${rows.length} câu trong đoạn này. Câu chưa có phân tích được ghi rõ, không dùng mẫu chung.`
      : missingText(
        'Đang tải phân tích từng câu cho đề này… tạm hiện câu mẫu và cụm từ then chốt trong câu.',
        'Chưa có phân tích từng câu cho đề này: chỉ hiện câu mẫu và cụm từ then chốt trong câu.',
        'Chưa tải được phân tích từng câu cho đề này; tạm hiện câu mẫu và cụm từ then chốt trong câu. Bấm “Thử tải lại phân tích” ở đầu tab.'))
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
    } else if (!(para?.analysisVi || []).some(line => String(line || '').trim())
        && !(para?.pitfallsVi || []).some(line => String(line || '').trim())) {
      sheet.append(tile('Phân tích biến đổi', 'missing', missingLayerLabel(),
        box('vi', missingText(
          'Đang tải phân tích biến đổi cho đề này… Hãy đối chiếu đề gốc với câu diễn đạt lại ở trên: chủ thể, lượng từ, mức chắc chắn, phạm vi và cả hai phía (nếu đề có) phải được giữ nguyên.',
          'Chưa có phân tích biến đổi cho đề này. Hãy đối chiếu đề gốc với câu diễn đạt lại ở trên: chủ thể, lượng từ, mức chắc chắn, phạm vi và cả hai phía (nếu đề có) phải được giữ nguyên.',
          'Chưa tải được phân tích biến đổi cho đề này; bấm “Thử tải lại phân tích” ở đầu tab. Hãy đối chiếu đề gốc với câu diễn đạt lại ở trên: chủ thể, lượng từ, mức chắc chắn, phạm vi và cả hai phía (nếu đề có) phải được giữ nguyên.'))))
    }
    const taskNote = overlay?.topics[`${year}/${topic.id}`]?.taskNoteVi
    const analysisLines = (para?.analysisVi || [])
      .map(line => String(line || '').trim()).filter(Boolean)
    const pitfallLines = (para?.pitfallsVi || [])
      .map(line => String(line || '').trim()).filter(Boolean)
    if (taskNote || analysisLines.length || pitfallLines.length) {
      const list = make('ul', 'checklist')
      for (const line of analysisLines) list.append(make('li', '', line))
      for (const line of pitfallLines) list.append(make('li', 'bad', `Tránh: ${line}`))
      sheet.append(tile('Phân tích yêu cầu đề', '', 'TRONG ĐỀ',
        taskNote ? box('vi', taskNote) : null,
        (analysisLines.length || pitfallLines.length) ? list : null))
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
        ? tile(`${first.entry.record.mark || ''} · ${first.entry.classification.displayTitle || first.entry.record.title || ''}`, '', 'TRONG CÂU',
            enBox(`${item.lemma || item.span.text}${item.ipa ? ` /${item.ipa}/` : ''}`),
            item.pos ? box('vi', item.pos) : null,
            item.vi ? box('vi', item.vi) : null,
            item.collocationVi ? box('vi', `Kết hợp thường gặp: ${item.collocationVi}`) : null,
            ...nearSynonymParts(item.nearSynonym))
        : tile(`${first.entry.record.mark || ''} · ${first.entry.classification.displayTitle || first.entry.record.title || ''}`, 'missing',
            overlayPending || overlayFailed
              ? `TRONG CÂU — ${missingLayerLabel()}`
              : 'TRONG CÂU — CHƯA KIỂM CHỨNG',
            enBox(item.lemma),
            box('vi', missingText(
              'Cụm nguyên văn trong câu; đang tải IPA/nghĩa đã kiểm chứng…',
              'Cụm nguyên văn trong câu; chưa có IPA/nghĩa đã kiểm chứng.',
              'Cụm nguyên văn trong câu; chưa tải được IPA/nghĩa đã kiểm chứng — bấm “Thử tải lại phân tích” ở đầu tab.')))
      for (const occ of group.occurrences) {
        card.append(
          box('tag', `${occ.entry.record.mark || ''} · ${occ.entry.classification.displayTitle || occ.entry.record.title || ''}`),
          richEn(occ.entry.record.en, [occ.span], 'hint'),
          ...ideaVi(occ.entry.record),
        )
      }
      grid.append(card)
    }
    if (!groups.size) {
      grid.append(tile('Từ vựng trong đoạn', 'missing', missingLayerLabel(),
        box('vi', missingText(
          'Đang tải phân tích từ vựng cho đoạn này…',
          'Đoạn này chưa có cụm từ vựng nguyên văn đã kiểm chứng để hiển thị.',
          'Chưa tải được phân tích từ vựng cho đoạn này; bấm “Thử tải lại phân tích” ở đầu tab.'))))
    }
    sheet.append(grid)
    // Từ vựng chủ đề đã biên tập nhưng không attested trong đoạn đang xem
    // (kể cả mục mở rộng): thẻ riêng, không giả vờ là trong câu.
    const shownTerms = new Set([...groups.values()].map(g => String(g.item.lemma || '').toLowerCase()))
    // Round 41 (F): lập trường guided dùng Tab 2 riêng của guided
    // (stance.vocab từ prompts[].guided), không dùng vocab đề thường.
    const topicVocab = (lookupStanceOverlay()?.vocab
        || overlay?.topics[`${year}/${topic.id}`]?.vocab || [])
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
    const rawCloze = entry.overlay?.cloze
    if (!rawCloze) return null
    const cloze = {
      ...rawCloze,
      en: entry.record.en,
      answers: clozeAnswers(rawCloze, entry.record.en),
      hintVi: correctClozeHintVi(rawCloze, entry.record.en),
    }
    const wrap = box('')
    wrap.append(box('tag', 'Điền vào chỗ trống — nhớ lại câu mẫu'))
    if (!spanIsSafe(entry.record.en, cloze.span) || /[.!?]$/.test(cloze.span.text)) {
      wrap.append(box('vi', 'Chỗ trống không còn khớp câu mẫu hiện tại nên không hiển thị bài tập.'))
      return wrap
    }
    wrap.append(box('vi', 'Bài này kiểm tra khả năng nhớ lại chính xác từ/cụm trong câu mẫu, không phải mọi cách diễn đạt tương đương đều được chấm đúng. Một số biến thể đồng nghĩa an toàn đã liệt kê sẵn cũng được chấp nhận. Chỉ một chỗ trống duy nhất ở vị trí được gợi ý.'))
    const saved = stateFor(`${entry.key}|cloze`)
    const line = box('hint'); line.setAttribute('lang', 'en')
    const input = make('input', 'cloze-input')
    input.type = 'text'
    input.dataset.focusKey = `${entry.key}|cloze-input`
    input.value = saved.value || ''
    input.addEventListener('input', () => { saved.value = input.value })
    input.setAttribute('aria-label',
      `Chỗ trống: ${maskClozeAnswers(cloze.hintVi || cloze.target || 'yếu tố cấu trúc trong câu', cloze)}`)
    input.setAttribute('autocomplete', 'off')
    // Round 34: chỉ che đúng span đích trong dòng cloze. Che mọi
    // lần lặp lại tạo hai chỗ trống cho một đáp án ("necessary
    // ____ … effective ____") trong khi gợi ý chỉ phủ một
    // collocation; lần lặp lại ở cấu trúc khác giữ nguyên văn.
    line.append(
      doc.createTextNode(entry.record.en.slice(0, cloze.span.start)),
      input,
      doc.createTextNode(entry.record.en.slice(cloze.span.end)),
    )
    const feedback = box('vi'); feedback.setAttribute('aria-live', 'polite')
    if (saved.feedbackText) {
      feedback.className = saved.feedbackClass || 'vi'
      feedback.textContent = saved.feedbackText
    }
    const saveFeedback = () => {
      saved.value = input.value
      saved.feedbackText = feedback.textContent
      saved.feedbackClass = feedback.className
      saved.revealDisabled = revealBtn.disabled
    }
    const revealBtn = btn('Xem đáp án', () => {
      feedback.className = 'hint'
      const variants = (cloze.answers || [cloze.span.text]).filter(a => normalizeAnswer(a) !== normalizeAnswer(cloze.span.text))
      feedback.textContent = `Đáp án trong câu mẫu: ${cloze.span.text}.${variants.length ? ` Biến thể cũng được chấp nhận trong bài nhớ lại này: ${variants.join(' · ')}.` : ' Bài nhớ lại này chỉ chấp nhận đúng từ/cụm trong câu mẫu.'}${cloze.hintVi ? ` ${cloze.hintVi}` : ''}`
      saveFeedback()
    })
    revealBtn.dataset.focusKey = `${entry.key}|cloze-reveal`
    revealBtn.disabled = saved.revealDisabled !== false
    revealBtn.title = 'Hãy thử điền và bấm Kiểm tra trước khi xem đáp án.'
    const check = () => {
      if (!normalizeAnswer(input.value)) {
        feedback.className = 'warn'
        feedback.textContent = 'Hãy điền một đáp án trước khi kiểm tra.'
        saveFeedback()
        input.focus()
        return
      }
      onAttempt('cloze')
      revealBtn.disabled = false
      if (clozeAccepts(cloze, input.value, entry.record.en)) {
        feedback.className = 'okbox'
        feedback.textContent = `✓ Đúng với câu mẫu. Đáp án được chấp nhận trong bài nhớ lại này: ${(cloze.answers || [cloze.span.text]).join(' · ')}`
      } else {
        feedback.className = 'warn'
        feedback.textContent = `Chưa khớp câu mẫu. ${cloze.hintVi || 'Hãy xét yếu tố cấu trúc mà chỗ trống yêu cầu.'} Một từ đồng nghĩa khác có thể đúng về nghĩa nhưng không phải đáp án nhớ lại của bài này. Bạn có thể thử lại, hoặc xem đáp án.`
      }
      saveFeedback()
    }
    input.addEventListener('keydown', event => {
      if (event.key === 'Enter') { event.preventDefault(); check() }
    })
    const actions = box('row-actions')
    const checkBtn = btn('Kiểm tra', check)
    checkBtn.dataset.focusKey = `${entry.key}|cloze-check`
    actions.append(checkBtn, revealBtn)
    if (cloze.hintVi) wrap.append(box('vi', `Gợi ý: ${maskClozeAnswers(cloze.hintVi, cloze)}`))
    wrap.append(line, actions, feedback)
    return wrap
  }

  function assemblyExercise(entry, rawAssembly, partIndex, onAttempt, maskState = null,
    sentenceEn = entry.record.en) {
    // Phần assembly của record nhiều câu ghép đúng câu của nó, không
    // ghép trọn cả record: kiểm tra với câu tương ứng, không phải
    // toàn bộ en (nếu không cả 257 record mảng bị ẩn).
    if (!assemblyJoinMatchesEn(rawAssembly, sentenceEn)) return null
    const assembly = deriveMovableAdjuncts(rawAssembly)
    const chunks = assembly?.chunks || []
    if (chunks.length < 3 || chunks.length > 6) return null
    if (new Set(chunks.map(c => c.id)).size !== chunks.length) return null
    const wrap = box('')
    wrap.append(box('tag', partIndex == null
      ? 'Luyện ghép câu' : `Luyện ghép câu (phần ${partIndex + 1})`))
    const chosenBox = box('chosen'), tray = box('pieces')
    const feedback = box('vi'); feedback.setAttribute('aria-live', 'polite')
    const saved = stateFor(`${entry.key}|assembly:${partIndex}`)
    let attempt = saved.attempt || 0
    let chosen = (saved.chosen || [])
      .filter(id => chunks.some(c => c.id === id))
    // Đáp án cloze không được lộ qua mảnh ghép/aria/xem trước/phản hồi
    // trước lần thử cloze đầu tiên: che MỌI lần xuất hiện của đáp án
    // trong từng mảnh (kể cả lần lặp lại ngoài span ở mảnh khác),
    // rồi mới ghép câu xem trước để mảnh movable mang chỗ che theo
    // vị trí mới.
    const chunkOffset = assemblyChunkOffsets(chunks, entry.record.en)
    const formChunkId = new Map()
    for (const chunk of chunks) {
      if (!formChunkId.has(chunk.text)) formChunkId.set(chunk.text, chunk.id)
      for (const group of assembly.movable || []) {
        const form = (group?.variants || group?.forms)?.[chunk.id]
        for (const value of Object.values(form || {})) {
          if (typeof value === 'string' && !formChunkId.has(value)) {
            formChunkId.set(value, chunk.id)
          }
        }
      }
    }
    const displayText = text => {
      if (!maskState?.cloze || maskState.attempted()) return text
      const en = entry.record.en || ''
      const cloze = { ...maskState.cloze, en }
      if (text === en) return maskClozeAnswers(text, cloze, { en, offset: 0 })
      if (chosen.length && text === assembledText()) {
        return assembleChunkText(chosen.map((id, i) =>
          maskClozeAnswers(movableForm(chunkById(id), i), cloze,
            chunkOffset.has(id) ? { en, offset: chunkOffset.get(id) } : { en })),
          sentenceEn)
      }
      const chunkId = formChunkId.get(text)
      if (chunkId && chunkOffset.has(chunkId)) {
        return maskClozeAnswers(text, cloze,
          { en, offset: chunkOffset.get(chunkId) })
      }
      return maskClozeAnswers(text, cloze, { en })
    }
    const chunkById = id => chunks.find(c => c.id === id)
    const movableForm = (chunk, position) => {
      let shown = chunk.text
      for (const group of assembly.movable || []) {
        const groupIds = (Array.isArray(group) ? group : group?.ids || [])
        if (!groupIds.includes(chunk.id)) continue
        const form = (group?.variants || group?.forms)?.[chunk.id]
        if (!form) continue
        // Nhóm movable hai mảnh: dạng initial khi cả nhóm ở đầu
        // phần đã chọn, dạng final khi cả nhóm ở cuối phần đã chọn
        // đủ mảnh; mảnh đơn giữ logic vị trí đầu/cuối như cũ.
        // Round 32: nhóm trong stack đầu/cuối (hai adjunct cùng
        // lên đầu hoặc cùng xuống cuối) dùng dạng initial/final
        // của vị trí stack, không giữ dạng gốc của vị trí cũ.
        const groupChosen = groupIds.map(id => chosen.indexOf(id))
        const atStart = groupChosen.every(pos => pos >= 0)
          && chosen.slice(0, Math.min(...groupChosen))
            .every(id => movableIds.has(id))
        const atEnd = chosen.length === chunks.length
          && groupChosen.every(pos => pos >= 0)
          && chosen.slice(Math.max(...groupChosen) + 1)
            .every(id => movableIds.has(id))
        // Round 33: từ nối diễn ngôn không ở đầu/cuối phần đã chọn
        // đủ mảnh dùng dạng medial "overall," kể cả trong stack
        // cuối ngay trước adjunct khác; dạng final ", on balance"
        // ở đó xếp chồng dấu phẩy và thiếu dấu phẩy sau.
        const bare = String(chunk.text || '').trim()
          .match(/^(overall|on balance|however|admittedly|nevertheless|more importantly|by contrast|in contrast|for example|for instance),?$/i)
        if (bare && position > 0
            && chosen.length === chunks.length
            && position < chosen.length - 1) {
          shown = form.medial || `${bare[1].toLowerCase()},`
          break
        }
        if ((atStart || position === 0) && (form.initial || form.start)) {
          shown = form.initial || form.start
          // Adjunct thứ hai trong stack đầu đứng sau dấu phẩy của
          // adjunct trước: hạ chữ hoa đầu mảnh như bản ghép câu.
          if (position > 0) {
            const firstWord = (shown.match(/^[A-Z][a-z]+/) || [''])[0]
            if (firstWord
                && COMMON_STARTERS.has(firstWord.toLowerCase())) {
              shown = shown.charAt(0).toLowerCase() + shown.slice(1)
            }
          }
          break
        }
        if ((atEnd || (groupIds.length === 1
            && position === chosen.length - 1
            && chosen.length === chunks.length))
            && (form.final || form.end)) {
          shown = form.final || form.end
          break
        }
        // Từ nối diễn ngôn đứng giữa câu dùng dạng medial thường
        // ("overall,"/"however,") thay vì dạng mở đầu viết hoa;
        // dấu phẩy trước do assembleChunkText bổ sung ở bản xem
        // trước. Dữ liệu gốc chưa khai medial thì suy từ mảnh trần.
        if (position > 0 && !atStart && !atEnd) {
          if (form.medial) { shown = form.medial; break }
          if (bare) {
            shown = `${bare[1].toLowerCase()},`
            break
          }
        }
      }
      // Dạng final mở đầu bằng dấu phẩy đứng sau mảnh đã kết thúc
      // bằng dấu phẩy/chấm phẩy là dấu phẩy xếp chồng ở nút mảnh
      // ("…drawbacks, | , on balance"): bỏ dấu phẩy dẫn đầu.
      if (position > 0 && /^\s*,/.test(shown)) {
        const prevShown = movableForm(
          chunkById(chosen[position - 1]), position - 1)
        if (/[,;]\s*$/.test(String(prevShown).trim())) {
          shown = shown.replace(/^\s*,\s*/, '')
        }
      }
      return shown
    }
    const assembledText = () => assembleChunkText(
      chosen.map((id, i) => movableForm(chunkById(id), i)), sentenceEn)
    const renderPieces = () => {
      saved.chosen = [...chosen]
      saved.attempt = attempt
      const focusedKey = doc.activeElement?.dataset?.focusKey || ''
      const ownFocus = focusedKey
        .startsWith(`${entry.key}|assembly:${partIndex}:`) ? focusedKey : null
      chosenBox.replaceChildren(...chosen.map((id, i) => {
        // Mảnh đã chọn hiện đúng dạng theo vị trí (movableForm đầu/cuối
        // câu) như câu xem trước, không giữ dạng gốc gây hiểu lầm.
        const shown = displayText(movableForm(chunkById(id), i))
        const b = btn(shown, () => {
          chosen = chosen.filter(x => x !== id)
          feedback.textContent = ''; saved.feedbackText = ''
          renderPieces()
        })
        b.dataset.focusKey = `${entry.key}|assembly:${partIndex}:chunk:${id}`
        b.setAttribute('lang', 'en')
        b.setAttribute('aria-label', `Gỡ mảnh: ${shown}`)
        return b
      }))
      const trayOrder = shuffleChunks(assembly, entry.key, attempt)
        .filter(c => !chosen.includes(c.id))
      tray.replaceChildren(...trayOrder.map(chunk => {
        const shown = displayText(chunk.text)
        const b = btn(shown, () => {
          chosen.push(chunk.id)
          feedback.textContent = ''; saved.feedbackText = ''
          renderPieces()
        })
        b.dataset.focusKey = `${entry.key}|assembly:${partIndex}:chunk:${chunk.id}`
        b.setAttribute('lang', 'en')
        b.setAttribute('aria-label', `Chọn mảnh: ${shown}`)
        return b
      }))
      if (saved.feedbackText) {
        feedback.className = saved.feedbackClass || 'vi'
        feedback.textContent = saved.feedbackText
      } else if (chosen.length) {
        feedback.replaceChildren(enBox(displayText(assembledText()), 'hint'))
      }
      if (ownFocus) {
        wrap.querySelector(`[data-focus-key="${ownFocus}"]`)
          ?.focus({ preventScroll: true })
      }
    }
    const saveFeedback = () => {
      saved.feedbackText = feedback.textContent
      saved.feedbackClass = feedback.className
    }
    const checkBtn = btn('Kiểm tra', () => {
        if (chosen.length !== chunks.length) {
          feedback.className = 'warn'; feedback.textContent = 'Hãy chọn đủ các mảnh trước khi kiểm tra.'
          saveFeedback()
          return
        }
        onAttempt('assembly')
        const result = checkAssemblyOrder(assembly, chosen)
        if (result.ok) {
          const original = chunks.map(c => c.id).join('|') === chosen.join('|')
          feedback.className = 'okbox'
          feedback.textContent = original
            ? `✓ Đúng thứ tự. ${displayText(assembledText())}`
            : `✓ Đúng — trật tự này cũng tự nhiên: ${displayText(assembledText())} Cách viết gốc: ${displayText(sentenceEn)}`
        } else {
          feedback.className = 'warn'
          if (result.reason === 'stranded_adverb') {
            feedback.textContent = 'Chưa đúng: merely/simply/solely phải đứng ngay trước cụm nó bổ nghĩa (merely by…, simply because…), không đứng ở cuối câu khi cụm đó đã chuyển lên đầu câu.'
          } else if (result.reason === 'stranded_conjunction') {
            feedback.textContent = 'Chưa đúng: trật tự này bỏ rơi liên từ and/or/but ở cuối câu hoặc trước dấu câu, vì vế phối hợp mà nó nối đã chuyển đi. Hãy giữ hai vế phối hợp cạnh nhau như câu gốc.'
          } else if (result.reason === 'reduced_subject_change') {
            feedback.textContent = 'Chưa đúng: mệnh đề rút gọn if/when/while + phân từ không có chủ ngữ riêng, nên chuyển nó qua mệnh đề khác sẽ gắn chủ ngữ ngầm vào chủ ngữ của mệnh đề chính và đổi nghĩa. Hãy giữ nó cạnh mệnh đề mà nó bổ nghĩa trong câu gốc.'
          } else if (result.reason === 'conclusion_marker_position') {
            feedback.textContent = 'Chưa đúng: cụm mở đầu kết luận (in conclusion/on balance/overall) phải mở đầu câu hoặc đứng cuối câu, không đứng sau mệnh đề because/although được đưa lên đầu câu.'
          } else if (result.reason === 'stranded_complement') {
            feedback.textContent = 'Chưa đúng: từ so sánh ở cuối mảnh mệnh đề if (greater/more/less…) là bổ ngữ của động từ mệnh đề chính (consider/regard/find…), không thuộc mệnh đề if. Đưa mảnh đó lên đầu câu sẽ làm từ so sánh dính vào danh từ ngay trước nó và mệnh đề chính mất bổ ngữ; hãy giữ mảnh ở vị trí cuối như câu gốc.'
          } else if (result.reason === 'stranded_bare_np') {
            feedback.textContent = 'Chưa đúng: mảnh mệnh đề phụ bị cắt giữa danh sách danh từ (…sleep, / exercise and social contact…), nên đưa mảnh đó xuống cuối câu sẽ bỏ rơi phần còn lại của danh sách thành cụm danh từ không có động từ ở đầu câu. Hãy giữ mệnh đề phụ ở đầu câu như câu gốc.'
          } else if (result.reason === 'discourse_scope') {
            feedback.textContent = 'Từ nối này đang dính vào mệnh đề phụ/vế gần nhất thay vì cả lập trường. Đặt nó ở đầu câu, ngay sau chủ ngữ, hoặc cuối một mệnh đề chính duy nhất.'
          } else if (result.reason === 'however_final_complement') {
            feedback.textContent = 'Chưa đúng: However ở đầu câu tương phản cả lập trường với phần trước; đưa however xuống cuối, sau mệnh đề bổ ngữ của believe/agree/disagree…, sẽ làm however dính vào mệnh đề bổ ngữ đó. Hãy giữ However ở đầu câu.'
          } else if (result.reason === 'however_after_fronted_adjunct') {
            feedback.textContent = 'Chưa đúng: However phải mở đầu câu để tương phản cả lập trường với phần trước; đưa mệnh đề because/although lên trước However sẽ làm However kẹt giữa mệnh đề phụ và mệnh đề chính. Hãy giữ However ở đầu câu, mệnh đề lý do ở cuối như câu gốc.'
          } else if (result.reason === 'context_pp_misattach') {
            feedback.textContent = 'Chưa đúng: cụm bối cảnh ở đầu câu (in some cities…) đối chiếu với mệnh đề while ở phía sau; đưa cụm bối cảnh xuống cuối sẽ làm nó dính vào mệnh đề while và phá cặp tương phản. Hãy giữ cụm bối cảnh ở đầu câu.'
          } else if (result.reason === 'dangling_participle') {
            feedback.textContent = 'Chưa đúng: cụm phân từ V-ing ở cuối câu gốc bổ nghĩa cho mệnh đề chính; đưa mệnh đề chính xuống cuối sẽ để cụm phân từ mở đầu câu không có chủ ngữ kiểm soát (dangling participle). Hãy giữ mệnh đề chính trước cụm phân từ như câu gốc.'
          } else if (result.reason === 'movable_position') {
            feedback.textContent = 'Chưa đúng: mảnh đổi vị trí được (từ nối/mệnh đề phụ) đứng ở đầu câu, cuối câu, hoặc từ nối diễn ngôn đứng ngay sau chủ ngữ; hai mệnh đề phụ có thể cùng ở đầu hoặc cùng ở cuối, nhưng không kẹt giữa mệnh đề chính.'
          } else if (result.violated) {
            const [a, b] = result.violated.map(chunkById)
            feedback.textContent = `Chưa đúng: mảnh “${displayText(a.text)}” phải đứng trước mảnh “${displayText(b.text)}”. Các mảnh cố định giữ nguyên thứ tự tương đối; mảnh đổi vị trí được chỉ chuyển giữa đầu câu và cuối câu.`
          } else {
            feedback.textContent = 'Chưa đúng thứ tự ràng buộc. Hãy xét chủ ngữ, động từ chính và mệnh đề phụ thuộc.'
          }
        }
        saveFeedback()
    })
    checkBtn.dataset.focusKey = `${entry.key}|assembly:${partIndex}:check`
    const resetBtn = btn('Làm lại', () => {
      attempt++; chosen = []
      feedback.className = 'vi'; feedback.textContent = ''
      saved.feedbackText = ''
      renderPieces()
    })
    resetBtn.dataset.focusKey = `${entry.key}|assembly:${partIndex}:reset`
    const actions = box('row-actions')
    actions.append(checkBtn, resetBtn)
    renderPieces()
    if (saved.feedbackText) {
      feedback.className = saved.feedbackClass || 'vi'
      feedback.textContent = saved.feedbackText
    }
    wrap.append(chosenBox, tray, actions, feedback)
    // Cloze được thử xong thì vẽ lại để bỏ che đáp án trong bài ghép câu.
    wrap._refreshPieces = renderPieces
    return wrap
  }

  function drawStructure() {
    const rows = entries.filter(e => e.section === section)
    sheet.append(coverageLine(rows))
    for (const entry of rows) {
      const { fn, modifiers, needsReview } = entry.classification
      const card = tile(
        `${entry.record.mark || ''} · ${entry.classification.displayTitle || entry.record.title || ''} — ${FUNCTION_LABELS[fn] || fn}`
          + (modifiers.length ? ` (${modifiers.map(m => MODIFIER_LABELS[m] || m).join(', ')})` : ''),
        entry.overlay ? '' : 'missing',
        entry.overlay ? 'TRONG CÂU' : missingLayerLabel())
      // Cloze span không còn khớp câu mẫu thì bài điền không hiển thị
      // được (clozeExercise báo lệch): không dùng nó để che đáp án hay
      // khoá câu minh họa, nếu không học viên kẹt vĩnh viễn — không có
      // lần thử cloze nào để mở khoá. Ghép câu thử xong vẫn mở được.
      const rawClozeData = entry.overlay?.cloze || null
      const clozeData = rawClozeData
        && spanIsSafe(entry.record.en, rawClozeData.span)
        && !/[.!?]$/.test(rawClozeData.span?.text || '')
        ? rawClozeData : null
      // Đáp án cloze bị che trong ý/khung/chip/ghi chú trước lần thử
      // đầu tiên; giữ bản gốc để bỏ che ngay sau lần thử đó (đúng hay
      // sai, cùng logic bỏ che của bài ghép câu), không che vĩnh viễn.
      const entrySaved = stateFor(`${entry.key}|entry`)
      let clozeAttempted = !!entrySaved.clozeAttempted
      const maskedNodes = []
      const maskable = (node, original, targetOrdinal = false) => {
        if (clozeData && !clozeAttempted) {
          node.textContent = maskClozeAnswers(original, clozeData,
            { en: entry.record.en, targetOrdinal })
          maskedNodes.push([node, original])
        }
        return node
      }
      for (const part of ideaVi(entry.record)) {
        card.append(maskable(part, part.textContent))
      }
      if (fn === 'unknown') card.append(box('warn', overlayFailed
        ? 'Chưa tải được phân tích nên chức năng câu chưa hiển thị; bấm “Thử tải lại phân tích” ở đầu tab.'
        : overlayPending
          ? 'Đang tải phân tích chức năng câu…'
          : 'Chưa phân loại chức năng câu này.'))
      else if (needsReview && !entry.overlay && REVIEW_TITLES.has(String(entry.record.title || '').trim())) {
        card.append(box('coverage', 'Nhãn chức năng suy từ tiêu đề câu; hãy đối chiếu với nội dung câu mẫu.'))
      }
      const frame = entry.overlay?.frame
        ? normalizeFrame(entry.overlay.frame, entry.record.en) : null
      if (frame?.pattern) {
        card.append(box('tag', frame.kind === 'outline'
            ? 'Dàn ý của câu này (một khối nội dung)'
            : 'Khung cấu trúc của chính câu này'),
          maskable(enBox(numberedFramePattern(frame), 'hint'),
            numberedFramePattern(frame), true))
        // Placeholder nội dung không có chip loại cụm (không gán cụm
        // danh từ mặc định); chỉ slot có loại ngữ pháp thật mới hiện.
        // Chip trùng nhau được đánh số theo thứ tự ô (slotChipTexts)
        // khớp số ô trong pattern hiển thị ở trên.
        for (const chipText of slotChipTexts(frame)) {
          if (!chipText) continue
          card.append(maskable(make('span', 'slot-chip', chipText), chipText))
        }
        if (frame.noteVi) {
          card.append(maskable(box('vi', frame.noteVi), frame.noteVi))
        }
      } else if (entry.overlay) {
        card.append(box('vi', 'Chưa có khung cấu trúc cho câu này.'))
      }
      // Đáp án/câu minh họa chỉ mở sau lần thử cloze đầu tiên (nếu câu có
      // cloze); ghép câu trước không được làm lộ đáp án cloze. Câu không
      // có cloze thì lần thử ghép câu đầu tiên mở câu minh họa.
      const assemblyRefreshers = []
      const exampleBtn = btn('Xem câu minh họa', () => {
        entrySaved.exampleRevealed = true
        exampleBtn.replaceWith(enBox(entry.record.en))
      })
      exampleBtn.dataset.focusKey = `${entry.key}|example`
      exampleBtn.disabled = !(entrySaved.exampleUnlocked
        || clozeAttempted)
      exampleBtn.title = clozeData
        ? 'Hãy thử điền chỗ trống và bấm Kiểm tra trước khi xem câu minh họa.'
        : 'Hãy thử làm bài tập và bấm Kiểm tra trước khi xem câu minh họa.'
      const onAttempt = source => {
        if (source === 'cloze') {
          if (clozeAttempted) return
          clozeAttempted = true
          entrySaved.clozeAttempted = true
          entrySaved.exampleUnlocked = true
          // Bỏ che đáp án trong ý/khung/chip/ghi chú cùng lúc bài ghép
          // câu bỏ che: lần thử đầu tiên, đúng hay sai.
          for (const [node, original] of maskedNodes) {
            node.textContent = original
          }
          for (const refresh of assemblyRefreshers) refresh()
          exampleBtn.disabled = false
          exampleBtn.textContent = 'Xem câu minh họa'
        } else if (!clozeData) {
          entrySaved.exampleUnlocked = true
          exampleBtn.disabled = false
          exampleBtn.textContent = 'Xem câu minh họa'
        }
      }
      const cloze = clozeExercise(entry, onAttempt)
      if (cloze) card.append(cloze)
      else if (entry.overlay?.clozeReasonVi) {
        // Không hiện lý do generator ghi trong dữ liệu (khẳng định
        // không che được, sai ở nhiều câu): chỉ nói chưa có bài đã
        // kiểm chứng cho câu này.
        card.append(box('coverage', CLOZE_NULL_REASON_VI))
      }
      const allAssemblies = Array.isArray(entry.overlay?.assembly)
        ? entry.overlay.assembly : entry.overlay?.assembly ? [entry.overlay.assembly] : []
      // Mỗi phần assembly render thành một bài ghép riêng cho câu
      // của nó (record hai/ba câu có hai/ba bài), ghép-kiểm từng
      // phần với câu tương ứng thay vì với toàn bộ record.
      const assemblies = assemblySentenceParts(
        entry.overlay?.assembly, entry.record.en)
      assemblies.forEach(({ assembly, en: sentenceEn }, i) => {
        const exercise = assemblyExercise(entry, assembly,
          assemblies.length > 1 ? i : null, onAttempt,
          { cloze: clozeData, attempted: () => clozeAttempted },
          sentenceEn)
        if (exercise) {
          if (exercise._refreshPieces) assemblyRefreshers.push(exercise._refreshPieces)
          card.append(exercise)
        }
      })
      if (allAssemblies.length > assemblies.length) {
        card.append(box('coverage',
          'Bài ghép câu cho câu này chưa khớp trọn câu mẫu nên chưa hiển thị; hãy học theo câu minh họa và khung cấu trúc ở trên.'))
      }
      if (!allAssemblies.length && entry.overlay?.assemblyReasonVi) {
        card.append(box('coverage', `Không có bài ghép câu cho câu này: ${entry.overlay.assemblyReasonVi}`))
      }
      if (clozeData || assemblies.length) {
        if (entrySaved.exampleRevealed) {
          card.append(enBox(entry.record.en))
        } else {
          const actions = box('row-actions')
          actions.append(exampleBtn)
          card.append(actions)
        }
      } else {
        card.append(enBox(entry.record.en))
        if (!entry.overlay) {
          card.append(box('vi', missingText(
            'Đang tải phân tích cấu trúc/bài tập cho câu này…',
            'Chưa có phân tích cấu trúc/bài tập cho câu này; không dùng khung mẫu chung.',
            'Chưa tải được phân tích cấu trúc/bài tập cho câu này; bấm “Thử tải lại phân tích” ở đầu tab.')))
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
      // Chuỗi argumentChain thuộc nhánh chính; khi học viên đang
      // chọn nhánh thay thế ở một/both thân bài, tiêu đề phải nói
      // rõ chuỗi không phải nhánh đang chọn, không để chuỗi nhánh
      // chính đội lốt chuỗi của bài đang hiện.
      const stance = topic.stances?.[stanceId] || null
      const altSelected = ['body1', 'body2'].some(sec => {
        const rows = entries.filter(e => e.section === sec)
        return routeIsAlternative(stance, sec, routeIds[sec], {
          loaded: !!overlay && !overlayPending,
          total: rows.length,
          covered: rows.filter(e => e.overlay).length,
        })
      })
      sheet.append(tile(
        altSelected
          ? 'Chuỗi lập luận của bài mẫu (nhánh chính — không phải nhánh đang chọn)'
          : 'Chuỗi lập luận của bài mẫu',
        '', 'TRONG CÂU',
        altSelected ? box('coverage',
          'Chuỗi dưới đây thuộc nhánh chính. Đoạn đang chọn dùng nhánh thay thế nên chuỗi không khớp từng câu đang hiện ở dưới; hãy đối chiếu quan hệ của từng câu trong nhánh đang chọn.') : null,
        list))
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
        const relation = entry.classification.weighingFallback
            && entry.overlay?.relationToPrev === 'weighing'
          ? entry.classification.weighingFallback.relation
          : entry.overlay?.relationToPrev
        connector.append(box('tag',
          `${prev.record.mark || ''} (${sectionLabels[prev.section] || prev.section}) → ${entry.record.mark || ''} (${sectionLabels[entry.section] || entry.section})`
          + (cross ? ' · nối qua đoạn' : '')))
        connector.append(box('', relation
          ? `Quan hệ: ${RELATION_LABELS[relation] || relation}`
          : entry.overlay?.relationNoteVi
            ? `Quan hệ: ${entry.overlay.relationNoteVi}`
            : overlayPending
              ? 'Quan hệ: đang tải phân tích…'
              : overlayFailed
                ? 'Quan hệ: chưa tải được phân tích (bấm “Thử tải lại phân tích” ở đầu tab)'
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
            overlayPending
              ? `Câu có từ nối “${entry.classification.detectedLinker.text}” (đang tải phân tích quan hệ…).`
              : overlayFailed
                ? `Câu có từ nối “${entry.classification.detectedLinker.text}” (chưa tải được phân tích quan hệ; bấm “Thử tải lại phân tích” ở đầu tab).`
                : `Câu có từ nối “${entry.classification.detectedLinker.text}” (chưa có phân tích quan hệ).`))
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
      const card = tile(`${entry.record.mark || ''} · ${entry.classification.displayTitle || entry.record.title || ''} — ${FUNCTION_LABELS[entry.classification.fn] || ''}`
        + (entry.classification.modifiers?.length
          ? ` (${entry.classification.modifiers.map(m => MODIFIER_LABELS[m] || m).join(', ')})` : ''),
        entry.overlay ? '' : 'missing', entry.overlay ? 'TRONG CÂU' : missingLayerLabel(),
        // Không overlay: tiêu đề/chức năng ở đầu thẻ chỉ suy từ
        // tiêu đề câu trong dữ liệu gốc, chưa có phân tích đã
        // kiểm chứng — ghi caveat ngay trên thẻ, không khẳng định
        // như nhãn đã chốt. Nhãn thiếu phân tích ở trên giữ nguyên.
        entry.overlay ? null : box('coverage', missingText(
          'Đang tải phân tích: tiêu đề/chức năng trên thẻ tạm suy từ tiêu đề câu; hãy đối chiếu với nội dung câu mẫu.',
          'Chưa có phân tích đã kiểm chứng cho câu này: tiêu đề/chức năng trên thẻ suy từ tiêu đề câu; hãy đối chiếu với nội dung câu mẫu.',
          'Chưa tải được phân tích: tiêu đề/chức năng trên thẻ tạm suy từ tiêu đề câu; bấm “Thử tải lại phân tích” ở đầu tab và đối chiếu với nội dung câu mẫu.')),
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

  function draw(preserveReserve = false) {
    if (!preserveReserve && !overlayPending) sheet.style.minHeight = ''
    // Ghi lại focus (theo focusKey, hoặc vị trí trong danh sách phần
    // tử focus được) + vị trí cuộn của root trước khi thay sheet, để
    // nâng cấp overlay/đổi tab không ném focus về đầu trang.
    const focused = doc.activeElement
    const focusables = () => [...root.querySelectorAll(
      'button,select,input,summary,[tabindex]')]
      .filter(el => !el.disabled && el.tabIndex >= 0)
    let focusKey = null, focusIndex = -1, selection = null
    if (focused && focused !== doc.body && root.contains(focused)) {
      focusKey = focused.dataset?.focusKey || null
      focusIndex = focusables().indexOf(focused)
      if (typeof focused.selectionStart === 'number') {
        selection = [focused.selectionStart, focused.selectionEnd]
      }
    }
    const scrollTop = root.scrollTop
    tabButtons.forEach((b, i) => {
      b.setAttribute('aria-selected', String(active === i))
      b.tabIndex = active === i ? 0 : -1
    })
    select.value = section
    const strip = box('strip'), grid = box('grid')
    strip.append(make('strong', '', topic.title || topic.id || 'Language Lab'), select)
    sheet.replaceChildren(strip)
    if (overlayPending) {
      const status = box('coverage',
        'Đang tải phân tích chi tiết… Tạm hiện câu mẫu và cụm từ then chốt; phân tích/bài tập sẽ hiện khi tải xong.')
      status.setAttribute('role', 'status')
      sheet.append(status)
    } else if (overlayFailed) {
      const alert = box('warn',
        'Chưa tải được phân tích chi tiết (kết nối/máy chủ). Đang hiện bản tạm gồm câu mẫu và cụm từ then chốt.')
      alert.setAttribute('role', 'alert')
      const retry = btn('Thử tải lại phân tích', () => startOverlayLoad(true))
      retry.dataset.focusKey = 'overlay-retry'
      const actions = box('row-actions')
      actions.append(retry)
      sheet.append(alert, actions)
    }
    sheet.id = `${instanceId}-panel`
    sheet.setAttribute('role', 'tabpanel')
    sheet.setAttribute('aria-labelledby', `${instanceId}-tab-${active}`)
    if (active === 0) drawParaphrase(grid)
    else if (active === 1) drawVocab(grid)
    else if (active === 2) drawStructure()
    else drawLinking()
    if (!entries.length) {
      sheet.append(box('vi', 'Chốt thêm ý trong Guided Writing để mở ví dụ cho từng đoạn.'))
    }
    if (scrollTop) root.scrollTop = scrollTop
    if (focusKey || focusIndex >= 0) {
      const target = (focusKey
        && root.querySelector(`[data-focus-key="${focusKey}"]`))
        || focusables()[focusIndex] || null
      if (target && doc.activeElement !== target) {
        target.focus({ preventScroll: true })
        if (selection && typeof target.setSelectionRange === 'function') {
          try { target.setSelectionRange(selection[0], selection[1]) } catch { /* input số */ }
        }
      }
    }
  }
  // Vẽ ngay bản suy giảm trung thực (câu mẫu + cụm then chốt) trước
  // khi overlay về; overlay chỉ nâng cấp tại chỗ, không chặn render.
  draw()

  const upgradeOverlay = loaded => {
    // Stale guard: root đã mount đề khác (generation đổi), instance
    // đã bị thay, hoặc sheet đã bị caller gỡ thì không vẽ đè.
    if (rootGenerations.get(root) !== generation) return
    if (root.dataset.t2labInstance !== instanceId) return
    if (sheet.parentNode !== root) return
    // Giữ chiều cao sheet suy giảm qua lần vẽ nâng cấp: nội dung mới
    // ngắn hơn không làm trang co lại, dài hơn thì phần dư nằm dưới
    // vùng đã giữ chỗ một màn hình.
    const reserveHeight = sheet.offsetHeight
    // Overlay truyền trực tiếp thiếu/rỗng bucket: coi như tải hỏng,
    // không nâng cấp thành bản "đã tải" với khẳng định chưa có.
    if (loaded && !isUsableOverlay(loaded)) loaded = null
    overlayPending = false
    root.dataset.overlayPending = 'false'
    root.setAttribute('aria-busy', 'false')
    if (loaded) {
      overlayFailed = false
      perfMark('overlay-upgrade-start')
      overlay = loaded
      entries = buildEntries()
      if (reserveHeight) sheet.style.minHeight = `${reserveHeight}px`
      draw(true)
      perfMark('overlay-upgrade-drawn')
      try { options.onOverlayLoaded?.(loaded) } catch { /* caller tự xử lý */ }
    } else {
      // Tải hỏng/timeout: báo rõ + nút thử lại ở đầu tab (draw dựng
      // banner), không giữ nhãn "chưa có phân tích" như dữ liệu thiếu.
      overlayFailed = true
      if (reserveHeight) sheet.style.minHeight = `${reserveHeight}px`
      draw(true)
    }
  }
  const clearOverlayPending = () => {
    if (rootGenerations.get(root) !== generation) return
    overlayPending = false
    root.dataset.overlayPending = 'false'
    root.setAttribute('aria-busy', 'false')
  }
  function startOverlayLoad(isRetry = false) {
    if (overlay) return
    if (options.overlay === undefined && typeof fetch === 'function') {
      if (isRetry) {
        overlayPending = true
        overlayFailed = false
        root.dataset.overlayPending = 'true'
        root.setAttribute('aria-busy', 'true')
        draw()
      }
      const url = options.overlayUrl
        || new URL('./academic-v2.json', import.meta.url).href
      loadLanguageLabOverlay(url,
        options.overlayTimeoutMs || OVERLAY_TIMEOUT_MS)
        .then(upgradeOverlay)
        .catch(() => upgradeOverlay(null))
    } else if (pendingOverlayPromise || (isRetry
        && options.overlay && typeof options.overlay === 'object')) {
      if (isRetry) {
        overlayPending = true
        overlayFailed = false
        root.dataset.overlayPending = 'true'
        root.setAttribute('aria-busy', 'true')
        pendingOverlayPromise = normalizeOverlayAsync(options.overlay)
          .catch(() => null)
        draw()
      }
      pendingOverlayPromise.then(upgradeOverlay)
        .catch(() => upgradeOverlay(null))
    } else {
      clearOverlayPending()
    }
  }
  startOverlayLoad()
}
