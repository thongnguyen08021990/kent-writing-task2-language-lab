#!/usr/bin/env python3
"""Round-32 integrator sync: overlay (academic-v2.json) from source.

Pipeline: round32_source2025 -> round32_source2026 ->
round32_sync -> round32_overlay -> node check.js ->
node qa/ui-qa.mjs.  Idempotency is proven by rerunning that
pipeline: every script reports zero changes on the second run
and file hashes are stable.  Owner confirmed 2026-12-21.
No commit/push/merge/deploy.

Fixer inputs integrated here: JS discourse medial/scope/
two-fronted/relation/example-general/opener guards 0, alt
orders 2320 checked; source2025 (270 EN intro/degree rewrites,
strict cues 2273 -> 0); source2026 (de51 largely agree/
disagree differentiated, alt+guided strict cues 1155 -> 0;
primary cues were NOT strict-regenerated); overlay (tab2 70
items, attestation 2567/673; tab1 intro1-identical paraphrases
rewritten in 60 prompts; assembly 51 severed-NP parts
rechunked; docs at round-31 counts, coverage 16,320 rows --
final round-32 counts are folded back into round32_overlay).

Pre-sync check state: 13 errors.  slotSourceMismatch 1188 is
the stale overlay this sync resolves (en/vi 218, idea 220,
structure 222, title 1 = de49 mechanism, words 1178);
assemblyRenderMissing 13 and functionMismatch 3 (2025 de10
For-example heads) are the same stale overlay (EN/title moved
under assembly/tab3) and clear when slots/tab3 sync and
EN-changed assemblies re-chunk.  Source-side residuals were
folded back into the owning source scripts, not masked here:
invalidCues 5 (possessive-boundary cues de86 x4 + de71 alt,
expanded to the full NP/VP), truncatedCue 1 + severedCue 9
(primary 2025: de68 "go on" completed to "go on to commit
further crimes" -- real severing; de97 "schooling/school/
remaining in school until 18" x8 are complete, 18 is the
complement, so the check.js severed detector now tokenises
numerals), structureCollapse 29 (frames masking a gerund-noun
training/advertising/viewing, "need", or subject head
people/person: unmasked, another content noun masked; 2025
x22 + possessive-head frames x5, 2026 de46/de51 x12).
reviewFn recount 647 (topic-sentence heads opening
Admittedly 436 / However 185 / Nevertheless 26; +9 from the
source2025 degree-sustaining body heads), cues 25,791
(2025 12,035 + 2026 13,702 + handwriting 54), attestation
2568/672 after sync (4 terms gain exact attestation, 3 lose
it; overlay pre-sync count 2567/673).  Exact pins
updated in check.js to the verified new text/counts (tab2 POS
labels past participle / noun [C] (plural: species), de65
self-esteem = long tu trong distinguished from
self-confidence), not weakened.

Phases:
A. Verified divergence recount: profiles/branches (2025
   289/1442, 2026 339/1380), slot-source mismatches by field
   before sync (1188 first run, 0 rerun), cue total over
   source + handwriting (25,791).
B. Shared sync (round23_sync, as round24-31 wrapped it):
   prompt title/question and slot en/vi/idea/words/structure/
   title/mark from source, tab3 example_en/formula/function
   := en/structure/title, cloze span re-anchored or nulled
   honestly where EN changed, tab4 chains rebuilt from slot
   VI, stance position verbatim quotes updated, Tab2
   usage_kind attestation recomputed word-boundary against
   synced ENs (2568/672).  Tab1/tab2 content and the round32
   overlay assembly re-chunks are preserved.
B2. Stance label/position alignment the source fixers left
   to the integrator: 2026 de51 largely_agree = requirement
   to remain in full-time education until at least 18 incl.
   full-time practical courses, only a very small tightly
   defined exception; largely_disagree = supervised paid
   work + part-time study as a mainstream route of equal
   status, not a small exception; completely_agree =
   required until at least 18.  2026 de127 every stance
   label/position carries full course fees (toan bo hoc
   phi).  Round-31 de72/de93 alignments kept.  The
   overlay-owned 2026 de51 prompt title (round31_overlay
   TITLE_EDITS) is restored after the shared sync reverts it
   to the source title, so the sync output is stable across
   pipeline reruns.  Cloze exercises the shared sync nulled
   because the EN rewrite removed the old span (19 records:
   de48/de64/de69/de86/de93 intro1, de51 largely_disagree
   b2s1/conclusion) are restored on a safe structural element
   of the new EN (whereas/while linker, reporting verb,
   Supervised/combined collocation head) with exact span,
   answers and hint; cloze stays 5,255, none nulled.
C. Assembly exact for EN-changed overlay slots (round27-31
   phase C verbatim): any tab3 assembly whose per-sentence
   join no longer equals the synced example_en is re-chunked
   with the round24 constrained chunker, movable texts
   preserved where they survive, join byte-exact.  A corpus
   scan then asserts every assembly join matches its
   example_en exactly and refreshes the overlay counts block.
D. Post-sync verification, all asserted zero: prompt
   question diffs (prompt title diffs == 1: overlay-owned
   de51), slot-source mismatches, tab3 sync mismatches, tab4
   chains vs rebuilt chains, cloze spans not exact at their
   offsets, attestation mismatches (2568/672), assembly join
   mismatches; de51/de127/de72/de93 label/position exact.

Idempotent: every write is set-to-value; a second run reports
zero divergence in A, zero net change in B/B2 and zero
re-chunks in C.  No commit.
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

counts = collections.Counter()


def load(fn):
    return json.loads((ROOT / fn).read_text(encoding="utf-8"))


def save(fn, data, indent):
    (ROOT / fn).write_text(
        json.dumps(data, ensure_ascii=False, indent=indent) + "\n",
        encoding="utf-8")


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


# ---------------------------------------------------------- phase A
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
# Overlay-owned de51 title (round31_overlay TITLE_EDITS);
# 0 only in the resumable intermediate where a previous sync
# run stopped after the shared sync reverted it (B2 restores).
assert counts["prompt_title_diffs_before_sync_2025"] == 0, dict(counts)
assert counts["prompt_title_diffs_before_sync_2026"] in (0, 1), \
    dict(counts)

slot_mismatch_before = 0
field_mismatch_before = collections.Counter()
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
counts["slot_source_mismatch_before_sync"] = slot_mismatch_before
for field, n in sorted(field_mismatch_before.items()):
    counts[f"slot_{field}_mismatch_before_sync"] = n
assert slot_mismatch_before in (0, 11, 1188), dict(counts)
if slot_mismatch_before == 1188:
    assert field_mismatch_before == {
        "en": 218, "vi": 218, "idea": 220, "structure": 222,
        "title": 1, "words": 1178}, dict(field_mismatch_before)
elif slot_mismatch_before == 11:
    # Resumable intermediate: overlay already synced once, then
    # the integrator intro paraphrases (de12/de37/de64/de81)
    # landed in source2025.
    assert field_mismatch_before == {
        "en": 11, "vi": 11, "idea": 11, "structure": 11,
        "words": 11}, dict(field_mismatch_before)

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
assert counts["cues_2025"] == 12035, dict(counts)
assert counts["cues_2026"] == 13756, dict(counts)  # 13702 + hand 54
assert cue_total == 25791, dict(counts)

counts["overlay_slots_total"] = sum(
    len(st["slots"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_tab3_records_total"] = sum(
    len(st["tab3_sentence_structure"]) for p in acad["prompts"]
    for st in p["stances"].values())
counts["overlay_stance_labels"] = sum(
    1 for p in acad["prompts"] for st in p["stances"].values()
    if st.get("label"))
assert counts["overlay_slots_total"] \
    == counts["overlay_tab3_records_total"], dict(counts)
print("round32_sync phase A:",
      json.dumps(dict(sorted(counts.items())),
                 ensure_ascii=False))

# ---------------------------------------------------------- phase B
runpy.run_path(str(FIX / "round23_sync.py"), run_name="__main__")

# --------------------------------------------------------- phase B2
# Stance label/position alignment + overlay-owned prompt title.
STANCE_ALIGN = {
    (2026, "de72", "integrated"): (
        "Tích hợp: hai nguồn bổ sung cho nhau, không nguồn nào "
        "tốt hơn xét tổng thể",
        "Không nguồn nào tốt hơn xét tổng thể: quan hệ nơi làm "
        "việc và tình bạn ngoài công việc bổ sung cho nhau, vì "
        "đồng nghiệp tạo tiếp xúc hằng ngày và niềm tin xây qua "
        "hợp tác, còn tình bạn bên ngoài tạo sự độc lập và gắn "
        "kết bền vững khi thay đổi việc làm."),
    (2026, "de93", "advantages_outweigh"): (
        "Lợi ích lớn hơn bất lợi xét tổng thể",
        "Đúng là cơ sở dữ liệu lớn tạo rủi ro về quyền riêng "
        "tư, giám sát và an ninh mà cá nhân khó kiểm soát. Tuy "
        "nhiên, lợi ích lớn hơn bất lợi xét tổng thể, vì lưu "
        "trữ số giúp dịch vụ nhanh hơn, dễ xác minh hơn và sửa "
        "sai tốt hơn; truy cập được cấp quyền và hồ sơ chính "
        "xác, cập nhật làm lợi thế đó mạnh thêm."),
    # Round-32 de51 differentiated (source2026 B): largely_agree
    # is a requirement with a token exception, largely_disagree
    # is supervised work as a mainstream equal-status route --
    # the two labels/positions must not collapse into the same
    # compromise with the label flipped.
    (2026, "de51", "largely_agree"): (
        "Phần lớn đồng ý: bắt buộc học toàn thời gian ít nhất "
        "đến 18, ngoại lệ rất nhỏ và xác định chặt chẽ",
        "Tôi phần lớn đồng ý rằng người trẻ phải bắt buộc học "
        "toàn thời gian ít nhất đến 18 tuổi, kể cả các khóa "
        "thực hành toàn thời gian; chỉ một ngoại lệ rất nhỏ, "
        "được xác định chặt chẽ mới cho phép thiếu niên làm "
        "việc có giám sát kết hợp học bán thời gian."),
    (2026, "de51", "largely_disagree"): (
        "Phần lớn không đồng ý: làm việc có giám sát kết hợp "
        "học bán thời gian là lộ trình phổ biến, ngang bằng",
        "Tôi phần lớn không đồng ý rằng mọi người trẻ phải bắt "
        "buộc học toàn thời gian ít nhất đến 18 tuổi, vì làm "
        "việc có trả lương, có giám sát kết hợp học bán thời "
        "gian nên là một lộ trình phổ biến có vị thế ngang "
        "bằng, không phải một ngoại lệ nhỏ."),
    (2026, "de51", "completely_agree"): (
        "Hoàn toàn đồng ý: bắt buộc mọi người học toàn thời "
        "gian ít nhất đến 18",
        "Tôi hoàn toàn đồng ý rằng người trẻ phải bắt buộc học "
        "toàn thời gian ít nhất đến 18 tuổi, vì thời gian học "
        "thêm có thể giúp họ hoàn thành bằng cấp hữu ích và "
        "tránh quyết định bị áp lực tài chính sớm ép buộc."),
    # Round-32 de127: every stance label/position carries full
    # course fees (toàn bộ học phí), matching intro2/conclusion.
    (2026, "de127", "largely_agree"): (
        "Đồng ý phần lớn: chính phủ trả toàn bộ học phí",
        "Mặc dù trả toàn bộ học phí cho mọi sinh viên đòi hỏi "
        "ngân sách công lớn, tôi phần lớn đồng ý chính phủ nên "
        "trả toàn bộ học phí vì khả năng học tập không nên phụ "
        "thuộc vào thu nhập gia đình."),
    (2026, "de127", "largely_disagree"): (
        "Không đồng ý phần lớn: không trả toàn bộ học phí cho "
        "mọi sinh viên",
        "Dù thừa nhận miễn học phí có thể tăng cơ hội tiếp "
        "cận, tôi phần lớn phản đối việc trả toàn bộ học phí "
        "cho mọi sinh viên vì chi phí công lớn và nhu cầu hỗ "
        "trợ khác nhau giữa các hộ."),
    (2026, "de127", "completely_agree"): (
        "Đồng ý hoàn toàn: chính phủ trả toàn bộ học phí",
        "Tôi hoàn toàn đồng ý rằng chính phủ nên chi trả toàn "
        "bộ học phí đại học. Giáo dục đại học miễn học phí mở "
        "rộng cơ hội bình đẳng và có thể giúp các trường đào "
        "tạo nhân lực cho những công việc và dịch vụ công cần "
        "kỹ năng của họ."),
    (2026, "de127", "completely_disagree"): (
        "Không đồng ý hoàn toàn: không tự động trả toàn bộ học "
        "phí cho mọi sinh viên",
        "Tôi hoàn toàn không đồng ý với việc tự động trả toàn "
        "bộ học phí cho mọi sinh viên: trả tiền cho những sinh "
        "viên có thể tự đóng góp là lãng phí ngân sách công "
        "cần cho các dịch vụ thiết yếu khác."),
}
acad = load("academic-v2.json")
prompts = {(p["year"], p["id"]): p for p in acad["prompts"]}
b2 = collections.Counter()
for (year, de, stance_id), (label, position) in \
        STANCE_ALIGN.items():
    stance = prompts[(year, de)]["stances"][stance_id]
    if stance.get("label") != label:
        stance["label"] = label
        b2["stance_label_aligned"] += 1
    else:
        b2["stance_label_already_aligned"] += 1
    if stance.get("position") != position:
        stance["position"] = position
        b2["stance_position_aligned"] += 1
    else:
        b2["stance_position_already_aligned"] += 1
# view_b priority verdict stays distinct from de72 integrated.
assert "tốt hơn" in prompts[(2026, "de72")]["stances"][
    "view_b_stronger"]["label"]
# Overlay-owned title the shared sync reverts to source.
if prompts[(2026, "de51")]["title"] != \
        "Full-Time Education Until 18":
    prompts[(2026, "de51")]["title"] = \
        "Full-Time Education Until 18"
    b2["overlay_title_restored_de51"] += 1
# Cloze restoration: the shared sync nulled 19 cloze records
# whose old span the round-32 EN rewrite removed.  Each new EN
# has a safe structural element, so restore the exercise on it
# (exact span/answers/hint) instead of losing it.  Keyed by
# (year, de, slot, exact example EN); applied only where the
# synced cloze is null or already equals the restored value.
CLOZE_RESTORE = {
    (2025, "de48", "intro1",
     "Health and diet are seen by some as individual "
     "responsibilities, whereas others expect governments to "
     "ensure access to healthy food and lifestyles."):
    ("whereas", "linker", ["whereas", "while"],
     "Từ nối tương phản giữa hai quan điểm trong câu mẫu."),
    (2025, "de69", "intro1",
     "Parents, some argue, should face punishment for their "
     "children's offences because children's behaviour is "
     "their responsibility."):
    ("argue", "verb_pattern", ["argue", "contend", "maintain"],
     "Động từ báo cáo quan điểm chen giữa câu, chủ ngữ là "
     "“some” ngay trước chỗ trống."),
    (2025, "de86", "intro1",
     "Governments, some believe, ought to meet university "
     "students' tuition charges in full."):
    ("believe", "verb_pattern", ["believe", "argue", "think"],
     "Động từ báo cáo quan điểm chen giữa câu, chủ ngữ là "
     "“some” ngay trước chỗ trống."),
    (2025, "de93", "intro1",
     "Some people think the money spent on developing "
     "technology for space exploration is not justified "
     "because there are more beneficial ways to spend this "
     "money."):
    ("think", "verb_pattern", ["think", "believe"],
     "Động từ báo cáo quan điểm của “some people” trong câu "
     "mẫu."),
    (2026, "de51", "b2s1",
     "Supervised paid employment combined with part-time "
     "study should be a mainstream route of equal status for "
     "16- and 17-year-olds, not merely an exception for a few "
     "who struggle at school."):
    ("Supervised", "collocation_head", ["Supervised"],
     "Tính từ đứng trước “paid employment” trong cụm danh từ "
     "của câu mẫu."),
    (2026, "de51", "conclusion",
     "Full-time education until at least 18 benefits many "
     "teenagers, but supervised paid work combined with "
     "part-time study should be a mainstream route of equal "
     "status for suitable 16- and 17-year-olds, not a small "
     "exception to a universal requirement. I largely "
     "disagree that every young person should be required to "
     "remain in full-time education until at least 18."):
    ("combined", "collocation_head", ["combined"],
     "Phân từ quá khứ kết hợp với “part-time study” trong "
     "câu mẫu."),
    # Integrator intro paraphrase de64: while -> whereas.
    (2025, "de64", "intro1",
     "Charities should help only people in their own "
     "country, some think, whereas others believe aid should "
     "go to anyone in great need, wherever they live."):
    ("whereas", "linker", ["whereas", "while"],
     "Từ nối tương phản giữa hai quan điểm trong câu mẫu."),
}
cloze_restored = cloze_already = 0
for (year, de, slot_id, en), (text, target, answers, hint) in \
        CLOZE_RESTORE.items():
    start = en.index(text)
    want = {"span": {"start": start, "end": start + len(text),
                     "text": text},
            "target": target, "answers": answers,
            "hintVi": hint}
    matched = 0
    for stance in prompts[(year, de)]["stances"].values():
        for t in stance["tab3_sentence_structure"]:
            if t["slot"] == slot_id and t["example_en"] == en:
                matched += 1
                if t.get("cloze") == want:
                    cloze_already += 1
                else:
                    assert t.get("cloze") is None, \
                        (year, de, slot_id, t.get("cloze"))
                    t["cloze"] = want
                    t.pop("clozeReasonVi", None)
                    cloze_restored += 1
    assert matched, (year, de, slot_id)
b2["cloze_restored"] = cloze_restored
b2["cloze_already_restored"] = cloze_already
assert cloze_restored + cloze_already == 19, dict(b2)
# Cloze hint quoting a phrase the EN rewrite changed (de9
# intro1 "all their own" -> "all its own food"); the shared
# sync's stale-quote removal only strips "di voi" phrasing.
for stance in prompts[(2025, "de9")]["stances"].values():
    for t in stance["tab3_sentence_structure"]:
        if t["slot"] == "intro1" and t.get("cloze") and \
                "all their own" in t["cloze"].get("hintVi", ""):
            t["cloze"]["hintVi"] = (
                "Động từ kết hợp với “all its own food” trong "
                "câu mẫu.")
            b2["cloze_hint_quote_fixed"] += 1
save("academic-v2.json", acad, indent=1)
print("round32_sync phase B2:",
      json.dumps(dict(sorted(b2.items())), ensure_ascii=False))

# ---------------------------------------------------------- phase C
# Exact hand re-chunks where the generic chunker severs a
# constituent.  Keyed by exact example EN; join exact.
EXACT_RECHUNK = {
    # outside|work severed by the generic chunker.
    "Overall, neither workplace friendships nor a social life "
    "outside work is better overall; the best approach "
    "combines both, because collegial relationships enrich "
    "working life through daily contact, while outside ties "
    "remain resilient when jobs, teams or workplace "
    "hierarchies change.":
    [[("Overall,", "linker"),
      ("neither workplace friendships nor a social life "
       "outside work", "subject_np"),
      ("is better overall;", "verb_phrase"),
      ("the best approach combines both, because collegial "
       "relationships enrich working life through daily "
       "contact,", "main_clause"),
      ("while outside ties remain resilient when jobs, teams "
       "or workplace hierarchies change.",
       "subordinate_clause")]],
    # reduced|or-replaced coordination severed.
    "In conclusion, I largely agree that policy should "
    "discourage non-essential flights instead of imposing "
    "restrictions on car use, since discretionary flying can "
    "be reduced or replaced far more readily than essential "
    "daily travel.":
    [[("In conclusion,", "linker"),
      ("I", "subject_np"),
      ("largely agree", "verb_phrase"),
      ("that policy should discourage non-essential flights "
       "instead of imposing restrictions on car use,",
       "that_clause"),
      ("since discretionary flying can be reduced or replaced "
       "far more readily than essential daily travel.",
       "subordinate_clause")]],
    "I completely agree with prioritising reductions in "
    "non-essential flights rather than imposing restrictions "
    "on car use, because unnecessary long-distance trips can "
    "be reduced or replaced by remote meetings, while "
    "substitutable short-haul routes can also shift demand "
    "to rail.":
    [[("I", "subject_np"),
      ("completely agree with", "verb_phrase"),
      ("prioritising reductions in non-essential flights "
       "rather than imposing restrictions on car use,",
       "complement"),
      ("because unnecessary long-distance trips can be "
       "reduced or replaced by remote meetings,",
       "subordinate_clause"),
      ("while substitutable short-haul routes can also shift "
       "demand to rail.", "subordinate_clause")]],
    # privacy, surveillance|and-security-risks severed; the
    # However movable of sentence 2 must survive at its start.
    "It is true that large databases create privacy, "
    "surveillance and security risks that individuals cannot "
    "easily control. However, I believe the advantages "
    "outweigh the disadvantages overall, because digital "
    "storage makes services faster, easier to verify and "
    "better able to correct errors. Authorised access and "
    "accurate, current records strengthen that advantage.":
    [[("It is true", "main_clause"),
      ("that large databases create privacy, surveillance and "
       "security risks", "that_clause"),
      ("that individuals cannot easily control.",
       "relative_clause")],
     [("However,", "linker"),
      ("I", "subject_np"),
      ("believe", "verb_phrase"),
      ("the advantages outweigh the disadvantages overall,",
       "that_clause"),
      ("because digital storage makes services faster, easier "
       "to verify and better able to correct errors.",
       "subordinate_clause")],
     [("Authorised access and accurate, current records",
       "subject_np"),
      ("strengthen", "verb_phrase"),
      ("that advantage.", "complement")]],
    # Round-32 generic-chunker residuals (score > 0): reporting
    # parentheticals swallowed into a long final chunk, and
    # de61 "Parents, it | is suggested," subject split.
    "Children should not be forced to learn a foreign "
    "language at school, it is argued, since not every pupil "
    "has a natural aptitude for languages.":
    [[("Children", "subject_np"),
      ("should not be forced", "verb_phrase"),
      ("to learn a foreign language at school,", "complement"),
      ("it is argued,", "main_clause"),
      ("since not every pupil has a natural aptitude for "
       "languages.", "subordinate_clause")]],
    "Businesses use different methods to increase their "
    "sales, raising the questions of what those methods are "
    "and which one is the most effective.":
    [[("Businesses", "subject_np"),
      ("use", "verb_phrase"),
      ("different methods to increase their sales,",
       "complement"),
      ("raising the questions of what those methods are",
       "complement"),
      ("and which one is the most effective.", "complement")]],
    "City centres should be made largely car-free in order "
    "to reduce pollution and improve quality of life, it is "
    "argued.":
    [[("City centres", "subject_np"),
      ("should be made", "verb_phrase"),
      ("largely car-free in order to reduce pollution and "
       "improve quality of life,", "complement"),
      ("it is argued.", "main_clause")]],
    "Parents, it is suggested, should attend a parenting "
    "course every year so that family life remains happy for "
    "children.":
    [[("Parents,", "subject_np"),
      ("it is suggested,", "main_clause"),
      ("should attend a parenting course every year",
       "verb_phrase"),
      ("so that family life remains happy for children.",
       "subordinate_clause")]],
}


def rebuild_part(old_part, chunks):
    """New part from [(text, role)]; movable text/variants of the
    old part are preserved when the movable chunk survives at an
    end (round29/30_sync rebuild_part logic)."""
    ids = [f"c{i + 1}" for i in range(len(chunks))]
    old_by_id = {c["id"]: c for c in old_part.get("chunks", [])}
    movable, movable_ids = [], set()
    for group in old_part.get("movable", []):
        old_texts = [old_by_id[i]["text"] for i in group.get("ids", [])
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
                                "toàn để che mà không cắt giữa "
                                "cụm cố định.")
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
                # de93 intro2 gained a sentence: old parts 2,
                # spec parts 3; rebuild the extra part from an
                # empty old part (no movable to preserve).
                old_parts = list(parts) + [{}] * (
                    len(spec) - len(parts))
                assert len(old_parts) == len(spec), \
                    (p["year"], p["id"], stance_id, t["slot"])
                new_parts = [rebuild_part(old, chunks)
                             for old, chunks in zip(old_parts, spec)]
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
                    d_counts["assembly_rechunked_residual_parts"] += 1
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
assert d_counts["exact_rechunk_records_matched"] == 13, \
    dict(d_counts)
d_counts["exact_rechunk_unique_sentences"] = len(EXACT_RECHUNK)
d_counts["assembly_records_total"] = assembly_records
d_counts["assembly_parts_total"] = assembly_parts
d_counts["multi_records_total"] = multi_records
d_counts["multi_parts_total"] = multi_parts
d_counts["cloze_total"] = cloze_total
d_counts["cloze_null"] = cloze_null
d_counts["movable_groups_total"] = movable_groups
assert assembly_records == 8294, dict(d_counts)
assert assembly_parts == 8647, dict(d_counts)
assert multi_records == 343 and multi_parts == 696, dict(d_counts)
for key, value in (("assembly_records", assembly_records),
                   ("assembly_parts", assembly_parts),
                   ("cloze", cloze_total)):
    if acad["counts"].get(key) != value:
        acad["counts"][key] = value
        d_counts[f"counts_{key}_updated"] += 1
if d_counts["assembly_records_rechunked"] \
        or d_counts.get("cloze_span_boundary_reanchored") \
        or d_counts.get("cloze_nulled_span_in_word") \
        or d_counts.get("exact_rechunk_records_changed") \
        or d_counts.get("counts_assembly_records_updated") \
        or d_counts.get("counts_assembly_parts_updated") \
        or d_counts.get("counts_cloze_updated"):
    save("academic-v2.json", acad, indent=1)
print("round32_sync phase C:",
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

for (year, de, stance_id), (label, position) in \
        STANCE_ALIGN.items():
    stance = prompts[(year, de)]["stances"][stance_id]
    if stance.get("label") != label \
            or stance.get("position") != position:
        e["stance_align_mismatch"] += 1
assert (att_in, att_exp) == (2568, 672), (att_in, att_exp)
print("round32_sync phase D:",
      json.dumps(dict(sorted(e.items())), ensure_ascii=False),
      f"attestation={att_in}/{att_exp}")
assert not e, dict(e)
