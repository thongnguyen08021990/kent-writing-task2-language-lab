#!/usr/bin/env python3
"""Round-35 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round35_hand2025 -> round35_hand2026 ->
round35_handoverlay -> round35_sync -> (node check.js ->
node qa/ui-qa.mjs).  Base 7d275c5 (round 34 pushed), Owner
confirmed processing, hand-edit order: rules scan candidates
only, final content hand-written per record in the three hand
scripts plus the literal mirror in phase M below.  This sync
is MECHANICAL ONLY apart from that mirror: it generates no
learner content.  It copies source hand edits into the
overlay, re-anchors or honestly nulls cloze spans the EN
edits removed, re-chunks assemblies whose EN changed with
the round-24 constrained chunker (join byte-exact), and
verifies.

Fixer inputs integrated here: hand2025 (862 changes / 410
records), hand2026+handwriting (1362 fields, 21 prompts with
integrated==stronger collapse hand-differentiated),
handoverlay (tab2 111 edits, tab1 3 + analysis 1, de26
formula merge, cloze 115 multi-occurrence retargets + 4
variant edits, 141 assembly rechunk records), JS (D/F
classes, guards, stale cloze learner text removed: data now
0 multi-occurrence).

Phases:
M. Hand-written mirrors (literal set-to-value, no
   generation; 32 fields on the from-base run, 0 on rerun):
   2026 de26 largely_agree intro2 source structure mirrors
   the handoverlay merged-slot formula ("the rich and poor"
   one slot) so the shared sync does not revert it, plus the
   integrator guard fixes (structure-collapse unmasking,
   de112 verbatim structure, de81/de84 integrated verdicts,
   de131 conclusion degree, de30/de37/de61 intro1 paraphrase,
   de61 cue, de77 route label, de37 by-gerund subject).
A. Verified divergence recount after the mirror: profiles/
   branches, slot-source mismatches by field before sync,
   cue total over source + handwriting.
B. Shared sync (round23_sync, as round24-34 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly (span removed by the hand rewrite, no replacement
   exercise generated), tab4 chains rebuilt from slot VI,
   stance position verbatim quotes updated, Tab2 usage_kind
   attestation recomputed word-boundary against synced ENs.
   Overlay-owned Tab1/Tab2 hand edits, cloze retargets/
   variants, the de26 formula and hand assembly rechunks on
   EN-unchanged records are preserved (verified in phase D).
   Integrator overlay literals in B2: 12 cloze spans expanded
   to the full Tab2 term phrase, 4 stale hints rewritten,
   3 Tab2 IPA/example consistency fields.  Round-36 flip-flop
   fix: the round35_handoverlay spec now carries those final
   cloze/IPA/example values itself, so on a from-base pipeline
   run these B2 literals are set-to-value guards (0 changes
   where the handoverlay already set the final value) and
   each script alone re-run on the synced tree is
   zero-hash-change.
B2. The overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, so the output is stable across reruns.
C. Assembly exact for EN-changed overlay slots: any tab3
   assembly whose per-sentence join no longer equals the
   synced example_en is re-chunked with the round-24
   constrained chunker, movable texts preserved where they
   survive, join byte-exact; sentences the generic chunker
   severs carry exact hand re-chunk specs below.  Cloze spans
   exact at their offsets but inside a word are re-anchored
   at a word boundary or nulled honestly.  A corpus scan
   then asserts every assembly join matches its example_en
   exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, cloze answer multi-occurrence in example_en,
   attestation mismatches, assembly join mismatches,
   handoverlay tab1/tab2/cloze/formula/assembly hand edits
   not preserved byte-exact (assembly/cloze specs on records
   whose EN the source hand edits changed are sync-owned
   and counted separately, not asserted against the spec).

Idempotent: every write is set-to-value; a second run reports
zero mirror changes, zero divergence in A, zero net change in
B/B2 and zero re-chunks in C.
"""
import collections
import json
import re
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent
sys.path.insert(0, str(FIX))

import round24_overlay as _r24  # regen_part/movable machinery; no writes
import round23_overlay as _r23  # split_sentences


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


MIRROR_FIELDS_PIN = 32

# ---------------------------------------------------------- phase M
# Hand-written mirror, keyed by exact EN.  The string below
# was written per record; nothing is generated.  2026 de26
# largely_agree intro2: "the rich and poor" is one coordinated
# NP, one slot (handoverlay FORMULA_EDITS); mirror it in the
# source structure so phase B does not revert the formula.
SRC_EDITS = [
 (2026, "de26",
  "Although happiness also depends on health and relationships, I largely agree that reducing the income gap between the rich and poor is the best way to ensure a happier society, because it relieves insecurity and broadens access to the conditions that support well-being.",
  {"structure": "Although [nội dung] also depends on [nội dung] and relationships, I largely agree that reducing the [nội dung] between [nội dung] is the best [nội dung] to ensure a happier [nội dung], because it relieves insecurity and broadens access to the conditions that support well-being."}),
]


# Integrator hand literals from the post-sync check.js guards
# (real errors, fixed per record; nothing generated):
# structure-collapse slots masking -ing/-ed/comparative words
# unmasked (slot moved to a content noun), de112 intro1
# verbatim structure masked, integrated comparison verdicts
# (de81/de84), conclusion degree (de131), verbatim-question
# intro1 paraphrased (de30/de37/de61), severed cue completed
# (de61 conclusion).
SRC_EDITS += [
 (2025, "de28",
  "Increasing numbers of people are spending long periods away from their families for work or other reasons, and both the causes and the effects on individuals and their families deserve examination.",
  {"structure": "Increasing numbers of people are spending [nội dung] away from their families for work or other reasons, and both the causes and the effects on individuals and their families deserve examination."}),
 (2025, "de112",
  "I largely disagree with giving science a larger share of funding as a general rule, although science should still be funded properly for its laboratory and specialist-teacher costs.",
  {"structure": "I largely disagree with giving science a larger share of funding as a general rule, although science should still be funded properly for its [nội dung] and specialist-teacher costs."}),
 (2025, "de112",
  "In conclusion, I largely disagree with giving science a larger share as a general rule: funding should follow actual costs, including laboratories, rather than a permanently larger share, because a balanced curriculum serves national development better.",
  {"structure": "In conclusion, I largely disagree with giving science a larger share as a general rule: funding should follow actual costs, including [nội dung], rather than a permanently larger share, because a balanced curriculum serves national development better."}),
 (2026, "de112",
  "Rather than repairing and reusing broken items, people are increasingly throwing them away and buying replacements.",
  {"structure": "Rather than repairing and reusing broken [nội dung], people are increasingly throwing them away and buying [nội dung]."}),
 (2026, "de8",
  "Neither factor wins for every worker: security matters most when income protects dependants, while satisfaction matters most once essential needs are safely covered.",
  {"structure": "Neither factor wins for every worker: security matters most when income protects [nội dung], while satisfaction matters most once essential needs are safely covered."}),
 (2026, "de8",
  "For workers whose essential needs are covered, job satisfaction can matter most because meaningful work sustains motivation.",
  {"structure": "For workers whose essential needs are covered, job satisfaction can matter most because meaningful work sustains [nội dung]."}),
 (2026, "de8",
  "Although a secure income is valuable, I believe job satisfaction is more important than job security, because meaningful work sustains motivation and well-being over the long term.",
  {"structure": "Although a secure income is valuable, I believe job satisfaction is more important than job [nội dung], because meaningful work sustains motivation and well-being over the [nội dung]."}),
 (2026, "de31",
  "Operational safety requires that the standard itself is not lowered, so some demanding roles may legitimately admit few applicants of either sex.",
  {"structure": "Operational safety requires that the standard itself is not lowered, so some demanding roles may legitimately admit few [nội dung] of either sex."}),
 (2026, "de35",
  "A valued ambition is worth testing, because personal interest can sustain the long-term effort expertise requires.",
  {"structure": "A valued ambition is worth testing, because personal interest can sustain the long-term effort expertise [nội dung]."}),
 (2026, "de37",
  "Although governments should ensure food is safe and honestly labelled, I believe a healthy diet is each individual's own responsibility, because only individuals make the daily choices that shape what they eat.",
  {"structure": "Although governments should ensure food is safe and honestly labelled, I believe a healthy diet is each individual's own [nội dung], because only individuals make the daily choices that shape what they eat."}),
 (2026, "de37",
  "Safety and information are therefore protected while responsibility for the diet itself remains with the individual.",
  {"structure": "Safety and information are therefore protected while responsibility for the diet itself remains with the [nội dung]."}),
 (2026, "de37",
  "Responsibility is genuinely shared: individuals manage their everyday diet, while governments actively make healthy choices affordable, accessible and easy to identify.",
  {"structure": "Responsibility is genuinely shared: individuals manage their everyday diet, while governments actively make healthy choices affordable, accessible and easy to [nội dung]."}),
 (2026, "de45",
  "Provision should split by local need: towns with unmet demand for access, study space and community services merit a physical library, while well-served towns can rely more on digital and shared facilities.",
  {"structure": "Provision should split by local need: towns with unmet demand for access, study space and community services merit a physical [nội dung], while well-served towns can rely more on digital and shared facilities."}),
 (2026, "de45",
  "Where residents already have reliable digital access, online provision can carry a substantial share and reduce the need for a separate building.",
  {"structure": "Where residents already have reliable digital [nội dung], online provision can carry a substantial share and reduce the need for a separate building."}),
 (2026, "de50",
  "The decision should split by residual risk: activities whose danger can be managed should remain a free choice, while those that still endanger others despite safeguards should be banned.",
  {"structure": "The decision should split by residual [nội dung]: activities whose danger can be managed should remain a free choice, while those that still endanger others despite safeguards should be banned."}),
 (2026, "de50",
  "Activities that still impose serious danger on others despite safeguards form the substantial set that should be banned.",
  {"structure": "Activities that still impose serious danger on others despite [nội dung] form the substantial set that should be banned."}),
 (2026, "de62",
  "University costs should be genuinely shared: public funding protects access and the wider benefits, while graduates contribute a substantial part through affordable, income-linked payments.",
  {"structure": "University costs should be genuinely shared: public funding protects access and the wider benefits, while graduates contribute a substantial part through affordable, income-linked [nội dung]."}),
 (2026, "de62",
  "Neither full public funding nor full student payment fits: each side carries a substantial share, so cost does not block capable students and private benefit is still recognised.",
  {"structure": "Neither full public funding nor full student payment [nội dung]: each side carries a substantial share, so cost does not block capable students and private benefit is still recognised."}),
 (2026, "de73",
  "Neither setting leads overall: recycling habits form when school principles and family practice each do a substantial, distinct part of the teaching.",
  {"structure": "Neither setting leads [nội dung]: recycling habits form when school principles and family practice each do a substantial, distinct part of the teaching."}),
 (2026, "de73",
  "Schools should do a substantial part of the teaching by giving children from varied backgrounds common recycling principles.",
  {"structure": "Schools should do a substantial part of the teaching by giving children from varied backgrounds common recycling [nội dung]."}),
 (2026, "de74",
  "The examiner assesses the whole drive, not a brief sample, so deteriorating eyesight, knowledge or practical skill is less likely to be missed.",
  {"structure": "The examiner assesses the whole [nội dung], not a brief sample, so deteriorating eyesight, knowledge or practical skill is less likely to be missed."}),
 (2026, "de125",
  "Older people today have a better life than earlier generations because practical services support independence and modern communication keeps them connected.",
  {"structure": "Older people today have a better [nội dung] than earlier generations because practical services support independence and modern communication keeps them connected."}),
 (2026, "de131",
  "I completely agree that promoting healthy lifestyles should take priority over treatment in public spending, including reallocating money where prevention prevents more illness than the treatment it replaces.",
  {"structure": "I completely agree that promoting healthy lifestyles should take priority over treatment in public spending, including reallocating money where prevention prevents more illness than the treatment it [nội dung]."}),
 (2026, "de132",
  "Growth that damages the environment should be stopped because higher output bought with fossil fuels, extraction and land conversion destroys livelihoods.",
  {"structure": "Growth that damages the environment should be stopped because higher output bought with fossil fuels, extraction and land conversion destroys [nội dung]."}),
 (2026, "de138",
  "I oppose any regular international-news provision because every recurring slot displaces core learning that students need for further study.",
  {"structure": "I oppose any regular international-news [nội dung] because every recurring slot displaces core learning that students need for further study."}),
 (2026, "de138",
  "Embedding therefore does not remove the cost; it only hides which core learning was displaced.",
  {"structure": "Embedding therefore does not remove the [nội dung]; it only hides which core learning was displaced."}),
 (2026, "de138",
  "Regular guided discussion of international news deserves a real share of school time because it builds global awareness and source-checking.",
  {"structure": "Regular guided discussion of international [nội dung] deserves a real share of school time because it builds global awareness and source-checking."}),
 (2026, "de144",
  "Exceptional salaries can reward scarce expertise, but governments should constrain unjustified extremes through binding independent review and progressive taxation rather than a rigid ceiling.",
  {"structure": "Exceptional salaries can reward scarce [nội dung], but governments should constrain unjustified extremes through binding independent review and progressive taxation rather than a rigid ceiling."}),
 (2026, "de144",
  "High pay for exceptional contribution can stand, while binding review and progressive taxation give government a real, continuing check on extremes without a salary ceiling.",
  {"structure": "High pay for exceptional contribution can [nội dung], while binding review and progressive taxation give government a real, continuing check on extremes without a salary ceiling."}),
 (2026, "de144",
  "Very high salaries should be allowed because they help organisations attract and retain people whose decisions create exceptional value.",
  {"structure": "Very high salaries should be allowed because they help organisations attract and retain people whose decisions create exceptional [nội dung]."}),
 (2026, "de146",
  "Although urgent needs on Earth deserve priority in general public spending, I believe searching for life beyond Earth deserves protected funding, because only such missions can produce the relevant scientific evidence.",
  {"structure": "Although urgent needs on Earth deserve priority in general public spending, I believe searching for life beyond Earth deserves protected funding, because only such missions can produce the relevant scientific [nội dung]."}),
 (2026, "de146",
  "Searching for life beyond Earth deserves protected public funding because it addresses fundamental scientific questions no Earth-based project can answer.",
  {"structure": "Searching for life beyond Earth deserves protected public funding because it addresses fundamental scientific questions no Earth-based project can [nội dung]."}),
 (2026, "de151",
  "For less serious offences, alternatives should replace prison as the default: custody adds disruption without addressing why the offence happened.",
  {"structure": "For less serious [nội dung], alternatives should replace prison as the default: custody adds disruption without addressing why the offence happened."}),
 (2026, "de151",
  "For less serious offences where supervision is enough, alternative punishments can address the root causes of offending.",
  {"structure": "For less serious offences where supervision is [nội dung], alternative punishments can address the root causes of offending."}),
 (2026, "de81",
  "The factors split by stage: money and appearance often decide who gets the first opportunity, while hard work and determination decide who can use it, so neither explains success alone.",
  {"en": "Neither factor is more important in general: money and appearance often decide who gets the first opportunity, while hard work and determination decide who can use it.",
   "vi": "Không yếu tố nào quan trọng hơn nói chung: tiền và ngoại hình thường quyết định ai có cơ hội đầu tiên, còn chăm chỉ và quyết tâm quyết định ai dùng được cơ hội đó.",
   "idea": "Tích hợp: không yếu tố nào quan trọng hơn nói chung; tiền/ngoại hình quyết định cơ hội đầu, chăm chỉ quyết định dùng nó",
   "words": ["Neither factor is more important in general", "decide who gets the first opportunity"],
   "structure": "Neither factor is more important in general: money and appearance often decide who gets the first [nội dung], while hard work and determination decide who can use it."}),
 (2026, "de81",
  "Success reflects both stages in substantial measure: the opportunity a person receives and the effort they then sustain.",
  {"en": "Neither stage matters more in general: success reflects both the opportunity a person receives and the effort they then sustain, each in substantial measure.",
   "vi": "Không giai đoạn nào quan trọng hơn nói chung: thành công phản ánh cả cơ hội một người nhận được và nỗ lực họ duy trì sau đó, mỗi bên ở mức đáng kể.",
   "idea": "Khép tích hợp: không giai đoạn nào quan trọng hơn; cơ hội và nỗ lực đều đáng kể",
   "words": ["Neither stage matters more in general", "each in substantial measure"],
   "structure": "Neither stage matters more in general: success reflects both the [nội dung] a person receives and the effort they then sustain, each in substantial measure."}),
 (2026, "de84",
  "Content and duration split the influence: programmes determine which conduct a child learns, while viewing time determines exposure and what sleep or social practice is displaced.",
  {"en": "Neither content nor duration matters more in general: programmes determine which conduct a child learns, while viewing time determines exposure and what sleep or social practice is displaced.",
   "vi": "Cả nội dung lẫn thời lượng đều không quan trọng hơn nói chung: chương trình quyết định trẻ học hành vi nào, còn thời gian xem quyết định mức tiếp xúc và giấc ngủ hay luyện tập xã hội nào bị thay thế.",
   "idea": "Tích hợp: không bên nào quan trọng hơn; nội dung quyết định học gì, thời lượng quyết định tiếp xúc và thứ bị thay thế",
   "words": ["Neither content nor duration matters more in general", "viewing time determines exposure"],
   "structure": "Neither content nor duration matters more in general: programmes determine which conduct a child learns, while viewing time determines [nội dung] and what sleep or social practice is displaced."}),
 (2026, "de84",
  "Neither factor wins in general: content and duration each do a substantial, distinct part, one supplying examples to copy and the other setting exposure and displacement.",
  {"en": "Neither factor matters more in general: content and duration each do a substantial, distinct part, one supplying examples to copy and the other setting exposure and displacement.",
   "vi": "Không yếu tố nào quan trọng hơn nói chung: nội dung và thời lượng mỗi bên làm một phần đáng kể, riêng biệt, một bên cung cấp ví dụ để bắt chước và bên kia định mức tiếp xúc và sự thay thế.",
   "idea": "Khép tích hợp: không yếu tố nào quan trọng hơn, mỗi bên một phần đáng kể riêng biệt",
   "words": ["Neither factor matters more in general", "substantial, distinct part"],
   "structure": "Neither factor matters more in general: content and duration each do a substantial, distinct part, one supplying examples to copy and the other setting [nội dung] and displacement."}),
 (2026, "de131",
  "Prevention should have the first claim on public money: effective programmes deserve priority even when that means shifting funds away from treatment of avoidable illness.",
  {"en": "I completely agree that prevention should have the first claim on public money: effective programmes deserve priority even when that means shifting funds away from treatment of avoidable illness.",
   "vi": "Tôi hoàn toàn đồng ý rằng phòng ngừa nên có quyền ưu tiên đầu tiên với tiền công: chương trình hiệu quả xứng đáng ưu tiên ngay cả khi điều đó nghĩa là chuyển tiền khỏi điều trị bệnh tránh được.",
   "words": ["completely agree that prevention should have the first claim", "shifting funds away from treatment of avoidable illness"],
   "structure": "I completely agree that prevention should have the first [nội dung] on public money: effective programmes deserve priority even when that means shifting funds away from treatment of avoidable [nội dung]."}),
 (2025, "de30",
  "In many countries, girls tend to choose arts subjects while boys often select science subjects.",
  {"en": "In many countries, girls are more likely to choose arts subjects, whereas boys more often opt for science subjects.",
   "vi": "Ở nhiều quốc gia, nữ sinh có khả năng chọn môn nghệ thuật cao hơn, trong khi nam sinh thường chọn môn khoa học hơn.",
   "idea": "Diễn đạt lại đề: ở nhiều nước, nữ sinh dễ chọn nghệ thuật hơn, nam sinh thường chọn khoa học hơn",
   "words": ["girls are more likely to choose arts subjects", "boys more often opt for science subjects"],
   "structure": "In many countries, girls are more likely to choose arts [nội dung], whereas boys more often opt for science subjects."}),
 (2025, "de37",
  "Some people believe that young people who commit serious crimes should be punished in the same way as adults.",
  {"en": "It is sometimes argued that young offenders who commit serious crimes should receive the same punishment as adults.",
   "vi": "Đôi khi có ý kiến cho rằng người trẻ phạm tội nghiêm trọng nên nhận hình phạt giống người trưởng thành.",
   "idea": "Diễn đạt lại đề: có ý kiến người trẻ phạm tội nghiêm trọng nên bị phạt giống người trưởng thành",
   "words": ["young offenders who commit serious crimes", "receive the same punishment as adults"],
   "structure": "It is sometimes argued that young [nội dung] who commit serious crimes should receive the same punishment as adults."}),
 (2025, "de61",
  "Some people believe it is better to be unemployed than to have a job one does not enjoy.",
  {"en": "Some people argue that being unemployed is preferable to doing a job that brings no enjoyment.",
   "vi": "Một số người cho rằng thất nghiệp còn hơn làm một công việc không mang lại niềm vui.",
   "idea": "Diễn đạt lại đề: một số người cho rằng thất nghiệp còn hơn làm việc không vui",
   "words": ["being unemployed is preferable", "a job that brings no enjoyment"],
   "structure": "Some people argue that being unemployed is preferable to doing a [nội dung] that brings no enjoyment."}),
 (2025, "de61",
  "I largely disagree that being unemployed is preferable to having a job one does not enjoy: employment preserves income, routine and opportunities to move on while a better alternative is sought, although job satisfaction still matters.",
  {"words": ["largely disagree", "move on while a better alternative is sought"]}),
 (2026, "de37",
  "The state's limited role can be met by enforcing food safety rules that stop unsafe products reaching shops.",
  {"en": "The state can meet its limited role by enforcing food safety rules that stop unsafe products reaching shops.",
   "vi": "Nhà nước có thể thực hiện vai trò giới hạn của mình bằng cách thực thi quy tắc an toàn thực phẩm ngăn sản phẩm không an toàn tới cửa hàng.",
   "structure": "The state can meet its limited [nội dung] by enforcing food safety rules that stop unsafe products reaching [nội dung]."}),
]

def _records(data, pid):
    out = []

    def walk(o, p):
        if isinstance(o, dict):
            if "en" in o and "words" in o:
                out.append((p, o))
            else:
                for k, v in o.items():
                    walk(v, f"{p}/{k}")
    walk(data[pid], pid)
    return out


m_counts = collections.Counter()
_src = {2025: load("2025.json"), 2026: load("2026.json")}
_dirty = set()
for _year, _de, _en, _fields in SRC_EDITS:
    _matched = 0
    for _path, _r in _records(_src[_year], _de):
        if _r["en"] == _en:
            _matched += 1
            for _f, _v in _fields.items():
                if _r.get(_f) != _v:
                    _r[_f] = _v
                    m_counts["mirror_source_fields_changed"] += 1
                    _dirty.add(_year)
    if not _matched and "en" in _fields:
        # Synced-tree rerun: the hand EN rewrite is already in
        # place; count it matched, change nothing.
        _matched = sum(1 for _path, _r in _records(_src[_year], _de)
                       if _r["en"] == _fields["en"])
    assert _matched >= 1, (_year, _de, _en)
    m_counts["mirror_source_records_matched"] += _matched
_lab = _src[2025]["de77"]["stances"]["largely_agree"] \
    ["route_labels"]["body1"]
_route_label = ("Chính — ưu đãi hạ chi phí giúp nhà phát triển "
                "tư nhân triển khai thêm nhà ở mới")
if _lab.get("primary") != _route_label:
    _lab["primary"] = _route_label
    m_counts["mirror_source_fields_changed"] += 1
    _dirty.add(2025)
for _year in sorted(_dirty):
    save(f"{_year}.json", _src[_year], indent=2)
assert m_counts["mirror_source_fields_changed"] in \
    (0, MIRROR_FIELDS_PIN), dict(m_counts)
print("round35_sync phase M:",
      json.dumps(dict(sorted(m_counts.items())),
                 ensure_ascii=False))

# Frozen recount pins (first sync run from the 7d275c5 base +
# hand scripts; rerun on the synced tree is the 0 entry).
SLOT_MISMATCH_OK = (0, 427)
FIELD_MISMATCH_OK = {"en": 223, "idea": 224,
                     "structure": 297, "vi": 229, "words": 351}
CUES_OK = (12100, 13825, 25925)
ATTESTATION_OK = (2539, 701)
EXACT_MATCHED_OK = 34
ASSEMBLY_RECORDS_OK = 8294

# ---------------------------------------------------------- phase A
counts = collections.Counter()
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}


def source_record(year, de, stance_id, slot):
    if stance_id.startswith("guided-"):
        side = "positive" if stance_id == "guided-positive" \
            else "negative"
        return source["handwriting.json"][side][slot["slot"]]
    sv = source[f"{year}.json"][de]["stances"][stance_id]
    if slot["section"] in ("intro", "conclusion"):
        return sv[slot["section"]][slot["slot"]]
    return sv[slot["section"]][slot["route"]][slot["slot"]]


for year in (2025, 2026):
    bank = source[f"{year}.json"]
    profiles = branches = 0
    for topic in bank.values():
        for stance in topic["stances"].values():
            profiles += 1
            for section in ("body1", "body2"):
                branches += len(stance[section])
    counts[f"profiles_{year}"] = profiles
    counts[f"branches_{year}"] = branches
    counts[f"prompt_title_diffs_before_sync_{year}"] = sum(
        1 for de, topic in bank.items()
        if prompts[(year, de)]["title"] != topic["title"])
assert counts["profiles_2025"] == 289, dict(counts)
assert counts["branches_2025"] == 1442, dict(counts)
assert counts["profiles_2026"] == 339, dict(counts)
assert counts["branches_2026"] == 1380, dict(counts)
# 2026 de51 is the overlay-owned title (1, or 0 only in the
# resumable intermediate where a previous sync run stopped
# after the shared sync reverted it; B2 restores it).
assert counts["prompt_title_diffs_before_sync_2025"] == 0, \
    dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 1), \
    dict(counts)

slot_mismatch_before = 0
field_mismatch_before = collections.Counter()
en_changed_records = []
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            diffs = [f for f in
                     ("en", "vi", "idea", "structure", "title", "mark")
                     if slot.get(f) != rec.get(f)]
            if slot.get("words") != list(rec["words"]):
                diffs.append("words")
            if diffs:
                slot_mismatch_before += 1
                field_mismatch_before.update(diffs)
                if "en" in diffs:
                    en_changed_records.append(
                        (p["year"], p["id"], stance_id, slot["slot"]))
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
for field, n in sorted(field_mismatch_before.items()):
    counts[f"slot_{field}_mismatch_before_sync"] = n
counts["en_changed_records"] = len(en_changed_records)
assert slot_mismatch_before in SLOT_MISMATCH_OK, dict(counts)
if slot_mismatch_before:
    assert field_mismatch_before == FIELD_MISMATCH_OK, \
        dict(field_mismatch_before)

# Cue total over canonical records (source routes + handwriting),
# matching check.js cueStats (handwriting counted under 2026).
cue_total = 0
for year in (2025, 2026):
    year_cues = 0
    for topic in source[f"{year}.json"].values():
        for sv in topic["stances"].values():
            for sec in ("intro", "conclusion"):
                for rec in sv[sec].values():
                    year_cues += len(rec["words"])
            for sec in ("body1", "body2"):
                for slots in sv[sec].values():
                    for rec in slots.values():
                        year_cues += len(rec["words"])
    if year == 2026:
        for side in source["handwriting.json"].values():
            for rec in side.values():
                year_cues += len(rec["words"])
    counts[f"cues_{year}"] = year_cues
    cue_total += year_cues
counts["cues_total"] = cue_total
assert (counts["cues_2025"], counts["cues_2026"],
        cue_total) == CUES_OK, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_stances_total"] = sum(
    len(p["stances"]) for p in acad["prompts"])
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round35_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))
print(f"  en-changed records: {en_changed_records}")

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# --------------------------------------------------------- phase B2
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
b2 = collections.Counter()
# Overlay-owned title the shared sync reverts to source.
if prompts[(2026, "de51")]["title"] != \
        "Full-Time Education Until 18":
    prompts[(2026, "de51")]["title"] = \
        "Full-Time Education Until 18"
    b2["overlay_title_restored_de51"] += 1
# Overlay hand edits must survive the sync untouched (spot
# pins: tab2 discipline/bereavement POS, de26 merged-slot
# formula, de66 tab1 analysis integrated-only line).
tab2 = {(p["year"], p["id"]): p["tab2_vocabulary"]
        for p in acad["prompts"]}
assert any(v["term"] == "discipline" and v["pos"] == "noun [C]"
           for v in tab2[(2025, "de56")])
assert any(v["term"] == "bereavement"
           and v["pos"] == "noun [C/U]"
           for v in tab2[(2026, "de150")])
_de26 = next(t for t in prompts[(2026, "de26")]["stances"]
             ["largely_agree"]["tab3_sentence_structure"]
             if t["slot"] == "intro2")
assert _de26["formula"] == (
    "Although [nội dung] also depends on [nội dung] and "
    "relationships, I largely agree that reducing the "
    "[nội dung] between [nội dung] is the best [nội dung] to "
    "ensure a happier [nội dung], because it relieves "
    "insecurity and broadens access to the conditions that "
    "support well-being.")
assert "Chỉ chia theo ngành/người học là lập trường tích hợp" \
    in prompts[(2025, "de66")]["tab1_paraphrase"]["analysis"][2]
b2["overlay_hand_pins_ok"] = 4

# Integrator overlay hand literals (post-sync check guards):
# cloze spans retargeted inside a Tab2 term phrase expand to
# the full term (same-span, not cutting a fixed phrase);
# stale quoted hints and the de62 predicative hint rewritten;
# Tab2 IPA/example consistency (outweigh, access to education,
# looting fragment example).  Since the round-36 flip-flop
# fix the handoverlay spec carries the same final cloze/IPA/
# example values, so these are guards, not a second truth.
CLOZE_EXPANSIONS = {
 (2025, "de28", "default", "intro2"): (
  "career mobility",
  "Cụm danh từ chỉ khả năng chuyển việc/nơi làm việc vì nghề nghiệp."),
 (2025, "de29", "default", "b2s1"): (
  "harsh penalties",
  "Cụm danh từ chỉ hình phạt khắc nghiệt dành cho người phạm tội."),
 (2025, "de34", "completely_agree",
  "b2g7_n16_de34_completely_agree_body2_rehab_qualification_s5"): (
  "lawful employment",
  "Cụm danh từ chỉ việc làm hợp pháp, đúng luật."),
 (2025, "de40", "view_a_stronger", "conclusion"): (
  "equitable access",
  "Cụm danh từ chỉ khả năng tiếp cận công bằng."),
 (2025, "de53", "largely_disagree", "conclusion"): (
  "sustainable growth",
  "Cụm danh từ chỉ tăng trưởng bền vững, không đánh đổi tương lai."),
 (2025, "de106", "default", "b2s2"): (
  "population ageing",
  "Cụm danh từ chỉ già hoá dân số."),
 (2026, "de27", "completely_agree", "conclusion"): (
  "staff retention",
  "Cụm danh từ chỉ việc giữ chân nhân viên."),
 (2026, "de55", "default", "b2s2"): (
  "ruthless behaviour",
  "Cụm danh từ chỉ hành vi tàn nhẫn, không khoan nhượng."),
 (2026, "de68", "default", "b1s1"): (
  "collection point",
  "Cụm danh từ chỉ điểm thu gom để tái chế."),
 (2026, "de75", "view_b_stronger", "intro2"): (
  "expert feedback",
  "Cụm danh từ chỉ phản hồi của chuyên gia."),
 (2026, "de140", "view_a_stronger", "conclusion"): (
  "public judgement",
  "Cụm danh từ chỉ khả năng phán đoán của công chúng."),
 (2026, "de147", "default", "b1s2"): (
  "reliable information",
  "Cụm danh từ chỉ thông tin đáng tin cậy."),
}
CLOZE_HINT_EDITS = {
 (2026, "de73", "integrated", "b2s1"):
  "Danh từ sau avoiding, chỉ rác thải bị loại bỏ.",
 (2026, "de94", "view_b_stronger", "intro2"):
  "Danh từ chủ ngữ sau Although, chỉ các chuyến thăm bảo tàng.",
 (2026, "de153", "integrated", "intro2"):
  "Động từ sau should, chỉ bảo đảm cung cấp dịch vụ vận chuyển.",
 (2026, "de62", "integrated", "intro2"):
  "Tính từ vị ngữ trong cấu trúc bị động should be genuinely …, nghĩa được chia sẻ.",
}
TAB2_LITERALS = [
 (2025, "de47", "outweigh", {"ipa_br": "/ˌaʊtˈweɪ/"}),
 (2026, "de43", "access to education",
  {"ipa_br": "/ˈækses tə ˌedʒʊˈkeɪʃən/"}),
 (2026, "de106", "looting",
  {"example_en": "Looting has stripped temples of objects "
                 "without consent."}),
]
for (year, pid, stance_id, slot), (term, hint) in \
        CLOZE_EXPANSIONS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    hits = [m.start() for m in re.finditer(
        r"(?<![A-Za-z'’-])" + re.escape(term)
        + r"(?![A-Za-z'’-])", rec["example_en"], re.I)]
    assert len(hits) == 1, (year, pid, slot, term, hits)
    new_cloze = {
        "span": {"start": hits[0], "end": hits[0] + len(term),
                 "text": rec["example_en"][hits[0]:
                                           hits[0] + len(term)]},
        "target": "collocation_head", "answers": [term],
        "hintVi": hint}
    if rec.get("cloze") != new_cloze:
        rec["cloze"] = new_cloze
        b2["cloze_expanded_to_term"] += 1
for (year, pid, stance_id, slot), hint in \
        CLOZE_HINT_EDITS.items():
    rec = next(t for t in prompts[(year, pid)]["stances"]
               [stance_id]["tab3_sentence_structure"]
               if t["slot"] == slot)
    assert rec.get("cloze"), (year, pid, slot)
    if rec["cloze"]["hintVi"] != hint:
        rec["cloze"]["hintVi"] = hint
        b2["cloze_hint_rewritten"] += 1
for year, pid, term, fields in TAB2_LITERALS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    assert len(vs) == 1, (year, pid, term)
    for field, value in fields.items():
        if vs[0].get(field) != value:
            vs[0][field] = value
            b2["tab2_literal_fields"] += 1
save("academic-v2.json", acad, indent=1)
print("round35_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # Round 35: neither/nor subject + colon second clause; the
    # generic chunker returns no valid part for this sentence.
    "Neither growth alone nor stopping growth alone ends "
    "poverty: productive expansion and environmental limits "
    "each carry a substantial part of a workable strategy.":
    [[("Neither growth alone nor stopping growth alone",
       "subject_np"),
      ("ends", "verb_phrase"),
      ("poverty:", "complement"),
      ("productive expansion and environmental limits",
       "subject_np"),
      ("each carry", "verb_phrase"),
      ("a substantial part of a workable strategy.",
       "complement")]],
    # Round 35 generic-chunker severing, hand re-chunked:
    # de9 substantial,|continuing imports NP split; de66
    # On-balance swallowed into subject + and-networks severed;
    # de45 substantial|share, allocated town|by town; de94
    # come, stay|and return; de37 colon clauses swallowed into
    # subject_np; de8/de151 fronted For-PP with finite relative
    # clause swallowed into subject_np.
    "I largely disagree with aiming to produce almost all "
    "food domestically, because combining domestic production "
    "with substantial, continuing imports is far more "
    "sensible, even though domestic production can strengthen "
    "food security.":
    [[("I", "subject_np"),
      ("largely disagree with", "verb_phrase"),
      ("aiming to produce almost all food domestically,",
       "complement"),
      ("because combining domestic production with "
       "substantial, continuing imports is far more sensible,",
       "subordinate_clause"),
      ("even though domestic production can strengthen food "
       "security.", "concession_clause")]],
    "On balance, university remains the best route to success "
    "in general: alternatives can work, and occasionally work "
    "brilliantly, but none matches the combination of "
    "knowledge, credentials and networks a degree provides.":
    [[("On balance,", "linker"),
      ("university", "subject_np"),
      ("remains", "verb_phrase"),
      ("the best route to success in general:", "complement"),
      ("alternatives can work, and occasionally work "
       "brilliantly,", "main_clause"),
      ("but none matches the combination of knowledge, "
       "credentials and networks a degree provides.",
       "main_clause")]],
    "Physical and digital provision each carry a substantial "
    "share, allocated town by town according to the access "
    "residents actually lack.":
    [[("Physical and digital provision", "subject_np"),
      ("each carry", "verb_phrase"),
      ("a substantial share,", "complement"),
      ("allocated town by town according to the access "
       "residents actually lack.", "adverbial")]],
    "Education and enjoyment should share the purpose of a "
    "visit: museums teach through their collections, and "
    "engaging presentation is itself part of what makes "
    "visitors come, stay and return.":
    [[("Education and enjoyment", "subject_np"),
      ("should share", "verb_phrase"),
      ("the purpose of a visit:", "complement"),
      ("museums teach through their collections,",
       "main_clause"),
      ("and engaging presentation is itself part of what "
       "makes visitors come, stay and return.", "main_clause")]],
    "Individual choices and public policy each carry a "
    "substantial share: people decide what they eat, and "
    "governments shape whether the healthy option is "
    "realistically available.":
    [[("Individual choices and public policy", "subject_np"),
      ("each carry", "verb_phrase"),
      ("a substantial share:", "complement"),
      ("people decide what they eat,", "main_clause"),
      ("and governments shape whether the healthy option is "
       "realistically available.", "main_clause")]],
    "For workers whose essential needs are covered, job "
    "satisfaction can matter most because meaningful work "
    "sustains motivation.":
    [[("For workers whose essential needs are covered,",
       "prepositional_phrase"),
      ("job satisfaction", "subject_np"),
      ("can matter most", "verb_phrase"),
      ("because meaningful work sustains motivation.",
       "subordinate_clause")]],
    "For less serious offences where supervision is enough, "
    "alternative punishments can address the root causes of "
    "offending.":
    [[("For less serious offences where supervision is "
       "enough,", "prepositional_phrase"),
      ("alternative punishments", "subject_np"),
      ("can address", "verb_phrase"),
      ("the root causes of offending.", "complement")]],
    # and-can-expand coordination severed into a verb_phrase.
    "I completely disagree that the use by large companies of "
    "sports events to promote their products has a negative "
    "impact on sport, because promotional fees finance sport "
    "and can expand the audience that competitions reach.":
    [[("I", "subject_np"),
      ("completely disagree", "verb_phrase"),
      ("that the use by large companies of sports events to "
       "promote their products has a negative impact on sport,",
       "complement"),
      ("because promotional fees finance sport and can expand "
       "the audience that competitions reach.",
       "subordinate_clause")]],
    # maintain-that swallowed into subject_np.
    "Those who hold the second view maintain that artistic "
    "ability is an innate talent that only some people "
    "possess.":
    [[("Those who hold the second view", "subject_np"),
      ("maintain", "verb_phrase"),
      ("that artistic ability is an innate talent that only "
       "some people possess.", "that_clause")]],
    # In-an-age-when subject severed from its verb.
    "In an age when texts can be kept in electronic form, "
    "some argue that printed books are no longer needed, "
    "whereas others maintain that they still have an "
    "important part to play.":
    [[("In an age when texts can be kept in electronic form,",
       "prepositional_phrase"),
      ("some argue that printed books are no longer needed,",
       "main_clause"),
      ("whereas others maintain that they still have an "
       "important part to play.", "concession_clause")]],
    # some-argue parenthetical swallowed into complement.
    "Because a home is a basic human need, the state should "
    "provide free housing to everyone who cannot afford it, "
    "some argue.":
    [[("Because a home is a basic human need,",
       "subordinate_clause"),
      ("the state", "subject_np"),
      ("should provide", "verb_phrase"),
      ("free housing to everyone who cannot afford it,",
       "complement"),
      ("some argue.", "main_clause")]],
    # influence + what-clause complement severed.
    "While I acknowledge that advertising can make brands "
    "more memorable, I largely agree that finding an "
    "advertisement amusing or annoying does not in itself "
    "influence what people buy.":
    [[("While I acknowledge that advertising can make brands "
       "more memorable,", "concession_clause"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that finding an advertisement amusing or annoying "
       "does not in itself influence what people buy.",
       "that_clause")]],
    # living-away-from-home subject severed before outweigh.
    "On balance, the independence and practical skills "
    "gained by living away from home outweigh the extra "
    "financial and emotional pressure.":
    [[("On balance,", "linker"),
      ("the independence and practical skills gained by "
       "living away from home", "subject_np"),
      ("outweigh", "verb_phrase"),
      ("the extra financial and emotional pressure.",
       "complement")]],
    # because-coordination severed into a verb_phrase.
    "Although private saving can add a top-up for extras, I "
    "believe public provision should carry the main "
    "responsibility for retirement income, because many "
    "people cannot accumulate enough during working life and "
    "should not depend on their own savings for essentials.":
    [[("Although private saving can add a top-up for extras,",
       "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("public provision should carry the main responsibility "
       "for retirement income,", "complement"),
      ("because many people cannot accumulate enough during "
       "working life and should not depend on their own "
       "savings for essentials.", "subordinate_clause")]],
    "Although the state should keep a minimal floor against "
    "poverty in old age, I believe individuals should carry "
    "the main responsibility by saving for their own "
    "retirement, because they know the standard of living "
    "they want and can plan for it during working life.":
    [[("Although the state should keep a minimal floor "
       "against poverty in old age,", "concession_clause"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("individuals should carry the main responsibility by "
       "saving for their own retirement,", "complement"),
      ("because they know the standard of living they want "
       "and can plan for it during working life.",
       "subordinate_clause")]],
    # even-when split across chunks.
    "I largely agree that detailed reporting of crimes "
    "should be limited by a binding general rule: newspapers "
    "and television must withhold victim-identifying details "
    "and unverified allegations by default, even when an "
    "editor believes publication would attract readers, and "
    "may report only non-identifying facts that serve a "
    "clear public interest.":
    [[("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that detailed reporting of crimes should be limited "
       "by a binding general rule:", "that_clause"),
      ("newspapers and television must withhold "
       "victim-identifying details and unverified "
       "allegations by default,", "main_clause"),
      ("even when an editor believes publication would "
       "attract readers,", "subordinate_clause"),
      ("and may report only non-identifying facts that serve "
       "a clear public interest.", "main_clause")]],
    # how-a-crime-was-committed subject severed.
    "Admittedly, graphic details about how a crime was "
    "committed can harm victims or prejudice trials, but "
    "safeguards can govern disclosure without withholding "
    "the detail itself: victims can be anonymised, "
    "unverified claims labelled, and those accused given a "
    "chance to respond.":
    [[("Admittedly,", "linker"),
      ("graphic details about how a crime was committed",
       "subject_np"),
      ("can harm", "verb_phrase"),
      ("victims or prejudice trials,", "complement"),
      ("but safeguards can govern disclosure without "
       "withholding the detail itself:", "main_clause"),
      ("victims can be anonymised, unverified claims "
       "labelled, and those accused given a chance to "
       "respond.", "main_clause")]],
    # Final-integrator hand re-chunks (JS finisher FE-incomplete
    # class): the generic chunker severed the subject NP head
    # into the verb_phrase chunk ("enforces its speed|limits",
    # "learned to repeat|approved opinions", "for a secure|home
    # may", "low-income|family can/removes", "listens to
    # staff|concerns"), so a medial for example/for instance
    # after the subject chunk landed inside the NP.  Hand chunks
    # below close the subject NP before the main verb phrase;
    # medial order is then natural ("a town that ... speed
    # limits consistently, for example, can reduce ...").
    "For example, a manager who listens to staff concerns "
    "before redistributing work may identify difficulties that "
    "numerical analysis alone misses.":
    [[("For example,", "linker"),
      ("a manager who listens to staff concerns before "
       "redistributing work", "subject_np"),
      ("may identify", "verb_phrase"),
      ("difficulties that numerical analysis alone misses.",
       "complement")]],
    "For instance, a student who has only learned to repeat "
    "approved opinions may be unable to judge whether an "
    "automated writing tool has produced reliable work.":
    [[("For instance,", "linker"),
      ("a student who has only learned to repeat approved "
       "opinions", "subject_np"),
      ("may be unable to judge", "verb_phrase"),
      ("whether an automated writing tool has produced "
       "reliable work.", "complement")]],
    "For example, a town that redesigns a dangerous junction "
    "and enforces its speed limits consistently can reduce "
    "serious crashes at that junction without changing the "
    "legal driving age.":
    [[("For example,", "linker"),
      ("a town that redesigns a dangerous junction and "
       "enforces its speed limits consistently", "subject_np"),
      ("can reduce", "verb_phrase"),
      ("serious crashes at that junction", "complement"),
      ("without changing the legal driving age.",
       "adverbial")]],
    "For example, a family leaving emergency accommodation "
    "for a secure home may no longer need to change schools "
    "halfway through a term.":
    [[("For example,", "linker"),
      ("a family leaving emergency accommodation for a "
       "secure home", "subject_np"),
      ("may no longer need", "verb_phrase"),
      ("to change schools halfway through a term.",
       "complement")]],
    "For example, covering the full tuition of a qualified "
    "student from a low-income family can remove a major "
    "obstacle to enrolment without requiring a large loan.":
    [[("For example,", "linker"),
      ("covering the full tuition of a qualified student "
       "from a low-income family", "subject_np"),
      ("can remove", "verb_phrase"),
      ("a major obstacle to enrolment", "complement"),
      ("without requiring a large loan.", "adverbial")]],
    "For example, covering the full tuition of a qualified "
    "student from a low-income family removes the fee "
    "barrier to enrolment, although help with living costs "
    "may still be needed.":
    [[("For example,", "linker"),
      ("covering the full tuition of a qualified student "
       "from a low-income family", "subject_np"),
      ("removes", "verb_phrase"),
      ("the fee barrier to enrolment,", "complement"),
      ("although help with living costs may still be needed.",
       "concession_clause")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of
    the old part are preserved when the movable chunk survives
    at an end (round29-33_sync rebuild_part logic)."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"]
                     for i in group.get("ids", [])
                     if i in old_by_id]
        if len(old_texts) != 1:
            continue
        if old_texts[0] not in [t for t, _ in chunks]:
            continue
        idx = [t for t, _ in chunks].index(old_texts[0])
        if idx not in (0, len(chunks) - 1):
            continue
        new_id = ids[idx]
        movable_ids.add(new_id)
        variants = {new_id: var
                    for var in group.get("variants", {}).values()}
        movable.append({"ids": [new_id], "variants": variants})
    fixed = [x for x in ids if x not in movable_ids]
    precedence = [[a, b] for a, b in zip(fixed, fixed[1:])]
    by_text = collections.defaultdict(list)
    for i, (text, _role) in enumerate(chunks):
        by_text[text.lower().rstrip(".,")].append(ids[i])
    equivalent = [g for g in by_text.values() if len(g) > 1]
    return {
        "chunks": [{"id": ids[i], "role": role, "text": text}
                   for i, (text, role) in enumerate(chunks)],
        "precedence": precedence,
        "movable": movable,
        "equivalent": equivalent,
    }


acad = load("academic-v2.json")
d_counts = collections.Counter()
rechunked = []
exact_matched = set()
for p in acad["prompts"]:
    for stance_id, stance in p["stances"].items():
        for t in stance["tab3_sentence_structure"]:
            # Cloze span exact at its offsets but inside a word:
            # re-anchor at a word boundary or null honestly
            # (round30_sync phase C logic).
            if t.get("cloze"):
                span = t["cloze"].get("span") or {}
                text = span.get("text", "")
                en0 = t["example_en"]
                if text and en0[span.get("start", 0):
                                span.get("end", 0)] == text:
                    before = en0[span["start"] - 1] \
                        if span.get("start", 0) > 0 else ""
                    after = en0[span["end"]] \
                        if span.get("end", 0) < len(en0) else ""
                    if (before.isalpha() and text[:1].isalpha()) \
                            or (after.isalpha()
                                and text[-1:].isalpha()):
                        m = re.search(
                            r"(?<![A-Za-z’'])" + re.escape(text)
                            + r"(?![A-Za-z’'])", en0)
                        if m:
                            span["start"], span["end"] = \
                                m.start(), m.end()
                            d_counts["cloze_span_boundary_"
                                     "reanchored"] += 1
                        else:
                            t["cloze"] = None
                            t["clozeReasonVi"] = (
                                "Câu đã được biên tập lại nên "
                                "không còn yếu tố cấu trúc an "
                                "toàn để che mà không cắt "
                                "giữa cụm cố định.")
                            d_counts["cloze_nulled_span_in_word"] \
                                += 1
            en = t["example_en"]
            sents = _r23.split_sentences(en)
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            d_counts["assembly_records_scanned"] += 1
            d_counts["assembly_parts_scanned"] += len(parts)
            if en in EXACT_RECHUNK:
                exact_matched.add(en)
                spec = EXACT_RECHUNK[en]
                if len(parts) > len(spec) == 1:
                    # EN rewrite merged sentences: one spec part;
                    # movable groups from every old part are
                    # carried over (ids namespaced per part) so
                    # rebuild_part can preserve surviving ones.
                    merged = {"chunks": [], "movable": []}
                    for pi, part in enumerate(parts):
                        for c in part["chunks"]:
                            merged["chunks"].append(
                                {**c, "id": f"p{pi}{c['id']}"})
                        for g in part.get("movable", []):
                            merged["movable"].append({
                                "ids": [f"p{pi}{i}"
                                        for i in g["ids"]],
                                "variants": {
                                    f"p{pi}{k}": v for k, v in
                                    g.get("variants", {}).items()}})
                    old_parts = [merged]
                else:
                    old_parts = list(parts) + [{}] * (
                        len(spec) - len(parts))
                assert len(old_parts) == len(spec), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks
                             in zip(old_parts, spec)]
                assert " ".join(c["text"] for part in new_parts
                                for c in part["chunks"]) == en
                assert all(3 <= len(part["chunks"]) <= 6
                           for part in new_parts)
                d_counts["exact_rechunk_records_matched"] += 1
                if new_parts != parts:
                    d_counts["exact_rechunk_records_changed"] += 1
                    t["assembly"] = new_parts if isinstance(
                        a, list) else new_parts[0]
                    rechunked.append(
                        (p["year"], p["id"], stance_id, t["slot"]))
                continue
            join_ok = len(parts) == len(sents) and all(
                " ".join(c["text"] for c in part["chunks"]) == sent
                for part, sent in zip(parts, sents))
            if join_ok:
                continue
            d_counts["assembly_en_changed_records"] += 1
            mov = [x for part in parts
                   if not _r24.embedded_movable(part)
                   for x in _r24.movable_texts_of(part)]
            new_parts = []
            for sent in sents:
                part = _r24.regen_part(sent, mov)
                assert part is not None, (
                    p["year"], p["id"], stance_id, t["slot"], sent)
                assert " ".join(c["text"] for c in part["chunks"]) \
                    == sent, (p["year"], p["id"], stance_id,
                              t["slot"], sent)
                assert 3 <= len(part["chunks"]) <= 6
                d_counts["assembly_parts_rechunked"] += 1
                if _r24.score(part, sent) > 0:
                    d_counts["assembly_rechunked_residual_parts"] \
                        += 1
                new_parts.append(part)
            for part in new_parts:
                d_counts["movable_embedded_stripped"] += \
                    _r24.strip_embedded_movable(part)
                d_counts["assembly_movable_groups_rechunked"] += \
                    len(part.get("movable") or [])
            t["assembly"] = new_parts if len(new_parts) > 1 \
                else new_parts[0]
            d_counts["assembly_records_rechunked"] += 1
            rechunked.append(
                (p["year"], p["id"], stance_id, t["slot"]))

assembly_records = assembly_parts = 0
cloze_total = cloze_null = movable_groups = 0
multi_records = multi_parts = 0
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            if t.get("cloze"):
                cloze_total += 1
            else:
                cloze_null += 1
            a = t["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            if parts:
                assembly_records += 1
                assembly_parts += len(parts)
            if len(parts) > 1:
                multi_records += 1
                multi_parts += len(parts)
            movable_groups += sum(
                len(part.get("movable") or []) for part in parts)
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != t["example_en"]:
                d_counts["assembly_join_mismatch"] += 1
            for part in parts:
                for c in part["chunks"][:-1]:
                    toks = re.findall(r"[A-Za-z][A-Za-z'-]*",
                                      c["text"])
                    if toks and toks[-1].lower() in (
                            "who", "which", "whose", "whom",
                            "where", "such", "a", "an", "the",
                            "and", "or"):
                        d_counts["assembly_bad_end_after_sync"] += 1
assert d_counts["assembly_join_mismatch"] == 0, dict(d_counts)
assert exact_matched == set(EXACT_RECHUNK), \
    set(EXACT_RECHUNK) - exact_matched
assert d_counts["exact_rechunk_records_matched"] \
    == EXACT_MATCHED_OK, dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == ASSEMBLY_RECORDS_OK, \
    dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round35_sync phase C:",
      json.dumps(dict(sorted(d_counts.items())),
                 ensure_ascii=False))
print(f"  rechunked records: {len(rechunked)} {rechunked}")

# ---------------------------------------------------------- phase D
source = {fn: load(fn)
          for fn in ("2025.json", "2026.json", "handwriting.json")}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
e = collections.Counter()


def word_boundary_contains(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])", text, re.I) \
        is not None


for year in (2025, 2026):
    for de, topic in source[f"{year}.json"].items():
        if prompts[(year, de)]["title"] != topic["title"]:
            e["prompt_title_diffs"] += 1
        if prompts[(year, de)]["question"] != topic["question"]:
            e["prompt_question_diffs"] += 1
# Only the overlay-owned de51 title may differ from source.
assert e.pop("prompt_title_diffs", 0) == 1, dict(e)
assert prompts[(2026, "de51")]["title"] == \
    "Full-Time Education Until 18"

att_in = att_exp = 0
for p in acad["prompts"]:
    slot_texts = [s["en"] for st in p["stances"].values()
                  for s in st["slots"]]
    for v in p["tab2_vocabulary"]:
        want = "in_sentence" if any(
            word_boundary_contains(v["term"], t) for t in slot_texts) \
            else "expansion"
        if v["usage_kind"] != want:
            e["attestation_mismatch"] += 1
        if want == "in_sentence":
            att_in += 1
        else:
            att_exp += 1
    for stance_id, stance in p["stances"].items():
        tab3 = {t["slot"]: t
                for t in stance["tab3_sentence_structure"]}
        for slot in stance["slots"]:
            rec = source_record(p["year"], p["id"], stance_id, slot)
            if any(slot.get(f) != rec.get(f) for f in
                   ("en", "vi", "idea", "structure", "title", "mark")) \
                    or slot.get("words") != list(rec["words"]):
                e["slot_source_mismatch"] += 1
            entry = tab3[slot["slot"]]
            if entry["example_en"] != slot["en"] \
                    or entry["formula"] != slot["structure"] \
                    or entry["function"] != slot["title"]:
                e["tab3_sync_mismatch"] += 1
            cloze = entry.get("cloze")
            if cloze:
                span = cloze.get("span") or {}
                if slot["en"][span.get("start", 0):
                              span.get("end", 0)] != span.get("text"):
                    e["cloze_span_not_exact"] += 1
            a = entry["assembly"]
            parts = a if isinstance(a, list) else [a] if a else []
            joined = " ".join(c["text"] for part in parts
                              for c in part["chunks"])
            if joined != entry["example_en"]:
                e["assembly_join_mismatch"] += 1
        by_section = collections.defaultdict(list)
        for s in stance["slots"]:
            by_section[s["section"]].append(s)
        chains = []
        if by_section.get("intro"):
            chains.append("Mở bài: " + " → ".join(
                s["vi"].rstrip(".") for s in by_section["intro"]) + ".")
        for i, section in enumerate(("body1", "body2"), 1):
            if by_section.get(section):
                chains.append(f"Thân bài {i}: " + " → ".join(
                    s["vi"].rstrip(".")
                    for s in by_section[section]) + ".")
        if by_section.get("conclusion"):
            chains.append("Kết bài: " + " → ".join(
                s["vi"].rstrip(".")
                for s in by_section["conclusion"]) + ".")
        if stance["tab4_argument_chain"] != chains:
            e["tab4_chain_mismatch"] += 1

# Handoverlay hand edits preserved byte-exact: tab1/tab2 field
# values, formula, cloze variants/retargets and assembly
# rechunk parts.  Specs on records whose EN the source hand
# edits changed are sync-owned (phase B/C re-anchored, nulled
# or re-chunked them); those are counted, not asserted.
import round35_handoverlay as _hov  # data tables only; no writes
for year, pid, idx, fields in _hov.TAB1_EDITS:
    para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx - 1]
    for field, value in fields.items():
        if para.get(field) != value:
            e["handoverlay_tab1_not_preserved"] += 1
for year, pid, idx, text in _hov.TAB1_ANALYSIS_EDITS:
    if prompts[(year, pid)]["tab1_paraphrase"]["analysis"][idx - 1] != text:
        e["handoverlay_tab1_not_preserved"] += 1
for year, pid, term, fields in _hov.TAB2_EDITS:
    vs = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
          if v["term"] == term]
    if len(vs) != 1:
        e["handoverlay_tab2_not_preserved"] += 1
        continue
    for field, value in fields.items():
        # TAB2_LITERALS fields are asserted in phase B2; the
        # handoverlay spec carries the same final values.
        if any((year, pid, term) == (y2, p2, t2)
               and field in f2
               for y2, p2, t2, f2 in TAB2_LITERALS):
            continue
        if vs[0].get(field) != value:
            e["handoverlay_tab2_not_preserved"] += 1


def _tab3(year, pid, stance_id, slot):
    return next(t for t in prompts[(year, pid)]["stances"]
                [stance_id]["tab3_sentence_structure"]
                if t["slot"] == slot)


for year, pid, stance_id, slot, formula in _hov.FORMULA_EDITS:
    if _tab3(year, pid, stance_id, slot)["formula"] != formula:
        e["handoverlay_formula_not_preserved"] += 1
for year, pid, stance_id, slot, answers, hint in \
        _hov.CLOZE_VARIANT_EDITS:
    cloze = _tab3(year, pid, stance_id, slot).get("cloze")
    if not cloze or cloze["answers"] != answers \
            or cloze["hintVi"] != hint:
        e["handoverlay_cloze_variant_not_preserved"] += 1
for records, word, target, hint, answers in _hov.CLOZE_RETARGETS:
    for year, pid, stance_id, slot in records:
        rec = _tab3(year, pid, stance_id, slot)
        cloze = rec.get("cloze")
        _key = (year, pid, stance_id, slot)
        if _key in CLOZE_EXPANSIONS:
            _term, _hint = CLOZE_EXPANSIONS[_key]
            if cloze and cloze["answers"] == [_term] \
                    and cloze["hintVi"] == _hint:
                e["handoverlay_cloze_retarget_preserved"] += 1
            else:
                e["handoverlay_cloze_retarget_sync_owned"] += 1
            continue
        if _key in CLOZE_HINT_EDITS:
            hint = CLOZE_HINT_EDITS[_key]
        if cloze and cloze["span"]["text"] == word \
                and cloze["answers"] == answers \
                and cloze["hintVi"] == hint \
                and rec["example_en"][cloze["span"]["start"]:
                                      cloze["span"]["end"]] == word:
            e["handoverlay_cloze_retarget_preserved"] += 1
        else:
            # EN changed under the retarget: phase B re-anchored
            # or honestly nulled it; counted for the report.
            e["handoverlay_cloze_retarget_sync_owned"] += 1
for records, movable, chunk_specs in _hov.ASSEMBLY_SPECS:
    chunks = [{"id": f"c{i + 1}", "role": role, "text": text}
              for i, (role, text) in enumerate(chunk_specs)]
    spec_join = " ".join(c["text"] for c in chunks)
    movable_groups = []
    for midx, initial, final in movable:
        cid = f"c{midx}"
        movable_groups.append({"ids": [cid], "variants": {cid: {
            "initial": initial, "final": final}}})
    fixed = [c["id"] for c in chunks
             if c["id"] not in [g["ids"][0]
                                for g in movable_groups]]
    expected = {
        "chunks": chunks,
        "precedence": [[fixed[i], fixed[i + 1]]
                       for i in range(len(fixed) - 1)],
        "movable": movable_groups,
        "equivalent": [],
    }
    for year, pid, stance_id, slot, part_idx in records:
        rec = _tab3(year, pid, stance_id, slot)
        assembly = rec["assembly"]
        parts = assembly if isinstance(assembly, list) else [assembly]
        if " ".join(c["text"] for c in parts[part_idx]["chunks"]) \
                != spec_join:
            e["handoverlay_assembly_sync_owned"] += 1
            continue
        if parts[part_idx] != expected:
            e["handoverlay_assembly_not_preserved"] += 1
        else:
            e["handoverlay_assembly_preserved"] += 1

# Cloze answer multi-occurrence corpus scan (masked render
# must show exactly one blank; repeat would leak the answer).
for p in acad["prompts"]:
    for stance in p["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            cloze = t.get("cloze")
            if not cloze:
                continue
            hits = set()
            for a in cloze["answers"]:
                for mm in re.finditer(
                        r"(?<![A-Za-z'’-])" + re.escape(a)
                        + r"(?![A-Za-z'’-])",
                        t["example_en"], re.I):
                    hits.add((mm.start(), mm.end()))
            if len(hits) > 1:
                e["cloze_multi_occurrence"] += 1

assert (att_in, att_exp) == ATTESTATION_OK, \
    (att_in, att_exp)
print("round35_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}",
      f"handoverlay_assembly_specs={len(_hov.ASSEMBLY_SPECS)}")
_info = {k: e.pop(k, 0) for k in (
    "handoverlay_cloze_retarget_preserved",
    "handoverlay_cloze_retarget_sync_owned",
    "handoverlay_assembly_preserved",
    "handoverlay_assembly_sync_owned")}
assert not e, dict(e)
