#!/usr/bin/env python3
"""Round-19 (audit round 13) BLOCKING + minor data fixes.

Scope: 2025/2026 source + academic-v2 (tab1/tab2/slots/tab3/tab4/
position/label/route_labels) + handwriting.json (sync only).
No language-lab.js/index/docs, no commit. check.js guards match.

2025: de58 b1 attribution/vi; de64 integrated allocation rules
unify; de48 ensure access all stances+tab1 P2+comparative;
de93 second proposition+can justified; de47 major paraphrase/
bodies; de25/de100 tab1 false notes/questions; de109 cause/time;
de113 public money. Minors extent/de92/de19/de31/de59/de63.
2026: de38 entertainment such as; de11 body2 safeguarding
develop/no exception; de97 outweigh weigh advantage+tab1 scope;
de98 can outweigh; de21 can impose; de65 must ensure conclusion.
Minors de6/de46 label/de52/de61/de122/de155/de84/de56/de89.
Tab2: de34 alternative energy pair/agreement warning condition,
de5 collaboration POS/condition, de50 electronic/digital
substitutable; minors home access/compulsory schooling/good
behaviour/global body/rigid ceiling/climate.
Alt: de29 structure meta/weighing; words truncated cues corpus
scan fix exact sampled; idea truncated; de32 brings agreement.
Idempotent: exact-match/phrase edits no-op once applied; corpus
rules (tab4 rebuild, truncated cue/idea, attestation, IPA) find
nothing on re-run.

Run: python3 fix/round19_blocking.py && python3 fix/cloze_assembly.py \
  && python3 fix/round3_exercises.py && python3 fix/round3b_frames.py \
  && python3 fix/round7_vocab_hints.py \
  && python3 fix/round10_tab3_data.py \
  && python3 fix/round15_blocking.py \
  && python3 fix/round16_blocking.py \
  && python3 fix/round17_blocking.py \
  && python3 fix/round18_blocking.py \
  && python3 fix/round19_blocking.py && node check.js
(round19 last so its propositions/tab3 data see final slot
sentences after cloze regeneration. Round8 omitted: it can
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
# 2025 BLOCKING
# =====================================================================
# de58 largely_disagree body1: concession sentence had no attribution
# ("should therefore report more") and vi was a different sentence.
replace_matching(
    2025, "de58",
    "The media should therefore report more positive news stories to help counter the psychological effects of a news cycle dominated by conflict, disaster and crime.",
    en="Supporters of more positive coverage argue that the media should report more positive news stories to help counter the psychological effects of a news cycle dominated by conflict, disaster and crime.",
    vi="Người ủng hộ tăng tin tích cực cho rằng truyền thông nên đưa thêm nhiều tin tích cực hơn để cân bằng tác động tâm lý của chu kỳ tin bị chi phối bởi xung đột, thảm họa và tội phạm.",
    idea="Nhượng bộ: người ủng hộ cho rằng thêm tin tích cực cân bằng tác động tâm lý",
    words=["Supporters of more positive coverage", "report more positive news stories"],
    stances={"largely_disagree"})
# de58 extent in conclusions.
replace_matching(
    2025, "de58",
    "Responsible journalism must report reality objectively, including difficult truths, even though more positive news could improve public morale.",
    en="I largely disagree that the media should report more positive news stories: responsible journalism must report reality objectively, including difficult truths, even though more positive news could improve public morale.",
    vi="Tôi phần lớn không đồng ý rằng truyền thông nên đưa thêm nhiều tin tích cực hơn: báo chí có trách nhiệm phải phản ánh thực tế khách quan, kể cả những sự thật khó đối diện, dù thêm tin tích cực có thể cải thiện tinh thần công chúng.",
    idea="Phần lớn không đồng ý tăng tin tích cực",
    words=["I largely disagree", "report reality objectively"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de58",
    "The media should include more well-supported positive stories both to sustain public engagement and to explain how problems can be addressed.",
    en="I completely agree that the media should report more positive news stories: well-supported positive stories both sustain public engagement and explain how problems can be addressed.",
    vi="Tôi hoàn toàn đồng ý rằng truyền thông nên đưa thêm nhiều tin tích cực hơn: các tin tích cực có bằng chứng vững chắc vừa duy trì sự quan tâm của công chúng vừa giải thích cách xử lý các vấn đề.",
    idea="Hoàn toàn đồng ý tăng tin tích cực có bằng chứng",
    words=["I completely agree", "well-supported positive stories"],
    stances={"completely_agree"})
replace_matching(
    2025, "de58",
    "I oppose reporting more positive stories as an editorial aim; editorial priorities should be public importance, accuracy and scrutiny of power.",
    en="I completely disagree that the media should report more positive news stories as an editorial aim; editorial priorities should be public importance, accuracy and scrutiny of power.",
    vi="Tôi hoàn toàn không đồng ý rằng truyền thông nên đưa thêm nhiều tin tích cực hơn như một mục tiêu biên tập; ưu tiên biên tập nên là tầm quan trọng với công chúng, độ chính xác và khả năng giám sát quyền lực.",
    idea="Hoàn toàn không đồng ý tăng tin tích cực như mục tiêu biên tập",
    words=["I completely disagree", "public importance, accuracy and scrutiny of power"],
    stances={"completely_disagree"})

# de64 integrated: one allocation rule everywhere (severity+urgency,
# wherever); label/position/synthesis/conclusion must not add a
# home-first reserve or a second criterion.
set_position(
    2025, "de64", "integrated",
    label="Tích hợp: phân bổ theo mức nghiêm trọng và cấp bách của nhu cầu, bất kể nơi sống",
    pos="Viện trợ từ thiện nên được phân bổ theo một tiêu chí duy nhất: nhu cầu nghiêm trọng và cấp bách đến đâu, dù người cần giúp sống ở đâu; quốc tịch không quyết định ai được giúp trước, và nhu cầu trong nước cũng được xét trên cùng thang đó.")
replace_matching(
    2025, "de64",
    "A practical allocation rule is to meet urgent responsibilities at home without withholding life-saving help from a more severe, treatable crisis abroad solely because its victims live elsewhere.",
    en="The same rule applies at home and abroad: urgent domestic need competes on severity and urgency alone, with no home-first reserve and no withholding of life-saving help from a more severe crisis abroad solely because its victims live elsewhere.",
    vi="Cùng một nguyên tắc áp dụng trong và ngoài nước: nhu cầu cấp bách trong nước được xét chỉ theo mức nghiêm trọng và cấp bách, không có phần dự trữ ưu tiên trong nước và không từ chối hỗ trợ cứu mạng cho khủng hoảng nghiêm trọng hơn ở nước ngoài chỉ vì nạn nhân sống ở nơi khác.",
    idea="Một nguyên tắc duy nhất: nghiêm trọng và cấp bách, không ưu tiên trong nước",
    words=["severity and urgency alone", "no home-first reserve"],
    stances={"integrated"})
replace_matching(
    2025, "de64",
    "Charitable resources should therefore go first to people in the greatest need, regardless of where they live, because severity of need is the criterion that makes aid charitable.",
    en="Charitable resources should therefore go first to people whose need is most severe and urgent, regardless of where they live, because that single criterion, applied at home and abroad alike, is what makes aid charitable.",
    vi="Vì vậy, nguồn lực từ thiện nên đến trước với người có nhu cầu nghiêm trọng và cấp bách nhất, bất kể họ sống ở đâu, vì tiêu chí duy nhất đó, áp dụng như nhau trong và ngoài nước, mới làm cho viện trợ mang tính từ thiện.",
    idea="Kết luận một tiêu chí: nghiêm trọng và cấp bách nhất, bất kể nơi sống",
    words=["most severe and urgent", "single criterion"],
    stances={"integrated"})

# de48 ensure access in every stance + tab1 P2 + comparative.
tab1(2025, "de48", 1,
     en="Some people hold individuals responsible for their own health and diet, whereas others expect governments to ensure that citizens can obtain healthy food and lead healthy lifestyles.",
     vi="Một số người coi cá nhân chịu trách nhiệm về sức khỏe và chế độ ăn của chính mình, trong khi người khác kỳ vọng chính phủ bảo đảm công dân có thể tiếp cận thực phẩm lành mạnh và sống theo lối sống lành mạnh.",
     note="Giữ nguyên hai mệnh đề: trách nhiệm cá nhân đối lập governments ensure access; không thêm mainly và không đổi ensure thành shape access.")
replace_matching(
    2025, "de48",
    "Supporters of state responsibility for public health argue that the state has both the power and the duty to protect public health through regulation and policy.",
    en="Supporters of the second view argue that governments should ensure that citizens have access to healthy food and lifestyles, using regulation and policy to remove the barriers that make healthy choices difficult.",
    vi="Người ủng hộ quan điểm thứ hai cho rằng chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, dùng quy định và chính sách để gỡ bỏ những rào cản khiến lựa chọn lành mạnh trở nên khó khăn.",
    idea="Quan điểm B: chính phủ bảo đảm tiếp cận thực phẩm và lối sống lành mạnh",
    words=["ensure that citizens have access", "healthy food and lifestyles"])
replace_matching(
    2025, "de48",
    "I believe that the state has both the power and the duty to protect public health through regulation and policy.",
    en="I believe governments should ensure that citizens have access to healthy food and lifestyles, because regulation and policy can remove barriers that individuals cannot remove alone.",
    vi="Tôi tin chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vì quy định và chính sách có thể gỡ bỏ những rào cản mà cá nhân không tự gỡ được.",
    idea="Chính phủ bảo đảm tiếp cận thực phẩm và lối sống lành mạnh",
    words=["ensure that citizens have access", "healthy food and lifestyles"],
    stances={"view_b_stronger"})
replace_matching(
    2025, "de48",
    "While some emphasise individual responsibility for daily habits, I believe the state must play a greater role in protecting public health because policy can address conditions individuals cannot change alone.",
    en="While some emphasise individual responsibility for daily habits, I believe governments should ensure that citizens have access to healthy food and lifestyles, because policy can address conditions individuals cannot change alone.",
    vi="Dù một số người nhấn mạnh trách nhiệm cá nhân đối với thói quen hằng ngày, tôi tin chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vì chính sách có thể xử lý những điều kiện mà cá nhân không tự thay đổi được.",
    idea="Quan điểm B mạnh hơn: chính phủ bảo đảm khả năng tiếp cận",
    words=["ensure that citizens have access", "healthy food and lifestyles"],
    stances={"view_b_stronger"})
set_position(
    2025, "de48", "view_b_stronger",
    pos="Chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, vì chính sách thay đổi được điều kiện mà cá nhân không tự đổi được; cá nhân vẫn chịu trách nhiệm về lựa chọn hằng ngày.")
replace_matching(
    2025, "de48",
    "On balance, public health depends on both personal responsibility and state action, but the state is best placed to change the conditions that make healthy choices possible at scale.",
    en="On balance, individuals remain responsible for their daily choices, but governments should ensure that citizens have access to healthy food and lifestyles by changing the conditions that make healthy choices possible at scale.",
    vi="Xét tổng thể, cá nhân vẫn chịu trách nhiệm về lựa chọn hằng ngày, nhưng chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh bằng cách thay đổi những điều kiện giúp lựa chọn lành mạnh khả thi ở quy mô lớn.",
    idea="Kết luận B: chính phủ bảo đảm tiếp cận, cá nhân giữ lựa chọn hằng ngày",
    words=["ensure that citizens have access", "healthy food and lifestyles"],
    stances={"view_b_stronger"})
replace_matching(
    2025, "de48",
    "Although governments should make healthy choices accessible, I believe individuals should take responsibility for their everyday diet and activity choices, while recognising that income, illness and living conditions also affect health.",
    en="Although governments should ensure that citizens have access to healthy food and lifestyles, I believe individuals should take responsibility for their everyday diet and activity choices, while recognising that income, illness and living conditions also affect health.",
    vi="Dù chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh, tôi tin cá nhân nên chịu trách nhiệm về lựa chọn ăn uống và vận động hằng ngày, đồng thời thừa nhận thu nhập, bệnh tật và điều kiện sống cũng ảnh hưởng sức khỏe.",
    idea="Quan điểm A mạnh hơn, vẫn thừa nhận bảo đảm tiếp cận",
    words=["ensure that citizens have access", "take responsibility"],
    stances={"view_a_stronger"})
replace_matching(
    2025, "de48",
    "On balance, individuals are responsible for their own health and diet, while governments should reduce income and environmental barriers that make healthy choices difficult.",
    en="On balance, individuals are responsible for their own health and diet, while governments should still ensure that citizens have access to healthy food and lifestyles by reducing the income and environmental barriers that make healthy choices difficult.",
    vi="Xét tổng thể, cá nhân chịu trách nhiệm về sức khỏe và chế độ ăn của mình, trong khi chính phủ vẫn nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh bằng cách giảm những rào cản thu nhập và môi trường khiến lựa chọn lành mạnh khó thực hiện.",
    idea="Kết luận A: cá nhân chịu trách nhiệm, chính phủ bảo đảm tiếp cận",
    words=["responsible for their own health and diet",
           "ensure that citizens have access"],
    stances={"view_a_stronger"})
replace_matching(
    2025, "de48",
    "Individuals remain responsible for their everyday diet and lifestyle choices, while governments should create conditions in which healthy choices are affordable, accessible and clearly supported by public-health policy.",
    en="Individuals remain responsible for their everyday diet and lifestyle choices, while governments should ensure that citizens have access to healthy food and lifestyles by making healthy choices affordable, accessible and clearly supported by public-health policy.",
    vi="Cá nhân vẫn chịu trách nhiệm về chế độ ăn và lối sống hằng ngày, còn chính phủ nên bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh bằng cách giúp lựa chọn lành mạnh có giá phải chăng, dễ tiếp cận và được hỗ trợ rõ ràng bằng chính sách y tế công.",
    idea="Tích hợp phân vai: cá nhân lựa chọn, chính phủ bảo đảm tiếp cận",
    words=["remain responsible", "ensure that citizens have access"],
    stances={"integrated"})
replace_matching(
    2025, "de48",
    "Individual choices and public policy can reinforce each other: people manage daily habits while governments make healthier options affordable, accessible and easier to identify.",
    en="Individual choices and public policy can reinforce each other: people manage daily habits while governments ensure that citizens have access to healthy food and lifestyles by making healthier options affordable, accessible and easier to identify.",
    vi="Lựa chọn cá nhân và chính sách công có thể bổ trợ nhau: cá nhân điều chỉnh thói quen hằng ngày, còn chính phủ bảo đảm công dân tiếp cận được thực phẩm và lối sống lành mạnh bằng cách giúp các lựa chọn lành mạnh dễ tiếp cận, hợp túi tiền và dễ nhận biết hơn.",
    idea="Kết luận tích hợp: bảo đảm tiếp cận và thói quen cá nhân bổ trợ nhau",
    words=["ensure that citizens have access", "manage daily habits"],
    stances={"integrated"})
# Unsupported comparative in integrated body1.
replace_matching(
    2025, "de48",
    "Individuals who take ownership of their health tend to achieve better long-term outcomes than those who rely solely on external support.",
    en="Individuals who take ownership of their health may maintain healthy routines more consistently when the conditions around them make those routines affordable and practical.",
    vi="Những cá nhân chủ động với sức khỏe của mình có thể duy trì thói quen lành mạnh đều đặn hơn khi điều kiện xung quanh giúp các thói quen đó vừa túi tiền và khả thi.",
    idea="Chủ động duy trì thói quen khi điều kiện cho phép, không so sánh kết quả",
    words=["take ownership of their health", "affordable and practical"],
    stances={"integrated"})

# de93: disagree stances must answer the second proposition (more
# beneficial ways) and completely_disagree must not rest on "can be
# justified".
replace_matching(
    2025, "de93",
    "While I acknowledge that pressing social problems deserve substantial public funding, I largely disagree that spending on space-exploration technology is unjustified, because it drives scientific innovation with far-reaching benefits.",
    en="While I acknowledge that pressing social problems deserve substantial public funding, I largely disagree both that spending on developing space-exploration technology is unjustified and that the same money would generally be more beneficial elsewhere, because the technology drives scientific innovation with far-reaching benefits.",
    vi="Dù thừa nhận các vấn đề xã hội cấp bách xứng đáng nhận ngân sách công lớn, tôi phần lớn không đồng ý cả với việc chi phát triển công nghệ khám phá không gian là không chính đáng lẫn việc cùng số tiền đó nhìn chung sẽ có lợi hơn ở nơi khác, vì công nghệ này thúc đẩy đổi mới khoa học với lợi ích sâu rộng.",
    idea="Phần lớn không đồng ý cả hai mệnh đề: không chính đáng và có lợi hơn ở nơi khác",
    words=["I largely disagree both", "more beneficial elsewhere"],
    stances={"largely_disagree"})
set_position(
    2025, "de93", "largely_disagree",
    pos="Dù thừa nhận các vấn đề xã hội cấp bách xứng đáng nhận ngân sách công lớn, tôi phần lớn không đồng ý cả hai mệnh đề: chi phát triển công nghệ khám phá không gian là chính đáng, và cùng số tiền đó không nhìn chung có lợi hơn ở nơi khác, vì nó thúc đẩy đổi mới khoa học với lợi ích sâu rộng.")
replace_matching(
    2025, "de93",
    "However, I largely disagree that space exploration is unjustified, as it drives scientific innovation with far-reaching benefits.",
    en="However, I largely disagree that developing space-exploration technology is unjustified or that the same money would generally do more good elsewhere, as it drives scientific innovation with far-reaching benefits.",
    vi="Tuy nhiên, tôi phần lớn không đồng ý rằng phát triển công nghệ khám phá không gian là không chính đáng hoặc cùng số tiền đó nhìn chung sẽ có ích hơn ở nơi khác, vì nó thúc đẩy đổi mới khoa học với lợi ích sâu rộng.",
    idea="Bác bỏ cả hai mệnh đề ở thân bài chính",
    words=["I largely disagree", "do more good elsewhere"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de93",
    "Space exploration remains justified because it drives scientific innovation with far-reaching benefits, even though pressing social problems deserve substantial public funding.",
    en="I largely disagree with the claim as a whole: developing space-exploration technology remains justified, and redirecting the same money would not generally be more beneficial, even though pressing social problems deserve substantial public funding.",
    vi="Tôi phần lớn không đồng ý với khẳng định xét tổng thể: phát triển công nghệ khám phá không gian vẫn chính đáng, và chuyển cùng số tiền đó đi nơi khác nhìn chung sẽ không có lợi hơn, dù các vấn đề xã hội cấp bách xứng đáng nhận ngân sách công lớn.",
    idea="Kết luận phần lớn không đồng ý cả hai mệnh đề",
    words=["I largely disagree", "would not generally be more beneficial"],
    stances={"largely_disagree"})
replace_matching(
    2025, "de93",
    "I completely disagree that spending on space exploration is unjustified: this research can drive scientific innovation, create applications on Earth and encourage future specialists.",
    en="I completely disagree both that spending on developing space-exploration technology is unjustified and that there are more beneficial ways to spend the same money: this research drives scientific innovation, creates applications on Earth and encourages future specialists.",
    vi="Tôi hoàn toàn không đồng ý cả với việc chi phát triển công nghệ khám phá không gian là không chính đáng lẫn việc có những cách dùng cùng số tiền đó có lợi hơn: nghiên cứu này thúc đẩy đổi mới khoa học, tạo ứng dụng trên Trái Đất và khuyến khích thế hệ chuyên gia tương lai.",
    idea="Hoàn toàn không đồng ý cả hai mệnh đề",
    words=["I completely disagree both", "more beneficial ways"],
    stances={"completely_disagree"})
set_position(
    2025, "de93", "completely_disagree",
    pos="Tôi hoàn toàn không đồng ý cả hai mệnh đề: chi phát triển công nghệ khám phá không gian là chính đáng và không có cách dùng cùng số tiền đó có lợi hơn, vì nghiên cứu này thúc đẩy đổi mới khoa học, tạo ứng dụng trên Trái Đất và khuyến khích thế hệ chuyên gia tương lai.")
replace_matching(
    2025, "de93",
    "Spending on space exploration can be justified by both technological applications and educational benefits that reach beyond individual missions.",
    en="I completely disagree with the claim: spending on developing space-exploration technology is justified, and the same money would not be more beneficial elsewhere, because its technological applications and educational benefits reach beyond individual missions.",
    vi="Tôi hoàn toàn không đồng ý với khẳng định: chi phát triển công nghệ khám phá không gian là chính đáng, và cùng số tiền đó sẽ không có lợi hơn ở nơi khác, vì các ứng dụng công nghệ và lợi ích giáo dục của nó vượt ra ngoài từng sứ mệnh.",
    idea="Kết luận hoàn toàn không đồng ý cả hai mệnh đề",
    words=["I completely disagree", "is justified",
           "would not be more beneficial elsewhere"],
    stances={"completely_disagree"})
phrase_replace(
    2025, "de93",
    en_pairs=[("Space exploration can drive scientific innovation with far-reaching benefits.",
               "Developing space-exploration technology drives scientific innovation with far-reaching benefits.")],
    vi_pairs=[("Khám phá không gian có thể thúc đẩy đổi mới khoa học với lợi ích sâu rộng.",
               "Phát triển công nghệ khám phá không gian thúc đẩy đổi mới khoa học với lợi ích sâu rộng.")],
    stances={"completely_disagree"})

phrase_replace(
    2025, "de93",
    vi_pairs=[("Kết luận hoàn toàn không đồng ý, không dựa vào can be justified",
               "Kết luận hoàn toàn không đồng ý cả hai mệnh đề")],
    stances={"completely_disagree"})
# de47 major: paraphrase and bodies must not narrow an international
# sporting event to major events/Olympics; vi must match en.
tab1(2025, "de47", 1,
     en="Views differ on whether hosting an international sporting event benefits a country or can have negative effects.",
     vi="Quan điểm khác nhau về việc đăng cai một sự kiện thể thao quốc tế có lợi cho một nước hay có thể gây tác động tiêu cực.",
     note="Giữ an international sporting event và can have negative effects; không thêm major và không đổi thành advantages/disadvantages nói chung.")
tab1_list(2025, "de47", "pitfalls", 1,
          "Giữ can have negative effects: tác động tiêu cực là khả năng, không phải kết quả chắc chắn ở mọi sự kiện.")
phrase_replace(
    2025, "de47",
    en_pairs=[
        ("Critics of hosting major sporting events argue that the negative effects of hosting an international sporting event are more significant than its benefits.",
         "Critics of hosting an international sporting event argue that its negative effects can be more significant than its benefits."),
        ("Supporters of hosting major sporting events argue that hosting an international sporting event such as the Olympics or World Cup brings significant economic and cultural advantages to the host country.",
         "Supporters of hosting an international sporting event argue that it brings significant economic and cultural advantages to the host country."),
        ("Supporters of hosting major sporting events argue that hosting major events like the Olympics or World Cup brings significant economic and cultural advantages to the host country.",
         "Supporters of hosting an international sporting event argue that it brings significant economic and cultural advantages to the host country."),
        ("I believe major events such as the Olympics or World Cup can bring significant economic and cultural benefits if hosts control costs and plan for lasting use of facilities.",
         "I believe hosting an international sporting event can bring significant economic and cultural benefits if hosts control costs and plan for lasting use of facilities."),
        ("hosting an international sporting event such as the Olympics or World Cup brings",
         "hosting an international sporting event brings"),
        ("On balance, I support hosting major events when budgets are realistic and infrastructure has lasting uses, because the economic and cultural benefits can then outweigh the costs.",
         "On balance, I support hosting an international sporting event when budgets are realistic and infrastructure has lasting uses, because the economic and cultural benefits can then outweigh the costs."),
        ("Hosting major sport is worthwhile only when infrastructure, budgets and post-event use keep the long-term cost under control; prestige alone is not enough.",
         "Hosting an international sporting event is worthwhile only when infrastructure, budgets and post-event use keep the long-term cost under control; prestige alone is not enough."),
        ("I believe that the negative effects of hosting an international sporting event are more significant than its benefits.",
         "I believe that the negative effects of hosting an international sporting event often outweigh its benefits, especially for developing countries."),
    ],
    vi_pairs=[
        ("Người phê phán việc đăng cai sự kiện thể thao lớn cho rằng chi phí đăng cai các sự kiện thể thao lớn thường vượt trội hơn lợi ích, đặc biệt với các nước đang phát triển.",
         "Người phê phán việc đăng cai một sự kiện thể thao quốc tế cho rằng tác động tiêu cực của nó có thể đáng kể hơn lợi ích."),
        ("Người ủng hộ đăng cai sự kiện thể thao lớn cho rằng đăng cai một sự kiện thể thao quốc tế như Olympics hay World Cup mang lại lợi thế kinh tế và văn hóa đáng kể cho nước chủ nhà.",
         "Người ủng hộ đăng cai một sự kiện thể thao quốc tế cho rằng việc này mang lại lợi thế kinh tế và văn hóa đáng kể cho nước chủ nhà."),
        ("Người ủng hộ đăng cai sự kiện thể thao lớn cho rằng đăng cai các sự kiện lớn như Olympics hay World Cup mang lại lợi thế kinh tế và văn hóa đáng kể cho nước chủ nhà.",
         "Người ủng hộ đăng cai một sự kiện thể thao quốc tế cho rằng việc này mang lại lợi thế kinh tế và văn hóa đáng kể cho nước chủ nhà."),
        ("Tôi tin sự kiện lớn như Olympics hoặc World Cup có thể mang lại lợi ích kinh tế và văn hóa đáng kể nếu nước chủ nhà kiểm soát chi phí và có kế hoạch sử dụng cơ sở lâu dài.",
         "Tôi tin đăng cai một sự kiện thể thao quốc tế có thể mang lại lợi ích kinh tế và văn hóa đáng kể nếu nước chủ nhà kiểm soát chi phí và có kế hoạch sử dụng cơ sở lâu dài."),
        ("đăng cai một sự kiện thể thao quốc tế như Olympics hay World Cup mang lại",
         "đăng cai một sự kiện thể thao quốc tế mang lại"),
        ("Xét tổng thể, tôi ủng hộ đăng cai sự kiện lớn khi có ngân sách thực tế và kế hoạch sử dụng hạ tầng lâu dài, vì lợi ích kinh tế và văn hóa khi đó có thể vượt chi phí.",
         "Xét tổng thể, tôi ủng hộ đăng cai một sự kiện thể thao quốc tế khi có ngân sách thực tế và kế hoạch sử dụng hạ tầng lâu dài, vì lợi ích kinh tế và văn hóa khi đó có thể vượt chi phí."),
        ("Đăng cai sự kiện thể thao lớn chỉ đáng giá khi cơ sở hạ tầng, ngân sách và kế hoạch sử dụng sau sự kiện kiểm soát được chi phí dài hạn; danh tiếng thôi là chưa đủ.",
         "Đăng cai một sự kiện thể thao quốc tế chỉ đáng giá khi cơ sở hạ tầng, ngân sách và kế hoạch sử dụng sau sự kiện kiểm soát được chi phí dài hạn; danh tiếng thôi là chưa đủ."),
        ("Tôi tin chi phí đăng cai các sự kiện thể thao lớn thường vượt trội hơn lợi ích, đặc biệt với các nước đang phát triển.",
         "Tôi tin tác động tiêu cực của việc đăng cai một sự kiện thể thao quốc tế thường vượt lợi ích của nó, đặc biệt với các nước đang phát triển."),
    ])

# de25/de100 tab1: P1 notes claimed both questions were kept while
# the paraphrase dropped them.
tab1(2025, "de25", 0,
     en="In many countries, competition for university places is intensifying, raising the questions of why this is happening and whether it is a positive or negative development.",
     vi="Ở nhiều quốc gia, cạnh tranh giành suất vào đại học đang gay gắt hơn, đặt ra câu hỏi vì sao điều này xảy ra và liệu đó là xu hướng tích cực hay tiêu cực.",
     note="Giữ in many countries, places at university và cả hai câu hỏi why + positive or negative development.")
tab1(2025, "de100", 0,
     en="In many countries, quality of life in large cities is getting worse, raising the questions of what causes this problem and what measures could solve it.",
     vi="Ở nhiều nước, chất lượng sống ở các thành phố lớn đang xấu đi, đặt ra câu hỏi nguyên nhân của vấn đề này là gì và biện pháp nào có thể giải quyết nó.",
     note="Giữ in many countries, large cities, becoming worse và cả hai nhiệm vụ causes + measures.")

# de109 cause/time: P2 dropped difficulty/time/friends; intro and
# conclusion must keep spend enough time with family members and
# friends; alt caregivers -> carers (analysis rule).
tab1(2025, "de109", 1,
     en="In certain countries, family members and friends find it hard to spend enough time with elderly people to look after them, raising the questions of what causes this problem and what can be done about it.",
     vi="Ở một số quốc gia, thành viên gia đình và bạn bè thấy khó dành đủ thời gian ở bên người cao tuổi để chăm sóc họ, đặt ra câu hỏi nguyên nhân của vấn đề là gì và có thể làm gì để giải quyết.",
     note="Giữ difficult to spend enough time, chủ thể family members and friends, phạm vi in some countries và cả hai câu hỏi cause + solutions.")
replace_matching(
    2025, "de109",
    "The main cause is a demanding working life, so support for elderly care must give family carers more time and professional help.",
    en="The cause is a demanding working life that leaves family members and friends too little time to spend with elderly people, so support must give them more time and professional help with looking after them.",
    vi="Nguyên nhân là đời sống làm việc đòi hỏi nhiều thời gian, khiến thành viên gia đình và bạn bè còn quá ít thời gian ở bên người cao tuổi, nên hỗ trợ phải cho họ thêm thời gian và trợ giúp chuyên nghiệp để chăm sóc người cao tuổi.",
    idea="Nguyên nhân: công việc chiếm thời gian ở bên người cao tuổi",
    words=["too little time to spend with elderly people",
           "family members and friends"])
replace_matching(
    2025, "de109",
    "In conclusion, a demanding working life is the main reason families struggle to look after elderly people, and better professional and workplace support can share that responsibility.",
    en="In conclusion, a demanding working life is the cause of family members and friends struggling to spend enough time looking after elderly people, and better professional and workplace support can share that responsibility.",
    vi="Kết lại, đời sống làm việc đòi hỏi nhiều thời gian là nguyên nhân khiến thành viên gia đình và bạn bè khó dành đủ thời gian chăm sóc người cao tuổi, và hỗ trợ chuyên nghiệp cùng hỗ trợ nơi làm việc tốt hơn có thể chia sẻ trách nhiệm đó.",
    idea="Kết luận nguyên nhân và giải pháp chia sẻ trách nhiệm",
    words=["spend enough time looking after elderly people",
           "family members and friends"])
phrase_replace(
    2025, "de109",
    en_pairs=[("professional caregivers", "professional carers")])

# de113 public money: P2/intro2/conclusions dropped spending public
# money; funding-preference wording contradicts importance.
tab1(2025, "de113", 1,
     en="Spending public money on promoting a healthy lifestyle to prevent illness matters more than spending it on treating people who are already ill.",
     vi="Chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh.",
     note="Matters more giữ more important; giữ spending public money ở cả hai vế và already ill.")
phrase_replace(
    2025, "de113",
    en_pairs=[
        ("I largely agree that promoting a healthy lifestyle is more important than treatment, although care for people who are already ill remains essential.",
         "I largely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, although care for people who are already ill remains essential."),
        ("I largely agree that promoting a healthy lifestyle is more important than treatment, provided people who are already ill still receive proper care.",
         "I largely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, provided people who are already ill still receive proper care."),
        ("I largely disagree that promoting a healthy lifestyle is more important than treatment, although promoting a healthy lifestyle deserves investment.",
         "I largely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, although promoting a healthy lifestyle deserves investment."),
        ("I largely disagree that promoting a healthy lifestyle is more important than treating people who are already ill, although health-promotion programmes also deserve investment.",
         "I largely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, although health-promotion programmes also deserve investment."),
        ("I completely agree that promoting a healthy lifestyle to prevent illness is more important than treating people who are already ill.",
         "I completely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill."),
        ("I completely agree that promoting a healthy lifestyle is more important than treatment, because preventing illness protects more healthy life.",
         "I completely agree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, because preventing illness protects more healthy life."),
        ("I completely disagree that promoting a healthy lifestyle is more important than treating people who are already ill.",
         "I completely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill."),
        ("I completely disagree that promoting a healthy lifestyle is more important than treatment, because relieving present illness is more important than promoting a healthy lifestyle.",
         "I completely disagree that spending public money on promoting a healthy lifestyle to prevent illness is more important than spending it on treating people who are already ill, because relieving present illness is more important."),
        ("However, I largely oppose a general funding preference for lifestyle promotion over treatment, because timely care for people already ill is an obligation the system cannot defer.",
         "However, I largely disagree that spending public money on lifestyle promotion is more important than spending it on treatment, because timely care for people already ill is an obligation the system cannot defer."),
        ("People who are already ill need diagnosis and treatment now, so public money must first meet that present need before funding general lifestyle campaigns.",
         "People who are already ill need diagnosis and treatment now, so spending public money on their treatment is more important than spending it on general lifestyle campaigns."),
    ],
    vi_pairs=[
        ("Tôi phần lớn đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị, mặc dù chăm sóc người đã bệnh vẫn thiết yếu.",
         "Tôi phần lớn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, mặc dù chăm sóc người đã bệnh vẫn thiết yếu."),
        ("Tôi phần lớn đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị, với điều kiện người đã bệnh vẫn nhận chăm sóc tử tế.",
         "Tôi phần lớn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, với điều kiện người đã bệnh vẫn nhận chăm sóc tử tế."),
        ("Tôi phần lớn không đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị, mặc dù khuyến khích lối sống lành mạnh xứng đáng được đầu tư.",
         "Tôi phần lớn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, mặc dù khuyến khích lối sống lành mạnh xứng đáng được đầu tư."),
        ("Tôi phần lớn không đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị người đã bệnh, mặc dù chương trình khuyến khích lối sống lành mạnh cũng xứng đáng được đầu tư.",
         "Tôi phần lớn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, mặc dù chương trình khuyến khích lối sống lành mạnh cũng xứng đáng được đầu tư."),
        ("Tôi hoàn toàn đồng ý rằng khuyến khích lối sống lành mạnh để phòng bệnh quan trọng hơn điều trị người đã bệnh.",
         "Tôi hoàn toàn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh."),
        ("Tôi hoàn toàn đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị, vì phòng bệnh bảo vệ nhiều đời sống khoẻ mạnh hơn.",
         "Tôi hoàn toàn đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, vì phòng bệnh bảo vệ nhiều đời sống khoẻ mạnh hơn."),
        ("Tôi hoàn toàn không đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị người đã bệnh.",
         "Tôi hoàn toàn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh."),
        ("Tôi hoàn toàn không đồng ý rằng khuyến khích lối sống lành mạnh quan trọng hơn điều trị, vì giảm nhẹ bệnh tật hiện tại quan trọng hơn khuyến khích lối sống lành mạnh.",
         "Tôi hoàn toàn không đồng ý rằng chi tiền công để khuyến khích lối sống lành mạnh nhằm phòng bệnh quan trọng hơn chi tiền đó để điều trị người đã bệnh, vì giảm nhẹ bệnh tật hiện tại quan trọng hơn."),
        ("Tuy nhiên, tôi phần lớn phản đối mặc định chi nhiều hơn cho khuyến khích lối sống thay vì điều trị, vì chăm sóc kịp thời người đang bệnh là nghĩa vụ mà hệ thống không thể trì hoãn.",
         "Tuy nhiên, tôi phần lớn không đồng ý rằng chi tiền công cho khuyến khích lối sống quan trọng hơn chi tiền đó cho điều trị, vì chăm sóc kịp thời người đang bệnh là nghĩa vụ mà hệ thống không thể trì hoãn."),
        ("Người đã bệnh cần chẩn đoán và điều trị ngay, nên tiền công phải đáp ứng nhu cầu hiện tại đó trước khi tài trợ chiến dịch lối sống chung.",
         "Người đã bệnh cần chẩn đoán và điều trị ngay, nên chi tiền công cho điều trị của họ quan trọng hơn chi tiền đó cho chiến dịch lối sống chung."),
    ])

# =====================================================================
# 2025 MINORS: extent / de92 / de19 / de31 / de59 / de63
# =====================================================================
replace_matching(
    2025, "de92",
    "On balance, the convenience of online shopping does not offset the wider damage caused by extensive local-shop closures to employment, town centres and community life.",
    en="On balance, I regard online shopping becoming increasingly popular while many local shops close as a largely negative development, because its convenience does not offset the wider damage caused by extensive local-shop closures to employment, town centres and community life.",
    vi="Xét tổng thể, tôi xem việc mua sắm trực tuyến ngày càng phổ biến trong khi nhiều cửa hàng địa phương đóng cửa là xu hướng phần lớn tiêu cực, vì sự tiện lợi của nó không bù được tổn hại rộng hơn do nhiều cửa hàng địa phương đóng cửa đối với việc làm, trung tâm đô thị và đời sống cộng đồng.",
    idea="Kết luận phần lớn tiêu cực về cả hai vế của xu hướng",
    words=["largely negative development", "many local shops close"])
replace_matching(
    2025, "de19",
    "Younger leaders are generally better, because their adaptability and recent knowledge outweigh the experience and networks older leaders may offer.",
    en="I agree that younger leaders would generally be better, because their adaptability and recent knowledge outweigh the experience and networks older leaders may offer.",
    vi="Tôi đồng ý rằng lãnh đạo trẻ nhìn chung sẽ tốt hơn, vì khả năng thích nghi và kiến thức cập nhật của họ lớn hơn kinh nghiệm và mạng lưới mà lãnh đạo lớn tuổi có thể mang lại.",
    idea="Kết luận đồng ý lãnh đạo trẻ nhìn chung tốt hơn",
    words=["I agree", "younger leaders would generally be better"],
    stances={"agree"})
replace_matching(
    2025, "de19",
    "Leadership quality depends more on tested judgement and experience than on youth itself, so older leaders can remain the stronger choice in many organisations.",
    en="I disagree that younger leaders would generally be better: leadership quality depends more on tested judgement and experience than on youth itself, so older leaders can remain the stronger choice in many organisations.",
    vi="Tôi không đồng ý rằng lãnh đạo trẻ nhìn chung sẽ tốt hơn: chất lượng lãnh đạo phụ thuộc nhiều hơn vào phán đoán đã được kiểm chứng và kinh nghiệm hơn là tuổi trẻ, vì vậy lãnh đạo lớn tuổi vẫn có thể là lựa chọn mạnh hơn trong nhiều tổ chức.",
    idea="Kết luận không đồng ý lãnh đạo trẻ nhìn chung tốt hơn",
    words=["I disagree", "tested judgement and experience"],
    stances={"disagree"})
# de31 paraphrases dropped why/solutions questions.
tab1(2025, "de31", 0,
     en="Human activities on land and at sea are causing an increasing number of animal species to become extinct, raising the questions of why this is happening and what solutions can be implemented.",
     vi="Các hoạt động của con người trên đất liền và trên biển đang khiến ngày càng nhiều loài động vật bị tuyệt chủng, đặt ra câu hỏi vì sao điều này xảy ra và giải pháp nào có thể được thực hiện.",
     note="Giữ an increasing number, on land and at sea và cả hai nhiệm vụ why + solutions.")
tab1(2025, "de31", 1,
     en="More and more animal species are dying out because of what humans do on land and at sea, so both the reasons and workable solutions need to be considered.",
     vi="Ngày càng nhiều loài động vật biến mất vì hoạt động của con người trên đất liền và trên biển, nên cần xét cả nguyên nhân lẫn giải pháp khả thi.",
     note="Dying out thay becoming extinct; giữ cả nguyên nhân và solutions khớp nhau.")
# de59 extent: largely_disagree read as complete; completely
# conclusions lacked completely.
phrase_replace(
    2025, "de59",
    en_pairs=[
        ("Although films and recordings can reveal valuable visual evidence, I do not consider them generally better than written documents; reliable historical understanding requires checking both kinds of source against their context and other evidence.",
         "Although films and recordings can reveal valuable visual evidence, I largely disagree that they are generally better than written documents for learning about how people lived in the past; reliable historical understanding requires checking both kinds of source against their context and other evidence."),
        ("I reject the view that films and recordings are generally better than written sources: both require checks of origin, context and corroborating evidence, while written sources may preserve perspectives absent from films.",
         "I largely disagree that films and recordings are generally better than written sources for learning about how people lived in the past: both require checks of origin, context and corroborating evidence, while written sources may preserve perspectives absent from films."),
        ("Films and video recordings are the stronger learning medium for understanding past lives because they make physical settings easier to visualise and convey lived experience more immediately than written documents.",
         "I completely agree that films and video recordings are better than written documents for learning about how people lived in the past, because they make physical settings easier to visualise and convey lived experience more immediately."),
        ("I reject the view that films and recordings are generally better than written documents, because historical understanding depends on source criticism and multiple perspectives rather than audiovisual appeal alone.",
         "I completely disagree that films and recordings are generally better than written documents for learning about how people lived in the past, because historical understanding depends on source criticism and multiple perspectives rather than audiovisual appeal alone."),
    ],
    vi_pairs=[
        ("Dù phim và bản ghi có thể cung cấp bằng chứng hình ảnh có giá trị, tôi không coi chúng nhìn chung tốt hơn tài liệu viết; hiểu lịch sử đáng tin cậy đòi hỏi đối chiếu cả hai loại nguồn với bối cảnh và bằng chứng khác.",
         "Dù phim và bản ghi có thể cung cấp bằng chứng hình ảnh có giá trị, tôi phần lớn không đồng ý rằng chúng nhìn chung tốt hơn tài liệu viết để tìm hiểu cách con người sống trong quá khứ; hiểu lịch sử đáng tin cậy đòi hỏi đối chiếu cả hai loại nguồn với bối cảnh và bằng chứng khác."),
        ("Tôi phản đối việc coi phim và bản ghi hình nhìn chung tốt hơn tư liệu viết: cả hai đều cần được kiểm tra nguồn gốc, bối cảnh và bằng chứng đối chiếu, còn tư liệu viết có thể lưu giữ những góc nhìn vắng mặt trong phim.",
         "Tôi phần lớn không đồng ý rằng phim và bản ghi hình nhìn chung tốt hơn tư liệu viết để tìm hiểu cách con người sống trong quá khứ: cả hai đều cần được kiểm tra nguồn gốc, bối cảnh và bằng chứng đối chiếu, còn tư liệu viết có thể lưu giữ những góc nhìn vắng mặt trong phim."),
        ("Phim và bản ghi hình giúp tìm hiểu đời sống quá khứ hiệu quả hơn vì chúng giúp người học dễ hình dung không gian sống và cảm nhận trực tiếp hơn cách con người từng sống so với tài liệu viết.",
         "Tôi hoàn toàn đồng ý rằng phim và bản ghi hình tốt hơn tài liệu viết để tìm hiểu cách con người sống trong quá khứ, vì chúng giúp dễ hình dung không gian sống và truyền tải trải nghiệm sống trực tiếp hơn."),
        ("Tôi phản đối việc coi phim và bản ghi hình nhìn chung tốt hơn tài liệu viết, vì hiểu biết lịch sử phụ thuộc vào kiểm chứng nguồn và so sánh nhiều góc nhìn chứ không chỉ sức hấp dẫn nghe nhìn.",
         "Tôi hoàn toàn không đồng ý rằng phim và bản ghi hình nhìn chung tốt hơn tài liệu viết để tìm hiểu cách con người sống trong quá khứ, vì hiểu biết lịch sử phụ thuộc vào kiểm chứng nguồn và so sánh nhiều góc nhìn chứ không chỉ sức hấp dẫn nghe nhìn."),
    ])
# de63 view_b conclusion judged development, not behaviour.
phrase_replace(
    2025, "de63",
    en_pairs=[("On balance, excessive viewing time has the stronger influence on children's development because it displaces sleep, exercise and social interaction, even though content quality still matters.",
               "On balance, the amount of time children spend watching television has the greater influence on their behaviour because excessive viewing displaces sleep, exercise and social interaction, even though content quality still matters.")],
    vi_pairs=[("Xét tổng thể, thời lượng xem quá nhiều có ảnh hưởng mạnh hơn đến sự phát triển vì lấn át ngủ, vận động và giao tiếp, dù chất lượng nội dung vẫn quan trọng.",
               "Xét tổng thể, lượng thời gian trẻ xem truyền hình ảnh hưởng lớn hơn tới hành vi của chúng vì xem quá nhiều lấn át ngủ, vận động và giao tiếp, dù chất lượng nội dung vẫn quan trọng.")],
    stances={"view_b_stronger"})

# =====================================================================
# 2026 BLOCKING
# =====================================================================
# de38 entertainment such as: stances narrowed to handheld games only.
phrase_replace(
    2026, "de38",
    en_pairs=[
        ("Although short gaming sessions can offer recreation, I largely agree that handheld games harm both individuals and society, because constant access to play disrupts routines and weakens participation in shared activities.",
         "Although short gaming sessions can offer recreation, I largely agree that entertainment such as electronic games on handheld devices harms both individuals and society, because constant access to play disrupts routines and weakens participation in shared activities."),
        ("Portable games harm individuals and society because constant access makes play easy to start and hard to stop.",
         "Entertainment such as electronic games on handheld devices harms individuals and society because constant access makes play easy to start and hard to stop."),
        ("I largely agree that handheld games harm both individuals and society.",
         "I largely agree that entertainment such as electronic games on handheld devices harms both individuals and society."),
        ("Although heavy use of portable games can disrupt sleep and shared activities, I largely disagree with a general judgement against handheld gaming because short sessions can offer recreation and cooperative play can sustain friendships.",
         "Although heavy use of portable games can disrupt sleep and shared activities, I largely disagree that entertainment such as electronic games on handheld devices harms both individuals and society, because short sessions can offer recreation and cooperative play can sustain friendships."),
        ("I largely disagree with a broad judgement against handheld gaming.",
         "I largely disagree that entertainment such as electronic games on handheld devices harms both individuals and society."),
    ],
    vi_pairs=[
        ("Mặc dù các phiên chơi ngắn có thể mang lại giải trí, tôi phần lớn đồng ý rằng trò chơi cầm tay gây hại cho cả cá nhân và xã hội, vì khả năng chơi liên tục làm rối nếp sinh hoạt và làm yếu sự tham gia vào các hoạt động chung.",
         "Mặc dù các phiên chơi ngắn có thể mang lại giải trí, tôi phần lớn đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội, vì khả năng chơi liên tục làm rối nếp sinh hoạt và làm yếu sự tham gia vào các hoạt động chung."),
        ("Trò chơi cầm tay gây hại cho cá nhân và xã hội vì khả năng tiếp cận liên tục khiến việc chơi dễ bắt đầu và khó dừng.",
         "Giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cá nhân và xã hội vì khả năng tiếp cận liên tục khiến việc chơi dễ bắt đầu và khó dừng."),
        ("Tôi phần lớn đồng ý rằng trò chơi cầm tay gây hại cho cả cá nhân và xã hội.",
         "Tôi phần lớn đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội."),
        ("Dù chơi game quá nhiều trên thiết bị cầm tay có thể ảnh hưởng đến giấc ngủ và hoạt động chung, tôi phần lớn không đồng tình với nhận định tiêu cực về hình thức chơi này nói chung vì chơi trong thời gian ngắn có thể giúp giải trí, còn chơi phối hợp có thể giúp duy trì tình bạn.",
         "Dù chơi game quá nhiều trên thiết bị cầm tay có thể ảnh hưởng đến giấc ngủ và hoạt động chung, tôi phần lớn không đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội, vì chơi trong thời gian ngắn có thể giúp giải trí, còn chơi phối hợp có thể giúp duy trì tình bạn."),
        ("Tôi phần lớn không đồng ý với đánh giá chung chống game cầm tay.",
         "Tôi phần lớn không đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội."),
    ])
set_position(
    2026, "de38", "largely_agree",
    pos="Mặc dù các phiên chơi ngắn có thể mang lại giải trí, tôi phần lớn đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội, vì khả năng chơi liên tục làm rối nếp sinh hoạt và làm yếu sự tham gia vào các hoạt động chung.")
set_position(
    2026, "de38", "largely_disagree",
    pos="Dù chơi quá nhiều trên thiết bị cầm tay có thể ảnh hưởng đến giấc ngủ và hoạt động chung, tôi phần lớn không đồng ý rằng giải trí như trò chơi điện tử trên thiết bị cầm tay gây hại cho cả cá nhân và xã hội, vì chơi trong thời gian ngắn có thể giúp giải trí, còn chơi phối hợp có thể giúp duy trì tình bạn.")

# de11 body2 safeguarding: develop safeguarding/socialisation and
# drop the unsupported every-child-without-exception claim.
replace_matching(
    2026, "de11",
    "Schools are necessary for every child, without exception, because safeguarding, daily socialisation and supervised routines are part of education itself, not optional extras that families may or may not reproduce.",
    en="Schools remain necessary because safeguarding, daily socialisation and supervised routines are part of education itself, not optional extras that home study can be relied on to reproduce.",
    vi="Trường học vẫn cần thiết vì bảo vệ trẻ, xã hội hóa hằng ngày và nếp sinh hoạt có giám sát là một phần của giáo dục, không phải phần phụ tùy chọn mà học tại nhà có thể được tin cậy là sẽ tái tạo được.",
    idea="Trường cần thiết vì bảo vệ, xã hội hóa và nếp giám sát",
    words=["safeguarding, daily socialisation and supervised routines"],
    stances={"completely_disagree"})
replace_matching(
    2026, "de11",
    "In classrooms, teachers can correct misunderstandings and help pupils resolve disagreements through repeated, supervised interaction.",
    en="In school, adults outside the family see each child regularly, so signs of neglect, distress or unsafe circumstances are more likely to be noticed and acted on.",
    vi="Ở trường, người lớn ngoài gia đình gặp mỗi trẻ thường xuyên, nên dấu hiệu bị bỏ bê, đau khổ hoặc hoàn cảnh không an toàn dễ được nhận ra và xử lý hơn.",
    idea="Bảo vệ trẻ: người lớn ngoài gia đình nhận ra dấu hiệu nguy cơ",
    words=["signs of neglect, distress or unsafe circumstances"],
    stances={"completely_disagree"})
phrase_replace(
    2026, "de11",
    en_pairs=[
        ("While the Internet is undoubtedly a powerful learning tool, I firmly disagree that schools are no longer necessary, as they provide essential social, emotional, and structured learning experiences.",
         "While the Internet is undoubtedly a powerful learning tool, I completely disagree that schools are no longer necessary, as they provide essential safeguarding, socialisation and structured learning experiences."),
        ("In conclusion, the Internet offers valuable learning resources, but it cannot replace schools: only schools reliably combine structured teaching, daily feedback and the social and emotional experience children need.",
         "In conclusion, I completely disagree that schools are no longer necessary: the Internet offers valuable learning resources, but it cannot replace the structured teaching, safeguarding and daily socialisation that schools provide."),
        ("Online resources can replace some classroom functions, but schools remain important for structured guidance, social development and support that many children cannot reliably obtain at home.",
         "I largely disagree that schools are no longer necessary: online resources can replace some classroom functions, but schools remain important for structured guidance, social development and support that many children cannot reliably obtain at home."),
    ],
    vi_pairs=[
        ("Dù Internet chắc chắn là công cụ học tập mạnh mẽ, tôi kiên quyết không đồng ý rằng trường học không còn cần thiết, vì chúng cung cấp trải nghiệm học tập có cấu trúc, xã hội và cảm xúc không thể thay thế.",
         "Dù Internet chắc chắn là công cụ học tập mạnh mẽ, tôi hoàn toàn không đồng ý rằng trường học không còn cần thiết, vì trường cung cấp bảo vệ trẻ, xã hội hóa và trải nghiệm học tập có cấu trúc thiết yếu."),
        ("Tóm lại, Internet mang lại tài nguyên học tập quý giá, nhưng không thể thay thế trường học: chỉ trường học mới kết hợp một cách đáng tin cậy việc giảng dạy có hệ thống, phản hồi hằng ngày và trải nghiệm xã hội, cảm xúc mà trẻ em cần.",
         "Tóm lại, tôi hoàn toàn không đồng ý rằng trường học không còn cần thiết: Internet mang lại tài nguyên học tập quý giá, nhưng không thể thay thế giảng dạy có hệ thống, bảo vệ trẻ và xã hội hóa hằng ngày mà trường học cung cấp."),
        ("Tài nguyên trực tuyến có thể thay thế một số chức năng của lớp học, nhưng trường học vẫn quan trọng vì cung cấp sự hướng dẫn có tổ chức, phát triển xã hội và hỗ trợ mà nhiều trẻ khó nhận được đầy đủ tại nhà.",
         "Tôi phần lớn không đồng ý rằng trường học không còn cần thiết: tài nguyên trực tuyến có thể thay thế một số chức năng của lớp học, nhưng trường học vẫn quan trọng vì cung cấp sự hướng dẫn có tổ chức, phát triển xã hội và hỗ trợ mà nhiều trẻ khó nhận được đầy đủ tại nhà."),
    ])

# de97 outweigh: weigh the advantage explicitly, no can/when hedge;
# tab1 scope rapid advancement + all devices, not mobile only.
tab1(2026, "de97", 0,
     en="With the rapid advancement of communication technology, including smartphones, tablets and other mobile devices, some people believe that its disadvantages outweigh its advantages.",
     vi="Với sự phát triển nhanh của công nghệ giao tiếp, gồm điện thoại thông minh, máy tính bảng và các thiết bị di động khác, một số người tin bất lợi của nó lớn hơn lợi ích.",
     note="Giữ rapid advancement, cả ba ví dụ thiết bị và outweigh là phán quyết cân trọng lượng.")
tab1(2026, "de97", 1,
     en="As communication technology, including smartphones, tablets and other mobile devices, advances rapidly, the question is whether its disadvantages outweigh its advantages.",
     vi="Khi công nghệ giao tiếp, gồm điện thoại thông minh, máy tính bảng và các thiết bị di động khác, phát triển nhanh, vấn đề là liệu bất lợi của nó có lớn hơn lợi ích hay không.",
     note="Giữ phạm vi communication technology và ví dụ thiết bị; outweigh giữ phép cân hai phía.")
phrase_replace(
    2026, "de97",
    en_pairs=[
        ("Although mobile technology offers major benefits, I largely agree that its disadvantages can outweigh them when persistent distraction and displacement of direct relationships impose continuing costs on attention and well-being.",
         "Although communication technology offers major benefits, I largely agree that its disadvantages outweigh its advantages, because persistent distraction and displacement of direct relationships impose continuing costs on attention and well-being."),
        ("More importantly, I regard repeated distraction and lower-quality face-to-face interaction as costs substantial enough to outweigh the gains in convenience.",
         "More importantly, weighed against the advantage of constant connectivity, repeated distraction and lower-quality face-to-face interaction are costs substantial enough for the disadvantages to outweigh the advantages."),
        ("I largely agree that the disadvantages of mobile communication technology outweigh its benefits because recurring interruptions and displacement of face-to-face interaction affect attention and relationships, despite the clear value of connectivity.",
         "I largely agree that the disadvantages of communication technology outweigh its advantages because recurring interruptions and displacement of face-to-face interaction affect attention and relationships, despite the clear value of connectivity."),
        ("However, mobile technology also makes everyday communication easier, helping people coordinate plans and stay in touch across distances.",
         "However, weighed against those disadvantages, the advantages are greater: communication technology makes everyday coordination easier and helps people stay in touch across distances, so its benefits outweigh its drawbacks."),
        ("I largely disagree that mobile communication does more harm than good. Its benefits for relationships and daily life remain greater when timely messages help people coordinate plans or stay in touch across distances without taking the place of conversations that need their full attention.",
         "I largely disagree that the disadvantages of communication technology outweigh its advantages. Its benefits for relationships and daily life are greater, because timely messages help people coordinate plans and stay in touch across distances."),
        ("I completely agree that the disadvantages of mobile communication technology outweigh its advantages because interrupted attention can damage conversations and make it harder to concentrate at work or switch off afterwards.",
         "I completely agree that the disadvantages of communication technology, including smartphones, tablets and other mobile devices, outweigh its advantages because interrupted attention can damage conversations and make it harder to concentrate at work or switch off afterwards."),
        ("The disadvantages outweigh the advantages because repeated interruptions damage in-person conversations and focused work, and the expectation of a quick reply continues after the working day.",
         "I completely agree that the disadvantages outweigh the advantages because repeated interruptions damage in-person conversations and focused work, and the expectation of a quick reply continues after the working day."),
        ("I completely disagree with the overall negative judgement because mobile communication technology makes everyday coordination easier and can bring essential services within reach of people who live far from them.",
         "I completely disagree that the disadvantages of communication technology outweigh its advantages, because it makes everyday coordination easier and can bring essential services within reach of people who live far from them."),
        ("The advantages for coordination, relationships and access to essential services far outweigh the disadvantages.",
         "I completely disagree that the disadvantages outweigh the advantages: the advantages for coordination, relationships and access to essential services far outweigh the disadvantages."),
    ],
    vi_pairs=[
        ("Dù công nghệ di động đem lại lợi ích lớn, tôi phần lớn đồng ý rằng bất lợi có thể lớn hơn lợi ích khi xao nhãng kéo dài và việc thay thế quan hệ trực tiếp liên tục gây tổn hại chú ý và sức khỏe tinh thần.",
         "Dù công nghệ giao tiếp đem lại lợi ích lớn, tôi phần lớn đồng ý rằng bất lợi của nó lớn hơn lợi ích, vì xao nhãng kéo dài và việc thay thế quan hệ trực tiếp liên tục gây tổn hại chú ý và sức khỏe tinh thần."),
        ("Quan trọng hơn, tôi coi việc thường xuyên mất tập trung và giảm chất lượng tương tác trực tiếp là những tổn thất đủ lớn để vượt lợi ích về sự tiện lợi.",
         "Quan trọng hơn, cân với lợi thế kết nối liên tục, việc thường xuyên mất tập trung và giảm chất lượng tương tác trực tiếp là tổn thất đủ lớn để bất lợi vượt lợi ích."),
        ("Tôi phần lớn đồng ý rằng tác hại của công nghệ liên lạc di động vượt lợi ích, vì những gián đoạn lặp lại và việc thay thế tương tác trực tiếp ảnh hưởng đến sự tập trung cùng các mối quan hệ, dù khả năng kết nối có giá trị rõ ràng.",
         "Tôi phần lớn đồng ý rằng bất lợi của công nghệ giao tiếp vượt lợi ích của nó, vì những gián đoạn lặp lại và việc thay thế tương tác trực tiếp ảnh hưởng đến sự tập trung cùng các mối quan hệ, dù khả năng kết nối có giá trị rõ ràng."),
        ("Tuy nhiên, công nghệ di động cũng giúp việc giao tiếp hằng ngày trở nên dễ dàng hơn, giúp mọi người phối hợp kế hoạch và giữ liên lạc dù ở xa nhau.",
         "Tuy nhiên, cân với những bất lợi đó, lợi ích lớn hơn: công nghệ giao tiếp giúp phối hợp hằng ngày dễ dàng hơn và giúp mọi người giữ liên lạc dù ở xa nhau, nên lợi ích của nó vượt bất lợi."),
        ("Tôi phần lớn không đồng ý rằng liên lạc di động gây hại nhiều hơn có lợi. Lợi ích đối với các mối quan hệ và đời sống hằng ngày vẫn lớn hơn khi tin nhắn kịp thời giúp mọi người phối hợp kế hoạch hoặc giữ liên lạc từ xa mà không thay thế những cuộc trò chuyện cần tập trung lắng nghe.",
         "Tôi phần lớn không đồng ý rằng bất lợi của công nghệ giao tiếp lớn hơn lợi ích của nó. Lợi ích đối với các mối quan hệ và đời sống hằng ngày lớn hơn, vì tin nhắn kịp thời giúp mọi người phối hợp kế hoạch và giữ liên lạc từ xa."),
        ("Tôi hoàn toàn đồng ý rằng bất lợi của công nghệ liên lạc di động lớn hơn lợi ích vì gián đoạn chú ý làm giảm chất lượng trò chuyện và khiến khó tập trung khi làm việc hay nghỉ ngơi sau đó.",
         "Tôi hoàn toàn đồng ý rằng bất lợi của công nghệ giao tiếp, gồm điện thoại thông minh, máy tính bảng và các thiết bị di động khác, lớn hơn lợi ích vì gián đoạn chú ý làm giảm chất lượng trò chuyện và khiến khó tập trung khi làm việc hay nghỉ ngơi sau đó."),
        ("Bất lợi lớn hơn lợi ích vì gián đoạn lặp lại làm hại trò chuyện trực tiếp và công việc cần tập trung, đồng thời kỳ vọng trả lời nhanh kéo dài sau giờ làm.",
         "Tôi hoàn toàn đồng ý rằng bất lợi lớn hơn lợi ích vì gián đoạn lặp lại làm hại trò chuyện trực tiếp và công việc cần tập trung, đồng thời kỳ vọng trả lời nhanh kéo dài sau giờ làm."),
        ("Tôi hoàn toàn không đồng ý với đánh giá tiêu cực xét tổng thể, vì công nghệ liên lạc di động giúp phối hợp công việc hằng ngày dễ hơn và có thể giúp người sống xa tiếp cận các dịch vụ thiết yếu.",
         "Tôi hoàn toàn không đồng ý rằng bất lợi của công nghệ giao tiếp lớn hơn lợi ích của nó, vì nó giúp phối hợp công việc hằng ngày dễ hơn và có thể giúp người sống xa tiếp cận các dịch vụ thiết yếu."),
        ("Lợi ích đối với việc phối hợp, giữ quan hệ và tiếp cận dịch vụ thiết yếu lớn hơn nhiều so với bất lợi.",
         "Tôi hoàn toàn không đồng ý rằng bất lợi lớn hơn lợi ích: lợi ích đối với việc phối hợp, giữ quan hệ và tiếp cận dịch vụ thiết yếu lớn hơn nhiều so với bất lợi."),
    ])
phrase_replace(
    2026, "de97",
    en_pairs=[
        ("Some people argue that the rapid development of mobile communication technology has brought more harm than benefit to society.",
         "Some people argue that the rapid advancement of communication technology, including smartphones, tablets and other mobile devices, has brought more harm than benefit to society."),
        ("mobile communication technology", "communication technology"),
    ],
    vi_pairs=[
        ("Một số người cho rằng sự phát triển nhanh của công nghệ liên lạc di động mang lại nhiều tác hại hơn lợi ích cho xã hội.",
         "Một số người cho rằng sự tiến bộ nhanh của công nghệ giao tiếp, bao gồm điện thoại thông minh, máy tính bảng và các thiết bị di động khác, mang lại nhiều tác hại hơn lợi ích cho xã hội."),
        ("công nghệ truyền thông di động", "công nghệ giao tiếp"),
        ("công nghệ liên lạc di động", "công nghệ giao tiếp"),
        ("Công nghệ di động phát triển nhanh, hại hơn lợi",
         "Công nghệ giao tiếp tiến bộ nhanh, hại hơn lợi"),
    ])
set_position(
    2026, "de97", "largely_agree",
    pos="Dù công nghệ giao tiếp đem lại lợi ích lớn, tôi phần lớn đồng ý rằng bất lợi của nó lớn hơn lợi ích vì xao nhãng kéo dài và việc thay thế quan hệ trực tiếp gây tổn hại chú ý và sức khỏe tinh thần.")

# de98 can outweigh / can harm hedges.
phrase_replace(
    2026, "de98",
    en_pairs=[
        ("I largely agree that replacing traditional meals with international fast food can harm families and local communities by disrupting shared meals and weakening the everyday practice of local cooking.",
         "I largely agree that the replacement of traditional foods by international fast foods is having a negative effect on families and societies, by disrupting shared meals and weakening the everyday practice of local cooking."),
        ("I largely agree that habitual substitution is harmful despite the convenience of occasional fast food: it can erode shared family routines and weaken the local businesses through which traditional dishes are passed on.",
         "I largely agree that this replacement is having a negative effect on families and societies despite the convenience of occasional fast food: habitual substitution erodes shared family routines and weakens the local businesses through which traditional dishes are passed on."),
        ("even where the replacement is frequent, wider choice, saved time and local adaptation can outweigh the harm.",
         "even where the replacement is frequent, wider choice, saved time and local adaptation outweigh the harm."),
        ("even frequent replacement can benefit families and societies by widening choice, saving time and creating local businesses that adapt global dishes to local tastes.",
         "even frequent replacement benefits families and societies on balance by widening choice, saving time and creating local businesses that adapt global dishes to local tastes."),
        ("because wider choice, saved time and local adaptation can outweigh the loss of some shared cooking routines.",
         "because wider choice, saved time and local adaptation outweigh the loss of some shared cooking routines."),
    ],
    vi_pairs=[
        ("Tôi phần lớn đồng ý rằng thay bữa ăn truyền thống bằng đồ ăn nhanh quốc tế có thể gây hại cho gia đình và cộng đồng địa phương vì làm gián đoạn bữa ăn chung và làm mai một việc nấu món địa phương thường ngày.",
         "Tôi phần lớn đồng ý rằng việc đồ ăn nhanh quốc tế thay thế món ăn truyền thống đang gây ảnh hưởng tiêu cực cho gia đình và xã hội, vì làm gián đoạn bữa ăn chung và làm mai một việc nấu món địa phương thường ngày."),
        ("Tôi phần lớn đồng ý rằng việc thay thế thành thói quen là có hại dù đồ ăn nhanh thỉnh thoảng tiện lợi: nó có thể làm mai một nếp sinh hoạt chung của gia đình và làm yếu các cơ sở địa phương qua đó món truyền thống được truyền lại.",
         "Tôi phần lớn đồng ý rằng việc thay thế này đang gây ảnh hưởng tiêu cực cho gia đình và xã hội dù đồ ăn nhanh thỉnh thoảng tiện lợi: thay thế thành thói quen làm mai một nếp sinh hoạt chung của gia đình và làm yếu các cơ sở địa phương qua đó món truyền thống được truyền lại."),
        ("ngay cả khi thay thế diễn ra thường xuyên, lựa chọn rộng hơn, tiết kiệm thời gian và sự thích nghi của món ăn địa phương có thể mang lại lợi ích lớn hơn tác hại.",
         "ngay cả khi thay thế diễn ra thường xuyên, lựa chọn rộng hơn, tiết kiệm thời gian và sự thích nghi của món ăn địa phương mang lại lợi ích lớn hơn tác hại."),
        ("ngay cả thay thế thường xuyên cũng có thể có lợi cho gia đình và xã hội bằng cách mở rộng lựa chọn, tiết kiệm thời gian và tạo cơ sở địa phương điều chỉnh món toàn cầu theo khẩu vị bản địa.",
         "ngay cả thay thế thường xuyên cũng có lợi cho gia đình và xã hội xét tổng thể bằng cách mở rộng lựa chọn, tiết kiệm thời gian và tạo cơ sở địa phương điều chỉnh món toàn cầu theo khẩu vị bản địa."),
        ("vì lựa chọn rộng hơn, tiết kiệm thời gian và sự thích nghi địa phương có thể lớn hơn mất mát về một số nếp nấu ăn chung.",
         "vì lựa chọn rộng hơn, tiết kiệm thời gian và sự thích nghi địa phương lớn hơn mất mát về một số nếp nấu ăn chung."),
    ])

# de21 can impose hedge in the negative judgement.
phrase_replace(
    2026, "de21",
    en_pairs=[
        ("but I consider the trend mainly negative because very long supply chains can impose environmental or local-market costs that are often overlooked.",
         "but I consider the trend mainly negative because very long supply chains impose environmental and local-market costs that are often overlooked."),
        ("Despite these benefits, long international food supply chains can impose serious costs on the environment or on local producers.",
         "Despite these benefits, long international food supply chains impose serious costs on the environment and on local producers."),
        ("Long supply chains can impose avoidable environmental or local-market costs, although the impact of any particular import depends on its production and distribution.",
         "Long supply chains impose avoidable environmental and local-market costs, although the impact of any particular import depends on its production and distribution."),
    ],
    vi_pairs=[
        ("nhưng tôi xem xu hướng này chủ yếu là tiêu cực vì chuỗi cung ứng rất dài có thể gây chi phí môi trường hoặc cho thị trường địa phương mà người ta thường bỏ qua.",
         "nhưng tôi xem xu hướng này chủ yếu là tiêu cực vì chuỗi cung ứng rất dài gây chi phí môi trường và cho thị trường địa phương mà người ta thường bỏ qua."),
    ],
    stances={"negative"})
phrase_replace(
    2026, "de21",
    vi_pairs=[("Chuỗi cung ứng thực phẩm rất dài có thể làm tăng phát thải từ vận chuyển và gây áp lực lên các nhà sản xuất địa phương.",
               "Bất chấp những lợi ích đó, chuỗi cung ứng thực phẩm quốc tế dài gây chi phí nghiêm trọng cho môi trường và nhà sản xuất địa phương."),
              ("Chuỗi cung ứng dài có thể gây chi phí môi trường hoặc cho thị trường địa phương vốn có thể tránh được",
               "Chuỗi cung ứng dài gây chi phí môi trường và cho thị trường địa phương vốn có thể tránh được")],
    stances={"negative"})

# de65 must ensure in the largely_agree conclusion (and body topic).
replace_matching(
    2026, "de65",
    "I largely agree that every country should begin cutting fossil-fuel use now under a shared international commitment. Common expectations can limit delay and the relocation of fossil-intensive production, while funding and different implementation schedules can reflect differences in national capacity.",
    en="I largely agree that the international community must take immediate action to ensure all nations reduce consumption of fossil fuels such as gas and oil. Common expectations can limit delay and the relocation of fossil-intensive production, while funding and different implementation schedules can reflect differences in national capacity.",
    vi="Tôi phần lớn đồng ý rằng cộng đồng quốc tế phải hành động ngay lập tức để bảo đảm mọi quốc gia giảm tiêu thụ nhiên liệu hóa thạch như khí đốt và dầu. Yêu cầu chung có thể hạn chế trì hoãn và việc chuyển hoạt động sản xuất dùng nhiều nhiên liệu hóa thạch sang nước khác, còn tài trợ và lộ trình khác nhau có thể phản ánh chênh lệch năng lực giữa các nước.",
    idea="Kết luận giữ must + immediate + ensure all nations",
    words=["must take immediate action", "ensure all nations reduce"],
    stances={"largely_agree"})
phrase_replace(
    2026, "de65",
    en_pairs=[("Immediate international action is necessary because fossil-fuel emissions accumulate globally and delay increases future climate damage.",
               "The international community must act immediately to ensure all nations reduce fossil-fuel consumption, because emissions accumulate globally and delay increases future climate damage.")],
    vi_pairs=[("Hành động quốc tế ngay lập tức là cần thiết vì khí thải từ nhiên liệu hóa thạch tích tụ toàn cầu và trì hoãn sẽ làm tăng thiệt hại khí hậu sau này.",
               "Cộng đồng quốc tế phải hành động ngay lập tức để bảo đảm mọi quốc gia giảm tiêu thụ nhiên liệu hóa thạch, vì khí thải tích tụ toàn cầu và trì hoãn sẽ làm tăng thiệt hại khí hậu sau này.")],
    stances={"largely_agree"})

# =====================================================================
# 2026 MINORS: de6/de46 label/de52/de61/de122/de155/de84/de56/de89
# =====================================================================
phrase_replace(
    2026, "de6",
    en_pairs=[
        ("Governments should therefore provide basic accommodation free of charge to people who genuinely cannot pay.",
         "I largely agree that governments should therefore provide basic accommodation free of charge to people who genuinely cannot pay."),
        ("Overall, governments should help people access affordable housing, but completely free provision for everyone in need would be difficult to fund fairly and sustainably.",
         "Overall, I largely disagree that governments should provide free housing for people who cannot afford it: governments should help people access affordable housing, but completely free provision for everyone who cannot afford it would be difficult to fund fairly and sustainably."),
        ("Governments should provide basic housing free of charge to people who cannot afford it, both to protect a fundamental need and to support education and employment.",
         "I completely agree that governments should provide basic housing free of charge to people who cannot afford it, both to protect a basic need and to support education and employment."),
        ("I completely disagree that governments should guarantee free housing to everyone unable to pay: the long-term cost and difficulty of matching homes to household needs make a universal entitlement unreliable.",
         "I completely disagree that governments should provide free housing for people who cannot afford it: the long-term cost and difficulty of matching homes to household needs make such provision unreliable."),
        ("People who cannot afford housing need effective help, but a blanket guarantee of free homes is difficult to justify when upkeep strains budgets and suitable properties may not be available where families need them.",
         "I completely disagree that governments should provide free housing for people who cannot afford it: they need effective help, but free provision is difficult to justify when upkeep strains budgets and suitable properties may not be available where families need them."),
    ],
    vi_pairs=[
        ("Vì vậy, chính phủ nên cung cấp chỗ ở cơ bản miễn phí cho những người thực sự không thể chi trả.",
         "Tôi phần lớn đồng ý rằng chính phủ nên cung cấp chỗ ở cơ bản miễn phí cho những người thực sự không thể chi trả."),
        ("Nhìn chung, chính phủ nên giúp người dân tiếp cận nhà ở giá phải chăng, nhưng cung cấp hoàn toàn miễn phí cho mọi người có nhu cầu sẽ khó được tài trợ một cách công bằng và bền vững.",
         "Nhìn chung, tôi phần lớn không đồng ý rằng chính phủ nên cung cấp nhà ở miễn phí cho người không đủ khả năng chi trả: chính phủ nên giúp người dân tiếp cận nhà ở giá phải chăng, nhưng cung cấp hoàn toàn miễn phí cho mọi người không đủ khả năng chi trả sẽ khó được tài trợ một cách công bằng và bền vững."),
        ("Chính phủ nên cung cấp chỗ ở cơ bản miễn phí cho người không đủ khả năng chi trả, vừa để bảo vệ nhu cầu thiết yếu vừa để hỗ trợ học tập và việc làm.",
         "Tôi hoàn toàn đồng ý rằng chính phủ nên cung cấp chỗ ở cơ bản miễn phí cho người không đủ khả năng chi trả, vừa để bảo vệ nhu cầu cơ bản vừa để hỗ trợ học tập và việc làm."),
        ("Tôi hoàn toàn không đồng ý rằng chính phủ nên cam kết cấp nhà miễn phí cho mọi người không đủ khả năng chi trả: chi phí dài hạn và khó khăn trong việc ghép nhà với nhu cầu hộ gia đình khiến quyền được cấp nhà cho mọi người trở nên không đáng tin cậy.",
         "Tôi hoàn toàn không đồng ý rằng chính phủ nên cung cấp nhà ở miễn phí cho người không đủ khả năng chi trả: chi phí dài hạn và khó khăn trong việc ghép nhà với nhu cầu hộ gia đình khiến việc cung cấp như vậy trở nên không đáng tin cậy."),
        ("Người không đủ khả năng chi trả nhà ở cần được hỗ trợ hiệu quả, nhưng cam kết cấp nhà miễn phí cho mọi trường hợp khó có thể biện minh khi chi phí bảo trì gây áp lực ngân sách và nhà phù hợp có thể không có ở nơi gia đình cần.",
         "Tôi hoàn toàn không đồng ý rằng chính phủ nên cung cấp nhà ở miễn phí cho người không đủ khả năng chi trả: họ cần được hỗ trợ hiệu quả, nhưng cung cấp miễn phí khó có thể biện minh khi chi phí bảo trì gây áp lực ngân sách và nhà phù hợp có thể không có ở nơi gia đình cần."),
    ])
set_position(2026, "de46", "largely_agree",
             label="Phần lớn đồng ý: thà thất nghiệp còn hơn việc gây hại kéo dài")
phrase_replace(
    2026, "de46",
    en_pairs=[("Employment can preserve income, routine and opportunities to move on, so I favour staying in work while seeking a better alternative, although job satisfaction still matters.",
               "I largely disagree that many people would rather remain unemployed than do a job they do not enjoy: employment can preserve income, routine and opportunities to move on while they seek a better alternative, although job satisfaction still matters.")],
    vi_pairs=[("Việc làm có thể duy trì thu nhập, nề nếp và cơ hội chuyển việc, nên tôi ưu tiên tiếp tục làm trong khi tìm lựa chọn tốt hơn, dù sự hài lòng nghề nghiệp vẫn quan trọng.",
               "Tôi phần lớn không đồng ý rằng nhiều người thà thất nghiệp còn hơn làm công việc họ không thích: việc làm có thể duy trì thu nhập, nề nếp và cơ hội chuyển việc trong khi họ tìm lựa chọn tốt hơn, dù sự hài lòng nghề nghiệp vẫn quan trọng.")],
    stances={"largely_disagree"})
# de52 paraphrases dropped why/outweigh questions.
tab1(2026, "de52", 0,
     en="In some countries, people are now having children later in life than in the past, raising the questions of why this is happening and whether the advantages outweigh the disadvantages.",
     vi="Ở một số quốc gia, người ta nay sinh con muộn hơn trong đời so với trước đây, đặt ra câu hỏi vì sao điều này xảy ra và liệu lợi ích có lớn hơn bất lợi hay không.",
     note="Giữ in some countries, later than in the past và cả hai nhiệm vụ why + advantages outweigh disadvantages.")
tab1(2026, "de52", 1,
     en="Parenthood is being delayed in certain countries, so both the reasons for the delay and whether its advantages outweigh its disadvantages need to be considered.",
     vi="Việc làm cha mẹ đang bị trì hoãn ở một số quốc gia, nên cần xét cả lý do của sự trì hoãn lẫn việc lợi ích của nó có lớn hơn bất lợi hay không.",
     note="Delayed parenthood giữ having children later; giữ cả why và phép cân outweigh.")
# de61 short course added; ensure happy family life purpose dropped.
phrase_replace(
    2026, "de61",
    en_pairs=[
        ("parents should take a short course each year, because children's needs change rapidly",
         "parents should take parenting courses every year to help ensure a happy family life for children, because children's needs change rapidly"),
        ("parents should take a short course each year if the content changes",
         "parents should take parenting courses every year to help ensure a happy family life for children, provided the content changes"),
        ("Short evidence-based courses can update parents",
         "Evidence-based parenting courses can update parents"),
        ("A short course can offer examples",
         "Such a course can offer examples"),
    ],
    vi_pairs=[
        ("cha mẹ nên tham gia một khóa học ngắn mỗi năm, vì nhu cầu của trẻ thay đổi nhanh chóng",
         "cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để giúp bảo đảm đời sống gia đình hạnh phúc cho trẻ, vì nhu cầu của trẻ thay đổi nhanh chóng"),
        ("cha mẹ nên học khóa ngắn hằng năm nếu nội dung đổi",
         "cha mẹ nên tham gia khóa học làm cha mẹ mỗi năm để giúp bảo đảm đời sống gia đình hạnh phúc cho trẻ, với điều kiện nội dung đổi"),
        ("Các khóa ngắn dựa trên bằng chứng có thể cập nhật cho cha mẹ",
         "Các khóa học làm cha mẹ dựa trên bằng chứng có thể cập nhật cho cha mẹ"),
        ("Khóa ngắn có thể đưa ví dụ",
         "Khóa học như vậy có thể đưa ví dụ"),
    ])
set_position(2026, "de61", "largely_agree",
             label="Phần lớn đồng ý học mỗi năm, có điều kiện tiếp cận/nội dung",
             pos="Đồng ý tham gia khóa học làm cha mẹ mỗi năm để giúp bảo đảm đời sống gia đình hạnh phúc cho trẻ vì nhu cầu trẻ đổi nhanh; điều kiện là dễ tiếp cận, đổi theo giai đoạn, không thay hỗ trợ riêng.")
# de122 conditional/potentially judgement -> mainly positive/negative.
phrase_replace(
    2026, "de122",
    en_pairs=[
        ("I regard the future development as mainly negative because space tourism currently uses substantial resources for a brief experience shared by few passengers. The judgement could change if tourist flights produce demonstrable improvements or facilities that other missions can use.",
         "I regard this future development as mainly negative because space tourism currently uses substantial resources for a brief experience shared by few passengers, even though tourist flights may also produce improvements or facilities that other missions can use."),
        ("I regard the development as mainly negative unless it produces demonstrable benefits beyond the passengers’ experience.",
         "I regard the development as mainly negative because its resource use is not matched by demonstrable benefits beyond the passengers’ experience."),
        ("I regard its development as potentially positive if the demand finances technical improvements and shared facilities that other missions can actually use.",
         "I regard its development as mainly positive because the demand finances technical improvements and shared facilities that other missions can actually use."),
        ("I regard space tourism as potentially positive if repeated flights finance technology or shared facilities that other missions can actually use. Those gains justify expansion only where operators also manage the extra resource use and risks their flights create.",
         "I regard space tourism as mainly positive because repeated flights finance technology and shared facilities that other missions can actually use, although operators must also manage the extra resource use and risks their flights create."),
    ],
    vi_pairs=[
        ("Tôi xem sự phát triển trong tương lai này chủ yếu là tiêu cực vì hiện nay du lịch vũ trụ tiêu tốn nhiều nguồn lực cho một trải nghiệm ngắn của ít hành khách. Đánh giá đó có thể thay đổi nếu các chuyến du lịch tạo ra cải tiến có thể kiểm chứng hoặc cơ sở mà các nhiệm vụ khác sử dụng được.",
         "Tôi xem sự phát triển trong tương lai này chủ yếu là tiêu cực vì hiện nay du lịch vũ trụ tiêu tốn nhiều nguồn lực cho một trải nghiệm ngắn của ít hành khách, dù các chuyến du lịch cũng có thể tạo ra cải tiến hoặc cơ sở mà các nhiệm vụ khác sử dụng được."),
        ("Tôi coi xu hướng chủ yếu tiêu cực trừ khi chứng minh được lợi ích ngoài trải nghiệm khách.",
         "Tôi coi xu hướng chủ yếu tiêu cực vì lượng nguồn lực nó tiêu tốn không tương xứng với lợi ích có thể chứng minh được ngoài trải nghiệm khách."),
        ("tôi xem sự phát triển của nó là có thể tích cực nếu nhu cầu này tài trợ cho cải tiến kỹ thuật và cơ sở dùng chung mà các nhiệm vụ khác thực sự sử dụng được.",
         "tôi xem sự phát triển của nó chủ yếu là tích cực vì nhu cầu này tài trợ cho cải tiến kỹ thuật và cơ sở dùng chung mà các nhiệm vụ khác thực sự sử dụng được."),
        ("Tôi coi du lịch vũ trụ có thể tích cực nếu các chuyến bay thường xuyên tài trợ cho công nghệ hoặc cơ sở dùng chung mà các nhiệm vụ khác thật sự sử dụng được. Những lợi ích đó chỉ biện minh cho việc mở rộng khi các đơn vị vận hành đồng thời kiểm soát lượng tài nguyên và rủi ro phát sinh thêm.",
         "Tôi coi du lịch vũ trụ chủ yếu là tích cực vì các chuyến bay thường xuyên tài trợ cho công nghệ và cơ sở dùng chung mà các nhiệm vụ khác thật sự sử dụng được, dù các đơn vị vận hành cũng phải kiểm soát lượng tài nguyên và rủi ro phát sinh thêm."),
    ])
set_position(2026, "de122", "positive",
             label="Chủ yếu tích cực: tài trợ cải tiến dùng chung",
             pos="Dù hiện nay du lịch vũ trụ tiêu tốn nhiều nguồn lực cho một số ít hành khách, tôi xem sự phát triển của nó chủ yếu là tích cực vì nhu cầu này tài trợ cho cải tiến kỹ thuật và cơ sở dùng chung mà các nhiệm vụ khác thực sự sử dụng được.")
set_position(2026, "de122", "negative",
             pos="Tôi xem sự phát triển trong tương lai này chủ yếu là tiêu cực vì hiện nay du lịch vũ trụ tiêu tốn nhiều nguồn lực cho một trải nghiệm ngắn của ít hành khách, dù các chuyến du lịch cũng có thể tạo ra cải tiến mà các nhiệm vụ khác sử dụng được.")
# de155 tab1 P2 scope + largely_disagree conclusion extent.
tab1(2026, "de155", 1,
     en="People disagree over whether governments should spend money on large pieces of public art such as sculptures.",
     vi="Mọi người bất đồng về việc chính phủ có nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc hay không.",
     note="Giữ governments, spend money, large pieces of public art và ví dụ sculptures.")
phrase_replace(
    2026, "de155",
    en_pairs=[
        ("I largely agree because a well-chosen artwork can give a shared space a recognisable meeting point and a sense of local identity.",
         "I largely agree that governments should spend money on large pieces of public art such as sculptures, because a well-chosen artwork can give a shared space a recognisable meeting point and a sense of local identity."),
        ("I largely agree that governments should fund large public artworks because they can improve shared places that residents access freely.",
         "I largely agree that governments should spend money on large pieces of public art such as sculptures because they can improve shared places that residents access freely."),
        ("Large public artworks should rely on private or community sponsorship, while government spending focuses on essential services.",
         "I largely disagree that governments should spend money on large pieces of public art such as sculptures: they should rely on private or community sponsorship, while government spending focuses on essential services."),
    ],
    vi_pairs=[
        ("tôi phần lớn đồng ý vì một tác phẩm được chọn kỹ có thể mang lại cho không gian chung một điểm hẹn dễ nhận biết và cảm giác về bản sắc địa phương.",
         "tôi phần lớn đồng ý rằng chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc, vì một tác phẩm được chọn kỹ có thể mang lại cho không gian chung một điểm hẹn dễ nhận biết và cảm giác về bản sắc địa phương."),
        ("Tôi phần lớn đồng ý chính phủ nên tài trợ tác phẩm nghệ thuật công cộng lớn vì chúng có thể cải thiện không gian chung mà cư dân tiếp cận tự do.",
         "Tôi phần lớn đồng ý rằng chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc vì chúng có thể cải thiện không gian chung mà cư dân tiếp cận tự do."),
        ("Tác phẩm nghệ thuật công cộng cỡ lớn nên dựa vào tài trợ tư nhân hoặc cộng đồng, còn ngân sách chính phủ tập trung vào dịch vụ thiết yếu.",
         "Tôi phần lớn không đồng ý rằng chính phủ nên chi tiền cho các tác phẩm nghệ thuật công cộng lớn như tượng điêu khắc: chúng nên dựa vào tài trợ tư nhân hoặc cộng đồng, còn ngân sách chính phủ tập trung vào dịch vụ thiết yếu."),
    ])
# de84 view_b: amount of time, not only excessive/conditional.
phrase_replace(
    2026, "de84",
    en_pairs=[
        ("I believe excessive television viewing matters more for everyday behaviour when watching regularly displaces sleep or play with others.",
         "I believe the amount of time children spend watching television matters more for their behaviour, because longer viewing displaces sleep and play with others."),
        ("I give greater weight to how long children watch when viewing regularly cuts into sleep or time with others.",
         "I give greater weight to how long children watch, because viewing time cuts into sleep and time with others."),
    ],
    vi_pairs=[
        ("tôi tin xem truyền hình quá nhiều quan trọng hơn đối với hành vi hằng ngày khi việc xem thường xuyên lấn giấc ngủ hoặc chơi cùng người khác.",
         "tôi tin lượng thời gian trẻ xem truyền hình quan trọng hơn đối với hành vi của chúng, vì xem lâu hơn lấn giấc ngủ và thời gian chơi cùng người khác."),
        ("Tôi coi trọng thời lượng hơn nếu việc xem thường xuyên lấn vào giờ ngủ hoặc thời gian sinh hoạt với người khác.",
         "Tôi coi trọng thời lượng xem hơn, vì thời gian xem lấn vào giờ ngủ và thời gian sinh hoạt với người khác."),
    ],
    stances={"view_b_stronger"})
# de56 largely_agree conditional where/when; tab1 attribution/scope.
tab1(2026, "de56", 0,
     en="Most government funding should be invested in teaching science subjects rather than other subjects in order to promote national development.",
     vi="Phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia.",
     note="Giữ most, rather than other subjects và mục đích national development; không bịa some argue cho mệnh đề trần.")
tab1(2026, "de56", 1,
     en="Science teaching should receive the majority of government funding, rather than other subjects, because this promotes national development.",
     vi="Dạy khoa học nên nhận đa số kinh phí của chính phủ, thay vì các môn khác, vì điều này thúc đẩy phát triển quốc gia.",
     note="Majority làm rõ most; giữ rather than other subjects và national development, không nâng thành best serves.")
phrase_replace(
    2026, "de56",
    en_pairs=[
        ("I largely agree that science should receive a majority of teaching funds where the verified cost of practical training and skills shortages outweigh unmet needs in other subjects.",
         "I largely agree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development, because practical training is costly and skills shortages are pressing."),
        ("I largely agree with giving science most teaching funds when comparative needs assessments show that practical-training gaps are the largest barrier to development, after essential non-science teaching is protected. Its importance alone, however, is not enough to justify a majority in every system.",
         "I largely agree that most government funding should be invested in teaching science subjects rather than other subjects to promote national development, after essential non-science teaching is protected."),
    ],
    vi_pairs=[
        ("tôi phần lớn đồng ý rằng khoa học nên nhận hơn một nửa kinh phí giảng dạy khi chi phí đào tạo thực hành và tình trạng thiếu nhân lực đã được xác minh vượt quá các nhu cầu chưa được đáp ứng ở những môn khác.",
         "tôi phần lớn đồng ý rằng phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia, vì đào tạo thực hành tốn kém và thiếu nhân lực là vấn đề cấp bách."),
        ("Tôi phần lớn đồng ý dành phần lớn kinh phí giảng dạy cho khoa học khi việc đối chiếu nhu cầu cho thấy thiếu hụt đào tạo thực hành là rào cản lớn nhất đối với phát triển, sau khi đã bảo đảm các môn ngoài khoa học được dạy ở mức thiết yếu. Tuy nhiên, chỉ riêng tầm quan trọng của khoa học chưa đủ để biện minh cho tỷ lệ quá bán ở mọi hệ thống.",
         "Tôi phần lớn đồng ý rằng phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia, sau khi đã bảo đảm các môn ngoài khoa học được dạy ở mức thiết yếu."),
    ],
    stances={"largely_agree"})
set_position(
    2026, "de56", "largely_agree",
    label="Phần lớn đồng ý đa số kinh phí cho khoa học",
    pos="Dù ngôn ngữ và các môn nhân văn cần nguồn tài trợ ổn định, tôi phần lớn đồng ý rằng phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia.")
replace_matching(
    2026, "de56",
    "Some argue that most government education funding should go to science rather than other subjects to advance national development.",
    en="Most government funding should be invested in teaching science subjects rather than other subjects in order to promote national development.",
    vi="Phần lớn kinh phí của chính phủ nên được đầu tư vào dạy các môn khoa học thay vì các môn khác để thúc đẩy phát triển quốc gia.",
    idea="Phần lớn kinh phí của chính phủ cho dạy khoa học thay vì môn khác",
    words=["most government funding", "teaching science subjects"])
# de89 tab1 attribution/virtue/most societies; competition wording.
tab1(2026, "de89", 0,
     en="Competitiveness is a positive quality in most societies. The question is how competitiveness affects individuals and whether it is a positive or negative trend.",
     vi="Tính cạnh tranh là phẩm chất tích cực ở hầu hết xã hội. Vấn đề là tính cạnh tranh ảnh hưởng cá nhân thế nào và là xu hướng tích cực hay tiêu cực.",
     note="Giữ positive quality, in most societies và cả hai câu hỏi của đề; không thêm regarded as.")
tab1(2026, "de89", 1,
     en="In most societies competitiveness counts as a positive quality, but how it affects individuals and whether the trend is positive or negative need to be assessed.",
     vi="Ở hầu hết xã hội, tính cạnh tranh được coi là phẩm chất tích cực, nhưng cần đánh giá nó ảnh hưởng cá nhân thế nào và xu hướng này tích cực hay tiêu cực.",
     note="Counts as a positive quality giữ nguyên mệnh đề; giữ most societies và cả hai câu hỏi, không nâng thành virtue.")
phrase_replace(
    2026, "de89",
    en_pairs=[("Competition can motivate improvement, and I regard it as mainly positive because fair rules and cooperation usually keep it from becoming harmful.",
               "Competitiveness can motivate individuals to improve, and I regard it as mainly a positive trend because fair rules and cooperation usually keep it from becoming harmful.")],
    vi_pairs=[
        ("Cạnh tranh có thể thúc đẩy sự tiến bộ, và tôi xem nó chủ yếu tích cực vì các quy tắc công bằng và sự hợp tác thường ngăn nó trở nên có hại.",
         "Tính cạnh tranh có thể thúc đẩy cá nhân tiến bộ, và tôi xem nó chủ yếu là xu hướng tích cực vì các quy tắc công bằng và sự hợp tác thường ngăn nó trở nên có hại."),
        ("Tôi xem đây chủ yếu là xu hướng tích cực khi quy tắc minh bạch giúp người tham gia học từ kết quả và cách khen thưởng vẫn khuyến khích hợp tác.",
         "Tôi xem đây chủ yếu là xu hướng tích cực vì quy tắc minh bạch giúp người tham gia học từ kết quả và cách khen thưởng vẫn khuyến khích hợp tác."),
    ])

replace_matching(
    2026, "de89",
    "In most societies, competitiveness is regarded as a positive quality. How it affects individuals, and whether it is a positive or negative trend, are separate questions.",
    en="Competitiveness is a positive quality in most societies. How competitiveness affects individuals, and whether it is a positive or negative trend, are separate questions.",
    vi="Tính cạnh tranh là phẩm chất tích cực ở hầu hết xã hội. Nó ảnh hưởng cá nhân thế nào, và là xu hướng tích cực hay tiêu cực, là hai câu hỏi riêng.",
    idea="Tính cạnh tranh là phẩm chất tích cực; hai câu hỏi",
    words=["a positive quality in most societies", "positive or negative trend"])
# =====================================================================
# TAB2
# =====================================================================
# de34 (2026) alternative energy: uncountable vs plural sources;
# agreement warning in tab2 item and topic pair.
V(2026, "de34", 2, pos="noun phrase [U]",
  near_synonym_conditions="Không thay trực tiếp: alternative energy không đếm được (alternative energy is/includes...), còn non-conventional energy sources là danh từ số nhiều (sources are...), nên phải đổi động từ theo chủ ngữ. Alternative rộng hơn renewable; non-conventional nhấn khác truyền thống.")
pair_edit(2026, "de34", relation="explanatory paraphrase (countability shift)",
          near_synonym_conditions="Không thay trực tiếp giữ nguyên động từ: alternative energy không đếm được, non-conventional energy sources số nhiều, nên is/includes phải đổi thành are/include. Non-conventional nhấn khác truyền thống; alternative energy rộng hơn renewable, có thể gồm cả nguồn không tái tạo.")
# de5 (2026) collaboration: POS [pl.] wrong, condition was only
# pronunciation.
V(2026, "de5", 2, pos="noun phrase [U]",
  near_synonym_conditions="Collaboration between nations nhấn các quốc gia cùng làm việc chung một việc; international cooperation rộng hơn, gồm cả phối hợp chính sách mà không cùng thực hiện. Không thay khi chỉ phối hợp, chưa hợp tác thực thi.")
# de50 (2025) electronic/digital not freely substitutable.
V(2025, "de50", 3,
  near_synonym_conditions="Không thay trực tiếp: electronic storage là lưu trữ bằng thiết bị điện tử nói chung, digital storage chỉ dữ liệu dạng số; đề nói stored electronically, đổi thành digital thu hẹp cơ chế lưu trữ.")
# Tab2 minors.
V(2026, "de67", 10, pos="noun phrase [U]",
  near_synonym_conditions="Không thay trực tiếp mọi vị trí: home access là cụm danh từ (home access to the internet), access at home là danh từ + giới từ chỉ nơi chốn; đổi cụm phải đổi cấu trúc câu theo.")
V(2025, "de97", 1, pos="noun phrase [U]",
  near_synonym_conditions="Không thay trực tiếp: compulsory schooling là việc đến trường bắt buộc, mandatory education rộng hơn và có thể thực hiện tại nhà hoặc nơi khác ngoài trường.")
pair_edit(2025, "de97", vi="học bắt buộc ở trường",
          near_synonym_conditions="Không thay trực tiếp: compulsory schooling gắn với việc đến trường, mandatory education rộng hơn và có thể thực hiện tại nhà hoặc nơi khác ngoài trường.")
V(2026, "de51", 2, pos="noun phrase [U]",
  en="Compulsory schooling requires attendance at a school until the leaving age.",
  vi="Học bắt buộc ở trường yêu cầu đến trường cho tới tuổi được phép rời trường.",
  near_synonym_conditions="Không thay trực tiếp: compulsory schooling gắn với trường; mandatory/full-time education rộng hơn, gồm đào tạo nghề ngoài trường.")
V(2026, "de90", 1, pos="noun phrase [U]",
  en="Schools are responsible for teaching children good behaviour as well as providing formal education.",
  vi="Trường học chịu trách nhiệm dạy trẻ cư xử tốt cũng như cung cấp giáo dục chính quy.",
  near_synonym_conditions="Proper conduct trang trọng, hợp quy định và bối cảnh chính thức; không thay trực tiếp khi nói dạy trẻ cư xử tốt hằng ngày (good behaviour).")
V(2025, "de57", 2,
  near_synonym_conditions="Không thay trực tiếp: global body gợi một cơ quan có phạm vi/thành viên toàn cầu, international organisation có thể chỉ gồm một khu vực; body cũng gợi cơ quan điều hành, không phải mọi tổ chức quốc tế.")
V(2026, "de144", 12,
  en="A rigid ceiling would cap exceptional and ordinary salaries at the same fixed upper limit.",
  vi="Trần cứng sẽ giới hạn lương đặc biệt cao và lương thông thường ở cùng một mức tối đa cố định.",
  near_synonym_conditions="Fixed upper limit trung tính; rigid ceiling mang sắc thái phê phán tính cứng nhắc, không có ngoại lệ. Không thay khi mức trần có thể điều chỉnh theo trường hợp.")
V(2026, "de85", 1,
  near_synonym_conditions="Không thay trực tiếp ở vị trí danh từ: adjusting to climate change là cụm động từ chỉ quá trình điều chỉnh, climate adaptation là danh từ chỉ biện pháp/kế hoạch thích ứng.")
V(2026, "de146", 8, gloss="thích ứng với biến đổi khí hậu",
  near_synonym_conditions="Không thay trực tiếp ở vị trí danh từ: adapting to climate change là cụm động từ, climate adaptation là danh từ chính sách chỉ biện pháp/kế hoạch thích ứng.")
V(2025, "de108", 11,
  near_synonym_conditions="Không thay trực tiếp: global warming chỉ sự nóng lên, climate change gồm cả thay đổi mưa bão, nước biển dâng và các hệ quả khác.")

# =====================================================================
# ALT ROUTES
# =====================================================================
# de29 (2026) alt structure meta/weighing mislabels non-weighing
# sentences.
structure_replace(
    2026, "de29",
    "[Cân trọng lượng] hai yếu tố → [yếu tố nặng hơn + tiêu chí cân] — cụm then chốt: accept the risk.",
    "[câu hỏi về thẩm quyền chấp nhận rủi ro] + who [mệnh đề quan hệ bổ nghĩa] — cụm then chốt: accept the risk.")
structure_replace(
    2026, "de29",
    "[cân trọng lượng hai phía trên một tiêu chí] — cụm then chốt: scientific importance of a confirmed reply.",
    "[ý nghĩa khoa học của hồi đáp được xác nhận] — cụm then chốt: scientific importance of a confirmed reply.")
structure_replace(
    2026, "de29",
    "[cân trọng lượng hai phía trên một tiêu chí] + who [mệnh đề quan hệ bổ nghĩa] — cụm then chốt: accept the risk.",
    "[câu hỏi về thẩm quyền chấp nhận rủi ro] + who [mệnh đề quan hệ bổ nghĩa] — cụm then chốt: accept the risk.")
# de32 (2025) brings agreement: plural subject fees ... bring.
phrase_replace(
    2025, "de32",
    en_pairs=[("because promotional fees finance competitions and athlete development and brings sport to wider audiences.",
               "because promotional fees finance competitions and athlete development and bring sport to wider audiences.")])

# =====================================================================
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

tab1(2025, "de101", 0,
     en="Some people put more effort into their studies and jobs than others do.",
     vi="Một số người bỏ nhiều công sức vào học tập và công việc hơn những người khác.",
     note="Put more effort into thay work harder; giữ so sánh than others và hai bối cảnh học tập, công việc.")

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

tab1(2025, "de101", 0,
     en="Some people put more effort into their studies and jobs than others do.",
     vi="Một số người bỏ nhiều công sức vào học tập và công việc hơn những người khác.",
     note="Put more effort into thay work harder; giữ so sánh than others và hai bối cảnh học tập, công việc.")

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
