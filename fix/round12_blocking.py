#!/usr/bin/env python3
"""Round-12 (audit round 7) BLOCKING data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) only. No language-lab.js/index/docs,
no commit/push/merge/deploy. Idempotent: exact-match edits are
no-ops once applied; corpus rules find nothing on re-run.

Run: python3 fix/round12_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py && node fix/round8_js_academic.mjs \
  && node check.js
"""
import collections
import itertools
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = {2025: json.loads((ROOT / "2025.json").read_text(encoding="utf-8")),
       2026: json.loads((ROOT / "2026.json").read_text(encoding="utf-8"))}
ACAD = json.loads((ROOT / "academic-v2.json").read_text(encoding="utf-8"))
PROMPTS = {(p["year"], p["id"]): p for p in ACAD["prompts"]}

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
    if en is not None and r["en"] == en and vi is not None \
            and r["vi"] == vi:
        if structure is None or r.get("structure") == structure:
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
        add_pair(year, de,
                 old_vi.rstrip(".")[0].lower() + old_vi.rstrip(".")[1:],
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
                     words=None, structure=None, stances=None):
    n = 0
    for stance, section, route, slot in all_records(year, de, stances):
        if rec(year, de, stance, section, route, slot)["en"] == old_en:
            set_rec(year, de, stance, section, route, slot, en=en, vi=vi,
                    idea=idea, words=words, structure=structure)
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
        if en != r["en"] or vi != r["vi"]:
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


def tab1_list(year, de, field, idx, text):
    lst = PROMPTS[(year, de)]["tab1_paraphrase"][field]
    if lst[idx] != text:
        lst[idx] = text
        bump("tab1_list")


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


# =====================================================================
# 2026 exact
# =====================================================================
# --- de154: should own != requiring everyone (tab1/intro/conclusion) ---
tab1(2026, "de154", 0,
     en="Whether the disadvantages for society if everyone owned a "
        "car, a television and a refrigerator would outweigh the "
        "advantages remains a subject of debate.",
     vi="Việc bất lợi đối với xã hội nếu mọi người đều sở hữu ô tô, "
        "tivi và tủ lạnh có lớn hơn lợi ích hay không vẫn gây tranh "
        "luận.",
     note="Giữ everyone should own ở mức mọi người đều sở hữu, cả ba "
          "vật và for society; không đổi should thành requiring.")
tab1(2026, "de154", 1,
     en="If everyone owned a car, a TV and a fridge, there would be "
        "benefits, but it is debated whether the social costs would "
        "be greater.",
     vi="Nếu mọi người đều sở hữu ô tô, tivi và tủ lạnh thì có lợi "
        "ích, nhưng chi phí xã hội có lớn hơn hay không vẫn gây "
        "tranh luận.",
     note="Everyone owned giữ lượng từ phổ quát của should own; "
          "không thêm cơ chế buộc sở hữu.")
replace_matching(
    2026, "de154",
    "Whether the disadvantages for society of requiring everyone to "
    "own a car, a television and a refrigerator outweigh the "
    "advantages remains a subject of debate.",
    en="Whether the disadvantages for society if everyone owned a "
       "car, a television and a refrigerator would outweigh the "
       "advantages remains a subject of debate.",
    vi="Việc những bất lợi đối với xã hội nếu mọi người đều sở hữu "
       "ô tô, tivi và tủ lạnh có lớn hơn lợi ích hay không vẫn là "
       "một chủ đề gây tranh luận.",
    words=["everyone owned", "disadvantages for society"],
    structure="Whether the disadvantages for society if everyone "
              "owned [ô tô, tivi, tủ lạnh] would outweigh the "
              "advantages remains a subject of debate.")
phrase_replace(2026, "de154",
               en_pairs=[("universal ownership would impose",
                          "everyone owning these goods would impose"),
                         ("Universal ownership would impose",
                          "Everyone owning these goods would impose"),
                         ("the disadvantages of universal ownership",
                          "the disadvantages if everyone owned a car, "
                          "a TV and a fridge"),
                         ("the advantages of universal ownership",
                          "the advantages if everyone owned a car, "
                          "a TV and a fridge"),
                         ("requiring ownership regardless of need adds",
                          "ownership by everyone regardless of need "
                          "adds")],
               vi_pairs=[("sở hữu phổ quát sẽ tạo",
                          "việc mọi người đều sở hữu sẽ tạo"),
                         ("Sở hữu phổ quát sẽ tạo",
                          "Việc mọi người đều sở hữu sẽ tạo"),
                         ("bất lợi của sở hữu phổ cập",
                          "bất lợi nếu mọi người đều sở hữu ô tô, "
                          "tivi và tủ lạnh"),
                         ("lợi ích của sở hữu phổ quát",
                          "lợi ích nếu mọi người đều sở hữu ô tô, "
                          "tivi và tủ lạnh"),
                         ("đòi sở hữu bất kể nhu cầu",
                          "sở hữu của mọi người bất kể nhu cầu")])
for sid in ("disadvantages_outweigh", "advantages_outweigh"):
    set_position(2026, "de154", sid, rebuild=True)

# --- de98: claimed downgrade; largely_disagree must refute the
#     frequent-replacement proposition, not occasional fast food ---
tab1(2026, "de98", 0,
     en="Traditional foods are being displaced by international fast "
        "foods in many countries, with negative effects on families "
        "and societies.",
     vi="Ở nhiều quốc gia, món ăn truyền thống đang bị đồ ăn nhanh "
        "quốc tế thay thế, gây ảnh hưởng tiêu cực cho gia đình và "
        "xã hội.",
     note="Giữ negative effects là nhận định của đề; không hạ thành "
          "claimed effects.")
LD = {"largely_disagree"}
set_position(
    2026, "de98", "largely_disagree",
    pos="Tôi phần lớn không đồng ý rằng việc đồ ăn nhanh quốc tế "
        "thay thế món ăn truyền thống gây ảnh hưởng tiêu cực cho "
        "gia đình và xã hội: ngay cả khi thay thế diễn ra thường "
        "xuyên, lựa chọn rộng hơn, tiết kiệm thời gian và sự thích "
        "nghi của món ăn địa phương có thể mang lại lợi ích lớn hơn "
        "tác hại.",
    label="Phần lớn không đồng ý: thay thế thường xuyên không tự "
          "thân gây hại",
    rebuild=True)
replace_matching(
    2026, "de98",
    "I largely disagree that replacing traditional meals with "
    "international fast food harms families and local communities. "
    "International food can widen choice, save time and become part "
    "of a varied local food culture, although highly processed food "
    "can harm health and family routines when it becomes a frequent "
    "default.",
    en="I largely disagree that the replacement of traditional foods "
       "by international fast foods has a negative effect on "
       "families and societies: even where the replacement is "
       "frequent, wider choice, saved time and local adaptation can "
       "outweigh the harm.",
    vi="Tôi phần lớn không đồng ý rằng việc đồ ăn nhanh quốc tế thay "
       "thế món ăn truyền thống gây ảnh hưởng tiêu cực cho gia đình "
       "và xã hội: ngay cả khi thay thế diễn ra thường xuyên, lựa "
       "chọn rộng hơn, tiết kiệm thời gian và sự thích nghi của món "
       "ăn địa phương có thể mang lại lợi ích lớn hơn tác hại.",
    words=["largely disagree", "even where the replacement is "
            "frequent"],
    structure="I largely disagree that [thay thế] has a negative "
              "effect on [gia đình và xã hội]: even where the "
              "replacement is frequent, [lợi ích] can outweigh the "
              "harm.",
    stances=LD)
replace_matching(
    2026, "de98",
    "Admittedly, replacing traditional meals with international "
    "fast food can harm health and family routines when highly "
    "processed food becomes a frequent default.",
    en="Admittedly, frequent replacement can weaken shared cooking "
       "routines and reduce everyday demand for traditional food "
       "stalls.",
    vi="Phải thừa nhận rằng thay thế thường xuyên có thể làm yếu "
       "nếp cùng nấu ăn và giảm nhu cầu thường ngày đối với các "
       "quán ăn truyền thống.",
    words=["frequent replacement", "shared cooking routines"],
    structure="Admittedly, frequent replacement can weaken [nếp "
              "nấu chung] and reduce [nhu cầu đối với quán truyền "
              "thống].",
    stances=LD)
replace_matching(
    2026, "de98",
    "Fast food is often designed for convenience and may contain "
    "high levels of salt, fat or sugar, while takeaway eating can "
    "reduce shared preparation and family mealtimes.",
    en="Those losses are real, but they describe particular menus "
       "and eating habits rather than international fast food as "
       "such, whose recipes and prices vary widely.",
    vi="Những mất mát đó là có thật, nhưng chúng mô tả thực đơn và "
       "thói quen ăn uống cụ thể chứ không phải đồ ăn nhanh quốc tế "
       "nói chung, vốn có công thức và giá cả rất khác nhau.",
    words=["particular menus", "vary widely"],
    structure="Those losses describe [thực đơn/thói quen cụ thể] "
              "rather than [đồ ăn nhanh quốc tế] as such, whose "
              "[công thức và giá] vary widely.",
    stances=LD)
replace_matching(
    2026, "de98",
    "International food is not inherently negative because it can "
    "increase choice, save time and become part of a diverse local "
    "food culture.",
    en="More importantly, even frequent replacement can benefit "
       "families and societies by widening choice, saving time and "
       "creating local businesses that adapt global dishes to local "
       "tastes.",
    vi="Quan trọng hơn, ngay cả thay thế thường xuyên cũng có thể "
       "có lợi cho gia đình và xã hội bằng cách mở rộng lựa chọn, "
       "tiết kiệm thời gian và tạo cơ sở địa phương điều chỉnh món "
       "toàn cầu theo khẩu vị bản địa.",
    words=["even frequent replacement", "adapt global dishes"],
    structure="More importantly, even frequent replacement can "
              "benefit [gia đình và xã hội] by [lựa chọn, thời "
              "gian, cơ sở địa phương].",
    stances=LD)
replace_matching(
    2026, "de98",
    "Families can consume fast food occasionally while continuing "
    "to cook traditional dishes, and restaurants may adapt global "
    "products to local tastes.",
    en="A family that regularly buys an adapted international dish "
       "can still eat together, while the outlet itself may employ "
       "local staff and buy from local suppliers.",
    vi="Gia đình thường xuyên mua món quốc tế đã được điều chỉnh "
       "vẫn có thể ăn cùng nhau, còn cơ sở bán món đó có thể thuê "
       "nhân viên địa phương và mua nguyên liệu từ nhà cung cấp địa "
       "phương.",
    words=["regularly buys", "local suppliers"],
    structure="A family that regularly buys [món quốc tế đã điều "
              "chỉnh] can still eat together, while [cơ sở] may "
              "employ local staff and buy from local suppliers.",
    stances=LD)
replace_matching(
    2026, "de98",
    "I largely disagree that international fast food harms families "
    "and societies. Occasional fast food can sit alongside "
    "traditional cooking, and the distinction that matters is "
    "frequency, not origin.",
    en="I largely disagree that the frequent replacement of "
       "traditional foods by international fast foods is negative "
       "for families and societies, because wider choice, saved "
       "time and local adaptation can outweigh the loss of some "
       "shared cooking routines.",
    vi="Tôi phần lớn không đồng ý rằng việc đồ ăn nhanh quốc tế "
       "thường xuyên thay thế món ăn truyền thống là tiêu cực đối "
       "với gia đình và xã hội, vì lựa chọn rộng hơn, tiết kiệm "
       "thời gian và sự thích nghi địa phương có thể lớn hơn mất "
       "mát về một số nếp nấu ăn chung.",
    words=["frequent replacement", "outweigh the loss"],
    structure="I largely disagree that the frequent replacement of "
              "[món truyền thống] is negative for [gia đình và xã "
              "hội], because [lợi ích] can outweigh [mất mát].",
    stances=LD)
# alt-route branches of largely_disagree: stall-loss example becomes
# an adaptation example; occasional-meal example becomes frequent.
for old, new, vi, words in [
    ("A stall selling a traditional dish may depend on regular "
     "local customers who can buy a fast-food meal for a similar "
     "price.",
     "A traditional stall can respond to frequent fast-food "
     "competition by offering its own dish in a quicker, portable "
     "form.",
     "Quán truyền thống có thể ứng phó với cạnh tranh đồ ăn nhanh "
     "thường xuyên bằng cách bán món của mình dưới dạng nhanh và "
     "dễ mang đi hơn.",
     ["frequent fast-food competition", "portable form"]),
    ("If enough customers switch, the stallholder may have fewer "
     "reasons to prepare the dish daily or teach someone else how "
     "to make it.",
     "Keeping the dish on sale every day preserves both the recipe "
     "and the skill of preparing it.",
     "Việc tiếp tục bán món ăn mỗi ngày giữ lại cả công thức lẫn "
     "kỹ năng chế biến món đó.",
     ["every day", "preserves both the recipe"]),
    ("The community can then lose a place where younger people "
     "encounter the dish and learn the skills associated with it.",
     "Younger customers therefore still encounter the traditional "
     "dish, even though the format in which they buy it has "
     "changed.",
     "Khách hàng trẻ vì vậy vẫn tiếp xúc với món truyền thống, dù "
     "hình thức mua món đã thay đổi.",
     ["still encounter", "traditional dish"]),
    ("A family whose evening plans change unexpectedly may buy a "
     "quick meal on the way home.",
     "A family that buys international fast food several evenings "
     "a week can use the saved cooking time for homework, rest or "
     "eating together without rushing.",
     "Gia đình mua đồ ăn nhanh quốc tế vài buổi tối mỗi tuần có "
     "thể dùng thời gian nấu ăn tiết kiệm được cho bài tập, nghỉ "
     "ngơi hoặc ăn cùng nhau mà không vội vã.",
     ["several evenings a week", "saved cooking time"]),
    ("The time saved can be useful when nobody has had a chance to "
     "shop or prepare ingredients.",
     "The benefit comes from the regularity of the time saved, "
     "not from a one-off emergency meal.",
     "Lợi ích đến từ thời gian tiết kiệm được đều đặn, không phải "
     "từ một bữa ăn khẩn cấp duy nhất.",
     ["regularity of the time saved", "one-off emergency meal"]),
    ("The same family can still cook its usual dishes on other "
     "evenings and pass those recipes on to children.",
     "Society gains the same kind of benefit when frequent demand "
     "supports local outlets, delivery work and suppliers rather "
     "than only occasional purchases.",
     "Xã hội nhận lợi ích tương tự khi nhu cầu thường xuyên nuôi "
     "các cơ sở địa phương, việc giao hàng và nhà cung cấp thay vì "
     "chỉ những lần mua thỉnh thoảng.",
     ["frequent demand", "local outlets"]),
]:
    replace_matching(2026, "de98", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=LD)
# primary branch/detail/result of largely_disagree body1/body2
for stance, section, route, slot, en, vi, words in [
    ("largely_disagree", "body1", "primary", "b1_six_p_branch",
     "If each family member buys a separate meal after work or "
     "school, they can eat as soon as they get home.",
     "Nếu mỗi thành viên mua suất riêng sau giờ làm hoặc học, họ "
     "có thể ăn ngay khi về nhà.",
     ["separate meal", "as soon as they get home"]),
]:
    pass  # concession example may stay: it supports the conceded loss

# --- de37: diet scope; no health/lifestyle expansion, no primary ---
phrase_replace(
    2026, "de37",
    en_pairs=[
        ("responsible for their own health and diet, because the "
         "daily food and activity choices that shape health can only "
         "be made by the individuals themselves",
         "responsible for their own diet, because the daily food "
         "choices that shape a diet can only be made by the "
         "individuals themselves"),
        ("take responsibility for the everyday health choices they "
         "can control",
         "take responsibility for the everyday food choices they "
         "can control"),
        ("individuals still make daily food and activity choices",
         "individuals still make daily food choices"),
        ("take primary responsibility for their diet and lifestyle "
         "choices",
         "take responsibility for their own diet"),
        ("take primary responsibility for diet and lifestyle "
         "choices because these habits affect long-term health",
         "take responsibility for their own diet because they "
         "choose what they eat each day"),
        ("responsible for their everyday diet and lifestyle choices",
         "responsible for their everyday diet"),
        ("people manage daily habits while governments",
         "people manage their daily diet while governments"),
        ("the state primary responsibility because it has the power "
         "to protect public health by making healthy food easier to "
         "obtain and identify",
         "the state responsibility for ensuring a healthy diet "
         "because it has the power to make healthy food easier to "
         "obtain and identify"),
        ("state responsibility for public health argue that the "
         "state has both the power and the duty to protect public "
         "health through regulation and policy",
         "a government duty argue that the state has both the power "
         "and the duty to ensure citizens have a healthy diet "
         "through regulation and policy"),
        ("that the state has both the power and the duty to protect "
         "public health through regulation and policy",
         "that the state has both the power and the duty to ensure "
         "citizens have a healthy diet through regulation and policy"),
        ("individual responsibility for health argue",
         "individual responsibility for diet argue"),
        ("the power and the duty to protect public health by "
         "removing barriers to healthy eating",
         "the power and the duty to ensure a healthy diet by "
         "removing barriers to healthy eating"),
        ("both the power and the duty to protect public health, I "
         "believe individuals",
         "both the power and the duty to ensure citizens have a "
         "healthy diet, I believe individuals"),
    ],
    vi_pairs=[
        ("chịu trách nhiệm về sức khỏe và chế độ ăn uống của mình, "
         "vì những lựa chọn ăn uống và vận động hằng ngày định hình "
         "sức khỏe chỉ có thể do chính mỗi người đưa ra",
         "chịu trách nhiệm về chế độ ăn của mình, vì những lựa chọn "
         "ăn uống hằng ngày định hình chế độ ăn chỉ có thể do chính "
         "mỗi người đưa ra"),
        ("chịu trách nhiệm về lựa chọn sức khỏe hằng ngày",
         "chịu trách nhiệm về lựa chọn ăn uống hằng ngày"),
        ("cá nhân vẫn lựa chọn bữa ăn và hoạt động hằng ngày",
         "cá nhân vẫn lựa chọn bữa ăn hằng ngày"),
        ("chịu trách nhiệm chính đối với lựa chọn ăn uống và sinh "
         "hoạt của mình",
         "chịu trách nhiệm đối với chế độ ăn của mình"),
        ("chịu trách nhiệm chính về lựa chọn ăn uống và sinh hoạt "
         "vì những thói quen này ảnh hưởng đến sức khỏe lâu dài",
         "chịu trách nhiệm về chế độ ăn của mình vì họ chọn món ăn "
         "mỗi ngày"),
        ("chịu trách nhiệm chính đối với lựa chọn ăn uống và sinh "
         "hoạt vì những thói quen này ảnh hưởng đến sức khỏe lâu dài",
         "chịu trách nhiệm đối với chế độ ăn của mình vì họ chọn "
         "món ăn mỗi ngày"),
        ("chịu trách nhiệm về chế độ ăn và lối sống hằng ngày",
         "chịu trách nhiệm về chế độ ăn hằng ngày"),
        ("cá nhân điều chỉnh thói quen hằng ngày",
         "cá nhân quản lý chế độ ăn hằng ngày"),
        ("nhà nước chịu trách nhiệm chính vì có thể bảo vệ sức khỏe "
         "cộng đồng bằng cách giúp người dân dễ tìm mua và nhận biết "
         "thực phẩm lành mạnh",
         "nhà nước có trách nhiệm bảo đảm chế độ ăn lành mạnh vì có "
         "thể giúp người dân dễ tìm mua và nhận biết thực phẩm lành "
         "mạnh"),
        ("trách nhiệm của nhà nước về sức khỏe cộng đồng cho rằng "
         "nhà nước có cả quyền lực và nghĩa vụ bảo vệ sức khỏe cộng "
         "đồng thông qua quy định và chính sách",
         "nghĩa vụ của chính phủ cho rằng nhà nước có cả quyền lực "
         "và nghĩa vụ bảo đảm công dân có chế độ ăn lành mạnh thông "
         "qua quy định và chính sách"),
        ("nhà nước có cả quyền lực và nghĩa vụ bảo vệ sức khỏe cộng "
         "đồng thông qua quy định và chính sách",
         "nhà nước có cả quyền lực và nghĩa vụ bảo đảm công dân có "
         "chế độ ăn lành mạnh thông qua quy định và chính sách"),
        ("trách nhiệm cá nhân về sức khỏe cho rằng",
         "trách nhiệm cá nhân về chế độ ăn cho rằng"),
        ("thẩm quyền lẫn trách nhiệm bảo vệ sức khỏe cộng đồng bằng "
         "cách gỡ bỏ các rào cản đối với việc ăn uống lành mạnh",
         "thẩm quyền lẫn trách nhiệm bảo đảm chế độ ăn lành mạnh "
         "bằng cách gỡ bỏ các rào cản đối với việc ăn uống lành "
         "mạnh"),
        ("quyền lực lẫn trách nhiệm bảo vệ sức khỏe cộng đồng, tôi "
         "tin rằng mỗi cá nhân",
         "quyền lực lẫn trách nhiệm bảo đảm công dân có chế độ ăn "
         "lành mạnh, tôi tin rằng mỗi cá nhân"),
    ])
for sid in ("view_a_stronger", "view_b_stronger", "integrated"):
    set_position(2026, "de37", sid, rebuild=True)
set_position(
    2026, "de37", "view_b_stronger",
    pos="Mặc dù nhà nước có cả quyền lực lẫn trách nhiệm bảo đảm "
        "công dân có chế độ ăn lành mạnh, tôi tin rằng mỗi cá nhân "
        "cuối cùng vẫn phải chịu trách nhiệm về chế độ ăn của mình, "
        "vì những lựa chọn ăn uống hằng ngày chỉ có thể do chính "
        "mỗi người đưa ra.")
set_position(
    2026, "de37", "integrated",
    pos="Cá nhân vẫn chịu trách nhiệm về chế độ ăn hằng ngày, còn "
        "chính phủ nên tạo điều kiện để lựa chọn lành mạnh có giá "
        "phải chăng, dễ tiếp cận và được hỗ trợ rõ ràng bằng chính "
        "sách công.")
set_position(
    2026, "de37", "view_a_stronger",
    pos="Dù mỗi người tự quyết định mình ăn gì, tôi cho rằng nhà "
        "nước có trách nhiệm bảo đảm chế độ ăn lành mạnh vì có thể "
        "giúp người dân dễ tìm mua và nhận biết thực phẩm lành mạnh.")

# --- de136: unconditional mainly-negative verdict ---
phrase_replace(
    2026, "de136",
    en_pairs=[
        ("I judge the change mainly negative when algorithmic "
         "selection and constant exposure spread misinformation and "
         "anxiety faster than reliable understanding",
         "I judge the change mainly negative because algorithmic "
         "selection and constant exposure spread misinformation and "
         "anxiety faster than reliable understanding"),
        ("The stronger influence is mainly negative when continuous, "
         "algorithmically selected news amplifies anxiety and "
         "misinformation",
         "The stronger influence is mainly negative because "
         "continuous, algorithmically selected news amplifies "
         "anxiety and misinformation"),
        ("I regard that greater influence as mainly negative when "
         "prominence distorts perceptions of risk or unverified "
         "reports spread",
         "I regard that greater influence as mainly negative "
         "because prominence distorts perceptions of risk and "
         "unverified reports spread"),
    ],
    vi_pairs=[
        ("tôi xem thay đổi chủ yếu tiêu cực khi lựa chọn bằng thuật "
         "toán và tiếp xúc không ngừng khiến thông tin sai cùng lo "
         "âu lan nhanh hơn hiểu biết đáng tin cậy",
         "tôi xem thay đổi chủ yếu tiêu cực vì lựa chọn bằng thuật "
         "toán và tiếp xúc không ngừng khiến thông tin sai cùng lo "
         "âu lan nhanh hơn hiểu biết đáng tin cậy"),
        ("Ảnh hưởng mạnh hơn chủ yếu tiêu cực khi tin tức liên tục "
         "được thuật toán lựa chọn khuếch đại lo âu và thông tin sai",
         "Ảnh hưởng mạnh hơn chủ yếu tiêu cực vì tin tức liên tục "
         "được thuật toán lựa chọn khuếch đại lo âu và thông tin sai"),
        ("Tôi coi ảnh hưởng lớn hơn chủ yếu tiêu cực khi độ nổi làm "
         "méo cảm nhận rủi ro hay tin chưa kiểm lan",
         "Tôi coi ảnh hưởng lớn hơn chủ yếu tiêu cực vì độ nổi làm "
         "méo cảm nhận rủi ro và tin chưa kiểm lan"),
    ])
tab1_list(2026, "de136", "analysis", 1,
          "Phán quyết mainly negative là phán quyết chung, gắn cơ "
          "chế thuật toán/tin giả; không biến thành verdict có điều "
          "kiện when.")
set_position(
    2026, "de136", "default",
    pos="Cập nhật số liên tục khiến tin tức có ảnh hưởng hơn, nhưng "
        "tôi xem thay đổi chủ yếu tiêu cực vì lựa chọn bằng thuật "
        "toán và tiếp xúc không ngừng khiến thông tin sai cùng lo âu "
        "lan nhanh hơn hiểu biết đáng tin cậy.",
    rebuild=True)

# --- de66 view_a: defend little/nothing to tell us, not merely
#     little practical guidance while conceding understanding ---
VA = {"view_a_stronger"}
set_position(
    2026, "de66", "view_a_stronger",
    pos="Lịch sử có ít điều để dạy chúng ta về hiện tại: các sự "
        "kiện quá khứ quá khác điều kiện ngày nay để giải thích hay "
        "hướng dẫn quyết định hiện tại một cách đáng tin cậy, nên "
        "bằng chứng về điều kiện hiện tại mới là cơ sở chính.",
    label="Quan điểm A mạnh hơn: lịch sử ít điều để dạy ta về hiện "
          "tại",
    rebuild=True)
replace_matching(
    2026, "de66",
    "Although studying history can trace the origins of current "
    "problems, I largely agree with the view that history has "
    "little practical guidance to offer present-day decisions, "
    "which should rest mainly on evidence about present conditions.",
    en="I largely agree with the view that history has little to "
       "tell us about the present, because past events arose under "
       "conditions too different from today's to explain current "
       "problems or guide present-day decisions reliably.",
    vi="Tôi phần lớn đồng ý quan điểm lịch sử có ít điều để dạy "
       "chúng ta về hiện tại, vì sự kiện quá khứ diễn ra trong điều "
       "kiện quá khác ngày nay để giải thích vấn đề hiện tại hay "
       "hướng dẫn quyết định ngày nay một cách đáng tin cậy.",
    words=["little to tell us about the present",
           "too different from today's"],
    structure="I largely agree that history has little to tell us "
              "about the present, because [điều kiện quá khứ] are "
              "too different from today's to [giải thích/hướng dẫn].",
    stances=VA)
replace_matching(
    2026, "de66",
    "History offers little practical guidance for present decisions "
    "because present-day problems often involve technologies and "
    "institutions that did not exist in the past.",
    en="History has little to tell us about the present because "
       "present-day problems often involve technologies and "
       "institutions that did not exist in the past, so past "
       "patterns cannot explain them reliably.",
    vi="Lịch sử có ít điều để dạy chúng ta về hiện tại vì vấn đề "
       "ngày nay thường liên quan công nghệ và thể chế chưa từng "
       "tồn tại trong quá khứ, nên mô hình quá khứ không thể giải "
       "thích chúng một cách đáng tin cậy.",
    words=["little to tell us about the present",
           "cannot explain them reliably"],
    structure="History has little to tell us about the present "
              "because [vấn đề ngày nay] involve [công nghệ/thể chế "
              "mới], so past patterns cannot explain them reliably.",
    stances=VA)
replace_matching(
    2026, "de66",
    "I largely agree that history has little to tell us about what "
    "to do now. It can explain how a situation arose and suggest "
    "questions, but a convincing present-day decision still needs "
    "evidence that its assumptions hold under present conditions.",
    en="I largely agree that history has little or nothing to tell "
       "us about the present. Because past conditions differ so "
       "greatly from today's, present-day problems are better "
       "understood and decided from evidence about present "
       "conditions than from historical parallels.",
    vi="Tôi phần lớn đồng ý rằng lịch sử có ít hoặc không có gì để "
       "dạy chúng ta về hiện tại. Vì điều kiện quá khứ khác rất "
       "nhiều so với ngày nay, vấn đề hiện tại nên được hiểu và "
       "quyết định từ bằng chứng về điều kiện hiện tại hơn là từ "
       "sự tương đồng lịch sử.",
    words=["little or nothing to tell us",
           "evidence about present conditions"],
    structure="I largely agree that history has little or nothing "
              "to tell us about the present. [Lý do khác điều kiện]; "
              "[bằng chứng hiện tại] hơn [tương đồng lịch sử].",
    stances=VA)

# --- de82 largely_agree: best way unconditionally, vs alternatives
#     generally (not only a planning package / isolated route) ---
LA = {"largely_agree"}
set_position(
    2026, "de82", "largely_agree",
    pos="Dù tăng trưởng thiếu quản lý có thể làm ùn tắc nặng hơn, "
        "tôi phần lớn đồng ý rằng khuyến khích mọi người sống ở "
        "thành phố thay vì ngoại ô hay nông thôn là cách tốt nhất "
        "để xử lý vấn đề giao thông và vận tải, vì khoảng cách ngắn "
        "hơn và mật độ cao khiến đi bộ, đi xe đạp và dịch vụ thường "
        "xuyên khả thi với nhiều người hơn bất kỳ giải pháp thay thế "
        "nào khác.",
    label="Phần lớn đồng ý: sống ở thành phố là cách tốt nhất",
    rebuild=True)
replace_matching(
    2026, "de82",
    "Although unmanaged growth can worsen congestion, I largely "
    "agree that encouraging people to live in cities rather than "
    "suburbs or the countryside is the best way to tackle traffic "
    "and transport problems, provided homes are built near jobs and "
    "services and linked to reliable public transport, because "
    "shorter distances make walking, cycling and frequent services "
    "practical for more people.",
    en="Although unmanaged growth can worsen congestion, I largely "
       "agree that encouraging people to live in cities rather than "
       "suburbs or the countryside is the best way to tackle "
       "traffic and transport problems, because shorter distances "
       "and higher density make walking, cycling and frequent "
       "services practical for more people than any alternative.",
    vi="Dù tăng trưởng thiếu quản lý có thể làm ùn tắc nặng hơn, "
       "tôi phần lớn đồng ý rằng khuyến khích mọi người sống ở "
       "thành phố thay vì ngoại ô hay nông thôn là cách tốt nhất để "
       "xử lý vấn đề giao thông và vận tải, vì khoảng cách ngắn hơn "
       "và mật độ cao khiến đi bộ, đi xe đạp và dịch vụ thường "
       "xuyên khả thi với nhiều người hơn bất kỳ giải pháp thay thế "
       "nào khác.",
    words=["best way", "than any alternative"],
    structure="Although [nhượng bộ], I largely agree that "
              "encouraging people to live in cities rather than "
              "[ngoại ô/nông thôn] is the best way to tackle "
              "[vấn đề], because [cơ chế] than any alternative.",
    stances=LA)
replace_matching(
    2026, "de82",
    "More compact urban living can reduce some transport demand "
    "because homes, jobs and services are closer together and "
    "easier to serve with public transport.",
    en="City living tackles the cause of most journeys: homes, jobs "
       "and services are closer together, so fewer and shorter "
       "trips are needed in the first place.",
    vi="Sống ở thành phố xử lý nguyên nhân của phần lớn chuyến đi: "
       "nhà ở, việc làm và dịch vụ gần nhau hơn, nên ngay từ đầu "
       "cần ít chuyến đi hơn và ngắn hơn.",
    words=["cause of most journeys", "fewer and shorter trips"],
    structure="City living tackles the cause of most journeys: "
              "[nhà/việc/dịch vụ gần nhau], so fewer and shorter "
              "trips are needed.",
    stances=LA)
replace_matching(
    2026, "de82",
    "Higher population density makes frequent bus and rail services "
    "more practical and allows more trips to be made by walking or "
    "cycling.",
    en="Higher density also makes frequent bus and rail services "
       "viable and lets more trips be walked or cycled, whereas "
       "road building, isolated route improvements or suburban "
       "services leave the underlying distances unchanged.",
    vi="Mật độ cao hơn cũng khiến dịch vụ xe buýt và đường sắt "
       "thường xuyên khả thi và cho phép nhiều chuyến đi bộ hoặc đạp "
       "xe hơn, trong khi xây đường, cải thiện từng tuyến riêng lẻ "
       "hay dịch vụ ngoại ô để nguyên khoảng cách gốc.",
    words=["frequent bus and rail services",
           "leave the underlying distances unchanged"],
    structure="Higher density makes [dịch vụ thường xuyên] viable, "
              "whereas [giải pháp thay thế] leave the underlying "
              "distances unchanged.",
    stances=LA)
replace_matching(
    2026, "de82",
    "I largely agree that encouraging people to live in compact "
    "urban neighbourhoods is the best way to tackle traffic and "
    "transport problems where homes can be built near everyday "
    "destinations and linked to reliable transport. In those "
    "conditions, shorter journeys and better alternatives to "
    "driving tackle more of the problem than improving an isolated "
    "route.",
    en="I largely agree that encouraging people to live in cities "
       "rather than suburbs or the countryside is the best way to "
       "tackle traffic and transport problems. Shorter journeys "
       "and viable alternatives to driving address more of the "
       "problem than road building, route-by-route improvements or "
       "services added to dispersed settlements.",
    vi="Tôi phần lớn đồng ý rằng khuyến khích mọi người sống ở "
       "thành phố thay vì ngoại ô hay nông thôn là cách tốt nhất để "
       "xử lý vấn đề giao thông và vận tải. Quãng đường ngắn hơn và "
       "lựa chọn thay thế lái xe khả thi giải quyết nhiều mặt của "
       "vấn đề hơn xây đường, cải thiện từng tuyến hay bổ sung dịch "
       "vụ cho khu dân cư phân tán.",
    words=["best way", "route-by-route improvements"],
    structure="I largely agree that encouraging people to live in "
              "cities rather than [ngoại ô/nông thôn] is the best "
              "way to tackle [vấn đề]. [So sánh với các giải pháp "
              "thay thế nói chung].",
    stances=LA)
tab1_list(2026, "de82", "analysis", 2,
          "Largely agree vẫn phải bảo vệ best way so với các giải "
          "pháp thay thế nói chung; điều kiện quy hoạch chỉ là giới "
          "hạn nhượng bộ, không phải điều kiện để mệnh đề đúng.")

# --- de78 agree: criterion is natural aptitude, not general
#     difficulty / basic reading ---
AG = {"agree"}
set_position(
    2026, "de78", "agree",
    pos="Trẻ thiếu năng khiếu ngôn ngữ tự nhiên tiến bộ rất ít dù "
        "nỗ lực, nên ép học ngoại ngữ chiếm thời gian của việc học "
        "khác mà không tạo kỹ năng tương xứng; nên miễn yêu cầu cho "
        "nhóm này.",
    rebuild=True)
for old, new, vi, words in [
    ("A compulsory foreign-language course can take time away from "
     "a skill a pupil needs more urgently.",
     "Children who lack a natural aptitude for languages make very "
     "slow progress however hard they work, so forcing them to "
     "study a foreign language yields little usable skill.",
     "Trẻ thiếu năng khiếu ngôn ngữ tự nhiên tiến bộ rất chậm dù "
     "nỗ lực thế nào, nên ép các em học ngoại ngữ mang lại ít kỹ "
     "năng dùng được.",
     ["lack a natural aptitude for languages",
      "however hard they work"]),
    ("This matters most when the competing skill is essential for "
     "progress across several subjects, as basic reading is.",
     "The same hours could instead develop subjects in which the "
     "pupil's aptitude allows real progress.",
     "Cùng số giờ đó thay vào đó có thể phát triển những môn mà "
     "năng khiếu của học sinh cho phép tiến bộ thực sự.",
     ["same hours", "real progress"]),
    ("Schools may also struggle to provide adequate support for "
     "pupils who find foreign languages particularly difficult.",
     "Extra support cannot supply the missing aptitude: pupils "
     "without it still memorise words and sounds far more slowly "
     "than classmates.",
     "Hỗ trợ thêm không thể bù năng khiếu còn thiếu: học sinh "
     "không có năng khiếu vẫn ghi nhớ từ và âm chậm hơn bạn học "
     "rất nhiều.",
     ["cannot supply the missing aptitude",
      "far more slowly than classmates"]),
    ("Language learning often requires repeated individual "
     "feedback on pronunciation, vocabulary and grammar, which is "
     "difficult in large mixed-ability classes.",
     "Compulsory lessons therefore repeatedly expose these pupils "
     "to failure in the one subject their aptitude does not suit, "
     "while giving them no realistic route to fluency.",
     "Bài học bắt buộc vì vậy liên tục đặt các em trước thất bại "
     "ở môn duy nhất mà năng khiếu của các em không phù hợp, đồng "
     "thời không cho các em con đường thực tế tới sự trôi chảy.",
     ["repeatedly expose these pupils to failure",
      "no realistic route to fluency"]),
    ("I agree that schools should not force children who lack a "
     "natural aptitude for languages to study a foreign language, "
     "because compulsory study can displace more urgent learning "
     "and support is often inadequate.",
     "I agree that schools should not force children who lack a "
     "natural aptitude for languages to study a foreign language, "
     "because such pupils gain little usable skill however much "
     "support they receive.",
     "Tôi đồng ý trường không nên ép trẻ thiếu năng khiếu ngôn "
     "ngữ học ngoại ngữ, vì các em thu được ít kỹ năng dùng được "
     "dù nhận bao nhiêu hỗ trợ.",
     ["lack a natural aptitude", "little usable skill"]),
    ("I agree that schools should not force pupils without a "
     "natural aptitude for languages to study a foreign language, "
     "because compulsory study can displace more urgent learning "
     "and schools may not provide the support such pupils need.",
     "I agree that schools should not force pupils without a "
     "natural aptitude for languages to study a foreign language, "
     "because their aptitude limits the skill they can gain and "
     "the time is better spent where they can progress.",
     "Tôi đồng ý rằng trường không nên ép học sinh thiếu năng "
     "khiếu ngôn ngữ học ngoại ngữ, vì năng khiếu giới hạn kỹ năng "
     "các em có thể đạt được và thời gian nên dành cho nơi các em "
     "có thể tiến bộ.",
     ["without a natural aptitude",
      "better spent where they can progress"]),
]:
    replace_matching(2026, "de78", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=AG)
# alt branches: reading/support drift -> aptitude
for old, new, vi, words in [
    ("A beginner who needs much longer to remember new words may "
     "spend most of the evening preparing for the same test as "
     "faster classmates.",
     "A pupil without language aptitude may spend most of the "
     "evening memorising words that classmates with aptitude "
     "remember after one hearing.",
     "Học sinh không có năng khiếu ngôn ngữ có thể dành gần hết "
     "buổi tối ghi nhớ những từ mà bạn có năng khiếu nhớ sau một "
     "lần nghe.",
     ["without language aptitude", "after one hearing"]),
    ("If the pupil also has difficulty completing essential "
     "reading practice, the extra preparation can come at the "
     "expense of that work.",
     "The effort still produces only fragile recall, because the "
     "limitation is aptitude rather than practice time.",
     "Nỗ lực đó vẫn chỉ tạo trí nhớ mong manh, vì giới hạn nằm ở "
     "năng khiếu chứ không phải thời gian luyện tập.",
     ["fragile recall", "aptitude rather than practice time"]),
    ("The cost extends beyond the language lesson because the "
     "pupil arrives less prepared for other classes.",
     "Exempting such pupils frees those hours for subjects where "
     "their abilities can produce lasting progress.",
     "Miễn yêu cầu cho các em giải phóng số giờ đó cho những môn "
     "mà khả năng của các em tạo tiến bộ bền vững.",
     ["Exempting such pupils", "lasting progress"]),
    ("A school with one language specialist may be unable to "
     "provide separate support sessions for every beginner who "
     "falls behind.",
     "Even individual tuition cannot give a pupil the ear for "
     "sounds and memory for words that natural aptitude provides.",
     "Ngay cả dạy kèm cá nhân cũng không thể cho học sinh khả "
     "năng nghe âm và trí nhớ từ vựng mà năng khiếu tự nhiên mang "
     "lại.",
     ["Even individual tuition", "natural aptitude provides"]),
    ("Making the subject optional for pupils who need intensive "
     "support elsewhere would free some of those sessions for "
     "pupils continuing with the language.",
     "Making the subject optional for pupils who lack aptitude "
     "therefore recognises a real limit instead of treating it as "
     "a support problem.",
     "Cho môn học thành tự chọn đối với học sinh thiếu năng khiếu "
     "vì vậy thừa nhận một giới hạn thật thay vì coi đó là vấn đề "
     "hỗ trợ.",
     ["lack aptitude", "real limit"]),
    ("The teacher could then spend more time addressing recurring "
     "errors instead of dividing attention among an ever larger "
     "group.",
     "Teachers can then concentrate compulsory language teaching "
     "on pupils whose aptitude lets them benefit from it.",
     "Giáo viên khi đó có thể tập trung việc dạy ngoại ngữ bắt "
     "buộc vào học sinh mà năng khiếu cho phép các em hưởng lợi.",
     ["concentrate compulsory language teaching",
      "aptitude lets them benefit"]),
]:
    replace_matching(2026, "de78", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=AG)
for old, new, vi, words in [
    ("A pupil who still struggles to read basic instructions may "
     "need extra literacy support to keep up in science and "
     "mathematics.",
     "A pupil with no aptitude for languages may repeat the same "
     "words every week and still be unable to use them in a "
     "sentence.",
     "Học sinh không có năng khiếu ngôn ngữ có thể lặp lại cùng "
     "những từ mỗi tuần mà vẫn không dùng được chúng trong câu.",
     ["no aptitude for languages", "unable to use them"]),
    ("If the only available support session clashes with a "
     "compulsory language lesson, the school cannot meet both "
     "needs within the same timetable.",
     "That repeated failure uses hours that could build a subject "
     "the pupil is actually suited to.",
     "Thất bại lặp lại đó dùng số giờ có thể xây dựng môn học mà "
     "học sinh thực sự phù hợp.",
     ["repeated failure", "actually suited to"]),
    ("Giving the pupil time to catch up in reading can therefore "
     "improve access to several subjects at once.",
     "Exemption therefore protects both the pupil's confidence and "
     "the value of the school timetable.",
     "Việc miễn yêu cầu vì vậy bảo vệ cả sự tự tin của học sinh "
     "lẫn giá trị của thời khóa biểu.",
     ["Exemption therefore protects", "school timetable"]),
    ("In a large class, a teacher may hear each pupil speak for "
     "only a short time during a lesson.",
     "Even when a teacher hears such a pupil individually, the "
     "sounds and patterns do not stay in memory as they do for "
     "pupils with aptitude.",
     "Ngay cả khi giáo viên nghe riêng học sinh đó, âm và mẫu câu "
     "không ở lại trong trí nhớ như với học sinh có năng khiếu.",
     ["hears such a pupil individually",
      "pupils with aptitude"]),
    ("A learner who makes several pronunciation errors may "
     "therefore receive only a general correction before the "
     "teacher has to move on.",
     "Correction after correction thus produces embarrassment "
     "rather than a usable foreign language.",
     "Sửa lỗi hết lần này đến lần khác vì vậy tạo sự xấu hổ thay "
     "vì một ngoại ngữ dùng được.",
     ["Correction after correction", "usable foreign language"]),
    ("Without another chance to practise that sound and receive "
     "feedback, the same error may recur in the next speaking "
     "task.",
     "Removing the compulsion for pupils without aptitude avoids "
     "that predictable failure without lowering the course for "
     "everyone else.",
     "Bỏ yêu cầu bắt buộc đối với học sinh thiếu năng khiếu tránh "
     "thất bại có thể dự đoán đó mà không hạ thấp khóa học cho "
     "mọi người khác.",
     ["without aptitude", "predictable failure"]),
]:
    replace_matching(2026, "de78", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=AG)

# =====================================================================
# 2025 exact
# =====================================================================
# --- de27: third question (more positive stories) needs body
#     development, not only intro/conclusion ---
set_position(2025, "de27", "default", rebuild=True)
for old, new, vi, words in [
    ("Negative events often attract attention because they signal "
     "urgent risks; nevertheless, newsrooms should also include "
     "credible positive developments that help audiences understand "
     "possible responses.",
     "Negative events dominate coverage because they signal urgent "
     "risks and because commercial incentives reward sensational "
     "stories.",
     "Sự kiện tiêu cực chiếm ưu thế trong tin bài vì chúng báo "
     "hiệu nguy cơ cấp bách và vì động lực thương mại thưởng cho "
     "tin giật gân.",
     ["signal urgent risks", "commercial incentives"]),
    ("This bias can create news cycles dominated by conflict and "
     "danger even when positive developments are equally relevant "
     "to public understanding.",
     "News organisations should therefore report more positive "
     "stories instead of part of this negative coverage: credible "
     "reports of solutions and improvements show audiences what "
     "responses work and keep public understanding proportionate.",
     "Cơ quan báo chí vì vậy nên đưa nhiều tin tích cực hơn thay "
     "cho một phần tin tiêu cực này: báo cáo đáng tin về giải "
     "pháp và cải thiện cho công chúng thấy cách ứng phó nào hiệu "
     "quả và giữ hiểu biết công chúng cân xứng.",
     ["report more positive stories instead",
      "keep public understanding proportionate"]),
    ("For example, a violent incident may lead bulletins for "
     "several days with repeated headlines and live updates, while "
     "a verified improvement in local services receives a single "
     "short report.",
     "For example, giving a verified improvement in local services "
     "the same prominence as a violent incident would tell "
     "residents both what is wrong and what is already being "
     "fixed.",
     "Ví dụ, dành cho cải thiện đã kiểm chứng của dịch vụ địa "
     "phương vị trí nổi bật như một vụ bạo lực sẽ cho cư dân biết "
     "cả điều sai lẫn điều đang được sửa.",
     ["same prominence", "already being fixed"]),
    ("Editors may also favour alarming headlines because they "
     "attract immediate clicks, even when a quieter report would "
     "add more context.",
     "Editors should instead give credible positive developments "
     "regular prominence, because solution stories attract "
     "sustained attention when they affect readers' own "
     "communities.",
     "Biên tập viên thay vào đó nên dành vị trí nổi bật thường "
     "xuyên cho diễn biến tích cực đáng tin, vì tin về giải pháp "
     "thu hút sự chú ý bền vững khi ảnh hưởng cộng đồng của độc "
     "giả.",
     ["regular prominence", "solution stories"]),
    ("A continuing series of crisis updates, for example, might "
     "overshadow a verified account of gradual improvements in "
     "local services.",
     "A weekly report on verified improvements in local services, "
     "for example, can sit alongside crisis updates without "
     "hiding them.",
     "Báo cáo hằng tuần về cải thiện đã kiểm chứng của dịch vụ "
     "địa phương, chẳng hạn, có thể song hành cùng tin cập nhật "
     "khủng hoảng mà không che giấu chúng.",
     ["verified improvements", "without hiding them"]),
    ("This editorial incentive can narrow public understanding by "
     "making urgent problems appear to be the only developments "
     "that matter.",
     "More positive stories of that kind widen public "
     "understanding: audiences learn which responses succeed, not "
     "only which problems exist.",
     "Thêm tin tích cực như vậy mở rộng hiểu biết công chúng: "
     "khán giả học được cách ứng phó nào thành công, không chỉ "
     "vấn đề nào tồn tại.",
     ["More positive stories", "which responses succeed"]),
]:
    replace_matching(2025, "de27", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].")

# --- de18: largely vs completely disagree must differ in body ---
CD = {"completely_disagree"}
set_position(
    2025, "de18", "completely_disagree",
    pos="Tôi hoàn toàn không đồng ý rằng trường học không còn cần "
        "thiết: không cách học tại nhà nào thay được trường cho bất "
        "kỳ trẻ nào, vì mọi trẻ đều cần hướng dẫn trực tiếp, xã hội "
        "hóa hằng ngày, giám sát và bảo vệ mà chỉ trường cung cấp "
        "đầy đủ.",
    label="Không đồng ý hoàn toàn: trường cần cho mọi trẻ",
    rebuild=True)
for old, new, vi, words in [
    ("While the Internet is undoubtedly a powerful learning tool, "
     "I firmly disagree that schools are no longer necessary, as "
     "they provide irreplaceable social, emotional, and structured "
     "learning experiences.",
     "I completely disagree that schools are no longer necessary: "
     "no home-based arrangement can replace school for any child, "
     "because every child needs the direct guidance, daily "
     "socialisation, supervision and safeguarding that only a "
     "school provides in full.",
     "Tôi hoàn toàn không đồng ý rằng trường học không còn cần "
     "thiết: không cách học tại nhà nào thay được trường cho bất kỳ "
     "trẻ nào, vì mọi trẻ đều cần hướng dẫn trực tiếp, xã hội hóa "
     "hằng ngày, giám sát và bảo vệ mà chỉ trường cung cấp đầy đủ.",
     ["no home-based arrangement", "for any child"]),
    ("The Internet certainly gives children access to a vast range "
     "of information and educational resources, although access "
     "alone does not guarantee that they learn effectively.",
     "Access to information online is not schooling at all: it "
     "supplies material, but it cannot observe a child, correct "
     "misunderstandings face to face or guarantee that any "
     "particular child studies.",
     "Tiếp cận thông tin trực tuyến hoàn toàn không phải là việc "
     "học ở trường: nó cung cấp tài liệu, nhưng không thể quan sát "
     "trẻ, sửa hiểu lầm trực tiếp hay bảo đảm bất kỳ trẻ cụ thể "
     "nào học tập.",
     ["is not schooling at all", "correct misunderstandings"]),
    ("Students can now learn from online courses, educational "
     "videos, and interactive platforms that were unavailable to "
     "previous generations.",
     "Even a well-designed online course reaches only children "
     "whose homes already provide quiet space, devices, adult "
     "supervision and motivation, so it cannot be equally "
     "effective for all.",
     "Ngay cả khóa học trực tuyến được thiết kế tốt cũng chỉ đến "
     "được với trẻ mà gia đình đã có không gian yên tĩnh, thiết bị, "
     "sự giám sát của người lớn và động lực, nên không thể hiệu "
     "quả ngang bằng cho mọi trẻ.",
     ["equally effective for all", "adult supervision"]),
    ("However, no home-based arrangement can replace schools for "
     "all children, because schools also provide safeguarding, "
     "daily socialisation and supervised routines that unaided "
     "Internet access cannot supply.",
     "Schools are necessary for every child, without exception, "
     "because safeguarding, daily socialisation and supervised "
     "routines are part of education itself, not optional extras "
     "that families may or may not reproduce.",
     "Trường học cần thiết cho mọi trẻ, không ngoại lệ, vì bảo vệ, "
     "xã hội hóa hằng ngày và nếp sinh hoạt có giám sát là một "
     "phần của giáo dục, không phải phần phụ tùy chọn mà gia đình "
     "có thể tái tạo hoặc không.",
     ["necessary for every child", "without exception"]),
    ("Schools foster essential social skills such as cooperation, "
     "conflict resolution, and emotional intelligence through "
     "daily peer interaction.",
     "No child can learn cooperation, conflict resolution and "
     "emotional intelligence from a screen alone; those skills "
     "require daily interaction with peers under adult supervision.",
     "Không trẻ nào học được hợp tác, giải quyết xung đột và trí "
     "tuệ cảm xúc chỉ từ màn hình; những kỹ năng đó đòi hỏi tương "
     "tác hằng ngày với bạn bè dưới sự giám sát của người lớn.",
     ["No child can learn", "daily interaction with peers"]),
    ("Schools remain essential because they provide irreplaceable "
     "social, emotional, and structured educational experiences, "
     "even though the Internet offers valuable learning resources.",
     "Schools remain necessary for all children: Internet access "
     "is a resource, but it cannot replace direct guidance, daily "
     "socialisation, supervision and safeguarding for any child.",
     "Trường học vẫn cần thiết cho mọi trẻ: truy cập Internet là "
     "một nguồn tài nguyên, nhưng không thể thay hướng dẫn trực "
     "tiếp, xã hội hóa hằng ngày, giám sát và bảo vệ cho bất kỳ "
     "trẻ nào.",
     ["necessary for all children", "cannot replace"]),
]:
    replace_matching(2025, "de18", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=CD)
set_position(2025, "de18", "largely_disagree", rebuild=True)

# --- de93: largely/completely agree must not shrink to additional
#     spending / redirecting part ---
for sid, pos in [
    ("largely_agree",
     "Dù thừa nhận khám phá không gian tạo kiến thức và công nghệ "
     "có giá trị, tôi phần lớn đồng ý rằng tiền chi phát triển "
     "công nghệ khám phá không gian không chính đáng, vì cùng số "
     "tiền đó dùng cho y tế, giáo dục và giảm nghèo mang lại lợi "
     "ích lớn hơn."),
    ("completely_agree",
     "Tôi hoàn toàn đồng ý rằng tiền chi phát triển công nghệ khám "
     "phá không gian không chính đáng, vì cùng số tiền đó dùng cho "
     "bảo vệ môi trường và dịch vụ công thiết yếu mang lại lợi ích "
     "lớn hơn."),
]:
    set_position(2025, "de93", sid, pos=pos, rebuild=True)
for old, new, vi, words, stances in [
    ("While I acknowledge that space exploration creates valuable "
     "knowledge and technology, I largely agree with redirecting "
     "part of its funding to urgent social needs because direct "
     "benefits in health, education and poverty reduction carry "
     "greater weight under resource constraints.",
     "While I acknowledge that space exploration creates valuable "
     "knowledge and technology, I largely agree that the money "
     "spent on developing technology for space exploration is not "
     "justified, because the same money spent on health, education "
     "and poverty reduction would bring greater benefits.",
     "Dù thừa nhận khám phá không gian tạo kiến thức và công nghệ "
     "có giá trị, tôi phần lớn đồng ý rằng tiền chi phát triển "
     "công nghệ khám phá không gian không chính đáng, vì cùng số "
     "tiền đó chi cho y tế, giáo dục và giảm nghèo sẽ mang lại "
     "lợi ích lớn hơn.",
     ["not justified", "same money"], {"largely_agree"}),
    ("More importantly, I prioritise urgent social needs such as "
     "poverty reduction, healthcare and education over additional "
     "space programmes.",
     "More importantly, the same money would do more good spent on "
     "poverty reduction, healthcare and education than on "
     "developing space-exploration technology.",
     "Quan trọng hơn, cùng số tiền đó chi cho giảm nghèo, y tế và "
     "giáo dục sẽ có ích hơn chi phát triển công nghệ khám phá "
     "không gian.",
     ["same money", "more good"], {"largely_agree"}),
    ("Where people lack basic services, large spending on an "
     "additional mission should be weighed against direct "
     "improvements in living conditions and health.",
     "Where people lack basic services, spending on "
     "space-exploration technology cannot be justified against "
     "the direct improvements in living conditions and health "
     "that the same money would buy.",
     "Ở nơi người dân thiếu dịch vụ cơ bản, chi cho công nghệ "
     "khám phá không gian không thể chính đáng so với cải thiện "
     "trực tiếp về điều kiện sống và sức khỏe mà cùng số tiền đó "
     "mua được.",
     ["cannot be justified", "same money would buy"],
     {"largely_agree"}),
    ("I prioritise urgent social needs over additional space "
     "programmes when budgets are limited, although space "
     "investment can create valuable knowledge, technology and "
     "long-term benefits.",
     "I largely agree that the money spent on developing "
     "technology for space exploration is not justified, because "
     "health, education and poverty reduction are more beneficial "
     "uses of the same money, although space research can create "
     "valuable knowledge.",
     "Tôi phần lớn đồng ý rằng tiền chi phát triển công nghệ khám "
     "phá không gian không chính đáng, vì y tế, giáo dục và giảm "
     "nghèo là cách dùng cùng số tiền đó có lợi hơn, dù nghiên cứu "
     "không gian có thể tạo kiến thức có giá trị.",
     ["not justified", "more beneficial uses"],
     {"largely_agree"}),
    ("I completely agree that governments should prioritise "
     "environmental protection and essential public services over "
     "additional spending on space-exploration technology.",
     "I completely agree that the money spent on developing "
     "technology for space exploration is not justified, because "
     "the same money spent on environmental protection and "
     "essential public services would be more beneficial.",
     "Tôi hoàn toàn đồng ý rằng tiền chi phát triển công nghệ "
     "khám phá không gian không chính đáng, vì cùng số tiền đó chi "
     "cho bảo vệ môi trường và dịch vụ công thiết yếu sẽ có lợi "
     "hơn.",
     ["not justified", "more beneficial"], {"completely_agree"}),
    ("Public investment in environmental protection may offer a "
     "more defensible use of limited funds than additional "
     "resource-intensive space missions.",
     "The money spent on developing space-exploration technology "
     "would be better spent on environmental protection, which "
     "benefits everyone who breathes the air and drinks the water.",
     "Tiền chi phát triển công nghệ khám phá không gian nên chi "
     "cho bảo vệ môi trường, việc có lợi cho mọi người hít thở "
     "không khí và uống nước.",
     ["better spent on environmental protection",
      "benefits everyone"], {"completely_agree"}),
    ("When public budgets are limited, urgent needs such as "
     "housing, healthcare and poverty reduction may deserve "
     "priority over expensive space programmes.",
     "Housing, healthcare and poverty reduction are simply more "
     "beneficial uses of the money than developing technology for "
     "space exploration.",
     "Nhà ở, y tế và giảm nghèo đơn giản là cách dùng tiền có lợi "
     "hơn phát triển công nghệ khám phá không gian.",
     ["more beneficial uses", "developing technology"],
     {"completely_agree"}),
    ("I would give priority to targeted climate measures and "
     "essential services over additional exploratory missions, "
     "whose benefits may be uncertain or delayed.",
     "I completely agree that spending on space-exploration "
     "technology is not justified: climate measures and essential "
     "services are more beneficial uses of the same money.",
     "Tôi hoàn toàn đồng ý rằng chi cho công nghệ khám phá không "
     "gian không chính đáng: biện pháp khí hậu và dịch vụ thiết "
     "yếu là cách dùng cùng số tiền đó có lợi hơn.",
     ["not justified", "more beneficial uses"],
     {"completely_agree"}),
]:
    replace_matching(2025, "de93", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=stances)
phrase_replace(2025, "de93",
               en_pairs=[("an additional mission", "a space mission"),
                         ("additional exploratory missions",
                          "exploratory missions"),
                         ("additional space programmes",
                          "space programmes")],
               vi_pairs=[("một nhiệm vụ bổ sung", "một sứ mệnh "
                          "không gian"),
                         ("sứ mệnh thám hiểm bổ sung",
                          "sứ mệnh thám hiểm")])

# --- de94: completely agree = reallocation comparison, from an
#     early age; tab1 paraphrase keeps from an early age ---
tab1(2025, "de94", 0,
     en="Large sums are spent by some countries preparing athletes "
        "for events such as the Olympics or World Cup, although it "
        "is argued that this money would be better spent encouraging "
        "children to participate in sport from an early age.",
     vi="Một số nước chi khoản tiền lớn chuẩn bị vận động viên cho "
        "các giải như Olympic hay World Cup, nhưng có ý kiến cho "
        "rằng số tiền đó nên dùng để khuyến khích trẻ em tham gia "
        "thể thao từ nhỏ.")
set_position(
    2025, "de94", "completely_agree",
    pos="Tôi hoàn toàn đồng ý rằng khoản tiền lớn một số nước chi "
        "chuẩn bị vận động viên cho Olympic hay World Cup nên dùng "
        "để khuyến khích trẻ em tham gia thể thao từ nhỏ, vì cách "
        "dùng đó gỡ rào cản tham gia cho nhiều trẻ hơn và hỗ trợ sức "
        "khỏe lâu dài.",
    rebuild=True)
for old, new, vi, words in [
    ("I completely agree that children's grassroots sport should "
     "receive funding priority because it can remove barriers to "
     "participation and support long-term physical and social "
     "well-being.",
     "I completely agree that the large sums some countries spend "
     "preparing athletes for the Olympic Games or the FIFA World "
     "Cup would be better spent encouraging children to "
     "participate in sport from an early age, because that use "
     "removes barriers for far more children.",
     "Tôi hoàn toàn đồng ý rằng khoản tiền lớn một số nước chi "
     "chuẩn bị vận động viên cho Olympic hay FIFA World Cup nên "
     "dùng để khuyến khích trẻ em tham gia thể thao từ nhỏ, vì cách "
     "dùng đó gỡ rào cản cho nhiều trẻ hơn hẳn.",
     ["would be better spent", "from an early age"]),
    ("Giving children's sport funding priority would allow more "
     "families to access organised activities instead of "
     "concentrating support on a small group of elite athletes.",
     "Spending that money on children's sport from an early age "
     "instead would allow far more families to access organised "
     "activities than concentrating it on a small group of elite "
     "athletes.",
     "Chi số tiền đó cho thể thao trẻ em từ nhỏ thay vào đó sẽ "
     "giúp nhiều gia đình tiếp cận hoạt động có tổ chức hơn hẳn so "
     "với tập trung vào nhóm nhỏ vận động viên ưu tú.",
     ["from an early age instead", "far more families"]),
    ("A separate reason to prioritise children's sport is that "
     "regular participation can support physical and psychological "
     "well-being over time.",
     "The reallocated money also buys more health per pound: "
     "regular participation from an early age supports physical "
     "and psychological well-being for thousands of children, not "
     "only a national squad.",
     "Số tiền chuyển hướng cũng mua được nhiều sức khỏe hơn trên "
     "mỗi đồng: tham gia đều đặn từ nhỏ hỗ trợ sức khỏe thể chất "
     "và tinh thần cho hàng nghìn trẻ, không chỉ một đội tuyển "
     "quốc gia.",
     ["reallocated money", "from an early age"]),
    ("Children's grassroots sport warrants greater public "
     "investment because it can widen affordable access while "
     "providing recurring health and social benefits.",
     "The money would therefore be better spent encouraging "
     "children to participate in sport from an early age than "
     "preparing athletes for major international competitions, "
     "because it widens access and provides recurring health and "
     "social benefits.",
     "Số tiền đó vì vậy nên dùng để khuyến khích trẻ em tham gia "
     "thể thao từ nhỏ hơn là chuẩn bị vận động viên cho các giải "
     "quốc tế lớn, vì nó mở rộng tiếp cận và mang lại lợi ích sức "
     "khỏe, xã hội lặp lại.",
     ["better spent encouraging children", "from an early age"]),
]:
    replace_matching(2025, "de94", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"completely_agree"})
for old, new, vi, words in [
    ("However, I largely agree that governments should invest more "
     "in grassroots sports for children, as this delivers broader "
     "public benefits.",
     "However, I largely agree that the money would be better "
     "spent encouraging children to participate in sport from an "
     "early age, as this delivers broader public benefits.",
     "Tuy nhiên, tôi phần lớn đồng ý rằng số tiền đó nên dùng để "
     "khuyến khích trẻ em tham gia thể thao từ nhỏ, vì điều này "
     "mang lại lợi ích công cộng rộng hơn.",
     ["better spent encouraging children", "from an early age"]),
    ("Governments should invest more in grassroots sports for "
     "children, as this delivers broader and more lasting public "
     "benefits, even though elite sports bring national pride and "
     "international recognition.",
     "The money would be better spent encouraging children to "
     "participate in sport from an early age, as this delivers "
     "broader and more lasting public benefits, even though elite "
     "sports bring national pride and international recognition.",
     "Số tiền đó nên dùng để khuyến khích trẻ em tham gia thể "
     "thao từ nhỏ, vì điều này mang lại lợi ích công cộng rộng và "
     "lâu dài hơn, dù thể thao đỉnh cao mang lại niềm tự hào dân "
     "tộc và sự công nhận quốc tế.",
     ["better spent encouraging children", "from an early age"]),
]:
    replace_matching(2025, "de94", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"largely_agree"})
set_position(2025, "de94", "largely_agree", rebuild=True)

# --- de104: completely stances unconditional (not structured-only /
#     supplemented-only = largely) ---
set_position(
    2025, "de104", "completely_disagree",
    pos="Tôi hoàn toàn không đồng ý rằng phỏng vấn không phải cách "
        "đáng tin cậy để quyết định thuê ai: phỏng vấn nói chung, "
        "không chỉ phỏng vấn có cấu trúc, cho phép đánh giá giao "
        "tiếp, phán đoán tình huống và sự phù hợp trước khi tuyển.",
    rebuild=True)
set_position(
    2025, "de104", "completely_agree",
    pos="Tôi hoàn toàn đồng ý rằng phỏng vấn không phải cách đáng "
        "tin cậy để quyết định thuê ai: ngay cả phỏng vấn có cấu "
        "trúc cũng đo ấn tượng và câu trả lời luyện trước hơn năng "
        "lực làm việc thật.",
    rebuild=True)
for old, new, vi, words, stances in [
    ("I completely disagree that interviews are unreliable, "
     "because structured interviews can examine responses to "
     "job-related situations and give both sides an opportunity to "
     "assess fit before hiring.",
     "I completely disagree that interviews are not a reliable way "
     "to decide whom to employ: interviews in general, not only "
     "structured ones, reveal communication, situational judgement "
     "and fit before hiring.",
     "Tôi hoàn toàn không đồng ý rằng phỏng vấn không phải cách "
     "đáng tin cậy để quyết định thuê ai: phỏng vấn nói chung, "
     "không chỉ phỏng vấn có cấu trúc, cho thấy giao tiếp, phán "
     "đoán tình huống và sự phù hợp trước khi tuyển.",
     ["interviews in general", "not only structured ones"],
     {"completely_disagree"}),
    ("Structured interviews allow employers to compare candidates' "
     "communication and their responses to the same job-related "
     "situations.",
     "An interview lets an employer hear how a candidate explains "
     "decisions, answers follow-up questions and handles "
     "disagreement, which a paper application cannot show.",
     "Phỏng vấn cho nhà tuyển dụng nghe cách ứng viên giải thích "
     "quyết định, trả lời câu hỏi tiếp nối và xử lý bất đồng, điều "
     "hồ sơ giấy không thể hiện được.",
     ["explains decisions", "follow-up questions"],
     {"completely_disagree"}),
    ("Well-designed, two-way interviews provide a credible basis "
     "for hiring because consistent job-related questions can "
     "reveal professional judgement while allowing employers and "
     "applicants to check practical compatibility before making a "
     "commitment.",
     "Interviews are therefore a reliable way to decide whom to "
     "employ: they reveal professional judgement in conversation "
     "and let both sides check practical compatibility before "
     "making a commitment.",
     "Phỏng vấn vì vậy là cách đáng tin cậy để quyết định thuê "
     "ai: chúng cho thấy phán đoán nghề nghiệp trong cuộc trò "
     "chuyện và cho hai bên kiểm tra sự tương thích thực tế trước "
     "khi cam kết.",
     ["reliable way to decide whom to employ",
      "professional judgement"], {"completely_disagree"}),
    ("I completely agree that interviews alone are not reliable "
     "enough for employee selection, because impressions and "
     "rehearsed answers can obscure ability; job-related work "
     "samples provide additional direct evidence.",
     "I completely agree that interviews are not a reliable way to "
     "decide whom to employ: even structured interviews measure "
     "impressions and rehearsed answers more than actual ability "
     "to do the job.",
     "Tôi hoàn toàn đồng ý rằng phỏng vấn không phải cách đáng "
     "tin cậy để quyết định thuê ai: ngay cả phỏng vấn có cấu "
     "trúc cũng đo ấn tượng và câu trả lời luyện trước hơn năng "
     "lực làm việc thật.",
     ["not a reliable way", "even structured interviews"],
     {"completely_agree"}),
    ("Interviews alone can be unreliable because of subjective "
     "impressions, bias and rehearsed answers.",
     "Interviews are unreliable because subjective impressions, "
     "bias and rehearsed answers decide the outcome, however "
     "carefully the questions are set.",
     "Phỏng vấn không đáng tin vì ấn tượng chủ quan, thiên vị và "
     "câu trả lời luyện trước quyết định kết quả, dù câu hỏi được "
     "đặt cẩn thận thế nào.",
     ["Interviews are unreliable", "however carefully"],
     {"completely_agree"}),
    ("Well-designed work samples and structured assessments can "
     "provide more comparable evidence of job-related ability than "
     "an interview alone.",
     "Only direct evidence of the work itself, such as a work "
     "sample, shows whether a candidate can actually do the job; "
     "an interview, structured or not, cannot.",
     "Chỉ bằng chứng trực tiếp về chính công việc, như bài làm "
     "mẫu, mới cho thấy ứng viên có thực sự làm được việc hay "
     "không; phỏng vấn, có cấu trúc hay không, không thể.",
     ["direct evidence of the work itself", "structured or not"],
     {"completely_agree"}),
    ("Recruitment is more reliable when interviews are supplemented "
     "by structured tests and work samples that reduce bias and "
     "provide comparable evidence of job-relevant ability.",
     "Interviews should therefore not decide whom to employ at "
     "all; selection should rest on direct evidence of "
     "job-relevant ability.",
     "Phỏng vấn vì vậy hoàn toàn không nên quyết định thuê ai; "
     "việc lựa chọn nên dựa trên bằng chứng trực tiếp về năng lực "
     "liên quan đến công việc.",
     ["not decide whom to employ at all", "direct evidence"],
     {"completely_agree"}),
]:
    replace_matching(2025, "de104", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=stances)

# --- de39: completely agree without basic/simple condition;
#     tab1 paraphrase keeps some experts + required ---
phrase_replace(
    2025, "de39",
    en_pairs=[("Making a basic test compulsory",
               "Making the test compulsory"),
              ("a basic test can include", "the test can include"),
              ("preparing for a simple test",
               "preparing for the test"),
              ("a basic test to verify", "a test to verify")],
    vi_pairs=[("bắt buộc vượt qua bài kiểm tra cơ bản",
               "bắt buộc vượt qua bài kiểm tra"),
              ("một bài kiểm tra cơ bản có thể bao gồm",
               "bài kiểm tra có thể bao gồm"),
              ("chuẩn bị cho bài kiểm tra đơn giản",
               "chuẩn bị cho bài kiểm tra")],
    stances={"completely_agree"})
set_position(2025, "de39", "completely_agree", rebuild=True)

# --- de38 completely agree: best way on safety, not ease of
#     enforcement (primary + alt routes + labels) ---
CA38 = {"completely_agree"}
for old, new, vi, words in [
    ("A higher minimum age also protects other road users by "
     "keeping the least experienced drivers out of independent "
     "traffic for longer.",
     "A higher minimum age also protects other road users by "
     "keeping the least experienced and most impulsive drivers out "
     "of independent traffic during their highest-risk years.",
     "Tuổi tối thiểu cao hơn cũng bảo vệ người tham gia giao "
     "thông khác bằng cách giữ những người lái ít kinh nghiệm và "
     "bốc đồng nhất khỏi giao thông độc lập trong những năm rủi ro "
     "cao nhất của họ.",
     ["protects other road users", "highest-risk years"]),
    ("A higher driving age is also comparatively simple to enforce "
     "because eligibility can be checked before a licence is "
     "issued.",
     "Delaying independent driving until drivers are older reduces "
     "crashes caused by impulsivity as well as inexperience, which "
     "no other single measure achieves.",
     "Trì hoãn việc tự lái đến khi người lái lớn tuổi hơn giảm tai "
     "nạn do bốc đồng cũng như thiếu kinh nghiệm, điều không biện "
     "pháp đơn lẻ nào khác đạt được.",
     ["reduces crashes caused by impulsivity",
      "no other single measure"]),
    ("Programmes aimed at changing behaviour require participants "
     "to keep applying what they learn, whereas age eligibility "
     "can be checked at the point of licensing.",
     "Training and publicity can only influence drivers who are "
     "already on the road, whereas a higher age removes the "
     "highest-risk group from independent driving altogether.",
     "Đào tạo và tuyên truyền chỉ ảnh hưởng người lái đã tham gia "
     "giao thông, trong khi tuổi cao hơn loại bỏ hoàn toàn nhóm "
     "rủi ro cao nhất khỏi việc tự lái.",
     ["already on the road", "highest-risk group"]),
    ("I regard the combination of delayed risk exposure and an "
     "easily checked condition as a reason to favour an age rule "
     "over a single programme focused only on behavioural change.",
     "That combination of delayed exposure and greater maturity is "
     "why an age rule improves safety more than any single "
     "programme focused only on behavioural change.",
     "Sự kết hợp giữa trì hoãn tiếp xúc rủi ro và trưởng thành hơn "
     "là lý do quy định tuổi cải thiện an toàn hơn bất kỳ chương "
     "trình đơn lẻ nào chỉ tập trung thay đổi hành vi.",
     ["delayed exposure and greater maturity",
      "more than any single programme"]),
    ("An applicant's age can be checked before licensing, while "
     "safe behaviour cannot be guaranteed by a single training "
     "course.",
     "An older beginner brings more mature judgement to the same "
     "traffic, while a single training course cannot give a "
     "younger driver that maturity.",
     "Người mới lái lớn tuổi hơn mang phán đoán trưởng thành hơn "
     "vào cùng dòng giao thông, trong khi một khóa đào tạo không "
     "thể cho người lái trẻ hơn sự trưởng thành đó.",
     ["more mature judgement", "that maturity"]),
    ("For instance, a licensing office can simply refuse an "
     "application from a fifteen-year-old, while no test can "
     "guarantee that a new driver will always behave safely once "
     "alone on the road.",
     "For instance, a fifteen-year-old who cannot yet drive alone "
     "cannot take friends home from a late event and be pressed "
     "to hurry, however well that teenager performed in a test.",
     "Ví dụ, thiếu niên mười lăm tuổi chưa được tự lái không thể "
     "chở bạn về từ sự kiện muộn và bị thúc giục vội vã, dù em đó "
     "thể hiện tốt thế nào trong bài kiểm tra.",
     ["cannot yet drive alone", "pressed to hurry"]),
    ("A licensing authority can use a verified date of birth to "
     "apply the same eligibility rule to every applicant.",
     "Every year of delay moves independent driving further from "
     "the age at which risk-taking and peer pressure peak.",
     "Mỗi năm trì hoãn đưa việc tự lái xa hơn khỏi độ tuổi mà mạo "
     "hiểm và áp lực bạn bè đạt đỉnh.",
     ["Every year of delay", "peer pressure peak"]),
    ("This gives authorities a clear way to delay independent "
     "driving across an entire age group through checks they "
     "already perform.",
     "The whole age group therefore gains maturity before facing "
     "complex traffic alone.",
     "Toàn bộ nhóm tuổi vì vậy trưởng thành hơn trước khi đối mặt "
     "giao thông phức tạp một mình.",
     ["gains maturity", "complex traffic alone"]),
    ("For instance, a licensing office could refuse an application "
     "from a seventeen-year-old under a new minimum age of "
     "eighteen, even if the applicant had passed a theory test.",
     "For instance, a seventeen-year-old who must wait another "
     "year spends that year as a passenger, watching how "
     "experienced drivers judge gaps and hazards.",
     "Ví dụ, thiếu niên mười bảy tuổi phải chờ thêm một năm sẽ "
     "dành năm đó làm hành khách, quan sát cách người lái có kinh "
     "nghiệm phán đoán khoảng trống và nguy hiểm.",
     ["must wait another year", "judge gaps and hazards"]),
    ("An age rule gives enforcement officers an objective "
     "condition to verify during an existing licence check, "
     "without requiring them to witness unsafe behaviour first.",
     "An age rule prevents the riskiest journeys from happening at "
     "all, rather than punishing unsafe behaviour after it occurs.",
     "Quy định tuổi ngăn những chuyến đi rủi ro nhất xảy ra ngay "
     "từ đầu, thay vì phạt hành vi nguy hiểm sau khi nó xảy ra.",
     ["prevents the riskiest journeys", "rather than punishing"]),
    ("That makes it possible to intervene before a young driver "
     "commits a separate traffic offence or causes a crash.",
     "Prevention before exposure is safer than intervention after "
     "a young driver has already committed an offence or caused a "
     "crash.",
     "Phòng ngừa trước khi tiếp xúc rủi ro an toàn hơn can thiệp "
     "sau khi người lái trẻ đã vi phạm hoặc gây tai nạn.",
     ["Prevention before exposure", "safer than intervention"]),
    ("For example, officers conducting a routine stop could "
     "identify a driver below the legal age by checking official "
     "records even if the vehicle had been driven carefully up to "
     "that point.",
     "For example, teenagers who travel as passengers or by bus "
     "during the delay simply cannot cause the late-night crashes "
     "that young drivers are prone to.",
     "Ví dụ, thiếu niên đi làm hành khách hoặc xe buýt trong thời "
     "gian trì hoãn đơn giản là không thể gây những tai nạn đêm "
     "khuya mà người lái trẻ dễ gặp.",
     ["travel as passengers", "late-night crashes"]),
    ("A single age threshold also treats applicants equally across "
     "different training centres, so the outcome does not depend "
     "on which office or instructor a family happens to choose.",
     "A single age threshold also protects every young driver "
     "equally, including those whose families would otherwise "
     "press them to drive before they are ready.",
     "Ngưỡng tuổi duy nhất cũng bảo vệ mọi người lái trẻ như "
     "nhau, kể cả những em mà gia đình có thể thúc ép lái xe trước "
     "khi sẵn sàng.",
     ["protects every young driver equally",
      "before they are ready"]),
    ("That uniformity removes discretionary judgements about "
     "whether one teenager seems mature enough, which families "
     "could otherwise challenge as unfair.",
     "No teenager is then exposed to independent traffic on the "
     "basis of an optimistic judgement about individual maturity.",
     "Không thiếu niên nào khi đó tiếp xúc giao thông độc lập dựa "
     "trên phán đoán lạc quan về sự trưởng thành cá nhân.",
     ["No teenager is then exposed", "individual maturity"]),
    ("For example, two applicants of the same age in different "
     "towns receive the same decision, even if one instructor "
     "considers their own pupil unusually mature.",
     "For example, two teenagers of the same age both wait, even "
     "if one seems unusually mature, so neither faces complex "
     "traffic alone during the highest-risk period.",
     "Ví dụ, hai thiếu niên cùng tuổi đều chờ, dù một em có vẻ "
     "trưởng thành khác thường, nên không em nào đối mặt giao "
     "thông phức tạp một mình trong giai đoạn rủi ro cao nhất.",
     ["both wait", "highest-risk period"]),
    ("A single legal age can also give driving schools and "
     "families a predictable point at which unsupervised driving "
     "becomes permitted.",
     "The delay also gives families and driving schools a longer "
     "period of supervised practice before unsupervised driving "
     "begins.",
     "Việc trì hoãn cũng cho gia đình và trường dạy lái thời gian "
     "luyện tập có giám sát dài hơn trước khi việc tự lái bắt đầu.",
     ["longer period of supervised practice",
      "before unsupervised driving begins"]),
    ("For example, a school could schedule its final licence "
     "assessment only after a learner has reached the new age "
     "threshold.",
     "For example, a learner can practise busy junctions with an "
     "instructor throughout the extra year instead of facing them "
     "alone at once.",
     "Ví dụ, người học có thể luyện các nút giao đông đúc cùng "
     "giáo viên suốt năm thêm đó thay vì đối mặt một mình ngay lập "
     "tức.",
     ["practise busy junctions", "throughout the extra year"]),
    ("This clarity helps reduce confusion about eligibility across "
     "instructors, learners and licensing offices.",
     "That extra supervised experience, gained at a more mature "
     "age, is itself a safety gain no publicity campaign can "
     "match.",
     "Kinh nghiệm có giám sát thêm đó, đạt được ở tuổi trưởng "
     "thành hơn, tự nó là lợi ích an toàn mà không chiến dịch "
     "tuyên truyền nào sánh được.",
     ["extra supervised experience", "more mature age"]),
]:
    replace_matching(2025, "de38", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances=CA38)
set_position(2025, "de38", "completely_agree", rebuild=True)

# --- de19 agree: younger leaders better generally, no modern-
#     organisations narrowing, no competence condition ---
set_position(
    2025, "de19", "agree",
    pos="Dù lãnh đạo lớn tuổi có thể có kinh nghiệm quý giá, tôi "
        "đồng ý rằng lãnh đạo trẻ nhìn chung tốt hơn, vì họ mang lại "
        "kiến thức cập nhật, khả năng thích nghi và sự cởi mở với "
        "cách làm việc mới.",
    rebuild=True)
for old, new, vi, words in [
    ("Although older leaders may bring valuable experience, I "
     "agree that younger leaders are generally better suited to "
     "modern organisations, because they are more likely to bring "
     "recent technical knowledge, adaptability and openness to new "
     "ways of working; age alone, however, does not guarantee "
     "competence.",
     "Although older leaders may bring valuable experience, I "
     "agree that younger leaders would generally be better, "
     "because they are more likely to bring recent technical "
     "knowledge, adaptability and openness to new ways of working.",
     "Dù lãnh đạo lớn tuổi có thể có kinh nghiệm quý giá, tôi "
     "đồng ý rằng lãnh đạo trẻ nhìn chung sẽ tốt hơn, vì họ dễ "
     "mang lại kiến thức kỹ thuật cập nhật, khả năng thích nghi và "
     "sự cởi mở với cách làm việc mới.",
     ["younger leaders would generally be better",
      "openness to new ways of working"]),
    ("However, I believe younger leaders are often better suited "
     "to modern organisations because they bring fresh perspectives "
     "and adaptability.",
     "However, I believe younger leaders are generally better "
     "because they bring fresh perspectives and adaptability to "
     "any organisation.",
     "Tuy nhiên, tôi tin lãnh đạo trẻ nhìn chung tốt hơn vì họ "
     "mang lại góc nhìn mới và khả năng thích nghi cho bất kỳ tổ "
     "chức nào.",
     ["generally better", "any organisation"]),
    ("Younger leaders are generally better suited to modern "
     "organisations when their adaptability and recent knowledge "
     "are combined with sound judgement, even though older leaders "
     "may offer valuable experience and networks.",
     "Younger leaders are generally better, because their "
     "adaptability and recent knowledge outweigh the experience "
     "and networks older leaders may offer.",
     "Lãnh đạo trẻ nhìn chung tốt hơn, vì khả năng thích nghi và "
     "kiến thức cập nhật của họ lớn hơn kinh nghiệm và mạng lưới "
     "mà lãnh đạo lớn tuổi có thể mang lại.",
     ["generally better", "outweigh the experience"]),
]:
    replace_matching(2025, "de19", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"agree"})

# --- tab1 paraphrase decisive element dropped ---
tab1(2025, "de50", 0,
     en="Printed books are claimed to be unnecessary now that all "
        "writing can be stored electronically, although others see "
        "an important continuing role for print.",
     vi="Một số người cho rằng sách in không còn cần thiết vì mọi "
        "văn bản đều có thể lưu trữ điện tử, trong khi người khác "
        "tin sách in vẫn đóng vai trò quan trọng.")
tab1(2025, "de22", 0,
     en="Imprisonment for every offender is supported by some, "
        "whereas others believe there are better alternatives.",
     vi="Một số người nghĩ mọi người phạm pháp nên bị bỏ tù, trong "
        "khi số khác tin rằng có những biện pháp thay thế tốt hơn.")
# de94/de39 tab1 fixed above.

# --- de82: no main responsibility; intro1 not verbatim; minors ---
tab1(2025, "de82", 1,
     en="The question is whether children should be taught to "
        "recycle materials and avoid waste at school or at home.",
     vi="Câu hỏi là trẻ nên được dạy tái chế vật liệu và tránh "
        "lãng phí ở trường hay ở nhà.",
     note="Giữ nơi dạy school/home và cả hai hành vi; không thêm "
          "main responsibility.")
replace_matching(
    2025, "de82",
    "Some people think children should be taught at school to "
    "recycle materials and avoid waste, while others believe they "
    "should be taught this at home.",
    en="Whether children should learn to recycle materials and "
       "avoid waste at school or at home is a subject of debate.",
    vi="Việc trẻ nên học tái chế vật liệu và tránh lãng phí ở "
       "trường hay ở nhà là chủ đề gây tranh luận.",
    words=["recycle materials and avoid waste", "at school or at "
            "home"],
    structure="Whether children should learn to recycle materials "
              "and avoid waste at school or at home is a subject of "
              "debate.")
phrase_replace(
    2025, "de82",
    en_pairs=[("Those who see parents as the main teachers of "
               "environmental values argue that parents are the "
               "earliest and most influential teachers of "
               "environmental values.",
               "Those who favour teaching at home argue that parents "
               "shape children's waste habits earliest, through "
               "daily example."),
              ("Those who see parents as the main teachers of "
               "environmental values regard parents as early and "
               "influential guides to everyday waste habits.",
               "Those who favour teaching at home regard parents as "
               "early and influential guides to everyday waste "
               "habits."),
              ("schools should lead recycling education",
               "children should be taught recycling and waste "
               "avoidance at school"),
              ("Schools should lead recycling education",
               "Children should be taught recycling and waste "
               "avoidance at school"),
              ("schools should lead because they can teach recycling "
               "systematically",
               "school is the place to teach recycling and waste "
               "avoidance systematically"),
              ("Those who see schools as leading on recycling "
               "education argue that",
               "Those who favour teaching at school argue that"),
              ("school should lead", "school is the place to teach "
               "this")],
    vi_pairs=[("Những người coi cha mẹ là người dạy chính về giá "
               "trị môi trường cho rằng cha mẹ là người dạy sớm nhất "
               "và có ảnh hưởng nhất về giá trị môi trường.",
               "Những người ủng hộ dạy ở nhà cho rằng cha mẹ định "
               "hình thói quen xử lý rác của trẻ sớm nhất, qua gương "
               "hằng ngày."),
              ("trường nên dẫn dắt giáo dục tái chế",
               "trẻ nên được dạy tái chế và tránh lãng phí ở trường"),
              ("Trường nên dẫn dắt giáo dục tái chế",
               "Trẻ nên được dạy tái chế và tránh lãng phí ở trường")])
for sid in ("view_a_stronger", "view_b_stronger", "integrated"):
    set_position(2025, "de82", sid, rebuild=True)

# --- de13: paraphrase + intro1 not verbatim question ---
tab1(2025, "de13", 0,
     en="It is suggested that governments should fund public art, "
        "such as paintings and statues, in order to make towns and "
        "cities more attractive places to live.",
     vi="Có ý kiến đề xuất chính phủ nên tài trợ nghệ thuật công "
        "cộng, chẳng hạn tranh và tượng, để thị trấn và thành phố "
        "trở thành nơi sống hấp dẫn hơn.",
     note="Giữ governments should fund, paintings/statues và mục "
          "đích attractive places to live; diễn đạt lại, không chép "
          "nguyên văn đề.")
replace_matching(
    2025, "de13",
    "Some people suggest that governments should spend money on "
    "public works of art, such as paintings and statues, to make "
    "towns and cities more attractive places to live.",
    en="It is suggested that governments should fund public art, "
       "such as paintings and statues, in order to make towns and "
       "cities more attractive places to live.",
    vi="Có ý kiến đề xuất chính phủ nên tài trợ nghệ thuật công "
       "cộng, chẳng hạn tranh và tượng, để thị trấn và thành phố "
       "trở thành nơi sống hấp dẫn hơn.",
    words=["fund public art", "more attractive places to live"],
    structure="It is suggested that governments should fund public "
              "art, such as [tranh và tượng], in order to make "
              "[thị trấn và thành phố] more attractive places to "
              "live.")

# --- de22 view_a tab4 body2: repeat non-violent default, no
#     circular fragment (rebuild from slots after body fix) ---
set_position(2025, "de22", "view_a_stronger", rebuild=True)

for old, new, vi, words in [
    ("Keeping serious violent offenders in custody can protect "
     "others during their sentences while acknowledging the harm "
     "suffered by victims.",
     "Custody as the default protects the public from violent "
     "offenders and also stops repeat non-violent offenders, such "
     "as persistent burglars and fraudsters, from continuing to "
     "harm new victims.",
     "Giam giữ làm mặc định bảo vệ công chúng khỏi người phạm tội "
     "bạo lực và cũng ngăn người tái phạm không bạo lực, như kẻ "
     "trộm cắp và lừa đảo dai dẳng, tiếp tục gây hại cho nạn nhân "
     "mới.",
     ["Custody as the default", "repeat non-violent offenders"]),
    ("A clear and proportionate sentence can communicate that "
     "serious offences have consequences, although deterrence also "
     "depends on the likelihood of detection and enforcement.",
     "A clear custodial sentence also deters repeated non-violent "
     "offending by showing that each new offence brings a real "
     "loss of liberty, not another warning.",
     "Bản án tù rõ ràng cũng răn đe tái phạm không bạo lực bằng "
     "cách cho thấy mỗi tội mới mang lại mất tự do thật, không phải "
     "thêm một cảnh cáo.",
     ["deters repeated non-violent offending",
      "real loss of liberty"]),
    ("While serious offenders are incarcerated, they are unable to "
     "harm the public outside prison, and substantial sentences "
     "can reassure victims that grave offences carry real "
     "consequences.",
     "Victims of repeated theft or fraud gain the same reassurance "
     "as victims of violence: the offender is removed, and the "
     "sentence marks the cumulative harm of the repeat offences.",
     "Nạn nhân của trộm cắp hoặc lừa đảo lặp lại nhận được sự yên "
     "tâm như nạn nhân bạo lực: người phạm tội bị loại bỏ, và bản "
     "án đánh dấu tổn hại tích lũy của các tội tái phạm.",
     ["repeated theft or fraud", "cumulative harm"]),
    ("For example, imprisoning a violent repeat offender can give "
     "identifiable victims a period without fear of immediate "
     "contact, during which they can recover and rebuild their "
     "routines.",
     "For example, imprisoning a persistent burglar protects the "
     "whole neighbourhood from further break-ins and gives past "
     "victims a period without fear of another offence.",
     "Ví dụ, giam giữ kẻ trộm cắp dai dẳng bảo vệ cả khu dân cư "
     "khỏi thêm vụ đột nhập và cho nạn nhân cũ một thời gian không "
     "sợ tội phạm nữa.",
     ["persistent burglar", "further break-ins"]),
]:
    replace_matching(2025, "de22", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"view_a_stronger"})

# --- Minors: tab4 fragments/placeholder (rebuild chains from full
#     slot sentences), de107 rent-stabilisation drift, verbatim
#     paraphrase de67/de19, attribution widely/often de38/de57/de73,
#     de98 paraphrase presupposes because ---
for year, de, sid in [(2025, "de51", "default"),
                      (2025, "de72", "default"),
                      (2025, "de30", "default"),
                      (2025, "de23", "default"),
                      (2025, "de11", "agree"),
                      (2025, "de11", "disagree")]:
    set_position(year, de, sid, rebuild=True)
# de51 conditional verdict -> unconditional largely positive
set_position(
    2025, "de51", "default",
    pos="Tôi cho rằng xu hướng này phần lớn tích cực: dù quảng cáo "
        "gây áp lực mua sắm, nó giúp mọi người khám phá lựa chọn "
        "đáng giá và tiếp cận thông tin, dịch vụ dễ dàng hơn.",
    label="Chủ yếu tích cực")
for old, new, vi, words in [
    ("Although widespread advertising can pressure consumers into "
     "unnecessary purchases, I consider this trend largely positive "
     "when it helps people discover worthwhile options and makes "
     "information or services easier to access.",
     "Although widespread advertising can pressure consumers into "
     "unnecessary purchases, I consider this trend largely "
     "positive because it helps people discover worthwhile options "
     "and makes information or services easier to access.",
     "Dù quảng cáo phổ biến có thể gây sức ép khiến người tiêu "
     "dùng mua sắm không cần thiết, tôi cho rằng xu hướng này phần "
     "lớn tích cực vì nó giúp mọi người khám phá lựa chọn đáng giá "
     "và tiếp cận thông tin hoặc dịch vụ dễ dàng hơn.",
     ["largely positive because", "worthwhile options"]),
    ("Overall, advertising can be a positive development when it "
     "improves access to useful information and services, provided "
     "intrusive targeting is restrained.",
     "Overall, advertising is largely a positive development "
     "because it improves access to useful information and "
     "services, even though intrusive targeting needs restraint.",
     "Nhìn chung, quảng cáo phần lớn là diễn biến tích cực vì nó "
     "cải thiện khả năng tiếp cận thông tin và dịch vụ hữu ích, dù "
     "hoạt động nhắm mục tiêu gây phiền nhiễu cần được kiềm chế.",
     ["largely a positive development", "even though"]),
]:
    replace_matching(2025, "de51", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].")
# de107: rent stabilisation not in thesis (subsidised housing +
# youth employment) -> align body2 + vocab
replace_matching(
    2025, "de107",
    "Well-designed rent stabilisation, together with subsidised "
    "housing and public-private partnerships, can protect tenants "
    "without discouraging new building.",
    en="Expanding subsidised housing near jobs, together with "
       "training and youth employment programmes, can ease both "
       "the housing and the work problem at once.",
    vi="Mở rộng nhà ở được trợ giá gần nơi làm việc, cùng đào tạo "
       "và chương trình việc làm cho thanh niên, có thể giảm cả vấn "
       "đề nhà ở lẫn việc làm cùng lúc.",
    words=["subsidised housing near jobs",
           "youth employment programmes"],
    structure="Expanding subsidised housing near jobs, together "
              "with [đào tạo/việc làm thanh niên], can ease both "
              "[nhà ở và việc làm].")
set_position(2025, "de107", "default", rebuild=True)
# verbatim paraphrases de67/de19 (paraphrase 0 + intro1)
tab1(2025, "de67", 0,
     en="Some argue that every wild animal should be protected, "
        "whereas others would limit conservation efforts to certain "
        "species only.",
     vi="Một số người cho rằng mọi động vật hoang dã nên được bảo "
        "vệ, trong khi người khác chỉ giới hạn nỗ lực bảo tồn ở một "
        "số loài nhất định.")
replace_matching(
    2025, "de67",
    "Whether every wild animal species deserves protection or "
    "whether conservation efforts should be selective remains a "
    "subject of debate.",
    en="Some argue that every wild animal should be protected, "
       "whereas others would limit conservation efforts to certain "
       "species only.",
    vi="Một số người cho rằng mọi động vật hoang dã nên được bảo "
       "vệ, trong khi người khác chỉ giới hạn nỗ lực bảo tồn ở một "
       "số loài nhất định.",
    words=["every wild animal", "certain species only"],
    structure="Some argue that every wild animal should be "
              "protected, whereas others would limit conservation "
              "efforts to certain species only.")
tab1(2025, "de19", 0,
     en="Those who lead organisations are usually older, but some "
        "people believe younger leaders would be better.",
     vi="Những người lãnh đạo tổ chức thường lớn tuổi hơn, nhưng "
        "một số người tin lãnh đạo trẻ sẽ tốt hơn.")
replace_matching(
    2025, "de19",
    "It is often observed that leadership positions in "
    "organisations are typically held by older individuals, while "
    "some argue that younger leaders would be more effective.",
    en="Those who lead organisations are usually older, but some "
       "people believe younger leaders would be better.",
    vi="Những người lãnh đạo tổ chức thường lớn tuổi hơn, nhưng "
       "một số người tin lãnh đạo trẻ sẽ tốt hơn.",
    words=["usually older", "younger leaders would be better"],
    structure="Those who lead organisations are usually older, but "
              "some people believe younger leaders would be better.")
# attribution widely/often where the question says some people
for year, de in [(2025, "de38"), (2025, "de57"), (2025, "de73")]:
    phrase_replace(
        year, de,
        en_pairs=[("It is widely argued that", "Some people argue "
                   "that"),
                  ("It is often argued that", "Some people argue "
                   "that"),
                  ("Some people argue that the human inclination",
                   "The human tendency")],
        vi_pairs=[("Người ta thường cho rằng", "Một số người cho "
                   "rằng"),
                  ("người ta thường cho rằng", "một số người cho "
                   "rằng")])
# de73 intro1: question asserts tendency shown in popularity; no
# some-people attribution either
phrase_replace(
    2025, "de73",
    en_pairs=[("The human tendency to imitate others is clearly "
               "reflected in the widespread popularity of fashion "
               "trends and consumer products.",
               "People's tendency to copy one another is shown in "
               "the popularity of fashion and consumer goods.")],
    vi_pairs=[("Xu hướng bắt chước lẫn nhau của con người thể hiện "
               "rõ trong sự phổ biến của thời trang và hàng tiêu "
               "dùng.",
               "Xu hướng bắt chước lẫn nhau của con người thể hiện "
               "trong sự phổ biến của thời trang và hàng tiêu dùng.")])
for sid in ("largely_agree", "largely_disagree", "completely_agree"):
    set_position(2025, "de73", sid, rebuild=True)
# de98 paraphrase 2 presupposes because -> neutral question form
tab1(2025, "de98", 1,
     en="The question is whether the replacement of traditional "
        "foods by international fast foods has a negative effect on "
        "families and societies.",
     vi="Vấn đề là liệu việc đồ ăn nhanh quốc tế thay thế món ăn "
        "truyền thống có gây ảnh hưởng tiêu cực cho gia đình và xã "
        "hội hay không.",
     note="Replacement nhấn quá trình thay thế thường xuyên, không "
          "phải ăn thỉnh thoảng; không presuppose because.")

# =====================================================================
# Corpus analogues
# =====================================================================
# Conditional verdicts: mainly positive/negative when/where/provided
# in intro2/conclusion -> unconditional verdict with because/even
# though (2026 de1, de135; de136/de51 above).
phrase_replace(
    2026, "de1",
    en_pairs=[("the decline is mainly negative when it removes "
               "useful opportunities to practise writing and process "
               "information actively",
               "the decline is mainly negative because it removes "
               "useful opportunities to practise writing and process "
               "information actively"),
              ("the decline is mainly positive where handwriting is "
               "still taught but no longer slows down everyday "
               "communication",
               "the decline is mainly positive because handwriting "
               "can still be taught without slowing down everyday "
               "communication")],
    vi_pairs=[("sự suy giảm này chủ yếu tiêu cực khi nó loại bỏ cơ "
               "hội luyện viết và xử lý thông tin chủ động",
               "sự suy giảm này chủ yếu tiêu cực vì nó loại bỏ cơ "
               "hội luyện viết và xử lý thông tin chủ động")])
for sid in ("default", "positive", "guided-negative"):
    if sid in SRC[2026]["de1"]["stances"]:
        set_position(2026, "de1", sid, rebuild=True)
phrase_replace(
    2026, "de135",
    en_pairs=[("I regard the shift as mainly negative when they "
               "replace the opportunities for discussion and "
               "practical training that students need to explain "
               "their reasoning or show what they can do.",
               "I regard the shift as mainly negative because "
               "replacing face-to-face teaching removes opportunities "
               "for discussion and practical training that students "
               "need to explain their reasoning or show what they "
               "can do."),
              ("provided online courses still include the "
               "discussion, feedback and supervised practice that "
               "particular courses require",
               "even though online courses must still include the "
               "discussion, feedback and supervised practice that "
               "particular courses require"),
              ("miễn là khóa học trực tuyến vẫn gồm thảo luận trực "
               "tiếp và thực hành có giám sát khi cần",
               "dù khóa học trực tuyến vẫn phải gồm thảo luận trực "
               "tiếp và thực hành có giám sát khi cần")],
    vi_pairs=[("tôi xem việc thay thế giảng dạy trực tiếp bằng "
               "khóa học trực tuyến là chủ yếu tiêu cực vì nó có thể "
               "loại bỏ cơ hội thảo luận và thực hành mà sinh viên "
               "cần để trình bày cách lập luận hoặc thể hiện năng "
               "lực, dù khóa học trực tuyến linh hoạt",
               "tôi xem việc thay thế giảng dạy trực tiếp bằng "
               "khóa học trực tuyến là chủ yếu tiêu cực vì nó loại "
               "bỏ cơ hội thảo luận và thực hành mà sinh viên cần để "
               "trình bày cách lập luận hoặc thể hiện năng lực, dù "
               "khóa học trực tuyến linh hoạt")])
for sid in ("positive", "negative"):
    set_position(2026, "de135", sid, rebuild=True)
set_position(
    2026, "de135", "positive",
    pos="Tôi xem việc thay thế giảng dạy trực tiếp bằng khóa học "
        "trực tuyến là chủ yếu tích cực vì nó có thể mở rộng cơ hội "
        "học và cho sinh viên học theo nhịp độ riêng, dù khóa học "
        "trực tuyến vẫn phải gồm thảo luận trực tiếp và thực hành có "
        "giám sát khi cần.")
set_position(
    2026, "de135", "negative",
    pos="Tôi xem việc thay thế giảng dạy trực tiếp bằng khóa học "
        "trực tuyến là chủ yếu tiêu cực vì nó loại bỏ cơ hội thảo "
        "luận và thực hành mà sinh viên cần để trình bày cách lập "
        "luận hoặc thể hiện năng lực, dù khóa học trực tuyến linh "
        "hoạt.")

# Degree collapse analogues: 2025 de84 completely provided-not-
# overload; 2025 de95 largely/completely disagree identical body;
# 2026 de11 largely/completely disagree near-identical.
phrase_replace(
    2025, "de84",
    en_pairs=[("provided that it is taught without overloading the "
               "curriculum",
               "and curriculum time must be found for it"),
              ("Although schools must avoid overloading students, I "
               "strongly agree",
               "I completely agree"),
              ("I strongly support teaching financial literacy",
               "I completely support teaching financial literacy to "
               "all students")],
    vi_pairs=[("miễn là không làm quá tải chương trình",
               "và phải dành thời lượng chương trình cho nội dung "
               "này")],
    stances={"completely_agree"})
set_position(2025, "de84", "completely_agree", rebuild=True)
for old, new, vi, words in [
    ("Admittedly, genetics, living conditions and medical care "
     "also affect lifespan, so individual outcomes cannot be "
     "predicted from habits alone.",
     "Genetics and medical care do not make diet and exercise "
     "optional: they change the starting point, but healthy habits "
     "remain essential at every starting point.",
     "Di truyền và chăm sóc y tế không khiến ăn uống và vận động "
     "thành tùy chọn: chúng thay đổi điểm khởi đầu, nhưng thói "
     "quen lành mạnh vẫn thiết yếu ở mọi điểm khởi đầu.",
     ["do not make diet and exercise optional",
      "essential at every starting point"]),
    ("However, I completely disagree with this view, as a large "
     "body of scientific evidence links diet and exercise to better "
     "health and longer life.",
     "A healthy diet and regular exercise are therefore essential "
     "for a long and healthy life, not merely helpful: without "
     "them, disease risk rises whatever a person's genes or "
     "medical care.",
     "Chế độ ăn lành mạnh và vận động đều đặn vì vậy thiết yếu "
     "cho cuộc sống lâu và khỏe, không chỉ hữu ích: thiếu chúng, "
     "nguy cơ bệnh tật tăng bất kể gen hay chăm sóc y tế của một "
     "người.",
     ["essential for a long and healthy life",
      "not merely helpful"]),
]:
    replace_matching(2025, "de95", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"completely_disagree"})
set_position(2025, "de95", "completely_disagree", rebuild=True)
for old, new, vi, words in [
    ("Admittedly, the Internet certainly offers easy access to "
     "information and educational resources.",
     "Access to information online is not schooling at all: it "
     "supplies material, but it cannot observe a child, correct "
     "misunderstandings face to face or guarantee that any "
     "particular child studies.",
     "Tiếp cận thông tin trực tuyến hoàn toàn không phải là việc "
     "học ở trường: nó cung cấp tài liệu, nhưng không thể quan sát "
     "trẻ, sửa hiểu lầm trực tiếp hay bảo đảm bất kỳ trẻ cụ thể "
     "nào học tập.",
     ["is not schooling at all", "correct misunderstandings"]),
    ("However, schools remain essential for children generally "
     "because education requires structured guidance and social "
     "development as well as access to information.",
     "Schools are necessary for every child, without exception, "
     "because safeguarding, daily socialisation and supervised "
     "routines are part of education itself, not optional extras "
     "that families may or may not reproduce.",
     "Trường học cần thiết cho mọi trẻ, không ngoại lệ, vì bảo vệ, "
     "xã hội hóa hằng ngày và nếp sinh hoạt có giám sát là một "
     "phần của giáo dục, không phải phần phụ tùy chọn mà gia đình "
     "có thể tái tạo hoặc không.",
     ["necessary for every child", "without exception"]),
]:
    replace_matching(2026, "de11", old, en=new, vi=vi, words=words,
                     structure=f"{new.split(',')[0]} [cụm then chốt: "
                               f"{words[0]}].",
                     stances={"completely_disagree"})
set_position(2026, "de11", "completely_disagree", rebuild=True)
set_position(2026, "de11", "largely_disagree", rebuild=True)

# Best-way ease-of-enforcement analogue: 2026 de117 completely agree
phrase_replace(
    2026, "de117",
    en_pairs=[("A higher driving age is also comparatively simple "
               "to enforce because eligibility can be checked before "
               "a licence is issued.",
               "Delaying independent driving until drivers are older "
               "reduces crashes caused by impulsivity as well as "
               "inexperience, which no other single measure "
               "achieves.")],
    vi_pairs=[("Tuổi lái xe cao hơn cũng tương đối đơn giản để thực "
               "thi vì điều kiện có thể được kiểm tra trước khi cấp "
               "bằng.",
               "Trì hoãn việc tự lái đến khi người lái lớn tuổi hơn "
               "giảm tai nạn do bốc đồng cũng như thiếu kinh nghiệm, "
               "điều không biện pháp đơn lẻ nào khác đạt được.")],
    stances={"completely_agree"})
set_position(2026, "de117", "completely_agree", rebuild=True)

# Verbatim paraphrase/intro1 analogues: 2025 de26/de58 paraphrase,
# de103/de91 intro1
tab1(2025, "de26", 0,
     en="Animal and plant populations are falling in many "
        "countries.",
     vi="Quần thể động vật và thực vật đang suy giảm ở nhiều quốc "
        "gia.")
tab1(2025, "de58", 0,
     en="News outlets should carry more positive stories.",
     vi="Các cơ quan báo chí nên đưa thêm nhiều tin tích cực hơn.")
replace_matching(
    2025, "de103",
    "In some countries, young people are encouraged to work or "
    "travel for a year between finishing high school and starting "
    "university.",
    en="In some countries, a year of work or travel between high "
       "school and university is encouraged for young people.",
    vi="Ở một số nước, người trẻ được khuyến khích dành một năm "
       "làm việc hoặc du lịch giữa trung học và đại học.",
    words=["a year of work or travel", "between high school and "
            "university"],
    structure="In some countries, a year of work or travel between "
              "high school and university is encouraged for young "
              "people.")
replace_matching(
    2026, "de91",
    "Major cities have become too big and overcrowded.",
    en="Large cities have grown too big and too crowded.",
    vi="Các thành phố lớn đã trở nên quá lớn và quá đông đúc.",
    words=["too big and too crowded"],
    structure="Large cities have grown too big and too crowded.")

# Attribution widely/often corpus: question does not say widely/
# often -> Some people argue (intro1 + tab4 vi via pairs)
for p in ACAD["prompts"]:
    if re.search(r"\b(widely|often)\b", p["question"], re.I):
        continue
    phrase_replace(
        p["year"], p["id"],
        en_pairs=[("It is widely argued that", "Some people argue "
                   "that"),
                  ("It is often argued that", "Some people argue "
                   "that"),
                  ("It is widely believed that", "Some people believe "
                   "that"),
                  ("It is often believed that", "Some people believe "
                   "that")],
        vi_pairs=[("Người ta thường cho rằng", "Một số người cho "
                   "rằng"),
                  ("người ta thường cho rằng", "một số người cho "
                   "rằng")])

# Scope expansion / primary-responsibility analogues
phrase_replace(
    2025, "de48",
    en_pairs=[("Whether individuals or governments should bear "
               "primary responsibility for maintaining citizens' "
               "health and diet remains a subject of debate.",
               "Whether individuals are responsible for their own "
               "health and diet, or governments should ensure that "
               "citizens have access to healthy food and lifestyles, "
               "remains a subject of debate."),
              ("individuals should take primary responsibility for "
               "their diet and lifestyle choices",
               "individuals are responsible for their own health and "
               "diet")],
    vi_pairs=[("cá nhân nên chịu trách nhiệm chính đối với lựa "
               "chọn ăn uống và sinh hoạt của mình",
               "cá nhân chịu trách nhiệm về sức khỏe và chế độ ăn "
               "của mình")])
set_position(
    2025, "de48", "view_a_stronger",
    pos="Cá nhân chịu trách nhiệm về sức khỏe và chế độ ăn của "
        "mình; chính phủ giảm rào cản tiếp cận thực phẩm và lối "
        "sống lành mạnh.",
    rebuild=True)
set_position(2025, "de48", "view_b_stronger", rebuild=True)
phrase_replace(
    2026, "de40",
    en_pairs=[("Retirement should be funded mainly by governments, "
               "some believe, whereas others think individuals "
               "should save for their own retirement.",
               "Governments should financially support retired "
               "people, some believe, whereas others think "
               "individuals should save for their own retirement."),
              ("whether retirement should be funded mainly by "
               "governments or by individuals’ own saving",
               "whether governments should financially support "
               "retired people or individuals should save for their "
               "own retirement"),
              ("whether retirement should be funded mainly by "
               "governments or by individuals' own saving",
               "whether governments should financially support "
               "retired people or individuals should save for their "
               "own retirement"),
              ("I give individuals who can afford to save the main "
               "responsibility for maintaining their preferred "
               "standard of living in retirement.",
               "I believe individuals should save for their own "
               "retirement, because they know the standard of living "
               "they want and can plan for it during working life."),
              ("people with sufficient income during their working "
               "lives should rely primarily on their own savings to "
               "maintain the standard of living they want beyond "
               "that minimum.",
               "individuals should save for their own retirement "
               "during working life to maintain the standard of "
               "living they want.")],
    vi_pairs=[("tôi cho rằng những người có khả năng tiết kiệm nên "
               "chịu trách nhiệm chính trong việc duy trì mức sống "
               "mong muốn khi về hưu",
               "tôi cho rằng cá nhân nên tự tiết kiệm cho tuổi hưu "
               "của mình")])
tab1(2026, "de40", 1,
     en="Governments should financially support retired people, "
        "some believe, whereas others think individuals should save "
        "for their own retirement.",
     vi="Chính phủ nên hỗ trợ tài chính cho người nghỉ hưu, một số "
        "người tin, trong khi người khác nghĩ cá nhân nên tự tiết "
        "kiệm cho tuổi hưu.")
for sid in ("integrated", "view_a_stronger", "view_b_stronger"):
    set_position(2026, "de40", sid, rebuild=True)
phrase_replace(
    2026, "de153",
    en_pairs=[("I give parents the primary responsibility for "
               "ordinary school journeys because they know their "
               "children’s needs and daily arrangements.",
               "I believe parents should transport their children to "
               "school because they know their children’s needs and "
               "daily arrangements."),
              ("I give parents the primary responsibility for "
               "ordinary school journeys because they know their "
               "children's needs and daily arrangements.",
               "I believe parents should transport their children to "
               "school because they know their children's needs and "
               "daily arrangements.")],
    vi_pairs=[("tôi giao cha mẹ trách nhiệm chính đối với việc đi "
               "học thông thường vì họ hiểu nhu cầu và lịch sinh "
               "hoạt của con",
               "tôi cho rằng cha mẹ nên đưa con đến trường vì họ "
               "hiểu nhu cầu và lịch sinh hoạt của con")])
set_position(
    2026, "de153", "view_b_stronger",
    pos="Dù giao thông học đường công có thể bảo vệ cơ hội đến "
        "trường của gia đình khó khăn, tôi cho rằng cha mẹ nên đưa "
        "con đến trường vì họ hiểu nhu cầu và lịch sinh hoạt của "
        "con.",
    label="Quan điểm B mạnh hơn: cha mẹ đưa con đến trường",
    rebuild=True)

# =====================================================================
# TAB2 exact + corpus
# =====================================================================
_v = PROMPTS[(2025, "de10")]["tab2_vocabulary"][8]
for _k, _val in [
        ("vi", "môn tự chọn bắt buộc (chọn trong danh sách, phải "
               "học đủ số môn)"),
        ("near_synonym", "required electives"),
        ("near_synonym_conditions",
         "Compulsory electives là thuật ngữ đúng: sinh viên bắt buộc "
         "học một số môn nhưng tự chọn môn nào trong danh sách; "
         "required courses là môn bắt buộc cụ thể, không có lựa "
         "chọn.")]:
    if _v[_k] != _val:
        _v[_k] = _val
        bump("vocab_exact")
vocab(2025, "de10", 8,
      en="Students must choose two compulsory electives from the "
         "approved list.",
      vi="Sinh viên phải chọn hai môn tự chọn bắt buộc từ danh sách "
         "được phê duyệt.")
vocab(2026, "de13", 5,
      en="Socialising online can leave a record of private "
         "conversations.",
      vi="Giao tiếp xã hội trực tuyến có thể để lại dấu vết của "
         "cuộc trò chuyện riêng tư.",
      near_synonym="social interaction",
      near_synonym_conditions="Social interaction rộng hơn, gồm cả "
                              "gặp trực tiếp; socialising nhấn hoạt "
                              "động giao lưu. Không thay bằng public "
                              "services.")
vocab(2026, "de62", 2,
      en="Free education at all levels can widen opportunity for "
         "children from low-income families.",
      vi="Giáo dục miễn phí ở mọi cấp có thể mở rộng cơ hội cho "
         "trẻ em từ gia đình thu nhập thấp.")
# de107 vocab drift: rent stabilisation -> subsidised housing term
_v = PROMPTS[(2025, "de107")]["tab2_vocabulary"][7]
for _k, _val in [
        ("term", "youth employment programmes"),
        ("ipa_br", "/juːθ ɪmˈplɔɪmənt ˈprəʊɡræmz/"),
        ("vi", "chương trình việc làm cho thanh niên"),
        ("near_synonym", "youth job schemes"),
        ("near_synonym_conditions",
         "Youth job schemes nhấn chương trình tạo việc cụ thể; youth "
         "employment programmes rộng hơn, gồm đào tạo và hỗ trợ tìm "
         "việc.")]:
    if _v[_k] != _val:
        _v[_k] = _val
        bump("vocab_exact")
vocab(2025, "de107", 7,
      en="Youth employment programmes can help young people find "
         "stable work in large cities.",
      vi="Chương trình việc làm cho thanh niên có thể giúp người "
         "trẻ tìm việc ổn định ở thành phố lớn.")

# Near-duplicate examples (Jaccard >= 0.8 within prompt): distinct
# examples for both slots of each pair.
for year, de, idx, en, vi in [
    (2026, "de18", 3,
     "Pressure to conform can make a teenager join in teasing "
     "another pupil.",
     "Áp lực phải tuân theo số đông có thể khiến thiếu niên tham "
     "gia trêu chọc bạn khác."),
    (2026, "de18", 4,
     "Peer influence can also encourage a whole class to revise "
     "before an exam.",
     "Ảnh hưởng của bạn đồng trang lứa cũng có thể khuyến khích cả "
     "lớp ôn tập trước kỳ thi."),
    (2026, "de18", 10,
     "For many teenagers, the disadvantages of peer pressure "
     "outweigh the advantages.",
     "Đối với nhiều thiếu niên, bất lợi của áp lực đồng trang lứa "
     "vượt lợi ích."),
    (2025, "de53", 0,
     "Economic growth can raise tax receipts for public services.",
     "Tăng trưởng kinh tế có thể tăng nguồn thu thuế cho dịch vụ "
     "công."),
    (2025, "de53", 3,
     "Public revenue funds schools, hospitals and roads.",
     "Doanh thu công tài trợ trường học, bệnh viện và đường sá."),
    (2025, "de37", 0,
     "Young offenders need supervision that keeps them in "
     "education.",
     "Người phạm tội trẻ tuổi cần sự giám sát giữ các em trong giáo "
     "dục."),
    (2025, "de37", 11,
     "Developmental needs change as children grow older.",
     "Nhu cầu phát triển thay đổi khi trẻ lớn lên."),
    (2025, "de71", 10,
     "Urban planning can place homes near stations and schools.",
     "Quy hoạch đô thị có thể đặt nhà ở gần ga và trường học."),
    (2025, "de71", 11,
     "Car dependence grows when buses are infrequent and shops are "
     "far away.",
     "Sự phụ thuộc vào ô tô tăng khi xe buýt thưa và cửa hàng ở xa."),
    (2026, "de120", 5,
     "Upfront fees must be paid before the course begins.",
     "Học phí trả trước phải đóng trước khi khóa học bắt đầu."),
    (2026, "de120", 6,
     "High prices can deter capable applicants from applying.",
     "Giá cao có thể khiến ứng viên có năng lực ngại nộp hồ sơ."),
    (2026, "de38", 2,
     "Portable games can be played on a train journey.",
     "Trò chơi cầm tay có thể chơi trên chuyến tàu."),
    (2026, "de38", 11,
     "A hobby is not inherently damaging merely because it is "
     "popular.",
     "Một sở thích không tự thân gây hại chỉ vì nó phổ biến."),
]:
    vocab(year, de, idx, en=en, vi=vi)

# Duplicate example_vi pair de72/de57
vocab(2025, "de72", 2,
      en="Young people admire sports stars for their skill and "
         "discipline.",
      vi="Người trẻ ngưỡng mộ ngôi sao thể thao vì kỹ năng và kỷ "
         "luật của họ.")
vocab(2026, "de57", 1,
      en="Children look up to athletes who train hard and behave "
         "well.",
      vi="Trẻ em noi gương vận động viên luyện tập chăm chỉ và cư xử "
         "tốt.")

# Identical gloss / near-synonym slot recycling (hand-reviewed):
# differentiate glosses, examples and conditions.
for year, de, idx, gloss, en, vi in [
    (2025, "de12", 0, "đẩy doanh số tăng mạnh",
     "A striking advert can boost sales within a week.",
     "Quảng cáo ấn tượng có thể đẩy doanh số tăng mạnh trong một "
     "tuần."),
    (2025, "de12", 1, "tăng doanh số (trung tính)",
     "Campaigns increase sales of non-essential goods over time.",
     "Chiến dịch tăng doanh số hàng không thiết yếu theo thời gian."),
    (2026, "de139", 0, "áp lực của cha mẹ",
     "Parental pressure can make a child fear disappointing the "
     "family.",
     "Áp lực của cha mẹ có thể khiến trẻ sợ làm gia đình thất vọng."),
    (2026, "de139", 1, "áp lực đến từ cha mẹ",
     "Pressure from parents to choose medicine can override a "
     "teenager's own interests.",
     "Áp lực đến từ cha mẹ buộc chọn ngành y có thể lấn át sở thích "
     "của thiếu niên."),
    (2026, "de140", 0, "tham vọng của riêng mỗi người",
     "Personal ambitions may point one student towards art and "
     "another towards engineering.",
     "Tham vọng của riêng mỗi người có thể hướng một học sinh tới "
     "nghệ thuật và người khác tới kỹ thuật."),
    (2026, "de140", 1, "tham vọng cá nhân",
     "Individual ambitions differ in strength and direction.",
     "Tham vọng cá nhân khác nhau về mức độ và hướng đi."),
]:
    _v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    if _v["vi"] != gloss:
        _v["vi"] = gloss
        bump("vocab_gloss")
    vocab(year, de, idx, en=en, vi=vi)

# Duplicate near_synonym within a prompt: distinct near synonyms.
for year, de, idx, near, cond in [
    (2025, "de53", 1, "eliminate poverty",
     "Eliminate poverty là chấm dứt hẳn; end poverty cùng mức tuyệt "
     "đối của đề."),
    (2025, "de53", 2, "reduce poverty",
     "Reduce poverty chỉ giảm mức nghèo, yếu hơn end/eliminate."),
    (2026, "de13", 0, "personal details",
     "Personal details cụ thể hơn personal information nói chung."),
    (2026, "de13", 8, "confidential data",
     "Confidential data nhấn tính bí mật; sensitive data nhấn mức "
     "nhạy cảm của nội dung."),
    (2026, "de18", 1, "pressure from friends",
     "Pressure from friends hẹp hơn peer pressure vì bạn đồng trang "
     "lứa không nhất thiết là bạn thân."),
    (2026, "de18", 4, "influence of peers",
     "Influence of peers trung tính, có thể tích cực; peer pressure "
     "thường tiêu cực."),
    (2026, "de47", 1, "digital distraction",
     "Digital distraction là sự xao nhãng do thiết bị số, không đo "
     "thời lượng như screen time."),
    (2026, "de47", 6, "night-time device use",
     "Night-time device use nhấn thời điểm ban đêm; screen time là "
     "tổng thời lượng nhìn màn hình."),
    (2026, "de49", 5, "informed agreement",
     "Informed agreement nhấn đồng ý sau khi hiểu rủi ro; permission "
     "chỉ là cho phép nói chung."),
    (2026, "de49", 6, "official authorisation",
     "Official authorisation là cấp phép chính thức; licensing là hệ "
     "thống cấp phép."),
    (2026, "de50", 2, "major accident",
     "Major accident nhấn quy mô vụ tai nạn; severe accident nhấn "
     "mức độ nghiêm trọng."),
    (2026, "de50", 4, "lasting disability",
     "Lasting disability kéo dài lâu nhưng chưa chắc vĩnh viễn như "
     "permanent disability."),
    (2026, "de57", 0, "exemplar",
     "Exemplar là tấm gương mẫu mực; role model là người được noi "
     "theo, có thể tốt hoặc xấu."),
    (2026, "de57", 3, "public figure",
     "Public figure rộng hơn media figure vì gồm cả chính trị gia, "
     "vận động viên."),
    (2026, "de137", 0, "big retail groups",
     "Big retail groups nhấn tập đoàn; large chains nhấn chuỗi cửa "
     "hàng."),
    (2026, "de137", 1, "store chains",
     "Store chains là chuỗi cửa hàng nói chung; chains of stores "
     "cùng nghĩa nhưng ít cố định hơn."),
    (2026, "de138", 6, "essential learning",
     "Essential learning là phần học thiết yếu; core learning là "
     "nội dung cốt lõi của chương trình."),
    (2026, "de138", 11, "academic focus areas",
     "Academic focus areas là lĩnh vực trọng tâm; academic "
     "priorities là thứ tự ưu tiên học thuật."),
]:
    _v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    # only rename when the near synonym is not the term itself
    if _v["near_synonym"] != near and near.lower() != \
            _v["term"].lower():
        _v["near_synonym"] = near
        _v["near_synonym_conditions"] = cond
        bump("vocab_near")

# POS label variants -> canonical labels (43 -> canonical set).
POS_MAP = {
    "noun [plural]": "noun [pl.]",
    "noun [pl]": "noun [pl.]",
    "noun (plural)": "noun [pl.]",
    "noun phrase [plural]": "noun phrase [pl.]",
    "noun phrase (plural)": "noun phrase [pl.]",
    "noun [U/C]": "noun [C/U]",
    "noun phrase [U]": "noun phrase",
    "noun phrase [C]": "noun phrase",
    "noun phrase [C/U]": "noun phrase",
    "noun [plural/U]": "noun [pl.]",
    "noun [singular/plural]": "noun [C]",
    "noun [C] (plural curricula)": "noun [C]",
    "noun [C] (số ít và số nhiều giống nhau)": "noun [C]",
    "noun/adjective": "noun",
    "adjective/noun": "adjective",
    "noun/verb": "noun",
    "verb/noun": "verb",
    "adjective/adverb": "adjective",
    "adverb/adjective": "adverb",
    "adverb + adjective": "adverb phrase",
    "adjective/verb": "adjective",
    "noun [C] / verb": "noun [C]",
    "adverbial": "adverbial phrase",
    "verb (passive)": "verb phrase",
    "verb (past participle)": "verb phrase",
    "phrase": "noun phrase",
}
for p in ACAD["prompts"]:
    for v in p["tab2_vocabulary"]:
        if v["pos"] in POS_MAP:
            v["pos"] = POS_MAP[v["pos"]]
            bump("pos_normalised")

# First-person thesis examples -> short vocab examples containing
# the term. Extract the clause that contains the term; strip the
# first-person thesis frame. Manual overrides where extraction
# would be ungrammatical.
FP_OVERRIDES = {
    (2025, "de24", 8): ("Cosmetic surgery can be a largely negative "
                        "trend when it normalises repeated operations.",
                        "Phẫu thuật thẩm mỹ có thể là xu hướng phần "
                        "lớn tiêu cực khi nó bình thường hóa việc mổ "
                        "lặp lại."),
    (2025, "de113", 7): ("Many people largely disagree that "
                         "prevention should replace treatment.",
                         "Nhiều người phần lớn không đồng ý rằng "
                         "phòng ngừa nên thay thế điều trị."),
    (2026, "de49", 3): ("Many people largely disagree with a blanket "
                        "ban on extreme sports.",
                        "Nhiều người phần lớn không đồng ý với lệnh "
                        "cấm toàn diện đối với thể thao mạo hiểm."),
    (2026, "de102", 2): ("A blanket ban would punish responsible "
                         "users as well as offenders.",
                         "Lệnh cấm toàn diện sẽ phạt cả người dùng có "
                         "trách nhiệm lẫn người vi phạm."),
    (2026, "de8", 10): ("Job satisfaction can carry greater weight "
                        "than pay for some workers.",
                        "Sự hài lòng trong công việc có thể có trọng "
                        "lượng lớn hơn lương đối với một số người lao "
                        "động."),
    (2026, "de17", 2): ("Good relations between countries are more "
                        "important than ever in a connected world.",
                        "Quan hệ tốt giữa các nước quan trọng hơn bao "
                        "giờ hết trong thế giới kết nối."),
    (2026, "de140", 8): ("Learners may follow a prescribed path or "
                         "choose their own subjects.",
                         "Người học có thể đi theo con đường định sẵn "
                         "hoặc chọn môn của mình."),
    (2026, "de140", 10): ("Education can develop public judgement "
                          "through discussion of shared problems.",
                          "Giáo dục có thể phát triển phán đoán công "
                          "qua thảo luận vấn đề chung."),
    (2026, "de18", 8): ("Supportive friendships can encourage good "
                        "habits without pressure.",
                        "Tình bạn hỗ trợ lẫn nhau có thể khuyến khích "
                        "thói quen tốt mà không gây áp lực."),
    (2026, "de18", 11): ("Refusing a friend's invitation can feel "
                         "socially costly to a teenager.",
                         "Từ chối lời mời của bạn có thể khiến thiếu "
                         "niên thấy tốn kém về mặt xã hội."),
}

FP_OVERRIDES.update({
    (2026, "de2", 3): ("Art can support learning in other subjects "
                       "such as history and design.",
                       "Nghệ thuật có thể hỗ trợ việc học các môn "
                       "học khác như lịch sử và thiết kế."),
    (2026, "de4", 3): ("Doctors work in regulated professions where "
                       "formal qualifications are essential.",
                       "Bác sĩ làm việc trong nghề được quản lý chặt "
                       "chẽ, nơi bằng cấp chính thức là thiết yếu."),
    (2026, "de4", 10): ("A driving licence is a prerequisite for "
                        "this delivery job.",
                        "Bằng lái xe là điều kiện tiên quyết cho công "
                        "việc giao hàng này."),
    (2026, "de5", 3): ("Pollution and disease can cross national "
                       "borders without permission.",
                       "Ô nhiễm và dịch bệnh có thể vượt qua biên "
                       "giới quốc gia mà không cần phép."),
    (2026, "de5", 11): ("Treating underlying causes is harder than "
                        "relieving symptoms.",
                        "Xử lý nguyên nhân nền tảng khó hơn giảm "
                        "triệu chứng."),
    (2026, "de6", 4): ("Public budgets must cover hospitals, schools "
                       "and housing.",
                       "Ngân sách công phải trang trải bệnh viện, "
                       "trường học và nhà ở."),
    (2026, "de6", 6): ("Homelessness rises when rents increase "
                       "faster than wages.",
                       "Tình trạng vô gia cư tăng khi giá thuê tăng "
                       "nhanh hơn lương."),
    (2026, "de7", 3): ("People buy different products at different "
                       "life stages.",
                       "Mọi người mua sản phẩm khác nhau ở các giai "
                       "đoạn cuộc đời khác nhau."),
    (2026, "de7", 4): ("Household circumstances affect how much a "
                       "family can spend on food.",
                       "Hoàn cảnh hộ gia đình ảnh hưởng số tiền gia "
                       "đình có thể chi cho thực phẩm."),
    (2026, "de8", 8): ("Workers with dependants may value job "
                       "security over promotion.",
                       "Người lao động có người phụ thuộc có thể coi "
                       "trọng an ninh việc làm hơn thăng tiến."),
    (2026, "de10", 7): ("Sustained learning requires regular "
                        "practice over months.",
                        "Học tập bền bỉ đòi hỏi luyện tập đều đặn "
                        "trong nhiều tháng."),
    (2026, "de10", 10): ("Families pass on values and routines "
                         "through daily life together.",
                         "Gia đình truyền lại giá trị và nếp sinh "
                         "hoạt qua đời sống hằng ngày cùng nhau."),
    (2026, "de11", 5): ("Regular feedback helps pupils correct "
                        "mistakes early.",
                        "Phản hồi thường xuyên giúp học sinh sửa lỗi "
                        "sớm."),
    (2026, "de11", 7): ("Conventional attendance gives children "
                        "daily contact with teachers and friends.",
                        "Việc đến trường truyền thống cho trẻ tiếp xúc "
                        "hằng ngày với giáo viên và bạn bè."),
    (2026, "de12", 5): ("Essential services include clean water, "
                        "healthcare and education.",
                        "Dịch vụ thiết yếu gồm nước sạch, y tế và giáo "
                        "dục."),
    (2026, "de12", 7): ("Scientific innovation often begins with a "
                        "question nobody can yet answer.",
                        "Đổi mới khoa học thường bắt đầu bằng câu hỏi "
                        "chưa ai trả lời được."),
    (2026, "de12", 9): ("Reusable research methods can serve many "
                        "different missions.",
                        "Phương pháp nghiên cứu tái sử dụng được có "
                        "thể phục vụ nhiều sứ mệnh khác nhau."),
    (2026, "de12", 10): ("Poverty reduction requires jobs as well "
                         "as welfare payments.",
                         "Giảm nghèo đòi hỏi việc làm cũng như trợ "
                         "cấp phúc lợi."),
    (2026, "de13", 3): ("Privacy safeguards limit who can see "
                        "personal data.",
                        "Biện pháp bảo vệ quyền riêng tư giới hạn ai "
                        "có thể xem dữ liệu cá nhân."),
    (2026, "de13", 10): ("The convenience of online banking saves "
                         "a trip to a branch.",
                         "Sự tiện lợi của ngân hàng trực tuyến tiết "
                         "kiệm chuyến đi đến chi nhánh."),
    (2026, "de14", 3): ("Written records preserve laws, letters and "
                        "accounts from the past.",
                        "Tư liệu viết lưu giữ luật lệ, thư từ và ghi "
                        "chép từ quá khứ."),
    (2026, "de14", 8): ("Footage shows how people dressed and moved "
                        "in earlier decades.",
                        "Cảnh quay cho thấy cách mọi người ăn mặc và "
                        "di chuyển trong những thập kỷ trước."),
    (2026, "de15", 6): ("Car emissions pollute the air in crowded "
                        "cities.",
                        "Khí thải ô tô gây ô nhiễm không khí ở thành "
                        "phố đông đúc."),
    (2026, "de15", 9): ("Practical alternatives to flying include "
                        "trains for shorter journeys.",
                        "Phương án thay thế khả thi cho máy bay gồm "
                        "tàu hỏa cho chuyến ngắn hơn."),
    (2026, "de15", 10): ("Daily journeys to work produce much of a "
                         "city's traffic.",
                         "Chuyến đi làm hằng ngày tạo phần lớn giao "
                         "thông của thành phố."),
    (2026, "de16", 2): ("Reading and play develop children's mental "
                        "abilities.",
                        "Đọc sách và vui chơi phát triển khả năng trí "
                        "tuệ của trẻ."),
    (2026, "de16", 3): ("Excessive screen time can displace sleep "
                        "and exercise.",
                        "Thời gian màn hình quá mức có thể chiếm chỗ "
                        "giấc ngủ và vận động."),
    (2026, "de17", 3): ("Cross-border threats include pandemics and "
                        "climate change.",
                        "Mối đe dọa xuyên biên giới gồm đại dịch và "
                        "biến đổi khí hậu."),
    (2026, "de17", 5): ("Diplomacy can prevent a dispute from "
                        "becoming a conflict.",
                        "Ngoại giao có thể ngăn tranh chấp trở thành "
                        "xung đột."),
    (2026, "de17", 7): ("The spread of production across countries "
                        "links their economies.",
                        "Sự lan rộng của sản xuất qua các nước liên "
                        "kết nền kinh tế của họ."),
    (2026, "de17", 11): ("Governments may face simultaneous "
                         "problems such as drought and inflation.",
                         "Chính phủ có thể đối mặt vấn đề đồng thời "
                         "như hạn hán và lạm phát."),
    (2026, "de19", 8): ("Dominant languages can push smaller "
                        "languages out of schools.",
                        "Ngôn ngữ chiếm ưu thế có thể đẩy ngôn ngữ nhỏ "
                        "hơn ra khỏi trường học."),
    (2026, "de122", 0): ("Space tourism currently serves only a few "
                         "wealthy passengers.",
                         "Du lịch vũ trụ hiện chỉ phục vụ vài hành "
                         "khách giàu có."),
    (2026, "de122", 10): ("Shared facilities lower the cost of "
                          "each space mission.",
                          "Cơ sở dùng chung giảm chi phí mỗi sứ mệnh "
                          "không gian."),
    (2026, "de127", 1): ("Course fees deter some students from "
                         "applying to university.",
                         "Học phí khóa học khiến một số sinh viên ngại "
                         "nộp hồ sơ đại học."),
    (2026, "de127", 8): ("Need-based assistance targets students "
                         "who cannot pay fees.",
                         "Hỗ trợ theo nhu cầu nhắm tới sinh viên không "
                         "thể đóng học phí."),
    (2026, "de128", 11): ("Better lighting can reduce overall "
                          "crime in a neighbourhood.",
                          "Ánh sáng tốt hơn có thể giảm tội phạm nói "
                          "chung trong khu dân cư."),
    (2026, "de129", 1): ("Local identity fades when every high "
                         "street looks the same.",
                         "Bản sắc địa phương mờ dần khi mọi phố chính "
                         "trông giống nhau."),
    (2026, "de129", 9): ("Online shops give consumers wider choice "
                         "than a single local store.",
                         "Cửa hàng trực tuyến cho người tiêu dùng lựa "
                         "chọn rộng hơn một cửa hàng địa phương duy "
                         "nhất."),
    (2026, "de131", 3): ("Vaccination prevents avoidable disease in "
                         "children.",
                         "Tiêm chủng ngăn bệnh có thể tránh được ở "
                         "trẻ em."),
    (2026, "de134", 0): ("Advertising influence is weaker when "
                         "buyers compare products independently.",
                         "Ảnh hưởng của quảng cáo yếu hơn khi người mua "
                         "so sánh sản phẩm độc lập."),
    (2026, "de135", 0): ("Online university courses let students "
                         "study from home.",
                         "Khóa học đại học trực tuyến cho sinh viên "
                         "học tại nhà."),
    (2026, "de136", 5): ("Misinformation spreads faster than "
                         "corrections on social media.",
                         "Thông tin sai lệch lan nhanh hơn đính chính "
                         "trên mạng xã hội."),
    (2026, "de136", 10): ("Perceptions of risk can rise after "
                          "repeated alarming headlines.",
                          "Nhận thức về rủi ro có thể tăng sau những "
                          "tiêu đề gây lo lắng lặp lại."),
    (2026, "de138", 3): ("Critical thinking helps students question "
                         "a news report's sources.",
                         "Tư duy phản biện giúp học sinh chất vấn "
                         "nguồn của bản tin."),
    (2026, "de138", 6): ("Core learning includes reading, writing "
                         "and mathematics.",
                         "Học tập cốt lõi gồm đọc, viết và toán."),
})

THESIS_FRAME = re.compile(
    r"^(although|while|it is true that|on balance,?|however,?|"
    r"nevertheless,?|more importantly,?)\b[^.;]*[.;]\s*", re.I)
I_CLAUSE = re.compile(
    r",?\s*(however,?\s*)?I\s+(largely|completely|firmly|strongly)?"
    r"\s*(agree|disagree|believe|consider|regard|argue|think|support|"
    r"oppose|find|reject|give|prioritise|would|judge)\b[^.;]*", re.I)


def vocab_example(term, example):
    """Short declarative example containing the term, or None."""
    if term.lower() not in example.lower():
        return None
    text = example.strip()
    # keep only sentences containing the term
    sents = re.split(r"(?<=[.;])\s+", text)
    keep = [s for s in sents if term.lower() in s.lower()]
    text = " ".join(keep) if keep else text
    # drop a leading concession clause if the term is after it
    m = re.match(r"^(although|while)\b[^,;]*,\s*(.*)$", text, re.I | re.S)
    if m and term.lower() in m.group(2).lower() \
            and not re.search(r"\bI\b", m.group(2)):
        text = m.group(2)
    # strip first-person thesis clause
    text2 = I_CLAUSE.sub("", text).strip(" ,;")
    if text2 and term.lower() in text2.lower() \
            and not re.search(r"\bI\b", text2):
        text = text2
    text = re.sub(r"^(however|nevertheless|on balance|more "
                  r"importantly),?\s+", "", text, flags=re.I)
    text = text.strip()
    if not text or re.search(r"\bI\b", text) \
            or term.lower() not in text.lower():
        return None
    text = text[0].upper() + text[1:]
    if not text.endswith("."):
        text += "."
    if len(text) > 170:
        return None
    return text


for p in ACAD["prompts"]:
    for idx, v in enumerate(p["tab2_vocabulary"]):
        if not re.search(r"\bI\b", v["example_en"]) and \
                "idea of" not in v["example_en"] and \
                (p["year"], p["id"], idx) not in FP_OVERRIDES:
            continue
        if (p["year"], p["id"], idx) in FP_OVERRIDES and \
                v["example_en"] == FP_OVERRIDES[
                    (p["year"], p["id"], idx)][0]:
            continue
        key = (p["year"], p["id"], idx)
        if key in FP_OVERRIDES:
            en, vi = FP_OVERRIDES[key]
            vocab(p["year"], p["id"], idx, en=en, vi=vi)
            bump("first_person_manual")
            continue
        en = vocab_example(v["term"], v["example_en"])
        if en is None:
            # generic but grammatical frame by POS
            term = v["term"]
            if v["pos"].startswith("verb"):
                en = f"People can {term} in everyday life." \
                    if not term.startswith(("be ", "have ")) else None
            if en is None:
                en = f"The idea of {term} matters in this debate."
            bump("first_person_generic")
        else:
            bump("first_person_extracted")
        # VI: keep the clause of the old translation that does not
        # carry the first-person thesis, else a neutral gloss line.
        vi_old = v["example_vi"]
        vi = re.sub(r"^[^.]*\btôi\b[^.]*\.\s*", "", vi_old,
                    flags=re.I).strip()
        if not vi or "tôi" in vi.lower() or len(vi) > 200:
            vi = f"Ví dụ dùng cụm “{v['term']}” ({v['vi']})."
        vocab(p["year"], p["id"], idx, en=en, vi=vi)


# Conditional-verdict analogues (de22/de33/de89/de134/de137) and
# de39 paraphrase must not be verbatim question.
tab1(2025, "de39", 0,
     en="Some experts argue that, to improve road safety, cyclists "
        "should have to pass a test before using public roads.",
     vi="Một số chuyên gia cho rằng, để cải thiện an toàn giao "
        "thông, người đi xe đạp nên phải vượt qua một bài kiểm tra "
        "trước khi sử dụng đường công cộng.")
phrase_replace(
    2025, "de39",
    en_pairs=[("Some people argue that, for road safety, cyclists "
               "should be required to pass a test before they are "
               "allowed to use public roads.",
               "Some experts argue that, to improve road safety, "
               "cyclists should have to pass a test before using "
               "public roads.")],
    vi_pairs=[("Một số người cho rằng, vì an toàn giao thông, "
               "người đi xe đạp nên phải vượt qua một bài kiểm tra "
               "trước khi được phép sử dụng đường công cộng.",
               "Một số chuyên gia cho rằng, để cải thiện an toàn "
               "giao thông, người đi xe đạp nên phải vượt qua một "
               "bài kiểm tra trước khi sử dụng đường công cộng.")])
for year, de, en_pairs, vi_pairs, stances in [
    (2026, "de22",
     [("I consider the trend mainly negative where weak community "
       "support leaves older relatives, parents and people with "
       "illnesses without regular help.",
       "I consider the trend mainly negative because weak community "
       "support leaves older relatives, parents and people with "
       "illnesses without regular help.")],
     [("tôi xem xu hướng này chủ yếu tiêu cực ở nơi hỗ trợ cộng "
       "đồng yếu khiến người lớn tuổi, cha mẹ và người bệnh thiếu "
       "trợ giúp thường xuyên",
       "tôi xem xu hướng này chủ yếu tiêu cực vì hỗ trợ cộng đồng "
       "yếu khiến người lớn tuổi, cha mẹ và người bệnh thiếu trợ "
       "giúp thường xuyên")],
     {"negative"}),
    (2026, "de33",
     [("I regard the difference in participation as mainly "
       "positive where children have a genuine choice.",
       "I regard the difference in participation as mainly "
       "positive because children can choose how seriously to "
       "take sport."),
      ("I consider the trend mainly negative where serious "
       "training creates adult-level pressure and leaves children "
       "little room to play recreationally.",
       "I consider the trend mainly negative because serious "
       "training creates adult-level pressure and leaves children "
       "little room to play recreationally."),
      ("I regard the trend as mainly negative where serious "
       "training crowds out other ways to play and children feel "
       "unable to step back.",
       "I regard the trend as mainly negative because serious "
       "training crowds out other ways to play and children feel "
       "unable to step back.")],
     [("tôi coi xu hướng này chủ yếu là tiêu cực ở nơi tập luyện "
       "nghiêm túc đặt lên trẻ áp lực ở mức thường dành cho người "
       "lớn và khiến các em ít còn cơ hội chơi thể thao để giải trí",
       "tôi coi xu hướng này chủ yếu là tiêu cực vì tập luyện "
       "nghiêm túc đặt lên trẻ áp lực ở mức thường dành cho người "
       "lớn và khiến các em ít còn cơ hội chơi thể thao để giải "
       "trí")],
     None),
    (2026, "de89",
     [("Competition can motivate improvement, but it is positive "
       "only when fair rules and cooperation prevent it from "
       "becoming harmful.",
       "Competition can motivate improvement, and I regard it as "
       "mainly positive because fair rules and cooperation usually "
       "keep it from becoming harmful."),
      ("I regard it as mainly positive where transparent rules "
       "help people learn from results and rewards leave room for "
       "cooperation.",
       "I regard it as mainly positive because transparent rules "
       "help people learn from results and rewards leave room for "
       "cooperation.")],
     [("Cạnh tranh có thể thúc đẩy sự tiến bộ, nhưng chỉ tích cực "
       "khi các quy tắc công bằng và sự hợp tác ngăn nó trở nên có "
       "hại.",
       "Cạnh tranh có thể thúc đẩy sự tiến bộ, và tôi xem nó chủ "
       "yếu tích cực vì các quy tắc công bằng và sự hợp tác thường "
       "ngăn nó trở nên có hại.")],
     {"default"}),
    (2026, "de134",
     [("I regard the decline in advertising influence as mainly "
       "positive, provided paid recommendations — which are also "
       "advertising — do not pass as independent advice.",
       "I regard the decline in advertising influence as mainly "
       "positive because buyers judge products more independently, "
       "despite paid recommendations sometimes passing as "
       "independent advice."),
      ("I regard that as mainly positive where it rewards actual "
       "performance, although undisclosed paid recommendations can "
       "undermine the same gain.",
       "I regard that as mainly positive because it rewards actual "
       "performance, although undisclosed paid recommendations can "
       "undermine the same gain.")],
     [],
     {"default"}),
    (2026, "de137",
     [("I regard the spread of the same shops and products as "
       "mainly positive where it improves access, reliability or "
       "prices.",
       "I regard the spread of the same shops and products as "
       "mainly positive because it improves access, reliability "
       "and prices.")],
     [],
     {"view_a_stronger"}),
]:
    phrase_replace(year, de, en_pairs=en_pairs, vi_pairs=vi_pairs,
                   stances=stances)
    for sid in (stances or SRC[year][de]["stances"]):
        set_position(year, de, sid, rebuild=True)
phrase_replace(
    2026, "de134",
    en_pairs=[("even though paid recommendations can still pass as "
               "independent advice",
               "despite paid recommendations sometimes passing as "
               "independent advice")],
    stances={"default"})
set_position(
    2026, "de89", "default",
    pos="Cạnh tranh có thể thúc đẩy sự tiến bộ, và tôi xem nó chủ "
        "yếu tích cực vì các quy tắc công bằng và sự hợp tác thường "
        "ngăn nó trở nên có hại.",
    label="Chủ yếu tích cực")
set_position(
    2026, "de22", "negative",
    pos="Dù hộ gia đình nhỏ đem lại sự độc lập và riêng tư, tôi xem "
        "xu hướng này chủ yếu tiêu cực vì hỗ trợ cộng đồng yếu khiến "
        "người lớn tuổi, cha mẹ và người bệnh thiếu trợ giúp thường "
        "xuyên.")
set_position(
    2026, "de33", "negative",
    pos="Dù tập luyện có tổ chức có thể giúp trẻ rèn kỷ luật, thể "
        "lực và thấy mình tiến bộ, tôi coi xu hướng này chủ yếu là "
        "tiêu cực vì tập luyện nghiêm túc đặt lên trẻ áp lực ở mức "
        "thường dành cho người lớn và khiến các em ít còn cơ hội chơi "
        "thể thao để giải trí.")
# de1 guided-negative academic conclusion: unconditional verdict
# (academic slot + tab4; handwriting sample is outside this scope)
_gn = PROMPTS[(2026, "de1")]["stances"].get("guided-negative")
if _gn:
    for _s in _gn["slots"]:
        if "mainly negative when it removes" in _s["en"]:
            _s["en"] = _s["en"].replace(
                "mainly negative when it removes",
                "mainly negative because it removes")
            bump("guided_negative_verdict")
    _gn["tab4_argument_chain"] = [
        c.replace("chủ yếu tiêu cực khi nó loại bỏ",
                  "chủ yếu tiêu cực vì nó loại bỏ")
        for c in _gn["tab4_argument_chain"]]


# Guard-driven cleanups: alt-route shrink/condition remnants,
# meta-paren frame regenerated by pipeline.
phrase_replace(
    2025, "de93",
    en_pairs=[("Redirecting part of a space budget could help fund "
               "urgent public services, although the benefit depends "
               "on the particular needs and projects involved.",
               "Spending that money on urgent public services "
               "instead would meet needs that space technology "
               "cannot meet."),
              ("redirecting part of", "spending"),
              ("part of its funding", "its funding"),
              ("additional mission", "space mission"),
              ("additional spending", "spending"),
              ("additional programmes", "programmes")],
    vi_pairs=[("chuyển một phần ngân sách không gian có thể giúp "
               "tài trợ dịch vụ công cấp bách",
               "chi số tiền đó cho dịch vụ công cấp bách thay vào "
               "đó sẽ đáp ứng nhu cầu mà công nghệ không gian không "
               "thể đáp ứng"),
              ("chuyển hướng dù chỉ một phần nhỏ ngân sách vũ trụ",
               "chi số tiền đó cho dịch vụ công"),
              ("một phần ngân sách", "ngân sách")],
    stances={"largely_agree", "completely_agree"})
phrase_replace(
    2025, "de39",
    en_pairs=[("A basic test could cover", "The test could cover"),
              ("a basic test could cover", "the test could cover"),
              ("Preparing for a simple test", "Preparing for the test"),
              ("preparing for a simple test", "preparing for the test"),
              ("a simple test", "the test"),
              ("a basic test", "the test"),
              ("basic test", "test"),
              ("simple test", "test")],
    vi_pairs=[("một bài kiểm tra cơ bản có thể bao gồm",
               "bài kiểm tra có thể bao gồm"),
              ("chuẩn bị cho bài kiểm tra đơn giản",
               "chuẩn bị cho bài kiểm tra"),
              ("bài kiểm tra cơ bản", "bài kiểm tra"),
              ("bài kiểm tra đơn giản", "bài kiểm tra")],
    stances={"completely_agree"})
_r66 = rec(2026, "de66", "view_b_stronger", "conclusion", None,
           "conclusion")
if "(" in _r66["structure"]:
    set_rec(2026, "de66", "view_b_stronger", "conclusion", None,
            "conclusion",
            structure="I find the case for studying history more "
                      "persuasive because [hiện trạng phản ánh lựa "
                      "chọn cũ]. Historical comparisons can also "
                      "inform decisions when [kiểm tra bằng chứng "
                      "về điều đã đổi].")
for _sid in ("largely_agree", "completely_agree"):
    set_position(2025, "de93", _sid, rebuild=True)
set_position(2025, "de39", "completely_agree", rebuild=True)


replace_matching(
    2026, "de134",
    "Repeated promotions are easier to tune out, and independent "
    "product comparisons give buyers other ways to check a claim. "
    "I regard the decline in advertising influence as mainly "
    "positive because buyers judge products more independently, "
    "despite paid recommendations sometimes passing as independent "
    "advice.",
    en="I regard the decline in advertising influence as mainly "
       "positive because repeated promotions are easier to tune "
       "out and independent product comparisons give buyers other "
       "ways to check a claim, despite paid recommendations "
       "sometimes passing as independent advice.",
    vi="Tôi xem sự suy giảm ảnh hưởng của quảng cáo là chủ yếu tích "
       "cực vì quảng cáo lặp đi lặp lại dễ bị lướt qua và các so "
       "sánh sản phẩm độc lập cho người mua cách khác để kiểm tra "
       "một tuyên bố, dù lời giới thiệu có trả tiền đôi khi vẫn bị "
       "hiểu nhầm là lời khuyên độc lập.",
    words=["mainly positive because", "independent product "
            "comparisons"],
    structure="I regard the decline in advertising influence as "
              "mainly positive because [quảng cáo lặp dễ lướt qua] "
              "and [so sánh độc lập], despite [lời giới thiệu có "
              "trả tiền].",
    stances={"default"})
set_position(2026, "de134", "default", rebuild=True)


tab1(2026, "de92", 0,
     en="Greater use of computers and mobile phones for "
        "communication has harmed young people's reading and "
        "writing skills.",
     vi="Việc dùng máy tính và điện thoại di động nhiều hơn để giao "
        "tiếp đã làm hại kỹ năng đọc, viết của người trẻ.",
     note="Giữ has harmed là nhận định của đề; không hạ thành is "
          "said to have harmed.")
replace_matching(
    2026, "de92",
    "The increasing use of computers and mobile phones for "
    "communication has negatively affected young people's reading "
    "and writing skills.",
    en="Greater use of computers and mobile phones for "
       "communication has harmed young people's reading and "
       "writing skills.",
    vi="Việc dùng máy tính và điện thoại di động nhiều hơn để giao "
       "tiếp đã làm hại kỹ năng đọc, viết của người trẻ.",
    words=["has harmed", "reading and writing skills"],
    structure="Greater use of [máy tính và điện thoại] for "
              "communication has harmed [kỹ năng đọc, viết của "
              "người trẻ].")
for _sid in SRC[2026]["de92"]["stances"]:
    set_position(2026, "de92", _sid, rebuild=True)

# =====================================================================
# Sync academic slots/tab3 for touched representative records;
# position/label; tab4 pairs + rebuilt chains
# =====================================================================
def rep_route(year, de, stance, section):
    routes = SRC[year][de]["stances"][stance][section]
    return "primary" if "primary" in routes else next(iter(routes))


synced = set()
sync_mismatch = []
for year, de, stance, section, route, slot in touched:
    acad_stance = PROMPTS[(year, de)]["stances"].get(stance)
    if not acad_stance:
        continue
    acad_slot = next((s for s in acad_stance["slots"]
                      if s["slot"] == slot), None)
    if not acad_slot:
        continue
    if section in ("body1", "body2") and \
            acad_slot.get("route") not in (route, rep_route(
                year, de, stance, section)):
        continue
    if section in ("body1", "body2") and \
            route != acad_slot.get("route") and \
            route != rep_route(year, de, stance, section):
        continue
    key = (year, de, stance, slot)
    if key in synced:
        continue
    synced.add(key)
    src_r = rec(year, de, stance, section, route, slot)
    if acad_slot["en"] != src_r["en"]:
        sync_mismatch.append((year, de, stance, slot))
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
counts["sync_en_changed"] = len(sync_mismatch)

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

# Rebuild tab4 chains from full slot sentences for rewritten
# stances (no fragments, no stale criterion, endpoints complete).
rebuilt = 0
for year, de, stance_id in sorted(rebuild_tab4):
    stance = PROMPTS[(year, de)]["stances"].get(stance_id)
    if not stance:
        continue
    slots = stance["slots"]
    by_section = collections.defaultdict(list)
    for s in slots:
        by_section[s["section"]].append(s)
    intro = by_section.get("intro", [])
    concl = by_section.get("conclusion", [])
    chains = []
    if intro:
        chains.append("Mở bài: " + " → ".join(
            s["vi"].rstrip(".") for s in intro) + ".")
    for i, section in enumerate(("body1", "body2"), 1):
        body = by_section.get(section, [])
        if body:
            chains.append(f"Thân bài {i}: " + " → ".join(
                s["vi"].rstrip(".") for s in body) + ".")
    if concl:
        chains.append("Kết bài: " + " → ".join(
            s["vi"].rstrip(".") for s in concl) + ".")
    if chains and stance["tab4_argument_chain"] != chains:
        stance["tab4_argument_chain"] = chains
        rebuilt += 1
counts["tab4_rebuilt"] = rebuilt
counts["missing_exact"] = len(missing)
for m in missing:
    print("MISSING", m)

(ROOT / "2025.json").write_text(
    json.dumps(SRC[2025], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "2026.json").write_text(
    json.dumps(SRC[2026], ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8")
(ROOT / "academic-v2.json").write_text(
    json.dumps(ACAD, ensure_ascii=False, indent=1) + "\n",
    encoding="utf-8")
print(json.dumps(dict(counts), ensure_ascii=False, indent=1))
