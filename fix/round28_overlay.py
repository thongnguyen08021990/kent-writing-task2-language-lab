#!/usr/bin/env python3
"""Round-28 data-overlay fixer.

Owns ONLY academic-v2.json.  Idempotent set-to-value edits; safe to
rerun after the integrator syncs from source.  No source/JS/check/
docs edits, no commit.  IDs and terms preserved (no renames, so
usage_kind attestation is untouched).

Scope:
- Tab1 (2025): de89 P2 "main answer" weakened the prompt's
  "best way" while the note claimed it preserved it -> best means
  restored; de108 P2 "matter more than they used to" weakened
  "more important than ever" (comparison with the past, not with
  every previous period) -> more than ever before restored;
  de46 P2 "does more to prevent/detect or to enable" turned a
  discuss-both-views prompt into a net comparison (and added
  detect) -> two opposed views restored, no net weighing.
- Tab1 corpus scan: every prompt whose question carries a
  superlative (best/most/least) or "than ever" (26 prompts,
  52 paraphrases) was checked for a superlative or an approved
  equivalent in each paraphrase (more than any other / more than
  anything else / no quality matters more / above all / greatest /
  majority / bulk for quantifier most / up to ... or beyond for
  at least).  Exactly 4 paraphrases had no marker: the two above
  plus 2025 de34 P1 ("most common" -> "usual") and 2026 de118 P2
  ("best to live ... prefer" dropped for a neutral should/should);
  both are restored here too.  The script asserts 0 markerless
  paraphrases in that set after the edits.  Manual review of the
  equivalents found no other weakening; notes claiming preserve
  (giu) are now true of the text they sit on.
- Tab2 minors: de48 barrier/obstacle (obstacle is not concrete-
  only; both abstract, barrier = structural block to access/
  progress); de124 busy junction VI (junction is not necessarily
  a four-way nga tu; example VI also fixed "manageable" != easy,
  and the same phrase in protected lane's example VI); de130
  subjective experience vs personal experience; de133 screen
  time (share of screen/broadcast exposure in film/TV context,
  not viewer screen time, not airtime); de141 local pollution
  gloss (cuc bo/trong khu vuc, not tai cho = on-site; noise is
  listed separately in the slots, not folded into the gloss);
  de145 outpaces infrastructure VI/lemma (gloss/example dropped
  the added modal and "kha nang"; lemma outpace noted, inflected
  term kept so exact attestation stands); de16 medium itself
  heading (near synonym "the screen itself" is a contrast, not a
  synonym: condition now opens with the Tuong phan marker so the
  JS heading reads "Tuong phan -- khong thay the"); de31 equal
  access VI (access != opportunity; example VI restored access);
  de34 grid example ("a grid" -> the grid, variable-output
  context); de50 informed adult VI (gloss = given the information,
  example VI restored sporting risks).
- Titles: none edited here.  Overlay prompts[].title currently
  matches source 2025.json/2026.json [de].title exactly (0 diffs
  both years, checked this round); title sync stays with the
  integrator for a later round, as instructed.
"""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "academic-v2.json"

# ---------------------------------------------------------------- Tab1
# (year, id, paraphrase_index) -> (en, vi, note)
TAB1_EDITS = {
    (2025, "de89", 1): (
        "Views differ over whether governments should put more "
        "money into public transport or treat building additional "
        "roads as the best means of easing congestion.",
        "Quan điểm khác nhau về việc chính phủ nên chi thêm tiền "
        "cho giao thông công cộng hay coi việc xây thêm đường là "
        "cách tốt nhất để giảm ùn tắc.",
        "Best means giữ nguyên best way (so sánh nhất, không hạ "
        "thành main answer); more money giữ spend more và cả hai "
        "phía của đề."),
    (2025, "de108", 1): (
        "With more global challenges facing the world, strong "
        "relations between countries matter more than ever before.",
        "Với nhiều thách thức toàn cầu hơn đối mặt thế giới, quan "
        "hệ vững chắc giữa các quốc gia quan trọng hơn bao giờ "
        "hết.",
        "Matter more than ever before = more important than ever: "
        "so sánh với mọi thời kỳ trước, không rút thành hơn trước "
        "đây (than they used to)."),
    (2025, "de46", 1): (
        "Views differ on whether technological progress helps "
        "curb crime or instead opens up new avenues for "
        "offending.",
        "Quan điểm khác nhau về việc tiến bộ công nghệ giúp kiềm "
        "chế tội phạm hay ngược lại mở ra những con đường mới cho "
        "hành vi phạm tội.",
        "Giữ hai quan điểm đối lập của đề discuss both views; "
        "không biến thành so sánh ròng bên nào đóng góp nhiều hơn "
        "(does more to ... or to ...). Curb = helps reduce (giúp "
        "giảm, không xoá bỏ), avenues for offending = opportunities "
        "for criminal activity; không thêm detect."),
    # --- scan-found weakenings (see docstring)
    (2025, "de34", 0): (
        "Imprisonment is the response to crime used most often in "
        "many countries, although some argue that better education "
        "would cut crime more effectively.",
        "Hình phạt tù là cách xử lý tội phạm được dùng phổ biến "
        "nhất ở nhiều quốc gia, dù một số người cho rằng giáo dục "
        "tốt hơn sẽ giảm tội phạm hiệu quả hơn.",
        "Used most often giữ most common (so sánh nhất, không hạ "
        "thành usual); cut crime giữ nghĩa giảm tội phạm, phạm vi "
        "many countries giữ nguyên."),
    (2026, "de118", 1): (
        "Some regard a low-rise city that spreads outwards as the "
        "best place to live, while others prefer a vertical, "
        "high-rise city.",
        "Một số người coi thành phố thấp tầng lan ra ngoài là nơi "
        "sống tốt nhất, trong khi những người khác thích thành "
        "phố dọc, cao tầng.",
        "Giữ best (phía A) và prefer (phía B) của đề, không san "
        "bằng thành should/should trung tính; low-rise/spreads "
        "outwards = horizontal, vertical/high-rise làm rõ hình "
        "thái."),
}

# Superlative / than-ever scan (see docstring for equivalents)
QUESTION_MARKER = re.compile(r"\b(best|most|least)\b|than ever", re.I)
PARA_MARKER = re.compile(
    r"\b(best|most|least|greatest|majority|bulk|minimum|lowest)\b"
    r"|than ever|more than any|more than anything|above all"
    r"|matters more|or beyond", re.I)

# ---------------------------------------------------------------- Tab2
# (year, id, term) -> {field: value}; term must match exactly once.
TAB2_EDITS = {
    (2025, "de48", "barrier"): {
        "near_synonym_conditions":
            "Cả hai đều dùng được nghĩa trừu tượng; barrier thường "
            "là rào cản mang tính cấu trúc/hệ thống chặn khả năng "
            "tiếp cận hay tiến triển (cost, access), obstacle là "
            "trở ngại nói chung khiến việc gì khó thực hiện."},
    (2026, "de124", "busy junction"): {
        "example_vi":
            "Chỉ một đoạn đường không an toàn, chẳng hạn một nút "
            "giao đông đúc không có biện pháp bảo vệ, cũng có thể "
            "khiến một chuyến đi xe đạp vốn không quá khó trở nên "
            "kém hấp dẫn.",
        "near_synonym_conditions":
            "Intersection phổ biến hơn ở AmE; junction là nút giao "
            "nói chung, không nhất thiết là ngã tư bốn nhánh."},
    # Same busy-junction phrase inside protected lane's example VI:
    # giao lo dong -> nut giao dong duc, for consistency.
    (2026, "de124", "protected lane"): {
        "example_vi":
            "Người đi xe đạp có thể có làn được bảo vệ trong phần "
            "lớn chuyến đi nhưng vẫn phải qua một nút giao đông đúc "
            "nơi làn đường kết thúc."},
    (2026, "de130", "subjective experience"): {
        "pos": "noun phrase [U]",
        "near_synonym_conditions":
            "Subjective experience là trải nghiệm như được cảm "
            "nhận từ bên trong chủ thể; personal experience là "
            "kinh nghiệm cá nhân đã trải qua, có thể kể lại như sự "
            "kiện khách quan."},
    (2026, "de133", "screen time"): {
        "pos": "noun phrase [U]",
        "vi": "thời lượng xuất hiện/chiếu trên màn hình",
        "near_synonym_conditions":
            "Trong ngữ cảnh phim/truyền hình, screen time là phần "
            "thời lượng một nội dung chiếm trên màn hình; airtime "
            "là thời lượng phát sóng được phân bổ. Không phải thời "
            "gian người xem dùng màn hình.",
        "example_vi":
            "Nếu nội dung giải trí nhập khẩu chiếm ưu thế, các nền "
            "văn hóa nước ngoài mạnh về thương mại có thể chiếm "
            "phần lớn thời lượng xuất hiện trên màn hình, trong khi "
            "nhà sáng tạo địa phương khó tài trợ cho tác phẩm mang "
            "đặc thù văn hóa."},
    (2026, "de141", "local pollution"): {
        "vi": "ô nhiễm cục bộ (trong khu vực)",
        "near_synonym_conditions":
            "Local nhấn phạm vi địa phương/khu vực, không tự nói "
            "loại chất ô nhiễm; air pollution chỉ ô nhiễm không "
            "khí. Tiếng ồn được liệt kê riêng, không gộp vào cụm "
            "này.",
        "example_vi":
            "Chính sách có thể giảm ô nhiễm cục bộ ở khu trung "
            "tâm."},
    (2026, "de145", "outpaces infrastructure"): {
        "vi": "tăng nhanh hơn tốc độ phát triển hạ tầng",
        "near_synonym": "grows faster than infrastructure can develop",
        "near_synonym_conditions":
            "Outpaces là dạng ngôi thứ ba số ít của outpace (vượt "
            "về tốc độ); chủ thể thường là population growth, và "
            "hạ tầng ở đây hiểu là tốc độ phát triển/nâng cấp của "
            "nó.",
        "example_en":
            "When population growth outpaces infrastructure, rents "
            "rise and public services become overcrowded.",
        "example_vi":
            "Khi tăng dân số vượt tốc độ phát triển hạ tầng, tiền "
            "thuê nhà tăng và dịch vụ công trở nên quá tải."},
    (2026, "de16", "medium itself"): {
        "vi": "bản thân phương tiện/loại hình truyền thông",
        "near_synonym_conditions":
            "Tương phản — không thay thế: the screen itself chỉ "
            "màn hình/thiết bị hiển thị; medium itself là bản thân "
            "loại hình truyền thông (TV, trò chơi), không phải mức "
            "trung bình.",
        "example_vi":
            "Phải thừa nhận rằng truyền hình và trò chơi không tự "
            "thân gây hại, vì nội dung, thời lượng và bối cảnh quan "
            "trọng hơn bản thân loại hình truyền thông."},
    (2026, "de31", "equal access"): {
        "vi": "sự tiếp cận bình đẳng (quyền được ứng tuyển/đảm nhiệm)",
        "near_synonym_conditions":
            "Equal opportunity là cơ hội bình đẳng nói chung; "
            "equal access nhấn quyền được tiếp cận, ứng tuyển và "
            "đảm nhiệm vai trò.",
        "example_vi":
            "Tiếp cận bình đẳng đòi hỏi cùng một tiêu chuẩn áp dụng "
            "cho mọi ứng viên."},
    (2026, "de34", "grid"): {
        "example_en":
            "Investment in the grid is required before more "
            "variable solar and wind power can be connected.",
        "example_vi":
            "Cần đầu tư vào lưới điện trước khi có thể kết nối "
            "thêm điện mặt trời và điện gió có sản lượng biến "
            "động."},
    (2026, "de50", "informed adult"): {
        "vi": "người trưởng thành đã được cung cấp đầy đủ thông tin",
        "near_synonym_conditions":
            "Competent adult nhấn năng lực tự quyết; informed "
            "adult nhấn đã được cung cấp thông tin, ở đây là thông "
            "tin về rủi ro.",
        "example_vi":
            "Một người trưởng thành đã hiểu rõ thông tin có thể "
            "đánh giá rủi ro của môn thể thao."},
}


def exact_in(term, text):
    return re.search(r"(?<![A-Za-z’'])" + re.escape(term)
                     + r"(?:[’']s)?(?![A-Za-z’'])",
                     text, re.I) is not None


def main():
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    prompts = {(p["year"], p["id"]): p for p in d["prompts"]}
    report = {}

    # --- Tab1 edits
    changed = 0
    for (year, pid, idx), (en, vi, note) in TAB1_EDITS.items():
        para = prompts[(year, pid)]["tab1_paraphrase"]["paraphrases"][idx]
        if (para["en"], para["vi"], para["note"]) != (en, vi, note):
            changed += 1
        para["en"], para["vi"], para["note"] = en, vi, note
    report["tab1_targets"] = len(TAB1_EDITS)
    report["tab1_changed"] = changed

    # --- Superlative / than-ever corpus scan
    scan = Counter()
    markerless = []
    for p in d["prompts"]:
        if not QUESTION_MARKER.search(p["question"]):
            continue
        scan["prompts"] += 1
        if "than ever" in p["question"].lower():
            scan["than_ever_prompts"] += 1
        for i, para in enumerate(p["tab1_paraphrase"]["paraphrases"]):
            scan["paraphrases"] += 1
            if not PARA_MARKER.search(para["en"]):
                markerless.append(f"{p['year']}{p['id']}P{i + 1}")
    report["superlative_scan"] = dict(sorted(scan.items()))
    report["superlative_markerless"] = markerless
    assert not markerless, markerless
    # de46 net-comparison guard: no does-more weighing left.
    de46 = prompts[(2025, "de46")]["tab1_paraphrase"]["paraphrases"][1]
    assert "does more" not in de46["en"], de46

    # --- Tab2 edits
    fields_changed = 0
    for (year, pid, term), fields in TAB2_EDITS.items():
        hits = [v for v in prompts[(year, pid)]["tab2_vocabulary"]
                if v["term"] == term]
        assert len(hits) == 1, (year, pid, term, len(hits))
        v = hits[0]
        for field, value in fields.items():
            if v[field] != value:
                fields_changed += 1
            v[field] = value
        assert exact_in(v["term"], v["example_en"]), (year, pid, term)
    report["tab2_targets"] = len(TAB2_EDITS)
    report["tab2_fields_changed"] = fields_changed
    # medium itself heading marker (JS nearSynonymHeadLabel)
    medium = [v for v in prompts[(2026, "de16")]["tab2_vocabulary"]
              if v["term"] == "medium itself"][0]
    assert medium["near_synonym_conditions"].startswith("Tương phản"), medium
    report["medium_itself_heading"] = "Tương phản — không thay thế"
    report["titles_edited"] = 0

    DATA_PATH.write_text(
        json.dumps(d, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
