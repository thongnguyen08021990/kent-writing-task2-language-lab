// Round 13 (check-fail fixer): badFrame=4, fakeByFormula=3,
// howeverOrder=18, fakeBy=1. Data only (2025/2026 source structure +
// academic-v2 slot structure / tab3 formula / slot_patches); no
// language-lab.js/index/docs, no commit. Idempotent: exact edits are
// no-ops once applied and the generic concessive-however rule finds
// nothing on re-run.
//
// Semantics fixed, per actual sentence:
// - because + subject NP decomposition ("because [chủ ngữ của mệnh đề
//   lý do] + who/such as + [động từ chính...]", "because [vấn đề ngày
//   nay] involve [tân ngữ]") taught because as taking a bare NP; the
//   complement is a full clause, so the decomposition now lives
//   inside one clause slot: because [lý do: chủ ngữ + ... + động từ
//   chính], so [hệ quả] where the sentence has a so-result.
// - however well/carefully/hard/much is concessive ("dù ... thế nào"),
//   not contrastive however opening a new clause: formula now reads
//   ", however <adv> [mệnh đề nhượng bộ: ...]" in surface position.
// - medial however ("This supplement, however, does not replace...")
//   sits between subject and verb phrase, not after a stance chunk:
//   [chủ ngữ], however, [cụm động từ phủ định] + that [...].
// - fake by+V-ing (2026/de37 intro2): the sentence has no by-phrase
//   at all; responsibility is assigned with "give sb responsibility
//   for + V-ing", so the frame teaches that pattern instead of a
//   means adjunct that does not exist.
//
// Run: node fix/round13_check_fail.mjs && node check.js
import fs from 'node:fs'

const read = f => JSON.parse(fs.readFileSync(f, 'utf8'))
const banks = { 2025: read('2025.json'), 2026: read('2026.json') }
const academic = read('academic-v2.json')
const counts = {}
const touched = []
const bump = (k, loc) => {
  counts[k] = (counts[k] || 0) + 1
  touched.push(`${k} ${loc}`)
}

// Exact full-structure rewrites (en checked where the same structure
// string could in principle belong to another sentence).
const EXACT = [
  // badFrame: because + subject-NP decomposition -> clause slot
  ['because [chủ ngữ của mệnh đề lý do] + who [mệnh đề quan hệ bổ nghĩa] + [động từ chính + phần còn lại của mệnh đề lý do]',
   'because [lý do: chủ ngữ + mệnh đề quan hệ who + động từ chính]',
   'badFrame-because-who'],
  ['because [chủ ngữ của mệnh đề lý do] + such as [ví dụ cụ thể] + [động từ chính + phần còn lại của mệnh đề lý do]',
   'because [lý do: chủ ngữ + such as + ví dụ cụ thể + động từ chính]',
   'badFrame-because-such-as'],
  ['History has little to tell us about the present because [vấn đề ngày nay] involve [công nghệ/thể chế mới], so past patterns cannot explain them reliably.',
   'History has little to tell us about the present because [lý do: chủ ngữ + often involve + công nghệ/thể chế mới], so [hệ quả].',
   'badFrame-because-np-involve'],
  // howeverOrder: medial however between subject and verb phrase
  ['[giới hạn hoặc điều kiện của luận điểm] + however [mệnh đề đối lập] — cụm then chốt: does not replace.',
   '[chủ ngữ], however, [cụm động từ phủ định] + that [mệnh đề quan hệ bổ nghĩa] — cụm then chốt: does not replace.',
   'however-medial-subject'],
  // fakeByFormula + fakeBy: no by-phrase in the sentence at all
  ['Although [mệnh đề nhượng bộ], [lập trường + mức độ] + because [lý do] + by + V-ing [cách thức] — cụm then chốt: make the final decisions.',
   'Although [mệnh đề nhượng bộ], I give [chủ thể chịu trách nhiệm] responsibility for + V-ing [hành động được giao trách nhiệm] + because [lý do] — cụm then chốt: make the final decisions.',
   'fake-by-for-ving'],
]

// Concessive however + adverb/adjective: label by the fronted word.
const CONCESSIVE_LABEL = {
  well: 'mệnh đề nhượng bộ: chủ ngữ + động từ',
  carefully: 'mệnh đề nhượng bộ: chủ ngữ + động từ bị động',
  hard: 'mệnh đề nhượng bộ: chủ ngữ + động từ',
  much: 'mệnh đề nhượng bộ: tân ngữ + chủ ngữ + động từ',
}

function fixStructure(en, structure, loc) {
  if (!structure) return structure
  let out = structure
  for (const [oldText, newText, kind] of EXACT) {
    if (out.includes(oldText)) {
      out = out.split(oldText).join(newText)
      bump(kind, loc)
    }
  }
  // "+ however [mệnh đề đối lập]" where the sentence actually has
  // concessive however + adv/adj: restore the fronted word and the
  // concessive label, in surface (comma) position.
  const conc = String(en || '').match(
    /\bhowever\s+(well|carefully|hard|much)\b/i)
  if (conc && /\+ however \[[^\]]+\]/.test(out)) {
    const adv = conc[1].toLowerCase()
    out = out.replace(/\s*\+ however \[[^\]]+\]/,
      `, however ${adv} [${CONCESSIVE_LABEL[adv]}]`)
    bump(`however-concessive-${adv}`, loc)
  }
  if (/\] , however\b/.test(out)) {
    out = out.replace(/\] , however\b/g, '], however')
    bump('however-comma-spacing', loc)
  }
  return out
}

function* bankRecords(year) {
  for (const [id, prompt] of Object.entries(banks[year]))
    for (const [stance, sections] of Object.entries(prompt.stances || {}))
      for (const [section, routes] of Object.entries(sections || {})) {
        if (!routes || typeof routes !== 'object') continue
        for (const [route, slots] of Object.entries(routes)) {
          if (!slots || typeof slots !== 'object') continue
          if (slots.en) {
            yield { loc: `${year}/${id}/${stance}/${section}/-/${route} BANK`, s: slots }
            continue
          }
          for (const [slot, s] of Object.entries(slots))
            if (s && typeof s === 'object' && s.en)
              yield { loc: `${year}/${id}/${stance}/${section}/${route}/${slot} BANK`, s }
        }
      }
}

for (const year of [2025, 2026])
  for (const { loc, s } of bankRecords(year)) {
    const next = fixStructure(s.en, s.structure, loc)
    if (next !== s.structure) s.structure = next
  }

for (const p of academic.prompts) {
  for (const [stance, st] of Object.entries(p.stances || {})) {
    for (const s of st.slots || []) {
      const loc = `${p.year}/${p.id}/${stance}/${s.section}/${s.route || '-'}/${s.slot} SLOT`
      const next = fixStructure(s.en, s.structure, loc)
      if (next !== s.structure) s.structure = next
    }
    for (const e of st.tab3_sentence_structure || []) {
      const loc = `${p.year}/${p.id}/${stance}/tab3/${e.slot}`
      const next = fixStructure(e.example_en, e.formula, loc)
      if (next !== e.formula) e.formula = next
    }
    for (const patch of st.slot_patches || []) {
      const d = patch.fields || patch
      const loc = `${p.year}/${p.id}/${stance}/stancePatch/${patch.section}/${patch.route || '-'}/${patch.slot}`
      const next = fixStructure(d.en, d.structure, loc)
      if (next !== d.structure) d.structure = next
    }
  }
  for (const patch of p.slot_patches || []) {
    const d = patch.patched || patch.patch || patch.fields || patch
    const loc = `${p.year}/${p.id}/promptPatch`
    if (d.structure) {
      const next = fixStructure(d.en, d.structure, loc)
      if (next !== d.structure) d.structure = next
    }
    if (d.tab3?.formula) {
      const next = fixStructure(d.en, d.tab3.formula, loc)
      if (next !== d.tab3.formula) d.tab3.formula = next
    }
  }
}

fs.writeFileSync('2025.json', JSON.stringify(banks[2025], null, 2) + '\n')
fs.writeFileSync('2026.json', JSON.stringify(banks[2026], null, 2) + '\n')
fs.writeFileSync('academic-v2.json', JSON.stringify(academic, null, 1) + '\n')
console.log(JSON.stringify(counts, null, 1))
for (const line of touched) console.log(line)
