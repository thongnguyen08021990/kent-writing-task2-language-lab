#!/usr/bin/env python3
"""Class-closure slice S25 - 2025 source only (2025.json), base a1362dc.
Owner: "Xac nhan, cu xu ly repo Language Lab tiep di".
Method: freeze classes C01-C11+C28-C31, scan whole 2025 corpus per class,
hand-read all candidates, hand-edit confirmed only. Every replacement string
below is hand-written; scans only nominated candidates (scratch
~/workspace/.closure-s25/). Exact-keyed by path + exact old value.
Idempotent: rerun = 0 changes. No commit/merge/deploy, no 2026/overlay/JS.

Confirmed fixes:
- C06 de54 view_a_stronger intro2/conclusion VI degree: EN "largely
  positive" was "nhin chung tich cuc" (on-balance softening) -> "phan lon
  la tich cuc", matching body copies. VI+idea, 2 records.
- C07 de113 intro1 (x4 stances): bare proposition copied from question, no
  attribution -> attributed paraphrase. EN/VI/idea/words/structure.
- C28 cue fragments: 43 cue edits (21 governed-complement + 22 list-tail /
  ditransitive-object / garbled). New cue = complete learnable phrase,
  exact substring of EN.
- C30 label gist: 7 labels (fragment gists de33 x2, de89 x2, de30, de62;
  meta prefix de113 alt).
All other classes: 0 confirmed after hand-read (see final report).
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "2025.json"
data = json.loads(SRC.read_text(encoding="utf-8"))
changes = []

def rec(de, stance, path):
    node = data[de]["stances"][stance]
    for k in path.strip("/").split("/"):
        node = node[k]
    return node

# --- record edits: (de, stance, path, exact old EN, {field: new}) ---
OLD113 = ("Spending public money on promoting a healthy lifestyle in order to "
          "prevent illness is more important than spending it on the treatment "
          "of people who are already ill.")
NEW113 = {
    "en": ("It is sometimes argued that public money should be spent mainly on "
           "promoting a healthy lifestyle to prevent illness rather than on "
           "treating people who are already ill."),
    "vi": ("Đôi khi người ta cho rằng tiền công nên được chi chủ yếu cho việc "
           "khuyến khích lối sống lành mạnh để phòng bệnh thay vì cho điều trị "
           "người đã mắc bệnh."),
    "idea": ("Diễn đạt lại đề: có ý kiến cho rằng tiền công nên chi chủ yếu cho "
             "khuyến khích lối sống lành mạnh để phòng bệnh thay vì điều trị "
             "người đã bệnh"),
    "words": ["promoting a healthy lifestyle",
              "treating people who are already ill"],
    # Integrator: gerunds literal so masked fillers are plain
    # NPs (structureCollapse guard flags -ing inside a slot).
    "structure": ("It is sometimes argued that public money should be spent "
                  "mainly on promoting [nội dung] to prevent illness "
                  "rather than on treating [nội dung]."),
}
RECORD_EDITS = [
    (de, st, "/intro/intro1", OLD113, NEW113)
    for de, st in [("de113", s) for s in
                   ("largely_agree", "largely_disagree",
                    "completely_agree", "completely_disagree")]
] + [
    ("de54", "view_a_stronger", "/intro/intro2",
     "While some argue that increasing global contact threatens unique cultural "
     "traditions and accelerates the loss of national identity, I firmly believe "
     "that increased business and cultural contact is largely positive because "
     "it enriches societies and creates new opportunities.",
     {"vi": ("Dù một số người cho rằng tiếp xúc toàn cầu tăng lên đe dọa truyền "
             "thống riêng và đẩy nhanh sự mai một bản sắc quốc gia, tôi tin chắc "
             "giao lưu thương mại và văn hóa phần lớn là tích cực vì làm phong "
             "phú xã hội và tạo cơ hội mới."),
      "idea": ("Lập trường của bài: Dù một số người cho rằng tiếp xúc toàn cầu "
               "tăng lên đe dọa truyền thống riêng và đẩy nhanh sự mai một bản "
               "sắc quốc gia, tôi tin giao lưu thương mại và văn hóa phần lớn "
               "là tích cực vì làm phong phú xã hội và tạo cơ hội mới")}),
    ("de54", "view_a_stronger", "/conclusion/conclusion",
     "On balance, increasing business and cultural contact is largely positive "
     "because it fosters understanding, innovation, and economic growth, even "
     "though cultural homogenisation is a genuine concern.",
     {"vi": ("Xét tổng thể, giao lưu thương mại và văn hóa tăng lên phần lớn là "
             "tích cực vì thúc đẩy hiểu biết, đổi mới và tăng trưởng kinh tế, dù "
             "nguy cơ đồng nhất hóa văn hóa là có thật."),
      "idea": ("Giao lưu thương mại và văn hóa tăng lên phần lớn là tích cực vì "
               "thúc đẩy hiểu biết, đổi mới và tăng trưởng kinh tế, dù nguy cơ "
               "đồng nhất hóa văn hóa là có thật")}),
]

for de, st, path, old_en, fields in RECORD_EDITS:
    r = rec(de, st, path)
    if r["en"] == fields.get("en", old_en) and all(r.get(k) == v for k, v in fields.items()):
        continue  # already applied
    assert r["en"] in (old_en, fields.get("en", old_en)), \
        f"EN mismatch {de} {st} {path}: {r['en']!r}"
    for k, v in fields.items():
        if r.get(k) != v:
            changes.append(f"record {de} {st} {path} {k}")
            r[k] = v

# --- cue edits: (de, stance, path, old cue, new cue) ---
CUE_EDITS = [
    # governed-complement fragments (21)
    ("de8", "largely_disagree", "/intro/intro2", "slight, temporary increase", "slight, temporary increase in study time"),
    ("de8", "largely_disagree", "/conclusion/conclusion", "slight, temporary increase", "slight, temporary increase in study time"),
    ("de12", "largely_agree", "/body1/g7_full_market_entry/b1g7_de12_largely_agree_body1_g7_full_market_entry_4", "a chance", "a chance to switch"),
    ("de32", "completely_disagree", "/body2/g7_n15_audience_1/b2g7_n15_de32_completely_disagree_body2_audience_1_s5", "potentially increasing interest", "potentially increasing interest in future matches"),
    ("de33", "largely_disagree", "/body2/primary/b2s1", "remain essential", "remain essential for navigating modern life"),
    ("de33", "largely_disagree", "/intro/intro2", "remain essential", "remain essential for navigating modern life"),
    ("de41", "view_b_stronger", "/body1/g7_10_alt/b1s3_alt", "foster lifelong interest", "foster lifelong interest in culture and history"),
    ("de47", "view_a_stronger", "/body1/primary/b1s2", "massive public spending", "massive public spending on stadiums, security, and infrastructure"),
    ("de50", "integrated", "/intro/intro2", "remain available for sustained reading, preservation and readers who benefit", "remain available for sustained reading, preservation and readers who benefit from a physical format"),
    ("de59", "largely_disagree", "/body1/primary/b1s3", "public interest", "public interest in history"),
    ("de73", "completely_agree", "/body2/alternative/b2alternative_followup_v22", "practical need", "practical need for it"),
    ("de77", "largely_agree", "/body2/g7_n19_77_zoning/b2g7_n19_de77_largely_agree_b2_77_zoning_s5", "change gives multiple builders the chance", "gives multiple builders the chance to add homes"),
    ("de78", "largely_agree", "/intro/intro2", "losing the ability", "losing the ability to communicate face to face"),
    ("de78", "largely_agree", "/conclusion/conclusion", "losing the ability", "losing the ability to communicate face to face"),
    ("de81", "view_a_stronger", "/body2/g7_n27_de81_view_a_stronger_body2_alternative/b2g7_n27_de81_view_a_stronger_body2_alt_s4", "without cutting spending", "without cutting spending on other essentials"),
    ("de83", "largely_agree", "/body1/primary/b1s3", "without giving the viewer a reason to pay", "without giving the viewer a reason to pay for the product"),
    ("de95", "largely_agree", "/intro/intro2", "largely agree that they are not essential", "not essential for a long and healthy life"),
    ("de95", "completely_agree", "/intro/intro2", "not essential", "not essential for living a long and healthy life"),
    ("de95", "completely_agree", "/conclusion/conclusion", "not essential", "not essential for a long and healthy life"),
    ("de108", "completely_disagree", "/body1/primary/b1s4", "mistakes a change", "mistakes a change in the problems for a change in what was at stake"),
    ("de113", "largely_disagree", "/body2/g7_9_alt/b2s1", "timely care", "timely care for people already ill"),
    # list-tail / ditransitive-object / garbled (22)
    ("de17", "largely_agree", "/intro/intro2", "should provide sports", "provide sports and social facilities"),
    ("de17", "largely_agree", "/body2/primary/b2s1", "should provide community sports", "provide community sports and social facilities"),
    ("de17", "largely_agree", "/body2/g7_full_shared_use/b2s1", "should provide community sports", "provide community sports and social facilities"),
    ("de17", "largely_agree", "/conclusion/conclusion", "should provide community sports", "provide community sports and social facilities"),
    ("de17", "completely_agree", "/body1/primary/b1s1", "should provide community sports", "provide community sports and social facilities"),
    ("de17", "completely_agree", "/body1/g7_n24_de17_completely_agree_body1_distinct_development/b1s1", "should provide community sports", "provide community sports and social facilities"),
    ("de51", "default", "/body1/primary/b1s5", "offer throughout the week", "same limited-time offer throughout the week"),
    ("de71", "completely_agree", "/body2/rail_demand_illustration_2025/b2depth2025_b3_rail_demand_illustration_2025", "giving operators firmer grounds to add", "giving operators firmer grounds to add departures or upgrade capacity"),
    ("de77", "largely_agree", "/body1/primary/b1s5", "the contractor pouring the concrete is not", "the contractor pouring the concrete"),
    ("de1", "integrated", "/body1/alternative/b1g7_a3_route_example_alternative", "exchange student informed questions", "ask an exchange student informed questions"),
    ("de68", "default", "/body2/g7_13_alt/b2g7_13_de68_default_body2_g7_13_alt_s3", "Rehabilitation services should identify", "identify health, addiction and housing needs"),
    ("de48", "integrated", "/intro/intro2", "governments must ensure", "ensure citizens have access to healthy food and lifestyles"),
    ("de77", "largely_agree", "/intro/intro2", "only government action can solve", "only government action can solve the housing shortage"),
    ("de77", "largely_agree", "/conclusion/conclusion", "only government action can solve", "only government action can solve city housing shortages"),
    ("de92", "default", "/body1/primary/b1s1", "growth of online shopping has brought clear benefits", "growth of online shopping has brought clear benefits to consumers"),
    ("de92", "default", "/body1/g7_n20_de92_price_comparison/b1s1", "growth of online shopping has brought clear benefits", "growth of online shopping has brought clear benefits to consumers"),
    ("de92", "default", "/body1/g7_n20_de92_niche_access/b1s1", "growth of online shopping has brought clear benefits", "growth of online shopping has brought clear benefits to consumers"),
    ("de61", "completely_disagree", "/intro/intro2", "have a job", "have a job one does not enjoy"),
    ("de97", "largely_agree", "/intro/intro1", "Schooling should continue", "Schooling should continue for everyone until they turn eighteen"),
    ("de97", "largely_disagree", "/intro/intro1", "Schooling should continue", "Schooling should continue for everyone until they turn eighteen"),
    ("de97", "completely_agree", "/intro/intro1", "Schooling should continue", "Schooling should continue for everyone until they turn eighteen"),
    ("de97", "completely_disagree", "/intro/intro1", "Schooling should continue", "Schooling should continue for everyone until they turn eighteen"),
]

for de, st, path, old, new in CUE_EDITS:
    r = rec(de, st, path)
    assert new.lower() in r["en"].lower(), f"new cue not in EN {de} {st} {path}: {new!r}"
    if new in r["words"] and old not in r["words"]:
        continue
    assert old in r["words"], f"old cue missing {de} {st} {path}: {old!r} words={r['words']}"
    r["words"] = [new if w == old else w for w in r["words"]]
    changes.append(f"cue {de} {st} {path}: {old!r} -> {new!r}")

# --- label edits: (de, stance, body, route, exact old, new) ---
LABEL_EDITS = [
    ("de33", "largely_agree", "body2", "primary",
     "Chính — trong các xã hội thay đổi nhanh chóng",
     "Chính — một số quan niệm truyền thống của thế hệ lớn tuổi đã lỗi thời, thậm chí phản tác dụng trong bối cảnh hiện đại"),
    ("de33", "largely_disagree", "body1", "primary",
     "Chính — trong các xã hội thay đổi nhanh chóng",
     "Chính — một số quan niệm truyền thống của thế hệ lớn tuổi đã lỗi thời, thậm chí phản tác dụng trong bối cảnh hiện đại"),
    ("de89", "view_a_stronger", "body1", "primary",
     "Chính — ở các vùng ngoại ô phát triển nhanh",
     "Chính — xây thêm đường là cách tốt nhất giảm ùn tắc vì tăng sức chứa nơi tuyến hiện có quá tải"),
    ("de89", "integrated", "body2", "primary",
     "Chính — ở các vùng ngoại ô phát triển nhanh",
     "Chính — xây thêm đường là cách tốt nhất giảm ùn tắc vì tăng sức chứa nơi tuyến hiện có quá tải"),
    ("de30", "default", "body2", "primary",
     "Chính — cho mọi học sinh cơ hội thử cả khoa học",
     "Chính — cần chủ động thách thức định kiến giới hạn tiềm năng và công bằng, đồng thời tôn trọng lựa chọn tự do của học sinh"),
    ("de62", "default", "body1", "primary",
     "Chính — hiệu quả chỉ khi người tham gia đã học",
     "Chính — ngôn ngữ quốc tế dùng rộng rãi có thể giảm rào cản giao tiếp và hỗ trợ hợp tác"),
    ("de113", "largely_agree", "body2", "g7_9_alt",
     "Thay thế — luận điểm chính: Quan trọng hơn, chương trình dinh dưỡng và vận động có bằng chứng tốt có thể giảm một phần gánh nặng bệnh tật và những đợt điều trị có thể tránh được",
     "Thay thế — chương trình dinh dưỡng và vận động có bằng chứng tốt có thể giảm một phần gánh nặng bệnh tật và những đợt điều trị có thể tránh được"),
]

for de, st, body, route, old, new in LABEL_EDITS:
    labels = data[de]["stances"][st]["route_labels"][body]
    if labels[route] == new:
        continue
    assert labels[route] == old, f"label mismatch {de} {st} {body}/{route}: {labels[route]!r}"
    labels[route] = new
    changes.append(f"label {de} {st} {body}/{route}")

# global cue containment assert
def walk(obj):
    if isinstance(obj, dict):
        if "en" in obj and "words" in obj:
            for w in obj["words"]:
                assert w.lower() in obj["en"].lower(), f"cue not in EN: {w!r} / {obj['en']!r}"
        for v in obj.values():
            walk(v)
walk(data)

if "--check" in sys.argv:
    # Guard mode (wired into check.js): no write; any pending
    # hand edit means the class closure regressed.
    print(f"closure_s25 --check: {len(changes)} pending changes")
    for c in changes:
        print(" ", c)
    sys.exit(1 if changes else 0)
if changes:
    SRC.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{len(changes)} changes")
for c in changes:
    print(" ", c)
sys.exit(0)
