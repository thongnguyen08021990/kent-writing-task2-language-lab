#!/usr/bin/env python3
"""Round-11 (audit round 6) BLOCKING data fixes.

Scope: 2025/2026 source + academic-v2 (slots/tab2/tab3/tab4/position/
label/route_labels) + check.js guards are separate. No language-lab.js,
no docs, no commit. Idempotent: exact-match edits are no-ops once
applied; corpus rules (double-Chinh renumber, cue-strip, meta-paren
strip, duplicate-example guard data) find nothing on re-run.

Run: python3 fix/round11_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py && node fix/round8_js_academic.mjs \
  && node check.js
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

counts = collections.Counter()
touched = []          # (year,de,stance,section,route,slot)
tab4_pairs = {}
positions = {}
labels = {}
chain_edits = {}      # (year,de,stance,idx)->text
chain_pairs = {}      # (year,de,stance)->[(old,new)]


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
    if en is not None and r["en"] == en and vi is not None and r["vi"] == vi:
        # already applied (idempotent re-run); still allow structure sync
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
        if m and m.group(1).lower() not in r["en"].lower() and r["words"]:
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


def set_position(year, de, stance, pos=None, label=None):
    if pos is not None:
        positions[(year, de, stance)] = pos
    if label is not None:
        labels[(year, de, stance)] = label


def route_label(year, de, stance, section, route, label):
    rl = SRC[year][de]["stances"][stance].setdefault("route_labels", {})
    sec = rl.setdefault(section, {})
    if sec.get(route) != label:
        sec[route] = label
        bump("route_labels")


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
# STANCE exact + analogues
# =====================================================================
# --- 2025 de17 completely_disagree: should != required; voluntary ---
S = {"completely_disagree"}
set_position(2025, "de17", "completely_disagree",
             pos="Tôi hoàn toàn không đồng ý rằng doanh nghiệp nên cung "
                 "cấp cơ sở thể thao và sinh hoạt cộng đồng: kể cả "
                 "cung cấp tự nguyện cũng khiến tiện ích công cộng phụ "
                 "thuộc vào ưu tiên thương mại và khả năng chi trả "
                 "không đều, trong khi tổ chức các cơ sở này là trách "
                 "nhiệm của chính quyền.")
replace_matching(
    2025, "de17",
    "I completely disagree with treating the provision of community "
    "sports and social facilities as a business responsibility: this "
    "is a government role, and such expenditure can divert resources "
    "from core operations.",
    en="I completely disagree that companies should provide sports "
       "and social facilities for local communities: even voluntary "
       "provision makes a public amenity depend on commercial "
       "priorities and uneven capacity to pay, whereas organising "
       "such facilities is a government responsibility.",
    vi="Tôi hoàn toàn không đồng ý rằng doanh nghiệp nên cung cấp cơ "
       "sở thể thao và sinh hoạt cộng đồng cho cộng đồng địa phương: "
       "kể cả cung cấp tự nguyện cũng khiến tiện ích công cộng phụ "
       "thuộc vào ưu tiên thương mại và khả năng chi trả không đều, "
       "trong khi tổ chức các cơ sở này là trách nhiệm của chính "
       "quyền.",
    words=["even voluntary provision", "commercial priorities"],
    structure="I completely disagree that [chủ thể] should provide "
              "[cơ sở] for [cộng đồng]: even voluntary provision "
              "makes [tiện ích] depend on [ưu tiên thương mại], "
              "whereas [trách nhiệm chính quyền].",
    stances=S)
replace_matching(
    2025, "de17",
    "Companies should not be required to organise public sports and "
    "social facilities, because deciding where shared amenities are "
    "needed requires public oversight.",
    en="Companies should not provide public sports and social "
       "facilities, even voluntarily, because deciding where shared "
       "amenities are needed requires public oversight rather than a "
       "sponsor's priorities.",
    vi="Doanh nghiệp không nên cung cấp cơ sở thể thao và sinh hoạt "
       "công cộng, kể cả tự nguyện, vì việc quyết định nơi cần tiện "
       "ích dùng chung đòi hỏi sự giám sát công cộng chứ không phải "
       "ưu tiên của nhà tài trợ.",
    words=["even voluntarily", "public oversight"],
    stances=S)
for route in ("g7_n24_de17_completely_disagree_body2_primary_bridge",
              "g7_n24_de17_completely_disagree_body2_distinct_development"):
    set_rec(2025, "de17", "completely_disagree", "body2", route, "b2s1",
            en="Voluntary provision by companies is also an unreliable "
               "basis for a public service, because a sponsor can "
               "reduce or withdraw support when its own priorities "
               "change.",
            vi="Cung cấp tự nguyện bởi doanh nghiệp cũng là nền tảng "
               "không đáng tin cho một dịch vụ công, vì nhà tài trợ có "
               "thể giảm hoặc rút hỗ trợ khi ưu tiên của chính họ thay "
               "đổi.",
            words=["Voluntary provision", "withdraw support"])
    set_rec(2025, "de17", "completely_disagree", "body2", route, "b2s2",
            en="A facility that depends on one firm's goodwill may "
               "therefore lose staff, maintenance or opening hours at "
               "exactly the moment residents have come to rely on it.",
            vi="Một cơ sở phụ thuộc vào thiện chí của một doanh nghiệp "
               "vì vậy có thể mất nhân viên, bảo dưỡng hoặc giờ mở "
               "cửa đúng lúc cư dân đã quen dựa vào nó.",
            words=["one firm's goodwill", "come to rely on it"])
route = "g7_n24_de17_completely_disagree_body2_primary_bridge"
set_rec(2025, "de17", "completely_disagree", "body2", route, "b2s3",
        en="Expecting companies to provide these facilities also ties "
           "access to where profitable firms happen to be based, not "
           "to where residents need them most.",
        vi="Kỳ vọng doanh nghiệp cung cấp các cơ sở này còn gắn khả "
           "năng tiếp cận với nơi doanh nghiệp có lãi tình cờ đặt trụ "
           "sở, chứ không phải nơi cư dân cần chúng nhất.",
        words=["ties access to", "need them most"])
set_rec(2025, "de17", "completely_disagree", "body2", route, "b2s4",
        en="Neighbourhoods with few large employers would then receive "
           "less, even if their need for sports and social space were "
           "greater.",
        vi="Các khu dân cư có ít nhà tuyển dụng lớn khi đó sẽ nhận "
           "được ít hơn, ngay cả khi nhu cầu không gian thể thao và "
           "sinh hoạt của họ lớn hơn.",
        words=["few large employers", "receive less"])
set_rec(2025, "de17", "completely_disagree", "body2", route, "b2s5",
        en="For example, a wealthy business district might gain a "
           "sponsored sports hall while a poorer residential area with "
           "no major employer receives nothing.",
        vi="Ví dụ, một khu kinh doanh giàu có có thể có thêm nhà thi "
           "đấu được tài trợ trong khi một khu dân cư nghèo hơn, không "
           "có nhà tuyển dụng lớn, chẳng nhận được gì.",
        words=["sponsored sports hall", "receives nothing"])
route_label(2025, "de17", "completely_disagree", "body2", route,
            "Hướng 1 — hỗ trợ tự nguyện có thể bị rút khi ưu tiên của "
            "nhà tài trợ thay đổi, và khả năng tiếp cận gắn với nơi "
            "doanh nghiệp có lãi đặt trụ sở")
phrase_replace(2025, "de17",
               en_pairs=[("A continuing obligation could force",
                          "A continuing pledge could force")],
               vi_pairs=[("Một nghĩa vụ kéo dài có thể buộc",
                          "Một cam kết tự nguyện kéo dài có thể buộc")],
               stances=S)
replace_matching(
    2025, "de17",
    "I oppose treating community facilities as a business "
    "responsibility because governments should organise public "
    "amenities and companies need to protect resources for core "
    "operations.",
    en="I completely disagree that companies should provide "
       "community sports and social facilities: even voluntary "
       "provision leaves access dependent on commercial priorities "
       "and withdrawable support, so governments should organise "
       "public amenities according to need.",
    vi="Tôi hoàn toàn không đồng ý rằng doanh nghiệp nên cung cấp cơ "
       "sở thể thao và sinh hoạt cộng đồng: kể cả cung cấp tự nguyện "
       "cũng khiến khả năng tiếp cận phụ thuộc vào ưu tiên thương "
       "mại và hỗ trợ có thể bị rút, vì vậy chính quyền nên tổ chức "
       "tiện ích công cộng theo nhu cầu.",
    words=["even voluntary provision", "according to need"],
    stances=S)
chain_edits[(2025, "de17", "completely_disagree", 0)] = (
    "Mở bài: câu hỏi là liệu các công ty có nên cung cấp cơ sở thể "
    "thao và sinh hoạt cộng đồng cho cộng đồng địa phương hay không → "
    "tôi hoàn toàn không đồng ý rằng doanh nghiệp nên cung cấp chúng: "
    "kể cả cung cấp tự nguyện cũng khiến tiện ích công cộng phụ thuộc "
    "vào ưu tiên thương mại và khả năng chi trả không đều, trong khi "
    "tổ chức các cơ sở này là trách nhiệm của chính quyền.")
chain_edits[(2025, "de17", "completely_disagree", 1)] = (
    "Thân bài 1: doanh nghiệp không nên cung cấp cơ sở công cộng, kể "
    "cả tự nguyện, vì quyết định nơi cần tiện ích đòi hỏi giám sát "
    "công cộng chứ không phải ưu tiên của nhà tài trợ → chính quyền "
    "địa phương có thể đánh giá nhu cầu ở từng khu vực và quyết định "
    "nơi nào cần đầu tư công nhất → cơ quan công quyền quy hoạch theo "
    "nhu cầu cư dân → quy hoạch công có thể áp dụng tiêu chí nhất "
    "quán về vị trí → ví dụ, hội đồng địa phương có thể ưu tiên sân "
    "thể thao tại khu đông dân nhưng thiếu tiện ích.")
chain_edits[(2025, "de17", "completely_disagree", 2)] = (
    "Thân bài 2: cung cấp tự nguyện là nền tảng không đáng tin cho "
    "dịch vụ công vì nhà tài trợ có thể giảm hoặc rút hỗ trợ khi ưu "
    "tiên thay đổi → cơ sở phụ thuộc thiện chí một doanh nghiệp có "
    "thể mất nhân viên, bảo dưỡng hoặc giờ mở cửa đúng lúc cư dân đã "
    "quen dựa vào nó → kỳ vọng doanh nghiệp cung cấp còn gắn khả "
    "năng tiếp cận với nơi doanh nghiệp có lãi đặt trụ sở, không phải "
    "nơi cư dân cần nhất → khu có ít nhà tuyển dụng lớn nhận được ít "
    "hơn dù nhu cầu lớn hơn → ví dụ, khu kinh doanh giàu có thêm nhà "
    "thi đấu được tài trợ trong khi khu dân cư nghèo không có nhà "
    "tuyển dụng lớn chẳng nhận được gì.")
chain_edits[(2025, "de17", "completely_disagree", 3)] = (
    "Kết bài khép lại lập trường ở mở bài: tôi hoàn toàn không đồng "
    "ý rằng doanh nghiệp nên cung cấp cơ sở thể thao và sinh hoạt "
    "cộng đồng: kể cả cung cấp tự nguyện cũng khiến khả năng tiếp "
    "cận phụ thuộc vào ưu tiên thương mại và hỗ trợ có thể bị rút, vì "
    "vậy chính quyền nên tổ chức tiện ích công cộng theo nhu cầu.")

# --- 2026 de27 completely_disagree: same should/requirement strawman
S = {"completely_disagree"}
set_position(2026, "de27", "completely_disagree",
             pos="Tôi hoàn toàn không đồng ý rằng các công ty lớn nên "
                 "cung cấp cơ sở thể thao và sinh hoạt cộng đồng: kể "
                 "cả cung cấp tự nguyện cũng khiến khả năng tiếp cận "
                 "phụ thuộc vào ưu tiên và khả năng chi trả của nhà "
                 "tài trợ, trong khi tổ chức tiện ích công cộng là "
                 "trách nhiệm của chính quyền.")
replace_matching(
    2026, "de27",
    "I completely disagree with treating the provision of community "
    "sports and social facilities as a business responsibility: this "
    "is a government role, and a uniform requirement would impose "
    "very different costs and uneven benefits on different companies.",
    en="I completely disagree that large companies should provide "
       "sports and social facilities for local communities: even "
       "voluntary provision makes access depend on a sponsor's "
       "priorities and capacity to pay, whereas organising public "
       "amenities is a government responsibility.",
    vi="Tôi hoàn toàn không đồng ý rằng các công ty lớn nên cung cấp "
       "cơ sở thể thao và sinh hoạt cộng đồng cho cộng đồng địa "
       "phương: kể cả cung cấp tự nguyện cũng khiến khả năng tiếp "
       "cận phụ thuộc vào ưu tiên và khả năng chi trả của nhà tài "
       "trợ, trong khi tổ chức tiện ích công cộng là trách nhiệm "
       "của chính quyền.",
    words=["even voluntary provision", "government responsibility"],
    stances=S)
replace_matching(
    2026, "de27",
    "Even among large companies, a uniform requirement can impose "
    "very different costs and produce uneven benefits.",
    en="Even among large companies, expecting provision produces "
       "very uneven results, because capacity to pay differs sharply "
       "from one firm to another.",
    vi="Ngay cả giữa các công ty lớn, kỳ vọng cung cấp cũng tạo kết "
       "quả rất không đều, vì khả năng chi trả khác nhau rõ rệt giữa "
       "các doanh nghiệp.",
    words=["expecting provision", "capacity to pay"],
    stances=S)
replace_matching(
    2026, "de27",
    "Company size alone does not show how much money is available "
    "for a new obligation or whether the local area needs the same "
    "facility.",
    en="Company size alone does not show how much money is available "
       "for a facility or whether the local area needs the same "
       "facility.",
    vi="Quy mô công ty tự nó không cho thấy có bao nhiêu tiền cho "
       "một cơ sở hay khu vực địa phương có cần cùng loại cơ sở đó "
       "hay không.",
    words=["Company size alone", "local area needs"],
    stances=S)
phrase_replace(
    2026, "de27",
    en_pairs=[("Requiring both to spend the same amount could leave",
               "Expecting both to fund a similar facility could leave")],
    stances=S)
replace_matching(
    2026, "de27",
    "I oppose treating community facilities as a business "
    "responsibility because governments should organise public "
    "amenities and a uniform requirement would impose very different "
    "costs and uneven benefits on different companies.",
    en="I completely disagree that large companies should provide "
       "community facilities: even voluntary provision leaves access "
       "dependent on a sponsor's priorities and withdrawable support, "
       "so governments should organise public amenities according "
       "to need.",
    vi="Tôi hoàn toàn không đồng ý rằng các công ty lớn nên cung cấp "
       "cơ sở cộng đồng: kể cả cung cấp tự nguyện cũng khiến khả "
       "năng tiếp cận phụ thuộc vào ưu tiên của nhà tài trợ và hỗ "
       "trợ có thể bị rút, vì vậy chính quyền nên tổ chức tiện ích "
       "công cộng theo nhu cầu.",
    words=["even voluntary provision", "according to need"],
    stances=S)

# --- 2025 de97: should stay != required to stay ---
phrase_replace(2025, "de97",
               en_pairs=[("everyone should be required to stay at "
                          "school until 18",
                          "everyone should stay at school until 18")],
               vi_pairs=[("mọi người nên bị yêu cầu ở trường tới 18 "
                          "tuổi", "mọi người nên ở trường tới 18 tuổi")])
set_position(2025, "de97", "completely_disagree",
             pos="Tôi hoàn toàn không đồng ý rằng mọi người nên ở "
                 "trường tới 18 tuổi: đào tạo nghề được công nhận và "
                 "học qua công việc ngoài trường có thể phù hợp hơn "
                 "với người học thực hành, còn việc giữ mọi người ở "
                 "trường tới cùng một độ tuổi làm chậm bước vào lộ "
                 "trình phù hợp của các em.")

# --- de43 (2025) + de118 (2026) integrated: one allocation rule ---
RULE_EN = ("high-density development is preferable around transport "
           "and employment hubs, while lower-rise neighbourhoods and "
           "open space remain appropriate where land is plentiful and "
           "existing roads and local services can support dispersed "
           "homes without long car journeys")
RULE_VI = ("phát triển mật độ cao phù hợp quanh các đầu mối giao "
           "thông và việc làm, còn khu thấp tầng và không gian mở phù "
           "hợp ở nơi quỹ đất dồi dào và đường sá cùng dịch vụ địa "
           "phương hiện có có thể hỗ trợ nhà ở phân tán mà không cần "
           "di chuyển ô tô dài")
for year, de in ((2025, "de43"), (2026, "de118")):
    replace_matching(
        year, de,
        "Cities should use a mixed urban form: high-density "
        "development is preferable around transport and employment "
        "hubs, while lower-rise neighbourhoods and open space remain "
        "appropriate where land and infrastructure allow.",
        en=f"Cities should use a mixed urban form: {RULE_EN}.",
        vi=f"Thành phố nên kết hợp nhiều dạng phát triển: {RULE_VI}.",
        words=["mixed urban form", "without long car journeys"],
        stances={"integrated"})
    replace_matching(
        year, de,
        "A mixed urban form is therefore the most practical "
        "approach: density should cluster around transport and jobs, "
        "while lower-rise areas and open space remain where "
        "conditions permit.",
        en="A mixed urban form is therefore the most practical "
           "approach: density should cluster around transport and "
           "jobs, while lower-rise areas and open space remain where "
           "land is plentiful and existing roads and local services "
           "can support dispersed homes without long car journeys.",
        vi="Hình thái đô thị hỗn hợp vì vậy là cách tiếp cận thực tế "
           "nhất: mật độ nên tập trung quanh giao thông và việc làm, "
           "còn khu thấp tầng và không gian mở ở lại nơi quỹ đất dồi "
           "dào và đường sá cùng dịch vụ địa phương hiện có có thể "
           "hỗ trợ nhà ở phân tán mà không cần di chuyển ô tô dài.",
        words=["mixed urban form", "without long car journeys"],
        stances={"integrated"})
    set_position(year, de, "integrated",
                 pos=f"Thành phố nên kết hợp nhiều dạng phát triển: "
                     f"{RULE_VI}.")
replace_matching(
    2025, "de43",
    "Planning decisions should depend on transport capacity and "
    "local services: higher buildings make more sense around "
    "well-connected hubs, while lower-rise areas may suit places "
    "where infrastructure is limited.",
    en="Planning decisions should follow one allocation rule: "
       "higher buildings make more sense around well-connected "
       "transport and employment hubs, while lower-rise areas suit "
       "places where land is plentiful and existing roads and local "
       "services can support dispersed homes without long car "
       "journeys.",
    vi="Quyết định quy hoạch nên theo một quy tắc phân bổ duy nhất: "
       "nhà cao tầng hợp lý hơn quanh các đầu mối giao thông và việc "
       "làm kết nối tốt, còn khu thấp tầng phù hợp ở nơi quỹ đất dồi "
       "dào và đường sá cùng dịch vụ địa phương hiện có có thể hỗ "
       "trợ nhà ở phân tán mà không cần di chuyển ô tô dài.",
    words=["one allocation rule", "without long car journeys"],
    stances={"integrated"})

# --- 2025 de78 largely_agree: defend general loss of ability ---
S = {"largely_agree"}
set_position(2025, "de78", "largely_agree",
             pos="Dù giao tiếp số có thể bổ trợ gặp mặt, tôi phần lớn "
                 "đồng ý rằng con người đang dần mất khả năng giao "
                 "tiếp trực tiếp, vì trao đổi qua màn hình nay thay "
                 "thế phần lớn cơ hội luyện đọc tín hiệu và phản hồi "
                 "tức thì trong đời sống hằng ngày.")
replace_matching(
    2025, "de78",
    "While I acknowledge that digital contact often supplements "
    "meetings, I largely agree that using devices in place of direct "
    "interaction can weaken some people's skills by reducing practice "
    "in reading cues and responding in real time.",
    en="While digital contact can supplement meetings, I largely "
       "agree that people are losing the ability to communicate face "
       "to face, because screen-based exchanges now replace much of "
       "the everyday practice through which they once learned to "
       "read cues and respond in real time.",
    vi="Dù giao tiếp số có thể bổ trợ gặp mặt, tôi phần lớn đồng ý "
       "rằng con người đang dần mất khả năng giao tiếp trực tiếp, vì "
       "trao đổi qua màn hình nay thay thế phần lớn cơ hội luyện đọc "
       "tín hiệu và phản hồi tức thì trong đời sống hằng ngày.",
    words=["losing the ability", "face to face"],
    stances=S)
replace_matching(
    2025, "de78",
    "People can therefore stay in touch with distant friends or "
    "colleagues without losing the habit of meeting in person when "
    "it matters.",
    en="This supplement, however, does not replace the daily "
       "face-to-face practice that messaging has displaced for most "
       "people.",
    vi="Tuy nhiên, sự bổ trợ này không thay thế được việc luyện giao "
       "tiếp trực tiếp hằng ngày mà nhắn tin đã đẩy lùi đối với đa số "
       "mọi người.",
    words=["does not replace", "face-to-face practice"],
    stances=S)
route_label(2025, "de78", "largely_agree", "body1", "primary",
            "Chính — giao tiếp số bổ trợ gặp mặt nhưng không thay "
            "thế luyện giao tiếp trực tiếp hằng ngày")
replace_matching(
    2025, "de78",
    "More importantly, routinely replacing direct conversations "
    "with text exchanges can reduce practice in reading tone, facial "
    "expressions and body language.",
    en="More importantly, routinely replacing direct conversations "
       "with text exchanges is weakening people's ability to read "
       "tone, facial expressions and body language.",
    vi="Quan trọng hơn, việc thường xuyên thay cuộc trò chuyện trực "
       "tiếp bằng trao đổi văn bản đang làm suy giảm khả năng đọc "
       "giọng điệu, nét mặt và ngôn ngữ cơ thể của con người.",
    words=["weakening people's ability", "body language"],
    stances=S)
replace_matching(
    2025, "de78",
    "Some young people feel awkward or anxious during face-to-face "
    "communication in professional or social settings.",
    en="Many people now feel awkward or anxious during face-to-face "
       "communication in professional or social settings.",
    vi="Nhiều người nay cảm thấy lúng túng hoặc lo âu khi giao tiếp "
       "trực tiếp trong môi trường nghề nghiệp hoặc xã hội.",
    words=["Many people now feel awkward", "face-to-face communication"],
    stances=S)
replace_matching(
    2025, "de78",
    "For example, a young person who communicates mainly by text may "
    "find a job interview or an unfamiliar social gathering more "
    "stressful because they have less practice responding to facial "
    "expressions and tone in real time.",
    en="For example, a person who communicates mainly by text may "
       "find a job interview or an unfamiliar social gathering more "
       "stressful because they have had less practice responding to "
       "facial expressions and tone in real time.",
    vi="Ví dụ, một người chủ yếu giao tiếp bằng tin nhắn có thể thấy "
       "phỏng vấn xin việc hoặc một buổi gặp gỡ xã hội xa lạ căng "
       "thẳng hơn vì họ ít được luyện phản ứng với nét mặt và giọng "
       "điệu theo thời gian thực.",
    words=["communicates mainly by text", "in real time"],
    stances=S)
phrase_replace(2025, "de78",
               en_pairs=[("some users may become less confident",
                          "many users become less confident")],
               stances=S)
replace_matching(
    2025, "de78",
    "I largely agree that reliance on devices can weaken "
    "face-to-face skills when it displaces practice in responding "
    "and reading cues; this is a use-dependent risk rather than a "
    "universal loss of ability.",
    en="I largely agree that people are losing the ability to "
       "communicate face to face as device-based exchanges displace "
       "the everyday practice that sustained it; this is a general "
       "trend, even though individuals who still meet regularly can "
       "retain these skills.",
    vi="Tôi phần lớn đồng ý rằng con người đang dần mất khả năng "
       "giao tiếp trực tiếp khi trao đổi qua thiết bị đẩy lùi việc "
       "luyện tập hằng ngày từng duy trì khả năng đó; đây là xu "
       "hướng chung, dù những cá nhân vẫn gặp gỡ thường xuyên có thể "
       "giữ được các kỹ năng này.",
    words=["losing the ability", "general trend"],
    stances=S)

# --- 2025 de101 default: develop all three causes, behaviour ---
S = {"default"}
set_rec(2025, "de101", "default", "body1", "primary", "b1s1",
        en="How hard people work is shaped by personal goals, "
           "financial pressures and family expectations.",
        vi="Mức độ chăm chỉ của mỗi người được định hình bởi mục tiêu "
           "cá nhân, áp lực tài chính và kỳ vọng gia đình.",
        words=["How hard people work", "family expectations"])
set_rec(2025, "de101", "default", "body1", "primary", "b1s3",
        en="Financial pressure can push others to work exceptionally "
           "hard, because rent, fees or debts make extra hours a "
           "necessity rather than a choice.",
        vi="Áp lực tài chính có thể khiến những người khác làm việc "
           "đặc biệt chăm chỉ, vì tiền thuê nhà, học phí hoặc nợ nần "
           "khiến giờ làm thêm thành điều bắt buộc chứ không phải lựa "
           "chọn.",
        words=["Financial pressure", "necessity rather than a choice"])
set_rec(2025, "de101", "default", "body1", "primary", "b1s4",
        en="Family expectations can have a similar effect, as people "
           "raised to value achievement or to support relatives may "
           "feel obliged to keep working even when they are tired.",
        vi="Kỳ vọng gia đình có thể tạo tác động tương tự, vì người "
           "được nuôi dạy để coi trọng thành tích hoặc hỗ trợ người "
           "thân có thể cảm thấy buộc phải tiếp tục làm việc ngay cả "
           "khi mệt mỏi.",
        words=["Family expectations", "support relatives"])
set_rec(2025, "de101", "default", "body1", "primary", "b1s5",
        en="For example, an employee working towards a promotion "
           "while helping to support parents may study after work for "
           "months, driven both by a personal goal and by family "
           "obligations.",
        vi="Ví dụ, một nhân viên phấn đấu thăng chức đồng thời phụng "
           "dưỡng cha mẹ có thể học thêm sau giờ làm trong nhiều "
           "tháng, được thúc đẩy bởi cả mục tiêu cá nhân lẫn nghĩa vụ "
           "gia đình.",
        words=["working towards a promotion", "family obligations"])
route_label(2025, "de101", "default", "body1", "primary",
            "Chính — mục tiêu cá nhân, áp lực tài chính và kỳ vọng "
            "gia đình định hình mức độ chăm chỉ")
route_label(2025, "de101", "default", "body2", "primary",
            "Chính — chăm chỉ quá mức gây hại sức khỏe và các mối "
            "quan hệ")
alt = "g7_n29_de101_default_body1_alternative"
set_rec(2025, "de101", "default", "body1", alt, "b1s1",
        en="How hard people work is shaped by personal motivation "
           "and external pressures.",
        vi="Mức độ chăm chỉ của mỗi người được định hình bởi động lực "
           "cá nhân và áp lực bên ngoài.",
        words=["How hard people work", "external pressures"])
slot = [k for k in SRC[2025]["de101"]["stances"]["default"]
        ["body1"][alt] if k.endswith("_s5")][0]
set_rec(2025, "de101", "default", "body1", alt, slot,
        en="Family expectations can reinforce that pressure, so extra "
           "effort may reflect obligation to relatives rather than "
           "greater natural ambition.",
        vi="Kỳ vọng gia đình có thể củng cố áp lực đó, nên nỗ lực "
           "thêm có thể phản ánh nghĩa vụ với người thân chứ không "
           "phải tham vọng bẩm sinh lớn hơn.",
        words=["Family expectations", "obligation to relatives"])
route_label(2025, "de101", "default", "body1", alt,
            "Thay thế — áp lực tài chính và kỳ vọng gia đình thúc "
            "đẩy nỗ lực thêm")
replace_matching(
    2025, "de101",
    "Differences in work ethic arise from motivation and personal "
    "background, while hard work is beneficial only up to the point "
    "where it does not undermine health and well-being.",
    en="How hard people work reflects personal goals, financial "
       "pressures and family expectations, while working hard is "
       "beneficial only up to the point where it does not undermine "
       "health and well-being.",
    vi="Mức độ chăm chỉ phản ánh mục tiêu cá nhân, áp lực tài chính "
       "và kỳ vọng gia đình, còn chăm chỉ chỉ có lợi đến mức nó "
       "không làm tổn hại sức khỏe và hạnh phúc.",
    words=["How hard people work", "family expectations"],
    stances=S)

# --- 2025 de107 default (+de106 analogue): solutions/effects half --
set_position(2025, "de107", "default",
             pos="Người trẻ ở các thành phố lớn chủ yếu đối mặt nhà ở "
                 "quá đắt so với thu nhập và thiếu việc làm ổn định; "
                 "chính phủ nên mở rộng nhà ở được trợ giá gần nơi "
                 "làm việc và tạo việc làm ổn định hơn qua đào tạo "
                 "cùng chương trình việc làm cho thanh niên.")
replace_matching(
    2025, "de107",
    "Young people in large cities mainly face housing that is too "
    "expensive for their incomes and a lack of stable work.",
    en="Young people in large cities mainly face housing that is "
       "too expensive for their incomes and a lack of stable work; "
       "governments should therefore expand subsidised housing near "
       "jobs and create more stable employment through training and "
       "youth employment programmes.",
    vi="Người trẻ ở các thành phố lớn chủ yếu đối mặt nhà ở quá đắt "
       "so với thu nhập và thiếu việc làm ổn định; vì vậy chính phủ "
       "nên mở rộng nhà ở được trợ giá gần nơi làm việc và tạo việc "
       "làm ổn định hơn qua đào tạo cùng chương trình việc làm cho "
       "thanh niên.",
    words=["subsidised housing", "youth employment programmes"],
    stances={"default"})
set_position(2025, "de106", "default",
             pos="Mục tiêu nghề nghiệp và chi phí nuôi con khiến nhiều "
                 "người trì hoãn việc sinh con; điều này có thể gây "
                 "áp lực lên hệ thống lương hưu và thay đổi cách gia "
                 "đình chăm sóc trẻ em cùng cha mẹ già.")
replace_matching(
    2025, "de106",
    "Career goals and child-raising costs lead many people to delay "
    "parenthood, which affects both society and family life.",
    en="Career goals and child-raising costs lead many people to "
       "delay parenthood, which can strain pension systems and "
       "change how families care for children and older parents.",
    vi="Mục tiêu nghề nghiệp và chi phí nuôi con khiến nhiều người "
       "trì hoãn việc sinh con; điều này có thể gây áp lực lên hệ "
       "thống lương hưu và thay đổi cách gia đình chăm sóc trẻ em "
       "cùng cha mẹ già.",
    words=["delay parenthood", "strain pension systems"],
    stances={"default"})

# --- 2025 de57 agree: singular organisation rather than governments
S = {"agree"}
set_position(2025, "de57", "agree",
             pos="Một tổ chức quốc tế nên chịu trách nhiệm giải quyết "
                 "vấn đề môi trường thay vì từng chính phủ quốc gia, "
                 "vì một cơ quan duy nhất có thể điều phối hành động "
                 "xuyên biên giới và tập hợp chuyên môn cùng tài "
                 "chính.")
replace_matching(
    2025, "de57",
    "International organisations are uniquely positioned to "
    "coordinate global responses to environmental crises.",
    en="Responsibility for solving environmental problems should "
       "rest with a single international organisation rather than "
       "with each national government, because cross-border "
       "problems need one body to coordinate action.",
    vi="Trách nhiệm giải quyết vấn đề môi trường nên thuộc về một "
       "tổ chức quốc tế duy nhất thay vì từng chính phủ quốc gia, vì "
       "vấn đề xuyên biên giới cần một cơ quan điều phối hành động.",
    words=["single international organisation",
           "rather than with each national government"],
    stances=S)
replace_matching(
    2025, "de57",
    "International environmental bodies can provide expertise and "
    "resources that poorer countries may be unable to supply on "
    "their own.",
    en="A single international organisation can also provide "
       "expertise and resources that poorer countries may be unable "
       "to supply on their own.",
    vi="Một tổ chức quốc tế duy nhất cũng có thể cung cấp chuyên "
       "môn và nguồn lực mà những nước nghèo hơn khó tự huy động.",
    words=["single international organisation", "expertise and resources"],
    stances=S)
phrase_replace(
    2025, "de57",
    en_pairs=[("International organisations can combine contributions",
               "That organisation can combine contributions"),
              ("an international fund might help",
               "that organisation's fund might help")],
    vi_pairs=[("Các tổ chức quốc tế có thể kết hợp đóng góp",
               "Tổ chức đó có thể kết hợp đóng góp"),
              ("một quỹ quốc tế có thể giúp",
               "quỹ của tổ chức đó có thể giúp")],
    stances=S)
route_label(2025, "de57", "agree", "body2", "g7_n10_intl_monitoring",
            "Hướng 1 — một tổ chức quốc tế duy nhất có thể tập hợp "
            "ảnh vệ tinh và kiến thức chuyên môn để các nước có ngân "
            "sách hạn chế phát hiện thiệt hại môi trường sớm hơn")
route_label(2025, "de57", "agree", "body2", "g7_n10_intl_funding",
            "Hướng 2 — tổ chức đó có thể kết hợp đóng góp của nhiều "
            "quốc gia để tài trợ dự án môi trường có lợi ích vượt ra "
            "ngoài một biên giới")
replace_matching(
    2025, "de57",
    "Because environmental problems cross national borders, "
    "international organisations are best placed to coordinate "
    "shared standards, funding and collective action between "
    "countries.",
    en="Because environmental problems cross national borders, "
       "responsibility should rest with an international "
       "organisation rather than each national government, since "
       "one body can coordinate shared standards, funding and "
       "collective action.",
    vi="Vì vấn đề môi trường vượt qua biên giới quốc gia, trách "
       "nhiệm nên thuộc về một tổ chức quốc tế thay vì từng chính "
       "phủ quốc gia, bởi một cơ quan duy nhất có thể điều phối tiêu "
       "chuẩn chung, tài chính và hành động tập thể.",
    words=["rather than each national government", "one body"],
    stances=S)

# --- 2025 de24 default: surgery scope, not procedures ---
phrase_replace(
    2025, "de24",
    en_pairs=[
        ("Some providers aggressively market cosmetic procedures as "
         "quick solutions to insecurity, which can lead audiences to "
         "underestimate the consideration required.",
         "Some providers aggressively market cosmetic surgery as a "
         "quick solution to insecurity, which can lead audiences to "
         "underestimate the consideration an operation requires."),
        ("Repeated marketing can make cosmetic procedures seem "
         "routine and low-risk, lowering the psychological barrier "
         "to undergoing surgery.",
         "Repeated marketing can make operations seem routine and "
         "low-risk, lowering the psychological barrier to undergoing "
         "surgery."),
        ("a clinic advertising a heavily discounted procedure may "
         "make surgery seem",
         "a clinic advertising a heavily discounted operation may "
         "make surgery seem"),
        ("might seek a procedure in the hope of competing",
         "might seek an operation in the hope of competing"),
        ("because of procedural risks and the potential",
         "because of surgical risks and the potential"),
        ("with the level varying by procedure and individual "
         "circumstances",
         "with the level varying by operation and individual "
         "circumstances"),
        ("may therefore face repeated procedures or continuing "
         "dissatisfaction",
         "may therefore undergo further operations or face "
         "continuing dissatisfaction"),
        ("A person who undergoes repeated cosmetic procedures may "
         "remain dissatisfied",
         "A person who undergoes repeated operations may remain "
         "dissatisfied"),
        ("even after a technically successful procedure",
         "even after a technically successful operation"),
    ],
    vi_pairs=[
        ("một số cơ sở tích cực quảng bá thủ thuật thẩm mỹ như giải "
         "pháp nhanh cho sự tự ti",
         "một số cơ sở tích cực quảng bá phẫu thuật thẩm mỹ như giải "
         "pháp nhanh cho sự tự ti"),
        ("khiến các thủ thuật thẩm mỹ trở nên bình thường",
         "khiến các ca phẫu thuật trở nên bình thường"),
        ("một phòng khám quảng cáo thủ thuật giảm giá mạnh",
         "một phòng khám quảng cáo ca phẫu thuật giảm giá mạnh"),
        ("rủi ro của thủ thuật và nguy cơ",
         "rủi ro phẫu thuật và nguy cơ"),
    ],
    stances={"default"})
_v = PROMPTS[(2025, "de24")]["tab2_vocabulary"][6]
if _v["term"] == "procedural risks":
    _v.update(term="surgical risks", ipa_br="/ˈsɜːdʒɪkl rɪsks/",
              vi="rủi ro phẫu thuật",
              near_synonym_conditions="Medical risks rộng hơn; "
              "surgical risks gắn với chính ca phẫu thuật.",
              example_en="Surgical risks remain even in "
              "well-regulated clinics.",
              example_vi="Rủi ro phẫu thuật vẫn tồn tại ngay cả ở "
              "phòng khám được quản lý tốt.",
              source_url="https://dictionary.cambridge.org/"
              "dictionary/english/surgical")
    bump("vocab_scope_term")

# =====================================================================
# ALT exact + analogues
# =====================================================================
# de38 completely_agree body2: age_check_1 = uniform treatment, not
# the same verified-DOB proposition as g7_full_development
route = "g7_n14_age_check_1"
slots = list(SRC[2025]["de38"]["stances"]["completely_agree"]
             ["body2"][route])
set_rec(2025, "de38", "completely_agree", "body2", route, slots[2],
        en="A single age threshold also treats applicants equally "
           "across different training centres, so the outcome does "
           "not depend on which office or instructor a family "
           "happens to choose.",
        vi="Một ngưỡng tuổi duy nhất còn đối xử bình đẳng với người "
           "nộp hồ sơ ở các trung tâm đào tạo khác nhau, nên kết quả "
           "không phụ thuộc vào văn phòng hay giảng viên mà gia đình "
           "tình cờ chọn.",
        words=["single age threshold", "treats applicants equally"])
set_rec(2025, "de38", "completely_agree", "body2", route, slots[3],
        en="That uniformity removes discretionary judgements about "
           "whether one teenager seems mature enough, which families "
           "could otherwise challenge as unfair.",
        vi="Sự thống nhất đó loại bỏ phán đoán tùy tiện về việc một "
           "thiếu niên có vẻ đủ trưởng thành hay không, điều mà gia "
           "đình nếu không có thể khiếu nại là không công bằng.",
        words=["removes discretionary judgements", "challenge as unfair"])
set_rec(2025, "de38", "completely_agree", "body2", route, slots[4],
        en="For example, two applicants of the same age in different "
           "towns receive the same decision, even if one instructor "
           "considers their own pupil unusually mature.",
        vi="Ví dụ, hai người nộp hồ sơ cùng tuổi ở hai thị trấn khác "
           "nhau nhận cùng một quyết định, ngay cả khi một giảng viên "
           "coi học viên của mình trưởng thành khác thường.",
        words=["same age", "same decision"])
route_label(2025, "de38", "completely_agree", "body2", route,
            "Thay thế 4 — một ngưỡng tuổi duy nhất đối xử bình đẳng "
            "giữa các trung tâm và loại bỏ phán đoán tùy tiện về độ "
            "trưởng thành")

# de19 disagree body1 senior_network -> institutional memory
route = "g7_full_senior_network"
slots = list(SRC[2025]["de19"]["stances"]["disagree"]["body1"][route])
set_rec(2025, "de19", "disagree", "body1", route, slots[2],
        en="Long-serving leaders also carry institutional memory: "
           "they remember why earlier reforms failed and which "
           "commitments the organisation has already made.",
        vi="Lãnh đạo lâu năm còn mang theo trí nhớ thể chế: họ nhớ vì "
           "sao các cải cách trước đây thất bại và tổ chức đã cam kết "
           "những gì.",
        words=["institutional memory", "earlier reforms failed"])
set_rec(2025, "de19", "disagree", "body1", route, slots[3],
        en="That memory can stop an organisation repeating an "
           "expensive mistake simply because a new team has never "
           "seen its consequences.",
        vi="Trí nhớ đó có thể ngăn tổ chức lặp lại một sai lầm tốn "
           "kém chỉ vì đội ngũ mới chưa từng thấy hậu quả của nó.",
        words=["repeating an expensive mistake", "consequences"])
set_rec(2025, "de19", "disagree", "body1", route, slots[4],
        en="For instance, a director who lived through a failed "
           "merger may insist on checking incompatible computer "
           "systems before approving a similar deal.",
        vi="Ví dụ, một giám đốc từng trải qua vụ sáp nhập thất bại có "
           "thể yêu cầu kiểm tra hệ thống máy tính không tương thích "
           "trước khi phê duyệt một thương vụ tương tự.",
        words=["failed merger", "incompatible computer systems"])
route_label(2025, "de19", "disagree", "body1", route,
            "Thay thế 2 — trí nhớ thể chế giúp tránh lặp lại sai lầm "
            "cải cách tốn kém trước đây")

# de102 integrated body2 alt -> targeted exploitation of vulnerability
route = "g7_n30_de102_integrated_body2_alternative"
slots = [k for k in SRC[2025]["de102"]["stances"]["integrated"]
         ["body2"][route] if "synthesis" not in k]
set_rec(2025, "de102", "integrated", "body2", route, slots[2],
        en="Targeted advertising can also exploit personal data to "
           "reach people at moments of insecurity, for example "
           "promoting credit or weight-loss products to users whose "
           "searches suggest financial or body-image worries.",
        vi="Quảng cáo nhắm mục tiêu còn có thể khai thác dữ liệu cá "
           "nhân để tiếp cận mọi người vào lúc họ bất an, ví dụ quảng "
           "bá tín dụng hoặc sản phẩm giảm cân cho người dùng mà lịch "
           "sử tìm kiếm cho thấy lo lắng về tài chính hoặc hình thể.",
        words=["Targeted advertising", "moments of insecurity"])
set_rec(2025, "de102", "integrated", "body2", route, slots[3],
        en="For example, a teenager who has searched for dieting "
           "advice may repeatedly receive advertisements for "
           "expensive supplements, reinforcing the feeling that "
           "their appearance is a problem to buy a way out of.",
        vi="Ví dụ, một thiếu niên từng tìm lời khuyên ăn kiêng có thể "
           "liên tục nhận quảng cáo thực phẩm bổ sung đắt tiền, củng "
           "cố cảm giác ngoại hình của mình là vấn đề phải mua cách "
           "thoát ra.",
        words=["searched for dieting advice", "expensive supplements"])
set_rec(2025, "de102", "integrated", "body2", route, slots[4],
        en="Such targeting turns private vulnerability into a sales "
           "opportunity, which is a social harm distinct from the "
           "general dissatisfaction advertising can create.",
        vi="Việc nhắm mục tiêu như vậy biến sự dễ tổn thương riêng tư "
           "thành cơ hội bán hàng, một tác hại xã hội khác với sự bất "
           "mãn chung mà quảng cáo có thể tạo ra.",
        words=["private vulnerability", "sales opportunity"])
route_label(2025, "de102", "integrated", "body2", route,
            "Thay thế — quảng cáo nhắm mục tiêu khai thác dữ liệu cá "
            "nhân vào lúc người dùng bất an")

# de1 integrated body2: alternative -> contested content/neutrality;
# g7_..._primary route -> assessment/curriculum obsolescence
route = "alternative"
set_rec(2025, "de1", "integrated", "body2", route, "b2s3_alt",
        en="A separate subject also forces schools to take positions "
           "on contested international events, which can draw "
           "complaints from parents who see the selection of stories "
           "as politically biased.",
        vi="Một môn học riêng còn buộc nhà trường phải đứng về một "
           "phía trong các sự kiện quốc tế gây tranh cãi, điều có thể "
           "kéo theo khiếu nại từ phụ huynh coi việc chọn tin là thiên "
           "vị chính trị.",
        words=["contested international events", "politically biased"])
set_rec(2025, "de1", "integrated", "body2", route, "b2s4",
        en="Teachers may then avoid difficult topics altogether, so "
           "the subject becomes a list of safe headlines rather than "
           "genuine discussion of world affairs.",
        vi="Giáo viên khi đó có thể tránh hẳn các chủ đề khó, nên môn "
           "học trở thành danh sách tiêu đề an toàn thay vì thảo luận "
           "thật sự về thời sự thế giới.",
        words=["avoid difficult topics", "safe headlines"])
slot = [k for k in SRC[2025]["de1"]["stances"]["integrated"]
        ["body2"][route] if "example" in k][0]
set_rec(2025, "de1", "integrated", "body2", route, slot,
        en="For example, a lesson on a disputed border could prompt "
           "complaints whichever map the teacher displays, leaving "
           "little room to examine evidence from both sides.",
        vi="Ví dụ, một bài học về biên giới tranh chấp có thể gây "
           "khiếu nại bất kể giáo viên trình chiếu bản đồ nào, để lại "
           "ít chỗ xem xét bằng chứng từ cả hai phía.",
        words=["disputed border", "evidence from both sides"])
route_label(2025, "de1", "integrated", "body2", route,
            "Thay thế 1 — môn riêng buộc nhà trường đứng về một phía "
            "trong sự kiện gây tranh cãi và dễ bị khiếu nại thiên vị")
route = "g7_n30_de1_integrated_body2_primary"
slots = [k for k in SRC[2025]["de1"]["stances"]["integrated"]
         ["body2"][route] if "synthesis" not in k]
set_rec(2025, "de1", "integrated", "body2", route, slots[2],
        en="A separate news subject is also hard to assess fairly, "
           "because the material changes faster than textbooks and "
           "examinations can be updated.",
        vi="Một môn thời sự riêng còn khó đánh giá công bằng, vì nội "
           "dung thay đổi nhanh hơn tốc độ cập nhật sách giáo khoa và "
           "đề thi.",
        words=["hard to assess fairly", "changes faster"])
set_rec(2025, "de1", "integrated", "body2", route, slots[3],
        en="Pupils in different schools could therefore be tested on "
           "different events, making grades depend on what their "
           "teacher happened to cover.",
        vi="Học sinh ở các trường khác nhau vì vậy có thể bị kiểm tra "
           "về những sự kiện khác nhau, khiến điểm số phụ thuộc vào "
           "điều giáo viên tình cờ dạy.",
        words=["tested on different events", "happened to cover"])
set_rec(2025, "de1", "integrated", "body2", route, slots[4],
        en="For example, one class might prepare questions on an "
           "election that has already been superseded by a coup, "
           "while another class studies the coup itself.",
        vi="Ví dụ, một lớp có thể chuẩn bị câu hỏi về cuộc bầu cử đã "
           "bị thay thế bởi một cuộc đảo chính, trong khi lớp khác "
           "học chính cuộc đảo chính đó.",
        words=["already been superseded", "studies the coup"])
route_label(2025, "de1", "integrated", "body2", route,
            "Thay thế 2 — nội dung thay đổi nhanh khiến môn thời sự "
            "riêng khó đánh giá công bằng giữa các trường")

# de3 largely_agree + completely_disagree judgement routes:
# professional judgement under uncertainty (not facilities)
for stance, route in (("largely_agree", "g7_full_judgement"),
                      ("completely_disagree", "g7_9_alt")):
    slots = list(SRC[2025]["de3"]["stances"][stance]["body1"][route])
    set_rec(2025, "de3", stance, "body1", route, slots[2],
            en="University training also develops professional "
               "judgement under uncertainty, because students must "
               "weigh incomplete evidence before making decisions "
               "that affect safety or public money.",
            vi="Đào tạo đại học còn phát triển phán đoán nghề nghiệp "
               "trong điều kiện không chắc chắn, vì sinh viên phải "
               "cân nhắc bằng chứng chưa đầy đủ trước khi quyết định "
               "những việc ảnh hưởng tới an toàn hoặc ngân sách công.",
            words=["professional judgement under uncertainty",
                   "incomplete evidence"])
    for slot in slots[3:]:
        r = rec(2025, "de3", stance, "body1", route, slot)
        if "facilities and supervision" in r["en"]:
            set_rec(2025, "de3", stance, "body1", route, slot,
                    en="Without that judgement, professionals might "
                       "follow a routine procedure even when the "
                       "evidence in front of them points the other "
                       "way.",
                    vi="Không có phán đoán đó, người làm nghề có thể "
                       "làm theo quy trình thường lệ ngay cả khi bằng "
                       "chứng trước mắt chỉ hướng ngược lại.",
                    words=["routine procedure", "points the other way"])
        elif "evaluate evidence, compare competing" in r["en"]:
            set_rec(2025, "de3", stance, "body1", route, slot,
                    en="Seminars and projects repeatedly require "
                       "students to defend a decision when experts "
                       "disagree and no option is risk-free.",
                    vi="Hội thảo và dự án liên tục yêu cầu sinh viên "
                       "bảo vệ một quyết định khi chuyên gia bất đồng "
                       "và không lựa chọn nào không có rủi ro.",
                    words=["defend a decision", "no option is risk-free"])
        elif "first workable solution" in r["en"]:
            set_rec(2025, "de3", stance, "body1", route, slot,
                    en="That habit matters most when a decision cannot "
                       "wait for complete information, as in emergency "
                       "medicine or structural safety.",
                    vi="Thói quen đó quan trọng nhất khi quyết định "
                       "không thể chờ thông tin đầy đủ, như trong cấp "
                       "cứu y tế hoặc an toàn kết cấu.",
                    words=["cannot wait for complete information",
                           "emergency medicine"])
        elif "flood-control designs" in r["en"]:
            set_rec(2025, "de3", stance, "body1", route, slot,
                    en="For example, engineering students may have to "
                       "choose a flood-control design before rainfall "
                       "data are complete, balancing safety, cost and "
                       "the risk of being wrong.",
                    vi="Ví dụ, sinh viên kỹ thuật có thể phải chọn "
                       "thiết kế kiểm soát lũ trước khi dữ liệu mưa "
                       "đầy đủ, cân bằng an toàn, chi phí và rủi ro "
                       "sai lầm.",
                    words=["before rainfall data are complete",
                           "risk of being wrong"])
    route_label(2025, "de3", stance, "body1", route,
                "Thay thế 2 — đại học phát triển phán đoán nghề "
                "nghiệp trong điều kiện không chắc chắn và bằng "
                "chứng chưa đầy đủ")

# de22 alt: distinct consequence/example (protection, not deterrence)
for stance, section in (("view_a_stronger", "body2"),
                        ("view_b_stronger", "body1")):
    set_rec(2025, "de22", stance, section, "alternative", "b2s4"
            if section == "body2" else "b1s4",
            en="Removing a repeat offender from a neighbourhood can "
               "give residents and shopkeepers a period in which "
               "daily life is not organised around avoiding that "
               "person.",
            vi="Loại bỏ một người tái phạm khỏi khu dân cư có thể cho "
               "cư dân và chủ cửa hàng một khoảng thời gian mà đời "
               "sống hằng ngày không phải sắp xếp quanh việc tránh "
               "người đó.",
            words=["repeat offender", "avoiding that person"]) \
        if f"{'b2' if section == 'body2' else 'b1'}s4" in \
        SRC[2025]["de22"]["stances"][stance][section]["alternative"] \
        else None
    slots = list(SRC[2025]["de22"]["stances"][stance][section]
                 ["alternative"])
    set_rec(2025, "de22", stance, section, "alternative", slots[-1],
            en="For example, imprisoning a prolific burglar can allow "
               "elderly residents on the streets he targeted to leave "
               "home without fear while he is in custody.",
            vi="Ví dụ, giam giữ một kẻ trộm cắp nhiều lần có thể giúp "
               "cư dân cao tuổi trên những con phố hắn nhắm tới ra "
               "khỏi nhà mà không sợ hãi trong thời gian hắn bị giam.",
            words=["prolific burglar", "without fear"])

# de48 alt: distinct consequence/example (autonomy)
set_rec(2025, "de48", "view_a_stronger", "body2", "alternative", "b2s4",
        en="If every health choice is treated as the state's job, "
           "people may stop seeing their own daily decisions as "
           "mattering at all.",
        vi="Nếu mọi lựa chọn sức khỏe đều được coi là việc của nhà "
           "nước, mọi người có thể ngừng coi quyết định hằng ngày của "
           "chính mình là quan trọng.",
        words=["state's job", "daily decisions"])
set_rec(2025, "de48", "view_a_stronger", "body2", "alternative", "b2s5",
        en="For example, an adult who waits for an official campaign "
           "before changing any habit may keep smoking and eating "
           "poorly in the meantime.",
        vi="Ví dụ, một người trưởng thành chờ chiến dịch chính thức "
           "mới thay đổi bất kỳ thói quen nào có thể tiếp tục hút "
           "thuốc và ăn uống kém trong thời gian chờ đợi.",
        words=["official campaign", "in the meantime"])

# de42 integrated g7 route: motor coordination, not perception again
route = "g7_n30_de42_integrated_body2_primary"
slots = list(SRC[2025]["de42"]["stances"]["integrated"]["body2"][route])
for slot in slots[2:]:
    r = rec(2025, "de42", "integrated", "body2", route, slot)
    if "detect pitch" in r["en"]:
        set_rec(2025, "de42", "integrated", "body2", route, slot,
                en="Aptitude can also appear in motor coordination: "
                   "some beginners control a bow, brush or chisel "
                   "steadily from their first lessons, while others "
                   "need months to produce a clean line or note.",
                vi="Năng khiếu còn có thể thể hiện ở phối hợp vận "
                   "động: một số người mới kiểm soát vĩ đàn, cọ vẽ "
                   "hoặc đục vững vàng ngay từ những buổi học đầu, "
                   "trong khi người khác cần nhiều tháng mới tạo được "
                   "nét vẽ hay nốt nhạc sạch.",
                words=["motor coordination", "steadily"])
    elif "initial advantage" in r["en"] or "progress rapidly" in r["en"]:
        set_rec(2025, "de42", "integrated", "body2", route, slot,
                en="That physical head start lets such learners spend "
                   "lesson time on expression rather than basic "
                   "control, although it does not make sustained "
                   "training or access to opportunities irrelevant.",
                vi="Lợi thế thể chất ban đầu đó giúp người học như vậy "
                   "dành thời gian học cho biểu đạt thay vì kiểm soát "
                   "cơ bản, dù nó không khiến luyện tập bền bỉ hay cơ "
                   "hội tiếp cận trở nên không quan trọng.",
                words=["physical head start", "basic control"])
route_label(2025, "de42", "integrated", "body2", route,
            "Thay thế 1 — năng khiếu phối hợp vận động cho lợi thế "
            "kiểm soát nhạc cụ/cọ vẽ ngay từ đầu")

# de50 integrated g7 route: access without device/power, not focus
route = "g7_n30_de50_integrated_body2_primary"
slots = list(SRC[2025]["de50"]["stances"]["integrated"]["body2"][route])
for slot in slots[2:]:
    r = rec(2025, "de50", "integrated", "body2", route, slot)
    if "multipurpose screen" in r["en"]:
        set_rec(2025, "de50", "integrated", "body2", route, slot,
                en="A printed book also needs no device, battery or "
                   "internet connection, so it remains usable for "
                   "readers with little money or unreliable power.",
                vi="Sách in còn không cần thiết bị, pin hay kết nối "
                   "internet, nên vẫn dùng được cho độc giả ít tiền "
                   "hoặc nguồn điện không ổn định.",
                words=["no device", "unreliable power"])
    elif "without interruption" in r["en"]:
        set_rec(2025, "de50", "integrated", "body2", route, slot,
                en="Libraries can lend the same copy for years without "
                   "licence fees or software updates, which keeps "
                   "access open to households that cannot buy a "
                   "reader.",
                vi="Thư viện có thể cho mượn cùng một bản trong nhiều "
                   "năm mà không tốn phí bản quyền hay cập nhật phần "
                   "mềm, giữ khả năng tiếp cận cho hộ gia đình không "
                   "mua được máy đọc.",
                words=["lend the same copy", "licence fees"])
    elif "school" in r["en"] and "example" in r["en"].lower():
        set_rec(2025, "de50", "integrated", "body2", route, slot,
                en="For example, a rural school with frequent power "
                   "cuts can keep a class set of printed novels in "
                   "use every day.",
                vi="Ví dụ, một trường nông thôn thường xuyên mất điện "
                   "vẫn có thể dùng bộ tiểu thuyết in cho cả lớp mỗi "
                   "ngày.",
                words=["frequent power cuts", "printed novels"])
route_label(2025, "de50", "integrated", "body2", route,
            "Thay thế 1 — sách in không cần thiết bị, pin hay "
            "internet nên tiếp cận được với độc giả ít điều kiện")

# de60 disagree g7_11_main: cognitive benefits, not cultural exposure
route = "g7_11_main"
slots = list(SRC[2025]["de60"]["stances"]["disagree"]["body2"][route])
for slot in slots[2:]:
    r = rec(2025, "de60", "disagree", "body2", route, slot)
    if "basic expressions" in r["en"]:
        set_rec(2025, "de60", "disagree", "body2", route, slot,
                en="Learning another language also exercises memory "
                   "and attention, because pupils must hold new words "
                   "in mind and switch between two systems of rules.",
                vi="Học một ngôn ngữ khác còn rèn trí nhớ và sự chú "
                   "ý, vì học sinh phải ghi nhớ từ mới và chuyển đổi "
                   "giữa hai hệ thống quy tắc.",
                words=["exercises memory and attention",
                       "switch between"])
    elif "wider awareness" in r["en"]:
        set_rec(2025, "de60", "disagree", "body2", route, slot,
                en="That mental flexibility can help pupils follow "
                   "instructions and solve problems in other subjects "
                   "as well.",
                vi="Sự linh hoạt trí tuệ đó có thể giúp học sinh làm "
                   "theo hướng dẫn và giải quyết vấn đề ở các môn "
                   "khác nữa.",
                words=["mental flexibility", "other subjects"])
route_label(2025, "de60", "disagree", "body2", route,
            "Thay thế 1 — học ngoại ngữ rèn trí nhớ, sự chú ý và "
            "linh hoạt trí tuệ")

# 2026 de129 label matches route (+ alt label)
route_label(2026, "de129", "advantages_outweigh", "body2", "primary",
            "Chính — giá thấp hơn, lựa chọn rộng hơn và chất lượng "
            "ổn định cho đa số hộ gia đình, trong khi bất lợi tập "
            "trung vào cửa hàng độc lập và nét riêng địa phương")
route_label(2026, "de129", "advantages_outweigh", "body2",
            "editorial_2026_alternative",
            "Thay thế — một số doanh nghiệp địa phương cải thiện để "
            "cạnh tranh, số khác không theo kịp giá mua số lượng lớn "
            "của chuỗi")

# Double-Chinh corpus-wide: one Chinh per section; renumber alts
for year in (2025, 2026):
    for de, t in SRC[year].items():
        for sid, s in t["stances"].items():
            for sec in ("body1", "body2"):
                rlabels = (s.get("route_labels") or {}).get(sec)
                if not rlabels:
                    continue
                routes = list(s[sec].keys())
                chinh = [r for r in routes
                         if rlabels.get(r, "").startswith("Chính")]
                if len(chinh) <= 1:
                    continue
                keep = "primary" if "primary" in chinh else chinh[0]
                alts = [r for r in routes if r != keep]
                for i, r in enumerate(alts, 1):
                    old = rlabels.get(r, "")
                    gist = old.split(" — ", 1)[1] if " — " in old else old
                    prefix = (f"Thay thế {i}" if len(alts) > 1
                              else "Thay thế")
                    # preserve existing Thay the numbering where the
                    # route already was an alternative with same index
                    new = f"{prefix} — {gist}" if gist else prefix
                    if rlabels.get(r) != new:
                        rlabels[r] = new
                        bump("double_chinh_renumber")

# =====================================================================
# TAB2 exact: garbled conditions, material security, duplicate examples
# =====================================================================
CONDITIONS = {
    (2025, "de25", 10): "Technical training là đào tạo kỹ thuật cụ "
        "thể; vocational routes là các lộ trình nghề nói chung, gồm "
        "cả học nghề và đào tạo thực hành.",
    (2025, "de97", 10): "Academic pathway trang trọng hơn; academic "
        "route là lộ trình học thuật mà học sinh lựa chọn.",
    (2026, "de17", 6): "Trade routes là tuyến thương mại; supply "
        "chains gồm cả sản xuất, vận chuyển và phân phối.",
    (2026, "de35", 8): "Routes into work là cách diễn giải thông "
        "thường; employment pathways là thuật ngữ chính sách chỉ các "
        "lộ trình vào việc làm.",
    (2026, "de145", 8): "Bus and train routes cụ thể hơn; "
        "public-transport routes gồm mọi tuyến giao thông công cộng.",
    (2026, "de17", 7): "Không dùng production spread; cụm đúng là "
        "the spread of production (sự lan rộng của sản xuất).",
}
for (year, de, idx), cond in CONDITIONS.items():
    v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    if v["near_synonym_conditions"] != cond:
        v["near_synonym_conditions"] = cond
        bump("vocab_conditions")
# corpus: any remaining garbled condition
for p in ACAD["prompts"]:
    for v in p["tab2_vocabulary"]:
        if "hướng lập luận" in v.get("near_synonym_conditions", ""):
            v["near_synonym_conditions"] = v[
                "near_synonym_conditions"].replace(
                "các hướng lập luận", "các lộ trình").replace(
                "hướng lập luận", "lộ trình")
            bump("vocab_conditions_corpus")

# material security: bao dam vat chat, gloss consistent
for year, de, idx in ((2026, "de9", 3), (2026, "de123", 6)):
    v = PROMPTS[(year, de)]["tab2_vocabulary"][idx]
    if v["vi"] != "bảo đảm về vật chất":
        v["vi"] = "bảo đảm về vật chất"
        bump("material_security_gloss")
    if "an toàn vật chất" in v["example_vi"]:
        v["example_vi"] = v["example_vi"].replace(
            "an toàn vật chất", "bảo đảm về vật chất")
        bump("material_security_example_vi")
    if "an ninh vật chất" in v["example_vi"]:
        v["example_vi"] = v["example_vi"].replace(
            "an ninh vật chất", "bảo đảm về vật chất")
        bump("material_security_example_vi")
# the paired rows sharing those examples get distinct ones below;
# also fix the shared-example VI on the partner rows if retained
for p in ACAD["prompts"]:
    for v in p["tab2_vocabulary"]:
        if "an toàn vật chất" in v["example_vi"] and \
                "material security" in v["example_en"]:
            v["example_vi"] = v["example_vi"].replace(
                "an toàn vật chất", "bảo đảm về vật chất")
            bump("material_security_partner_vi")

# Distinct example for every non-keeper duplicate row (keeper = first
# row of each duplicate group keeps its example), plus cross-prompt
# twins (second occurrence) and near-duplicate VI pairs.
VOCAB_EXAMPLES = {
(2025,"de38",11):("A comprehensive approach combines safer roads, "
  "better training and stricter enforcement.",
  "Một cách tiếp cận toàn diện kết hợp đường sá an toàn hơn, đào "
  "tạo tốt hơn và thực thi nghiêm hơn."),
(2026,"de1",8):("Handwritten letters are less common than text "
  "messages among teenagers today.",
  "Thư viết tay ít phổ biến hơn tin nhắn văn bản trong giới trẻ "
  "ngày nay."),
(2026,"de1",10):("Calligraphers still use a brush to form "
  "characters with varying stroke width.",
  "Người viết thư pháp vẫn dùng bút lông để tạo chữ với độ dày nét "
  "thay đổi."),
(2026,"de1",11):("She signed the form with a pen because the office "
  "would not accept a pencil signature.",
  "Cô ấy ký biểu mẫu bằng bút vì văn phòng không chấp nhận chữ ký "
  "bút chì."),
(2026,"de1",2):("Forming letters by hand develops fine motor skills "
  "that tapping a screen does not.",
  "Tạo chữ bằng tay phát triển kỹ năng vận động tinh mà việc chạm "
  "màn hình không làm được."),
(2026,"de1",9):("The decline in handwriting is fastest among office "
  "workers who type all day.",
  "Sự suy giảm viết tay diễn ra nhanh nhất ở nhân viên văn phòng "
  "gõ phím cả ngày."),
(2026,"de1",6):("A clear heading helps learners organise information "
  "before they write full sentences.",
  "Một tiêu đề rõ ràng giúp người học sắp xếp thông tin trước khi "
  "viết câu hoàn chỉnh."),
(2026,"de2",10):("Painting and drawing let children express ideas "
  "they cannot yet put into words.",
  "Hội họa và vẽ giúp trẻ thể hiện ý tưởng mà các em chưa diễn đạt "
  "được bằng lời."),
(2026,"de2",11):("In high school, students must choose subjects that "
  "affect their university options.",
  "Ở trường trung học, học sinh phải chọn môn học ảnh hưởng tới "
  "lựa chọn đại học của mình."),
(2026,"de2",5):("Designing a poster requires creative problem-solving "
  "within a limited space.",
  "Thiết kế áp phích đòi hỏi giải quyết vấn đề sáng tạo trong "
  "không gian hạn chế."),
(2026,"de2",8):("Compulsory art should not narrow subject choices "
  "for students aiming at science degrees.",
  "Mỹ thuật bắt buộc không nên thu hẹp lựa chọn môn học của học "
  "sinh hướng tới bằng khoa học."),
(2026,"de3",2):("Modern lifestyles often leave little time for "
  "cooking or exercise.",
  "Lối sống hiện đại thường để lại ít thời gian nấu ăn hay tập "
  "thể dục."),
(2026,"de3",3):("Busy schedules push many workers towards takeaway "
  "food at lunchtime.",
  "Lịch sinh hoạt bận rộn đẩy nhiều người lao động tới đồ ăn mang "
  "về vào giờ trưa."),
(2026,"de3",11):("Diets high in salt and sugar are linked to serious "
  "health problems such as diabetes.",
  "Chế độ ăn nhiều muối và đường liên quan tới các vấn đề sức "
  "khỏe nghiêm trọng như tiểu đường."),
(2026,"de3",5):("Balanced meals combine vegetables, protein and "
  "whole grains in suitable proportions.",
  "Bữa ăn cân bằng kết hợp rau, đạm và ngũ cốc nguyên hạt theo tỉ "
  "lệ phù hợp."),
(2026,"de3",9):("Practical meal planning helps a family shop once "
  "and waste less food.",
  "Lên kế hoạch bữa ăn thực tế giúp gia đình đi chợ một lần và "
  "lãng phí ít thực phẩm hơn."),
(2026,"de4",2):("Qualifications show what a candidate has studied, "
  "not how they treat colleagues.",
  "Trình độ chuyên môn cho thấy ứng viên đã học gì, không cho thấy "
  "họ đối xử với đồng nghiệp ra sao."),
(2026,"de4",11):("Employers often test teamwork during the interview "
  "process itself.",
  "Nhà tuyển dụng thường kiểm tra khả năng làm việc nhóm ngay "
  "trong quá trình phỏng vấn."),
(2026,"de4",6):("Employees who cooperate share information before "
  "small problems become serious.",
  "Nhân viên hợp tác sẽ chia sẻ thông tin trước khi vấn đề nhỏ "
  "trở nên nghiêm trọng."),
(2026,"de4",7):("A personable nurse can calm anxious patients while "
  "explaining treatment.",
  "Một y tá dễ gần có thể làm bệnh nhân lo âu bình tĩnh lại khi "
  "giải thích điều trị."),
(2026,"de4",9):("The outgoing shift must record every unfinished "
  "task before leaving.",
  "Ca sắp kết thúc phải ghi lại mọi công việc chưa xong trước khi "
  "rời đi."),
(2026,"de5",2):("Urgent global problems such as pandemics cannot "
  "wait for slow national responses.",
  "Các vấn đề toàn cầu cấp bách như đại dịch không thể chờ phản "
  "ứng quốc gia chậm chạp."),
(2026,"de5",10):("Early warning systems are indispensable when a "
  "flood threatens several countries at once.",
  "Hệ thống cảnh báo sớm là không thể thiếu khi lũ đe dọa nhiều "
  "nước cùng lúc."),
(2026,"de5",8):("Shared-water pollution in one country can damage "
  "fisheries downstream in another.",
  "Ô nhiễm nguồn nước chung ở một nước có thể gây hại cho nghề cá "
  "ở hạ nguồn thuộc nước khác."),
(2026,"de6",2):("Shelter is a basic need that markets alone do not "
  "guarantee for everyone.",
  "Chỗ ở là nhu cầu cơ bản mà thị trường tự nó không bảo đảm cho "
  "mọi người."),
(2026,"de6",3):("Some families cannot afford rent even when both "
  "parents work full time.",
  "Một số gia đình không đủ khả năng chi trả tiền thuê nhà ngay cả "
  "khi cả hai cha mẹ làm việc toàn thời gian."),
(2026,"de6",10):("Without maintenance funding, free housing quickly "
  "falls into disrepair.",
  "Không có kinh phí bảo trì, nhà ở miễn phí nhanh chóng xuống cấp."),
(2026,"de6",11):("Secure housing lets children stay at the same "
  "school and keep their friends.",
  "Nhà ở ổn định giúp trẻ ở lại cùng một trường và giữ bạn bè."),
(2026,"de6",8):("A means-tested scheme checks income before offering "
  "a free home.",
  "Một chương trình xét theo thu nhập kiểm tra thu nhập trước khi "
  "cấp nhà miễn phí."),
(2026,"de7",2):("Each age group tends to value different features "
  "when choosing a phone.",
  "Mỗi nhóm tuổi thường coi trọng những tính năng khác nhau khi "
  "chọn điện thoại."),
(2026,"de7",7):("Preferred shopping channels differ between "
  "teenagers, who buy online, and older shoppers.",
  "Kênh mua sắm ưa thích khác nhau giữa thiếu niên mua trực tuyến "
  "và người mua lớn tuổi."),
(2026,"de7",8):("Recurring needs such as food and medicine dominate "
  "the budgets of retired people.",
  "Nhu cầu lặp lại thường xuyên như thực phẩm và thuốc chiếm phần "
  "lớn ngân sách của người đã nghỉ hưu."),
(2026,"de7",10):("For many households, price is the strongest "
  "influence on where they shop.",
  "Với nhiều hộ gia đình, giá cả là yếu tố ảnh hưởng mạnh nhất tới "
  "nơi họ mua sắm."),
(2026,"de8",3):("A permanent job can still be unsatisfying if the "
  "work itself is repetitive.",
  "Một việc làm lâu dài vẫn có thể không thỏa mãn nếu công việc "
  "lặp đi lặp lại."),
(2026,"de8",7):("Financial uncertainty makes families postpone "
  "major purchases and holidays.",
  "Bất ổn tài chính khiến gia đình trì hoãn các khoản mua lớn và "
  "kỳ nghỉ."),
(2026,"de9",2):("People in previous centuries faced diseases that "
  "modern medicine now prevents.",
  "Con người ở các thế kỷ trước đối mặt với bệnh tật mà y học hiện "
  "đại nay phòng ngừa được."),
(2026,"de9",4):("Clean water and sanitation reduced child deaths "
  "long before modern hospitals spread.",
  "Nước sạch và vệ sinh môi trường đã giảm tử vong trẻ em từ lâu "
  "trước khi bệnh viện hiện đại phổ biến."),
(2026,"de9",7):("Basic services such as clean water and electricity "
  "are now expected in most cities.",
  "Dịch vụ cơ bản như nước sạch và điện nay được kỳ vọng ở hầu hết "
  "các thành phố."),
(2026,"de9",10):("On balance, modern life offers more security "
  "despite its new pressures.",
  "Xét chung, đời sống hiện đại mang lại nhiều bảo đảm hơn dù có "
  "những áp lực mới."),
(2026,"de9",11):("Constant noise and crowding can diminish "
  "well-being even when incomes rise.",
  "Tiếng ồn và chật chội liên tục có thể làm giảm phúc lợi ngay cả "
  "khi thu nhập tăng."),
(2026,"de9",9):("Repeated interruptions fragment attention and make "
  "deep work difficult.",
  "Sự gián đoạn lặp lại làm phân mảnh sự chú ý và khiến công việc "
  "sâu khó thực hiện."),
(2026,"de10",8):("A teacher who sees a child daily may have greater "
  "influence than families on reading habits.",
  "Một giáo viên gặp trẻ hằng ngày có thể có ảnh hưởng lớn hơn gia "
  "đình tới thói quen đọc."),
(2026,"de10",9):("Parents still shape behaviour outside school hours "
  "through routines and expectations.",
  "Cha mẹ vẫn định hình hành vi ngoài giờ học qua nếp sinh hoạt và "
  "kỳ vọng."),
(2026,"de11",10):("Printed encyclopedias became obsolete once "
  "searchable information moved online.",
  "Bách khoa toàn thư in trở nên lỗi thời khi thông tin có thể tra "
  "cứu chuyển lên mạng."),
(2026,"de11",6):("Social development requires negotiating, sharing "
  "and resolving disagreements with peers.",
  "Phát triển xã hội đòi hỏi thương lượng, chia sẻ và giải quyết "
  "bất đồng với bạn đồng trang lứa."),
(2026,"de11",9):("Peer activities teach children rules that no "
  "textbook can fully explain.",
  "Hoạt động cùng bạn đồng trang lứa dạy trẻ những quy tắc mà "
  "không sách giáo khoa nào giải thích trọn vẹn."),
(2026,"de12",2):("Developing technology for rockets also produced "
  "materials now used in hospitals.",
  "Phát triển công nghệ cho tên lửa còn tạo ra vật liệu nay dùng "
  "trong bệnh viện."),
(2026,"de12",3):("Spending on prestige projects is not justified "
  "while basic services lack funding.",
  "Chi tiêu cho dự án phô trương là không chính đáng khi dịch vụ "
  "cơ bản thiếu kinh phí."),
(2026,"de12",4):("Critics argue there are more beneficial ways to "
  "use the same budget on Earth.",
  "Người phê phán cho rằng có những cách có lợi hơn để dùng cùng "
  "ngân sách trên Trái Đất."),
(2026,"de13",4):("Meaningful consent requires a clear choice, not a "
  "pre-ticked box.",
  "Sự đồng ý thực chất đòi hỏi lựa chọn rõ ràng, không phải ô đã "
  "đánh dấu sẵn."),
(2026,"de13",11):("Banking and shopping are everyday activities that "
  "now leave digital records.",
  "Ngân hàng và mua sắm là hoạt động hằng ngày nay để lại hồ sơ số."),
(2026,"de14",4):("Deeper context explains why a ritual matters, not "
  "only how it looks.",
  "Bối cảnh sâu hơn giải thích vì sao một nghi lễ quan trọng, "
  "không chỉ nó trông ra sao."),
(2026,"de14",5):("Letters from several regions give a wider range "
  "of perspectives than one film.",
  "Thư từ nhiều vùng cho phạm vi góc nhìn rộng hơn một bộ phim."),
(2026,"de14",7):("Film captures everyday life in markets, kitchens "
  "and streets as it happens.",
  "Phim ghi lại đời sống hằng ngày ở chợ, bếp và đường phố khi nó "
  "diễn ra."),
(2026,"de14",10):("Selected visual recordings may omit the poverty "
  "that written reports describe.",
  "Các bản ghi hình được chọn lọc có thể bỏ sót cảnh nghèo mà báo "
  "cáo viết mô tả."),
(2026,"de15",3):("Tourist travel accounts for most long-distance "
  "leisure flights.",
  "Du lịch chiếm phần lớn các chuyến bay giải trí đường dài."),
(2026,"de15",4):("Short flights should be discouraged where a fast "
  "train offers the same journey.",
  "Chuyến bay ngắn không nên được khuyến khích nơi tàu nhanh cung "
  "cấp cùng hành trình."),
(2026,"de15",5):("Limiting car use in city centres can cut "
  "congestion without banning essential journeys.",
  "Hạn chế sử dụng ô tô ở trung tâm thành phố có thể giảm tắc "
  "nghẽn mà không cấm các chuyến đi thiết yếu."),
(2026,"de16",6):("Sustained thought is harder when a game interrupts "
  "a child every few minutes.",
  "Tư duy bền bỉ khó hơn khi trò chơi ngắt quãng trẻ vài phút một "
  "lần."),
(2026,"de16",8):("Educational content can teach vocabulary when "
  "adults discuss it with children.",
  "Nội dung giáo dục có thể dạy từ vựng khi người lớn thảo luận "
  "cùng trẻ."),
(2026,"de16",11):("An unbalanced routine of screens, little sleep "
  "and no exercise harms learning.",
  "Nếp sinh hoạt mất cân bằng gồm màn hình, ít ngủ và không vận "
  "động gây hại cho việc học."),
(2026,"de16",5):("Concentration improves after sleep and regular "
  "physical activity.",
  "Sự tập trung cải thiện sau giấc ngủ và vận động thể chất đều đặn."),
(2026,"de16",9):("Reasoning skills grow when children explain why an "
  "answer is correct.",
  "Kỹ năng lập luận phát triển khi trẻ giải thích vì sao một đáp "
  "án đúng."),
(2026,"de17",9):("A fragile peace can collapse after one border "
  "incident if leaders stop talking.",
  "Một nền hòa bình mong manh có thể sụp đổ sau một sự cố biên "
  "giới nếu lãnh đạo ngừng đối thoại."),
(2026,"de17",8):("Floods and epidemics require a timely response "
  "from neighbouring governments.",
  "Lũ lụt và dịch bệnh đòi hỏi phản ứng kịp thời từ các chính phủ "
  "láng giềng."),
(2026,"de17",10):("For small states, national survival may depend on "
  "alliances with larger neighbours.",
  "Với các quốc gia nhỏ, sự tồn vong quốc gia có thể phụ thuộc "
  "vào liên minh với nước láng giềng lớn hơn."),
(2026,"de17",4):("Collective action on climate change requires "
  "countries to cut emissions together.",
  "Hành động tập thể về biến đổi khí hậu đòi hỏi các nước cùng "
  "cắt giảm phát thải."),
(2026,"de18",2):("Young people are especially sensitive to approval "
  "from their friends.",
  "Người trẻ đặc biệt nhạy cảm với sự chấp thuận của bạn bè."),
(2026,"de18",5):("Positive habits such as regular exercise can "
  "spread through a friendship group.",
  "Thói quen tích cực như tập thể dục đều đặn có thể lan qua một "
  "nhóm bạn."),
(2026,"de18",6):("Harmful risks include drinking to impress others "
  "at a party.",
  "Rủi ro gây hại gồm uống rượu để gây ấn tượng với người khác tại "
  "bữa tiệc."),
(2026,"de18",7):("Using your own judgement means checking facts "
  "before copying a friend.",
  "Dùng phán đoán của bản thân nghĩa là kiểm chứng sự thật trước "
  "khi bắt chước bạn bè."),
(2026,"de18",9):("Constructive expectations from coaches can raise "
  "effort without humiliating players.",
  "Kỳ vọng mang tính xây dựng từ huấn luyện viên có thể nâng nỗ "
  "lực mà không làm cầu thủ xấu hổ."),
(2026,"de19",4):("Cultural exchange can have positive effects on "
  "tourism and language learning.",
  "Giao lưu văn hóa có thể có tác động tích cực tới du lịch và "
  "học ngôn ngữ."),
(2026,"de19",7):("Local producers may lose shelf space when global "
  "brands enter a market.",
  "Nhà sản xuất địa phương có thể mất không gian kệ hàng khi "
  "thương hiệu toàn cầu vào thị trường."),
(2026,"de19",9):("Global platforms can displace local alternatives "
  "by offering free services at scale.",
  "Nền tảng toàn cầu có thể đẩy lùi lựa chọn địa phương bằng dịch "
  "vụ miễn phí quy mô lớn."),
(2026,"de20",2):("Locally produced food travels shorter distances "
  "to reach shops.",
  "Thực phẩm sản xuất tại địa phương di chuyển quãng đường ngắn "
  "hơn để tới cửa hàng."),
(2026,"de20",6):("Imported fruit offers greater variety during the "
  "local winter.",
  "Trái cây nhập khẩu mang lại sự đa dạng lớn hơn trong mùa đông "
  "địa phương."),
(2026,"de20",9):("Better local distribution helps small farms reach "
  "city supermarkets.",
  "Phân phối địa phương tốt hơn giúp trang trại nhỏ tiếp cận siêu "
  "thị thành phố."),
(2026,"de22",9):("Personal autonomy includes deciding who may read "
  "your messages.",
  "Quyền tự chủ cá nhân gồm việc quyết định ai được đọc tin nhắn "
  "của bạn."),
}
VOCAB_EXAMPLES.update({
(2026,"de121",8):("Students trace evidence back to its source "
  "before accepting a claim.",
  "Học sinh lần theo bằng chứng tới nguồn của nó trước khi chấp "
  "nhận một tuyên bố."),
(2026,"de121",9):("To assess an argument, check whether its evidence "
  "supports its conclusion.",
  "Để đánh giá một lập luận, hãy kiểm tra bằng chứng có hỗ trợ kết "
  "luận của nó hay không."),
(2026,"de121",5):("Immediate feedback helps learners correct a "
  "misunderstanding before it hardens.",
  "Phản hồi ngay lập tức giúp người học sửa hiểu lầm trước khi nó "
  "cứng lại."),
(2026,"de121",10):("Book-based teaching still suits subjects that "
  "require long, careful reading.",
  "Giảng dạy dựa vào sách vẫn phù hợp với môn học đòi hỏi đọc dài "
  "và cẩn thận."),
(2026,"de121",11):("Readers control pace when they can pause and "
  "reread a difficult paragraph.",
  "Người đọc kiểm soát tốc độ khi có thể dừng lại và đọc lại đoạn "
  "khó."),
(2026,"de122",8):("Private funding can speed up a launch but may "
  "demand quick commercial returns.",
  "Nguồn tài trợ tư nhân có thể tăng tốc một vụ phóng nhưng có thể "
  "đòi lợi nhuận thương mại nhanh."),
(2026,"de122",9):("Technological innovation in batteries lowered the "
  "cost of reusable rockets.",
  "Đổi mới công nghệ pin đã hạ chi phí tên lửa tái sử dụng."),
(2026,"de123",2):("Living standards rose as clean water and "
  "electricity reached rural homes.",
  "Mức sống tăng khi nước sạch và điện tới các hộ nông thôn."),
(2026,"de123",7):("A broader tax base lets governments fund services "
  "without raising rates sharply.",
  "Cơ sở thuế rộng hơn giúp chính phủ tài trợ dịch vụ mà không "
  "tăng thuế suất mạnh."),
(2026,"de123",11):("Essential appliances such as refrigerators are "
  "no longer luxuries for most households.",
  "Thiết bị gia dụng thiết yếu như tủ lạnh không còn là xa xỉ với "
  "hầu hết hộ gia đình."),
(2026,"de124",7):("A connected network of cycle lanes lets riders "
  "cross the city without mixing with fast traffic.",
  "Mạng lưới kết nối liên thông của làn xe đạp giúp người đi xe "
  "băng qua thành phố mà không trộn với giao thông nhanh."),
(2026,"de124",11):("Each destination on the route needs safe parking "
  "for bicycles.",
  "Mỗi điểm đến trên tuyến cần chỗ gửi xe đạp an toàn."),
(2026,"de124",10):("A safe cycle journey should not require riding "
  "through a motorway interchange.",
  "Một hành trình bằng xe đạp an toàn không nên đòi hỏi đi qua nút "
  "giao cao tốc."),
(2026,"de124",9):("Routine trips to school and shops are the "
  "journeys cycling policy should serve first.",
  "Các chuyến đi thường ngày tới trường và cửa hàng là hành trình "
  "chính sách xe đạp nên phục vụ trước."),
(2026,"de125",3):("Ordinary tasks such as shopping become harder "
  "when buses stop running.",
  "Việc thường ngày như mua sắm trở nên khó hơn khi xe buýt ngừng "
  "chạy."),
(2026,"de125",10):("Social visits keep older people connected to "
  "friends and neighbours.",
  "Các cuộc thăm viếng xã hội giữ người cao tuổi kết nối với bạn "
  "bè và hàng xóm."),
(2026,"de125",6):("Good transport helps older people retain "
  "independence instead of relying on relatives.",
  "Giao thông tốt giúp người cao tuổi giữ được sự độc lập thay vì "
  "dựa vào người thân."),
(2026,"de125",11):("Strong family relationships can buffer the "
  "effects of loneliness in old age.",
  "Quan hệ gia đình bền chặt có thể giảm tác động của cô đơn khi "
  "về già."),
(2026,"de126",9):("Public policy can require companies to report "
  "their emissions honestly.",
  "Chính sách công có thể yêu cầu công ty báo cáo phát thải trung "
  "thực."),
(2026,"de126",5):("Cutting emissions requires cleaner energy as well "
  "as more efficient factories.",
  "Cắt giảm phát thải đòi hỏi năng lượng sạch hơn cùng nhà máy "
  "hiệu quả hơn."),
(2026,"de126",8):("Shelf space in supermarkets is limited, so small "
  "producers struggle to be stocked.",
  "Không gian kệ hàng trong siêu thị có hạn, nên nhà sản xuất nhỏ "
  "khó được bày bán."),
(2026,"de127",2):("Universal free tuition removes fees but not the "
  "cost of rent and food.",
  "Miễn học phí cho mọi sinh viên loại bỏ học phí nhưng không loại "
  "bỏ chi phí thuê nhà và ăn uống."),
(2026,"de127",4):("Low-income families may still fear debt even "
  "when tuition is free.",
  "Gia đình thu nhập thấp vẫn có thể sợ nợ ngay cả khi học phí "
  "miễn phí."),
(2026,"de127",11):("Living-cost support matters as much as free "
  "tuition for poor students.",
  "Hỗ trợ chi phí sinh hoạt quan trọng ngang miễn học phí đối với "
  "sinh viên nghèo."),
(2026,"de128",4):("Monitored settings such as stations allow staff "
  "to respond quickly to incidents.",
  "Môi trường có giám sát như nhà ga giúp nhân viên phản ứng nhanh "
  "với sự cố."),
(2026,"de128",5):("Biometric security uses fingerprints or faces "
  "instead of passwords.",
  "Bảo mật sinh trắc học dùng vân tay hoặc khuôn mặt thay mật khẩu."),
(2026,"de128",6):("Data analysis can reveal crime patterns that "
  "individual reports hide.",
  "Phân tích dữ liệu có thể cho thấy mô hình tội phạm mà báo cáo "
  "riêng lẻ che giấu."),
(2026,"de128",8):("Identity theft lets criminals open accounts in "
  "another person's name.",
  "Đánh cắp danh tính giúp tội phạm mở tài khoản dưới tên người "
  "khác."),
(2026,"de128",9):("Ransomware locks hospital files until a payment "
  "is made.",
  "Mã độc tống tiền khóa hồ sơ bệnh viện cho tới khi tiền được trả."),
(2026,"de129",2):("Independent businesses give a street variety that "
  "chains rarely match.",
  "Doanh nghiệp độc lập mang lại cho con phố sự đa dạng mà chuỗi "
  "hiếm khi sánh được."),
(2026,"de129",6):("Consumer habits change when familiar brands are "
  "available everywhere.",
  "Thói quen tiêu dùng thay đổi khi thương hiệu quen thuộc có mặt "
  "khắp nơi."),
(2026,"de129",5):("Supply systems deliver the same products to "
  "branches in many countries.",
  "Hệ thống cung ứng giao cùng sản phẩm tới chi nhánh ở nhiều nước."),
(2026,"de129",8):("Chain outlets can undercut a distinctive market "
  "by selling similar goods more cheaply.",
  "Cửa hàng thuộc chuỗi có thể cạnh tranh với khu chợ đặc trưng "
  "bằng cách bán hàng tương tự rẻ hơn."),
(2026,"de129",11):("Local distinctiveness survives where residents "
  "support independent shops and festivals.",
  "Nét riêng địa phương tồn tại nơi cư dân ủng hộ cửa hàng độc "
  "lập và lễ hội."),
(2026,"de130",9):("Actors inhabit a perspective different from their "
  "own when they play a role.",
  "Diễn viên sống trong góc nhìn khác của mình khi đóng một vai."),
(2026,"de130",10):("In the trial scene, values were at stake that "
  "money could not settle.",
  "Trong cảnh xét xử, các giá trị đang bị đặt lên bàn cân mà tiền "
  "không thể giải quyết."),
(2026,"de131",5):("Smoking cessation programmes combine counselling "
  "with nicotine replacement.",
  "Chương trình bỏ thuốc lá kết hợp tư vấn với liệu pháp thay thế "
  "nicotine."),
(2026,"de131",6):("Balanced nutrition supports recovery after "
  "illness as well as everyday health.",
  "Dinh dưỡng cân bằng hỗ trợ hồi phục sau bệnh cũng như sức khỏe "
  "hằng ngày."),
(2026,"de132",2):("Hunger and poverty persist where growth bypasses "
  "rural communities.",
  "Đói và nghèo vẫn tồn tại nơi tăng trưởng bỏ qua cộng đồng nông "
  "thôn."),
(2026,"de132",4):("Basic services such as clinics depend on steady "
  "tax revenue.",
  "Dịch vụ cơ bản như phòng khám phụ thuộc vào doanh thu thuế ổn "
  "định."),
(2026,"de132",7):("Land conversion for plantations can destroy "
  "forest that stored carbon.",
  "Chuyển đổi đất cho đồn điền có thể phá rừng từng lưu trữ carbon."),
(2026,"de132",9):("Fishing livelihoods collapse when stocks are "
  "exhausted.",
  "Sinh kế nghề cá sụp đổ khi nguồn cá cạn kiệt."),
(2026,"de132",11):("Irregular earnings make it hard for seasonal "
  "workers to plan or borrow.",
  "Thu nhập không đều khiến lao động thời vụ khó lập kế hoạch hay "
  "vay tiền."),
(2026,"de133",3):("Television programmes from abroad can introduce "
  "viewers to unfamiliar customs.",
  "Chương trình truyền hình nước ngoài có thể giới thiệu cho khán "
  "giả phong tục xa lạ."),
(2026,"de133",6):("Local filmmakers tell stories that global studios "
  "overlook.",
  "Nhà làm phim địa phương kể những câu chuyện mà hãng phim toàn "
  "cầu bỏ qua."),
(2026,"de133",8):("A culturally specific work may need subtitles "
  "and context for foreign audiences.",
  "Một tác phẩm đặc thù văn hóa có thể cần phụ đề và bối cảnh cho "
  "khán giả nước ngoài."),
(2026,"de134",8):("Paid recommendations should be labelled so "
  "viewers know money changed hands.",
  "Giới thiệu được trả tiền nên được ghi nhãn để khán giả biết "
  "tiền đã được trả."),
(2026,"de134",9):("Independent advice helps consumers compare "
  "products without sales pressure.",
  "Lời khuyên độc lập giúp người tiêu dùng so sánh sản phẩm mà "
  "không chịu áp lực bán hàng."),
(2026,"de134",6):("Consumers verify claims by checking reviews and "
  "official specifications.",
  "Người tiêu dùng kiểm chứng tuyên bố bằng cách xem đánh giá và "
  "thông số chính thức."),
(2026,"de134",10):("Real value depends on durability, not only on a "
  "discounted price.",
  "Giá trị thực phụ thuộc vào độ bền, không chỉ giá đã giảm."),
(2026,"de135",4):("Supervised practice is essential for nursing "
  "students before they treat patients alone.",
  "Thực hành có giám sát là thiết yếu cho sinh viên điều dưỡng "
  "trước khi họ điều trị bệnh nhân một mình."),
(2026,"de135",7):("Online courses remove daily commuting for "
  "students who live far from campus.",
  "Khóa học trực tuyến loại bỏ đi lại hằng ngày cho sinh viên sống "
  "xa trường."),
(2026,"de135",8):("Relocation for university can cost more than the "
  "tuition itself.",
  "Việc chuyển nơi ở để học đại học có thể tốn hơn chính học phí."),
(2026,"de135",10):("Close feedback on drafts helps online students "
  "improve quickly.",
  "Phản hồi sát sao về bản thảo giúp sinh viên trực tuyến tiến bộ "
  "nhanh."),
(2026,"de136",4):("Social feeds show posts chosen to keep users "
  "scrolling.",
  "Bảng tin mạng xã hội hiển thị bài viết được chọn để giữ người "
  "dùng cuộn tiếp."),
(2026,"de136",7):("Verified reporting checks facts with named "
  "sources before publication.",
  "Đưa tin đã kiểm chứng kiểm tra sự thật với nguồn được nêu tên "
  "trước khi xuất bản."),
(2026,"de136",11):("Well-sourced reporting lets readers judge "
  "evidence for themselves.",
  "Đưa tin có nguồn tốt giúp độc giả tự đánh giá bằng chứng."),
(2026,"de137",10):("Global sameness grows when every high street "
  "has the same chains.",
  "Sự đồng nhất toàn cầu tăng khi mọi phố chính đều có cùng các "
  "chuỗi cửa hàng."),
(2026,"de137",11):("Distinctive small businesses attract visitors "
  "who want local products.",
  "Doanh nghiệp nhỏ đặc trưng thu hút khách muốn sản phẩm địa "
  "phương."),
(2026,"de137",7):("A loyal customer base can keep an independent "
  "shop alive.",
  "Tệp khách hàng trung thành có thể giữ một cửa hàng độc lập tồn "
  "tại."),
(2026,"de138",10):("Careful guidance helps students distinguish "
  "reporting from opinion.",
  "Sự hướng dẫn cẩn thận giúp học sinh phân biệt đưa tin với quan "
  "điểm."),
(2026,"de138",4):("Global awareness grows when students follow "
  "events beyond their own country.",
  "Nhận thức toàn cầu phát triển khi học sinh theo dõi sự kiện "
  "ngoài nước mình."),
(2026,"de138",9):("Good teaching can broaden students’ horizons "
  "without adding a separate subject.",
  "Giảng dạy tốt có thể mở rộng tầm nhìn của học sinh mà không "
  "thêm môn học riêng."),
(2026,"de138",8):("Memorised headlines fade quickly when students "
  "do not understand the story.",
  "Tiêu đề học thuộc lòng phai nhanh khi học sinh không hiểu câu "
  "chuyện."),
(2026,"de139",8):("Autonomy grows when students choose how to "
  "organise their revision.",
  "Sự tự chủ phát triển khi học sinh chọn cách sắp xếp việc ôn tập."),
(2026,"de139",11):("Lasting motivation comes from interest, not only "
  "from fear of disappointing parents.",
  "Động lực bền vững đến từ hứng thú, không chỉ nỗi sợ làm cha mẹ "
  "thất vọng."),
(2026,"de139",5):("Visible comparisons of grades can embarrass "
  "students who progress slowly.",
  "Sự so sánh dễ thấy về điểm số có thể làm học sinh tiến bộ chậm "
  "xấu hổ."),
(2026,"de139",7):("Pressure can damage mental health even in high-"
  "achieving students.",
  "Áp lực có thể gây hại sức khỏe tâm thần ngay cả ở học sinh "
  "thành tích cao."),
(2026,"de140",5):("Collective purposes include public health and "
  "safe streets, not only private success.",
  "Mục đích tập thể gồm sức khỏe công cộng và đường phố an toàn, "
  "không chỉ thành công cá nhân."),
(2026,"de140",4):("Occupational skills let graduates earn a living "
  "in a chosen trade.",
  "Kỹ năng nghề nghiệp giúp người tốt nghiệp kiếm sống bằng nghề "
  "đã chọn."),
(2026,"de140",11):("Interest in a subject helps students sustain "
  "effort through difficult terms.",
  "Hứng thú với môn học giúp học sinh duy trì nỗ lực qua những học "
  "kỳ khó."),
# cross-prompt twins: differentiate the second occurrence
(2026,"de54",4):("Densely populated districts need parks within "
  "walking distance of flats.",
  "Khu vực đông dân cần công viên trong khoảng cách đi bộ từ căn hộ."),
(2026,"de110",0):("Online news updates throughout the day, unlike a "
  "printed morning paper.",
  "Tin tức trực tuyến cập nhật suốt ngày, khác với báo in buổi sáng."),
(2026,"de110",2):("Unverified information spreads fastest during a "
  "crisis, before officials confirm facts.",
  "Thông tin chưa kiểm chứng lan nhanh nhất trong khủng hoảng, "
  "trước khi cơ quan chức năng xác nhận sự thật."),
(2026,"de45",6):("Library opening hours should reflect local demand "
  "from students and shift workers.",
  "Giờ mở cửa thư viện nên phản ánh nhu cầu địa phương từ học sinh "
  "và người làm ca."),
(2026,"de118",11):("A mixed urban form combines dense centres with "
  "lower-rise residential districts.",
  "Hình thái đô thị hỗn hợp kết hợp trung tâm mật độ cao với khu "
  "dân cư thấp tầng."),
(2026,"de153",2):("Free school transport can reduce barriers to "
  "attendance for rural children.",
  "Đưa đón học sinh miễn phí có thể giảm rào cản tới trường cho "
  "trẻ nông thôn."),
(2026,"de55",9):("Unchecked ambition in business can lead managers "
  "to hide losses from investors.",
  "Tham vọng không kiểm soát trong kinh doanh có thể khiến quản lý "
  "giấu lỗ với nhà đầu tư."),
(2026,"de51",6):("Longer schooling can raise attainment when "
  "teaching quality is high.",
  "Học lâu hơn có thể nâng thành tích học tập khi chất lượng giảng "
  "dạy cao."),
# near-duplicate VI pair
(2026,"de44",1):("Brand awareness grows when shoppers recognise a "
  "logo without reading the name.",
  "Mức độ nhận biết thương hiệu tăng khi người mua nhận ra logo mà "
  "không cần đọc tên."),
})

for (year, de, idx), (en, vi) in VOCAB_EXAMPLES.items():
    _term = PROMPTS[(year, de)]["tab2_vocabulary"][idx]["term"]
    assert _term.lower() in en.lower(), (year, de, idx, _term, en)
    vocab(year, de, idx, en=en, vi=vi)

# Explicit frames/words for representative records edited above
# (auto keyphrase replacement can pick a fragment).
EXPLICIT_FRAMES = [
    (2025, "de24", "default", "body1", "primary", "b1s3",
     "[Nhà cung cấp] aggressively market [phẫu thuật thẩm mỹ] as a "
     "quick solution to [sự tự ti], which can lead [khán giả] to "
     "underestimate [mức cân nhắc cần thiết].",
     ["aggressively market cosmetic surgery", "quick solution"]),
    (2025, "de24", "default", "body1", "primary", "b1s4",
     "Repeated marketing can make [ca phẫu thuật] seem routine and "
     "low-risk, lowering the psychological barrier to undergoing "
     "surgery.",
     ["seem routine and low-risk", "psychological barrier"]),
    (2025, "de24", "default", "body2", "primary", "b2s1",
     "However, I regard this trend as largely negative because of "
     "[rủi ro phẫu thuật] and the potential to prolong "
     "dissatisfaction with appearance.",
     ["largely negative", "surgical risks"]),
    (2025, "de24", "default", "body2", "primary", "b2s5",
     "A person who undergoes [phẫu thuật lặp lại] may remain "
     "dissatisfied if the underlying concern is psychological "
     "rather than physical.",
     ["undergoes repeated operations", "remain dissatisfied"]),
    (2025, "de17", "completely_disagree", "body2",
     "g7_n24_de17_completely_disagree_body2_primary_bridge", "b2s1",
     "Voluntary provision by [doanh nghiệp] is an unreliable basis "
     "for [dịch vụ công], because a sponsor can reduce or withdraw "
     "support when [ưu tiên] change.",
     ["Voluntary provision", "withdraw support"]),
    (2025, "de17", "completely_disagree", "body2",
     "g7_n24_de17_completely_disagree_body2_primary_bridge", "b2s3",
     "Expecting [doanh nghiệp] to provide [cơ sở] ties access to "
     "[nơi doanh nghiệp có lãi đặt trụ sở], not to [nơi cư dân cần "
     "nhất].",
     ["ties access to", "need them most"]),
    (2025, "de57", "agree", "body1", "primary", "b1s1",
     "Responsibility for [vấn đề môi trường] should rest with "
     "[một tổ chức quốc tế duy nhất] rather than with [từng chính "
     "phủ quốc gia], because [vấn đề xuyên biên giới] need one body "
     "to coordinate action.",
     ["single international organisation",
      "rather than with each national government"]),
    (2025, "de57", "agree", "conclusion", None, "conclusion",
     "Because [vấn đề môi trường] cross national borders, "
     "responsibility should rest with [một tổ chức quốc tế] rather "
     "than [từng chính phủ quốc gia], since one body can coordinate "
     "[tiêu chuẩn chung, tài chính và hành động tập thể].",
     ["rather than each national government", "one body"]),
    (2025, "de78", "largely_agree", "intro", None, "intro2",
     "While [giao tiếp số] can supplement meetings, I largely agree "
     "that people are losing the ability to communicate face to "
     "face, because screen-based exchanges replace [cơ hội luyện "
     "tập hằng ngày].",
     ["losing the ability", "face to face"]),
    (2025, "de78", "largely_agree", "conclusion", None, "conclusion",
     "I largely agree that people are losing the ability to "
     "communicate face to face as [trao đổi qua thiết bị] displace "
     "[cơ hội luyện tập hằng ngày]; this is a general trend, even "
     "though [ngoại lệ].",
     ["losing the ability", "general trend"]),
    (2025, "de101", "default", "body1", "primary", "b1s1",
     "How hard people work is shaped by [mục tiêu cá nhân], [áp "
     "lực tài chính] and [kỳ vọng gia đình].",
     ["How hard people work", "family expectations"]),
    (2025, "de107", "default", "intro", None, "intro2",
     "[Vấn đề nhà ở và việc làm của người trẻ]; governments should "
     "therefore expand [nhà ở trợ giá] and create [việc làm ổn định "
     "hơn] through [đào tạo và chương trình thanh niên].",
     ["subsidised housing", "youth employment programmes"]),
    (2025, "de43", "integrated", "intro", None, "intro2",
     "Cities should use a mixed urban form: [mật độ cao quanh đầu "
     "mối giao thông/việc làm], while [khu thấp tầng] remain "
     "appropriate where [quỹ đất và dịch vụ hiện có hỗ trợ nhà ở "
     "phân tán].",
     ["mixed urban form", "without long car journeys"]),
    (2026, "de27", "completely_disagree", "intro", None, "intro2",
     "I completely disagree that [công ty lớn] should provide [cơ "
     "sở] for [cộng đồng]: even voluntary provision makes access "
     "depend on [ưu tiên của nhà tài trợ], whereas [trách nhiệm "
     "chính quyền].",
     ["even voluntary provision", "government responsibility"]),
]
for year, de, stance, section, route, slot, frame, words in \
        EXPLICIT_FRAMES:
    set_rec(year, de, stance, section, route, slot,
            structure=frame, words=words)
    bump("explicit_frames")

# =====================================================================
# TAB3 frame DATA exact + corpus (dup words, meta, cue fragments)
# =====================================================================
def set_structure(year, de, stance, section, route, slot, structure,
                  words=None):
    set_rec(year, de, stance, section, route, slot,
            structure=structure, words=words)
    bump("tab3_frames")


set_structure(2025, "de81", "integrated", "intro", None, "intro2",
              "Governments should combine [trợ giá thực phẩm lành "
              "mạnh] with [thuế có mục tiêu], using [doanh thu thuế] "
              "to help [người thu nhập thấp] afford [trái cây và rau].")
set_structure(2025, "de49", "view_a_stronger", "body2", "primary",
              "b2s5",
              "For example, a selective school can set [môn học] work "
              "at a demanding level for [học sinh được nhận], while a "
              "pupil whose attainment rises later can still transfer "
              "in after reassessment.")
for route in ("primary", "alternative"):
    set_structure(2026, "de153", "view_a_stronger", "body2", route,
                  "b2s1",
                  "I believe [giao thông học đường do chính phủ tổ "
                  "chức] can reduce barriers to attendance created by "
                  "income and location.")
set_structure(2026, "de95", "largely_agree", "body1", "primary",
              "b1_six_p_branch",
              "A new repair shop may advertise that it fixes [thiết "
              "bị] for which customers previously had to travel to "
              "[nơi khác].")
for stance in SRC[2025]["de113"]["stances"]:
    set_structure(2025, "de113", stance, "intro", None, "intro1",
                  "Spending public money on [dự phòng] is more "
                  "important than spending it on [điều trị].")
set_structure(2025, "de113", "completely_agree", "body1", "primary",
              "b1s4",
              "[Dự phòng] is therefore the more important use of "
              "public money, even when [chiến dịch dự phòng] is cheap.")
# chronic route frames mirror the sentence structure
for slot, frame in (
        ("b2g7_n18_de113_completely_disagree_b2_113_chronic1_s3",
         "[Dự phòng] while treatment is rationed cannot be more "
         "important than [nghĩa vụ của nhà nước]."),
        ("b2g7_n18_de113_completely_disagree_b2_113_chronic1_s5",
         "A general [chiến dịch] is less important than clearing "
         "[danh sách chờ] that leave identifiable patients in pain.")):
    for route, slots in SRC[2025]["de113"]["stances"][
            "completely_disagree"]["body2"].items():
        if slot in slots:
            set_structure(2025, "de113", "completely_disagree",
                          "body2", route, slot, frame)
# duplicated predicate / bracket duplication
for stance in ("view_b_stronger", "integrated"):
    set_structure(2026, "de138", stance, "body1", "primary", "b1s1",
                  "Supporters of teaching international news argue "
                  "that [việc học tin tức quốc tế] can bring "
                  "significant benefits and broaden students' "
                  "horizons.",
                  words=["learning international news",
                         "bring significant benefits"])
    set_structure(2026, "de138", stance, "body1", "primary", "b1s2",
                  "We live in a highly connected world where [sự "
                  "kiện toàn cầu] directly affect local life.",
                  words=["highly connected world",
                         "directly affect local life"])
set_structure(2026, "de127", "completely_agree", "body2", "primary",
              "b2s2",
              "High fees deter some [sinh viên đủ điều kiện học "
              "thuật] who cannot borrow or rely on family support.",
              words=["academically qualified students", "cannot borrow"])
# academic-only duplications: touch so sync overwrites with source
for stance in ("view_b_stronger", "integrated"):
    r = rec(2025, "de89", stance, "body2", "primary", "b2s5")
    set_structure(2025, "de89", stance, "body2", "primary", "b2s5",
                  r["structure"])
r = rec(2025, "de47", "integrated", "body1", "primary", "b1s1")
set_structure(2025, "de47", "integrated", "body1", "primary", "b1s1",
              r["structure"])
r = rec(2025, "de60", "disagree", "intro", None, "intro2")
set_structure(2025, "de60", "disagree", "intro", None, "intro2",
              r["structure"])
r = rec(2026, "de150", "view_b_stronger", "intro", None, "intro2")
set_structure(2026, "de150", "view_b_stronger", "intro", None,
              "intro2", r["structure"])
set_structure(2026, "de25", "largely_agree", "conclusion", None,
              "conclusion",
              "Câu 1: I largely agree that [mọi người nên ăn chay]. "
              "Câu 2: Where [điều kiện tiếp cận thực phẩm], [khả năng "
              "ăn tốt không thịt]; only [ngoại lệ y tế/tiếp cận] "
              "justify an exception.",
              words=["should be vegetarian",
                     "genuine medical or access barriers"])
set_structure(2025, "de61", "largely_agree", "body2", "primary",
              "b2s4",
              "Over time, [sự mất động lực và bản sắc] can damage "
              "both [hiệu quả công việc] and [quan hệ ngoài công "
              "việc].")
set_structure(2025, "de61", "largely_disagree", "body1", "primary",
              "b1s4",
              "Over time, [sự mất động lực và bản sắc] can damage "
              "both [hiệu quả công việc] and [quan hệ ngoài công "
              "việc].")
set_structure(2026, "de138", "integrated", "conclusion", None,
              "conclusion",
              "On balance, schools can build global awareness "
              "without sacrificing core learning by embedding [tin "
              "tức quốc tế] within existing subjects rather than "
              "creating a separate course.")
# de31 view_b: cue fragments -> frames mirroring each sentence
DE31_FRAMES = {
    "b2s1": "[Nhóm người] are unsuitable for [vai trò bình đẳng] "
            "because [vai trò không thể chia trước thành nhiệm vụ an "
            "toàn và nhiệm vụ cực đoan].",
    "b2s2": "[Kiểm tra tuyển chọn] cannot remove this problem, "
            "because [đạt một bài kiểm tra] does not show that "
            "[khả năng lặp lại nỗ lực trong điều kiện chiến đấu].",
    "b2_six_p_detail": "For example, [ứng viên] might [di chuyển "
            "đồng nghiệp bị thương] once in [bài tập sơ tán] yet be "
            "unable to repeat the effort later in [chiến dịch kéo "
            "dài].",
    "b2_six_p_result": "Because [chỉ huy] cannot guarantee that "
            "[những khoảnh khắc đó] will never arise, assigning "
            "[vai trò triển khai đầy đủ] would put [cá nhân và đơn "
            "vị] at risk.",
    "conclusion": "On balance, [quan điểm thứ hai] is stronger: "
            "[nhóm người] are unsuitable for [vai trò bình đẳng], "
            "because that role demands [hiệu suất thể chất bền bỉ, "
            "khó dự đoán], even though [nhiều nhiệm vụ phụ thuộc "
            "phán đoán và kỹ năng].",
}
for slot, frame in DE31_FRAMES.items():
    sv = SRC[2026]["de31"]["stances"]["view_b_stronger"]
    for section in ("intro", "body1", "body2", "conclusion"):
        v = sv.get(section, {})
        if section in ("intro", "conclusion"):
            if slot in v:
                set_structure(2026, "de31", "view_b_stronger", section,
                              None, slot, frame)
        else:
            for route, slots in v.items():
                if slot in slots:
                    set_structure(2026, "de31", "view_b_stronger",
                                  section, route, slot, frame)

# Corpus: strip learner meta parentheticals + cue fragments from
# source structures (academic synced below / exact frames above win
# for representative slots).
META_PAREN = re.compile(r"\s*\([^)]*(?:[A-Za-z≠])[^)]*\)\.?$")
CUE_SEG = re.compile(r"(?:;\s*|\s+Câu \d+:\s*)cue:\s*“[^”]*”\.?")
stripped_keys = set()
for year in (2025, 2026):
    for de, t in SRC[year].items():
        for sid, s in t["stances"].items():
            for stance, section, route, slot in all_records(year, de,
                                                            {sid}):
                r = rec(year, de, stance, section, route, slot)
                new = CUE_SEG.sub(".", r["structure"])
                new = re.sub(r"\.\.+", ".", new)
                if META_PAREN.search(new) and \
                        "Over time, that loss" not in new:
                    new = META_PAREN.sub(".", new)
                    new = re.sub(r"\.\.+", ".", new)
                if new != r["structure"]:
                    r["structure"] = new
                    stripped_keys.add((year, de, stance, section,
                                       route, slot))
                    bump("structure_meta_cue_strip")

# =====================================================================
# Sync academic slots/tab3 for touched representative records;
# position/label; tab4 pairs + explicit chains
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
    # only the route the academic slot represents syncs into it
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
        # en was edited in source; academic follows source (sync
        # requirement), recorded for the report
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

# Academic-only meta/dup cleanup where source was already clean but
# slot was not touched above (parenthetical meta in formula/slot).
for p in ACAD["prompts"]:
    for stance in p["stances"].values():
        for s in stance["slots"]:
            new = META_PAREN.sub(".", s["structure"])
            new = re.sub(r"\.\.+", ".", new)
            if new != s["structure"]:
                s["structure"] = new
                bump("academic_meta_strip")
        for t in stance["tab3_sentence_structure"]:
            slot = next((s for s in stance["slots"]
                         if s["slot"] == t["slot"]), None)
            if slot and t["formula"] != slot["structure"]:
                # formula must equal slot structure (check.js guard);
                # slot structure is the cleaned source frame
                t["formula"] = slot["structure"]
                bump("tab3_formula_resync")
            if slot and t["example_en"] != slot["en"]:
                t["example_en"] = slot["en"]
                bump("tab3_example_resync")

# Representative records whose source frame was cue/meta-stripped
# adopt the (cleaner) academic slot frame, so source and academic
# agree without regressing generated frames to generic outlines.
for year, de, stance, section, route, slot in stripped_keys:
    acad_stance = PROMPTS[(year, de)]["stances"].get(stance)
    if not acad_stance:
        continue
    acad_slot = next((s for s in acad_stance["slots"]
                      if s["slot"] == slot), None)
    if not acad_slot:
        continue
    if section in ("body1", "body2") and \
            acad_slot.get("route") != route:
        continue
    r = rec(year, de, stance, section, route, slot)
    if r["structure"] != acad_slot["structure"]:
        r["structure"] = acad_slot["structure"]
        bump("stripped_rep_adopt_academic_frame")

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
for (year, de, stance, idx), chain in chain_edits.items():
    PROMPTS[(year, de)]["stances"][stance][
        "tab4_argument_chain"][idx] = chain

# Tab4 endpoints: intro/conclusion chain must end with the full
# intro2/conclusion proposition (two-part omission guard data).
def _norm(s):
    return re.sub(r"\s+", " ", s.strip().lower().rstrip("."))


LABEL_PREFIX = re.compile(
    r"^(quan điểm [ab] mạnh hơn|tích hợp hai phía|kết lại|nhìn "
    r"chung|tóm lại|xét tổng thể):\s*")
rebuilt = collections.Counter()
for p in ACAD["prompts"]:
    for stance in p["stances"].values():
        slots = {s["slot"]: s for s in stance["slots"]}
        chains = stance["tab4_argument_chain"]
        if not chains:
            continue
        if "intro2" in slots and "→" in chains[0]:
            head, seg = chains[0].rsplit("→", 1)
            seg_core = LABEL_PREFIX.sub("", _norm(seg))
            vi = _norm(slots["intro2"]["vi"])
            i = vi.find(seg_core)
            if i >= 0 and i + len(seg_core) < len(vi) - 3:
                full = slots["intro2"]["vi"].rstrip(".")
                full = full[0].lower() + full[1:]
                chains[0] = f"{head}→ {full}."
                rebuilt["intro"] += 1
        if "conclusion" in slots:
            m = re.match(r"^(Kết bài[^:]*: )(.*)$", chains[-1],
                         flags=re.S)
            if m:
                seg_core = LABEL_PREFIX.sub("", _norm(m.group(2)))
                vi = _norm(slots["conclusion"]["vi"])
                i = vi.find(seg_core)
                if i >= 0 and i + len(seg_core) < len(vi) - 3:
                    full = slots["conclusion"]["vi"].rstrip(".")
                    full = full[0].lower() + full[1:]
                    chains[-1] = f"{m.group(1)}{full}."
                    rebuilt["concl"] += 1
counts["tab4_intro_rebuilt"] = rebuilt["intro"]
counts["tab4_concl_rebuilt"] = rebuilt["concl"]

# Tab 4 stale abbreviated segments for edited stances.
TAB4_SUBS = [
 (2025, "de78", "largely_agree",
  "tôi phần lớn đồng ý rằng việc dùng thiết bị thay cho tương tác trực "
  "tiếp có thể làm suy giảm kỹ năng ở một số người do ít luyện đọc tín "
  "hiệu và phản hồi theo thời gian thực",
  "tôi phần lớn đồng ý rằng con người đang dần mất khả năng giao tiếp "
  "trực tiếp, vì trao đổi qua màn hình nay thay thế phần lớn cơ hội "
  "luyện đọc tín hiệu và phản hồi tức thì trong đời sống hằng ngày"),
 (2025, "de78", "largely_agree",
  "mọi người có thể giữ liên lạc với bạn bè hay đồng nghiệp ở xa mà "
  "không đánh mất thói quen gặp gỡ trực tiếp khi cần thiết",
  "bổ trợ này không thay thế việc luyện giao tiếp trực tiếp hằng ngày "
  "mà nhắn tin đã đẩy lùi đối với hầu hết mọi người"),
 (2025, "de101", "default",
  "khác biệt về mức độ chăm chỉ được định hình bởi động lực cá nhân → "
  "một số người được thúc đẩy bởi mục tiêu cá nhân rõ ràng như thăng "
  "tiến nghề nghiệp → mục tiêu cá nhân rõ ràng tạo cho nỗ lực thêm một "
  "mục đích cụ thể → kỳ vọng gia đình có thể tạo tác động tương tự, vì "
  "người được nuôi dạy để coi trọng thành tích hoặc hỗ trợ người thân "
  "có thể cảm thấy buộc phải tiếp tục làm việc ngay cả khi mệt mỏi → "
  "ví dụ, một nhân viên phấn đấu thăng chức đồng thời phụng dưỡng cha "
  "mẹ có thể học thêm sau giờ làm trong nhiều tháng, được thúc đẩy bởi "
  "cả mục tiêu cá nhân lẫn nghĩa vụ gia đình",
  "mức độ chăm chỉ được định hình bởi mục tiêu cá nhân, áp lực tài "
  "chính và kỳ vọng gia đình → mục tiêu rõ ràng như thăng tiến tạo mục "
  "đích cụ thể cho nỗ lực → áp lực tài chính buộc nhiều người nhận thêm "
  "việc hoặc học thêm để giữ thu nhập → kỳ vọng gia đình khiến người "
  "được nuôi dạy để coi trọng thành tích hoặc hỗ trợ người thân tiếp "
  "tục làm việc ngay cả khi mệt mỏi → ví dụ, một nhân viên phấn đấu "
  "thăng chức đồng thời phụng dưỡng cha mẹ có thể học thêm sau giờ làm "
  "trong nhiều tháng"),
 (2025, "de101", "default", "→ bạn bè và hạnh phúc cá nhân →",
  "→ chăm chỉ quá mức có thể lấy mất thời gian dành cho bạn bè và hạnh "
  "phúc cá nhân →"),
 (2026, "de27", "completely_disagree",
  "không nên đặt lên doanh nghiệp trách nhiệm vốn thuộc về chính quyền",
  "các công ty lớn không nên cung cấp cơ sở công cộng, kể cả tự nguyện, "
  "vì quyết định nơi cần tiện ích là việc của chính quyền"),
 (2026, "de27", "completely_disagree",
  "ngay cả giữa các công ty lớn, kỳ vọng cung cấp cũng tạo kết quả rất "
  "không đều, vì khả năng chi trả khác nhau rõ rệt giữa các doanh "
  "nghiệp → chỉ nhìn vào quy mô doanh nghiệp khó biết được họ có bao "
  "nhiêu nguồn lực cho nghĩa vụ mới → hai doanh nghiệp cùng được xếp "
  "loại lớn có thể có khả năng tài trợ cơ sở cộng đồng rất khác nhau → "
  "một bên có thể tuyển nhiều người nhưng biên lợi nhuận hẹp → buộc hai "
  "bên chi cùng mức có thể khiến doanh nghiệp thứ nhất còn ít tiền hơn "
  "để bảo trì thiết bị hoặc đào tạo nhân viên",
  "cung cấp tự nguyện là nền tảng không đáng tin cho dịch vụ công vì "
  "nhà tài trợ có thể giảm hoặc rút hỗ trợ khi ưu tiên thay đổi → cơ sở "
  "phụ thuộc thiện chí một doanh nghiệp có thể mất nhân viên, bảo dưỡng "
  "hoặc giờ mở cửa đúng lúc cư dân đã quen dựa vào nó → kỳ vọng doanh "
  "nghiệp cung cấp còn gắn khả năng tiếp cận với nơi doanh nghiệp có "
  "lãi đặt trụ sở, không phải nơi cư dân cần nhất → khu có ít nhà tuyển "
  "dụng lớn nhận được ít hơn dù nhu cầu lớn hơn"),
 (2025, "de43", "integrated",
  "quy hoạch nên dựa vào năng lực giao thông và dịch vụ địa phương: nhà "
  "cao tầng hợp lý hơn quanh các đầu mối kết nối tốt",
  "quy hoạch nên dựa vào năng lực giao thông và dịch vụ địa phương: mật "
  "độ cao quanh đầu mối giao thông/việc làm, thấp tầng và không gian mở "
  "nơi quỹ đất dồi dào và đường sá cùng dịch vụ hiện có hỗ trợ nhà ở "
  "phân tán mà không cần di chuyển ô tô dài"),
 (2025, "de24", "default",
  "một số cơ sở tích cực quảng bá thủ thuật thẩm mỹ như giải pháp nhanh "
  "cho sự tự ti → việc quảng bá lặp đi lặp lại có thể khiến các thủ "
  "thuật thẩm mỹ trở nên bình thường và có vẻ ít rủi ro",
  "một số cơ sở tích cực quảng bá phẫu thuật thẩm mỹ như giải pháp "
  "nhanh cho sự tự ti → việc quảng bá lặp đi lặp lại có thể khiến phẫu "
  "thuật thẩm mỹ trở nên bình thường và có vẻ ít rủi ro"),
 (2026, "de118", "integrated",
  "tích hợp hai phía: mật độ cao quanh đầu mối giao thông/việc làm, thấp "
  "tầng và không gian mở ở nơi khác; không chọn một hình thái cho toàn "
  "thành phố",
  "thành phố nên kết hợp nhiều dạng phát triển: mật độ cao quanh đầu mối "
  "giao thông/việc làm, thấp tầng và không gian mở nơi quỹ đất dồi dào "
  "và đường sá cùng dịch vụ hiện có hỗ trợ nhà ở phân tán mà không cần "
  "di chuyển ô tô dài"),
]
tab4_subs_applied = 0
for _y, _de, _sid, _old, _new in TAB4_SUBS:
    _chains = PROMPTS[(_y, _de)]["stances"][_sid][
        "tab4_argument_chain"]
    for _i, _c in enumerate(_chains):
        if _old in _c:
            _chains[_i] = _c.replace(_old, _new)
            tab4_subs_applied += 1
counts["tab4_segment_subs"] = tab4_subs_applied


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
