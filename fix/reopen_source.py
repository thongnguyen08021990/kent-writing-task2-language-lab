#!/usr/bin/env python3
"""Language Lab PR#1 REOPEN slice: C03/C07 + C28/C29/C30 (source).

Owner confirmation verbatim: "Xác nhận, cứ xử lý repo Language Lab
tiếp đi" — authorised. Base 3eb747f26abf0ee76aa9cdb717b07d0a0282d6c9,
branch fix/language-lab-academic-v2. Blocking only per the 39 frozen
classes; corpus-wide candidate scan per class, hand-read all
candidates, hand-edit confirmed, guard per class (below, run on every
execution), minor residuals to remaining-issues (integrator).
Owns ONLY 2025.json + 2026.json. No overlay/JS, no commit/merge/
deploy. Idempotent, exact-keyed (old-or-new asserted).
Scratch scans: ~/workspace/.reopen-src/ (scan1/c30/c28c29/c29).

C03/C07 intro1 comparative redefinition: scan = intro1 EN adds
than-comparison / mainly / outweigh absent from the question, both
years, unique intro1 per prompt (628 intro1 copies). Candidates 7
prompts, hand-read all: de113-2025 mainly = "more important...than"
priority restated; de85/de112-2026 rather than = instead of;
de97-2026 more harm than benefit = outweigh in question;
de115/de124-2026 more/less common than before = "more and more" /
"use less" in question — all faithful, rejected. VI-only chủ yếu:
de94-2026 primarily, faithful. Confirmed 1 prompt: de86-2026
intro1 (all 3 stances) added mainly to view A and converted view B
"creates more business opportunities" into "more opportunities
than problems", contradicting Tab1. Fixed to one consistent
reading (more opportunities, not than problems; mainly removed)
in intro1 EN/VI/idea/words/structure x3, plus view_b_stronger
argument (intro2, conclusion, body2 b2s1 both routes) which argued
opportunities outweigh/exceed losses: reframed as writer giving
more weight to / finding more convincing the opportunity view,
with substantial lasting demand, no outweigh/exceed comparison.
view_a mainly-negative verdict and integrated stance are writer
opinion, unchanged.

C30 alt label fragment: scan = alt-route labels (1,566 routes)
prep/condition-start, <=6 words, ends function word, or no VI verb
token. Candidates 179 copies / 109 unique labels, hand-read all
(ends-hơn/không clause endings and full clauses with fronted
conditions rejected; elliptical adjectival-predicate labels
de95-2025/de102-2026 and arrow label de16-2025 gist-complete,
minor/kept). Confirmed bare-fragment/no-predicate 9 copies:
de71-2025 rail label condition-only x2 (largely_disagree +
completely_agree), de108-2025 garbled fragment, de4-2025 bare NP
x3, de8-2025 bare NP x2, de53-2025 bare NP. All rewritten as
clauses stating the route argument.

C28 alt cue fragment: scan = alt cues (11,809) modifier+verb with
complement cut, verb+locative cut (cue-final locative verb + prep
next in EN), cue ending preposition/determiner/auxiliary.
Candidates 81 + 5, hand-read all (noun work/study/drive, phrasal
opt out/at home/from home, complete VPs can happen/let learners
study rejected). Confirmed 9 records: de107-2026 "involved live"
x2 (negative body1 + positive body2), de87-2025 "qualified worker
living outside", de38-2025 "general judgement outside" x3,
de118-2026 "bring neighbours past" x3. Cues completed verbatim
from EN.

C29 alt idea incomplete: scan = alt ideas much shorter than EN
with no VI predicate token (46 copies) + NP+dù subordinate-only
pattern (9 copies). Hand-read all unique (terse-but-complete
shorthand with verb/adjectival predicate = declared residual,
kept). Confirmed 10 records dropping subject/predicate/head
nouns: de101-2026 detail idea (drops Drivers + are still needed),
de8-2025 NP-only idea x2, de9-2025 NP-only idea x3, de70-2026
idea drops main claim, de117-2026 NP-only idea, de154-2026
NP-only idea x2 (alt copies only). Ideas rewritten complete.

Mirror notes for overlay integrator (NOT edited here):
- de86-2026 intro1/view_b texts mirror into academic-v2.json
  Tab1/Tab3/Tab4 and fragments/batch-M.json; check.js pin
  asserting /more opportunities than problems|outweigh the harm/
  in de86 view_b_stronger must flip to the new reading.
- C28/C29/C30 alt-route edits have no overlay record (declared
  residual); route labels mirror to route menu on sync if labels
  are copied there. de154 primary copies and any primary copies
  of de9 b1s2/b2s2 idea still carry the old NP-only idea.
NOT complete/merge-ready; final independent sample still required.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
changed = []


def load(year):
    return json.loads((ROOT / f"{year}.json").read_text(encoding="utf-8"))


def save(year, data):
    (ROOT / f"{year}.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")


def set_field(obj, key, old, new, where):
    cur = obj[key]
    if cur == new:
        return
    assert cur == old, f"{where}.{key}: unexpected {cur!r}"
    obj[key] = new
    changed.append(f"{where}.{key}")


def set_record(rec, fields, where):
    for key, (old, new) in fields.items():
        set_field(rec, key, old, new, where)


def alt_routes(data):
    for de, p in data.items():
        for sid, s in p["stances"].items():
            for body in ("body1", "body2"):
                for route, records in s[body].items():
                    if route == "primary":
                        continue
                    label = s["route_labels"][body].get(route, "")
                    if label.startswith("Chính") or label.startswith("Hướng 1"):
                        continue
                    yield de, sid, body, route, label, records


def fix_de86(d26):
    stances = d26["de86"]["stances"]
    intro1 = {
        "en": ("People have different views about whether climate change "
               "mainly harms business or creates more opportunities than "
               "problems for firms.",
               "People have different views about whether climate change "
               "harms business or creates more business opportunities."),
        "vi": ("Mọi người có quan điểm khác nhau về việc biến đổi khí hậu "
               "chủ yếu gây hại cho doanh nghiệp hay tạo ra nhiều cơ hội "
               "hơn vấn đề cho các công ty.",
               "Mọi người có quan điểm khác nhau về việc biến đổi khí hậu "
               "gây hại cho doanh nghiệp hay tạo ra thêm nhiều cơ hội "
               "kinh doanh."),
        "idea": ("Hai quan điểm: hại kinh doanh hay nhiều cơ hội hơn",
                 "Hai quan điểm: hại kinh doanh hay thêm cơ hội kinh doanh"),
        "words": (["different views", "more opportunities than problems"],
                  ["different views", "more business opportunities"]),
        "structure": ("People have different views about whether "
                      "[nội dung] change mainly harms business or creates "
                      "more opportunities than problems for firms.",
                      "People have different views about whether "
                      "[nội dung] change harms business or creates more "
                      "business opportunities."),
    }
    for sid, stance in stances.items():
        set_record(stance["intro"]["intro1"], intro1,
                   f"2026/de86/{sid}/intro1")
    vb = stances["view_b_stronger"]
    set_record(vb["intro"]["intro2"], {
        "en": ("Although climate change creates serious risks, I give more "
               "weight to the opportunities it creates for business "
               "generally: demand for products and services that help "
               "customers avoid disruption or reduce recurring energy "
               "costs can exceed the losses firms face.",
               "Although climate change creates serious risks, I give more "
               "weight to the opportunities it creates for business "
               "generally: firms that help customers avoid disruption or "
               "reduce recurring energy costs can gain substantial, "
               "lasting demand."),
        "vi": ("Dù biến đổi khí hậu gây rủi ro nghiêm trọng, tôi coi trọng "
               "hơn những cơ hội nó tạo ra cho doanh nghiệp nói chung: nhu "
               "cầu đối với sản phẩm và dịch vụ giúp khách hàng tránh gián "
               "đoạn hoặc giảm chi phí năng lượng định kỳ có thể lớn hơn "
               "tổn thất mà doanh nghiệp phải đối mặt.",
               "Dù biến đổi khí hậu gây rủi ro nghiêm trọng, tôi coi trọng "
               "hơn những cơ hội nó tạo ra cho doanh nghiệp nói chung: "
               "doanh nghiệp giúp khách hàng tránh gián đoạn hoặc giảm "
               "chi phí năng lượng định kỳ có thể có nhu cầu lớn và "
               "bền vững."),
        "idea": ("Lập trường của bài: Dù biến đổi khí hậu gây rủi ro nghiêm "
                 "trọng, tôi coi trọng hơn những cơ hội nó tạo ra cho "
                 "doanh nghiệp nói chung: nhu cầu đối với sản phẩm và dịch "
                 "vụ giúp khách hàng tránh gián đoạn hoặc giảm chi phí "
                 "năng lượng định kỳ có thể lớn hơn tổn thất mà doanh "
                 "nghiệp phải đối mặt.",
                 "Lập trường B: coi trọng hơn cơ hội kinh doanh mới; nhu "
                 "cầu tránh gián đoạn và giảm chi phí năng lượng lớn, "
                 "bền vững"),
        "structure": ("Although [nội dung] change creates serious risks, I "
                      "give more [nội dung] to the opportunities it creates "
                      "for [nội dung] generally: demand for products and "
                      "services that help customers avoid [nội dung] or "
                      "reduce recurring [nội dung] costs can exceed the "
                      "losses firms face.",
                      "Although [nội dung] change creates serious risks, I "
                      "give more [nội dung] to the opportunities it creates "
                      "for [nội dung] generally: firms that help customers "
                      "avoid [nội dung] or reduce recurring [nội dung] "
                      "costs can gain substantial, lasting demand."),
    }, "2026/de86/view_b_stronger/intro2")
    set_record(vb["conclusion"]["conclusion"], {
        "en": ("Overall, for business generally, the opportunities created "
               "by climate change outweigh the harm: demand for products "
               "and services that avoid disruption or cut recurring energy "
               "costs can exceed the losses firms face. The disruption "
               "remains real, but it is the smaller side of the "
               "comparison.",
               "Overall, I find the opportunity view more convincing: "
               "climate change creates more business opportunities, as "
               "demand for products and services that avoid disruption or "
               "cut recurring energy costs can be substantial and "
               "lasting. The disruption remains real, but it does not "
               "erase those new markets."),
        "vi": ("Nhìn chung, đối với doanh nghiệp nói chung, cơ hội do biến "
               "đổi khí hậu tạo ra lớn hơn tác hại: nhu cầu đối với sản "
               "phẩm và dịch vụ tránh gián đoạn hoặc giảm chi phí năng "
               "lượng định kỳ có thể vượt qua tổn thất doanh nghiệp đối "
               "mặt. Sự gián đoạn vẫn là vấn đề thực tế, nhưng là phía "
               "nhỏ hơn trong so sánh.",
               "Nhìn chung, tôi thấy quan điểm cơ hội thuyết phục hơn: "
               "biến đổi khí hậu tạo ra thêm nhiều cơ hội kinh doanh, vì "
               "nhu cầu đối với sản phẩm và dịch vụ tránh gián đoạn hoặc "
               "giảm chi phí năng lượng định kỳ có thể lớn và bền vững. "
               "Sự gián đoạn vẫn là vấn đề thực tế, nhưng không xóa bỏ "
               "những thị trường mới đó."),
        "idea": ("Khép lập luận: Với doanh nghiệp nói chung, cơ hội lớn "
                 "hơn tác hại dù gián đoạn vẫn thực tế",
                 "Khép lập luận B: quan điểm cơ hội thuyết phục hơn; gián "
                 "đoạn thực tế nhưng không xóa thị trường mới"),
        "words": (["opportunities", "outweigh the harm",
                   "recurring energy costs"],
                  ["more business opportunities", "recurring energy costs",
                   "does not erase those new markets"]),
        "structure": ("Overall, for [nội dung] generally, the "
                      "opportunities created by [nội dung] change outweigh "
                      "the harm: demand for products and services that "
                      "avoid [nội dung] or cut recurring [nội dung] costs "
                      "can exceed the losses firms face. The [nội dung] "
                      "remains real, but it is the smaller [nội dung] of "
                      "the [nội dung].",
                      "Overall, I find the opportunity view more "
                      "convincing: [nội dung] change creates more business "
                      "opportunities, as demand for products and services "
                      "that avoid [nội dung] or cut recurring [nội dung] "
                      "costs can be substantial and lasting. The "
                      "[nội dung] remains real, but it does not erase "
                      "those new markets."),
    }, "2026/de86/view_b_stronger/conclusion")
    b2s1 = {
        "en": ("For business generally, climate change creates more "
               "opportunities than problems because societies need "
               "technologies and services that reduce emissions or adapt "
               "to new conditions.",
               "For business generally, climate change also creates more "
               "business opportunities because societies need technologies "
               "and services that reduce emissions or adapt to new "
               "conditions."),
        "vi": ("Đối với doanh nghiệp nói chung, biến đổi khí hậu tạo ra "
               "nhiều cơ hội hơn vấn đề vì xã hội cần các công nghệ và "
               "dịch vụ giảm phát thải hoặc thích ứng với điều kiện mới.",
               "Đối với doanh nghiệp nói chung, biến đổi khí hậu cũng tạo "
               "ra thêm nhiều cơ hội kinh doanh vì xã hội cần các công "
               "nghệ và dịch vụ giảm phát thải hoặc thích ứng với điều "
               "kiện mới."),
        "idea": ("Luận điểm chính: Với doanh nghiệp nói chung, cơ hội "
                 "nhiều hơn vấn đề vì nhu cầu công nghệ và dịch vụ thích "
                 "ứng tăng",
                 "Luận điểm chính: Với doanh nghiệp nói chung, thêm cơ "
                 "hội kinh doanh vì nhu cầu công nghệ và dịch vụ thích "
                 "ứng tăng"),
        "structure": ("For [nội dung] generally, [nội dung] change creates "
                      "more opportunities than problems because societies "
                      "need technologies and services that reduce emissions "
                      "or adapt to new conditions.",
                      "For [nội dung] generally, [nội dung] change also "
                      "creates more business opportunities because "
                      "societies need technologies and services that "
                      "reduce emissions or adapt to new conditions."),
    }
    for route in ("primary", "editorial_2026_alternative"):
        set_record(vb["body2"][route]["b2s1"], b2s1,
                   f"2026/de86/view_b_stronger/body2/{route}/b2s1")
    # Integrator: alt-route cue still quoted the old EN.
    set_field(vb["body2"]["editorial_2026_alternative"]["b2s1"],
              "words",
              ["creates more opportunities", "reduce emissions",
               "adapt to new conditions"],
              ["more business opportunities", "reduce emissions",
               "adapt to new conditions"],
              "2026/de86/view_b_stronger/body2/"
              "editorial_2026_alternative/b2s1")
    set_field(vb["body2"]["primary"]["b2s1"], "words",
              ["more opportunities than problems", "reduce emissions",
               "adapt to new conditions"],
              ["more business opportunities", "reduce emissions",
               "adapt to new conditions"],
              "2026/de86/view_b_stronger/body2/primary/b2s1")


LABELS = [
    # (year, de, stance, body, route, old, new)
    (2025, "de71", "largely_disagree", "body1", "g7_n11_rail_substitute",
     "Thay thế 1 — trên những tuyến có tàu nhanh và chạy thường xuyên",
     "Thay thế 1 — trên tuyến có tàu nhanh và thường xuyên, hạn chế "
     "chuyến bay ngắn có thể chuyển khách sang tàu ít tốn năng lượng "
     "hơn mỗi hành khách"),
    (2025, "de71", "completely_agree", "body1", "g7_n11_rail_substitute",
     "Thay thế 1 — trên những tuyến có tàu nhanh và chạy thường xuyên",
     "Thay thế 1 — trên tuyến có tàu nhanh và thường xuyên, hạn chế "
     "chuyến bay ngắn có thể chuyển khách sang tàu ít tốn năng lượng "
     "hơn mỗi hành khách"),
    (2025, "de4", "view_a_stronger", "body2", "alternative",
     "Thay thế — hiện diện và khán giả rộng hơn",
     "Thay thế — tài trợ giúp thể thao hiện diện rõ hơn và thu hút "
     "khán giả rộng hơn trên toàn cầu"),
    (2025, "de4", "view_b_stronger", "body1", "alternative",
     "Thay thế — hiện diện và khán giả rộng hơn",
     "Thay thế — tài trợ giúp thể thao hiện diện rõ hơn và thu hút "
     "khán giả rộng hơn trên toàn cầu"),
    (2025, "de4", "integrated", "body1", "alternative",
     "Thay thế — hiện diện và khán giả rộng hơn",
     "Thay thế — tài trợ giúp thể thao hiện diện rõ hơn và thu hút "
     "khán giả rộng hơn trên toàn cầu"),
    (2025, "de8", "largely_agree", "body1", "g7_full_physical_capacity",
     "Hướng 2 — sức bền và kỹ năng vận động",
     "Hướng 2 — vận động thường xuyên giúp trẻ rèn sức bền và cải "
     "thiện kỹ năng vận động"),
    (2025, "de8", "largely_disagree", "body2", "g7_full_physical_capacity",
     "Hướng 2 — sức bền và kỹ năng vận động",
     "Hướng 2 — vận động thường xuyên giúp trẻ rèn sức bền và cải "
     "thiện kỹ năng vận động"),
    (2025, "de53", "completely_disagree", "body2",
     "g7_13_clean_technology",
     "Thay thế 1 — tăng trưởng tài trợ nghiên cứu và thiết bị sản xuất "
     "sạch hơn",
     "Thay thế 1 — tăng trưởng tài trợ nghiên cứu và thiết bị giúp mỗi "
     "đơn vị sản phẩm sạch hơn"),
    (2025, "de108", "completely_disagree", "body1",
     "g7_n28_de108_completely_disagree_body1_alternative",
     "Thay thế — ngoại giao thất bại nghiêm trọng từ trước thách thức nay",
     "Thay thế — hậu quả của ngoại giao thất bại đã nghiêm trọng từ "
     "lâu trước những thách thức toàn cầu ngày nay"),
]

CUES = [
    # (year, de, stance, body, route, slot, old cue, new cue)
    (2026, "de107", "negative", "body1", "editorial_2026_alternative",
     "b1_six_a_result", "involved live", "live near the service"),
    (2026, "de107", "positive", "body2", "editorial_2026_alternative",
     "b2_six_a_result", "involved live", "live near the service"),
    (2025, "de87", "default", "body2",
     "g7_n22_de87_body2_distinct_development",
     "b2g7_n22_de87_default_body2_distinct_4",
     "qualified worker living outside", "living outside a major city"),
    (2025, "de38", "largely_agree", "body2", "g7_n14_age_delay_2",
     "b2g7_n14_de38_largely_agree_body2_age_delay_2_s3",
     "general judgement outside",
     "judgement outside the driving environment"),
    (2025, "de38", "largely_disagree", "body1", "g7_n14_age_delay_2",
     "b1g7_n14_de38_largely_disagree_body1_age_delay_2_s3",
     "general judgement outside",
     "judgement outside the driving environment"),
    (2025, "de38", "completely_agree", "body1", "g7_n14_age_delay_2",
     "b1g7_n14_de38_completely_agree_body1_age_delay_2_s3",
     "general judgement outside",
     "judgement outside the driving environment"),
    (2026, "de118", "view_a_stronger", "body2", "alternative",
     "b2_six_a_branch", "bring neighbours past",
     "bring neighbours past the same bench"),
    (2026, "de118", "view_b_stronger", "body1", "alternative",
     "b1_six_a_branch", "bring neighbours past",
     "bring neighbours past the same bench"),
    (2026, "de118", "integrated", "body1", "alternative",
     "b1_six_a_branch", "bring neighbours past",
     "bring neighbours past the same bench"),
]

IDEAS = [
    # (year, de, stance, body, route, slot, old, new)
    (2026, "de101", "default", "body1", "editorial_2026_alternative",
     "b1_six_a_detail",
     "Cụ thể hóa: Xe và bảo trì cơ bản dù ít người trả tiền hơn cho "
     "mỗi chuyến",
     "Cụ thể hóa: Vẫn cần tài xế, xe và bảo trì cơ bản dù ít người "
     "trả tiền hơn cho mỗi chuyến"),
    (2025, "de8", "largely_agree", "body1", "g7_full_physical_capacity",
     "b1g7_de8_largely_agree_body1_g7_full_physical_capacity_3",
     "Cơ chế: sức bền và kỹ năng vận động",
     "Cơ chế: vận động thường xuyên giúp trẻ rèn sức bền và cải thiện "
     "kỹ năng vận động"),
    (2025, "de8", "largely_disagree", "body2",
     "g7_full_physical_capacity",
     "b2g7_de8_largely_disagree_body2_g7_full_physical_capacity_3",
     "Cơ chế: sức bền và kỹ năng vận động",
     "Cơ chế: vận động thường xuyên giúp trẻ rèn sức bền và cải thiện "
     "kỹ năng vận động"),
    (2025, "de9", "largely_agree", "body1", "g7_full_diversification",
     "b1s2", "Giới hạn khí hậu, đất và nguồn lực",
     "Nhiều nước khí hậu không phù hợp hoặc thiếu đất và nguồn lực để "
     "trồng đủ cây trồng dân số cần"),
    (2025, "de9", "largely_disagree", "body2", "g7_full_diversification",
     "b2s2", "Giới hạn khí hậu, đất và nguồn lực",
     "Nhiều nước khí hậu không phù hợp hoặc thiếu đất và nguồn lực để "
     "trồng đủ cây trồng dân số cần"),
    (2025, "de9", "completely_disagree", "body1",
     "g7_n23_de9_completely_disagree_body1_distinct_development",
     "b1s2", "Giới hạn khí hậu, đất và nguồn lực",
     "Nhiều nước khí hậu không phù hợp hoặc thiếu đất và nguồn lực để "
     "trồng đủ cây trồng dân số cần"),
    (2026, "de70", "largely_disagree", "body1",
     "editorial_2026_alternative", "b1_six_a_branch",
     "Cơ chế: nghỉ thỏa thuận trước với doanh nghiệp theo khả năng của đội",
     "Cơ chế: nhiều người cha vẫn ở nhà sau khi con sinh nhờ nghỉ thỏa "
     "thuận trước với doanh nghiệp theo khả năng của đội"),
    (2026, "de117", "completely_agree", "body2", "alternative", "b2s2",
     "Chương trình hành vi so với kiểm tra tuổi",
     "Chương trình thay đổi hành vi đòi hỏi người tham gia áp dụng "
     "liên tục, còn điều kiện tuổi kiểm tra ngay khi cấp bằng"),
    (2026, "de154", "disadvantages_outweigh", "body2",
     "editorial_2026_alternative", "b2s2",
     "Tác động từ hàng tỷ sản phẩm sản xuất/vận hành/thải bỏ",
     "Tác động môi trường đến từ hàng tỷ sản phẩm được sản xuất, vận "
     "hành và thải bỏ, không phải một món đơn lẻ"),
    (2026, "de154", "advantages_outweigh", "body1",
     "editorial_2026_alternative", "b1s2",
     "Tác động từ hàng tỷ sản phẩm sản xuất/vận hành/thải bỏ",
     "Tác động môi trường đến từ hàng tỷ sản phẩm được sản xuất, vận "
     "hành và thải bỏ, không phải một món đơn lẻ"),
]


def guards(data_by_year):
    # C03/C07: intro1 comparative markers absent from question only in
    # the hand-read faithful allowlist; de86 clean everywhere relevant.
    allow = {(2025, "de113"), (2026, "de85"), (2026, "de97"),
             (2026, "de112"), (2026, "de115"), (2026, "de124")}
    for year, data in data_by_year.items():
        for de, p in data.items():
            q = p["question"].lower()
            seen = set()
            for stance in p["stances"].values():
                en = stance["intro"]["intro1"]["en"]
                if en in seen:
                    continue
                seen.add(en)
                low = en.lower()
                hit = ((" than " in low and " than " not in q)
                       or ("mainly" in low and "mainly" not in q)
                       or ("outweigh" in low and "outweigh" not in q))
                assert not hit or (year, de) in allow, \
                    f"C03/C07 guard {year}/{de}: {en}"
    de86 = json.dumps(data_by_year[2026]["de86"], ensure_ascii=False)
    assert "more opportunities than problems" not in de86
    assert "nhiều cơ hội hơn vấn đề" not in de86
    vb = data_by_year[2026]["de86"]["stances"]["view_b_stronger"]
    vb_text = json.dumps(vb, ensure_ascii=False).lower()
    assert "outweigh" not in vb_text and "exceed the losses" not in vb_text
    for stance in data_by_year[2026]["de86"]["stances"].values():
        assert "mainly" not in stance["intro"]["intro1"]["en"].lower()
        assert "more business opportunities" in \
            stance["intro"]["intro1"]["en"]
    # C30: no confirmed fragment label remains on any alt route.
    old_labels = {row[5] for row in LABELS}
    # C28: no alt cue ends in a complement-taking preposition or is a
    # modifier+locative-verb fragment; fixed cues verbatim in EN.
    bad_end = {"outside", "near", "behind", "beside", "within",
               "across", "through", "into", "onto", "under", "over",
               "between", "among", "beyond", "against", "towards",
               "toward", "along", "around", "inside"}
    loc_verbs = {"live", "stay", "remain", "settle", "operate", "exist",
                  "occur", "happen", "sleep", "gather"}
    # C29: no confirmed fragment idea remains on any alt route.
    old_ideas = {row[6] for row in IDEAS}
    for year, data in data_by_year.items():
        for de, sid, body, route, label, records in alt_routes(data):
            assert label not in old_labels, f"C30 guard {year}/{de} {label}"
            for slot, rec in records.items():
                assert rec["idea"] not in old_ideas, \
                    f"C29 guard {year}/{de}/{sid}/{slot}"
                for cue in rec.get("words", []):
                    assert cue not in {row[6] for row in CUES}, \
                        f"C28 old cue {year}/{de}/{sid}/{slot}: {cue!r}"
                    words = cue.lower().split()
                    # REOPEN4 C28: "leaving slower learners
                    # behind" is complete (behind = adverb
                    # particle), not a severed preposition.
                    # REOPEN5 C28: "starts to fall behind"
                    # likewise (fall behind = lag, completed).
                    assert cue in ("leaving slower learners behind",
                                   "starts to fall behind") \
                        or words[-1].strip(",.;:") not in bad_end, \
                        f"C28 guard {year}/{de}/{sid}/{slot}: {cue!r}"
                    assert not (len(words) >= 2
                                and re.search(r"(ed|en|ing)$", words[-2])
                                and words[-1] in loc_verbs), \
                        f"C28 guard {year}/{de}/{sid}/{slot}: {cue!r}"
    for year, de, sid, body, route, slot, _old, new in CUES:
        rec = data_by_year[year][de]["stances"][sid][body][route][slot]
        assert new in rec["words"] and new.lower() in rec["en"].lower(), \
            f"C28 fixed cue missing {year}/{de}/{sid}/{slot}"
    de101 = data_by_year[2026]["de101"]["stances"]["default"]["body1"][
        "editorial_2026_alternative"]["b1_six_a_detail"]["idea"]
    assert "tài xế" in de101 and "Vẫn cần" in de101


def main():
    data = {2025: load(2025), 2026: load(2026)}
    fix_de86(data[2026])
    for year, de, sid, body, route, old, new in LABELS:
        labels = data[year][de]["stances"][sid]["route_labels"][body]
        set_field(labels, route, old, new,
                  f"{year}/{de}/{sid}/{body}/label")
    for year, de, sid, body, route, slot, old, new in CUES:
        rec = data[year][de]["stances"][sid][body][route][slot]
        words = list(rec["words"])
        if new in words:
            assert old not in words
            continue
        assert old in words, f"cue not found {year}/{de}/{sid}/{slot}"
        words[words.index(old)] = new
        rec["words"] = words
        changed.append(f"{year}/{de}/{sid}/{body}/{route}/{slot}.words")
    for year, de, sid, body, route, slot, old, new in IDEAS:
        rec = data[year][de]["stances"][sid][body][route][slot]
        set_field(rec, "idea", old, new,
                  f"{year}/{de}/{sid}/{body}/{route}/{slot}")
    guards(data)
    for year in (2025, 2026):
        save(year, data[year])
    print(f"reopen_source: {len(changed)} fields changed; guards pass")
    for item in changed:
        print(" ", item)
    return 0


if __name__ == "__main__":
    sys.exit(main())
