#!/usr/bin/env python3
"""Round-25 data-overlay fixer.

Owns ONLY academic-v2.json.  Idempotent set-to-value edits keyed by
(year, id, stance, slot) / (year, id, term); a second run is a no-op
(counts re-print only).  Safe to rerun after the integrator syncs
slot EN/VI/title from source: targets are found by stance+slot (or,
for the three named sentences, by EN prefix with a title fallback),
never by the old title alone, so an already-retitled record simply
counts as unchanged.

Scope (audit round 25):
- Titles/relations: 2025 de42 evidence -> mechanism (all 3, the only
  evidence slots in 2025); de13 specification -> limitation (3) plus
  a corpus scan of the 27 specification slots in 2025 (12 retitled,
  15 kept as true specification); de73 synthesis/weighing ->
  consequence (2); weighing title on non-weighing 2025 slots
  retitled corpus-wide (29 of 43; 14 kept with explicit weighing
  evidence: outweigh / compensate / more harm than good / greatest
  return / good value for money / opportunity-cost trade-off /
  balanced cannot-guarantee-but-improve / case-becomes-weaker);
  2026 de31 branch example -> specification (6 abstract-criteria
  branch slots).  Slot title, tab3 function and idea prefix move
  together; IDs preserved.
- Tab2 blocking: 2025 de30 subject choices substitution agreement;
  2026 de65 world community and de138 international news false
  "wrong form" headings; overstated antonym headings on scope
  contrasts de10/de87/de95 (true antonyms de20/de96 kept).
  Heading totals before: 4 wrong-form + 5 antonym = 9.
- Tab1: 2025 de42 only a few -> only some; 2026 de16 explicit
  attribution in paraphrase 2 (EN + VI).
- Tab2 minors: 2026 de109 commercial returns gloss/example;
  corpus condition punctuation (append '.' where a condition has
  no terminal punctuation; the one ellipsis-final condition is
  left as written).
- Integrator residuals (round 25): 2026 de31 detail slots whose EN
  opens "For example," retitled specification -> example (3, in
  TITLE_EDITS so round25_sync propagates them to source); de138
  tab2[0] condition no longer claims current affairs cannot be a
  (grammatical) subject -- the contrast is school-subject scope;
  de124 cycling condition reframed as the near-synonym pair it is
  (the wrong form is the third phrase "cycling use", not the
  paired term bicycle use, so no "Dạng sai" heading).
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ------------------------------------------------------------- titles
# (year, id, stance, slot) -> new title.  Explicit corpus lists from
# the semantic scan; see module docstring for the keep criteria.
TITLE_EDITS = {
    # specification scan, 2025 (de13 handled by sentence below)
    (2025, "de3", "completely_agree", "b2s3"): "Ý nghĩa rộng hơn",
    (2025, "de14", "default", "b1s3"): "Cơ chế",
    (2025, "de38", "completely_agree",
     "b2_g7_release_detail_primary"): "So sánh",
    (2025, "de40", "view_a_stronger", "b1s3"): "Lý do bổ sung",
    (2025, "de40", "view_b_stronger", "b2s3"): "Lý do bổ sung",
    (2025, "de40", "integrated", "b2s3"): "Lý do bổ sung",
    (2025, "de56", "completely_agree",
     "b2_g7_release_detail_primary"): "Minh họa",
    (2025, "de87", "default", "b1s3"): "Giới hạn/điều kiện",
    (2025, "de91", "completely_disagree",
     "b1_g7_release_detail_primary"): "Minh họa",
    # weighing title on non-weighing slots, 2025 (29; de73 included)
    (2025, "de11", "agree", "b1s4"): "Hệ quả",
    (2025, "de12", "completely_agree", "b2s4"): "Hệ quả",
    (2025, "de38", "largely_agree", "b1s4"): "Giới hạn/điều kiện",
    (2025, "de38", "largely_disagree", "b2s4"): "Lý do bổ sung",
    (2025, "de38", "completely_agree", "b2s4"): "So sánh",
    (2025, "de38", "completely_disagree", "b1s4"): "Lý do bổ sung",
    (2025, "de52", "largely_disagree", "b1s4"): "Hệ quả",
    (2025, "de57", "disagree", "b1s4"): "So sánh",
    (2025, "de57", "disagree", "b2s4"): "So sánh",
    (2025, "de60", "agree", "b1s4"): "Hệ quả",
    (2025, "de60", "disagree", "b1s4"): "Hệ quả",
    (2025, "de70", "largely_disagree", "b2s4"): "Hệ quả",
    (2025, "de70", "completely_disagree", "b1s4"): "Hệ quả",
    (2025, "de71", "largely_agree", "b1s4"): "So sánh",
    (2025, "de71", "largely_agree", "b2s4"): "Hệ quả",
    (2025, "de71", "largely_disagree", "b1s4"): "So sánh",
    (2025, "de71", "largely_disagree", "b2s4"): "Tổng hợp hai phía",
    (2025, "de71", "completely_agree", "b1s4"): "So sánh",
    (2025, "de71", "completely_disagree", "b1s4"): "Tổng hợp hai phía",
    (2025, "de73", "largely_disagree", "b2s4"): "Hệ quả",
    (2025, "de73", "largely_agree", "b1s4"): "Hệ quả",
    (2025, "de93", "largely_agree", "b2s4"): "So sánh",
    (2025, "de93", "largely_disagree", "b1s4"): "Hệ quả",
    (2025, "de93", "completely_agree", "b1s4"): "So sánh",
    (2025, "de94", "completely_agree", "b1s4"): "Hệ quả",
    (2025, "de97", "largely_agree", "b1s4"): "Hệ quả",
    (2025, "de97", "largely_disagree", "b2s4"): "Hệ quả",
    (2025, "de97", "completely_disagree", "b1s4"): "Hệ quả",
    (2025, "de105", "disagree", "b1s4"): "Hệ quả",
    # 2026 de31 detail slots opening "For example," are examples,
    # not specification (the non-example detail slots keep
    # "Cụ thể hóa"; branch slots are handled below).
    (2026, "de31", "integrated", "b2_six_p_detail"): "Minh họa",
    (2026, "de31", "view_a_stronger", "b1_six_p_detail"): "Minh họa",
    (2026, "de31", "view_b_stronger", "b2_six_p_detail"): "Minh họa",
}

# Named sentences retitled in every stance that carries them:
# (year, id, EN prefix, old title fallback, new title, expected n)
SENTENCE_RETITLES = [
    # mechanism mislabelled as evidence; all 3 evidence slots in 2025
    (2025, "de42", "Natural aptitude may work through",
     "Bằng chứng", "Cơ chế", 3),
    # limitation/reason mislabelled as specification
    (2025, "de13", "Without proper infrastructure",
     "Cụ thể hóa", "Giới hạn/điều kiện", 3),
]

# ---------------------------------------------------------------- Tab1
# (year, id, paraphrase_index) -> (en, vi, note)
TAB1_EDITS = {
    (2025, "de42", 0): (
        "Artistic creation is open to anyone, some claim, whereas "
        "others see talent as innate and possessed by only some "
        "people.",
        "Một số người cho rằng bất cứ ai cũng có thể sáng tạo nghệ "
        "thuật, trong khi những người khác cho rằng khả năng nghệ "
        "thuật là năng khiếu bẩm sinh chỉ một số người có.",
        "Anyone can create = khả năng hành động; only some people "
        "giữ đúng phạm vi của đề, không thu hẹp thành only a few "
        "(chỉ một số ít)."),
    (2025, "de42", 1): (
        "Whether everybody is capable of creating art, or whether "
        "artistic ability depends on an inborn talent possessed by "
        "only some people, remains a subject of debate.",
        "Việc mọi người đều có khả năng sáng tạo nghệ thuật, hay khả "
        "năng nghệ thuật phụ thuộc vào năng khiếu bẩm sinh chỉ một "
        "số người có, vẫn là vấn đề còn tranh luận.",
        "Capable of creating giữ mệnh đề khả năng; only some people "
        "giữ đúng phạm vi phía đối lập, không thu hẹp thành only a "
        "few (chỉ một số ít)."),
    (2026, "de16", 1): (
        "Some people argue that heavy TV viewing and computer "
        "gaming damage children's mental abilities, while others "
        "dispute this claim.",
        "Một số người cho rằng xem TV và chơi game nhiều làm tổn "
        "hại năng lực trí tuệ của trẻ, trong khi những người khác "
        "không đồng tình với nhận định này.",
        "A lot of time → heavy; giữ quy chiếu some people và mental "
        "abilities, không trình bày tác hại như sự thật đã xác lập."),
}

# ---------------------------------------------------------------- Tab2
# (year, id, term) -> field edits
TAB2_EDITS = {
    # Substitution must stay grammatical: the example puts the term
    # in object position, and the condition states the agreement
    # change needed in subject position (choices are -> choice is).
    (2025, "de30", "subject choices"): {
        "near_synonym_conditions":
            "Cùng nghĩa: hai cụm thay nhau được trong ngữ cảnh này; "
            "subject choices gọn hơn và là thuật ngữ thường dùng cho "
            "lựa chọn môn học thực tế. Khi thay vào vị trí chủ ngữ "
            "phải đổi động từ theo danh từ chính: subject choices "
            "are shaped... → the choice of subjects is shaped... "
            "(choice số ít, không dùng are).",
        "example_en":
            "Expectations shape subject choices from an early age.",
        "example_vi":
            "Kỳ vọng định hình lựa chọn môn học từ sớm."},
    # world community is a valid near-synonym, not a wrong form.
    (2026, "de65", "international community"): {
        "near_synonym_conditions":
            "Gần nghĩa: world community dùng được và cùng chỉ cộng "
            "đồng các quốc gia trên thế giới, nhưng international "
            "community là cụm chuẩn, trang trọng hơn trong văn "
            "chính sách và là cụm của đề bài; khi diễn đạt lại đề "
            "nên ưu tiên international community."},
    # international news is the prompt's own subject name, not a
    # wrong form; the contrast is topic scope, not correctness.
    (2026, "de138", "global current affairs"): {
        "near_synonym_conditions":
            "Gần nghĩa — không hoàn toàn thay thế: international "
            "news là tin tức quốc tế và chính là tên môn học trong "
            "đề (study international news as a subject); global "
            "current affairs chỉ các vấn đề thời sự toàn cầu nói "
            "chung, rộng hơn tin tức và không phải tên môn học của "
            "đề."},
    # Scope contrasts, not antonyms (true antonyms de20/de96 kept).
    (2025, "de10", "in addition to their main field"): {
        "near_synonym_conditions":
            "Tương phản — không thay thế: instead of their main "
            "field nghĩa là thay lĩnh vực chính bằng môn khác; in "
            "addition to their main field là học thêm ngoài lĩnh "
            "vực chính, vẫn giữ lĩnh vực chính."},
    (2026, "de87", "targeted limits"): {
        "near_synonym_conditions":
            "Tương phản về phạm vi — không thay thế: broad "
            "restrictions là hạn chế áp dụng rộng; targeted limits "
            "chỉ chạm loại chi tiết gây hại cụ thể."},
    (2026, "de95", "targeted restrictions"): {
        "near_synonym_conditions":
            "Tương phản về mức độ — không thay thế: complete ban "
            "là cấm toàn bộ; targeted restrictions chỉ chạm thực "
            "hành gây hại cụ thể."},
    # returns = khoản thu về so với vốn đầu tư, not "hoàn vốn"
    # (payback) and not net profit; example gloss corrected.
    (2026, "de109", "commercial returns"): {
        "vi": "khoản lợi nhuận thu về từ thương mại",
        "near_synonym_conditions":
            "Returns là khoản thu về so với vốn đầu tư; profits là "
            "lợi nhuận ròng sau chi phí, nên hai từ không thay trực "
            "tiếp cho nhau.",
        "example_en":
            "When commercial returns determine what is funded, "
            "public-interest research may be neglected.",
        "example_vi":
            "Khi khoản lợi nhuận thu về từ thương mại quyết định "
            "nghiên cứu nào được tài trợ, nghiên cứu vì lợi ích "
            "công có thể bị bỏ qua."},
    # Mirror of the global-current-affairs correction from the
    # term side: the old condition ("không thay vào subject câu")
    # falsely implied current affairs cannot be a grammatical
    # subject; the real contrast is the school-subject name.
    (2026, "de138", "international news"): {
        "near_synonym_conditions":
            "Gần nghĩa — không hoàn toàn thay thế: global current "
            "affairs là các vấn đề thời sự toàn cầu nói chung, rộng "
            "hơn tin tức; international news là tin tức quốc tế và "
            "chính là tên môn học trong đề (study international "
            "news as a subject)."},
    # cycling / bicycle use are a near-synonym pair; the wrong
    # form is the third phrase "cycling use".  Opening with
    # "Dạng sai" reversed the presentation (paired term looked
    # like the error to avoid).
    (2026, "de124", "cycling"): {
        "near_synonym_conditions":
            "Gần nghĩa — đổi cấu trúc: cycling là hoạt động đi xe "
            "đạp (cycling has become more common), bicycle use là "
            "việc sử dụng xe đạp (bicycle use rises); không ghép "
            "hai cụm thành cycling use."},
}

# topic_pair_correction mirror of the de138 correction (same false
# "not the subject name" claim in the pair record).
PAIR_EDITS = {
    (2026, "de138"): {
        "near_synonym_conditions":
            "Gần nghĩa — không hoàn toàn thay thế: global current "
            "affairs là các vấn đề thời sự toàn cầu nói chung, rộng "
            "hơn tin tức; international news là tin tức quốc tế và "
            "chính là tên môn học trong đề."},
}


def stats(d):
    titles = Counter()
    headings = Counter()
    cond_no_period = 0
    for p in d["prompts"]:
        for st in p["stances"].values():
            for s in st["slots"]:
                titles[(p["year"], s["title"])] += 1
        for v in p["tab2_vocabulary"]:
            c = v["near_synonym_conditions"]
            if c.startswith("Dạng sai"):
                headings["wrong_form"] += 1
            if c.startswith("Trái nghĩa"):
                headings["antonym"] += 1
            if c and not c.rstrip().endswith((".", "!", "?", "…")):
                cond_no_period += 1
    return {
        "evidence_2025": titles[(2025, "Bằng chứng")],
        "specification_2025": titles[(2025, "Cụ thể hóa")],
        "weighing_2025": titles[(2025, "Cân trọng lượng")],
        "example_2026_de31_branch": sum(
            1 for p in d["prompts"]
            if (p["year"], p["id"]) == (2026, "de31")
            for st in p["stances"].values() for s in st["slots"]
            if s["slot"].endswith("_six_p_branch")
            and s["title"] == "Minh họa"),
        "heading_wrong_form": headings["wrong_form"],
        "heading_antonym": headings["antonym"],
        "heading_total": headings["wrong_form"] + headings["antonym"],
        "conditions_no_terminal_punct": cond_no_period,
        "tab1_de42_only_a_few": sum(
            1 for p in d["prompts"]
            if (p["year"], p["id"]) == (2025, "de42")
            for r in p["tab1_paraphrase"]["paraphrases"]
            if "only a few" in r["en"]),
    }


def retitle_slot(slot_rec, tab3_rec, new_title):
    """Move slot title + tab3 function + idea prefix together."""
    changed = 0
    old = slot_rec["title"]
    if old != new_title:
        slot_rec["title"] = new_title
        if slot_rec.get("idea", "").startswith(old + ":"):
            slot_rec["idea"] = new_title + slot_rec["idea"][len(old):]
        changed = 1
    if tab3_rec is not None and tab3_rec["function"] != new_title:
        tab3_rec["function"] = new_title
    return changed


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {"before": stats(d)}

    # --- titles: explicit corpus list
    changed = found = 0
    for (y, pid, stance, slot), title in TITLE_EDITS.items():
        st = prompts[(y, pid)]["stances"][stance]
        tab3 = {t["slot"]: t for t in st["tab3_sentence_structure"]}
        hits = [s for s in st["slots"] if s["slot"] == slot]
        assert len(hits) == 1, (y, pid, stance, slot, len(hits))
        found += 1
        changed += retitle_slot(hits[0], tab3.get(slot), title)
    report["title_list_targets"] = found
    report["title_list_changed"] = changed

    # --- titles: named sentences in every stance carrying them
    for y, pid, prefix, old_title, title, expected in \
            SENTENCE_RETITLES:
        p = prompts[(y, pid)]
        hits = changed_here = 0
        for st in p["stances"].values():
            tab3 = {t["slot"]: t
                    for t in st["tab3_sentence_structure"]}
            for s in st["slots"]:
                if s["en"].startswith(prefix) \
                        or s["title"] == old_title:
                    hits += 1
                    changed_here += retitle_slot(
                        s, tab3.get(s["slot"]), title)
        # hits == 0 is the already-synced state (source EN reworded
        # and title already new); anything else partial is an error.
        assert hits in (0, expected), (y, pid, hits, expected)
        report[f"sentence_{pid}_targets"] = hits
        report[f"sentence_{pid}_changed"] = changed_here

    # --- titles: 2026 de31 abstract-criteria branch slots
    p = prompts[(2026, "de31")]
    hits = changed_here = 0
    for st in p["stances"].values():
        tab3 = {t["slot"]: t for t in st["tab3_sentence_structure"]}
        for s in st["slots"]:
            if s["slot"].endswith("_six_p_branch"):
                hits += 1
                changed_here += retitle_slot(
                    s, tab3.get(s["slot"]), "Cụ thể hóa")
    assert hits == 6, hits
    report["de31_branch_targets"] = hits
    report["de31_branch_changed"] = changed_here

    # --- Tab1
    tab1_changed = 0
    for (y, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        rec = prompts[(y, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        if (rec["en"], rec["vi"], rec["note"]) != (en, vi, note):
            rec["en"], rec["vi"], rec["note"] = en, vi, note
            tab1_changed += 1
    report["tab1_records_changed"] = tab1_changed

    # --- Tab2 named edits
    tab2_changed = tab2_found = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            key = (p["year"], p["id"], v["term"])
            if key in TAB2_EDITS:
                tab2_found += 1
                for f, val in TAB2_EDITS[key].items():
                    if v.get(f) != val:
                        v[f] = val
                        tab2_changed += 1
                assert v["term"].lower() in v["example_en"].lower(), key
    assert tab2_found == len(TAB2_EDITS), tab2_found
    report["tab2_fields_changed"] = tab2_changed

    # --- topic pair mirror
    pair_changed = 0
    for (y, pid), fields in PAIR_EDITS.items():
        pair = prompts[(y, pid)]["topic_pair_correction"]
        for f, val in fields.items():
            if pair.get(f) != val:
                pair[f] = val
                pair_changed += 1
    report["pair_fields_changed"] = pair_changed

    # --- Tab2 corpus condition punctuation: append '.' only where
    # no terminal punctuation exists (ellipsis-final left as is).
    punct_fixed = 0
    for p in d["prompts"]:
        for v in p["tab2_vocabulary"]:
            c = v["near_synonym_conditions"].rstrip()
            if c and not c.endswith((".", "!", "?", "…")):
                v["near_synonym_conditions"] = c + "."
                punct_fixed += 1
            elif c != v["near_synonym_conditions"]:
                v["near_synonym_conditions"] = c
    report["condition_punctuation_fixed"] = punct_fixed

    report["after"] = stats(d)
    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
