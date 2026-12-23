// Round 8 (JS + academic audit): formula however/but order + chip labels,
// cloze to-infinitive hints, fake by+V-ing formulas, vocab de87/de84/
// de39/de20 + 4 condition wrong-phrase, alt idea fragments
// de50/74/150/35, titles de53/de35. Idempotent; no commit by itself.
import fs from 'node:fs'
import { makeFrame } from '../language-lab.js'

const read = f => JSON.parse(fs.readFileSync(f, 'utf8'))
const banks = { 2025: read('2025.json'), 2026: read('2026.json') }
const academic = read('academic-v2.json')
const counts = {}
const bump = k => { counts[k] = (counts[k] || 0) + 1 }

function* bankSlots(year) {
  for (const [id, prompt] of Object.entries(banks[year]))
    for (const [stance, sections] of Object.entries(prompt.stances || {}))
      for (const [section, routes] of Object.entries(sections || {}))
        for (const [route, slots] of Object.entries(routes || {})) {
          // intro/conclusion: section chứa slot trực tiếp, không qua route
          if (slots && typeof slots === 'object' && slots.en) {
            yield { year, id, stance, section, route: 'primary',
              slot: route, s: slots }
            continue
          }
          for (const [slot, s] of Object.entries(slots || {}))
            if (s && typeof s === 'object' && s.en)
              yield { year, id, stance, section, route, slot, s }
        }
}
function* academicSlots() {
  for (const p of academic.prompts)
    for (const [stance, st] of Object.entries(p.stances || {})) {
      for (const s of st.slots || [])
        yield { p, stance, s, tab3: (st.tab3_sentence_structure || [])
          .find(e => e.slot === s.slot) }
    }
}

// ---------- formula fixes (per slot, decided by actual sentence) ----------
const EXACT_FORMULA = new Map([
  // fake by+V-ing: câu không có by+V-ing nào
  ['[phạm vi và lượng từ của đề giữ nguyên] + by + V-ing [cách thức] — cụm then chốt: could solve traffic and housing problems.',
   'Some people argue that [việc chuyển công ty/nhà máy/nhân viên về nông thôn] + could solve [vấn đề giao thông và nhà ở].'],
  ['[luận điểm chính của đoạn] + by + V-ing [cách thức] — cụm then chốt: overall crime rate.',
   'Technology can lower [tỷ lệ tội phạm chung] + when [mệnh đề điều kiện: phát hiện và phòng ngừa đủ rộng].'],
  // however chen giữa: công thức phải đặt however đúng vị trí chen
  ['[lập trường cân bằng] + however [vế đối lập] + when [mệnh đề điều kiện/thời gian] — cụm then chốt: justify unethical conduct.',
   '[chủ thể] cannot, however, [cụm động từ] + when [mệnh đề điều kiện/thời gian].'],
  ['[lập trường cân bằng] + however [vế đối lập] + because [lý do] — cụm then chốt: judge practical competence.',
   'Outside [lĩnh vực], however, [chủ thể] often [cụm động từ] + because [lý do].'],
  ['[lập trường cân bằng] + however [vế đối lập] + because [lý do] — cụm then chốt: lead people to pursue status.',
   '[chủ thể], however, can [cụm động từ] + because [lý do].'],
  ['[tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + however [vế đối lập] + rather than [phương án bị loại trừ] — cụm then chốt: severe.',
   '[tổng hợp hai thân bài]; [chủ thể], however [tính từ nhượng bộ], should be met + rather than [phương án bị loại trừ].'],
  ['[lập trường cân bằng] + however [vế đối lập] + because [lý do] — cụm then chốt: enough to make physical education more important.',
   '[chủ thể], however, is not [tính từ] + because [lý do].'],
  // công thức cũ không khớp câu (de113 2025)
  ['Funding [điều trị] before [chiến dịch], for instance, protects lives that are at risk now.',
   'Treating [điều trị] now, for instance, is more important than [chiến dịch] + because [lý do].'],
])

const EN_FORMULA = new Map([
  ['While I acknowledge that empathy and integrity are necessary, I largely agree that intelligence is the most important leadership quality because it supports strategic judgement and complex problem-solving; it cannot, however, justify unethical conduct.',
   'While [mệnh đề nhượng bộ/đối chiếu], [lập trường + mức độ] + because [lý do]; [chủ thể] cannot, however, [cụm động từ].'],
  ['I largely disagree that economic growth should be stopped, because its environmental damage can be reduced through cleaner production and regulation; however, growth is not the only way to end poverty, since people also need fair access to services and opportunities.',
   '[lập trường + mức độ] + because [lý do]; however, [mệnh đề đối lập] + since [mệnh đề đi kèm].'],
  ['On balance, charitable organisations should help only people in their own country because local responsibility and accountability are strongest there; overseas need, however severe, should be met by organisations in those countries rather than by diverting charitable resources abroad.',
   'On balance, [tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + because [lý do]; [chủ thể], however [tính từ nhượng bộ], should be met + rather than [lựa chọn bị thay thế].'],
  ['While I acknowledge that relationships and personal values also create meaning, I largely agree that work can be the most important pillar for many adults because it combines income, purpose and social contribution; however, lacking a satisfying career does not make a life worthless.',
   'While [mệnh đề nhượng bộ/đối chiếu], [lập trường + mức độ] + because [lý do]; however, [mệnh đề đối lập].'],
  ['Outside regulated fields, however, employers often judge portfolios, experience and results rather than certificates.',
   'Outside [lĩnh vực], however, [chủ thể] often [cụm động từ] + rather than [lựa chọn bị thay thế].'],
  ['Unchecked ambition, however, can lead to ruthless behaviour, exploitation, and harm to others when pursued without moral limits.',
   '[chủ thể], however, can [cụm động từ] + when [mệnh đề thời gian/điều kiện].'],
  ['I largely agree with giving science most teaching funds when comparative needs assessments show that practical-training gaps are the largest barrier to development, after essential non-science teaching is protected. Its importance alone, however, is not enough to justify a majority in every system.',
   '[tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + when [mệnh đề thời gian/điều kiện]. [chủ thể], however, is not [tính từ].'],
  ['On balance, electronic formats are more practical in the digital era because they offer greater accessibility, portability and lower distribution costs. However, printed books still serve important educational and cultural functions.',
   'On balance, [tổng hợp hai thân bài + lập trường giữ nguyên mức độ] + because [lý do]. However, [mệnh đề đối lập].'],
  ['Deterrence, however, depends on detection: a person considering an offence may pay little attention to the length of a prison sentence if they assume they will never be identified.',
   '[chủ thể], however, [cụm động từ]: [mệnh đề giải thích] + if [điều kiện].'],
  ['It is reasonable to argue that vertical cities are more sustainable. However, I believe low-rise layouts offer more spacious and community-oriented living environments.',
   '[lập trường phía đối lập]. However, I believe [mệnh đề quan điểm].'],
  ['Admittedly, some advertising encourages unnecessary purchases. However, I largely disagree because advertising also informs consumers, supports competition and promotes genuinely useful products.',
   'Admittedly, [nhượng bộ]. However, [lập trường + mức độ] + because [lý do].'],
])

function fixFormula(en, structure) {
  if (!structure) return structure
  if (EN_FORMULA.has(en) && /\+ however \[/.test(structure)) { bump('formula-however-en'); return EN_FORMULA.get(en) }
  if (EXACT_FORMULA.has(structure)) { bump('formula-exact'); return EXACT_FORMULA.get(structure) }
  let out = structure
  // However mở đầu câu thứ hai: công thức không được đặt however sau
  // lập trường như thể nó nối vế đối lập vào cuối câu đầu.
  const m = out.match(/^\[lập trường[^\]]*\] \+ however \[vế đối lập\] \+ because (\[[^\]]*\])\.?$/)
  if (m && /\. However, I\b/.test(en) && /\bbecause\b/.test(en)) {
    bump('formula-however-order')
    return `However, [lập trường] + because ${m[1]}.`
  }
  // Nhãn/thứ tự slot phải khớp câu thật: dùng chính pattern mà
  // makeFrame chuẩn hoá (however order, but+NP, while+V-ing,
  // think+quan điểm, because of) làm structure lưu trữ.
  const frame = makeFrame(out, en)
  if (frame.pattern !== out) { bump('formula-frame-label'); out = frame.pattern }
  return out
}

for (const { s } of [...bankSlots(2025), ...bankSlots(2026)]) {
  const next = fixFormula(s.en, s.structure)
  if (next !== s.structure) s.structure = next
}
for (const { s, tab3 } of academicSlots()) {
  const next = fixFormula(s.en, s.structure)
  if (next !== s.structure) s.structure = next
  if (tab3) {
    const nextF = fixFormula(tab3.example_en, tab3.formula)
    if (nextF !== tab3.formula) tab3.formula = nextF
  }
}

// ---------- cloze: to + infinitive hint ----------
for (const p of academic.prompts)
  for (const st of Object.values(p.stances || {}))
    for (const e of st.tab3_sentence_structure || [])
      for (const c of e.cloze ? [e.cloze] : []) {
        const before = e.example_en.slice(0, c.span.start)
        if (!/\bto\s+$/i.test(before)) continue
        if (c.hintVi?.startsWith('Động từ kết hợp với')) {
          c.hintVi = c.hintVi.replace('Động từ kết hợp với',
            'Động từ nguyên mẫu sau “to”, kết hợp với')
          bump('cloze-to-infinitive')
        } else if (c.hintVi?.startsWith('Động từ chính đi với mệnh đề that')) {
          c.hintVi = c.hintVi.replace('Động từ chính đi với mệnh đề that',
            'Động từ nguyên mẫu sau “to”, đi với mệnh đề that')
          bump('cloze-to-infinitive')
        }
        // to giới từ + V-ing / instead of / danh từ: không phải infinitive
      }

// ---------- vocab ----------
const promptOf = (year, id) => academic.prompts
  .find(p => p.year === year && p.id === id)
const vocabOf = (year, id, term) => promptOf(year, id)
  .tab2_vocabulary.find(v => v.term === term)

// de87: đề là working from home, không phải remote work nói chung
{
  const p = promptOf(2025, 'de87')
  const pair = p.topic_pair_correction
  if (pair.term !== 'working from home') {
    Object.assign(pair, {
      term: 'working from home', ipa_br: '/ˈwɜːkɪŋ frəm ˈhəʊm/',
      vi: 'làm việc tại nhà', near_synonym: 'remote work',
      near_synonym_ipa_br: '/rɪˈməʊt wɜːk/',
      relation: 'related_not_substitutable',
      condition: 'Working from home là phạm vi đúng của đề (tại nhà); remote work rộng hơn, gồm cả quán cà phê, không gian làm việc chung và nơi khác ngoài văn phòng.',
      source_url: 'https://dictionary.cambridge.org/dictionary/english/work-from-home',
      near_source_url: 'https://dictionary.cambridge.org/dictionary/english/remote',
    })
    bump('vocab-de87-topic-pair')
  }
  const remote = vocabOf(2025, 'de87', 'remote work')
  const home = vocabOf(2025, 'de87', 'working from home')
  if (remote.usage_kind !== 'expansion') { remote.usage_kind = 'expansion'; bump('vocab-de87-usage') }
  if (home && home.usage_kind !== 'in_sentence') { home.usage_kind = 'in_sentence'; bump('vocab-de87-usage') }
  const balance = vocabOf(2025, 'de87', 'work-life balance')
  if (balance.example_en.startsWith('Remote work')) {
    balance.example_en = 'Working from home can improve work-life balance.'
    balance.example_vi = 'Làm việc tại nhà có thể cải thiện cân bằng công việc-cuộc sống.'
    bump('vocab-de87-example')
  }
  const iso = vocabOf(2025, 'de87', 'isolation')
  if (iso.example_en.includes('remote employees')) {
    iso.example_en = 'Isolation is a risk for new employees working from home.'
    iso.example_vi = 'Cô lập là rủi ro cho nhân viên mới làm việc tại nhà.'
    bump('vocab-de87-example')
  }
}
// de84 duration IPA (+ chuẩn hoá de63 cùng lỗi thiếu schwa cuối)
for (const [year, id, term, ipa] of [
  [2026, 'de84', 'viewing duration', '/ˈvjuːɪŋ djʊˈreɪʃən/'],
  [2025, 'de63', 'comparable duration', '/ˈkɒmpərəbl djʊˈreɪʃən/'],
]) {
  const v = vocabOf(year, id, term)
  if (v && v.ipa_br !== ipa) { v.ipa_br = ipa; bump('vocab-duration-ipa') }
}
// de39 proportionate: ví dụ phải dùng chính từ, không chỉ antonym
{
  const v = vocabOf(2025, 'de39', 'proportionate')
  if (!/\bproportionate\b/.test(v.example_en)) {
    v.example_en = 'A short, affordable test may be proportionate to the risk, whereas a costly universal requirement may not be.'
    v.example_vi = 'Một bài kiểm tra ngắn, chi phí thấp có thể tương xứng với rủi ro, trong khi yêu cầu phổ quát tốn kém thì có thể không.'
    bump('vocab-de39-example')
  }
}
// de20 locally = tại địa phương, không phải trong nước
{
  const v = vocabOf(2026, 'de20', 'supply chains')
  if (v.example_vi.includes('sản xuất trong nước')) {
    v.example_vi = v.example_vi.replace('sản xuất trong nước',
      'sản xuất tại địa phương')
    bump('vocab-de20-locally-vi')
  }
}
// condition wrong phrase ×4: condition cũ giải thích cụm thứ ba
// (near synonym cũ ở lab-topics) thay vì near synonym đang liệt kê.
const CONDITION_FIXES = [
  [2025, 'de5', 'household goods',
   'Goods for the home là diễn giải dài, nhấn mạnh đồ dùng trong nhà; household goods là cụm cố định của đề và bao gồm cả thiết bị, đồ đạc dùng trong hộ gia đình.'],
  [2025, 'de6', 'household waste',
   'Waste from homes là diễn giải dài chỉ nguồn phát sinh; household waste là cụm cố định của đề, dùng cho rác thải sinh hoạt nói chung.'],
  [2025, 'de64', 'charitable aid',
   'Aid from charities chỉ rõ nguồn là tổ chức từ thiện; charitable aid rộng hơn, gồm mọi hỗ trợ mang tính từ thiện dù nguồn có phải tổ chức từ thiện hay không.'],
  [2025, 'de71', 'non-essential flights',
   'Unnecessary flights mang phán xét chủ quan (không cần thiết); non-essential flights trung tính hơn, chỉ chuyến bay không thuộc nhu cầu thiết yếu.'],
]
for (const [year, id, term, condition] of CONDITION_FIXES) {
  const v = vocabOf(year, id, term)
  if (v && v.near_synonym_conditions !== condition) {
    v.near_synonym_conditions = condition; bump('vocab-condition-phrase')
  }
}
{ // typo cùng lớp: "bank BrE" -> "bản BrE"
  const v = vocabOf(2025, 'de109', 'professional carers')
  if (v?.near_synonym_conditions.includes('bank BrE')) {
    v.near_synonym_conditions = v.near_synonym_conditions
      .replace('bank BrE', 'bản BrE')
    bump('vocab-condition-typo')
  }
}

// ---------- alt idea fragments + titles (bank; sync academic primary) ----------
const IDEA_FIXES = new Map([
  ['Hệ quả: Đối với độc giả thị lực kém',
   'Hệ quả: Cỡ chữ điều chỉnh được giúp độc giả thị lực kém đọc độc lập cuốn sách trước đây khó đọc'],
  ['Tổng hợp hai phía: Vì thế, nhà trường có thể dùng bản điện tử có chức năng tìm kiếm để nghiên cứu',
   'Tổng hợp hai phía: Trường học có thể dùng bản điện tử có chức năng tìm kiếm để nghiên cứu, đồng thời giữ sách in cho đọc sâu và bộ sưu tập dài hạn'],
  ['Minh họa: Chẳng hạn, tại một địa điểm linh thiêng',
   'Minh họa: Tại địa điểm linh thiêng, du khách có thể không dùng máy ảnh khi biết chụp ảnh xâm phạm nghi lễ riêng tư'],
  ['Lý do trực tiếp: Chỉ riêng du lịch hàng không đã tạo ra lượng khí thải carbon khổng lồ',
   'Lý do trực tiếp: Du lịch hàng không tạo khí thải carbon lớn và hạ tầng du lịch thường gây hại hệ sinh thái cùng cộng đồng địa phương'],
  ['Minh họa: Người chọn nhà nghỉ do dân địa phương sở hữu vẫn có thể phải đi chuyến bay dài',
   'Minh họa: Người chọn nhà nghỉ địa phương vẫn có thể phải bay dài, lượng nhiên liệu ấy không thể bù bằng tái chế trong chuyến đi'],
  ['Hàng không phát thải lớn, hạ tầng hại hệ sinh thái',
   'Lý do trực tiếp: Hàng không phát thải carbon lớn và hạ tầng du lịch gây hại hệ sinh thái cùng cộng đồng địa phương'],
  ['Không kiểm soát được phát thải đường dài/hạ tầng',
   'Cơ chế: Ngay cả khách cẩn thận cũng không kiểm soát hết phát thải từ vận chuyển đường dài và hạ tầng phục vụ điểm đến'],
  ['Mất kiểm soát qua chuỗi cung ứng xa',
   'Cơ chế: Mất kiểm soát lan qua chuỗi cung ứng khi khách sạn, nhà hàng mua thực phẩm, nhiên liệu, thiết bị từ nhà sản xuất xa'],
  ['Điều trị khẩn cấp và thương tật vĩnh viễn có thể tiêu tốn nguồn lực công đáng kể',
   'Lý do trực tiếp: Cứu hộ, điều trị khẩn cấp và thương tật vĩnh viễn có thể tiêu tốn nguồn lực công đáng kể và đặt đội cứu hộ vào nguy hiểm thêm'],
  ['Thiết bị an toàn và giám sát chuyên nghiệp có thể giảm nguy hiểm',
   'Cơ chế: Đào tạo, cấp phép, thiết bị an toàn và giám sát chuyên nghiệp có thể giảm nguy hiểm mà không cần cấm hẳn hoạt động'],
  ['Kiểm tra định kỳ có thể nhận diện người lái có kiến thức',
   'Luận điểm chính: Kiểm tra định kỳ có thể nhận diện người lái suy giảm kiến thức, thị lực hoặc kỹ năng và làm mới nhận thức về luật giao thông thay đổi'],
  ['Hệ quả: Vì thế, giấy chứng nhận đạt bài kiểm tra có thể chẳng',
   'Hệ quả: Vì thế, giấy chứng nhận đạt bài kiểm tra có thể không chạm tới một nguồn nguy hiểm quan trọng trong lái xe hằng ngày'],
  ['Kiểm tra mọi tài xế mỗi năm tạo chi phí và bất tiện',
   'Lý do trực tiếp: Kiểm tra mọi tài xế mỗi năm tạo chi phí và bất tiện, kể cả với người vẫn lái xe thành thạo'],
  ['Lý do trực tiếp: Mối quan hệ hoặc bản sắc phù hợp',
   'Lý do trực tiếp: Ép tuân thủ bất kể tác hại hoặc sở thích có thể ngăn người trẻ chọn giáo dục, nghề nghiệp, quan hệ hoặc bản sắc phù hợp'],
  ['Truyền thống lợi: chuẩn mực và thuộc về qua thế hệ',
   'Luận điểm chính: Truyền thống có lợi vì truyền chuẩn mực và cảm giác thuộc về qua các thế hệ'],
  ['Nghi lễ/kỳ vọng/quy ước dạy hợp tác, tôn trọng, kiến thức',
   'Cơ chế: Nghi lễ, kỳ vọng và quy ước dạy hợp tác, tôn trọng và kiến thức tích lũy'],
  ['Tự do cá nhân vì truyền thống không hợp giá trị/hoàn cảnh',
   'Luận điểm chính: Tự do cá nhân quan trọng vì truyền thống có thể không hợp giá trị hoặc hoàn cảnh của từng người'],
  ['Lập trường A: nên thường theo truyền thống',
   'Lập trường: Người trẻ thường nên theo truyền thống của xã hội mình'],
])
const TITLE_BY_EN = new Map([
  // 2025 de53
  ['Admittedly, economic growth can create jobs and public revenue that support poverty reduction.', 'Luận điểm chính (nhượng bộ)'],
  ['Critics argue that production growth based on pollution and overexploitation seriously damages ecosystems on which people depend.', 'Luận điểm chính (phía đối lập)'],
  ['Such investment can help poorer households access opportunities that private income alone would not provide.', 'Hệ quả'],
  ['The apparent economic gain is then partly offset by damage to the very communities that development is supposed to help.', 'Hệ quả'],
  ['Repairing destroyed roads and damaged farmland may consume resources that could otherwise support poorer residents.', 'Hệ quả'],
  // 2026 de35
  ['A strong interest can also give a young person a reason to explore several roles in the same field.', 'Hệ quả'],
  ['A short trial can provide evidence about whether someone enjoys the daily work of an occupation.', 'Cơ chế'],
  ['For instance, a pupil attracted to catering might help prepare food on a busy shift and see how much of the work involves coordination and repetition.', 'Minh họa'],
  ['A young person may have the aptitude for a career while facing few paid openings in the area where they can live.', 'Giới hạn/điều kiện'],
])
const NAMED = new Set(['2025:de50', '2025:de35', '2026:de50',
  '2026:de74', '2026:de150', '2026:de35', '2025:de53'])
for (const year of [2025, 2026])
  for (const { id, s } of bankSlots(year)) {
    if (!NAMED.has(`${year}:${id}`)) continue
    if (IDEA_FIXES.has(s.idea)) { s.idea = IDEA_FIXES.get(s.idea); bump('alt-idea') }
    const title = TITLE_BY_EN.get(s.en)
    if (title && s.title !== title) {
      const old = s.title
      s.title = title
      if (s.idea?.startsWith(`${old}:`))
        s.idea = `${title}:${s.idea.slice(old.length + 1)}`
      if (s.structure?.startsWith(`[${old}`))
        s.structure = s.structure.replace(`[${old}`, `[${title}`)
      bump('title')
    }
  }
for (const { p, s } of academicSlots()) {
  if (!NAMED.has(`${p.year}:${p.id}`)) continue
  if (IDEA_FIXES.has(s.idea)) { s.idea = IDEA_FIXES.get(s.idea); bump('alt-idea-academic') }
  const title = TITLE_BY_EN.get(s.en)
  if (title && s.title !== title) { s.title = title; bump('title-academic') }
}

// ---------- lab-topics de87 ----------
{
  const file = 'lab-topics.js'
  let text = fs.readFileSync(file, 'utf8')
  const before = text
  text = text.replace(
    '"2025-de87": ["remote work", "rɪˈməʊt ˈwɜːk", "làm việc từ xa", "working away from the office", "ˈwɜːkɪŋ əˈweɪ frəm ði ˈɒfɪs"]',
    '"2025-de87": ["working from home", "ˈwɜːkɪŋ frəm həʊm", "làm việc tại nhà", "remote work", "rɪˈməʊt ˈwɜːk"]')
  if (text !== before) { fs.writeFileSync(file, text); bump('lab-topics-de87') }
}

fs.writeFileSync('2025.json', JSON.stringify(banks[2025], null, 2) + '\n')
fs.writeFileSync('2026.json', JSON.stringify(banks[2026], null, 2) + '\n')
fs.writeFileSync('academic-v2.json', JSON.stringify(academic, null, 1) + '\n')
console.log(JSON.stringify(counts, null, 1))
