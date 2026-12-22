#!/usr/bin/env python3
"""Round-20 (audit round 14) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json.
No language-lab.js/index/docs, no commit. check.js guards match.

2025: de41 alt enjoyable; de76/de85 tab1 questions; de3 skills;
de5 household goods; de11 zero-tax ownership; de51 revenue
antecedent; de58 airtime/uplifting; de82 vi lead; de93 vi meet
needs; de61 completely condition; de22 all/better body.
2026: de50 ban not restriction; de125 entirely bad; de101 tab1
note/questions.
Tab2: de74 succeed condition; de50 physical gloss; minors
imprisonment superlative, company vi, deterring, school-leavers,
de90, stricter, CSR, de46, essential access, varied, stable
demand, POS countability corpus.
Alt: de111 pressures outside alt; de1 structure wrong; meta
structure corpus replaced with actual sentence frames (52 sampled
meta structures; every meta-label placeholder in source/
handwriting/academic slots+tab3 formula).
Tab3: 2025 de28 b2s3 limitation -> contrast (So sanh title,
However contrast modifier) in source + academic data.
Idempotent: exact-match/phrase edits no-op once applied; meta
frame generator finds no meta labels on re-run; corpus rules
(tab4 rebuild, truncated cue/idea, attestation, IPA, POS) find
nothing on re-run.

Run: python3 fix/round20_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && python3 fix/round16_blocking.py \
  && python3 fix/round17_blocking.py \
  && python3 fix/round18_blocking.py \
  && python3 fix/round19_blocking.py \
  && python3 fix/round20_blocking.py && node check.js
(round20 last so its propositions/tab3 data/meta frames see final
slot sentences after cloze regeneration. Round8 omitted: it can
write lab-topics.js.)
"""
import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {2025: json.loads((ROOT / "2025.json").read_text(encoding="utf-8")),
       2026: json.loads((ROOT / "2026.json").read_text(encoding="utf-8"))}
ACAD = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))
PROMPTS = {(p["year"], p["id"]): p for p in ACAD["prompts"]}
HAND = json.loads((ROOT / "handwriting.json").read_text(encoding="utf-8"))

counts = collections.Counter()
touched = []
tab4_pairs = {}
positions = {}
labels = {}
rebuild_tab4 = set()
missing = []


def bump(k, n=1):
    counts[k] += n


def add_pair(year, de, old, new):
    if old and new and old != new:
        tab4_pairs.setdefault((year, de), []).append((old, new))


def rec(year, de, stance, section, route, slot):
    sv = SRC[year][de]["stances"][stance]
    if section in ("intro", "conclusion"):
        return sv[section][slot]
    return sv[section][route][slot]


def set_rec(year, de, stance, section, route, slot, en=None, vi=None,
            idea=None, words=None, structure=None, title=None):
    r = rec(year, de, stance, section, route, slot)
    if (en is None or r["en"] == en) \
            and (vi is None or r["vi"] == vi) \
            and (idea is None or r["idea"] == idea) \
            and (words is None or r["words"] == words) \
            and (structure is None or r.get("structure") == structure) \
            and (title is None or r.get("title") == title):
        return r
    old_vi = r["vi"]
    if en is not None:
        r["en"] = en
    if vi is not None:
        r["vi"] = vi
    if title is not None:
        r["title"] = title
    if idea is not None:
        r["idea"] = idea
    elif vi is not None:
        if old_vi.rstrip(".") in r["idea"] and old_vi != vi:
            r["idea"] = r["idea"].replace(old_vi.rstrip("."),
                                          vi.rstrip("."))
        else:
            r["idea"] = f"{r.get('title', 'Ý')}: {vi.rstrip('.')}"
    if words is not None:
        r["words"] = words
    else:
        r["words"] = [w for w in r["words"]
                      if w.lower() in r["en"].lower()]
        if not r["words"]:
            tail = re.sub(r"[^A-Za-z' -]", "", r["en"]).split()
            r["words"] = [" ".join(tail[-2:])]
    if structure is not None:
        r["structure"] = structure
    else:
        m = re.search(r"cụm then chốt: (.+)\.$", r.get("structure", ""))
        if m and m.group(1).lower() not in r["en"].lower() \
                and r["words"]:
            r["structure"] = r["structure"].replace(
                f"cụm then chốt: {m.group(1)}.",
                f"cụm then chốt: {r['words'][0]}.")
    for w in r["words"]:
        assert w.lower() in r["en"].lower(), (year, de, stance, slot, w,
                                              r["en"])
    assert r["idea"] != r["vi"], (year, de, stance, slot)
    touched.append((year, de, stance, section, route, slot))
    if vi is not None and vi != old_vi:
        add_pair(year, de, old_vi.rstrip("."), vi.rstrip("."))
        if old_vi.rstrip("."):
            add_pair(year, de,
                     old_vi.rstrip(".")[0].lower()
                     + old_vi.rstrip(".")[1:],
                     vi.rstrip(".")[0].lower() + vi.rstrip(".")[1:])
    bump("records")
    return r


def all_records(year, de, stances=None):
    out = []
    for stance, sv in SRC[year][de]["stances"].items():
        if stances and stance not in stances:
            continue
        for section in ("intro", "body1", "body2", "conclusion"):
            if section not in sv:
                continue
            if section in ("intro", "conclusion"):
                for slot in sv[section]:
                    out.append((stance, section, None, slot))
            else:
                for route, slots in sv[section].items():
                    if isinstance(slots, dict):
                        for slot in slots:
                            out.append((stance, section, route, slot))
    return out


def replace_matching(year, de, old_en, en=None, vi=None, idea=None,
                     words=None, structure=None, stances=None,
                     also_old=()):
    n = 0
    for stance, section, route, slot in all_records(year, de, stances):
        r0 = rec(year, de, stance, section, route, slot)
        if r0["en"] == old_en or r0["en"] in also_old:
            before = json.dumps(r0, ensure_ascii=False, sort_keys=True)
            set_rec(year, de, stance, section, route, slot, en=en, vi=vi,
                    idea=idea, words=words, structure=structure)
            if json.dumps(r0, ensure_ascii=False,
                          sort_keys=True) != before:
                n += 1
    if n:
        bump(f"replace:{year}{de}", n)
    elif en is not None and not any(
            rec(year, de, s, sec, rt, sl)["en"] == en
            for s, sec, rt, sl in all_records(year, de, stances)):
        missing.append((year, de, old_en[:90]))
    return n


def phrase_replace(year, de, en_pairs=(), vi_pairs=(), stances=None):
    for stance, section, route, slot in all_records(year, de, stances):
        r = rec(year, de, stance, section, route, slot)
        en, vi, idea = r["en"], r["vi"], r["idea"]
        for a, b in en_pairs:
            en = en.replace(a, b)
        for a, b in vi_pairs:
            vi = vi.replace(a, b)
            idea = idea.replace(a, b)
        if en != r["en"] or vi != r["vi"] or idea != r["idea"]:
            set_rec(year, de, stance, section, route, slot,
                    en=en if en != r["en"] else None,
                    vi=vi if vi != r["vi"] else None,
                    idea=idea if idea != r["idea"] else None)


def set_position(year, de, stance, pos=None, label=None, rebuild=False):
    if pos is not None:
        positions[(year, de, stance)] = pos
    if label is not None:
        labels[(year, de, stance)] = label
    if rebuild:
        rebuild_tab4.add((year, de, stance))


def rebuild(year, de, *stances):
    for sid in stances or tuple(SRC[year][de]["stances"]):
        set_position(year, de, sid, rebuild=True)


def route_label(year, de, stance, section, route, label):
    rl = SRC[year][de]["stances"][stance].setdefault("route_labels", {})
    sec = rl.setdefault(section, {})
    if sec.get(route) != label:
        sec[route] = label
        bump("route_labels")


def tab1(year, de, idx, en=None, vi=None, note=None):
    t = PROMPTS[(year, de)]["tab1_paraphrase"]["paraphrases"][idx]
    for k, v in (("en", en), ("vi", vi), ("note", note)):
        if v is not None and t[k] != v:
            t[k] = v
            bump("tab1")


def vocab(year, de, idx, en=None, vi=None, **fields):
    v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    if en is not None and v["example_en"] != en:
        v["example_en"] = en
        bump("vocab_en")
    if vi is not None and v["example_vi"] != vi:
        v["example_vi"] = vi
        bump("vocab_vi")
    for k, val in fields.items():
        if v.get(k) != val:
            v[k] = val
            bump(f"vocab_{k}")


def V(year, de, idx1, gloss=None, **kw):
    vocab(year, de, idx1 - 1, **kw)
    if gloss is not None:
        v = PROMPTS[(year, de)]["tab2_vocabulary"][idx1 - 1]
        if v["vi"] != gloss:
            v["vi"] = gloss
            bump("vocab_gloss")


def idea_replace(year, de, old_idea, new_idea, stances=None):
    for stance, section, route, slot in all_records(year, de, stances):
        r = rec(year, de, stance, section, route, slot)
        if r["idea"] == old_idea:
            r["idea"] = new_idea
            touched.append((year, de, stance, section, route, slot))
            bump("idea_exact")




# --- extra helpers -------------------------------------------------
def tab1_list(year, de, field, idx, text):
    lst = PROMPTS[(year, de)]["tab1_paraphrase"][field]
    if lst[idx] != text:
        lst[idx] = text
        bump("tab1_list")


def pair_edit(year, de, **fields):
    pair = PROMPTS[(year, de)].get("topic_pair_correction")
    if not pair:
        missing.append(("pair", year, de))
        return
    for k, v in fields.items():
        if pair.get(k) != v:
            pair[k] = v
            bump("pair_" + k)


def route_label_phrase(year, de, pairs):
    for sv in SRC[year][de]["stances"].values():
        for sec in sv.get("route_labels", {}).values():
            for route, label in list(sec.items()):
                new = label
                for a, b in pairs:
                    new = new.replace(a, b)
                if new != label:
                    sec[route] = new
                    bump("route_label_phrase")


def structure_replace(year, de, old_struct, new_struct):
    for stance, section, route, slot in all_records(year, de):
        r = rec(year, de, stance, section, route, slot)
        if r.get("structure") == old_struct:
            r["structure"] = new_struct
            touched.append((year, de, stance, section, route, slot))
            bump("structure_exact")


# =====================================================================

# =====================================================================
# 2025 BLOCKING
# =====================================================================
# de41 alt enjoyable: view_a alt route slid into "make learning
# enjoyable" (education-first) + lifelong interest in culture/history.
# Entertainment view keeps benefits in visits/return frame.
replace_matching(
    2025, "de41",
    "Interactive exhibits, multimedia displays, and hands-on activities can make learning more enjoyable and memorable for visitors of all ages.",
    en="Interactive exhibits, multimedia displays and hands-on activities can make a visit itself enjoyable and memorable enough for visitors of all ages to return.",
    vi="Trưng bày tương tác, màn hình đa phương tiện và hoạt động trải nghiệm có thể làm chính chuyến thăm thú vị và đáng nhớ đủ để khách ở mọi lứa tuổi quay lại.",
    idea="Giải trí: chuyến thăm thú vị, đáng nhớ, khách quay lại",
    words=["make a visit itself enjoyable", "return"],
    stances={"view_a_stronger"})
replace_matching(
    2025, "de41",
    "Entertainment-oriented museums also appeal to families and children, helping foster lifelong interest in culture and history.",
    en="Entertainment-oriented museums also appeal to families and children, giving them a reason to spend time there and come back together.",
    vi="Bảo tàng hướng tới giải trí cũng hấp dẫn gia đình và trẻ em, cho họ lý do dành thời gian ở đó và cùng quay lại.",
    idea="Giải trí hấp dẫn gia đình, trẻ em quay lại",
    words=["Entertainment-oriented museums", "come back together"],
    stances={"view_a_stronger"})

# de76/de85 tab1 questions: paraphrases dropped the second question
# while notes claimed both were kept.
tab1(2025, "de76", 0,
     en="Businesses use various methods to increase their sales; what are those methods, and which one is the most effective?",
     vi="Doanh nghiệp dùng nhiều cách để tăng doanh số; đó là những cách nào, và cách nào hiệu quả nhất?",
     note="Giữ cả hai câu hỏi: liệt kê các cách (số nhiều) rồi chọn một cách hiệu quả nhất.")
tab1(2025, "de76", 1,
     en="Companies try to sell more through discounts, loyalty programmes, wider distribution and advertising; which of these methods is the most effective?",
     vi="Các công ty cố bán nhiều hơn bằng giảm giá, chương trình khách hàng thân thiết, mở rộng phân phối và quảng cáo; trong các cách này, cách nào hiệu quả nhất?",
     note="Danh sách phải khớp các cách Thân bài 1 triển khai và câu hỏi which one phải được giữ nguyên.")
tab1(2025, "de85", 0,
     en="Although education is more widely available, many adults still cannot read or write; in what ways are they disadvantaged, and what can governments do to help them?",
     vi="Dù giáo dục phổ biến hơn, nhiều người lớn vẫn không đọc hoặc viết được; họ chịu bất lợi theo những cách nào, và chính phủ có thể làm gì để giúp họ?",
     note="Giữ despite better access và cả hai câu hỏi: bất lợi (số nhiều) và hành động của chính phủ.")
tab1(2025, "de85", 1,
     en="Many adults remain unable to read or write despite improved access to education; what disadvantages does this cause them, and how can governments help?",
     vi="Nhiều người lớn vẫn không đọc hoặc viết được dù tiếp cận giáo dục đã cải thiện; điều này gây cho họ những bất lợi nào, và chính phủ có thể giúp bằng cách nào?",
     note="Disadvantages phải cụ thể hoá ở Thân bài 1, giải pháp của chính phủ ở Thân bài 2 khớp bất lợi đó.")

# de3 skills: tab1 P1 dropped skills; P0 vi did not match en.
tab1(2025, "de3", 0,
     vi="Người ta cho rằng chi tiêu công nên ưu tiên kỹ năng thực tiễn và đào tạo nghề hơn giáo dục đại học.",
     note="Giữ skills, for practical work và so sánh spend more than; vi khớp It is argued/public spending.")
tab1(2025, "de3", 1,
     en="It is argued that public spending should favour skills and vocational training for practical jobs over university education.",
     vi="Người ta cho rằng chi tiêu công nên ưu tiên kỹ năng và đào tạo nghề cho công việc thực tiễn hơn giáo dục đại học.",
     note="Favour...over giữ so sánh ưu tiên và giữ cả skills lẫn vocational training; không nói cắt hết ngân sách đại học.")

# de5 household goods: narrowed to domestic appliances / Households;
# time-saving claimed for all household goods.
tab1(2025, "de5", 0,
     en="In many countries, people are buying a wider and wider range of household goods, such as televisions, microwave ovens and rice cookers.",
     vi="Ở nhiều quốc gia, người dân đang mua ngày càng nhiều loại đồ dùng gia đình khác nhau, chẳng hạn tivi, lò vi sóng và nồi cơm điện.",
     note="Giữ people, increasingly wide range (wider and wider), household goods (rộng hơn domestic appliances) và ví dụ của đề; không chép nguyên văn đề.")
replace_matching(
    2025, "de5",
    "Households in many countries are purchasing a growing variety of domestic appliances, from televisions to microwave ovens and rice cookers.",
    also_old=("In many countries, people are buying an increasingly wide range of household goods, such as televisions, microwave ovens and rice cookers.",),
    en="In many countries, people are purchasing an increasingly wide range of household goods, including televisions, microwave ovens and rice cookers.",
    vi="Ở nhiều quốc gia, người dân đang mua ngày càng nhiều loại đồ dùng gia đình khác nhau, chẳng hạn tivi, lò vi sóng và nồi cơm điện.",
    idea="Diễn đạt lại đề: người dân mua ngày càng nhiều loại đồ dùng gia đình",
    words=["household goods", "increasingly wide range"])
phrase_replace(
    2025, "de5",
    en_pairs=[
        ("Modern appliances save significant time and effort, allowing families to focus on work and personal development.",
         "Many of these goods, such as modern appliances, can save significant time and effort, allowing families to focus on work and personal development."),
        ("On balance, the convenience and time savings created by household goods make this largely a positive development, although excessive consumption can encourage materialism.",
         "On balance, the convenience and time savings that many household goods provide make this largely a positive development, although excessive consumption can encourage materialism."),
        ("While this trend may raise concerns about overconsumption, I believe it is largely a positive development because it improves living standards and saves time for modern families.",
         "While this trend may raise concerns about overconsumption, I believe it is largely a positive development because many such goods improve living standards and can save families time."),
    ],
    vi_pairs=[
        ("Các thiết bị hiện đại tiết kiệm đáng kể thời gian và công sức, cho phép các gia đình tập trung vào công việc và phát triển cá nhân.",
         "Nhiều đồ dùng trong số này, chẳng hạn các thiết bị hiện đại, có thể tiết kiệm đáng kể thời gian và công sức, cho phép các gia đình tập trung vào công việc và phát triển cá nhân."),
        ("sự tiện lợi và thời gian tiết kiệm được nhờ đồ gia dụng khiến đây",
         "sự tiện lợi và thời gian tiết kiệm mà nhiều đồ gia dụng mang lại khiến đây"),
        ("vì cải thiện mức sống và tiết kiệm thời gian cho các gia đình hiện đại",
         "vì nhiều đồ dùng như vậy cải thiện mức sống và có thể tiết kiệm thời gian cho gia đình"),
    ])

# de11 zero tax ownership: disagree body presented low taxes on high
# earners + unattributed ownership perspective/example; agree lead
# narrowed to people who work hard.
replace_matching(
    2025, "de11",
    "Supporters of low taxes on high earners argue that people who work hard deserve to keep the full rewards of their labour.",
    en="Supporters of zero tax argue that people should keep all the money they earn and pay no tax to the state, because their earnings belong to them.",
    vi="Người ủng hộ miễn thuế hoàn toàn cho rằng mọi người nên giữ toàn bộ số tiền mình kiếm được và không đóng thuế cho nhà nước, vì thu nhập thuộc về chính họ.",
    idea="Quan điểm zero tax: giữ toàn bộ thu nhập vì thuộc về người kiếm tiền",
    words=["Supporters of zero tax", "keep all the money they earn",
           "earnings belong to them"],
    stances={"disagree"})
replace_matching(
    2025, "de11",
    "From this perspective, allowing citizens to retain their earnings protects their choice over spending and contributions.",
    en="On this ownership view, allowing citizens to retain all their earnings protects their choice over spending and contributions.",
    vi="Theo quan điểm quyền sở hữu này, cho phép công dân giữ toàn bộ thu nhập bảo vệ quyền lựa chọn của họ về chi tiêu và đóng góp.",
    idea="Quan điểm sở hữu: giữ toàn bộ thu nhập, tự chọn chi tiêu/đóng góp",
    words=["ownership view", "retain all their earnings"],
    stances={"disagree"})
replace_matching(
    2025, "de11",
    "For example, a freelance electrician who keeps the full fee for a job can decide for themselves whether to spend it on new equipment or save it for a quiet month, rather than having part of it taken in tax.",
    en="For example, on their view, a freelance electrician who keeps the full fee for a job can decide for themselves whether to spend it on new equipment or save it for a quiet month, rather than having part of it taken in tax.",
    vi="Ví dụ, theo quan điểm của họ, một thợ điện tự do giữ toàn bộ tiền công của một công việc có thể tự quyết định chi cho thiết bị mới hay để dành cho tháng ít việc, thay vì bị lấy đi một phần dưới dạng thuế.",
    idea="Minh họa zero tax: giữ toàn bộ tiền công và tự quyết định",
    words=["keeps the full fee for a job", "save it for a quiet month"],
    stances={"disagree"})
replace_matching(
    2025, "de11",
    "People who work hard deserve to keep the full rewards of their labour.",
    en="People should keep all the money they earn because their earnings belong to them, not to the state.",
    vi="Mọi người nên giữ toàn bộ số tiền mình kiếm được vì thu nhập thuộc về chính họ, không thuộc về nhà nước.",
    idea="Quyền sở hữu thu nhập: giữ toàn bộ, không thuộc nhà nước",
    words=["keep all the money they earn", "earnings belong to them"],
    stances={"agree"})

# de51 revenue antecedent: "that revenue" had no antecedent in the
# primary route (previous sentence is about comparing options).
replace_matching(
    2025, "de51",
    "For news publishers, that revenue may help cover reporting and website costs, allowing some articles to remain freely available.",
    en="For news publishers, advertising revenue may help cover reporting and website costs, allowing some articles to remain freely available.",
    vi="Đối với các tòa soạn, doanh thu quảng cáo có thể giúp trang trải chi phí đưa tin và vận hành website, nhờ đó một số bài báo vẫn được đọc miễn phí.",
    idea="Doanh thu quảng cáo trang trải chi phí tòa soạn",
    words=["advertising revenue", "freely available"])

# de58 airtime/uplifting: media is not broadcast-only (airtime) and
# uplifting is narrower than positive news; positive tone likewise.
phrase_replace(
    2025, "de58",
    en_pairs=[
        ("Where airtime and staffing are limited, prioritising stories for their positive tone can divert resources from serious but uncomfortable problems requiring investigation.",
         "Where space, airtime and staffing are limited, prioritising stories because they are positive can divert resources from serious but uncomfortable problems requiring investigation."),
        ("When airtime and reporting capacity are limited, giving priority to uplifting stories can displace less pleasant issues that the public still needs to understand.",
         "When space, airtime and reporting capacity are limited, giving priority to positive news stories can displace less pleasant issues that the public still needs to understand."),
        ("A news item deserves coverage when it helps audiences understand a consequential issue, whether or not the story is uplifting.",
         "A news item deserves coverage when it helps audiences understand a consequential issue, whether or not the story is positive."),
        ("producing more uplifting features", "producing more positive features"),
        ("quickly produced uplifting features", "quickly produced positive features"),
    ],
    vi_pairs=[
        ("Khi thời lượng và nhân lực hạn chế, ưu tiên tin vì giọng tích cực",
         "Khi không gian, thời lượng phát sóng và nhân lực hạn chế, ưu tiên tin vì tính tích cực"),
        ("Khi thời lượng phát sóng và năng lực tác nghiệp có hạn, ưu tiên những câu chuyện tích cực",
         "Khi không gian, thời lượng phát sóng và năng lực tác nghiệp có hạn, ưu tiên những tin tích cực"),
        ("bất kể câu chuyện có đem lại cảm giác tích cực hay không",
         "bất kể câu chuyện có tích cực hay không"),
        ("sản xuất thêm bài tích cực", "sản xuất thêm bài tin tích cực"),
        ("bài tích cực sản xuất nhanh", "bài tin tích cực sản xuất nhanh"),
        ("Ưu tiên tin nâng đỡ cảm xúc", "Ưu tiên tin tích cực"),
    ])
structure_replace(
    2025, "de10",
    "On [nội dung], [chủ ngữ] should be encouraged to focus on their main discipline rather than broaden their studies, because [mệnh đề lý do].",
    "On [nội dung], [chủ ngữ] should be encouraged to focus on their main discipline rather than broaden their studies, because [chủ ngữ] supports both [nội dung] and [nội dung].")
structure_replace(
    2026, "de15",
    "I largely disagree that [chủ ngữ] should be discouraged rather than limiting car use, because [mệnh đề lý do].",
    "I largely disagree that [chủ ngữ] should be discouraged rather than limiting car use, because [chủ ngữ] remain a major source of [nội dung] and must also be regulated.")
structure_replace(
    2025, "de58",
    "When [nguồn lực hạn chế], giving priority to uplifting stories can displace [vấn đề quan trọng].",
    "When [nguồn lực hạn chế], giving priority to positive news stories can displace [vấn đề quan trọng].")

# de82 vi lead: Vietnamese added lead/main-teacher responsibility
# absent from en (primarily/main responsibility is out of scope).
phrase_replace(
    2025, "de82",
    vi_pairs=[
        ("Người coi cha mẹ là người dạy giá trị môi trường chính cho rằng cha mẹ là người thầy sớm nhất và có ảnh hưởng nhất về giá trị môi trường.",
         "Người ủng hộ dạy ở nhà cho rằng cha mẹ định hình thói quen xử lý rác của trẻ sớm nhất, qua gương hằng ngày."),
        ("Quan điểm đối lập: cha mẹ là người thầy sớm nhất và có ảnh hưởng nhất về giá trị môi trường",
         "Quan điểm đối lập: cha mẹ định hình thói quen xử lý rác sớm nhất qua gương hằng ngày"),
        ("Tôi tin trường học nên dẫn dắt giáo dục tái chế bằng bài học có hệ thống cho học sinh từ nhiều hoàn cảnh, được củng cố qua thực hành ở nhà.",
         "Tôi tin trẻ nên được dạy tái chế và tránh lãng phí ở trường bằng bài học có hệ thống cho học sinh từ nhiều hoàn cảnh, được củng cố qua thực hành ở nhà."),
        ("Tôi tin trường học nên dẫn dắt giáo dục tái chế bằng bài học có hệ thống cho học sinh từ nhiều hoàn cảnh",
         "Tôi tin trẻ nên được dạy tái chế và tránh lãng phí ở trường bằng bài học có hệ thống"),
        ("Người coi nhà trường dẫn dắt giáo dục tái chế cho rằng trường học nên dẫn dắt vì có thể dạy tái chế có hệ thống cho trẻ từ nhiều hoàn cảnh.",
         "Người ủng hộ dạy ở trường cho rằng trường học là nơi dạy tái chế và tránh lãng phí có hệ thống cho trẻ từ nhiều hoàn cảnh."),
        ("Những người ủng hộ quan điểm thứ hai coi cha mẹ là người hướng dẫn sớm và có ảnh hưởng lớn đối với thói quen xử lý rác hằng ngày.",
         "Những người ủng hộ dạy ở nhà coi cha mẹ là người hướng dẫn sớm và có ảnh hưởng lớn đối với thói quen xử lý rác hằng ngày."),
        ("Những người ủng hộ quan điểm thứ hai coi cha mẹ là người hướng dẫn sớm",
         "Những người ủng hộ dạy ở nhà coi cha mẹ là người hướng dẫn sớm"),
    ])

# de93 vi meet needs: vi was a hedged different sentence (part/could/
# depends, copied from the largely_disagree concession).
replace_matching(
    2025, "de93",
    "Spending that money on urgent public services instead would meet needs that space technology cannot meet.",
    vi="Chi số tiền đó cho dịch vụ công cấp bách thay vào đó sẽ đáp ứng những nhu cầu mà công nghệ không gian không thể đáp ứng.",
    idea="Chi cho dịch vụ công đáp ứng nhu cầu công nghệ không gian không đáp ứng được",
    words=["urgent public services", "meet needs"],
    stances={"largely_agree"})

# de61 completely condition: completely_disagree was conditioned on
# safe/lawful work and narrowed to unsatisfying (stronger than does
# not enjoy). Make it unconditional on the prompt proposition.
replace_matching(
    2025, "de61",
    "I completely disagree that unemployment is preferable to an unsatisfying job: if the work is safe and lawful, staying employed while seeking a better position preserves both financial security and everyday social support.",
    en="I completely disagree that it is better to be unemployed than to have a job one does not enjoy: staying employed while seeking a better position preserves both financial security and everyday social support.",
    vi="Tôi hoàn toàn không đồng ý rằng thất nghiệp tốt hơn có một công việc mình không thích: tiếp tục làm trong khi tìm vị trí phù hợp hơn giúp duy trì cả sự ổn định tài chính lẫn hỗ trợ xã hội thường ngày.",
    idea="Hoàn toàn không đồng ý: thất nghiệp không tốt hơn việc không thích",
    words=["I completely disagree", "job one does not enjoy",
           "financial security"],
    structure="I completely disagree that it is better to be unemployed than to have [công việc không thích]: staying employed while seeking [vị trí tốt hơn] preserves [tài chính và hỗ trợ xã hội].",
    stances={"completely_disagree"})
replace_matching(
    2025, "de61",
    "I favour safe but unsatisfying employment over unemployment because it preserves income, routine and opportunities to move into a better role.",
    en="I completely disagree that unemployment is better than a job one does not enjoy, because staying employed preserves income, routine and opportunities to move into a better role.",
    vi="Tôi hoàn toàn không đồng ý rằng thất nghiệp tốt hơn một công việc mình không thích, vì tiếp tục làm việc duy trì thu nhập, nề nếp và cơ hội chuyển sang vị trí tốt hơn.",
    idea="Kết luận hoàn toàn không đồng ý, không điều kiện an toàn/hợp pháp",
    words=["I completely disagree", "job one does not enjoy",
           "opportunities to move"],
    structure="I completely disagree that unemployment is better than [công việc không thích], because staying employed preserves [thu nhập, nề nếp và cơ hội chuyển việc].",
    stances={"completely_disagree"})
set_position(
    2025, "de61", "completely_disagree",
    label="Hoàn toàn không đồng ý: thất nghiệp không tốt hơn việc không thích",
    pos="Tôi hoàn toàn không đồng ý rằng thất nghiệp tốt hơn có một công việc mình không thích; tiếp tục làm trong khi tìm vị trí phù hợp hơn bảo toàn tài chính, nhịp sống và hỗ trợ xã hội.")

# de22 all/better body: body leads dropped all (generic imprisonment,
# serious violent only) and better (often more effective for less
# serious); intro1 en dropped better while vi kept it.
phrase_replace(
    2025, "de22",
    en_pairs=[
        ("Imprisonment for every offender is supported by some, whereas others favour alternative punishments.",
         "Imprisonment for every offender is supported by some, whereas others believe there are better alternatives to prison."),
        ("Supporters of imprisonment argue that prison serves essential functions such as protecting society and deterring crime.",
         "Supporters of imprisoning all lawbreakers argue that every offender should be put in prison because custody protects society and deters crime."),
        ("Supporters of alternative punishments argue that alternative punishments are often more effective for less serious crimes because they address the root causes of criminal behaviour.",
         "Supporters of better alternatives argue that punishments outside prison can be better than custody because they address the root causes of criminal behaviour."),
    ],
    vi_pairs=[
        ("Người ủng hộ cho rằng nhà tù có thể răn đe tội phạm.",
         "Người ủng hộ giam mọi người phạm pháp cho rằng nhà tù có thể răn đe tội phạm."),
    ])
# Align vi/idea of the two rewritten body leads.
for _old_en, _vi, _idea, _words in (
        ("Supporters of imprisoning all lawbreakers argue that every offender should be put in prison because custody protects society and deters crime.",
         "Người ủng hộ giam mọi người phạm pháp cho rằng mọi người phạm tội nên bị bỏ tù vì giam giữ bảo vệ xã hội và răn đe tội phạm.",
         "Quan điểm A: giam mọi người phạm pháp để bảo vệ xã hội, răn đe",
         ["imprisoning all lawbreakers", "every offender should be put in prison"]),
        ("Supporters of better alternatives argue that punishments outside prison can be better than custody because they address the root causes of criminal behaviour.",
         "Người ủng hộ các biện pháp thay thế tốt hơn cho rằng hình phạt ngoài nhà tù có thể tốt hơn giam giữ vì xử lý nguyên nhân gốc rễ của hành vi phạm tội.",
         "Quan điểm B: biện pháp thay thế tốt hơn giam giữ, xử lý nguyên nhân gốc",
         ["better alternatives", "better than custody"])):
    replace_matching(2025, "de22", _old_en, vi=_vi, idea=_idea,
                     words=_words)

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# de50 ban not restriction: view A was presented as restricting /
# restrictions; intro1 dropped dangerous (en) / extreme (vi);
# view_b concession likewise. Own conditional-ban opinion stays.
phrase_replace(
    2026, "de50",
    en_pairs=[
        ("There is disagreement over whether extreme sports should be prohibited or left to individual choice.",
         "There is disagreement over whether dangerous or extreme sports should be banned or left to individual choice."),
        ("Supporters of restricting dangerous sports argue that dangerous sports can justify restrictions because severe accidents impose costs beyond the individual participant.",
         "Supporters of banning dangerous or extreme sports argue that they should be banned because severe accidents impose costs beyond the individual participant."),
        ("Dangerous sports can justify restrictions because severe accidents impose costs beyond the individual participant.",
         "I favour banning dangerous or extreme sports when severe accidents would impose serious costs and danger beyond the individual participant."),
        ("Although dangerous sports can justify restrictions, I believe adults should normally be free to choose risky sports because informed adults can judge the risks and safety measures can reduce the danger.",
         "Although some argue that dangerous or extreme sports should be banned, I believe adults should normally be free to choose them because informed adults can judge the risks and safety measures can reduce the danger."),
    ],
    vi_pairs=[
        ("Có ý kiến muốn cấm các môn thể thao nguy hiểm, trong khi ý kiến khác bảo vệ quyền tự do lựa chọn của người tham gia.",
         "Có ý kiến muốn cấm các môn thể thao nguy hiểm hoặc mạo hiểm, trong khi ý kiến khác bảo vệ quyền tự do lựa chọn của người tham gia."),
        ("Người ủng hộ hạn chế thể thao nguy hiểm cho rằng các môn thể thao nguy hiểm có thể cần hạn chế vì tai nạn nghiêm trọng tạo ra chi phí vượt ra ngoài cá nhân tham gia.",
         "Người ủng hộ cấm thể thao nguy hiểm hoặc mạo hiểm cho rằng chúng nên bị cấm vì tai nạn nghiêm trọng tạo ra chi phí vượt ra ngoài cá nhân tham gia."),
        ("Các môn thể thao nguy hiểm có thể cần hạn chế vì tai nạn nghiêm trọng tạo ra chi phí vượt ra ngoài cá nhân tham gia.",
         "Tôi ủng hộ cấm thể thao nguy hiểm hoặc mạo hiểm khi tai nạn nghiêm trọng sẽ tạo chi phí và nguy hiểm lớn vượt ra ngoài cá nhân tham gia."),
        ("Mặc dù thể thao nguy hiểm có thể cần hạn chế, tôi cho rằng người lớn thường nên được tự do chọn các môn thể thao mạo hiểm vì người lớn có hiểu biết có thể đánh giá rủi ro và các biện pháp an toàn có thể giảm nguy hiểm.",
         "Mặc dù một số người cho rằng thể thao nguy hiểm hoặc mạo hiểm nên bị cấm, tôi cho rằng người lớn thường nên được tự do chọn chúng vì người lớn có hiểu biết có thể đánh giá rủi ro và các biện pháp an toàn có thể giảm nguy hiểm."),
        ("Quan điểm này: các môn thể thao nguy hiểm có thể cần hạn chế vì tai nạn nghiêm trọng tạo ra chi phí vượt ra ngoài cá nhân tham gia",
         "Quan điểm A: cấm thể thao nguy hiểm/mạo hiểm vì tai nạn nghiêm trọng tạo chi phí vượt cá nhân"),
        ("Luận điểm chính: Các môn thể thao nguy hiểm có thể cần hạn chế vì tai nạn nghiêm trọng tạo ra chi phí vượt ra ngoài cá nhân tham gia",
         "Luận điểm chính: cấm khi tai nạn nghiêm trọng tạo chi phí và nguy hiểm vượt cá nhân"),
    ])
set_position(
    2026, "de50", "view_b_stronger",
    pos="Mặc dù một số người cho rằng thể thao nguy hiểm hoặc mạo hiểm nên bị cấm, tôi cho rằng người lớn thường nên được tự do chọn chúng vì người lớn có hiểu biết có thể đánh giá rủi ro và các biện pháp an toàn có thể giảm nguy hiểm.")

# de125 entirely bad: body lead dropped entirely; view B lead was
# conditional (can/when) and "more positive view"; integrated never
# rejected entirely bad explicitly.
phrase_replace(
    2026, "de125",
    en_pairs=[
        ("Supporters of the negative view argue that ageing can restrict mobility and make ordinary tasks or social visits harder to manage independently.",
         "Some people think getting old is entirely bad because ageing can restrict mobility and make ordinary tasks or social visits harder to manage independently."),
        ("Supporters of the more positive view point to practical help and communication options that can make everyday life easier for older people than it was for earlier generations.",
         "Others believe older people have a better life today than in the past because practical help and communication options make everyday life easier than it was for earlier generations."),
        ("Older people can have a better daily life than earlier generations when practical services support independence or modern communication helps them stay connected.",
         "Older people today have a better life than earlier generations because practical services support independence and modern communication helps them stay connected."),
        ("Ageing can make everyday tasks and relationships harder to maintain, but practical assistance and modern communication options can help older people retain independence or contact with family more effectively than in the past.",
         "Getting old is not entirely bad: ageing can make everyday tasks and relationships harder to maintain, but practical assistance and modern communication options can help older people retain independence or contact with family more effectively than in the past."),
        ("Although ageing can bring real difficulties, I believe older people in many societies now have better lives than earlier generations, because practical services help them stay independent and modern communication helps them stay connected with family.",
         "Although ageing can bring real difficulties, I believe older people today have a better life than in the past, because practical services help them stay independent and modern communication helps them stay connected with family."),
    ],
    vi_pairs=[
        ("Những người ủng hộ quan điểm tiêu cực cho rằng tuổi già có thể hạn chế khả năng di chuyển và khiến việc thường ngày hay thăm viếng xã hội khó tự xoay xở hơn.",
         "Một số người nghĩ già đi là hoàn toàn xấu vì tuổi già có thể hạn chế khả năng di chuyển và khiến việc thường ngày hay thăm viếng xã hội khó tự xoay xở hơn."),
        ("Những người ủng hộ quan điểm tích cực hơn chỉ ra sự giúp đỡ thiết thực và các lựa chọn liên lạc có thể khiến cuộc sống hằng ngày của người cao tuổi dễ dàng hơn so với các thế hệ trước.",
         "Những người khác tin người cao tuổi ngày nay có cuộc sống tốt hơn trước đây vì sự giúp đỡ thiết thực và các lựa chọn liên lạc khiến cuộc sống hằng ngày dễ dàng hơn so với các thế hệ trước."),
        ("Người cao tuổi có thể có cuộc sống hằng ngày tốt hơn các thế hệ trước khi dịch vụ thiết thực hỗ trợ sự độc lập hoặc phương tiện liên lạc hiện đại giúp họ giữ liên hệ.",
         "Người cao tuổi ngày nay có cuộc sống tốt hơn các thế hệ trước vì dịch vụ thiết thực hỗ trợ sự độc lập và phương tiện liên lạc hiện đại giúp họ giữ liên hệ."),
        ("Tuổi già có thể khiến việc thường ngày và các mối quan hệ khó duy trì hơn, nhưng hỗ trợ thiết thực và các lựa chọn liên lạc hiện đại có thể giúp người cao tuổi giữ được sự độc lập hoặc liên hệ với gia đình hiệu quả hơn trước đây.",
         "Già đi không hoàn toàn xấu: tuổi già có thể khiến việc thường ngày và các mối quan hệ khó duy trì hơn, nhưng hỗ trợ thiết thực và các lựa chọn liên lạc hiện đại có thể giúp người cao tuổi giữ được sự độc lập hoặc liên hệ với gia đình hiệu quả hơn trước đây."),
        ("Dù tuổi già có thể mang lại những khó khăn thực sự, tôi tin rằng người cao tuổi ở nhiều xã hội hiện nay có cuộc sống tốt hơn các thế hệ trước, vì các dịch vụ thiết thực giúp họ giữ được sự độc lập và phương tiện liên lạc hiện đại giúp họ giữ liên hệ với gia đình.",
         "Dù tuổi già có thể mang lại những khó khăn thực sự, tôi tin rằng người cao tuổi ngày nay có cuộc sống tốt hơn trước đây, vì các dịch vụ thiết thực giúp họ giữ được sự độc lập và phương tiện liên lạc hiện đại giúp họ giữ liên hệ với gia đình."),
    ])
set_position(
    2026, "de125", "view_b_stronger",
    pos="Dù tuổi già có thể mang lại những khó khăn thực sự, tôi tin rằng người cao tuổi ngày nay có cuộc sống tốt hơn trước đây, vì các dịch vụ thiết thực giúp họ giữ được sự độc lập và phương tiện liên lạc hiện đại giúp họ giữ liên hệ với gia đình.")
set_position(
    2026, "de125", "integrated",
    pos="Già đi không hoàn toàn xấu: tuổi già có thể khiến việc thường ngày và các mối quan hệ khó duy trì hơn, nhưng hỗ trợ thiết thực và các lựa chọn liên lạc hiện đại có thể giúp người cao tuổi giữ được sự độc lập hoặc liên hệ với gia đình hiệu quả hơn trước đây.")

# de101 tab1 note: P0 note claimed both questions, en/vi had neither.
tab1(2026, "de101", 0,
     en="Public transport fares keep rising; why is this happening, and how can this problem be solved?",
     vi="Giá vé giao thông công cộng liên tục tăng; vì sao điều này xảy ra, và vấn đề này có thể được giải quyết bằng cách nào?",
     note="Giữ constantly = keep rising (liên tục, không chỉ tăng một lần) và đủ hai câu hỏi why/how.")

# =====================================================================
# TAB2
# =====================================================================
# de74 (2025) succeed condition: achieve success is a verb phrase,
# not a nominalisation; structures differ.
V(2025, "de74", 3,
  near_synonym_conditions="Không thay trực tiếp theo cấu trúc: succeed là động từ dùng succeed in doing something/in something, còn achieve success là cụm động từ với success làm tân ngữ; achieve success nhấn đạt được thành công như một kết quả.")
# de50 (2025) physical gloss: vat ly = physics, wrong here.
V(2025, "de50", 1,
  near_synonym_conditions="Physical book nhấn bản sách vật thể cầm được trên giấy; printed book nhấn nội dung được in, đối lập bản điện tử. Không dịch physical ở đây là vật lý.")
V(2025, "de50", 2, gloss="sách bản giấy cầm được",
  near_synonym_conditions="Printed book nhấn bản in trên giấy đối lập bản điện tử; physical book nhấn vật thể cầm được. Hai cụm gần như thay được trong ngữ cảnh này, nhưng physical không có nghĩa vật lý ở đây.",
  en="Physical books need no powered device.",
  vi="Sách bản giấy cầm được không cần thiết bị có điện.")

# Minors: imprisonment superlative (2025 de34 example).
V(2025, "de34", 2,
  en="Imprisonment is one response to serious crime.",
  vi="Phạt tù là một cách ứng phó với tội phạm nghiêm trọng.")
# company vi (2025 de109 day centres provide company).
V(2025, "de109", 9,
  vi="Trung tâm sinh hoạt ban ngày giúp người dùng có người bầu bạn và được phục vụ bữa ăn.",
  near_synonym_conditions="Community centres phục vụ mọi lứa tuổi; day centres thường dành cho người cao tuổi hoặc người cần chăm sóc ban ngày, có hoạt động, bầu bạn và bữa ăn. Company ở đây là sự bầu bạn, không phải công ty.")
# deterring: deter people, not crime; condition must name deterring.
V(2026, "de108", 4, gloss="ngăn tội phạm bằng răn đe",
  near_synonym_conditions="Không thay trực tiếp: crime prevention gồm cả giảm cơ hội và phục hồi; deterring crime chỉ ngăn tội phạm bằng đe dọa hình phạt (răn đe người, không răn đe tội phạm).")
V(2026, "de151", 6, gloss="ngăn tội phạm bằng răn đe",
  near_synonym_conditions="Prevent crime rộng hơn (mọi biện pháp ngăn ngừa); deterring crime là ngăn tội phạm bằng đe dọa hình phạt.")
V(2025, "de22", 6, gloss="ngăn tội phạm bằng răn đe",
  vi="Người ủng hộ phạt tù cho rằng nhà tù có thể ngăn tội phạm bằng răn đe.")
V(2025, "de34", 1,
  near_synonym_conditions="Không thay trực tiếp: deterring crime (ngăn tội phạm bằng đe dọa hình phạt) chỉ là một phần của crime prevention, không tương đương phòng ngừa tội phạm nói chung.")
# school-leavers: not graduates.
V(2025, "de3", 11,
  vi="Chương trình học nghề có giám sát chuẩn bị cho học sinh mới rời trường phổ thông làm lắp đặt.")
V(2025, "de103", 11, gloss="người mới rời trường phổ thông",
  near_synonym_conditions="Không thay trực tiếp: recent graduates là người mới tốt nghiệp (thường đại học/cao đẳng); school leavers là người mới rời trường phổ thông, chưa chắc đã tốt nghiệp đại học.",
  en="School leavers make decisions about work or further study.",
  vi="Người mới rời trường phổ thông quyết định về việc làm hoặc học tiếp.")
V(2026, "de36", 2, gloss="người mới rời trường phổ thông",
  near_synonym_conditions="Không thay trực tiếp: young graduates đã tốt nghiệp đại học/cao đẳng; school-leavers là người mới rời trường phổ thông, gồm cả người chưa học tiếp.",
  en="Some school-leavers cannot find work.",
  vi="Một số người mới rời trường phổ thông không tìm được việc.")
# de90 minors (both years): unsupported/false tab2 claims.
V(2025, "de90", 2,
  en="A profit-making company aims to cover its costs and earn a return.",
  vi="Công ty vì lợi nhuận hướng tới trang trải chi phí và tạo lợi nhuận.")
V(2025, "de90", 4,
  en="Patient choice can matter for elective treatment.",
  vi="Lựa chọn của bệnh nhân có thể quan trọng với điều trị không khẩn cấp.")
V(2025, "de90", 6, gloss="bất bình đẳng về sức khỏe/y tế",
  en="Fees can widen health inequality between rich and poor.",
  vi="Phí có thể làm gia tăng bất bình đẳng về sức khỏe giữa người giàu và người nghèo.")
V(2025, "de90", 7,
  vi="Nhiều gia đình thu nhập thấp không đủ khả năng chi trả cho việc điều trị.")
V(2026, "de90", 2,
  en="Formal education includes structured learning at school or college.",
  vi="Giáo dục chính quy gồm học tập có tổ chức ở trường phổ thông hoặc cao đẳng.",
  near_synonym_conditions="Schooling là quá trình đi học; formal education là học tập chính quy có tổ chức, đối lập với học qua gia đình hay trải nghiệm, và không chỉ bắt đầu sau giai đoạn đầu đời ở nhà.")
V(2026, "de90", 10,
  vi="Trẻ có thể dựa vào tấm gương ở nhà về sau.")
# stricter (2026 de63): penalties are heavier/more severe, gloss and
# example must keep much + most-effective scope where claimed.
V(2026, "de63", 1, gloss="hình phạt chặt/nặng hơn",
  near_synonym_conditions="Harsher punishments nhấn trừng phạt nặng hơn; stricter penalties trong đề là hình phạt nặng/chặt hơn nhiều (much stricter), gồm phạt tiền và tạm đình chỉ giấy phép, không chỉ nghiêm khắc về thái độ.")
V(2026, "de63", 3,
  en="Much stricter penalties are claimed to be the most effective way to improve road safety.",
  vi="Hình phạt nặng hơn nhiều được cho là cách hiệu quả nhất để cải thiện an toàn giao thông đường bộ.")
# Related-condition wording: substitutability scope must be explicit
# (hầu hết / văn thường) or not read as a substitution claim.
V(2026, "de66", 5,
  near_synonym_conditions="Current problems thay được trong hầu hết ngữ cảnh; present-day nhấn tương phản quá khứ.")
V(2026, "de93", 1,
  near_synonym_conditions="Personal information thay được trong hầu hết văn thường; personal data là thuật ngữ pháp lý, kỹ thuật. Private information hẹp hơn, chỉ thông tin không công khai.")
V(2026, "de149", 11,
  near_synonym_conditions="Workable alternative nhấn làm được; practical substitute nhấn vật thay thế cho chuyến đi cụ thể.")
# CSR: enhance CSR is not banned; abbreviation needs first expansion.
V(2025, "de17", 5,
  near_synonym_conditions="Bỏ corporate thì mất chủ thể doanh nghiệp. Viết đầy đủ corporate social responsibility trước, sau đó mới dùng CSR; demonstrate/show commitment to CSR và enhance CSR practices/performance đều dùng được.")
V(2026, "de27", 6,
  near_synonym_conditions="CSR là viết tắt của corporate social responsibility, cần viết đầy đủ ở lần đầu. Demonstrate/show commitment to CSR và enhance CSR practices/performance đều dùng được, không cấm enhance CSR.")
# de46 minors (both years).
V(2025, "de46", 1,
  near_synonym_conditions="Không thay trực tiếp: digital surveillance là giám sát bằng hệ thống số nói chung; electronic monitoring hẹp hơn, thường theo dõi tuân thủ của một đối tượng cụ thể bằng thiết bị.")
V(2025, "de46", 8, gloss="phân tích khoa học hình sự/pháp y",
  near_synonym_conditions="Cụm thay thế mô tả rõ nhưng dài; forensic analysis là phân tích khoa học phục vụ điều tra (gồm chứng cứ số), không chỉ khám nghiệm pháp y trên cơ thể.")
V(2025, "de46", 9, gloss="biện pháp bảo vệ")
V(2025, "de46", 10,
  near_synonym_conditions="Charge là buộc tội chính thức; prosecute là tiến hành truy tố tại tòa. Hai giai đoạn liên quan nhưng không thay trực tiếp cho nhau.")
V(2025, "de46", 5,
  en="Online fraud can target victims across borders.",
  vi="Gian lận trực tuyến có thể nhắm vào nạn nhân xuyên biên giới.")
V(2026, "de46", 1,
  en="Many people would rather stay in work than face unemployment.",
  vi="Nhiều người thà tiếp tục làm việc còn hơn đối mặt thất nghiệp.")
V(2026, "de46", 4, gloss="sự ổn định tài chính")
V(2026, "de46", 9,
  near_synonym_conditions="Prolonged frustration gần nghĩa và cùng nhấn sự bực bội kéo dài; frustration tạm thời yếu hơn nhiều và không thay thế được.")
V(2026, "de46", 10, gloss="nhịp sinh hoạt hằng ngày")
# essential access (2026 de141): gloss/example scope.
V(2026, "de141", 12, gloss="lối tiếp cận cho nhu cầu thiết yếu",
  near_synonym_conditions="Access for essential journeys nói rõ chuyến đi thiết yếu; essential access là lối/quyền tiếp cận cần được giữ cho nhu cầu thiết yếu, chẳng hạn người khuyết tật và giao hàng, khi hạn chế xe vào trung tâm.",
  en="Essential access for disabled residents and deliveries must be protected when car use is restricted.",
  vi="Lối tiếp cận cho nhu cầu thiết yếu của cư dân khuyết tật và xe giao hàng phải được bảo vệ khi việc dùng ô tô bị hạn chế.")
# varied: varied backgrounds / varied workforce conditions.
V(2026, "de73", 7, gloss="hoàn cảnh xuất thân khác nhau",
  near_synonym_conditions="Different backgrounds và varied backgrounds gần nghĩa; varied nhấn nhiều hoàn cảnh khác nhau cùng hiện diện, không phải mỗi hoàn cảnh tự nó đa dạng.")
V(2025, "de30", 11,
  near_synonym_conditions="Varied workforce dùng được và nhấn lực lượng lao động gồm nhiều loại người/kỹ năng; diverse workforce là thuật ngữ chuẩn khi nói đa dạng nhân sự theo giới, tuổi, sắc tộc hay hoàn cảnh.")
# stable demand (2026 de126): article + condition distinction.
V(2026, "de126", 8,
  near_synonym_conditions="Steady demand nhấn nhu cầu đều đặn theo thời gian; stable demand nhấn nhu cầu ít biến động. Gần nghĩa nhưng không thay trực tiếp khi cần phân biệt đều đặn với ổn định.",
  en="If many shoppers make the same choice repeatedly, the shop can see stable demand that warrants more shelf space.",
  vi="Nếu nhiều khách lặp lại cùng một lựa chọn, cửa hàng có thể thấy nhu cầu ổn định đủ để dành thêm chỗ trên kệ.")

# POS corpus: bare "noun" gets countability; plural terms get [pl.].
POS_FIX = {
    "abbreviation": "noun [C/U]", "achievement": "noun [C/U]",
    "aquifer": "noun [C]", "archive": "noun [C/U]",
    "association": "noun [C/U]", "borrowers": "noun [pl.]",
    "bottleneck": "noun [C]", "boundary": "noun [C]",
    "breach": "noun [C]", "budgeting": "noun [U]",
    "bypass": "noun [C]", "colleagues": "noun [pl.]",
    "commute": "noun [C/U]", "commuter": "noun [C]",
    "competitiveness": "noun [U]", "depletion": "noun [U]",
    "destination": "noun [C]", "determination": "noun [U]",
    "deterrent": "noun [C]", "distribution": "noun [U]",
    "drawback": "noun [C]", "employability": "noun [U]",
    "enrolment": "noun [C/U]", "freight": "noun [U]",
    "generation": "noun [C]", "grieving": "noun [U]",
    "harvest": "noun [C/U]", "heatwave": "noun [C]",
    "imitation": "noun [U]", "impatience": "noun [U]",
    "irrigation": "noun [U]", "isolation": "noun [U]",
    "laboratory": "noun [C]", "mainstream": "noun [U]",
    "obligation": "noun [C]", "organiser": "noun [C]",
    "output": "noun [C/U]", "physiotherapist": "noun [C]",
    "plot": "noun [C]", "portfolio": "noun [C]",
    "prevention": "noun [U]", "provocation": "noun [C/U]",
    "qualification": "noun [C]", "quota": "noun [C]",
    "referral": "noun [C]", "rescuer": "noun [C]",
    "ridicule": "noun [U]", "robot": "noun [C]",
    "safeguard": "noun [C]", "saving": "noun [U]",
    "shopfront": "noun [C]", "shoreline": "noun [C]",
    "storytelling": "noun [U]", "suburb": "noun [C]",
    "surveillance": "noun [U]", "trade-off": "noun [C]",
    "sanctions": "noun [pl.]",
}
for _p in ACAD["prompts"]:
    for _v in _p["tab2_vocabulary"]:
        _want = POS_FIX.get(_v["term"].lower())
        if _want and _v["pos"] in ("noun", "noun [C]") \
                and _v["pos"] != _want:
            _v["pos"] = _want
            bump("tab2_pos")

# =====================================================================
# ALT ROUTES + TAB3 FUNCTION
# =====================================================================
# de111 (2025) pressures outside alt: alt body1 covered workloads
# only while intro/conclusion promised pressures outside work too;
# conclusion also narrowed outside work to at home.
replace_matching(
    2025, "de111",
    "One of the biggest obstacles to work-life balance is the growing pressure of excessive workloads in modern workplaces.",
    en="Work-life balance is blocked by excessive workloads at work and by financial, caring and commuting pressures outside it.",
    vi="Cân bằng công việc-cuộc sống bị cản bởi khối lượng công việc quá mức ở nơi làm việc và bởi áp lực tài chính, chăm sóc và đi lại ngoài công việc.",
    idea="Hai nhóm vấn đề: khối lượng việc và áp lực ngoài công việc",
    words=["excessive workloads", "pressures outside it"])
replace_matching(
    2025, "de111",
    "Understaffed teams can make workloads unpredictable because each absence leaves remaining employees covering additional tasks.",
    en="Outside work, financial pressure to accept overtime, caring duties and long commutes leave little time or energy for rest, and understaffed teams can make workloads unpredictable.",
    vi="Ngoài công việc, áp lực tài chính phải nhận làm thêm giờ, trách nhiệm chăm sóc và quãng đi lại dài để lại ít thời gian hay sức lực để nghỉ ngơi, còn đội thiếu người có thể khiến khối lượng việc khó lường.",
    idea="Áp lực ngoài công việc: tài chính, chăm sóc, đi lại",
    words=["financial pressure to accept overtime", "caring duties",
           "long commutes"])
replace_matching(
    2025, "de111",
    "Repeated last-minute changes prevent people from reliably planning childcare, rest or social commitments.",
    en="Repeated last-minute changes, together with caring duties and long commutes, prevent people from reliably planning childcare, rest or social commitments.",
    vi="Thay đổi vào phút chót lặp đi lặp lại, cùng trách nhiệm chăm sóc và quãng đi lại dài, khiến mọi người không thể lên kế hoạch chăm con, nghỉ ngơi hay cam kết xã hội một cách đáng tin cậy.",
    idea="Thay đổi phút chót + chăm sóc/đi lại phá kế hoạch nghỉ ngơi",
    words=["caring duties and long commutes", "planning childcare"])
replace_matching(
    2025, "de111",
    "In conclusion, work-life balance is blocked by both excessive workloads and pressures at home, so solutions must limit working time and support family life.",
    en="In conclusion, work-life balance is blocked by both excessive workloads and pressures outside work, so solutions must limit working time and support family life.",
    vi="Kết lại, cân bằng công việc và cuộc sống bị cản bởi cả khối lượng công việc quá mức và áp lực ngoài công việc, nên giải pháp phải giới hạn thời gian làm việc và hỗ trợ đời sống gia đình.",
    idea="Tóm tắt hai nhóm vấn đề, giải pháp khớp",
    words=["excessive workloads", "pressures outside work",
           "support family life"])
route_label(
    2025, "de111", "default", "body1",
    "g7_n21_de111_body1_distinct_development",
    "Thay thế — khối lượng việc quá mức và áp lực tài chính, chăm sóc, đi lại ngoài công việc")

# de1 (2025) structure wrong: integrated alt b2s4 structure was copied
# from the overwhelmed-students sentence; en is about teachers
# avoiding contested topics. Actual frame for that sentence.
for _stance, _section, _route, _slot in all_records(2025, "de1"):
    _r = rec(2025, "de1", _stance, _section, _route, _slot)
    if _r["en"].startswith("Teachers may then avoid difficult topics"):
        _want = ("Teachers may then avoid [chủ đề khó] altogether, so "
                 "[môn học] becomes [danh sách tiêu đề an toàn] rather "
                 "than [thảo luận thực chất về thế giới].")
        if _r.get("structure") != _want:
            _r["structure"] = _want
            touched.append((2025, "de1", _stance, _section, _route,
                            _slot))
            bump("de1_structure")

# Tab3 data function de28 b2s3 limitation -> contrast: However
# negative-side sentence is contrast, not limitation/condition.
# Data-only taxonomy: title So sánh maps to comparison function and
# However adds the contrast modifier in the renderer (no JS edit).
for _stance, _section, _route, _slot in all_records(2025, "de28"):
    if _slot != "b2s3":
        continue
    _r = rec(2025, "de28", _stance, _section, _route, _slot)
    if _r["en"].startswith("However, prolonged time apart"):
        set_rec(
            2025, "de28", _stance, _section, _route, _slot,
            title="So sánh",
            idea="Đối chiếu mặt trái: thời gian xa nhau làm suy yếu gắn kết, gây áp lực tình cảm",
            structure="However, [thời gian sống xa nhau kéo dài] can weaken [gắn kết gia đình] and create [áp lực tình cảm], especially for [trẻ em và cha mẹ cao tuổi].")

# =====================================================================
# META STRUCTURE CORPUS -> ACTUAL FRAMES
# A structure/formula placeholder must be a content slot in the
# sentence's own frame, not the sentence function (title already
# carries function). Every record whose structure contains a meta
# function label is rebuilt as an actual frame: verbatim function
# words, verbs, scope words and attested cue phrases from en, with
# remaining content spans bracketed. Deterministic + idempotent:
# generated frames contain no meta labels, so re-runs find nothing.
# =====================================================================
import sys as _sys
_sys.path.insert(0, str(ROOT / "fix"))
try:
    from cloze_assembly import VERB_FORMS as _VERB_FORMS
except Exception:
    _VERB_FORMS = set()
_META_LABELS = {
    "luận điểm chính của đoạn", "lý do trực tiếp của luận điểm",
    "hệ quả trực tiếp của cơ chế đã nêu",
    "cơ chế vận hành của luận điểm", "chi tiết cụ thể hóa ý chung",
    "trường hợp cụ thể minh họa luận điểm",
    "phạm vi và lượng từ của đề giữ nguyên",
    "lý do bổ sung độc lập", "khía cạnh bổ sung",
    "tổng hợp hai thân bài + lập trường giữ nguyên mức độ",
    "giới hạn hoặc điều kiện của luận điểm", "lập trường + mức độ",
    "so sánh trên cùng một tiêu chí", "ý nghĩa rộng hơn của hệ quả",
    "tổng hợp hai phía", "cân trọng lượng hai phía trên một tiêu chí",
    "làm rõ ý", "nối luận điểm về yêu cầu đề",
    "luận điểm chính sau nhượng bộ có giới hạn",
    "quan điểm đối lập được nêu tên", "cơ chế hoặc lý do bổ sung",
    "bằng chứng cho luận điểm", "nhượng bộ có giới hạn",
    "so sánh có kiểm soát trên cùng một tiêu chí",
    "lập trường + báo trước hai phần của thân bài",
    "lập trường + báo trước các phần của thân bài",
    "báo trước nguyên nhân và giải pháp",
    "báo trước nguyên nhân và đánh giá",
    "báo trước nguyên nhân và vấn đề",
    "phạm vi của đề + báo trước hai câu hỏi",
    "lập trường + báo trước thân bài",
}
_FUNC_WORDS = set(
    """a an the this that these those each every any some no all both
    either neither many much few fewer more most less least several
    another other own same such i you he she it we they me him her us
    them my your his its our their mine yours ours theirs who whom
    whose which what where when why how am is are was were be been
    being has have had do does did can could may might must should
    would will shall cannot and or but so yet nor because although
    though while whereas if unless since as than whether in on at by
    for with without from into onto upon over under between among
    through during before after against about of to per via within
    across behind beyond despite not never only even still also often
    usually always sometimes rarely already just rather instead
    however therefore consequently moreover furthermore nevertheless
    nonetheless admittedly overall meanwhile indeed otherwise thus
    hence very quite too enough mainly largely completely partly
    generally typically particularly especially increasingly gradually
    directly""".split())
_AUX_MODAL = {
    "am", "is", "are", "was", "were", "be", "been", "being", "has",
    "have", "had", "do", "does", "did", "can", "could", "may",
    "might", "must", "should", "would", "will", "shall", "cannot",
}
_SUBORDINATORS = {
    "because", "although", "while", "if", "when", "since", "that",
    "whether", "but", "so", "whereas", "unless", "though",
}


def _is_verbish(tok):
    return tok in _VERB_FORMS or tok in _AUX_MODAL or bool(
        re.search(r"(ise|ize|ify|ised|ized|ising|izing)$", tok))


def actual_frame(en, words):
    toks = re.findall(
        r"[A-Za-z]+(?:['’-][A-Za-z]+)*|\d+(?:[.,]\d+)?|[^\sA-Za-z\d]",
        en or "")
    low = [t.lower() for t in toks]
    keep = [False] * len(toks)
    for cue in words or []:
        ct = re.findall(r"[A-Za-z]+(?:['’-][A-Za-z]+)*|\d+",
                        str(cue).lower())
        if not ct:
            continue
        for i in range(len(toks) - len(ct) + 1):
            if low[i:i + len(ct)] == ct:
                for j in range(i, i + len(ct)):
                    keep[j] = True
    for i, t in enumerate(low):
        if t in _FUNC_WORDS or _is_verbish(t) \
                or (t.endswith("ly") and len(t) > 3) \
                or re.fullmatch(r"\d+.*", t):
            keep[i] = True
        if i > 0 and toks[i][:1].isupper() \
                and toks[i - 1] not in (".", ";", ":"):
            keep[i] = True
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if not re.search(r"[A-Za-z\d]", t):
            out.append(t)
            i += 1
            continue
        if keep[i]:
            out.append(t)
            i += 1
            continue
        j = i
        while j < len(toks) and re.search(r"[A-Za-z\d]", toks[j]) \
                and not keep[j]:
            j += 1
        nxt = low[j] if j < len(toks) else ""
        prev = low[i - 1] if i > 0 else ""
        if out and out[-1].lower() in (
                "a", "an", "the", "my", "your", "his", "her", "its",
                "our", "their"):
            out.pop()
            prev = out[-1].lower() if out else ""
        # Clause start = start, after punctuation, or after a
        # subordinator/linker word.
        clause_start = i == 0 or prev in _SUBORDINATORS or prev in (
            ",", ";", ":", "however", "therefore", "moreover",
            "furthermore", "nevertheless", "admittedly", "overall",
            "instead", "meanwhile", "consequently", "and", "or")
        if clause_start and nxt in _AUX_MODAL:
            lab = "[chủ ngữ]"
        elif prev == "because" and nxt not in _AUX_MODAL:
            lab = "[mệnh đề lý do]"
        elif prev in _SUBORDINATORS and nxt not in _AUX_MODAL:
            lab = "[mệnh đề]"
        else:
            lab = "[nội dung]"
        out.append(lab)
        i = j
    if not any(x.startswith("[") for x in out):
        # Verbatim frame would be regenerated as meta downstream;
        # bracket the longest content word instead.
        cand = [k for k, x in enumerate(out)
                if re.fullmatch(r"[A-Za-z][A-Za-z'-]{3,}", x)
                and x.lower() not in _FUNC_WORDS]
        if cand:
            k = max(cand, key=lambda k: len(out[k]))
            out[k] = "[nội dung]"
    s = ""
    for t in out:
        if re.fullmatch(r"[^\sA-Za-z\d\[\]]", t) and t not in ("(", "“"):
            s += t
        else:
            if s and not s.endswith((" ", "(", "“", "-")):
                s += " "
            s += t
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace(" ,", ",").replace(" .", ".").replace(" ;", ";") \
         .replace(" :", ":")
    if not s.endswith("."):
        s += "."
    return s


def _has_meta(structure):
    return any(lab in _META_LABELS
               for lab in re.findall(r"\[([^\]]+)\]",
                                     str(structure or "")))


for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            if _has_meta(_r.get("structure")):
                _frame = actual_frame(_r["en"], _r.get("words"))
                if _frame and _frame != _r["structure"]:
                    _r["structure"] = _frame
                    touched.append((_year, _de, _stance, _section,
                                    _route, _slot))
                    bump("meta_frame_source")
for _side in HAND.values():
    for _r in _side.values():
        if isinstance(_r, dict) and _has_meta(_r.get("structure")):
            _frame = actual_frame(_r["en"], _r.get("words"))
            if _frame and _frame != _r["structure"]:
                _r["structure"] = _frame
                bump("meta_frame_handwriting")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        _tab3 = {x["slot"]: x for x in _st["tab3_sentence_structure"]}
        for _s in _st["slots"]:
            if _has_meta(_s.get("structure")):
                _frame = actual_frame(_s["en"], _s.get("words"))
                if _frame and _frame != _s["structure"]:
                    _s["structure"] = _frame
                    bump("meta_frame_academic_slot")
            _t = _tab3.get(_s["slot"])
            if _t is not None and _has_meta(_t.get("formula")):
                _frame = actual_frame(_t["example_en"],
                                      _s.get("words"))
                if _frame and _frame != _t["formula"]:
                    _t["formula"] = _frame
                    bump("meta_frame_tab3_formula")
        # Tab3 function follows slot title (de28 contrast etc.).
        for _s in _st["slots"]:
            _t = _tab3.get(_s["slot"])
            if _t is not None and _s.get("title") \
                    and _t.get("function") != _s["title"]:
                # Only where source title was deliberately changed
                # this round is this a no-op for other slots: titles
                # already match function corpus-wide except de28.
                if (_p["year"], _p["id"], _s["slot"]) == \
                        (2025, "de28", "b2s3"):
                    _t["function"] = _s["title"]
                    bump("tab3_function_de28")






# CORPUS frame typing: actual frames must not label a subject NP as
# a clause. (1) because + [mệnh đề lý do] that is really only the
# subject (verb/adverb/and/comma follows) consumes the whole reason
# clause; (2) [nội dung]/[mệnh đề] directly before a finite/modal
# verb is the subject NP; (3) prep + which + to V is a reduced
# relative to-infinitive frame. Idempotent.
# =====================================================================
_FINITE_NEXT = (
    "can|could|may|might|must|should|will|would|shall|is|are|was|"
    "were|has|have|cannot|does|did")


def _repair_frame(structure):
    s = str(structure or "")
    orig = s
    # (3) relative to-infinitive
    s = re.sub(
        r"\b(through|from|against|on|in|with) which to "
        r"(?:\[[^\]]+\]|[a-z]+(?:\s+\[[^\]]+\])?)",
        r"\1 which to [mệnh đề quan hệ rút gọn]", s)
    # (1) because-clause consumption
    for _ in range(4):
        m = re.search(r"\bbecause \[(?:mệnh đề lý do|chủ ngữ|nội dung)\]",
                      s)
        if not m:
            break
        rest = s[m.end():]
        stripped = rest.lstrip()
        if not stripped or stripped[0] in ".;":
            if "[mệnh đề lý do]" not in m.group(0):
                s = s[:m.start()] + "because [mệnh đề lý do]" + rest
            break
        if stripped.startswith(",") and re.match(
                r",\s+(although|while|whereas|but|so|which|who)\b",
                stripped):
            if "[mệnh đề lý do]" not in m.group(0):
                s = s[:m.start()] + "because [mệnh đề lý do]" + rest
            break
        nxt = (re.match(r"[A-Za-z']+", stripped) or [None])[0]
        if nxt and nxt.lower() in _AUX_MODAL:
            break  # subject NP + modal: correctly typed already
        if nxt and "[chủ ngữ]" in m.group(0) and (
                _is_verbish(nxt.lower())
                or re.search(r"(s|es)$", nxt.lower())):
            break  # subject NP + finite verb (remain/supports/can)
        # Consume to clause boundary.
        boundary = len(s)
        for bm in re.finditer(
                r";|\.\s|,\s+(?:although|while|whereas|but|so|which|"
                r"who)\b|\s+—\s+cụm then chốt:", s[m.end():]):
            boundary = m.end() + bm.start()
            break
        s = s[:m.start()] + "because [mệnh đề lý do]" + s[boundary:]
    # (2) subject NP before finite/modal
    s = re.sub(r"\[(?:nội dung|mệnh đề)\](?=\s+(?:"
               + _FINITE_NEXT + r")\b)", "[chủ ngữ]", s)
    if (orig.rstrip().endswith(".")
            or s.rstrip().endswith("because [mệnh đề lý do]")) \
            and not s.rstrip().endswith("."):
        s = s.rstrip() + "."
    return s if s != orig else orig


for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            _f = _repair_frame(_r.get("structure"))
            if _f != _r.get("structure"):
                _r["structure"] = _f
                touched.append((_year, _de, _stance, _section,
                                _route, _slot))
                bump("frame_repair_source")
for _side in HAND.values():
    for _r in _side.values():
        if isinstance(_r, dict):
            _f = _repair_frame(_r.get("structure"))
            if _f != _r.get("structure"):
                _r["structure"] = _f
                bump("frame_repair_handwriting")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        _tab3 = {x["slot"]: x for x in _st["tab3_sentence_structure"]}
        for _s in _st["slots"]:
            _f = _repair_frame(_s.get("structure"))
            if _f != _s.get("structure"):
                _s["structure"] = _f
                bump("frame_repair_academic_slot")
            _t = _tab3.get(_s["slot"])
            if _t is not None:
                _f = _repair_frame(_t.get("formula"))
                if _f != _t.get("formula"):
                    _t["formula"] = _f
                    bump("frame_repair_tab3_formula")

# CORPUS: truncated words cues + truncated ideas (exact sampled
# forms, scanned corpus-wide). A cue ending in a function word whose
# complement follows in the sentence is trimmed to its content head
# when that head is complete, otherwise extended into the sentence.
# An idea that is a mid-clause prefix of vi is completed to the full
# vi clause. Idempotent: fixed cues/ideas no longer match.
# =====================================================================
_FUNC_END = {
    "whose", "the", "a", "an", "of", "to", "for", "with", "without",
    "and", "or", "but", "than", "as", "in", "on", "at", "by", "from",
    "into", "over", "under", "that", "which", "who", "whom", "when",
    "where", "while", "because", "although", "if", "so", "such",
    "more", "most", "less", "very", "not", "no", "their", "its",
    "his", "her", "our", "your", "my", "this", "these", "those",
    "is", "are", "was", "were", "be", "been", "being", "can",
    "could", "may", "might", "should", "would", "will", "do",
    "does", "did", "have", "has", "had", "both", "either", "neither",
}
_KEEP_END = {"paying for", "depend on", "needs to have", "matter more",
             "sleep less", "share less", "receive less", "flown in"}


def _fix_cue(en, cue):
    toks = re.findall(r"[A-Za-z']+", cue.lower())
    if not toks or toks[-1] not in _FUNC_END:
        return cue
    if cue.lower() in _KEEP_END:
        return cue
    idx = en.lower().find(cue.lower())
    if idx < 0:
        return cue
    after = en[idx + len(cue):]
    if not re.match(r"\s+[A-Za-z]", after):
        return cue  # stranded at sentence end: complete as written
    head = cue.split()
    while head and re.sub(r"[^A-Za-z']", "", head[-1]).lower() \
            in _FUNC_END:
        head.pop()
    head_toks = re.findall(r"[A-Za-z']+", " ".join(head).lower())
    # Attribution-only or possessive heads need extension, not trim.
    if len(head_toks) >= 2 and head_toks[-1] not in (
            "argue", "argues", "believe", "believes", "think",
            "thinks", "claim", "claims", "say", "says"):
        return " ".join(head)
    # Extend into the sentence until a content word completes it.
    ext = cue
    rest = after
    for _ in range(5):
        m = re.match(r"(\s+[A-Za-z][A-Za-z'-]*)", rest)
        if not m:
            break
        ext += m.group(1)
        rest = rest[m.end():]
        last = re.findall(r"[A-Za-z']+", ext.lower())[-1]
        if last not in _FUNC_END and len(
                re.findall(r"[A-Za-z']+", ext)) >= 3:
            break
    return ext


def _fix_idea(idea, vi):
    core = idea.split(": ", 1)[1] if ": " in idea and \
        len(idea.split(": ", 1)[0]) < 40 else idea
    prefix = idea[:len(idea) - len(core)]
    norm = lambda t: re.sub(r"\s+", " ", t.strip().lower().rstrip("."))
    c, v = norm(core), norm(vi)
    if v.startswith(c) and len(c) < len(v) and \
            not v[len(c):].startswith((",", ";", ":", ".")):
        return prefix + vi.strip().rstrip(".")
    if idea.strip().endswith("không gì hơn là"):
        return idea.strip() + " hoạt động giải trí cho một số người"
    return idea


for _year in (2025, 2026):
    for _de in SRC[_year]:
        for _stance, _section, _route, _slot in all_records(_year, _de):
            _r = rec(_year, _de, _stance, _section, _route, _slot)
            _words = [_fix_cue(_r["en"], w) for w in _r["words"]]
            _idea = _fix_idea(_r["idea"], _r["vi"])
            if _words != _r["words"] or _idea != _r["idea"]:
                for _old, _new in zip(_r["words"], _words):
                    if _old != _new and _old in _r.get("structure", ""):
                        _r["structure"] = _r["structure"].replace(
                            _old, _new)
                _r["words"] = _words
                _r["idea"] = _idea
                touched.append((_year, _de, _stance, _section,
                                _route, _slot))
                bump("truncated_cue_idea_source")
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        for _s in _st["slots"]:
            _words = [_fix_cue(_s["en"], w) for w in _s["words"]]
            _idea = _fix_idea(_s["idea"], _s["vi"])
            if _words != _s["words"] or _idea != _s["idea"]:
                for _old, _new in zip(_s["words"], _words):
                    if _old != _new and _old in _s.get("structure", ""):
                        _s["structure"] = _s["structure"].replace(
                            _old, _new)
                _s["words"] = _words
                _s["idea"] = _idea
                bump("truncated_cue_idea_academic")


# Assembly repairs exposed by regeneration: By+V-ing list chunks cut
# at the first comma, and de21 chunks stale after can-impose rewrite.
_ASM_FIX = {
    "By offering free books, study spaces, and community programmes, libraries serve as vital hubs for education and social connection.":
        [("c1", "adverbial",
          "By offering free books, study spaces, and community programmes,"),
         ("c2", "subject_np", "libraries"),
         ("c3", "verb_phrase", "serve"),
         ("c4", "complement",
          "as vital hubs for education and social connection")],
    "By promoting electric vehicles, public transport, and urban planning that reduces car dependence, governments can cut overall emissions more effectively.":
        [("c1", "adverbial",
          "By promoting electric vehicles, public transport, and urban planning that reduces car dependence,"),
         ("c2", "subject_np", "governments"),
         ("c3", "verb_phrase", "can cut"),
         ("c4", "complement", "overall emissions more effectively")],
}
for _p in ACAD["prompts"]:
    for _st in _p["stances"].values():
        for _t in _st["tab3_sentence_structure"]:
            _fix = _ASM_FIX.get(_t["example_en"])
            if _fix and isinstance(_t.get("assembly"), dict):
                _want = [{"id": i, "role": r, "text": x}
                         for i, r, x in _fix]
                if _t["assembly"].get("chunks") != _want:
                    _t["assembly"]["chunks"] = _want
                    _t["assembly"]["precedence"] = [
                        ["c2", "c3"], ["c3", "c4"]]
                    _t["assembly"]["movable"] = [{
                        "ids": ["c1"],
                        "variants": {"c1": {
                            "initial": _fix[0][2],
                            "final": ", " + _fix[0][2][0].lower()
                            + _fix[0][2][1:-1]}}}]
                    bump("assembly_by_list_repair")
            # de21 stale can-impose chunks
            _a = _t.get("assembly")
            _parts = _a if isinstance(_a, list) else [_a] if _a else []
            for _part in _parts:
                for _ch in _part.get("chunks", []):
                    _new = _ch["text"].replace(
                        "because very long supply chains can impose",
                        "because very long supply chains impose").replace(
                        "environmental or local-market costs",
                        "environmental and local-market costs").replace(
                        "avoidable environmental or local-market costs,",
                        "avoidable environmental and local-market costs,")
                    if _ch["text"] == "can impose" and \
                            "impose avoidable" in _t["example_en"]:
                        _new = "impose"
                    if _new != _ch["text"]:
                        _ch["text"] = _new
                        bump("assembly_de21_repair")


# de98 structure field still carried the can-outweigh hedge.
for _stance, _section, _route, _slot in all_records(2026, "de98"):
    _r = rec(2026, "de98", _stance, _section, _route, _slot)
    if "can outweigh" in (_r.get("structure") or ""):
        _r["structure"] = _r["structure"].replace(
            "can outweigh", "outweigh")
        touched.append((2026, "de98", _stance, _section, _route, _slot))
        bump("structure_de98")


# Frame-typing repairs: because + NP subject with bare plural verb,
# and makes + where indirect question mislabelled as context clause.
structure_replace(
    2026, "de98",
    "I largely disagree that the frequent replacement of [món truyền thống] is negative for [gia đình và xã hội], because [lợi ích] outweigh [mất mát].",
    "I largely disagree that the frequent replacement of [món truyền thống] is negative for [gia đình và xã hội], because [mệnh đề lý do: lợi ích vượt mất mát].")
structure_replace(
    2026, "de20",
    "[luận điểm chính của đoạn] + when [mệnh đề thời gian/điều kiện] + where [mệnh đề bối cảnh] — cụm then chốt: to consumers.",
    "[luận điểm chính của đoạn] + when [mệnh đề thời gian/điều kiện] + makes where it was produced visible to consumers.")

# Tab4: rebuild every chain from actual slot vi (corpus sync).
tab4_chain_only = set()
for _p in ACAD["prompts"]:
    for _sid in _p["stances"]:
        tab4_chain_only.add((_p["year"], _p["id"], _sid))

# =====================================================================
# Sync academic slots/tab3 for touched representative records;
# position/label; tab4 pairs + rebuilt chains
# =====================================================================
def rep_route(year, de, stance, section):
    routes = SRC[year][de]["stances"][stance][section]
    return "primary" if "primary" in routes else next(iter(routes))


synced = set()
for year, de, stance, section, route, slot in touched:
    acad_stance = PROMPTS[(year, de)]["stances"].get(stance)
    if not acad_stance:
        continue
    acad_slot = next((s for s in acad_stance["slots"]
                      if s["slot"] == slot), None)
    if not acad_slot:
        continue
    if section in ("body1", "body2"):
        if acad_slot.get("route") not in (
                route, rep_route(year, de, stance, section)):
            continue
        if route != acad_slot.get("route") and \
                route != rep_route(year, de, stance, section):
            continue
    key = (year, de, stance, slot)
    if key in synced:
        continue
    synced.add(key)
    src_r = rec(year, de, stance, section, route, slot)
    acad_slot["en"], acad_slot["vi"], acad_slot["idea"] = (
        src_r["en"], src_r["vi"], src_r["idea"])
    acad_slot["words"] = list(src_r["words"])
    acad_slot["structure"] = src_r["structure"]
    if "title" in src_r:
        acad_slot["title"] = src_r["title"]
    for t in acad_stance["tab3_sentence_structure"]:
        if t["slot"] == slot:
            t["example_en"] = acad_slot["en"]
            t["formula"] = acad_slot["structure"]
            t["function"] = acad_slot["title"]
            break
counts["synced_slots"] = len(synced)

for (year, de), pairs in tab4_pairs.items():
    pairs = sorted(set(pairs), key=lambda x: -len(x[0]))
    for stance in PROMPTS[(year, de)]["stances"].values():
        for a, b in pairs:
            stance["position"] = stance["position"].replace(a, b)
        chains = []
        for c in stance["tab4_argument_chain"]:
            for a, b in pairs:
                c = c.replace(a, b)
            chains.append(c)
        stance["tab4_argument_chain"] = chains
for (year, de, stance), pos in positions.items():
    PROMPTS[(year, de)]["stances"][stance]["position"] = pos
for (year, de, stance), label in labels.items():
    PROMPTS[(year, de)]["stances"][stance]["label"] = label

# Sync every academic slot of a rebuilt stance from source first.
sync_rebuild = 0
for year, de, stance_id in sorted(rebuild_tab4):
    stance = PROMPTS[(year, de)]["stances"].get(stance_id)
    if not stance:
        continue
    for acad_slot in stance["slots"]:
        section, slot = acad_slot["section"], acad_slot["slot"]
        route = acad_slot.get("route")
        try:
            if section in ("intro", "conclusion"):
                src_r = rec(year, de, stance_id, section, None, slot)
            else:
                routes = SRC[year][de]["stances"][stance_id][section]
                if route not in routes or slot not in routes[route]:
                    route = rep_route(year, de, stance_id, section)
                src_r = rec(year, de, stance_id, section, route, slot)
        except KeyError:
            continue
        changed = any(acad_slot[k] != src_r[k] for k in
                      ("en", "vi", "idea", "structure")
                      if k in acad_slot and k in src_r)
        if acad_slot.get("words") != list(src_r["words"]):
            changed = True
        if not changed:
            continue
        acad_slot["en"], acad_slot["vi"], acad_slot["idea"] = (
            src_r["en"], src_r["vi"], src_r["idea"])
        acad_slot["words"] = list(src_r["words"])
        acad_slot["structure"] = src_r["structure"]
        if "title" in src_r:
            acad_slot["title"] = src_r["title"]
        for t in stance["tab3_sentence_structure"]:
            if t["slot"] == slot:
                t["example_en"] = acad_slot["en"]
                t["formula"] = acad_slot["structure"]
                t["function"] = acad_slot["title"]
                break
        sync_rebuild += 1
counts["sync_rebuild_slots"] = sync_rebuild

rebuilt = 0
for year, de, stance_id in sorted(rebuild_tab4 | tab4_chain_only):
    stance = PROMPTS[(year, de)]["stances"].get(stance_id)
    if not stance:
        continue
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
                s["vi"].rstrip(".") for s in by_section[section])
                + ".")
    if by_section.get("conclusion"):
        chains.append("Kết bài: " + " → ".join(
            s["vi"].rstrip(".") for s in by_section["conclusion"])
            + ".")
    if chains and stance["tab4_argument_chain"] != chains:
        stance["tab4_argument_chain"] = chains
        rebuilt += 1
counts["tab4_rebuilt"] = rebuilt


# =====================================================================
# TAB2 same-term IPA canonicalisation (tab2 term, topic-pair term,
# topic-pair near-synonym). Canonical variant: dictionary segmental
# hand overrides first, then fuller schwa forms (əl/ən over syllabic
# l/n), then majority, then more stress marks. Opportunity cost
# stress is fixed explicitly: secondary on op-, primary on -tu-
# and on cost.
# =====================================================================
IPA_OVERRIDE = {
    "recurring": "/rɪˈkɜːrɪŋ/",
    "opportunity cost": "/ˌɒpəˈtjuːnəti ˈkɒst/",
    "well-being": "/ˌwelˈbiːɪŋ/",
    "access to education": "/ˈækses tuː ˌedʒʊˈkeɪʃən/",
    "university education": "/ˌjuːnɪˈvɜːsəti ˌedʒʊˈkeɪʃən/",
    "family bonds": "/ˈfæməli bɒndz/",
    "innovation": "/ˌɪnəˈveɪʃən/",
    "low-income families": "/ˌləʊ ˈɪŋkʌm ˈfæməliz/",
    "low-income households": "/ˌləʊ ˈɪŋkʌm ˈhaʊshəʊldz/",
    "nutritious": "/njuːˈtrɪʃəs/",
    "a nutritionally varied diet":
        "/ə njuːˈtrɪʃənəli ˈveərid ˈdaɪət/",
    "occupational skills": "/ˌɒkjʊˈpeɪʃənəl skɪlz/",
    "perseverance": "/ˌpɜːsɪˈvɪərəns/",
    "pollination": "/ˌpɒləˈneɪʃən/",
    "population growth": "/ˌpɒpjʊˈleɪʃən ɡrəʊθ/",
    "private vehicles": "/ˈpraɪvət ˈviːəklz/",
    "public resources": "/ˈpʌblɪk rɪˈzɔːsɪz/",
    "stimulate demand": "/ˈstɪmjəleɪt dɪˈmɑːnd/",
    "displace": "/dɪˈspleɪs/",
    "displace sleep": "/dɪˈspleɪs sliːp/",
    "prestige": "/presˈtiːʒ/",
    "face-to-face interaction": "/ˌfeɪs tə ˈfeɪs ˌɪntərˈækʃən/",
    "peer interaction": "/pɪə ˌɪntərˈækʃən/",
    "electronic interaction": "/ɪˌlekˈtrɒnɪk ˌɪntərˈækʃən/",
    "graduated licensing": "/ˈɡrædʒueɪtɪd ˈlaɪsənsɪŋ/",
}


def _ipa_score(ipa, freq):
    schwa = ipa.count("əl") + ipa.count("ən")
    syllabic = len(re.findall(r"[ʃʒsztdmnfv]n(?=[\s/]|$)", ipa)) \
        + len(re.findall(r"[btdkɡpf]l(?=[\s/]|$)", ipa))
    return (schwa - syllabic, freq, ipa.count("ˈ"))


def canonicalise_ipa(getters_setters):
    """getters_setters: list of (term_lower, get_ipa, set_ipa)."""
    groups = collections.defaultdict(list)
    for term, get, set_ in getters_setters:
        groups[term].append((get, set_))
    changed = 0
    for term, items in groups.items():
        variants = collections.Counter(get() for get, _ in items)
        if term in IPA_OVERRIDE:
            canon = IPA_OVERRIDE[term]
        elif len(variants) == 1:
            continue
        else:
            canon = max(variants,
                        key=lambda ipa: _ipa_score(ipa, variants[ipa]))
        for get, set_ in items:
            if get() != canon:
                set_(canon)
                changed += 1
    return changed


_term_items = []
_near_items = []
for p in ACAD["prompts"]:
    for v in p["tab2_vocabulary"]:
        _term_items.append((
            v["term"].lower(),
            (lambda v=v: v["ipa_br"]),
            (lambda ipa, v=v: v.__setitem__("ipa_br", ipa))))
    pair = p.get("topic_pair_correction")
    if pair:
        _term_items.append((
            pair["term"].lower(),
            (lambda pair=pair: pair["ipa_br"]),
            (lambda ipa, pair=pair: pair.__setitem__("ipa_br", ipa))))
        _near_items.append((
            pair["near_synonym"].lower(),
            (lambda pair=pair: pair["near_synonym_ipa_br"]),
            (lambda ipa, pair=pair: pair.__setitem__(
                "near_synonym_ipa_br", ipa))))
counts["ipa_term_canonicalised"] = canonicalise_ipa(_term_items)
counts["ipa_near_canonicalised"] = canonicalise_ipa(_near_items)

# Tab3 formula/slot-structure duplicated adjacent English phrase
# (round10 key-phrase extension can leave "... sporting events
# sporting events" tails in academic slot structure + formula;
# source structure is clean). Sync both back to the source
# representative structure. Exact mangled forms from an earlier
# cleaner draft are repaired the same way.
def _has_dup_phrase(text):
    outside = re.sub(r"\[[^\]]*\]", " [] ", str(text or ""))
    toks = [(m.group(0).lower(), m.start(), m.end())
            for m in re.finditer(r"[A-Za-z][A-Za-z'-]{2,}", outside)]
    for n in (3, 2, 1):
        for i in range(len(toks) - 2 * n + 1):
            a = [x[0] for x in toks[i:i + n]]
            b = [x[0] for x in toks[i + n:i + 2 * n]]
            if a != b:
                continue
            if n == 1 and a[0] in ("face", "week", "side", "step"):
                continue
            seg = outside[toks[i][1]:toks[i + 2 * n - 1][2]]
            if re.fullmatch(r"[A-Za-z' -]+", seg):
                return True
    return False


_MANGLED = ("is a reason is a to exclude", "spending it it on",
            "is a is a reason to exclude", "than it spending it on")
for _p in ACAD["prompts"]:
    _year, _de = _p["year"], _p["id"]
    for _sid, _st in _p["stances"].items():
        _tab3 = {x["slot"]: x
                 for x in _st["tab3_sentence_structure"]}
        for _s in _st["slots"]:
            _t = _tab3.get(_s["slot"])
            _bad = _has_dup_phrase(_s["structure"]) or (
                _t and _has_dup_phrase(_t["formula"])) or any(
                m in _s["structure"] or (_t and m in _t["formula"])
                for m in _MANGLED)
            if not _bad:
                continue
            _sec, _slot = _s["section"], _s["slot"]
            try:
                if _sec in ("intro", "conclusion"):
                    _src = rec(_year, _de, _sid, _sec, None, _slot)
                else:
                    _routes = SRC[_year][_de]["stances"][_sid][_sec]
                    _route = _s.get("route")
                    if _route not in _routes or \
                            _slot not in _routes[_route]:
                        _route = rep_route(_year, _de, _sid, _sec)
                    _src = rec(_year, _de, _sid, _sec, _route, _slot)
            except KeyError:
                continue
            if _s["structure"] != _src["structure"]:
                _s["structure"] = _src["structure"]
                bump("slot_structure_dup_synced")
            if _t and _t["formula"] != _src["structure"]:
                _t["formula"] = _src["structure"]
                bump("tab3_formula_dup_synced")


# =====================================================================
# TAB2 attestation: in_sentence only when the term is verbatim in
# an academic slot sentence learners see. Prompt-only attestation
# is expansion. Runs after slot sync/tab4 rebuild.
# =====================================================================
for prompt in ACAD["prompts"]:
    corpus = "\n".join(
        s["en"] for st in prompt["stances"].values()
        for s in st["slots"]).lower()
    for v in prompt["tab2_vocabulary"]:
        want = "in_sentence" if v["term"].lower() in corpus \
            else "expansion"
        if v["usage_kind"] != want:
            v["usage_kind"] = want
            bump("tab2_attestation_" + want)

counts["missing_exact"] = len(missing)
for m in missing:
    print("MISSING", m)

(ROOT / "2025.json").write_text(
    json.dumps(SRC[2025], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "2026.json").write_text(
    json.dumps(SRC[2026], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "handwriting.json").write_text(
    json.dumps(HAND, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "academic-v2.json").write_text(
    json.dumps(ACAD, ensure_ascii=False, indent=1) + "\n",
    encoding="utf-8")
print(json.dumps(dict(counts), ensure_ascii=False, indent=1))
